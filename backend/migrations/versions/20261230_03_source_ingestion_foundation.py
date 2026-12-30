"""Add source ingestion run and attempt history.

Revision ID: 20261230_03
Revises: 20261230_02
Create Date: 2026-12-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20261230_03"
down_revision: str | Sequence[str] | None = "20261230_02"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "source_ingestion_runs",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("source_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "RUNNING", "SUCCEEDED", "SUCCEEDED_EMPTY", "UNCHANGED",
                "PARTIAL", "FAILED", "BLOCKED",
                name="source_ingestion_run_status_enum",
                native_enum=False, create_constraint=True, validate_strings=True,
            ),
            nullable=False,
        ),
        sa.Column(
            "trigger_type",
            sa.Enum(
                "CLI", "API", "SCHEDULED", "TEST",
                name="source_ingestion_trigger_type_enum",
                native_enum=False, create_constraint=True, validate_strings=True,
            ),
            nullable=False,
        ),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("snapshot_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("record_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("duplicate_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("result_summary", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("error_code", sa.String(length=80), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True),
            server_default=sa.func.now(), nullable=False,
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True),
            server_default=sa.func.now(), nullable=False,
        ),
        sa.CheckConstraint(
            "attempt_count >= 0 AND snapshot_count >= 0 "
            "AND record_count >= 0 AND duplicate_count >= 0",
            name="ck_source_ingestion_runs_nonnegative_counts",
        ),
        sa.CheckConstraint(
            "completed_at IS NULL OR completed_at >= started_at",
            name="ck_source_ingestion_runs_valid_time_window",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"], ["source_registry.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_source_ingestion_runs_source_started",
        "source_ingestion_runs",
        ["source_id", "started_at"],
    )
    op.create_index(
        "ix_source_ingestion_runs_status_started",
        "source_ingestion_runs",
        ["status", "started_at"],
    )

    op.create_table(
        "source_ingestion_attempts",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("run_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("resource_key", sa.String(length=80), nullable=False),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "SUCCEEDED", "RETRYABLE_FAILURE", "RATE_LIMITED", "TIMED_OUT", "FAILED",
                name="source_ingestion_attempt_status_enum",
                native_enum=False, create_constraint=True, validate_strings=True,
            ),
            nullable=False,
        ),
        sa.Column("request_url", sa.Text(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("http_status", sa.Integer(), nullable=True),
        sa.Column("response_sha256", sa.String(length=64), nullable=True),
        sa.Column("response_bytes", sa.BigInteger(), nullable=True),
        sa.Column("retry_delay_seconds", sa.Float(), nullable=True),
        sa.Column("error_code", sa.String(length=80), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True),
            server_default=sa.func.now(), nullable=False,
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True),
            server_default=sa.func.now(), nullable=False,
        ),
        sa.CheckConstraint(
            "attempt_number > 0",
            name="ck_source_ingestion_attempts_positive_number",
        ),
        sa.CheckConstraint(
            "http_status IS NULL OR http_status BETWEEN 100 AND 599",
            name="ck_source_ingestion_attempts_http_status",
        ),
        sa.CheckConstraint(
            "response_bytes IS NULL OR response_bytes >= 0",
            name="ck_source_ingestion_attempts_nonnegative_response_bytes",
        ),
        sa.CheckConstraint(
            "retry_delay_seconds IS NULL OR retry_delay_seconds >= 0",
            name="ck_source_ingestion_attempts_nonnegative_retry_delay",
        ),
        sa.CheckConstraint(
            "completed_at >= started_at",
            name="ck_source_ingestion_attempts_valid_time_window",
        ),
        sa.ForeignKeyConstraint(
            ["run_id"], ["source_ingestion_runs.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "run_id", "resource_key", "attempt_number",
            name="uq_source_ingestion_attempt_resource_number",
        ),
    )
    op.create_index(
        "ix_source_ingestion_attempts_run",
        "source_ingestion_attempts",
        ["run_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_source_ingestion_attempts_run",
        table_name="source_ingestion_attempts",
    )
    op.drop_table("source_ingestion_attempts")
    op.drop_index(
        "ix_source_ingestion_runs_status_started",
        table_name="source_ingestion_runs",
    )
    op.drop_index(
        "ix_source_ingestion_runs_source_started",
        table_name="source_ingestion_runs",
    )
    op.drop_table("source_ingestion_runs")
