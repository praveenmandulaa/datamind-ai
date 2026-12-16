from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.config import settings
from app.main import app
from app.models import Base
from app.repositories.system_repository import SystemRepository
from app.schemas.database import DatabaseHealthResponse
from app.services.database_service import DatabaseService

client = TestClient(app)


def health_result(healthy=True):
    return DatabaseHealthResponse(
        status="healthy" if healthy else "unhealthy",
        database="PostgreSQL",
        latency_ms=1.2 if healthy else None,
        timestamp=datetime.now(timezone.utc),
    )


def test_database_url_driver():
    assert settings.database_url.drivername == "postgresql+psycopg"


def test_database_url_name():
    assert settings.database_url.database == settings.DB_NAME


def test_database_password_is_masked():
    assert "***" in str(settings.database_url)


def test_total_registered_models():
    assert len(Base.metadata.tables) == 14


def test_required_tables():
    expected = {
        "users",
        "roles",
        "user_roles",
        "workspaces",
        "workspace_members",
        "datasets",
        "dataset_versions",
        "experiments",
        "ml_models",
        "model_versions",
        "predictions",
        "forecasts",
        "forecast_points",
        "refresh_sessions",
    }

    assert set(Base.metadata.tables) == expected


def test_user_email_unique():
    column = Base.metadata.tables["users"].c.email
    assert column.unique is True


def test_dataset_version_foreign_key():
    column = Base.metadata.tables["dataset_versions"].c.dataset_id
    foreign_key = next(iter(column.foreign_keys))
    assert foreign_key.target_fullname == "datasets.id"


def test_repository_connection():
    db = MagicMock()
    db.execute.return_value.scalar_one.return_value = 1

    repository = SystemRepository(db)

    assert repository.check_connection() is True


def test_database_service_success():
    with patch("app.services.database_service.SessionLocal") as session_factory:
        db = session_factory.return_value.__enter__.return_value
        db.execute.return_value.scalar_one.return_value = 1

        result = DatabaseService.get_health()

        assert result.status == "healthy"
        assert result.latency_ms is not None


def test_database_service_failure():
    with patch("app.services.database_service.SessionLocal") as session_factory:
        db = session_factory.return_value.__enter__.return_value

        db.execute.side_effect = OperationalError(
            "SELECT 1",
            {},
            Exception("Connection unavailable"),
        )

        result = DatabaseService.get_health()

        assert result.status == "unhealthy"


def test_database_health_endpoint():
    with patch.object(
        DatabaseService,
        "get_health",
        return_value=health_result(),
    ):
        response = client.get("/api/v1/health/database")

        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


def test_database_unavailable_endpoint():
    with patch.object(
        DatabaseService,
        "get_health",
        return_value=health_result(False),
    ):
        response = client.get("/api/v1/health/database")

        assert response.status_code == 503
        assert response.json()["status"] == "unhealthy"


def test_system_health_endpoint():
    with patch.object(
        DatabaseService,
        "get_health",
        return_value=health_result(),
    ):
        response = client.get("/api/v1/health/summary")

        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


def test_system_degraded_endpoint():
    with patch.object(
        DatabaseService,
        "get_health",
        return_value=health_result(False),
    ):
        response = client.get("/api/v1/health/summary")

        assert response.status_code == 503
        assert response.json()["status"] == "degraded"
