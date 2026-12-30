"""Persistence and orchestration for Agent 1: Monitoring and Discovery."""

import hashlib
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.enums import IngestionRunStatus, IngestionTriggerType, ProvenanceType
from app.models.ingestion import SourceIngestionAttempt, SourceIngestionRun
from app.models.sources import SourceRecord, SourceRegistry, SourceSnapshot
from app.services.provenance import create_data_provenance

from .connectors.ourairports import OurAirportsConnector
from .connectors.usgs_mcs_2026 import UsgsMcs2026Connector
from .contracts import (
    ConnectorCollectionError,
    ResourceAttempt,
    RetrievedResource,
    SourceConnector,
    SourceRecordDraft,
)
from .eligibility import EligibilityResult, evaluate_source_eligibility


@dataclass(frozen=True)
class IngestionExecutionReport:
    run_id: UUID
    source_code: str
    status: IngestionRunStatus
    attempt_count: int
    snapshot_count: int
    record_count: int
    duplicate_count: int
    error_code: str | None
    error_message: str | None


class MonitoringAndDiscoveryAgent:
    """Run approved deterministic connectors and preserve source evidence."""

    def __init__(
        self,
        *,
        session_factory: Callable[[], Session] = SessionLocal,
        storage_root: Path | None = None,
        connectors: dict[str, SourceConnector] | None = None,
    ) -> None:
        self.session_factory = session_factory
        self.storage_root = storage_root or get_settings().resolved_source_storage_path
        self.connectors = connectors if connectors is not None else {
            "OURAIRPORTS": OurAirportsConnector(),
            "USGS_MCS_2026": UsgsMcs2026Connector(),
        }

    def check_source(self, source_code: str) -> EligibilityResult:
        code = source_code.strip().upper()
        with self.session_factory() as session:
            source = session.scalar(
                select(SourceRegistry).where(SourceRegistry.code == code)
            )
            if source is None:
                raise ValueError(f"Source {code!r} is not registered.")
            result = evaluate_source_eligibility(source, allow_network=True)
            if code not in self.connectors:
                return EligibilityResult(
                    eligible=False,
                    reasons=result.reasons + ("No connector is implemented for this source yet.",),
                )
            return result

    def list_sources(self) -> list[tuple[str, str, str, str, str]]:
        with self.session_factory() as session:
            sources = session.scalars(
                select(SourceRegistry).order_by(SourceRegistry.code)
            ).all()
            return [
                (
                    item.code,
                    item.portfolio_disposition.value,
                    item.access_state.value,
                    item.technical_state.value,
                    item.integration_approval.value,
                )
                for item in sources
            ]

    def run_source(
        self,
        source_code: str,
        *,
        allow_network: bool = False,
    ) -> IngestionExecutionReport:
        code = source_code.strip().upper()
        now = datetime.now(UTC)

        with self.session_factory() as session:
            source = session.scalar(
                select(SourceRegistry).where(SourceRegistry.code == code)
            )
            if source is None:
                raise ValueError(f"Source {code!r} is not registered.")

            run = SourceIngestionRun(
                id=uuid4(),
                source_id=source.id,
                status=IngestionRunStatus.RUNNING,
                trigger_type=IngestionTriggerType.CLI,
                requested_at=now,
                started_at=now,
            )
            session.add(run)
            session.commit()
            run_id = run.id

            eligibility = evaluate_source_eligibility(
                source, allow_network=allow_network
            )
            connector = self.connectors.get(code)
            if connector is None:
                eligibility = EligibilityResult(
                    eligible=False,
                    reasons=eligibility.reasons
                    + ("No connector is implemented for this source yet.",),
                )

            if not eligibility.eligible:
                run = session.get(SourceIngestionRun, run_id)
                run.status = IngestionRunStatus.BLOCKED
                run.completed_at = datetime.now(UTC)
                run.error_code = "SOURCE_NOT_ELIGIBLE"
                run.error_message = " ".join(eligibility.reasons)
                run.result_summary = {"eligibility_reasons": list(eligibility.reasons)}
                session.commit()
                return self._report(run, code)

            def record_attempt(attempt: ResourceAttempt) -> None:
                session.add(
                    SourceIngestionAttempt(
                        id=uuid4(),
                        run_id=run_id,
                        resource_key=attempt.resource_key,
                        attempt_number=attempt.attempt_number,
                        status=attempt.status,
                        request_url=attempt.request_url,
                        started_at=attempt.started_at,
                        completed_at=attempt.completed_at,
                        http_status=attempt.http_status,
                        response_sha256=attempt.response_sha256,
                        response_bytes=attempt.response_bytes,
                        retry_delay_seconds=attempt.retry_delay_seconds,
                        error_code=attempt.error_code,
                        error_message=attempt.error_message,
                    )
                )
                active_run = session.get(SourceIngestionRun, run_id)
                active_run.attempt_count += 1
                session.commit()

            try:
                collection = connector.collect(on_attempt=record_attempt)
                with session.begin():
                    counts = self._persist_resources(
                        session,
                        source=source,
                        run_id=run_id,
                        resources=collection.resources,
                        records=collection.records,
                        expected_provenance_type=connector.provenance_type,
                        parser_version=connector.parser_version,
                    )
                    active_run = session.get(SourceIngestionRun, run_id)
                    active_run.status = (
                        IngestionRunStatus.UNCHANGED
                        if (
                            counts["snapshot_count"] == 0
                            and counts["record_count"] == 0
                        )
                        else (
                            IngestionRunStatus.SUCCEEDED
                            if counts["record_count"] > 0
                            else IngestionRunStatus.SUCCEEDED_EMPTY
                        )
                    )
                    active_run.completed_at = datetime.now(UTC)
                    active_run.snapshot_count = counts["snapshot_count"]
                    active_run.record_count = counts["record_count"]
                    active_run.duplicate_count = counts["duplicate_count"]
                    active_run.result_summary = {
                        "connector": code,
                        "parser_version": connector.parser_version,
                        "datasets": counts["datasets"],
                        "warnings": list(collection.warnings),
                    }
                session.refresh(active_run)
                return self._report(active_run, code)

            except ConnectorCollectionError as exc:
                session.rollback()
                try:
                    with session.begin():
                        counts = self._persist_resources(
                            session,
                            source=source,
                            run_id=run_id,
                            resources=exc.partial_resources,
                            records=(),
                            expected_provenance_type=connector.provenance_type,
                            parser_version=connector.parser_version,
                        )
                        active_run = session.get(SourceIngestionRun, run_id)
                        active_run.status = (
                            IngestionRunStatus.PARTIAL
                            if exc.partial_resources
                            else IngestionRunStatus.FAILED
                        )
                        active_run.completed_at = datetime.now(UTC)
                        active_run.snapshot_count = counts["snapshot_count"]
                        active_run.duplicate_count = counts["duplicate_count"]
                        active_run.error_code = exc.error_code
                        active_run.error_message = str(exc)[:1000]
                        active_run.result_summary = {
                            "connector": code,
                            "parser_version": connector.parser_version,
                            "partial_resources_saved": counts["datasets"],
                            "records_persisted": 0,
                        }
                    session.refresh(active_run)
                    return self._report(active_run, code)
                except Exception as persistence_error:
                    session.rollback()
                    active_run = session.get(SourceIngestionRun, run_id)
                    active_run.status = IngestionRunStatus.FAILED
                    active_run.completed_at = datetime.now(UTC)
                    active_run.error_code = "PARTIAL_SNAPSHOT_PERSISTENCE_FAILED"
                    active_run.error_message = type(persistence_error).__name__
                    session.commit()
                    return self._report(active_run, code)

            except Exception as exc:
                session.rollback()
                active_run = session.get(SourceIngestionRun, run_id)
                active_run.status = IngestionRunStatus.FAILED
                active_run.completed_at = datetime.now(UTC)
                active_run.error_code = "INGESTION_EXECUTION_FAILED"
                active_run.error_message = f"{type(exc).__name__}: {str(exc)[:800]}"
                session.commit()
                return self._report(active_run, code)

    def _persist_resources(
        self,
        session: Session,
        *,
        source: SourceRegistry,
        run_id: UUID,
        resources: tuple[RetrievedResource, ...],
        records: tuple[SourceRecordDraft, ...],
        expected_provenance_type: ProvenanceType,
        parser_version: str,
    ) -> dict:
        records_by_resource: dict[str, list[SourceRecordDraft]] = {}
        for draft in records:
            records_by_resource.setdefault(draft.resource_key, []).append(draft)

        snapshot_count = 0
        record_count = 0
        duplicate_count = 0
        datasets: list[dict[str, object]] = []

        for resource in resources:
            resource_records = records_by_resource.get(resource.resource_key, [])
            snapshot = session.scalar(
                select(SourceSnapshot).where(
                    SourceSnapshot.source_id == source.id,
                    SourceSnapshot.content_hash == resource.sha256,
                )
            )
            is_new_snapshot = snapshot is None

            if is_new_snapshot:
                storage_uri = self._store_resource(source.code, resource)
                metadata = {
                    **(resource.metadata or {}),
                    "dataset_key": resource.resource_key,
                    "ingestion_run_id": str(run_id),
                    "parser_version": parser_version,
                    "initial_parse_state": (
                        "PARSED" if resource_records else "NOT_PARSED"
                    ),
                    "initial_selected_record_count": len(resource_records),
                    "etag": resource.etag,
                    "last_modified": resource.last_modified,
                }
                if source.code == "OURAIRPORTS":
                    metadata.update(
                        {
                            "licence": "Public domain (publisher statement)",
                            "licence_url": "https://ourairports.com/data/",
                            "source_limitations": [
                                "Community-maintained reference data; no accuracy or "
                                "fitness guarantee.",
                                "Not airport operations or live runway availability.",
                            ],
                        }
                    )
                publisher_updated_at = None
                if resource.last_modified:
                    try:
                        publisher_updated_at = parsedate_to_datetime(resource.last_modified)
                        if publisher_updated_at.tzinfo is None:
                            publisher_updated_at = publisher_updated_at.replace(tzinfo=UTC)
                        publisher_updated_at = publisher_updated_at.astimezone(UTC)
                    except (TypeError, ValueError, OverflowError):
                        metadata["last_modified_parse_warning"] = (
                            "The Last-Modified header could not be parsed."
                        )

                snapshot = SourceSnapshot(
                    id=uuid4(),
                    source_id=source.id,
                    retrieved_at=resource.retrieved_at,
                    original_url=resource.url,
                    publisher_updated_at=publisher_updated_at,
                    dataset_version=resource.dataset_version,
                    content_hash=resource.sha256,
                    media_type=resource.media_type,
                    content_encoding=resource.content_encoding or "identity",
                    file_name=resource.file_name,
                    content_length_bytes=len(resource.content),
                    storage_uri=storage_uri,
                    snapshot_metadata=metadata,
                )
                session.add(snapshot)
                session.flush()
                snapshot_count += 1
            else:
                storage_uri = snapshot.storage_uri

            inserted_for_resource = 0
            for draft in resource_records:
                if draft.provenance_type != expected_provenance_type:
                    raise ValueError(
                        f"{source.code} records must use "
                        f"{expected_provenance_type.value} provenance."
                    )

                existing_record_id = session.scalar(
                    select(SourceRecord.id).where(
                        SourceRecord.snapshot_id == snapshot.id,
                        SourceRecord.record_hash == draft.record_hash,
                    )
                )
                if existing_record_id is not None:
                    duplicate_count += 1
                    continue

                source_record = SourceRecord(
                    id=uuid4(),
                    source_id=source.id,
                    snapshot_id=snapshot.id,
                    external_id=draft.external_id,
                    record_locator=draft.record_locator,
                    original_url=resource.url,
                    retrieved_at=resource.retrieved_at,
                    reporting_period_start=draft.reporting_period_start,
                    reporting_period_end=draft.reporting_period_end,
                    raw_payload=draft.raw_payload,
                    record_hash=draft.record_hash,
                    parser_version=draft.parser_version,
                )
                session.add(source_record)
                session.flush()
                create_data_provenance(
                    session,
                    provenance_type=draft.provenance_type,
                    source_id=source.id,
                    source_record_id=source_record.id,
                    notes=(
                        draft.provenance_notes
                        or f"{source.code} source record with "
                        f"{draft.provenance_type.value} provenance."
                    ),
                )
                record_count += 1
                inserted_for_resource += 1

            if is_new_snapshot:
                state = "STORED"
            elif inserted_for_resource:
                state = "REUSED_FOR_RECORD_IMPORT"
            else:
                state = "UNCHANGED"

            datasets.append(
                {
                    "resource": resource.resource_key,
                    "sha256": resource.sha256,
                    "state": state,
                    "selected_records": len(resource_records),
                    "new_records": inserted_for_resource,
                    "storage_uri": storage_uri,
                }
            )

        return {
            "snapshot_count": snapshot_count,
            "record_count": record_count,
            "duplicate_count": duplicate_count,
            "datasets": datasets,
        }

    def _store_resource(self, source_code: str, resource: RetrievedResource) -> str:
        actual_hash = hashlib.sha256(resource.content).hexdigest()
        if actual_hash != resource.sha256:
            raise ValueError("Downloaded resource hash changed before snapshot storage.")

        destination = (
            self.storage_root / source_code.lower() / resource.sha256 / resource.file_name
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            existing_hash = hashlib.sha256(destination.read_bytes()).hexdigest()
            if existing_hash != resource.sha256:
                raise ValueError("Existing content-addressed snapshot has a hash mismatch.")
            return destination.resolve().as_uri()

        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=".snapshot-", dir=destination.parent, delete=False
            ) as temporary:
                temporary.write(resource.content)
                temporary.flush()
                temporary_path = Path(temporary.name)
            temporary_path.replace(destination)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

        return destination.resolve().as_uri()

    @staticmethod
    def _report(run: SourceIngestionRun, source_code: str) -> IngestionExecutionReport:
        return IngestionExecutionReport(
            run_id=run.id,
            source_code=source_code,
            status=run.status,
            attempt_count=run.attempt_count,
            snapshot_count=run.snapshot_count,
            record_count=run.record_count,
            duplicate_count=run.duplicate_count,
            error_code=run.error_code,
            error_message=run.error_message,
        )
