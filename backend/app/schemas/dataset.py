from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class DatasetUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(
        default=None,
        max_length=2000,
    )


class DatasetVersionResponse(BaseModel):
    id: UUID
    version_number: int
    original_filename: str
    file_format: str
    file_size_bytes: int
    row_count: int
    column_count: int
    checksum: str | None
    profile: dict[str, Any]


class DatasetResponse(BaseModel):
    id: UUID
    workspace_id: UUID
    created_by: UUID
    name: str
    description: str | None
    source_type: str
    status: str
    created_at: datetime
    updated_at: datetime
    version: DatasetVersionResponse | None