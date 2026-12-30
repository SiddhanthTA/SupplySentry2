"""Tests for provenance semantic validation and evidence lineage."""

import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    IntegrationApprovalStatus,
    ProvenanceInputRole,
    ProvenanceType,
)
from app.models.provenance import DataProvenance, ProvenanceInput
from app.models.sources import SourceRecord, SourceRegistry, SourceSnapshot
from app.services.provenance import (
    create_data_provenance,
    link_provenance_input,
)
from app.seeds.source_catalogue import seed_source_registry

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"
pytestmark = pytest.mark.skipif(
    not RUN_DATABASE_MIGRATION_TESTS,
    reason="Set RUN_DATABASE_MIGRATION_TESTS=1 for PostgreSQL integration tests.",
)


def _database_session():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required.")

    engine = sa.create_engine(database_url, pool_pre_ping=True)
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    return engine, connection, transaction, session


def test_real_provenance_requires_a_matching_source_record() -> None:
    engine, _connection, transaction, session = _database_session()
    try:
        seed_source_registry(session)
        session.flush()

        source = session.scalar(
            select(SourceRegistry).where(
                SourceRegistry.code == "OPEN_METEO_MARINE"
            )
        )
        assert source is not None

        snapshot = SourceSnapshot(
            id=uuid4(),
            source_id=source.id,
            retrieved_at=datetime.now(timezone.utc),
            original_url=source.official_url,
            media_type="application/json",
        )
        session.add(snapshot)
        session.flush()

        source_record = SourceRecord(
            id=uuid4(),
            source_id=source.id,
            snapshot_id=snapshot.id,
            retrieved_at=datetime.now(timezone.utc),
            raw_payload={"fixture": "synthetic test payload"},
        )
        session.add(source_record)
        session.flush()

        provenance = create_data_provenance(
            session,
            provenance_type=ProvenanceType.REAL_FORECAST,
            source_id=source.id,
            source_record_id=source_record.id,
            notes="A controlled source-record fixture for provenance tests.",
        )
        session.flush()

        assert provenance.source_id == source.id
        assert provenance.source_record_id == source_record.id

        other_source = session.scalar(
            select(SourceRegistry).where(
                SourceRegistry.code == "IMF_PORTWATCH"
            )
        )
        assert other_source is not None
        with pytest.raises(ValueError, match="does not match"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.REAL_OBSERVED,
                source_id=other_source.id,
                source_record_id=source_record.id,
            )
        with pytest.raises(ValueError, match="requires source_id"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.REAL_ALERT,
                source_id=source.id,
            )
        with pytest.raises(ValueError, match="does not identify"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.STATIC_REFERENCE,
                source_id=source.id,
                source_record_id=uuid4(),
            )
    finally:
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def test_synthetic_and_assumed_provenance_cannot_masquerade_as_source_data() -> None:
    engine, connection, transaction, session = _database_session()
    try:
        with pytest.raises(ValueError, match="cannot directly reference"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
                source_id=uuid4(),
                source_record_id=uuid4(),
                generator_name="SupplySentry2 seed",
                generator_version="1.0.0",
            )

        with pytest.raises(ValueError, match="requires generator_name"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.SIMULATED_OUTPUT,
            )

        with pytest.raises(ValueError, match="explicit assumptions"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.USER_ASSUMPTION,
            )

        with pytest.raises(ValueError, match="timezone-aware"):
            create_data_provenance(
                session,
                provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
                generator_name="SupplySentry2 seed",
                generator_version="1.0.0",
                generated_at=datetime(2026, 12, 30),
            )

        synthetic = create_data_provenance(
            session,
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            generator_name="SupplySentry2 seed",
            generator_version="1.0.0",
        )
        assert synthetic.generated_at is not None
        assert synthetic.generated_at.tzinfo is not None
    finally:
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def test_provenance_input_links_are_idempotent_and_acyclic() -> None:
    engine, connection, transaction, session = _database_session()
    try:
        source = create_data_provenance(
            session,
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            generator_name="SupplySentry2 test fixture",
            generator_version="1",
        )
        middle = create_data_provenance(
            session,
            provenance_type=ProvenanceType.MODEL_ESTIMATE,
            generator_name="SupplySentry2 test model",
            generator_version="1",
        )
        output = create_data_provenance(
            session,
            provenance_type=ProvenanceType.SIMULATED_OUTPUT,
            generator_name="SupplySentry2 test simulation",
            generator_version="1",
        )
        session.flush()

        first_link = link_provenance_input(
            session,
            output_provenance_id=middle.id,
            input_provenance_id=source.id,
            input_role=ProvenanceInputRole.MODEL_INPUT,
        )
        repeated_link = link_provenance_input(
            session,
            output_provenance_id=middle.id,
            input_provenance_id=source.id,
            input_role=ProvenanceInputRole.MODEL_INPUT,
        )
        second_link = link_provenance_input(
            session,
            output_provenance_id=output.id,
            input_provenance_id=middle.id,
            input_role=ProvenanceInputRole.MODEL_INPUT,
        )
        session.flush()

        assert first_link.id == repeated_link.id
        assert second_link.output_provenance_id == output.id
        assert session.scalar(
            select(ProvenanceInput).where(
                ProvenanceInput.output_provenance_id == middle.id,
                ProvenanceInput.input_provenance_id == source.id,
            )
        ) is not None

        with pytest.raises(ValueError, match="lineage cycle"):
            link_provenance_input(
                session,
                output_provenance_id=source.id,
                input_provenance_id=output.id,
                input_role=ProvenanceInputRole.MODEL_INPUT,
            )
        with pytest.raises(ValueError, match="own input"):
            link_provenance_input(
                session,
                output_provenance_id=source.id,
                input_provenance_id=source.id,
            )
    finally:
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()
