from app.config.settings import settings


def validate_security_settings() -> None:
    if settings.is_production and settings.jwt_secret_key == "replace-with-a-secure-secret":
        raise RuntimeError("JWT_SECRET_KEY must be configured for production environments")

    if settings.is_production and settings.debug:
        raise RuntimeError("DEBUG must be disabled in production environments")

    if settings.is_production and "*" in settings.cors_origins:
        raise RuntimeError("Wildcard CORS origins are not allowed in production environments")
