# AI Mock Interview API

An AI-powered mock interview backend built with **FastAPI**, **PostgreSQL**, **SQLAlchemy**, and **Google Gemini API**. This application simulates interview sessions by generating interview questions, evaluating candidate answers, and providing personalized feedback and a final performance summary.

## Features

- Start a new interview session
- Choose interview type:
  - Technical
  - Behavioral
  - HR
- AI-generated interview questions
- AI evaluation of candidate answers
- Feedback with:
  - Score (1–10)
  - Strengths
  - Areas for improvement
- Automatic generation of the next interview question
- Final interview summary after completion
- PostgreSQL database for persistent storage

## Tech Stack

- Python 3.13
- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- Google Gemini API
- Uvicorn

## Project Structure

```
app/
│── routers/
│   └── interviews.py
│── services.py
│── models.py
│── schemas.py
│── database.py
│── config.py
│── main.py
```

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file:

```env
DATABASE_URL=your_database_url
GEMINI_API_KEY=your_api_key
```

## Run the project

```bash
uvicorn app.main:app --reload
```

Open:

```
http://127.0.0.1:8000/docs
```

to access the interactive Swagger documentation.

## API Endpoints

### Start Interview

```
POST /interviews/start
```

Starts a new interview and returns the first AI-generated question.

### Submit Answer

```
POST /interviews/answer
```

Evaluates the answer and returns:

- Score
- Strengths
- Improvements
- Feedback
- Next question

### Get Interview Progress

```
GET /interviews/{session_id}
```

Returns the current interview progress.

### Get Final Result

```
GET /interviews/{session_id}/result
```

Returns the overall interview summary and performance evaluation.

## Future Improvements

- JWT Authentication
- User accounts
- Interview history dashboard
- PDF report generation
- Voice-based interviews
- Frontend using React

## Author

**Darasimi Rotimi**

GitHub: https://github.com/daramz34
LinkedIn: (https://www.linkedin.com/in/oluwadarasimi-rotimi-40007a420/)