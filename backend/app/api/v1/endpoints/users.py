from fastapi import APIRouter, HTTPException

from app.api.v1.endpoints.auth import DatabaseSession
from app.core.dependencies import CurrentUser
from app.schemas.auth import ProfileUpdate, UserResponse
from app.services.auth_service import serialize_user

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get("/me", response_model=UserResponse)
def current_user(user: CurrentUser) -> UserResponse:
    return serialize_user(user)


@router.patch("/me", response_model=UserResponse)
def update_profile(
    data: ProfileUpdate,
    user: CurrentUser,
    db: DatabaseSession,
) -> UserResponse:

    if not data.full_name.strip():
        raise HTTPException(422, "Full name is required.")

    user.full_name = data.full_name.strip()

    db.commit()

    return serialize_user(user)
