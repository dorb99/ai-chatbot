"""FastAPI application - modular AI chatbot platform."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import chat, health
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    # Redis init happens in _register_addons via init_redis
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="AI Chatbot API",
        description="Modular chatbot platform - add MongoDB, Auth, Redis as addons.",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Core routes (always present)
    app.include_router(health.router)
    app.include_router(chat.router)

    # Addons register themselves when enabled (see addons/__init__.py)
    _register_addons(app)

    return app


def _register_addons(app: FastAPI) -> None:
    """Register optional addon routes and dependencies."""
    if settings.MONGODB_ENABLED:
        from app.addons.mongodb import init_mongodb, register_mongodb_routes

        init_mongodb(app)
        register_mongodb_routes(app)

    if settings.AUTH_ENABLED:
        if not settings.MONGODB_ENABLED:
            raise RuntimeError("Auth addon requires MongoDB. Set MONGODB_ENABLED=true.")
        from app.addons.auth import register_auth_routes

        register_auth_routes(app)

    if settings.REDIS_ENABLED:
        from app.addons.redis import init_redis

        init_redis(app)


app = create_app()
