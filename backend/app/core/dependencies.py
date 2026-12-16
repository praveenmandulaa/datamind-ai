from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import RefreshSession, User
from app.repositories.user_repository import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:

    unauthorized = HTTPException(
        status_code=401,
        detail="Authentication required.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)

        user_id = UUID(payload["sub"])
        family_id = UUID(payload["sid"])

    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise unauthorized from exc

    active_session = db.scalar(
        select(RefreshSession.id)
        .where(
            RefreshSession.user_id == user_id,
            RefreshSession.family_id == family_id,
            RefreshSession.revoked_at.is_(None),
            RefreshSession.consumed_at.is_(None),
            RefreshSession.expires_at > datetime.now(timezone.utc),
        )
        .limit(1)
    )

    if active_session is None:
        raise unauthorized

    user = UserRepository(db).get_by_id(user_id)

    if user is None or not user.is_active:
        raise unauthorized

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed_roles: str):
    def dependency(user: CurrentUser) -> User:
        roles = {role.name for role in user.roles}

        if not roles.intersection(allowed_roles):
            raise HTTPException(403, "Insufficient permissions.")

        return user

    return dependency
