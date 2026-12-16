from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models import RefreshSession, User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, TokenResponse, UserResponse

DUMMY_HASH = hash_password("dummy-password-not-used-for-login")


def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials or expired session.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def serialize_user(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        roles=sorted(role.name for role in user.roles),
    )


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)

    def register(self, data: RegisterRequest) -> UserResponse:
        if not settings.ALLOW_REGISTRATION:
            raise HTTPException(403, "Registration is disabled.")

        if not data.full_name.strip():
            raise HTTPException(422, "Full name is required.")

        if self.users.get_by_email(str(data.email)):
            raise HTTPException(409, "Email is already registered.")

        try:
            user = self.users.create(
                email=str(data.email),
                full_name=data.full_name,
                password_hash=hash_password(data.password),
                role_name="USER",
            )

            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(409, "Email is already registered.") from exc

        return serialize_user(user)

    def authenticate(self, email: str, password: str) -> User:
        user = self.users.get_by_email(email)

        password_hash = user.password_hash if user else DUMMY_HASH

        valid = verify_password(password, password_hash)

        if not user or not valid or not user.is_active:
            raise unauthorized()

        return user

    def issue_session(
        self,
        user: User,
        family_id: UUID | None = None,
        expires_at: datetime | None = None,
    ) -> tuple[TokenResponse, str, datetime]:

        family_id = family_id or uuid4()

        expires_at = expires_at or (
            datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_DAYS)
        )

        refresh_token = generate_refresh_token()

        session = RefreshSession(
            user_id=user.id,
            family_id=family_id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=expires_at,
        )

        self.db.add(session)
        self.db.flush()

        result = TokenResponse(
            access_token=create_access_token(user.id, family_id),
            expires_in=settings.ACCESS_TOKEN_MINUTES * 60,
            user=serialize_user(user),
        )

        self.db.commit()

        return result, refresh_token, expires_at

    def revoke_family(self, family_id: UUID) -> None:
        self.db.execute(
            update(RefreshSession)
            .where(
                RefreshSession.family_id == family_id,
                RefreshSession.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.now(timezone.utc))
        )

    def refresh(self, raw_token: str) -> tuple[TokenResponse, str, datetime]:

        session = self.db.scalar(
            select(RefreshSession)
            .where(RefreshSession.token_hash == hash_refresh_token(raw_token))
            .with_for_update()
        )

        if session is None:
            raise unauthorized()

        now = datetime.now(timezone.utc)

        if session.consumed_at is not None:
            self.revoke_family(session.family_id)
            self.db.commit()
            raise unauthorized()

        if session.revoked_at or session.expires_at <= now:
            raise unauthorized()

        user = self.users.get_by_id(session.user_id)

        if not user or not user.is_active:
            self.revoke_family(session.family_id)
            self.db.commit()
            raise unauthorized()

        session.consumed_at = now

        return self.issue_session(
            user,
            family_id=session.family_id,
            expires_at=session.expires_at,
        )

    def logout(self, raw_token: str) -> None:
        session = self.db.scalar(
            select(RefreshSession)
            .where(RefreshSession.token_hash == hash_refresh_token(raw_token))
            .with_for_update()
        )

        if session:
            self.revoke_family(session.family_id)
            self.db.commit()
