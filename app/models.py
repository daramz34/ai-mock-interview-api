from sqlalchemy import Column, Float, Integer, ForeignKey, String, DateTime, Text
from datetime import datetime
from app.database import Base
import uuid
from sqlalchemy.orm import relationship

class Session(Base):
    __tablename__ = "session"
    id = Column(String, primary_key=True, default= lambda:str(uuid.uuid4()))
    interview_type = Column(String, nullable=False)
    status = Column(String, default="in_progress")
    current_question = Column(Integer, default=1)
    final_score = Column(Float)
    created_at =Column(DateTime, default=datetime.utcnow)
    questions = relationship("Question", back_populates="session", cascade="all, delete-orphan")

class Question(Base):
    __tablename__= "question"
    id = Column(String, primary_key=True, default= lambda:str(uuid.uuid4()))

    session_id = Column(String, ForeignKey("session.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    order= Column(Integer)

    session = relationship("Session",back_populates="questions")
    answers = relationship("Answer", back_populates="question", uselist=False, cascade="all, delete-orphan")

class Answer(Base):
    __tablename__="answer"
    id = Column(String, primary_key=True, default=lambda:str(uuid.uuid4()))
    question_id = Column(String, ForeignKey("question.id"), nullable=False)

    answer_text = Column(Text, nullable=False)
    feedback = Column(Text)
    score = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    question = relationship("Question", back_populates="answers")

