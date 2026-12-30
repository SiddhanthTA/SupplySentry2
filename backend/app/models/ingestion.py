"""Operational history for source ingestion and Agent 1 execution."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import (
    IngestionAttemptStatus,
    IngestionRunStatus,
    IngestionTriggerType,
)


class SourceIngestionRun(TimestampMixin, Base):
    """One user-initiated or scheduled collection of a registered source."""

    __tablename__ = "source_ingestion_runs"
    __table_args__ = (
        Index("ix_source_ingestion_runs_source_started", "source_id", "started_at"),
        Index("ix_source_ingestion_runs_status_started", "status", "started_at"),
        CheckConstraint(
            "attempt_count >= 0 AND snapshot_count >= 0 "
            "AND record_count >= 0 AND duplicate_count >= 0",
            name="ck_source_ingestion_runs_nonnegative_counts",
        ),
        CheckConstraint(
            "completed_at IS NULL OR completed_at >= started_at",
            name="ck_source_ingestion_runs_valid_time_window",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(
        ForeignKey("source_registry.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[IngestionRunStatus] = mapped_column(
        enum_type(IngestionRunStatus, "source_ingestion_run_status_enum"),
        nullable=False,
    )
    trigger_type: Mapped[IngestionTriggerType] = mapped_column(
        enum_type(IngestionTriggerType, "source_ingestion_trigger_type_enum"),
        nullable=False,
    )
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    attempt_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    snapshot_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    record_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    duplicate_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    result_summary: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    error_code: Mapped[str | None] = mapped_column(String(80))
    error_message: Mapped[str | None] = mapped_column(Text)


class SourceIngestionAttempt(TimestampMixin, Base):
    """One HTTP/file retrieval attempt, including a bounded retry."""

    __tablename__ = "source_ingestion_attempts"
    __table_args__ = (
        UniqueConstraint(
            "run_id", "resource_key", "attempt_number",
            name="uq_source_ingestion_attempt_resource_number",
        ),
        Index("ix_source_ingestion_attempts_run", "run_id"),
        CheckConstraint("attempt_number > 0", name="ck_source_ingestion_attempts_positive_number"),
        CheckConstraint(
            "http_status IS NULL OR http_status BETWEEN 100 AND 599",
            name="ck_source_ingestion_attempts_http_status",
        ),
        CheckConstraint(
            "response_bytes IS NULL OR response_bytes >= 0",
            name="ck_source_ingestion_attempts_nonnegative_response_bytes",
        ),
        CheckConstraint(
            "retry_delay_seconds IS NULL OR retry_delay_seconds >= 0",
            name="ck_source_ingestion_attempts_nonnegative_retry_delay",
        ),
        CheckConstraint(
            "completed_at >= started_at",
            name="ck_source_ingestion_attempts_valid_time_window",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    run_id: Mapped[UUID] = mapped_column(
        ForeignKey("source_ingestion_runs.id", ondelete="RESTRICT"), nullable=False
    )
    resource_key: Mapped[str] = mapped_column(String(80), nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[IngestionAttemptStatus] = mapped_column(
        enum_type(IngestionAttemptStatus, "source_ingestion_attempt_status_enum"),
        nullable=False,
    )
    request_url: Mapped[str] = mapped_column(Text, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    http_status: Mapped[int | None] = mapped_column(Integer)
    response_sha256: Mapped[str | None] = mapped_column(String(64))
    response_bytes: Mapped[int | None] = mapped_column(BigInteger)
    retry_delay_seconds: Mapped[float | None] = mapped_column(Float)
    error_code: Mapped[str | None] = mapped_column(String(80))
    error_message: Mapped[str | None] = mapped_column(Text)
