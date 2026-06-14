from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config.security import validate_security_settings
from app.config.settings import settings
from app.middleware.rate_limit import (
    GlobalRateLimitMiddleware,
    configure_rate_limiter,
    limiter,
    parse_rate_limit,
)
from app.middleware.security import RequestSizeLimitMiddleware, SecurityHeadersMiddleware
from app.routes_manager import RouterManager
from app.utils.handler import register_exception_handlers


@asynccontextmanager
async def lifespan(_: FastAPI):
    validate_security_settings()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        version="0.1.0",
        lifespan=lifespan,
    )

    configure_rate_limiter()
    app.state.limiter = limiter

    if settings.is_production and settings.trusted_hosts:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestSizeLimitMiddleware)

    if settings.rate_limit_enabled:
        max_requests, window_seconds = parse_rate_limit(settings.rate_limit_default)
        app.add_middleware(GlobalRateLimitMiddleware, max_requests, window_seconds)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept"],
    )

    RouterManager(app).register_routers()
    register_exception_handlers(app)

    @app.get("/health", tags=["Health"])
    async def health_check() -> dict[str, bool | str]:
        return {
            "status": True,
            "message": "SNF Tracking API is running",
        }

    return app


app = create_app()
