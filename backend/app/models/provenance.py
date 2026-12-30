"""Record-level provenance and many-to-many evidence lineage."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import ProvenanceInputRole, ProvenanceType


class DataProvenance(TimestampMixin, Base):
    __tablename__ = "data_provenance"
    __table_args__ = (
        Index("ix_data_provenance_source", "source_id"),
        Index("ix_data_provenance_source_record", "source_record_id"),
        ForeignKeyConstraint(
            ["source_record_id", "source_id"],
            ["source_records.id", "source_records.source_id"],
            name="fk_data_provenance_source_record_source",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "source_record_id IS NULL OR source_id IS NOT NULL",
            name="ck_data_provenance_record_requires_source",
        ),
        CheckConstraint(
            "provenance_type NOT IN "
            "('REAL_OBSERVED', 'REAL_FORECAST', 'REAL_ALERT', "
            "'STATIC_REFERENCE', 'HISTORICAL_BENCHMARK') OR "
            "(source_id IS NOT NULL AND source_record_id IS NOT NULL)",
            name="ck_data_provenance_real_type_requires_source_evidence",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    provenance_type: Mapped[ProvenanceType] = mapped_column(
        enum_type(ProvenanceType, "provenance_type_enum"),
        nullable=False,
    )
    source_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("source_registry.id", ondelete="RESTRICT")
    )
    source_record_id: Mapped[UUID | None] = mapped_column()
    generated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    generator_name: Mapped[str | None] = mapped_column(String(120))
    generator_version: Mapped[str | None] = mapped_column(String(80))
    assumptions: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    notes: Mapped[str | None] = mapped_column(Text)


class ProvenanceInput(TimestampMixin, Base):
    __tablename__ = "provenance_inputs"
    __table_args__ = (
        Index("ix_provenance_inputs_output", "output_provenance_id"),
        Index("ix_provenance_inputs_input", "input_provenance_id"),
        UniqueConstraint(
            "output_provenance_id",
            "input_provenance_id",
            "input_role",
            name="uq_provenance_input_relationship",
        ),
        CheckConstraint(
            "output_provenance_id <> input_provenance_id",
            name="ck_provenance_inputs_not_self_referential",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    output_provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )
    input_provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )
    input_role: Mapped[ProvenanceInputRole] = mapped_column(
        enum_type(ProvenanceInputRole, "provenance_input_role_enum"),
        nullable=False,
        default=ProvenanceInputRole.OTHER,
    )
    notes: Mapped[str | None] = mapped_column(Text)
