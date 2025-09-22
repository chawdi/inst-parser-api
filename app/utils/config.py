import os
from functools import lru_cache
from pydantic import BaseModel


class Settings(BaseModel):
    api_key: str = os.environ.get("API_KEY", "1970125243982422016chakiCR7")
    redis_url: str = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    cache_ttl_seconds: int = int(os.environ.get("CACHE_TTL_SECONDS", "420"))
    rate_limit_rpm: int = int(os.environ.get("RATE_LIMIT_RPM", "15"))
    log_level: str = os.environ.get("LOG_LEVEL", "INFO")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

