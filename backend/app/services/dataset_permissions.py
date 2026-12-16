from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.workspace import Workspace, WorkspaceMember
from app.models.user import User


def require_dataset_access(
    db: Session,
    user: User,
    workspace_id: UUID,
    write: bool = False,
    owner_only: bool = False,
) -> str:

    workspace = db.get(Workspace, workspace_id)

    if workspace is None:
        raise HTTPException(404, "Workspace not found.")

    if workspace.owner_id == user.id:
        return "OWNER"

    member = db.get(
        WorkspaceMember,
        (workspace_id, user.id),
    )

    if member is None:
        raise HTTPException(404, "Workspace not found.")

    role = member.membership_role

    if owner_only and role != "OWNER":
        raise HTTPException(
            403,
            "Workspace owner permission required.",
        )

    if write and role not in {"OWNER", "EDITOR"}:
        raise HTTPException(
            403,
            "Dataset editing permission required.",
        )

    return role