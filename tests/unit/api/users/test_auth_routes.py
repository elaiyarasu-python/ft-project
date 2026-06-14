"""refresh token flow"""

from fastapi.testclient import TestClient


def test_register_login_refresh_and_me_flow(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "password": "StrongPass123",
            "first_name": "Jane",
            "last_name": "Smith",
        },
    )

    assert register_response.status_code == 201
    register_body = register_response.json()
    assert register_body["status"] is True
    assert "refresh_token" in register_body["result"]
    assert "access_token" in register_body["result"]
    refresh_token = register_body["result"]["refresh_token"]

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "StrongPass123"},
    )

    assert login_response.status_code == 200
    assert login_response.json()["result"]["token_type"] == "bearer"
    assert "refresh_token" in login_response.json()["result"]

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert refresh_response.status_code == 200
    refreshed = refresh_response.json()["result"]
    assert refreshed["access_token"]
    assert refreshed["refresh_token"]
    assert refreshed["refresh_token"] != refresh_token

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {refreshed['access_token']}"},
    )

    assert me_response.status_code == 200
    assert me_response.json()["result"]["email"] == "user@example.com"


def test_login_rejects_invalid_password(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "StrongPass123"},
    )

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["status"] is False

