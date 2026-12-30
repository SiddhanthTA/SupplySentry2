"""Source catalogue and append-only raw source evidence models."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import CHAR, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import (
    IntegrationApprovalStatus,
    PortfolioDisposition,
    SourceAccessState,
    SourceCategory,
    SourceTechnicalState,
    SourceType,
)


class SourceRegistry(TimestampMixin, Base):
    __tablename__ = "source_registry"
    __table_args__ = (
        Index(
            "ix_source_registry_portfolio_approval",
            "portfolio_disposition",
            "integration_approval",
        ),
        CheckConstraint(
            "portfolio_disposition <> 'SELECTED' OR integration_approval <> 'APPROVED' "
            "OR access_state NOT IN ('BLOCKED', 'PROVIDER_APPROVAL_REQUIRED')",
            name="ck_source_registry_approval_does_not_override_access_gate",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)
    publisher: Mapped[str] = mapped_column(String(200), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    official_url: Mapped[str | None] = mapped_column(Text)
    source_category: Mapped[SourceCategory] = mapped_column(
        enum_type(SourceCategory, "source_category_enum"),
        nullable=False,
    )
    source_type: Mapped[SourceType] = mapped_column(
        enum_type(SourceType, "source_type_enum"),
        nullable=False,
    )
    licence_name: Mapped[str | None] = mapped_column(String(180))
    licence_url: Mapped[str | None] = mapped_column(Text)
    terms_url: Mapped[str | None] = mapped_column(Text)
    portfolio_disposition: Mapped[PortfolioDisposition] = mapped_column(
        enum_type(PortfolioDisposition, "portfolio_disposition_enum"),
        nullable=False,
        default=PortfolioDisposition.DEFERRED,
    )
    access_state: Mapped[SourceAccessState] = mapped_column(
        enum_type(SourceAccessState, "source_access_state_enum"),
        nullable=False,
        default=SourceAccessState.UNKNOWN,
    )
    technical_state: Mapped[SourceTechnicalState] = mapped_column(
        enum_type(SourceTechnicalState, "source_technical_state_enum"),
        nullable=False,
        default=SourceTechnicalState.NOT_TESTED,
    )
    integration_approval: Mapped[IntegrationApprovalStatus] = mapped_column(
        enum_type(IntegrationApprovalStatus, "integration_approval_status_enum"),
        nullable=False,
        default=IntegrationApprovalStatus.NOT_REVIEWED,
    )
    permitted_scope: Mapped[str | None] = mapped_column(Text)
    restrictions: Mapped[str | None] = mapped_column(Text)
    attribution_text: Mapped[str | None] = mapped_column(Text)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    source_metadata: Mapped[dict[str, Any] | None] = mapped_column(
        "metadata",
        JSONB,
    )


class SourceSnapshot(TimestampMixin, Base):
    __tablename__ = "source_snapshots"
    __table_args__ = (
        Index("ix_source_snapshots_source_retrieved", "source_id", "retrieved_at"),
        CheckConstraint(
            "content_length_bytes IS NULL OR content_length_bytes >= 0",
            name="ck_source_snapshots_nonnegative_content_length",
        ),
        UniqueConstraint(
            "source_id",
            "content_hash",
            name="uq_source_snapshots_source_content_hash",
        ),
        UniqueConstraint(
            "id",
            "source_id",
            name="uq_source_snapshots_id_source",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(
        ForeignKey("source_registry.id", ondelete="RESTRICT"),
        nullable=False,
    )
    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    original_url: Mapped[str | None] = mapped_column(Text)
    dataset_version: Mapped[str | None] = mapped_column(String(120))
    publisher_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    content_hash: Mapped[str | None] = mapped_column(String(128))
    media_type: Mapped[str | None] = mapped_column(String(120))
    content_encoding: Mapped[str | None] = mapped_column(String(40))
    file_name: Mapped[str | None] = mapped_column(String(255))
    content_length_bytes: Mapped[int | None] = mapped_column(BigInteger)
    storage_uri: Mapped[str | None] = mapped_column(Text)
    snapshot_metadata: Mapped[dict[str, Any] | None] = mapped_column(
        "metadata",
        JSONB,
    )


class SourceRecord(TimestampMixin, Base):
    __tablename__ = "source_records"
    __table_args__ = (
        Index("ix_source_records_source_observed", "source_id", "observed_at"),
        Index("ix_source_records_source_valid_from", "source_id", "valid_from"),
        ForeignKeyConstraint(
            ["snapshot_id", "source_id"],
            ["source_snapshots.id", "source_snapshots.source_id"],
            name="fk_source_records_snapshot_source",
            ondelete="RESTRICT",
        ),
        UniqueConstraint(
            "id",
            "source_id",
            name="uq_source_records_id_source",
        ),
        UniqueConstraint(
            "snapshot_id",
            "record_hash",
            name="uq_source_records_snapshot_record_hash",
        ),
        CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from",
            name="ck_source_records_valid_window",
        ),
        CheckConstraint(
            "reporting_period_end IS NULL OR reporting_period_start IS NULL "
            "OR reporting_period_end >= reporting_period_start",
            name="ck_source_records_reporting_period",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(
        ForeignKey("source_registry.id", ondelete="RESTRICT"),
        nullable=False,
    )
    snapshot_id: Mapped[UUID] = mapped_column(nullable=False)
    external_id: Mapped[str | None] = mapped_column(String(200))
    record_locator: Mapped[str | None] = mapped_column(String(250))
    original_url: Mapped[str | None] = mapped_column(Text)
    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    observed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    forecast_issued_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    valid_from: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    valid_to: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    reporting_period_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    reporting_period_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    raw_payload: Mapped[Any] = mapped_column(JSONB, nullable=False)
    record_hash: Mapped[str | None] = mapped_column(String(128))
    parser_version: Mapped[str | None] = mapped_column(String(80))
