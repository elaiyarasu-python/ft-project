from collections import defaultdict, deque
from collections.abc import Awaitable, Callable
from time import time

from fastapi import Request
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, Response

from app.utils.response_schema import error_response

limiter = Limiter(key_func=get_remote_address, enabled=False)

_PERIOD_SECONDS = {
    "second": 1,
    "minute": 60,
    "hour": 3600,
    "day": 86400,
}


def parse_rate_limit(value: str) -> tuple[int, int]:
    amount_raw, unit_raw = value.split("/", maxsplit=1)
    unit = unit_raw.strip().lower().rstrip("s")
    if unit not in _PERIOD_SECONDS:
        raise ValueError(f"Unsupported rate limit period: {unit_raw}")
    return int(amount_raw.strip()), _PERIOD_SECONDS[unit]


def rate_limit_exceeded_handler(request: Request, exc: Exception) -> JSONResponse:
    detail = getattr(exc, "detail", "Too many requests")
    response = JSONResponse(
        status_code=429,
        content=error_response(
            message="Too many requests. Please try again later.",
            error={"code": "RATE_LIMIT_EXCEEDED", "detail": str(detail)},
        ),
    )
    headers = getattr(exc, "headers", None)
    if headers:
        for key, value in headers.items():
            response.headers[key] = value
    return response


def configure_rate_limiter() -> None:
    from app.config.settings import get_settings

    settings = get_settings()
    limiter.enabled = settings.rate_limit_enabled
    limiter._default_limits = []
    limiter._rate_limit_exceeded_handler = rate_limit_exceeded_handler


def apply_auth_rate_limit(func):
    from app.config.settings import get_settings

    settings = get_settings()
    return limiter.limit(settings.rate_limit_auth)(func)


class GlobalRateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int, window_seconds: int) -> None:
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.path == "/health":
            return await call_next(request)

        client_ip = get_remote_address(request)
        now = time()
        hits = self._hits[client_ip]

        while hits and now - hits[0] > self.window_seconds:
            hits.popleft()

        if len(hits) >= self.max_requests:
            return rate_limit_exceeded_handler(
                request,
                RateLimitExceeded("Global rate limit exceeded"),
            )

        hits.append(now)
        return await call_next(request)
