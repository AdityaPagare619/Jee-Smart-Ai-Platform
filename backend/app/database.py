"""
JEE Smart AI Platform - Database Connection Management
Production-ready async database with connection pooling
"""

import logging
from typing import AsyncGenerator
from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import QueuePool
import database
import structlog

from app.config import settings

logger = structlog.get_logger()

# Database URL and Engine Configuration
DATABASE_URL = settings.DATABASE_URL

# SQLAlchemy async engine with production optimizations
engine = create_async_engine(
    DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_POOL_OVERFLOW,
    pool_timeout=settings.DATABASE_POOL_TIMEOUT,
    pool_recycle=settings.DATABASE_POOL_RECYCLE,
    pool_pre_ping=True,
    poolclass=QueuePool,
    connect_args={
        "server_settings": {
            "application_name": "jee_smart_platform",
            "jit": "off"  # Disable JIT for better startup performance
        }
    }
)

# Session maker for dependency injection
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# databases library for raw queries (backward compatibility)
database = databases.Database(
    DATABASE_URL,
    min_size=5,
    max_size=settings.DATABASE_POOL_SIZE
)

# SQLAlchemy metadata and base model
metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s"
    }
)

Base = declarative_base(metadata=metadata)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for getting async database session
    Used in FastAPI route dependencies
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error("Database session error", exc_info=True, error=str(e))
            raise
        finally:
            await session.close()


async def init_database():
    """Initialize database connection and create tables"""
    try:
        logger.info("Initializing database connection")
        
        # Test connection
        async with engine.begin() as conn:
            # Check database connectivity
            result = await conn.execute("SELECT 1 as test")
            test_value = result.scalar()
            
            if test_value != 1:
                raise Exception("Database connectivity test failed")
            
            logger.info("Database connection established successfully")
            
            # Create tables (in production, use Alembic migrations)
            if settings.ENVIRONMENT == "development":
                await conn.run_sync(Base.metadata.create_all)
                logger.info("Database tables created successfully")
    
    except Exception as e:
        logger.error(
            "Database initialization failed",
            exc_info=True,
            error=str(e),
            database_url=DATABASE_URL[:50] + "..."
        )
        raise


async def close_database():
    """Close database connections"""
    try:
        logger.info("Closing database connections")
        
        # Close databases library connection
        if database.is_connected:
            await database.disconnect()
        
        # Close SQLAlchemy engine
        await engine.dispose()
        
        logger.info("Database connections closed successfully")
        
    except Exception as e:
        logger.error("Error closing database connections", exc_info=True, error=str(e))


async def check_database_health() -> dict:
    """
    Check database health for monitoring
    Returns connection status and basic metrics
    """
    try:
        async with async_session_maker() as session:
            # Basic connectivity test
            result = await session.execute("SELECT 1 as health_check")
            health_value = result.scalar()
            
            # Get connection pool status
            pool = engine.pool
            pool_status = {
                "size": pool.size(),
                "checked_in": pool.checkedin(),
                "checked_out": pool.checkedout(),
                "overflow": pool.overflow(),
                "invalid": pool.invalid()
            }
            
            # Get database version and basic stats
            db_info = await session.execute("""
                SELECT 
                    version() as db_version,
                    current_database() as db_name,
                    current_user as db_user
            """)
            
            db_details = db_info.fetchone()
            
            return {
                "status": "healthy" if health_value == 1 else "unhealthy",
                "pool_status": pool_status,
                "database_info": {
                    "version": db_details.db_version if db_details else "unknown",
                    "database": db_details.db_name if db_details else "unknown",
                    "user": db_details.db_user if db_details else "unknown"
                },
                "connection_url": DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else "masked"
            }
            
    except Exception as e:
        logger.error("Database health check failed", exc_info=True, error=str(e))
        return {
            "status": "unhealthy",
            "error": str(e),
            "connection_url": "connection_failed"
        }


# Database utility functions for common operations
async def execute_query(query: str, values: dict = None):
    """Execute raw SQL query safely"""
    async with async_session_maker() as session:
        try:
            result = await session.execute(query, values or {})
            await session.commit()
            return result
        except Exception as e:
            await session.rollback()
            logger.error("Query execution failed", query=query, error=str(e))
            raise


async def fetch_one(query: str, values: dict = None):
    """Fetch single row from database"""
    result = await execute_query(query, values)
    return result.fetchone()


async def fetch_all(query: str, values: dict = None):
    """Fetch all rows from database"""
    result = await execute_query(query, values)
    return result.fetchall()
