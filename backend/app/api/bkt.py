# backend/app/api/bkt.py

from fastapi import APIRouter, Depends
from typing import Dict
from app.services.bkt_engine import ProductionBKTEngine
from app.services.cache_manager import CacheManager
from app.api.dependencies import get_current_user

router = APIRouter()

@router.post("/update", response_model=Dict)
async def update_mastery(concept_id: str, question_id: str, is_correct: bool, user=Depends(get_current_user)):
    cache = CacheManager()
    bkt_engine = ProductionBKTEngine(cache)
    result = await bkt_engine.update_mastery(
        student_id=user.id,
        concept_id=concept_id,
        question_id=question_id,
        is_correct=is_correct,
        response_time_ms=0
    )
    return result