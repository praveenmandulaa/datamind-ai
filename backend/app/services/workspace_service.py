from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import User, Workspace, WorkspaceMember


def authorize_workspace(
    db: Session,
    user: User,
    workspace_id: UUID,
    allowed_roles: tuple[str, ...] = ("OWNER", "EDITOR", "VIEWER"),
) -> Workspace:

    workspace = db.get(Workspace, workspace_id)

    if workspace is None:
        raise HTTPException(404, "Workspace not found.")

    if workspace.owner_id == user.id:
        return workspace

    membership = db.get(
        WorkspaceMember,
        (workspace_id, user.id),
    )

    if membership is None or membership.membership_role not in allowed_roles:
        raise HTTPException(404, "Workspace not found.")

    return workspace
