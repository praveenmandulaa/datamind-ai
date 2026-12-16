import hashlib

from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
)

from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from app.api.v1.endpoints.auth import DatabaseSession
from app.core.dependencies import CurrentUser

from app.models.dataset import Dataset, DatasetVersion

from app.repositories.dataset_repository import DatasetRepository

from app.schemas.dataset import (
    DatasetResponse,
    DatasetUpdate,
)

from app.services.dataset_permissions import require_dataset_access
from app.services.dataset_ingestion import ingest_dataset
from app.services.dataset_preview import preview_dataset

from app.services.dataset_reader import (
    read_dataset,
    DatasetValidationError,
)

from app.services.dataset_storage import (
    resolve_storage_path,
    delete_dataset_file,
    DatasetStorageError,
)


router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"],
)


def calculate_checksum(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as source:
        while chunk := source.read(1024 * 1024):
            digest.update(chunk)

    return digest.hexdigest()


def authorized_dataset(
    dataset_id,
    user,
    db,
    write=False,
    owner_only=False,
):
    repository = DatasetRepository(db)
    dataset = repository.get(dataset_id)

    if dataset is None or dataset.status == "ARCHIVED":
        raise HTTPException(404, "Dataset not found.")

    require_dataset_access(
        db,
        user,
        dataset.workspace_id,
        write=write,
        owner_only=owner_only,
    )

    return dataset


@router.post(
    "",
    response_model=DatasetResponse,
    status_code=201,
)
async def upload_dataset(
    user: CurrentUser,
    db: DatabaseSession,
    workspace_id: Annotated[UUID, Form()],
    name: Annotated[str, Form(min_length=1, max_length=200)],
    file: Annotated[UploadFile, File()],
    description: Annotated[
        str | None,
        Form(max_length=2000),
    ] = None,
):
    require_dataset_access(
        db,
        user,
        workspace_id,
        write=True,
    )

    name = name.strip()

    if not name:
        raise HTTPException(422, "Dataset name is required.")

    metadata = None

    try:
        metadata = await ingest_dataset(file)

        if len(metadata["original_filename"]) > 255:
            raise DatasetValidationError(
                "Filename exceeds 255 characters."
            )

        profile = metadata["profile"]

        checksum = await run_in_threadpool(
            calculate_checksum,
            resolve_storage_path(metadata["storage_key"]),
        )

        dataset = Dataset(
            workspace_id=workspace_id,
            created_by=user.id,
            name=name,
            description=description,
            source_type=metadata["file_type"].upper(),
            status="READY",
        )

        db.add(dataset)
        db.flush()

        version = DatasetVersion(
            dataset_id=dataset.id,
            version_number=1,
            original_filename=metadata["original_filename"],
            storage_path=metadata["storage_key"],
            file_format=metadata["file_type"].upper(),
            file_size_bytes=metadata["file_size"],
            row_count=metadata["row_count"],
            column_count=metadata["column_count"],
            checksum=checksum,
            schema_json={
                "columns": [
                    {
                        "name": column["name"],
                        "data_type": column["data_type"],
                    }
                    for column in profile["columns"]
                ]
            },
            statistics_json=profile,
        )

        db.add(version)
        db.commit()

    except (DatasetStorageError, DatasetValidationError) as exc:
        db.rollback()

        if metadata:
            delete_dataset_file(metadata["storage_key"])

        raise HTTPException(422, str(exc)) from exc

    except IntegrityError as exc:
        db.rollback()

        if metadata:
            delete_dataset_file(metadata["storage_key"])

        raise HTTPException(
            409,
            "Dataset name already exists or conflicts with existing data.",
        ) from exc

    except Exception:
        db.rollback()

        if metadata:
            delete_dataset_file(metadata["storage_key"])

        raise

    finally:
        await file.close()

    return DatasetRepository(db).serialize(dataset)


@router.get("", response_model=list[DatasetResponse])
def list_datasets(
    workspace_id: UUID,
    user: CurrentUser,
    db: DatabaseSession,
):
    require_dataset_access(db, user, workspace_id)

    repository = DatasetRepository(db)

    return [
        repository.serialize(dataset)
        for dataset in repository.list_by_workspace(workspace_id)
    ]


@router.get(
    "/{dataset_id}",
    response_model=DatasetResponse,
)
def get_dataset(
    dataset_id: UUID,
    user: CurrentUser,
    db: DatabaseSession,
):
    dataset = authorized_dataset(dataset_id, user, db)

    return DatasetRepository(db).serialize(dataset)


@router.get("/{dataset_id}/profile")
def get_dataset_profile(
    dataset_id: UUID,
    user: CurrentUser,
    db: DatabaseSession,
):
    dataset = authorized_dataset(dataset_id, user, db)

    version = DatasetRepository(db).latest_version(dataset.id)

    if version is None:
        raise HTTPException(404, "Dataset version not found.")

    return version.statistics_json


@router.get("/{dataset_id}/preview")
def get_dataset_preview(
    dataset_id: UUID,
    user: CurrentUser,
    db: DatabaseSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    dataset = authorized_dataset(dataset_id, user, db)

    version = DatasetRepository(db).latest_version(dataset.id)

    if version is None:
        raise HTTPException(404, "Dataset version not found.")

    path = resolve_storage_path(version.storage_path)

    if not path.is_file():
        raise HTTPException(404, "Dataset file unavailable.")

    try:
        dataframe = read_dataset(path)

        return preview_dataset(
            dataframe,
            page=page,
            page_size=page_size,
        )

    except DatasetValidationError as exc:
        raise HTTPException(
            422,
            "Unable to read dataset.",
        ) from exc


@router.patch(
    "/{dataset_id}",
    response_model=DatasetResponse,
)
def update_dataset(
    dataset_id: UUID,
    data: DatasetUpdate,
    user: CurrentUser,
    db: DatabaseSession,
):
    dataset = authorized_dataset(
        dataset_id,
        user,
        db,
        write=True,
    )

    name = data.name.strip()

    if not name:
        raise HTTPException(422, "Dataset name is required.")

    dataset.name = name
    dataset.description = data.description

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        raise HTTPException(
            409,
            "Dataset name already exists.",
        ) from exc

    return DatasetRepository(db).serialize(dataset)


@router.delete("/{dataset_id}")
def archive_dataset(
    dataset_id: UUID,
    user: CurrentUser,
    db: DatabaseSession,
):
    dataset = authorized_dataset(
        dataset_id,
        user,
        db,
        owner_only=True,
    )

    dataset.status = "ARCHIVED"

    db.commit()

    return {
        "message": "Dataset archived successfully.",
        "id": str(dataset.id),
    }
