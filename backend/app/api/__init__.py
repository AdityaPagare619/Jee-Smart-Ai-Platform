# backend/app/api/__init__.py

"""
API package initialization for JEE Smart AI Platform
"""

from fastapi import APIRouter

router = APIRouter()

from .questions import router as questions_router
from .bkt import router as bkt_router
from .auth import router as auth_router

router.include_router(questions_router, prefix="/questions", tags=["questions"])
router.include_router(bkt_router, prefix="/bkt", tags=["bkt"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])