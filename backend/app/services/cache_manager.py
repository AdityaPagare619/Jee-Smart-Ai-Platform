"""
JEE Smart AI Platform - Redis Cache Manager
High-performance caching with intelligent TTL management
"""

import json
import pickle
import time
from typing import Any, Optional, Dict, List, Union
from datetime import datetime, timedelta
import redis.asyncio as redis
import structlog
from redis.asyncio.retry import Retry
from redis.backoff import ExponentialBackoff

from app.config import settings

logger = structlog.get_logger()


class CacheManager:
    """
    Production-ready Redis cache manager with:
    - Connection pooling
    - Automatic reconnection
    - Serialization handling
    - TTL management
    - Performance monitoring
    """
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.connection_pool: Optional[redis.ConnectionPool] = None
        self.is_connected = False
        
        # Cache statistics
        self.stats = {
            "hits": 0,
            "misses": 0,
            "errors": 0,
            "total_requests": 0
        }
        
        # Cache key prefixes for organization
        self.prefixes = {
            "bkt": "bkt:",
            "questions": "q:",
            "users": "u:",
            "sessions": "s:",
            "analytics": "a:",
            "temp": "t:"
        }
    
    async def initialize(self) -> bool:
        """Initialize Redis connection with retry logic"""
        try:
            # Create connection pool with production settings
            self.connection_pool = redis.ConnectionPool(
                host=settings.REDIS_URL.split('://')[1].split(':')[0],
                port=int(settings.REDIS_URL.split(':')[-1].split('/')[0]),
                db=int(settings.REDIS_URL.split('/')[-1]),
                max_connections=settings.REDIS_POOL_SIZE,
                retry_on_timeout=True,
                retry_on_error=[redis.ConnectionError, redis.TimeoutError],
                retry=Retry(ExponentialBackoff(), retries=3),
                socket_keepalive=True,
                socket_keepalive_options={}
            )
            
            # Create Redis client
            self.redis_client = redis.Redis(
                connection_pool=self.connection_pool,
                decode_responses=False  # Handle binary data
            )
            
            # Test connection
            await self.redis_client.ping()
            self.is_connected = True
            
            logger.info(
                "Redis cache manager initialized successfully",
                redis_url=settings.REDIS_URL[:20] + "...",
                pool_size=settings.REDIS_POOL_SIZE
            )
            
            return True
            
        except Exception as e:
            logger.error(
                "Failed to initialize Redis cache manager",
                exc_info=True,
                error=str(e),
                redis_url=settings.REDIS_URL[:20] + "..."
            )
            self.is_connected = False
            return False
    
    async def close(self):
        """Close Redis connections gracefully"""
        try:
            if self.redis_client:
                await self.redis_client.close()
            if self.connection_pool:
                await self.connection_pool.disconnect()
            
            self.is_connected = False
            logger.info("Redis cache manager closed successfully")
            
        except Exception as e:
            logger.error("Error closing Redis connections", exc_info=True, error=str(e))
    
    async def ping(self) -> bool:
        """Health check for Redis connection"""
        try:
            if not self.redis_client:
                return False
            
            result = await self.redis_client.ping()
            return result == b'PONG' or result is True
            
        except Exception as e:
            logger.warning("Redis ping failed", error=str(e))
            return False
    
    def _serialize_value(self, value: Any) -> bytes:
        """Serialize Python objects for Redis storage"""
        try:
            if isinstance(value, (str, int, float)):
                return json.dumps(value).encode('utf-8')
            else:
                return pickle.dumps(value)
        except Exception as e:
            logger.warning("Serialization failed", error=str(e), value_type=type(value).__name__)
            return pickle.dumps(value)
    
    def _deserialize_value(self, value: bytes) -> Any:
        """Deserialize Redis data back to Python objects"""
        try:
            # Try JSON first (more efficient)
            return json.loads(value.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            try:
                # Fall back to pickle
                return pickle.loads(value)
            except Exception as e:
                logger.warning("Deserialization failed", error=str(e))
                return None
    
    async def get(self, key: str, prefix: str = "temp") -> Optional[Any]:
        """Get value from cache with performance tracking"""
        if not self.is_connected or not self.redis_client:
            return None
        
        try:
            cache_key = self.prefixes.get(prefix, "") + key
            value = await self.redis_client.get(cache_key)
            
            self.stats["total_requests"] += 1
            
            if value is None:
                self.stats["misses"] += 1
                return None
            
            self.stats["hits"] += 1
            return self._deserialize_value(value)
            
        except Exception as e:
            self.stats["errors"] += 1
            logger.warning(
                "Cache get operation failed",
                error=str(e),
                key=key,
                prefix=prefix
            )
            return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: int = None,
        prefix: str = "temp"
    ) -> bool:
        """Set value in cache with TTL"""
        if not self.is_connected or not self.redis_client:
            return False
        
        try:
            cache_key = self.prefixes.get(prefix, "") + key
            serialized_value = self._serialize_value(value)
            
            if ttl is None:
                ttl = settings.CACHE_TTL_SECONDS
            
            result = await self.redis_client.setex(
                cache_key,
                ttl,
                serialized_value
            )
            
            return result is True
            
        except Exception as e:
            self.stats["errors"] += 1
            logger.warning(
                "Cache set operation failed",
                error=str(e),
                key=key,
                prefix=prefix,
                ttl=ttl
            )
            return False
    
    async def delete(self, key: str, prefix: str = "temp") -> bool:
        """Delete key from cache"""
        if not self.is_connected or not self.redis_client:
            return False
        
        try:
            cache_key = self.prefixes.get(prefix, "") + key
            result = await self.redis_client.delete(cache_key)
            return result > 0
            
        except Exception as e:
            logger.warning(
                "Cache delete operation failed",
                error=str(e),
                key=key,
                prefix=prefix
            )
            return False
    
    async def exists(self, key: str, prefix: str = "temp") -> bool:
        """Check if key exists in cache"""
        if not self.is_connected or not self.redis_client:
            return False
        
        try:
            cache_key = self.prefixes.get(prefix, "") + key
            result = await self.redis_client.exists(cache_key)
            return result > 0
            
        except Exception as e:
            logger.warning(
                "Cache exists check failed",
                error=str(e),
                key=key,
                prefix=prefix
            )
            return False
    
    async def get_many(self, keys: List[str], prefix: str = "temp") -> Dict[str, Any]:
        """Get multiple keys from cache efficiently"""
        if not self.is_connected or not self.redis_client or not keys:
            return {}
        
        try:
            cache_keys = [self.prefixes.get(prefix, "") + key for key in keys]
            values = await self.redis_client.mget(cache_keys)
            
            result = {}
            for i, (original_key, value) in enumerate(zip(keys, values)):
                if value is not None:
                    result[original_key] = self._deserialize_value(value)
            
            self.stats["total_requests"] += len(keys)
            self.stats["hits"] += len(result)
            self.stats["misses"] += len(keys) - len(result)
            
            return result
            
        except Exception as e:
            self.stats["errors"] += len(keys)
            logger.warning(
                "Cache get_many operation failed",
                error=str(e),
                key_count=len(keys),
                prefix=prefix
            )
            return {}
    
    async def set_many(
        self, 
        data: Dict[str, Any], 
        ttl: int = None,
        prefix: str = "temp"
    ) -> bool:
        """Set multiple keys in cache efficiently"""
        if not self.is_connected or not self.redis_client or not data:
            return False
        
        try:
            if ttl is None:
                ttl = settings.CACHE_TTL_SECONDS
            
            # Use pipeline for efficiency
            async with self.redis_client.pipeline(transaction=True) as pipe:
                for key, value in data.items():
                    cache_key = self.prefixes.get(prefix, "") + key
                    serialized_value = self._serialize_value(value)
                    pipe.setex(cache_key, ttl, serialized_value)
                
                await pipe.execute()
            
            return True
            
        except Exception as e:
            self.stats["errors"] += len(data)
            logger.warning(
                "Cache set_many operation failed",
                error=str(e),
                key_count=len(data),
                prefix=prefix,
                ttl=ttl
            )
            return False
    
    async def increment(self, key: str, amount: int = 1, prefix: str = "temp") -> Optional[int]:
        """Increment counter in cache"""
        if not self.is_connected or not self.redis_client:
            return None
        
        try:
            cache_key = self.prefixes.get(prefix, "") + key
            result = await self.redis_client.incrby(cache_key, amount)
            
            # Set TTL on first increment
            if result == amount:
                await self.redis_client.expire(cache_key, settings.CACHE_TTL_SECONDS)
            
            return result
            
        except Exception as e:
            logger.warning(
                "Cache increment operation failed",
                error=str(e),
                key=key,
                prefix=prefix,
                amount=amount
            )
            return None
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get cache performance statistics"""
        total = self.stats["total_requests"]
        hit_rate = (self.stats["hits"] / total * 100) if total > 0 else 0
        
        redis_info = {}
        if self.is_connected and self.redis_client:
            try:
                info = await self.redis_client.info()
                redis_info = {
                    "used_memory": info.get("used_memory_human", "unknown"),
                    "connected_clients": info.get("connected_clients", 0),
                    "total_commands_processed": info.get("total_commands_processed", 0),
                    "keyspace_hits": info.get("keyspace_hits", 0),
                    "keyspace_misses": info.get("keyspace_misses", 0)
                }
            except Exception:
                pass
        
        return {
            "connection_status": "connected" if self.is_connected else "disconnected",
            "statistics": self.stats,
            "hit_rate_percentage": round(hit_rate, 2),
            "redis_info": redis_info,
            "pool_size": settings.REDIS_POOL_SIZE
        }
    
    async def flush_all(self) -> bool:
        """Flush all cache data (use with caution)"""
        if not self.is_connected or not self.redis_client:
            return False
        
        try:
            await self.redis_client.flushall()
            logger.warning("All cache data flushed")
            return True
            
        except Exception as e:
            logger.error("Failed to flush cache", error=str(e))
            return False


# Global cache manager instance
cache_manager = CacheManager()


# Helper functions for common caching patterns
async def cache_bkt_state(user_id: str, concept_id: str, state_data: dict, ttl: int = 3600):
    """Cache BKT state for user-concept pair"""
    key = f"{user_id}:{concept_id}"
    return await cache_manager.set(key, state_data, ttl=ttl, prefix="bkt")


async def get_cached_bkt_state(user_id: str, concept_id: str) -> Optional[dict]:
    """Get cached BKT state"""
    key = f"{user_id}:{concept_id}"
    return await cache_manager.get(key, prefix="bkt")


async def cache_question_metadata(question_id: str, metadata: dict, ttl: int = 7200):
    """Cache question metadata"""
    return await cache_manager.set(question_id, metadata, ttl=ttl, prefix="questions")


async def get_cached_question_metadata(question_id: str) -> Optional[dict]:
    """Get cached question metadata"""
    return await cache_manager.get(question_id, prefix="questions")
