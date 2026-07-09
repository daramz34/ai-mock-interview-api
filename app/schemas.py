from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class InterviewType(str, Enum):
    technical = "technical"
    behavioral = "behavioral"
    hr = "hr"
class StartInterviewRequest(BaseModel):
    interview_type: InterviewType = Field(..., description="Type of interview: technical, behavioral, or hr")

class StartInterviewResponse(BaseModel):
    session_id : str
    interview_type: InterviewType
    question: str
    question_number: int
    total_questions: int

    class Config:
        from_attributes = True


class SubmitAnswerRequest(BaseModel):
    session_id : str
    answer_text: str = Field(..., min_length=1, description="User's answer")

# class SubmitAnswerResponse(BaseModel):
#     feedback: 'FeedbackData'
#     score: int = Field(..., ge=1, le=10)
#     question: Optional[str] = None
#     question_number: int
#     interview_status: str = Field(default="in_progress")

#     class Config:
#         from_attributes = True
    

class SessionProgressResponse(BaseModel):
    session_id: str
    interview_type: InterviewType
    status: str = Field (default="in_progress")
    current_question: int
    total_questions: int
    answered_questions: int
    created_at: datetime

    class Config:
        from_attributes = True
    

class FinalResultResponse(BaseModel):
    session_id: str
    interview_type: str
    overall_score: float
    strengths: List[str]
    improvements: List[str]
    summary: str
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
    
class SubmitAnswerResponse(BaseModel):
    score: int = Field(..., ge=1, le=10)
    strengths: List[str]
    improvements: List[str]
    feedback_text: str

    next_question: Optional[str] = None
    next_question_number: Optional[int] = None
    interview_status: str

    class Config:
        from_attributes = True

class FeedbackData(BaseModel):
    score: int = Field(..., ge=1, le=10)
    strengths: List[str]
    improvements: List[str]
    feedback_text: str

    class Config:
        from_attributes = True