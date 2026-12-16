from datetime import datetime, timezone

from app.core.config import settings
from app.schemas.health import HealthResponse


class HealthService:
    @staticmethod
    def get_health() -> HealthResponse:

        return HealthResponse(
            status="healthy",
            application=settings.APP_NAME,
            version=settings.APP_VERSION,
            environment=settings.APP_ENV,
            timestamp=datetime.now(timezone.utc),
        )
