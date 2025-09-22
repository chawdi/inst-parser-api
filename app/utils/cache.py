import json
from typing import Any, Optional
from app.utils.redis_client import get_redis
from app.utils.config import get_settings


async def cache_get(key: str) -> Optional[Any]:
    r = get_redis()
    data = await r.get(key)
    if data is None:
        return None
    try:
        return json.loads(data)
    except Exception:
        return None


async def cache_set(key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
    r = get_redis()
    settings = get_settings()
    ttl = ttl_seconds if ttl_seconds is not None else settings.cache_ttl_seconds
    await r.set(key, json.dumps(value), ex=ttl)

