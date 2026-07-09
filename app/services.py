import google.generativeai as genai
import json
from app.config import settings


genai.configure(api_key=settings.GEMINI_API_KEY)
MODEL = "gemini-2.5-flash"


def generate_first_question(interview_type: str) -> dict:
    """
    Generate the first interview question.
    
    Args:
        interview_type: "technical", "behavioral", or "hr"
    
    Returns:
        Dictionary with "question_text" and "question_number"
    """
    
   
    prompt = f"""You are a senior {interview_type} interviewer.

    Generate exactly 1 realistic interview question for a {interview_type} interview.

    Return ONLY a JSON object:
    {{
      "question_text": "Your question here...",
      "question_number": 1
    }}

    Return ONLY JSON. No markdown backticks. No extra text."""

    try:
        
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("\n", 1)[0]
        
        
        question_data = json.loads(response_text)
        return question_data
    
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON from Gemini: {response_text}")
    except Exception as e:
        raise Exception(f"Gemini API error: {str(e)}")

    



def generate_feedback_and_next_question(
    question: str, 
    answer: str, 
    interview_type: str, 
    question_number: int
) -> dict:
    """
    Generate feedback for the answer and the next interview question.
    
    Args:
        question: The previous interview question
        answer: The candidate's answer
        interview_type: "technical", "behavioral", or "hr"
        question_number: The number of the previous question (1-5)
    
    Returns:
        Dictionary with feedback and next question (or null if done)
    """
    
    prompt = f"""You are a senior {interview_type} interviewer.

A candidate just answered Question {question_number}:

Question: {question}
Answer: {answer}

Evaluate their answer. Score it 1-10. Provide strengths and improvements.

{f'Also generate Question {question_number + 1}.' if question_number < 5 else 'Do NOT generate a next question - the interview is complete.'}

Return ONLY a JSON object:
{{
  "score": 8,
  "strengths": ["Strength 1", "Strength 2"],
  "improvements": ["Improvement 1"],
  "feedback_text": "Your detailed feedback here...",
  "next_question_text": "Question text here",
  "next_question_number": {question_number + 1 if question_number < 5 else "null"}
}}

Rules:
- If question_number < 5: Include the next question (next_question_text should be a string, next_question_number should be a number)
- If question_number >= 5: Set both to null (literally null, not the string "null")
- Return ONLY valid JSON. No markdown."""

    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
       
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("\n", 1)[0]
        
       
        feedback_data = json.loads(response_text)
        return feedback_data
    
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON from Gemini: {response_text}")
    except Exception as e:
        raise Exception(f"Gemini API error: {str(e)}")
    



def generate_final_summary(interview_type: str, qa_pairs: list) -> dict:
    """
    Generate a final summary of the entire interview.
    
    Args:
        interview_type: "technical", "behavioral", or "hr"
        qa_pairs: List of dictionaries with "question", "answer", "score"
    
    Returns:
        Dictionary with overall_score, strengths, improvements, summary
    """

    
    qa_text = ""
    for i, pair in enumerate(qa_pairs, 1):
        qa_text += f"""Question {i}: {pair['question']}
    Answer: {pair['answer']}
    Score: {pair['score']}/10

    """
        
        prompt = f"""You are a senior {interview_type} interviewer.

    Review this complete interview session:

    {qa_text}

    Provide an overall assessment of the candidate's performance.

    Return ONLY a JSON object:
    {{
    "overall_score": 7.0,
    "strengths": ["Strength 1", "Strength 2"],
    "improvements": ["Area 1", "Area 2"],
    "summary": "Overall narrative assessment..."
    }}

    Guidelines:
    - overall_score: Average of the 5 individual scores (can be decimal like 7.2)
    - strengths: 2-3 consistent strengths across ALL answers
    - improvements: 2-3 areas to focus on improving
    - summary: 3-4 sentences about overall performance

    Return ONLY JSON. No markdown."""

    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
       
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("\n", 1)[0]
        
        
        summary_data = json.loads(response_text)
        return summary_data
    
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON from Gemini: {response_text}")
    except Exception as e:
        raise Exception(f"Gemini API error: {str(e)}")