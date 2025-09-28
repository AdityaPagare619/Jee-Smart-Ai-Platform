"""
JEE Smart AI Platform - Configuration Management
Production-ready settings with environment variables
"""

import os
from typing import List, Optional
from pydantic import BaseSettings, validator


class Settings(BaseSettings):
    """Application configuration with validation"""
    
    # Application Info
    APP_NAME: str = "JEE Smart AI Platform"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "change-this-super-secret-key-in-production"
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # Database Configuration
    DATABASE_URL: str = "postgresql+asyncpg://jee_admin:secure_password_123@postgres:5432/jee_smart_platform"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_POOL_OVERFLOW: int = 30
    DATABASE_POOL_TIMEOUT: int = 30
    DATABASE_POOL_RECYCLE: int = 3600
    
    # Redis Configuration  
    REDIS_URL: str = "redis://redis:6379/0"
    CACHE_TTL_SECONDS: int = 3600
    REDIS_POOL_SIZE: int = 50
    
    # BKT Engine Configuration
    BKT_ENGINE_MODE: str = "ImprovedBKT"  # ImprovedBKT, BasicBKT
    MAX_QUESTION_POOL_SIZE: int = 1000
    BKT_LEARNING_RATE: float = 0.1
    BKT_GUESS_PROBABILITY: float = 0.25
    BKT_SLIP_PROBABILITY: float = 0.1
    BKT_PRIOR_KNOWLEDGE: float = 0.5
    
    # Spaced Repetition (SM-2) Configuration
    SM2_INITIAL_INTERVAL: int = 1
    SM2_INITIAL_REPETITION: int = 0
    SM2_INITIAL_EASINESS: float = 2.5
    SM2_MIN_EASINESS: float = 1.3
    
    # Security Configuration
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://frontend:3000"
    ]
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # Question Generation Configuration
    QUESTION_DIFFICULTY_LEVELS: List[str] = ["beginner", "intermediate", "advanced", "expert"]
    MAX_QUESTIONS_PER_SESSION: int = 50
    MIN_QUESTIONS_PER_CONCEPT: int = 5
    
    # Analytics Configuration
    ENABLE_ANALYTICS: bool = True
    ANALYTICS_BATCH_SIZE: int = 100
    ANALYTICS_FLUSH_INTERVAL: int = 300  # 5 minutes
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    ENABLE_REQUEST_LOGGING: bool = True
    
    # Performance Configuration
    MAX_CONCURRENT_USERS: int = 1000
    MAX_DB_CONNECTIONS: int = 50
    RESPONSE_TIMEOUT: int = 30
    
    @validator("ENVIRONMENT")
    def validate_environment(cls, v):
        allowed = ["development", "staging", "production"]
        if v not in allowed:
            raise ValueError(f"Environment must be one of {allowed}")
        return v
    
    @validator("LOG_LEVEL")
    def validate_log_level(cls, v):
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed:
            raise ValueError(f"Log level must be one of {allowed}")
        return v.upper()
    
    @validator("BKT_ENGINE_MODE")
    def validate_bkt_mode(cls, v):
        allowed = ["BasicBKT", "ImprovedBKT"]
        if v not in allowed:
            raise ValueError(f"BKT Engine mode must be one of {allowed}")
        return v
    
    @validator("ALLOWED_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("ALLOWED_HOSTS", pre=True)
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [host.strip() for host in v.split(",")]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()

# Development overrides
if settings.ENVIRONMENT == "development":
    settings.DEBUG = True
    settings.LOG_LEVEL = "DEBUG"
    settings.ENABLE_REQUEST_LOGGING = True

# Production security enhancements
elif settings.ENVIRONMENT == "production":
    settings.DEBUG = False
    settings.LOG_LEVEL = "WARNING"
    
    # Security validations for production
    if settings.SECRET_KEY == "change-this-super-secret-key-in-production":
        raise ValueError("SECRET_KEY must be changed in production!")
    
    if "localhost" in str(settings.ALLOWED_ORIGINS):
        settings.ALLOWED_ORIGINS = [origin for origin in settings.ALLOWED_ORIGINS 
                                   if "localhost" not in origin]


def get_database_url() -> str:
    """Get formatted database URL"""
    return settings.DATABASE_URL


def get_redis_url() -> str:
    """Get formatted Redis URL"""
    return settings.REDIS_URL


def is_development() -> bool:
    """Check if running in development mode"""
    return settings.ENVIRONMENT == "development"


def is_production() -> bool:
    """Check if running in production mode"""
    return settings.ENVIRONMENT == "production"
