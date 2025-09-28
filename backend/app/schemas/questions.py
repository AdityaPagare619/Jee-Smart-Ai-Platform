# backend/app/schemas/questions.py

from pydantic import BaseModel, Field
from typing import List, Any

class QuestionSelection(BaseModel):
    question_id: str
    question_data: dict
    selection_reason: str
    difficulty_score: float
    mastery_alignment: float
    urgency_score: float
    transfer_potential: float

class SelectQuestionsRequest(BaseModel):
    count: int = Field(..., gt=0)
    subject: str = None
    topic: str = None

class SelectQuestionsResponse(BaseModel):
    questions: List[QuestionSelection]