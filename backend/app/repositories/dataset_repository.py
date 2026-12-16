from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.dataset import Dataset, DatasetVersion
from app.schemas.dataset import (
    DatasetResponse,
    DatasetVersionResponse,
)


class DatasetRepository:

    def __init__(self, db: Session):
        self.db = db

    def get(self, dataset_id: UUID):
        return self.db.get(Dataset, dataset_id)

    def list_by_workspace(self, workspace_id: UUID):
        statement = (
            select(Dataset)
            .where(
                Dataset.workspace_id == workspace_id,
                Dataset.status != "ARCHIVED",
            )
            .order_by(Dataset.created_at.desc())
        )

        return self.db.scalars(statement).all()

    def latest_version(self, dataset_id: UUID):
        statement = (
            select(DatasetVersion)
            .where(DatasetVersion.dataset_id == dataset_id)
            .order_by(DatasetVersion.version_number.desc())
            .limit(1)
        )

        return self.db.scalar(statement)

    def serialize(self, dataset: Dataset):
        version = self.latest_version(dataset.id)

        version_response = None

        if version:
            version_response = DatasetVersionResponse(
                id=version.id,
                version_number=version.version_number,
                original_filename=version.original_filename,
                file_format=version.file_format,
                file_size_bytes=version.file_size_bytes,
                row_count=version.row_count,
                column_count=version.column_count,
                checksum=version.checksum,
                profile=version.statistics_json,
            )

        return DatasetResponse(
            id=dataset.id,
            workspace_id=dataset.workspace_id,
            created_by=dataset.created_by,
            name=dataset.name,
            description=dataset.description,
            source_type=dataset.source_type,
            status=dataset.status,
            created_at=dataset.created_at,
            updated_at=dataset.updated_at,
            version=version_response,
        )