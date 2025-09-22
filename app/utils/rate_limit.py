import time
from fastapi import HTTPException, status, Request
from app.utils.redis_client import get_redis
from app.utils.config import get_settings


async def enforce_rate_limit(request: Request) -> None:
    settings = get_settings()
    r = get_redis()
    identifier = request.headers.get("x-api-key") or request.client.host
    window_seconds = 60
    max_requests = settings.rate_limit_rpm
    key = f"ratelimit:{identifier}:{int(time.time() // window_seconds)}"
    current = await r.incr(key)
    if current == 1:
        await r.expire(key, window_seconds)
    if current > max_requests:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")

