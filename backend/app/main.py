"""
JEE Smart AI Platform - Main FastAPI Application
Production-ready backend with your validated BKT engine
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import structlog

from app.config import settings
from app.database import database, engine
from app.api.questions import router as questions_router
from app.api.bkt import router as bkt_router
from app.api.auth import router as auth_router
from app.services.cache_manager import cache_manager


# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("Starting JEE Smart AI Platform", version=settings.VERSION)
    
    # Initialize database connection
    await database.connect()
    logger.info("Database connected successfully")
    
    # Initialize Redis cache
    await cache_manager.initialize()
    logger.info("Redis cache initialized successfully")
    
    # Log startup configuration
    logger.info("Application configured", 
                environment=settings.ENVIRONMENT,
                database_url=settings.DATABASE_URL[:50] + "...",
                redis_url=settings.REDIS_URL[:50] + "...")
    
    yield
    
    # Cleanup on shutdown
    logger.info("Shutting down JEE Smart AI Platform")
    await database.disconnect()
    await cache_manager.close()
    logger.info("Application shutdown complete")


# Create FastAPI application with your research-driven architecture
app = FastAPI(
    title="JEE Smart AI Platform",
    description="Enterprise-grade Educational AI Platform with Advanced BKT Engine",
    version=settings.VERSION,
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
    lifespan=lifespan
)

# Security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# Performance monitoring middleware
@app.middleware("http")
async def performance_middleware(request: Request, call_next):
    """Monitor API performance and log metrics"""
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Calculate processing time
    process_time = time.time() - start_time
    
    # Log request metrics
    logger.info(
        "HTTP request processed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        process_time=f"{process_time:.4f}s",
        user_agent=request.headers.get("user-agent"),
        client_ip=request.client.host if request.client else None
    )
    
    # Add performance header
    response.headers["X-Process-Time"] = str(process_time)
    
    return response


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with structured logging"""
    logger.warning(
        "HTTP exception occurred",
        status_code=exc.status_code,
        detail=exc.detail,
        url=str(request.url),
        method=request.method
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "status_code": exc.status_code,
            "timestamp": time.time()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with structured logging"""
    logger.error(
        "Unhandled exception occurred",
        exc_info=True,
        url=str(request.url),
        method=request.method,
        exception_type=type(exc).__name__
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": "Internal server error",
            "status_code": 500,
            "timestamp": time.time()
        }
    )


# Health check endpoints
@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """Comprehensive health check for container orchestration"""
    try:
        # Check database connection
        await database.execute("SELECT 1")
        database_status = "healthy"
    except Exception as e:
        logger.error("Database health check failed", exc_info=True)
        database_status = "unhealthy"
    
    try:
        # Check Redis connection
        await cache_manager.ping()
        cache_status = "healthy"
    except Exception as e:
        logger.error("Cache health check failed", exc_info=True)
        cache_status = "unhealthy"
    
    health_status = {
        "status": "healthy" if database_status == "healthy" and cache_status == "healthy" else "unhealthy",
        "timestamp": time.time(),
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "services": {
            "database": database_status,
            "cache": cache_status
        }
    }
    
    return health_status


@app.get("/")
async def root():
    """Root endpoint with platform information"""
    return {
        "message": "JEE Smart AI Platform - Enterprise Educational Intelligence",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "features": [
            "Advanced BKT Engine with 80%+ accuracy",
            "Intelligent Question Selection", 
            "SM-2 Spaced Repetition",
            "Psychological Intelligence Integration",
            "Real-time Performance Analytics"
        ],
        "docs_url": "/docs" if settings.ENVIRONMENT == "development" else "Contact admin for API documentation"
    }


# Include API routers
app.include_router(
    questions_router,
    prefix="/api/v1/questions",
    tags=["Question Selection & Management"]
)

app.include_router(
    bkt_router,
    prefix="/api/v1/bkt",
    tags=["Bayesian Knowledge Tracing"]
)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication & Authorization"]
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.ENVIRONMENT == "development" else False,
        log_config="logging.conf"
    )
