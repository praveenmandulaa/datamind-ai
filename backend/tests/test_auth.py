from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4

import jwt
import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.config import settings
from app.core.dependencies import require_roles
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.schemas.auth import RegisterRequest


def test_argon2_hash():
    hashed = hash_password("TestPassword123!")
    assert hashed.startswith("$argon2id$")


def test_correct_password():
    hashed = hash_password("TestPassword123!")
    assert verify_password("TestPassword123!", hashed)


def test_wrong_password():
    hashed = hash_password("TestPassword123!")
    assert not verify_password("incorrect", hashed)


def test_unique_password_salts():
    assert hash_password("TestPassword123!") != hash_password("TestPassword123!")


def test_access_token():
    user_id = uuid4()
    session_id = uuid4()

    token = create_access_token(user_id, session_id)
    payload = decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["sid"] == str(session_id)
    assert payload["type"] == "access"


def test_expired_token():
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "sid": str(uuid4()),
            "jti": str(uuid4()),
            "type": "access",
            "iss": settings.JWT_ISSUER,
            "aud": settings.JWT_AUDIENCE,
            "iat": now - timedelta(minutes=20),
            "exp": now - timedelta(minutes=5),
        },
        settings.JWT_SECRET.get_secret_value(),
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")


def test_invalid_signature():
    token = create_access_token(uuid4(), uuid4())

    payload = jwt.decode(
        token,
        options={"verify_signature": False},
    )

    forged = jwt.encode(
        payload,
        "a-different-secret-that-is-long-enough",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(forged)


def test_refresh_tokens_unique():
    assert generate_refresh_token() != generate_refresh_token()


def test_refresh_token_hash():
    token = generate_refresh_token()
    hashed = hash_refresh_token(token)

    assert len(hashed) == 64
    assert token != hashed
    assert hashed == hash_refresh_token(token)


def test_registration_short_password():
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="user@example.com",
            full_name="Test User",
            password="short",
        )


def test_registration_invalid_email():
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="not-an-email",
            full_name="Test User",
            password="TestPassword123!",
        )


def test_registration_cannot_set_role():
    data = RegisterRequest(
        email="user@example.com",
        full_name="Test User",
        password="TestPassword123!",
        roles=["SUPERADMIN"],
    )

    assert "roles" not in data.model_dump()


def test_admin_role_allowed():
    user = SimpleNamespace(roles=[SimpleNamespace(name="ADMIN")])

    dependency = require_roles("ADMIN", "SUPERADMIN")

    assert dependency(user) is user


def test_normal_user_denied():
    user = SimpleNamespace(roles=[SimpleNamespace(name="USER")])

    dependency = require_roles("ADMIN", "SUPERADMIN")

    with pytest.raises(HTTPException) as error:
        dependency(user)

    assert error.value.status_code == 403


def test_superadmin_role_allowed():
    user = SimpleNamespace(roles=[SimpleNamespace(name="SUPERADMIN")])

    assert require_roles("SUPERADMIN")(user) is user
