# backend/app/api/questions.py

from fastapi import APIRouter, Depends, HTTPException
from typing import List
from backend.app.services.question_selection_service import QuestionSelectionService, SelectionContext
from app.services.cache_manager import CacheManager
from app.services.bkt_engine import ProductionBKTEngine
from app.api.dependencies import get_current_user

router = APIRouter()

@router.post("/select", response_model=List[dict])
async def select_questions(count: int = 1, subject: str = None, topic: str = None, user=Depends(get_current_user)):
    cache = CacheManager()
    bkt_engine = ProductionBKTEngine(cache)
    service = QuestionSelectionService(cache, bkt_engine)
    context = SelectionContext(student_id=user.id, subject=subject, topic=topic)
    selections = await service.select_questions(context, count)
    return [sel.__dict__ for sel in selections]