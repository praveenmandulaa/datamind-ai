from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import CurrentUser
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import AuthService, serialize_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

COOKIE_NAME = "datamind_refresh"
COOKIE_PATH = f"{settings.API_V1_PREFIX}/auth"

DatabaseSession = Annotated[Session, Depends(get_db)]


def require_trusted_origin(request: Request) -> None:
    origin = request.headers.get("origin")

    if origin and origin not in settings.CORS_ORIGINS:
        raise HTTPException(403, "Untrusted request origin.")

    if request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403, "Cross-site request denied.")


def set_refresh_cookie(
    response: Response,
    token: str,
    expires_at: datetime,
) -> None:

    remaining = int((expires_at - datetime.now(timezone.utc)).total_seconds())

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=max(0, remaining),
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="strict",
        path=COOKIE_PATH,
    )

    response.headers["Cache-Control"] = "no-store"


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=COOKIE_NAME,
        path=COOKIE_PATH,
        secure=settings.COOKIE_SECURE,
        httponly=True,
        samesite="strict",
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
)
def register(
    data: RegisterRequest,
    db: DatabaseSession,
) -> UserResponse:

    return AuthService(db).register(data)


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> TokenResponse:

    require_trusted_origin(request)

    service = AuthService(db)

    user = service.authenticate(
        str(data.email),
        data.password,
    )

    previous_token = request.cookies.get(COOKIE_NAME)

    if previous_token:
        service.logout(previous_token)

    result, refresh_token, expires_at = service.issue_session(user)

    set_refresh_cookie(
        response,
        refresh_token,
        expires_at,
    )

    return result


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> TokenResponse:

    require_trusted_origin(request)

    raw_token = request.cookies.get(COOKIE_NAME)

    if not raw_token:
        raise HTTPException(401, "Refresh session is missing.")

    result, refresh_token, expires_at = AuthService(db).refresh(raw_token)

    set_refresh_cookie(
        response,
        refresh_token,
        expires_at,
    )

    return result


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> MessageResponse:

    require_trusted_origin(request)

    raw_token = request.cookies.get(COOKIE_NAME)

    if raw_token:
        AuthService(db).logout(raw_token)

    clear_refresh_cookie(response)

    response.headers["Cache-Control"] = "no-store"

    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserResponse)
def authenticated_user(user: CurrentUser) -> UserResponse:
    return serialize_user(user)
