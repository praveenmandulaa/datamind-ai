from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin


class Forecast(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "forecasts"

    __table_args__ = (
        CheckConstraint(
            "horizon > 0",
            name="positive_horizon",
        ),
        CheckConstraint(
            "status IN ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED')",
            name="valid_status",
        ),
    )

    dataset_version_id: Mapped[UUID] = mapped_column(
        ForeignKey("dataset_versions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    created_by: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    algorithm: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    date_column: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    target_column: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    horizon: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    frequency: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="PENDING",
        nullable=False,
    )

    parameters: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )

    metrics: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )


class ForecastPoint(UUIDMixin, Base):
    __tablename__ = "forecast_points"

    __table_args__ = (
        UniqueConstraint("forecast_id", "forecast_date"),
        CheckConstraint(
            "lower_bound IS NULL OR upper_bound IS NULL OR lower_bound <= upper_bound",
            name="valid_bounds",
        ),
    )

    forecast_id: Mapped[UUID] = mapped_column(
        ForeignKey("forecasts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    forecast_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    predicted_value: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    lower_bound: Mapped[float | None] = mapped_column(Float)

    upper_bound: Mapped[float | None] = mapped_column(Float)
