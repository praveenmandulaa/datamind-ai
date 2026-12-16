from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from app.api.v1.endpoints.auth import DatabaseSession
from app.core.dependencies import CurrentUser
from app.models import Workspace, WorkspaceMember
from app.schemas.workspace import WorkspaceCreate, WorkspaceResponse
from app.services.workspace_service import authorize_workspace

router = APIRouter(
    prefix="/workspaces",
    tags=["Workspaces"],
)


@router.post(
    "",
    response_model=WorkspaceResponse,
    status_code=201,
)
def create_workspace(
    data: WorkspaceCreate,
    user: CurrentUser,
    db: DatabaseSession,
):

    if not data.name.strip():
        raise HTTPException(422, "Workspace name is required.")

    workspace = Workspace(
        name=data.name.strip(),
        slug=data.slug,
        description=data.description,
        owner_id=user.id,
    )

    try:
        db.add(workspace)
        db.flush()

        db.add(
            WorkspaceMember(
                workspace_id=workspace.id,
                user_id=user.id,
                membership_role="OWNER",
            )
        )

        db.commit()

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Workspace slug already exists.") from exc

    return workspace


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(
    user: CurrentUser,
    db: DatabaseSession,
):
    membership_ids = select(WorkspaceMember.workspace_id).where(
        WorkspaceMember.user_id == user.id
    )

    statement = (
        select(Workspace)
        .where(
            or_(
                Workspace.owner_id == user.id,
                Workspace.id.in_(membership_ids),
            )
        )
        .order_by(Workspace.created_at.desc())
    )

    return db.scalars(statement).all()


@router.get(
    "/{workspace_id}",
    response_model=WorkspaceResponse,
)
def get_workspace(
    workspace_id: UUID,
    user: CurrentUser,
    db: DatabaseSession,
):
    return authorize_workspace(
        db,
        user,
        workspace_id,
    )
