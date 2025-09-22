from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.utils.config import Settings, get_settings
from app.utils.logger import configure_logging
from app.utils.redis_client import init_redis, close_redis
from app.middleware.request_logger import RequestLoggingMiddleware
from app.routes.instagram import router as instagram_router


def create_app() -> FastAPI:
    settings: Settings = get_settings()
    configure_logging(settings)

    app = FastAPI(title="Instagram Parser API", version="0.1.0", debug=True)

    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"]
    )

    app.include_router(instagram_router, prefix="/api")

    @app.on_event("startup")
    async def on_startup() -> None:
        await init_redis()

    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        await close_redis()

    return app


app = create_app()

