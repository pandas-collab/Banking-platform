"""Redis connection and caching utilities."""
import redis
from typing import Optional, Any
import pickle
from app.core.config import settings


class RedisClient:
    """Redis client wrapper with caching utilities."""

    def __init__(self):
        self.redis_client = redis.from_url(
            settings.redis_url,
            decode_responses=False,
            encoding='utf-8'
        )

    async def get(self, key: str) -> Optional[Any]:
        """Get value from Redis."""
        try:
            value = self.redis_client.get(key)
            if value:
                return pickle.loads(value)
            return None
        except Exception:
            return None

    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        """Set value in Redis with expiration."""
        try:
            serialized_value = pickle.dumps(value)
            return self.redis_client.setex(key, expire, serialized_value)
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from Redis."""
        try:
            return bool(self.redis_client.delete(key))
        except Exception:
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis."""
        try:
            return bool(self.redis_client.exists(key))
        except Exception:
            return False

    def get_client(self) -> redis.Redis:
        """Get raw Redis client."""
        return self.redis_client


# Global Redis client instance
redis_client = RedisClient()


async def cache_get(key: str) -> Optional[Any]:
    """Get cached value."""
    return await redis_client.get(key)


async def cache_set(key: str, value: Any, expire: int = 3600) -> bool:
    """Set cached value."""
    return await redis_client.set(key, value, expire)


async def cache_delete(key: str) -> bool:
    """Delete cached value."""
    return await redis_client.delete(key)
