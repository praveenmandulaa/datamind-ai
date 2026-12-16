from datetime import datetime

from pydantic import BaseModel


class DatabaseHealthResponse(BaseModel):
    status: str
    database: str
    latency_ms: float | None = None
    timestamp: datetime


class SystemHealthResponse(BaseModel):
    status: str
    application: str
    version: str
    environment: str
    database: DatabaseHealthResponse
    timestamp: datetime
