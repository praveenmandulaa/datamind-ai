import logging
from datetime import datetime, timezone
from time import perf_counter

from sqlalchemy.exc import SQLAlchemyError

from app.core.database import SessionLocal
from app.repositories.system_repository import SystemRepository
from app.schemas.database import DatabaseHealthResponse

logger = logging.getLogger(__name__)


class DatabaseService:
    @staticmethod
    def get_health() -> DatabaseHealthResponse:
        start = perf_counter()

        try:
            with SessionLocal() as db:
                repository = SystemRepository(db)
                connected = repository.check_connection()

            return DatabaseHealthResponse(
                status="healthy" if connected else "unhealthy",
                database="PostgreSQL",
                latency_ms=round((perf_counter() - start) * 1000, 2),
                timestamp=datetime.now(timezone.utc),
            )

        except SQLAlchemyError:
            logger.warning("Database readiness check failed.")

            return DatabaseHealthResponse(
                status="unhealthy",
                database="PostgreSQL",
                timestamp=datetime.now(timezone.utc),
            )
