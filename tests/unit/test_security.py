import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.settings import get_settings
from app.main import create_app


def test_health_includes_security_headers(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_auth_login_rate_limit(db_session: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("RATE_LIMIT_AUTH", "2/minute")
    monkeypatch.setenv("RATE_LIMIT_DEFAULT", "100/minute")
    get_settings.cache_clear()

    app = create_app()

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as rate_limited_client:
        payload = {"email": "ratelimit@example.com", "password": "StrongPass123"}
        rate_limited_client.post("/api/v1/auth/register", json=payload)

        first = rate_limited_client.post("/api/v1/auth/login", json=payload)
        second = rate_limited_client.post("/api/v1/auth/login", json=payload)
        third = rate_limited_client.post("/api/v1/auth/login", json=payload)

        assert first.status_code == 200
        assert second.status_code == 200
        assert third.status_code == 429
        assert third.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
