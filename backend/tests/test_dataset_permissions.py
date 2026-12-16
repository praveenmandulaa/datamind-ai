from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from fastapi import HTTPException

from app.services.dataset_permissions import require_dataset_access


@pytest.fixture
def context():
    user = SimpleNamespace(id=uuid4())

    workspace = SimpleNamespace(
        id=uuid4(),
        owner_id=uuid4(),
    )

    db = Mock()

    return db, user, workspace


def test_owner_can_write(context):
    db, user, workspace = context

    workspace.owner_id = user.id
    db.get.return_value = workspace

    assert require_dataset_access(
        db,
        user,
        workspace.id,
        write=True,
    ) == "OWNER"


def test_editor_can_write(context):
    db, user, workspace = context

    member = SimpleNamespace(
        membership_role="EDITOR",
    )

    db.get.side_effect = [workspace, member]

    assert require_dataset_access(
        db,
        user,
        workspace.id,
        write=True,
    ) == "EDITOR"


def test_viewer_can_read(context):
    db, user, workspace = context

    member = SimpleNamespace(
        membership_role="VIEWER",
    )

    db.get.side_effect = [workspace, member]

    assert require_dataset_access(
        db,
        user,
        workspace.id,
    ) == "VIEWER"


def test_viewer_cannot_upload(context):
    db, user, workspace = context

    member = SimpleNamespace(
        membership_role="VIEWER",
    )

    db.get.side_effect = [workspace, member]

    with pytest.raises(HTTPException) as exc:
        require_dataset_access(
            db,
            user,
            workspace.id,
            write=True,
        )

    assert exc.value.status_code == 403


def test_editor_cannot_archive(context):
    db, user, workspace = context

    member = SimpleNamespace(
        membership_role="EDITOR",
    )

    db.get.side_effect = [workspace, member]

    with pytest.raises(HTTPException) as exc:
        require_dataset_access(
            db,
            user,
            workspace.id,
            owner_only=True,
        )

    assert exc.value.status_code == 403


def test_non_member_cannot_access(context):
    db, user, workspace = context

    db.get.side_effect = [workspace, None]

    with pytest.raises(HTTPException) as exc:
        require_dataset_access(
            db,
            user,
            workspace.id,
        )

    assert exc.value.status_code == 404


def test_missing_workspace(context):
    db, user, workspace = context

    db.get.return_value = None

    with pytest.raises(HTTPException) as exc:
        require_dataset_access(
            db,
            user,
            workspace.id,
        )

    assert exc.value.status_code == 404


def test_global_superadmin_does_not_bypass_membership(context):
    db, user, workspace = context

    user.roles = [
        SimpleNamespace(name="SUPERADMIN")
    ]

    db.get.side_effect = [workspace, None]

    with pytest.raises(HTTPException) as exc:
        require_dataset_access(
            db,
            user,
            workspace.id,
        )

    assert exc.value.status_code == 404