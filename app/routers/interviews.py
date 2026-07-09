from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json
from datetime import datetime

from app.database import get_db
from app.models import Session as SessionModel, Question, Answer
from app.schemas import (
    StartInterviewRequest,
    StartInterviewResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    SessionProgressResponse,
    FinalResultResponse,
    InterviewType
)
from app.services import (
    generate_first_question,
    generate_feedback_and_next_question,
    generate_final_summary
)

router = APIRouter(prefix="/interviews", tags=["interviews"])


@router.post("/start", response_model=StartInterviewResponse)
def start_interview(request: StartInterviewRequest, db: Session = Depends(get_db)):
    """
    Start a new interview session and return the first question.
    """
    
    interview_type = request.interview_type.value
    
    try:
       
        new_session = SessionModel(interview_type=interview_type)
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
        
        print(f"✓ Created session: {new_session.id}")
        
        
        first_question = generate_first_question(interview_type)
        
        
        question = Question(
            session_id=new_session.id,
            question_text=first_question["question_text"],
            order=first_question["question_number"]
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        
        print(f"✓ Created question: {question.id}")
        
        
        return StartInterviewResponse(
            session_id=new_session.id,
            interview_type=interview_type,
            question=question.question_text,
            question_number=question.order,
            total_questions=5
        )
    
    except ValueError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error generating question: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error starting interview: {str(e)}"
        )


@router.post("/answer", response_model=SubmitAnswerResponse)
def submit_answer(request: SubmitAnswerRequest, db: Session = Depends(get_db)):
    """
    Submit an answer to the current question and get feedback + next question.
    """
    
    try:
        
        session = db.query(SessionModel).filter(SessionModel.id == request.session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        print(f"✓ Found session: {session.id}")
        
       
        if session.status != "in_progress":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Interview already completed"
            )
        
        
        current_question = db.query(Question).filter(
            Question.session_id == request.session_id,
            Question.order == session.current_question
        ).first()
        
        if not current_question:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Current question not found"
            )
        
        print(f"✓ Found current question: {current_question.id}")
        
        
        if not request.answer_text or not request.answer_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Answer cannot be empty"
            )
        
        
        gemini_response = generate_feedback_and_next_question(
            question=current_question.question_text,
            answer=request.answer_text,
            interview_type=session.interview_type,
            question_number=session.current_question
        )
        
        print(f"✓ Got Gemini feedback and next question")
        
        
        answer = Answer(
            question_id=current_question.id,
            answer_text=request.answer_text,
            feedback=json.dumps(gemini_response), 
            score=gemini_response["score"]
        )
        db.add(answer)
        db.commit()
        db.refresh(answer)
        
        print(f"✓ Created answer record: {answer.id}")
        
        
        if gemini_response["next_question_number"] is not None:
           
            next_question = Question(
                session_id=request.session_id,
                question_text=gemini_response["next_question_text"],
                order=gemini_response["next_question_number"]
            )
            
            
            
            
            
            session.current_question = gemini_response["next_question_number"]
            db.add(next_question)
            db.commit()
            db.refresh(next_question)
            
            
            print(f"✓ Created next question: {next_question.id}")
            
            
            return SubmitAnswerResponse(
                score=gemini_response["score"],
                strengths=gemini_response["strengths"],
                improvements=gemini_response["improvements"],
                feedback_text=gemini_response["feedback_text"],
                next_question=gemini_response["next_question_text"],
                next_question_number=gemini_response["next_question_number"],
                interview_status="in_progress"
            )
        else:
           
            session.status = "completed"
            db.commit()
            
            print(f"✓ Interview completed")
            
            
            return SubmitAnswerResponse(
                score=gemini_response["score"],
                strengths=gemini_response["strengths"],
                improvements=gemini_response["improvements"],
                feedback_text=gemini_response["feedback_text"],
                next_question=None,
                next_question_number=None,
                interview_status="completed"
            )
    
    except HTTPException:
        db.rollback()
        raise
    except ValueError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error evaluating answer: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing answer: {str(e)}"
        )


@router.get("/{session_id}", response_model=SessionProgressResponse)
def get_progress(session_id: str, db: Session = Depends(get_db)):
    """
    View the current progress of an interview session.
    """
    
    try:
        
        session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        print(f"✓ Found session: {session.id}")
        
        answered_count = db.query(Answer).filter(
            Answer.question_id.in_(
                db.query(Question.id).filter(Question.session_id == session_id)
            )
        ).count()
        
        print(f"✓ Answered questions: {answered_count}")
        
       
        return SessionProgressResponse(
            session_id=session.id,
            interview_type=session.interview_type,
            status=session.status,
            current_question=session.current_question,
            total_questions=5,
            answered_questions=answered_count,
            created_at=session.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving progress: {str(e)}"
        )


@router.get("/{session_id}/result", response_model=FinalResultResponse)
def get_result(session_id: str, db: Session = Depends(get_db)):
    """
    Get the final interview results and summary.
    Only available after interview is completed.
    """
    
    try:
        
        session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        print(f"✓ Found session: {session.id}")
        
        if session.status != "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Interview not yet completed. Please finish all questions first."
            )
        
        questions = db.query(Question).filter(
            Question.session_id == session_id
        ).order_by(Question.order).all()
        
        if not questions:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No questions found for this session"
            )
        
        print(f"✓ Found {len(questions)} questions")

        qa_pairs = []
        for question in questions:
            answer = db.query(Answer).filter(Answer.question_id == question.id).first()
            
            if answer:
                qa_pairs.append({
                    "question": question.question_text,
                    "answer": answer.answer_text,
                    "score": answer.score
                })
        
        print(f"✓ Built qa_pairs with {len(qa_pairs)} Q&A")
        
        summary = generate_final_summary(session.interview_type, qa_pairs)
        
        print(f"✓ Generated final summary")
        
        return FinalResultResponse(
            session_id=session.id,
            interview_type=session.interview_type,
            overall_score=summary["overall_score"],
            strengths=summary["strengths"],
            improvements=summary["improvements"],
            summary=summary["summary"],
            completed_at=datetime.utcnow()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving results: {str(e)}"
        )