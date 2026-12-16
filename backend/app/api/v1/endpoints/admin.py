from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.v1.endpoints.auth import DatabaseSession
from app.core.dependencies import require_roles
from app.models import User
from app.schemas.auth import UserResponse
from app.services.auth_service import serialize_user

router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


@router.get("/users", response_model=list[UserResponse])
def list_users(
    db: DatabaseSession,
    admin: Annotated[
        User,
        Depends(require_roles("ADMIN", "SUPERADMIN")),
    ],
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
):

    users = db.scalars(
        select(User)
        .options(selectinload(User.roles))
        .order_by(User.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    return [serialize_user(user) for user in users]


@router.get("/superadmin")
def superadmin_access(
    user: Annotated[
        User,
        Depends(require_roles("SUPERADMIN")),
    ],
):
    return {
        "message": "Superadmin access granted.",
        "user": user.email,
    }
