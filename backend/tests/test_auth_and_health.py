"""Tests for health, authentication, and role-based authorization."""

from app.core.config import get_settings


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_signup_and_login_flow(client):
    signup_res = client.post(
        "/api/auth/signup",
        json={"email": "fan1@example.com", "password": "securepassword", "name": "Fan One"},
    )
    assert signup_res.status_code == 201
    data = signup_res.json()
    assert "token" in data
    assert data["user"]["email"] == "fan1@example.com"
    assert data["user"]["role"] == "fan"

    # Duplicate email rejected
    dup_res = client.post(
        "/api/auth/signup",
        json={"email": "fan1@example.com", "password": "securepassword", "name": "Fan One"},
    )
    assert dup_res.status_code == 409

    # Valid login
    login_res = client.post(
        "/api/auth/login",
        json={"email": "fan1@example.com", "password": "securepassword"},
    )
    assert login_res.status_code == 200
    assert login_res.json()["user"]["email"] == "fan1@example.com"


def test_invalid_credentials_rejected(client):
    client.post(
        "/api/auth/signup",
        json={"email": "fan2@example.com", "password": "correctpassword", "name": "Fan Two"},
    )
    res = client.post(
        "/api/auth/login",
        json={"email": "fan2@example.com", "password": "wrongpassword"},
    )
    assert res.status_code == 401


def test_role_based_authorization_on_admin_endpoints(client):
    # Public fan cannot access admin simulate endpoint
    fan_res = client.post(
        "/api/auth/signup",
        json={"email": "fan3@example.com", "password": "securepassword", "name": "Fan Three"},
    )
    fan_token = fan_res.json()["token"]

    unauth = client.post("/api/matches/demo/simulate")
    assert unauth.status_code == 401

    forbidden = client.post(
        "/api/matches/demo/simulate",
        headers={"Authorization": f"Bearer {fan_token}"},
    )
    assert forbidden.status_code == 403

    # Seeded admin can trigger simulate and view admin status
    settings = get_settings()
    admin_login = client.post(
        "/api/auth/login",
        json={"email": settings.admin_email, "password": settings.admin_password},
    )
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["token"]
    assert admin_login.json()["user"]["role"] == "admin"

    sim_res = client.post(
        "/api/matches/demo/simulate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert sim_res.status_code == 200
    assert sim_res.json()["status"] == "simulated"
    assert sim_res.json()["ball"]["seq"] == 1

    status_res = client.get(
        "/api/admin/status",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert status_res.status_code == 200
    assert status_res.json()["health"] == "ok"
