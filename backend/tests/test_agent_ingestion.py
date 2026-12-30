"""PostgreSQL integration tests for Agent 1 persistence and recovery."""

import hashlib
import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.ingestion.agent import MonitoringAndDiscoveryAgent
from app.ingestion.contracts import (
    ConnectorCollection,
    ConnectorCollectionError,
    ResourceAttempt,
    RetrievedResource,
    SourceRecordDraft,
)
from app.models.enums import (
    IngestionAttemptStatus,
    IngestionRunStatus,
    IntegrationApprovalStatus,
    PortfolioDisposition,
    ProvenanceType,
    SourceAccessState,
    SourceCategory,
    SourceTechnicalState,
    SourceType,
)
from app.models.ingestion import SourceIngestionAttempt, SourceIngestionRun
from app.models.provenance import DataProvenance
from app.models.sources import SourceRecord, SourceRegistry, SourceSnapshot

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"


@pytest.mark.skipif(
    not RUN_DATABASE_MIGRATION_TESTS,
    reason="Set RUN_DATABASE_MIGRATION_TESTS=1 to run PostgreSQL integration tests.",
)
def test_agent_recovers_records_from_an_existing_partial_snapshot(tmp_path: Path) -> None:
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required for Agent 1 integration tests.")

    engine = sa.create_engine(database_url, pool_pre_ping=True)
    session_factory = sessionmaker(bind=engine, class_=Session, expire_on_commit=True)

    source_id = uuid4()
    source_code = f"TEST-INGEST-{uuid4().hex[:12].upper()}"
    reviewed_at = datetime.now(UTC)
    content = b"id,name\n1,Synthetic reference row\n"
    content_hash = hashlib.sha256(content).hexdigest()
    resource = RetrievedResource(
        resource_key="fixture",
        url="https://fixture.invalid/reference.csv",
        file_name="reference.csv",
        content=content,
        media_type="text/csv",
        content_encoding="identity",
        etag='"fixture-v1"',
        last_modified=None,
        retrieved_at=reviewed_at,
        sha256=content_hash,
    )
    record_payload = {"id": "1", "name": "Synthetic reference row"}
    record_hash = hashlib.sha256(
        b'{"id":"1","name":"Synthetic reference row"}'
    ).hexdigest()
    draft = SourceRecordDraft(
        resource_key="fixture",
        external_id="1",
        record_locator="reference.csv#id=1",
        raw_payload=record_payload,
        record_hash=record_hash,
        provenance_type=ProvenanceType.HISTORICAL_BENCHMARK,
        parser_version="test-parser-1.0",
        reporting_period_start=datetime(2025, 1, 1, tzinfo=UTC),
        reporting_period_end=datetime(2025, 12, 31, 23, 59, 59, tzinfo=UTC),
        provenance_notes="Synthetic historical benchmark test fixture.",
    )

    class RecoveryConnector:
        def __init__(self, code: str) -> None:
            self.source_code = code
            self.parser_version = "test-parser-1.0"
            self.provenance_type = ProvenanceType.HISTORICAL_BENCHMARK
            self.calls = 0

        def collect(self, *, on_attempt) -> ConnectorCollection:
            self.calls += 1
            now = datetime.now(UTC)
            on_attempt(
                ResourceAttempt(
                    resource_key="fixture",
                    request_url=resource.url,
                    attempt_number=1,
                    status=IngestionAttemptStatus.SUCCEEDED,
                    started_at=now,
                    completed_at=now,
                    http_status=200,
                    response_sha256=resource.sha256,
                    response_bytes=len(resource.content),
                )
            )
            if self.calls == 1:
                raise ConnectorCollectionError(
                    "TEST_PARSE_INTERRUPTION",
                    "Synthetic test interruption after the raw snapshot was received.",
                    partial_resources=(resource,),
                )
            return ConnectorCollection(
                resources=(resource,),
                records=(draft,),
                warnings=("Synthetic integration-test data only.",),
            )

    connector = RecoveryConnector(source_code)
    try:
        with session_factory() as session:
            session.add(
                SourceRegistry(
                    id=source_id,
                    code=source_code,
                    publisher="SupplySentry2 test",
                    name="Synthetic Agent 1 integration-test source",
                    source_category=SourceCategory.MINERAL_BENCHMARK,
                    source_type=SourceType.DATASET,
                    portfolio_disposition=PortfolioDisposition.SELECTED,
                    access_state=SourceAccessState.PUBLIC,
                    technical_state=SourceTechnicalState.PASSED,
                    integration_approval=IntegrationApprovalStatus.APPROVED,
                    permitted_scope="Synthetic fixture only.",
                    last_reviewed_at=reviewed_at,
                )
            )
            session.commit()

        agent = MonitoringAndDiscoveryAgent(
            session_factory=session_factory,
            storage_root=tmp_path,
            connectors={source_code: connector},
        )

        first = agent.run_source(source_code, allow_network=True)
        assert first.status == IngestionRunStatus.PARTIAL
        assert first.snapshot_count == 1
        assert first.record_count == 0
        assert first.attempt_count == 1

        second = agent.run_source(source_code, allow_network=True)
        assert second.status == IngestionRunStatus.SUCCEEDED
        assert second.snapshot_count == 0
        assert second.record_count == 1
        assert second.duplicate_count == 0

        third = agent.run_source(source_code, allow_network=True)
        assert third.status == IngestionRunStatus.UNCHANGED
        assert third.snapshot_count == 0
        assert third.record_count == 0
        assert third.duplicate_count == 1

        with session_factory() as session:
            snapshot_count = session.scalar(
                select(func.count()).select_from(SourceSnapshot).where(
                    SourceSnapshot.source_id == source_id
                )
            )
            record_count = session.scalar(
                select(func.count()).select_from(SourceRecord).where(
                    SourceRecord.source_id == source_id
                )
            )
            provenance_count = session.scalar(
                select(func.count()).select_from(DataProvenance).where(
                    DataProvenance.source_id == source_id
                )
            )
            run_count = session.scalar(
                select(func.count()).select_from(SourceIngestionRun).where(
                    SourceIngestionRun.source_id == source_id
                )
            )
            provenance_type = session.scalar(
                select(DataProvenance.provenance_type).where(
                    DataProvenance.source_id == source_id
                )
            )
            reporting_period_start = session.scalar(
                select(SourceRecord.reporting_period_start).where(
                    SourceRecord.source_id == source_id
                )
            )
            reporting_period_end = session.scalar(
                select(SourceRecord.reporting_period_end).where(
                    SourceRecord.source_id == source_id
                )
            )
            attempt_count = session.scalar(
                select(func.count())
                .select_from(SourceIngestionAttempt)
                .join(
                    SourceIngestionRun,
                    SourceIngestionAttempt.run_id == SourceIngestionRun.id,
                )
                .where(SourceIngestionRun.source_id == source_id)
            )

        assert snapshot_count == 1
        assert record_count == 1
        assert provenance_count == 1
        assert provenance_type == ProvenanceType.HISTORICAL_BENCHMARK
        assert reporting_period_start == datetime(2025, 1, 1, tzinfo=UTC)
        assert reporting_period_end == datetime(2025, 12, 31, 23, 59, 59, tzinfo=UTC)
        assert run_count == 3
        assert attempt_count == 3
    finally:
        engine.dispose()
