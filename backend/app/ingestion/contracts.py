"""Shared contracts for source-specific connectors."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from app.models.enums import IngestionAttemptStatus, ProvenanceType


@dataclass(frozen=True)
class ResourceAttempt:
    resource_key: str
    request_url: str
    attempt_number: int
    status: IngestionAttemptStatus
    started_at: datetime
    completed_at: datetime
    http_status: int | None = None
    response_sha256: str | None = None
    response_bytes: int | None = None
    retry_delay_seconds: float | None = None
    error_code: str | None = None
    error_message: str | None = None


@dataclass(frozen=True)
class RetrievedResource:
    resource_key: str
    url: str
    file_name: str
    content: bytes
    media_type: str | None
    content_encoding: str | None
    etag: str | None
    last_modified: str | None
    retrieved_at: datetime
    sha256: str
    dataset_version: str | None = None
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class SourceRecordDraft:
    resource_key: str
    external_id: str
    record_locator: str
    raw_payload: dict[str, Any]
    record_hash: str
    provenance_type: ProvenanceType
    parser_version: str
    reporting_period_start: datetime | None = None
    reporting_period_end: datetime | None = None
    provenance_notes: str | None = None


@dataclass(frozen=True)
class ConnectorCollection:
    resources: tuple[RetrievedResource, ...]
    records: tuple[SourceRecordDraft, ...]
    warnings: tuple[str, ...] = ()


class ConnectorCollectionError(RuntimeError):
    """A connector failed after zero or more resources were retrieved."""

    def __init__(
        self,
        error_code: str,
        message: str,
        partial_resources: tuple[RetrievedResource, ...] = (),
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.partial_resources = partial_resources


class SourceConnector(Protocol):
    source_code: str
    parser_version: str
    provenance_type: ProvenanceType

    def collect(
        self,
        *,
        on_attempt: Callable[[ResourceAttempt], None],
    ) -> ConnectorCollection:
        """Retrieve, validate and normalize one source without database access."""
