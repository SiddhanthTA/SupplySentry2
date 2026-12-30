"""Offline parser and mocked-HTTP tests for the OurAirports connector."""

import csv
import hashlib
import io
from datetime import UTC, datetime

import httpx
import pytest

from app.ingestion.connectors.ourairports import (
    DATASETS,
    OurAirportsConnector,
    OurAirportsDataError,
    parse_ourairports_resources,
)
from app.ingestion.contracts import ConnectorCollectionError, RetrievedResource
from app.models.enums import IngestionAttemptStatus, ProvenanceType

AIRPORT_HEADERS = (
    "id", "ident", "type", "name", "latitude_deg", "longitude_deg",
    "iso_country", "iso_region", "icao_code", "gps_code", "iata_code", "local_code",
)
RUNWAY_HEADERS = (
    "id", "airport_ref", "airport_ident", "length_ft", "width_ft", "surface", "closed",
)
COUNTRY_HEADERS = ("id", "code", "name")
REGION_HEADERS = ("id", "code", "iso_country", "name")

# These are synthetic test fixtures, not real provider observations.
AIRPORT_FIXTURES = (
    ("101", "VOMM", "VOMM", "VOMM", "MAA", "IN-TN"),
    ("102", "VABB", "VABB", "VABB", "BOM", "IN-MH"),
    ("103", "VEVZ", "VOVZ", "VOVZ", "", "IN-AP"),
    ("104", "VOVI", "VOVI", "VOVI", "VTZ", "IN-AP"),
    ("105", "VECC", "VECC", "VECC", "CCU", "IN-WB"),
    ("106", "VOCI", "VOCI", "VOCI", "COK", "IN-KL"),
)


def _csv_bytes(headers, rows) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def fixture_bodies() -> dict[str, bytes]:
    airports = []
    runways = []
    for index, item in enumerate(AIRPORT_FIXTURES):
        airport_id, ident, icao, gps, iata, region = item
        airports.append(
            {
                "id": airport_id,
                "ident": ident,
                "type": "large_airport",
                "name": f"Synthetic Airport {index + 1}",
                "latitude_deg": str(10 + index),
                "longitude_deg": str(70 + index),
                "iso_country": "IN",
                "iso_region": region,
                "icao_code": icao,
                "gps_code": gps,
                "iata_code": iata,
                "local_code": "",
            }
        )
        runways.append(
            {
                "id": str(201 + index),
                "airport_ref": airport_id,
                "airport_ident": ident,
                "length_ft": "9000",
                "width_ft": "150",
                "surface": "ASP",
                "closed": "0",
            }
        )

    countries = [{"id": "356", "code": "IN", "name": "India"}]
    regions = [
        {
            "id": str(401 + index),
            "code": code,
            "iso_country": "IN",
            "name": f"Synthetic Region {index + 1}",
        }
        for index, code in enumerate(("IN-TN", "IN-MH", "IN-AP", "IN-WB", "IN-KL"))
    ]
    return {
        "airports": _csv_bytes(AIRPORT_HEADERS, airports),
        "runways": _csv_bytes(RUNWAY_HEADERS, runways),
        "countries": _csv_bytes(COUNTRY_HEADERS, countries),
        "regions": _csv_bytes(REGION_HEADERS, regions),
    }


def make_resources(bodies=None):
    contents = bodies or fixture_bodies()
    return tuple(
        RetrievedResource(
            resource_key=key,
            url=f"https://fixture.invalid/{file_name}",
            file_name=file_name,
            content=contents[key],
            media_type="text/csv",
            content_encoding="identity",
            etag=None,
            last_modified=None,
            retrieved_at=datetime(2026, 12, 30, tzinfo=UTC),
            sha256=hashlib.sha256(contents[key]).hexdigest(),
        )
        for key, file_name, _ in DATASETS
    )


def test_parser_selects_six_airports_and_linked_landing_surfaces() -> None:
    records = parse_ourairports_resources(make_resources())
    counts = {}
    for record in records:
        counts[record.resource_key] = counts.get(record.resource_key, 0) + 1

    assert counts == {"airports": 6, "runways": 6, "countries": 1, "regions": 5}
    assert all(record.provenance_type == ProvenanceType.STATIC_REFERENCE for record in records)


def test_parser_ignores_foreign_local_code_collision_with_chennai_iata() -> None:
    bodies = fixture_bodies()
    rows = list(csv.DictReader(io.StringIO(bodies["airports"].decode("utf-8"))))
    rows.append(
        {
            "id": "999",
            "ident": "AYMQ",
            "type": "small_airport",
            "name": "Malam Airport",
            "latitude_deg": "-8.7",
            "longitude_deg": "143.7",
            "iso_country": "PG",
            "iso_region": "PG-WPD",
            "icao_code": "AYMQ",
            "gps_code": "AYMQ",
            "iata_code": "MQO",
            "local_code": "MAA",
        }
    )
    bodies["airports"] = _csv_bytes(AIRPORT_HEADERS, rows)

    records = parse_ourairports_resources(make_resources(bodies))
    chennai = next(
        record for record in records
        if record.resource_key == "airports"
        and record.raw_payload["ident"] == "VOMM"
    )

    assert chennai.raw_payload["name"] == "Synthetic Airport 1"
    assert "matched_by=ident+icao_code+gps_code" in chennai.record_locator
    assert all(record.raw_payload.get("id") != "999" for record in records)


def test_ins_dega_is_matched_by_icao_or_gps_not_ident_alone() -> None:
    records = parse_ourairports_resources(make_resources())
    vovz = next(
        record for record in records
        if record.resource_key == "airports"
        and record.raw_payload["icao_code"] == "VOVZ"
    )

    assert vovz.raw_payload["ident"] == "VEVZ"
    assert "matched_by=icao_code+gps_code" in vovz.record_locator


def test_static_closed_field_is_preserved_without_live_status_inference() -> None:
    bodies = fixture_bodies()
    rows = list(csv.DictReader(io.StringIO(bodies["runways"].decode("utf-8"))))
    rows[0]["closed"] = "1"
    bodies["runways"] = _csv_bytes(RUNWAY_HEADERS, rows)

    records = parse_ourairports_resources(make_resources(bodies))
    runway = next(record for record in records if record.resource_key == "runways")
    assert runway.raw_payload["closed"] == "1"


def test_parser_rejects_ambiguous_airport_crosswalk() -> None:
    bodies = fixture_bodies()
    rows = list(csv.DictReader(io.StringIO(bodies["airports"].decode("utf-8"))))
    duplicate = dict(rows[0])
    duplicate["id"] = "999"
    duplicate["ident"] = "SYNTHETIC-DUPLICATE"
    rows.append(duplicate)
    bodies["airports"] = _csv_bytes(AIRPORT_HEADERS, rows)

    with pytest.raises(OurAirportsDataError, match="exactly one airport row"):
        parse_ourairports_resources(make_resources(bodies))


def test_parser_rejects_conflicting_landing_surface_references() -> None:
    bodies = fixture_bodies()
    rows = list(csv.DictReader(io.StringIO(bodies["runways"].decode("utf-8"))))
    rows[0]["airport_ident"] = "VABB"
    bodies["runways"] = _csv_bytes(RUNWAY_HEADERS, rows)

    with pytest.raises(OurAirportsDataError, match="conflicting"):
        parse_ourairports_resources(make_resources(bodies))


def test_parser_rejects_missing_region_reference() -> None:
    bodies = fixture_bodies()
    rows = [
        row for row in csv.DictReader(io.StringIO(bodies["regions"].decode("utf-8")))
        if row["code"] != "IN-KL"
    ]
    bodies["regions"] = _csv_bytes(REGION_HEADERS, rows)

    with pytest.raises(OurAirportsDataError, match="does not resolve"):
        parse_ourairports_resources(make_resources(bodies))


def test_connector_retries_bounded_server_error_and_records_each_attempt() -> None:
    bodies = fixture_bodies()
    counters = {}
    attempts = []

    def handler(request: httpx.Request) -> httpx.Response:
        name = request.url.path.rsplit("/", 1)[-1]
        counters[name] = counters.get(name, 0) + 1
        if name == "airports.csv" and counters[name] == 1:
            return httpx.Response(503, headers={"Retry-After": "0"})
        key = name.removesuffix(".csv")
        return httpx.Response(
            200,
            headers={"Content-Type": "text/csv", "ETag": f'"{key}-fixture"'},
            content=bodies[key],
        )

    connector = OurAirportsConnector(
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(handler)),
        sleep_fn=lambda _: None,
        inter_file_delay_seconds=0,
    )
    collection = connector.collect(on_attempt=attempts.append)

    assert len(collection.resources) == 4
    assert len(collection.records) == 18
    assert len(attempts) == 5
    assert attempts[0].status == IngestionAttemptStatus.RETRYABLE_FAILURE
    assert attempts[1].status == IngestionAttemptStatus.SUCCEEDED


def test_connector_does_not_retry_forbidden_http_response() -> None:
    attempts = []

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(403)

    connector = OurAirportsConnector(
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(handler)),
        sleep_fn=lambda _: None,
        inter_file_delay_seconds=0,
    )
    with pytest.raises(ConnectorCollectionError) as captured:
        connector.collect(on_attempt=attempts.append)

    assert captured.value.error_code == "HTTP_403"
    assert len(attempts) == 1
    assert attempts[0].status == IngestionAttemptStatus.FAILED
