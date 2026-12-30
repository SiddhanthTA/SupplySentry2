"""Validated creation and lineage helpers for record-level provenance."""

from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import ProvenanceInputRole, ProvenanceType
from app.models.provenance import DataProvenance, ProvenanceInput
from app.models.sources import SourceRecord


REAL_PROVENANCE_TYPES = frozenset(
    {
        ProvenanceType.REAL_OBSERVED,
        ProvenanceType.REAL_FORECAST,
        ProvenanceType.REAL_ALERT,
        ProvenanceType.STATIC_REFERENCE,
        ProvenanceType.HISTORICAL_BENCHMARK,
    }
)

GENERATED_PROVENANCE_TYPES = frozenset(
    {
        ProvenanceType.SYNTHETIC_ENTITY,
        ProvenanceType.SYNTHETIC_SHIPMENT,
        ProvenanceType.SYNTHETIC_SCENARIO,
        ProvenanceType.SIMULATED_OUTPUT,
        ProvenanceType.MODEL_ESTIMATE,
    }
)


def create_data_provenance(
    session: Session,
    *,
    provenance_type: ProvenanceType,
    source_id: UUID | None = None,
    source_record_id: UUID | None = None,
    generated_at: datetime | None = None,
    generator_name: str | None = None,
    generator_version: str | None = None,
    assumptions: dict[str, Any] | None = None,
    notes: str | None = None,
) -> DataProvenance:
    """Create one provenance record after checking its semantic requirements.

    Real evidence must point to an existing source record belonging to the
    same source. Synthetic, assumed and derived outputs cannot masquerade as
    direct provider records. Generated values carry generator identity/version.
    The helper adds the object to the session but does not commit it.
    """
    if provenance_type in REAL_PROVENANCE_TYPES:
        if source_id is None or source_record_id is None:
            raise ValueError(
                f"{provenance_type.value} provenance requires source_id "
                "and source_record_id"
            )
        source_record = session.get(SourceRecord, source_record_id)
        if source_record is None:
            raise ValueError("source_record_id does not identify an existing source record")
        if source_record.source_id != source_id:
            raise ValueError(
                "source_id does not match the source record's owning source"
            )
        if generator_name is not None or generator_version is not None:
            raise ValueError(
                "Direct real-source provenance must not declare a synthetic generator"
            )
    else:
        if source_id is not None or source_record_id is not None:
            raise ValueError(
                f"{provenance_type.value} provenance cannot directly reference "
                "a source record; link source evidence through provenance inputs"
            )

    if provenance_type in GENERATED_PROVENANCE_TYPES:
        if not generator_name or not generator_version:
            raise ValueError(
                f"{provenance_type.value} provenance requires generator_name "
                "and generator_version"
            )

    if provenance_type == ProvenanceType.USER_ASSUMPTION:
        if not assumptions and not notes:
            raise ValueError(
                "USER_ASSUMPTION provenance requires explicit assumptions or notes"
            )

    if generated_at is not None and (
        generated_at.tzinfo is None or generated_at.utcoffset() is None
    ):
        raise ValueError("generated_at must be timezone-aware")

    if generated_at is None and (
        provenance_type in GENERATED_PROVENANCE_TYPES
        or provenance_type == ProvenanceType.USER_ASSUMPTION
    ):
        generated_at = datetime.now(timezone.utc)

    provenance = DataProvenance(
        id=uuid4(),
        provenance_type=provenance_type,
        source_id=source_id,
        source_record_id=source_record_id,
        generated_at=generated_at,
        generator_name=generator_name,
        generator_version=generator_version,
        assumptions=assumptions,
        notes=notes,
    )
    session.add(provenance)
    return provenance


def link_provenance_input(
    session: Session,
    *,
    output_provenance_id: UUID,
    input_provenance_id: UUID,
    input_role: ProvenanceInputRole = ProvenanceInputRole.OTHER,
    notes: str | None = None,
) -> ProvenanceInput:
    """Link an output to an input and reject cycles in the lineage graph.

    The direction is output -> input: a derived result points to the records
    that contributed to it. Repeating the same role-specific link is idempotent.
    """
    if output_provenance_id == input_provenance_id:
        raise ValueError("A provenance record cannot be its own input")

    output_record = session.get(DataProvenance, output_provenance_id)
    input_record = session.get(DataProvenance, input_provenance_id)
    if output_record is None:
        raise ValueError("output_provenance_id does not exist")
    if input_record is None:
        raise ValueError("input_provenance_id does not exist")

    existing = session.scalar(
        select(ProvenanceInput).where(
            ProvenanceInput.output_provenance_id == output_provenance_id,
            ProvenanceInput.input_provenance_id == input_provenance_id,
            ProvenanceInput.input_role == input_role,
        )
    )
    if existing is not None:
        return existing

    edges = session.execute(
        select(
            ProvenanceInput.output_provenance_id,
            ProvenanceInput.input_provenance_id,
        )
    ).all()
    adjacency: dict[UUID, list[UUID]] = defaultdict(list)
    for current_output, current_input in edges:
        adjacency[current_output].append(current_input)

    pending = deque([input_provenance_id])
    visited: set[UUID] = set()
    while pending:
        current = pending.popleft()
        if current == output_provenance_id:
            raise ValueError("This provenance input would create a lineage cycle")
        if current in visited:
            continue
        visited.add(current)
        pending.extend(adjacency[current])

    link = ProvenanceInput(
        id=uuid4(),
        output_provenance_id=output_provenance_id,
        input_provenance_id=input_provenance_id,
        input_role=input_role,
        notes=notes,
    )
    session.add(link)
    return link
