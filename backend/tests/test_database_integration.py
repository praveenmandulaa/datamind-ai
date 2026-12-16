import os

import pytest
from sqlalchemy import inspect, select, text

from app.core.database import SessionLocal, engine
from app.models import Role

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_INTEGRATION") != "1",
    reason="Enable RUN_DB_INTEGRATION for PostgreSQL checks",
)


def test_live_database_connection():
    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1


def test_live_database_schema():
    inspector = inspect(engine)
    tables = inspector.get_table_names(schema="public")

    assert "alembic_version" in tables
    assert "users" in tables
    assert "datasets" in tables
    assert "experiments" in tables
    assert "predictions" in tables


def test_live_seeded_roles():
    with SessionLocal() as db:
        roles = set(db.scalars(select(Role.name)).all())

        assert roles == {"USER", "ADMIN", "SUPERADMIN"}
