import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_AUTH_INTEGRATION") != "1",
    reason="Authentication integration tests are disabled",
)


@pytest.fixture
def client():
    assert settings.DB_NAME == "datamind_ai_test", (
        "Authentication tests require the isolated test database."
    )

    with TestClient(
        app,
        base_url="http://127.0.0.1",
    ) as test_client:
        yield test_client


def register_user(client):
    data = {
        "email": f"test-{uuid4().hex}@example.com",
        "full_name": "Integration Test User",
        "password": "TestPassword123!",
    }

    response = client.post(
        "/api/v1/auth/register",
        json=data,
    )

    assert response.status_code == 201
    assert response.json()["roles"] == ["USER"]

    return data


def login_user(client, data):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": data["email"],
            "password": data["password"],
        },
    )

    assert response.status_code == 200

    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_registration(client):
    register_user(client)


def test_duplicate_registration(client):
    data = register_user(client)

    response = client.post(
        "/api/v1/auth/register",
        json=data,
    )

    assert response.status_code == 409


def test_login_and_profile(client):
    data = register_user(client)
    headers = login_user(client, data)

    response = client.get(
        "/api/v1/auth/me",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["email"] == data["email"]


def test_invalid_login(client):
    data = register_user(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": data["email"],
            "password": "wrong-password",
        },
    )

    assert response.status_code == 401


def test_unauthenticated_profile(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_refresh_rotation(client):
    data = register_user(client)
    login_user(client, data)

    old_token = client.cookies.get("datamind_refresh")

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 200

    new_token = client.cookies.get("datamind_refresh")

    assert old_token != new_token


def test_refresh_replay_revokes_family(client):
    data = register_user(client)
    login_user(client, data)

    old_token = client.cookies.get("datamind_refresh")

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 200

    access_token = response.json()["access_token"]

    with TestClient(app) as replay_client:
        replay = replay_client.post(
            "/api/v1/auth/refresh",
            headers={"Cookie": f"datamind_refresh={old_token}"},
        )

        assert replay.status_code == 401

    profile = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert profile.status_code == 401


def test_logout_revokes_access(client):
    data = register_user(client)
    headers = login_user(client, data)

    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 200

    profile = client.get(
        "/api/v1/auth/me",
        headers=headers,
    )

    assert profile.status_code == 401


def test_user_cannot_access_admin(client):
    data = register_user(client)
    headers = login_user(client, data)

    response = client.get(
        "/api/v1/admin/users",
        headers=headers,
    )

    assert response.status_code == 403


def test_workspace_creation(client):
    data = register_user(client)
    headers = login_user(client, data)

    response = client.post(
        "/api/v1/workspaces",
        headers=headers,
        json={
            "name": "Test Workspace",
            "slug": f"workspace-{uuid4().hex}",
        },
    )

    assert response.status_code == 201


def test_workspace_isolation(client):
    owner = register_user(client)
    owner_headers = login_user(client, owner)

    response = client.post(
        "/api/v1/workspaces",
        headers=owner_headers,
        json={
            "name": "Private Workspace",
            "slug": f"private-{uuid4().hex}",
        },
    )

    assert response.status_code == 201

    workspace_id = response.json()["id"]

    other_user = register_user(client)
    other_headers = login_user(client, other_user)

    response = client.get(
        f"/api/v1/workspaces/{workspace_id}",
        headers=other_headers,
    )

    assert response.status_code == 404


def test_untrusted_origin(client):
    response = client.post(
        "/api/v1/auth/login",
        headers={"Origin": "https://untrusted.example"},
        json={
            "email": "user@example.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 403


def test_profile_update(client):
    data = register_user(client)
    headers = login_user(client, data)

    response = client.patch(
        "/api/v1/users/me",
        headers=headers,
        json={"full_name": "Updated Test Name"},
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Test Name"


def test_refresh_cookie_security(client):
    data = register_user(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": data["email"],
            "password": data["password"],
        },
    )

    cookie = response.headers["set-cookie"].lower()

    assert "httponly" in cookie
    assert "samesite=strict" in cookie
