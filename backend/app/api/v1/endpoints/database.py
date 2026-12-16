from datetime import datetime, timezone

from fastapi import APIRouter, Response, status

from app.core.config import settings
from app.schemas.database import (
    DatabaseHealthResponse,
    SystemHealthResponse,
)
from app.services.database_service import DatabaseService

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get(
    "/database",
    response_model=DatabaseHealthResponse,
    responses={503: {"model": DatabaseHealthResponse}},
)
def database_health(
    response: Response,
) -> DatabaseHealthResponse:
    result = DatabaseService.get_health()

    if result.status != "healthy":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return result


@router.get(
    "/summary",
    response_model=SystemHealthResponse,
    responses={503: {"model": SystemHealthResponse}},
)
def system_health(
    response: Response,
) -> SystemHealthResponse:
    database = DatabaseService.get_health()

    healthy = database.status == "healthy"

    if not healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return SystemHealthResponse(
        status="healthy" if healthy else "degraded",
        application=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database=database,
        timestamp=datetime.now(timezone.utc),
    )
