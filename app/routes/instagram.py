from fastapi import APIRouter, Depends, HTTPException
from fastapi import Request
from app.utils.auth import require_api_key
from app.utils.rate_limit import enforce_rate_limit
from app.utils.cache import cache_get, cache_set
from app.services.instagram_parser import get_profile, ProfilePrivateError, ProfileNotFoundError
import logging


router = APIRouter(prefix="/instagram", tags=["instagram"])


@router.get("/{username}")
async def fetch_instagram_profile(username: str, request: Request, _: None = Depends(require_api_key)):
    await enforce_rate_limit(request)
    cache_key = f"ig:profile:{username}"
    cached = await cache_get(cache_key)
    if cached is not None:
        return cached
    try:
        data = await get_profile(username)
        await cache_set(cache_key, data)
        return data
    except ProfilePrivateError:
        raise HTTPException(status_code=403, detail={"error": "Profile is private"})
    except ProfileNotFoundError:
        raise HTTPException(status_code=404, detail={"error": "User not found"})
    except HTTPException:
        raise
    except Exception as e:
        logging.exception("Unexpected error fetching Instagram profile")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

