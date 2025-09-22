from typing import Optional
import redis.asyncio as redis
from app.utils.config import get_settings


_redis: Optional[redis.Redis] = None


async def init_redis() -> None:
    global _redis
    settings = get_settings()
    _redis = redis.from_url(settings.redis_url, decode_responses=True)


async def close_redis() -> None:
    global _redis
    if _redis is not None:
        await _redis.aclose()
        _redis = None


def get_redis() -> redis.Redis:
    assert _redis is not None, "Redis is not initialized"
    return _redis

