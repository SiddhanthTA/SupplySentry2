"""Offline parser and mocked-HTTP tests for the USGS MCS 2026 connector."""

import csv
import hashlib
import io
import json
from datetime import UTC, datetime

import httpx
import pytest

from app.ingestion.connectors.usgs_mcs_2026 import (
    DATASET_DOI,
    PARSER_VERSION,
    TARGET_CSV_NAME,
    UsgsMcs2026Connector,
    UsgsMcsDataError,
    parse_usgs_mcs_resource,
)
from app.ingestion.contracts import ConnectorCollectionError, RetrievedResource
from app.models.enums import IngestionAttemptStatus, ProvenanceType

HEADERS = (
    "MCS Chapter",
    "Section",
    "Commodity",
    "Country",
    "Statistics",
    "Statistics_detail",
    "Unit",
    "Year",
    "Value",
    "Notes",
    "Is critical mineral 2025",
    "Other notes",
)

ROWS = [
    (
        "LITHIUM", "World Mine Production and Reserves", "Lithium", "Australia",
        "Production", "Mine production", "metric tons", "2025", "88,000", "E", "Yes",
        "Estimated",
    ),
    (
        "NICKEL", "World Mine Production and Reserves", "Nickel", "Indonesia",
        "Production", "Mine production", "metric tons", "2025", "2,400,000", "E", "Yes",
        "Estimated",
    ),
    (
        "COBALT", "World Mine Production and Reserves", "Cobalt", "Congo (Kinshasa)",
        "Production", "Mine production", "metric tons", "2025", "220,000", "E", "Yes",
        "Estimated",
    ),
    (
        "GRAPHITE", "World Mine Production and Reserves", "Graphite (natural)", "China",
        "Production", "Mine production", "metric tons", "2025", "1,300,000", "E", "Yes",
        "Estimated",
    ),
    (
        "COPPER", "World Mine Production and Reserves", "Copper", "Chile", "Production",
        "Mine production", "thousand metric tons", "2025", "5.3", "E", "Yes", "Estimated",
    ),
    (
        "RARE EARTHS", "World Mine Production and Reserves", "Rare earths", "China",
        "Production", "Mine production", "metric tons", "2025", "270,000", "E", "Yes",
        "Estimated",
    ),
    (
        "LITHIUM", "Salient Statistics—United States", "Lithium", "United States",
        "Consumption", "Apparent consumption", "metric tons", "2025", "W", "Withheld",
        "Yes", "",
    ),
    (
        "LITHIUM", "World Mine Production and Reserves", "Lithium", "Canada", "Reserves",
        "Reserves", "metric tons", "2025", "NA", "", "Yes", "",
    ),
]


def csv_bytes(rows=None, headers=HEADERS, encoding="utf-8") -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows if rows is not None else ROWS)
    return output.getvalue().encode(encoding)


def make_resource(body=None, *, metadata=None) -> RetrievedResource:
    content = body if body is not None else csv_bytes()
    return RetrievedResource(
        resource_key="mcs2026_csv",
        url="https://www.sciencebase.gov/data/MCS2026_Commodities_Data.csv",
        file_name=TARGET_CSV_NAME,
        content=content,
        media_type="text/csv",
        content_encoding="identity",
        etag='"mcs2026-fixture"',
        last_modified=None,
        retrieved_at=datetime(2026, 12, 30, tzinfo=UTC),
        sha256=hashlib.sha256(content).hexdigest(),
        dataset_version="MCS 2026 fixture",
        metadata={
            "sciencebase_item_id": "fixture-item",
            "sciencebase_item_title": (
                "Mineral Commodity Summaries 2026 Data Release — "
                "Commodity Salient U.S. and World Statistics"
            ),
            **(metadata or {}),
        },
    )


def item_payload(csv_url="https://www.sciencebase.gov/download/MCS2026_Commodities_Data.csv"):
    return {
        "id": "fixture-item",
        "title": (
            "Mineral Commodity Summaries 2026 Data Release — "
            "Commodity Salient U.S. and World Statistics"
        ),
        "files": [
            {
                "name": TARGET_CSV_NAME,
                "url": csv_url,
                "size": len(csv_bytes()),
                "contentType": "text/csv",
            },
            {
                "name": "MCS2026_Commodities_Data.xml",
                "url": "https://www.sciencebase.gov/download/metadata.xml",
            },
        ],
    }


def test_parser_preserves_all_target_rows_and_published_values() -> None:
    records, summary, warnings = parse_usgs_mcs_resource(make_resource())

    assert len(records) == 8
    assert summary["row_count"] == 8
    assert summary["selected_material_row_count"] == 8
    assert set(summary["selected_rows_by_material"]) == {
        "Lithium", "Nickel", "Cobalt", "Graphite", "Copper", "Rare earths"
    }
    assert all(
        record.provenance_type == ProvenanceType.HISTORICAL_BENCHMARK
        for record in records
    )
    assert all(record.parser_version == PARSER_VERSION for record in records)
    assert "annual" in warnings[0].casefold()

    withheld = next(
        record for record in records
        if record.raw_payload["source_row"]["Value"] == "W"
    )
    unavailable = next(
        record for record in records
        if record.raw_payload["source_row"]["Value"] == "NA"
    )
    assert withheld.raw_payload["source_row"]["Value"] == "W"
    assert unavailable.raw_payload["source_row"]["Value"] == "NA"
    assert withheld.reporting_period_start == datetime(2025, 1, 1, tzinfo=UTC)
    assert withheld.reporting_period_end == datetime(2025, 12, 31, 23, 59, 59, tzinfo=UTC)
    assert withheld.raw_payload["dataset"]["data_release_doi"] == DATASET_DOI


def test_parser_uses_windows_1252_fallback_without_rewriting_text() -> None:
    rows = list(ROWS)
    row = list(rows[0])
    row[-1] = "Estimated; see note — source wording"
    rows[0] = tuple(row)

    records, summary, _ = parse_usgs_mcs_resource(
        make_resource(csv_bytes(rows, encoding="cp1252"))
    )
    lithium = next(
        record for record in records
        if record.raw_payload["source_row"]["Commodity"] == "Lithium"
        and record.raw_payload["source_row"]["Country"] == "Australia"
    )

    assert summary["encoding"] == "cp1252"
    assert lithium.raw_payload["source_row"]["Other notes"] == (
        "Estimated; see note — source wording"
    )


def test_unrelated_qualitative_rows_do_not_fail_target_material_quality_gate() -> None:
    unrelated = (
        "GEMSTONES",
        "Salient Statistics—United States",
        "Gemstones",
        "United States",
        "Price",
        "Price",
        "",
        "2025",
        "Variable, depending on size, type, and quality",
        "",
        "",
        "",
    )
    records, summary, _ = parse_usgs_mcs_resource(
        make_resource(csv_bytes([*ROWS, unrelated]))
    )

    assert len(records) == 8
    assert summary["all_rows_missing_dimensions"] == {"unit": 1}
    assert summary["selected_missing_required_dimensions"] == {}


def test_target_material_missing_unit_fails_quality_gate() -> None:
    rows = list(ROWS)
    broken = list(rows[0])
    broken[6] = ""
    rows[0] = tuple(broken)

    with pytest.raises(UsgsMcsDataError, match="blank required dimensions"):
        parse_usgs_mcs_resource(make_resource(csv_bytes(rows)))


def test_duplicate_candidate_key_is_reported_and_distinct_rows_are_preserved() -> None:
    duplicate = list(ROWS[0])
    duplicate[-1] = "A different published note"
    records, summary, warnings = parse_usgs_mcs_resource(
        make_resource(csv_bytes([*ROWS, tuple(duplicate)]))
    )

    assert len(records) == 9
    assert summary["duplicate_candidate_row_keys"] == 1
    assert any("duplicate candidate" in warning for warning in warnings)


def test_missing_target_material_group_fails_closed() -> None:
    rows = [row for row in ROWS if row[0] != "COBALT"]

    with pytest.raises(UsgsMcsDataError, match="missing target material groups"):
        parse_usgs_mcs_resource(make_resource(csv_bytes(rows)))


def test_connector_discovers_item_and_downloads_only_the_target_csv() -> None:
    csv_body = csv_bytes()
    calls = []
    attempts = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url)
        if request.url.path.endswith("/items"):
            payload = {
                "items": [
                    {
                        "id": "fixture-item",
                        "title": item_payload()["title"],
                    }
                ]
            }
            return httpx.Response(
                200,
                headers={"Content-Type": "application/json"},
                content=json.dumps(payload).encode(),
            )
        if request.url.path.endswith("/item/fixture-item"):
            return httpx.Response(
                200,
                headers={"Content-Type": "application/json"},
                content=json.dumps(item_payload()).encode(),
            )
        if request.url.path.endswith(TARGET_CSV_NAME):
            return httpx.Response(
                200,
                headers={"Content-Type": "text/csv", "ETag": '"fixture"'},
                content=csv_body,
            )
        return httpx.Response(404)

    connector = UsgsMcs2026Connector(
        client_factory=lambda: httpx.Client(
            transport=httpx.MockTransport(handler),
            follow_redirects=False,
        ),
        sleep_fn=lambda _: None,
    )
    collection = connector.collect(on_attempt=attempts.append)

    assert len(calls) == 3
    assert len(collection.resources) == 1
    assert collection.resources[0].file_name == TARGET_CSV_NAME
    assert len(collection.records) == 8
    assert len(attempts) == 3
    assert all(item.status == IngestionAttemptStatus.SUCCEEDED for item in attempts)
    assert all("metadata.xml" not in str(url) for url in calls)
    assert collection.resources[0].metadata["sciencebase_item_id"] == "fixture-item"


def test_connector_fails_closed_when_search_item_is_ambiguous() -> None:
    attempts = []

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"Content-Type": "application/json"},
            json={
                "items": [
                    {"id": "one", "title": "2026 Commodity Salient U.S. and World Statistics"},
                    {"id": "two", "title": "2026 Commodity Salient U.S. and World Statistics"},
                ]
            },
        )

    connector = UsgsMcs2026Connector(
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(handler)),
        sleep_fn=lambda _: None,
    )
    with pytest.raises(ConnectorCollectionError) as captured:
        connector.collect(on_attempt=attempts.append)

    assert captured.value.error_code == "INVALID_DATASET"
    assert len(attempts) == 1
    assert attempts[0].status == IngestionAttemptStatus.SUCCEEDED


def test_connector_refuses_redirect_outside_official_hosts() -> None:
    attempts = []

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(302, headers={"Location": "https://example.invalid/data.csv"})

    connector = UsgsMcs2026Connector(
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(handler)),
        sleep_fn=lambda _: None,
    )
    with pytest.raises(ConnectorCollectionError) as captured:
        connector.collect(on_attempt=attempts.append)

    assert captured.value.error_code == "REDIRECT_HOST_NOT_ALLOWED"
    assert len(attempts) == 1
    assert attempts[0].status == IngestionAttemptStatus.FAILED


def test_connector_does_not_retry_forbidden_http_response() -> None:
    attempts = []

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(403)

    connector = UsgsMcs2026Connector(
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(handler)),
        sleep_fn=lambda _: None,
    )
    with pytest.raises(ConnectorCollectionError) as captured:
        connector.collect(on_attempt=attempts.append)

    assert captured.value.error_code == "HTTP_403"
    assert len(attempts) == 1
    assert attempts[0].status == IngestionAttemptStatus.FAILED
