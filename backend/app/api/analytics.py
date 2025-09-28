# backend/app/api/analytics.py

from fastapi import APIRouter, Depends
from typing import List, Dict
from app.services.analytics_service import AnalyticsService
from app.services.cache_manager import CacheManager
from app.api.dependencies import get_current_user
from app.schemas.analytics import StudentInsight, PerformanceMetrics

router = APIRouter()
analytics_service = AnalyticsService(CacheManager())

@router.get("/insights", response_model=List[StudentInsight])
async def get_insights(days_back: int = 30, user=Depends(get_current_user)):
    return await analytics_service.generate_student_insights(user.id, days_back)

@router.get("/metrics", response_model=PerformanceMetrics)
async def get_metrics(days_back: int = 30, user=Depends(get_current_user)):
    return await analytics_service.calculate_performance_metrics(user.id, days_back)