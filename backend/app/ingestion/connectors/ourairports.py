"""OurAirports static airport and landing-surface reference connector."""

import csv
import hashlib
import io
import json
import time
from collections import Counter
from collections.abc import Callable

import httpx

from app.models.enums import ProvenanceType

from ..contracts import (
    ConnectorCollection,
    ConnectorCollectionError,
    ResourceAttempt,
    RetrievedResource,
    SourceRecordDraft,
)
from ..http import IngestionTransportError, fetch_resource

PARSER_VERSION = "ourairports-1.0.0"
BASE_URL = "https://davidmegginson.github.io/ourairports-data"
MAX_FILE_BYTES = 35 * 1024 * 1024
AIRPORT_CODE_FIELDS = ("ident", "icao_code", "gps_code", "iata_code", "local_code")

DATASETS = (
    ("airports", "airports.csv", (
        "id", "ident", "type", "name", "latitude_deg", "longitude_deg",
        "iso_country", "iso_region", "icao_code", "gps_code", "iata_code", "local_code",
    )),
    ("runways", "runways.csv", (
        "id", "airport_ref", "airport_ident", "length_ft", "width_ft", "surface", "closed",
    )),
    ("countries", "countries.csv", ("id", "code", "name")),
    ("regions", "regions.csv", ("id", "code", "iso_country", "name")),
)

# These facilities were reconciled in the Stage C/D2 source research.
AIRPORT_TARGETS = {
    "Chennai": ("VOMM", "MAA"),
    "Mumbai": ("VABB", "BOM"),
    "INS Dega": ("VOVZ",),
    "Bhogapuram": ("VOVI", "VTZ"),
    "Kolkata": ("VECC", "CCU"),
    "Cochin": ("VOCI", "COK"),
}

WARNINGS = (
    "OurAirports is community-maintained reference data and provides no accuracy "
    "or fitness guarantee.",
    "A runways.csv row is a landing surface and may represent a runway, helipad or waterway.",
    "The source closed field is static reference data, not live runway availability or a NOTAM.",
    "Last-Modified describes a file snapshot, not when each airport record was surveyed.",
    "The import is limited to six researched airports, their linked landing "
    "surfaces, India and related regions.",
)


class OurAirportsDataError(ValueError):
    """The downloaded CSVs do not satisfy the tested reference-data contract."""


class OurAirportsConnector:
    source_code = "OURAIRPORTS"
    parser_version = PARSER_VERSION
    provenance_type = ProvenanceType.STATIC_REFERENCE

    def __init__(
        self,
        *,
        client_factory: Callable[[], httpx.Client] | None = None,
        sleep_fn=time.sleep,
        inter_file_delay_seconds: float = 0.5,
    ) -> None:
        self.client_factory = client_factory or self._default_client
        self.sleep_fn = sleep_fn
        self.inter_file_delay_seconds = inter_file_delay_seconds

    @staticmethod
    def _default_client() -> httpx.Client:
        return httpx.Client(
            timeout=httpx.Timeout(connect=10.0, read=45.0, write=10.0, pool=10.0),
            follow_redirects=True,
            headers={"User-Agent": "SupplySentry2/1.0 (static reference-data import)"},
        )

    def collect(
        self,
        *,
        on_attempt: Callable[[ResourceAttempt], None],
    ) -> ConnectorCollection:
        resources: list[RetrievedResource] = []
        try:
            with self.client_factory() as client:
                for index, (resource_key, file_name, _) in enumerate(DATASETS):
                    resources.append(
                        fetch_resource(
                            client,
                            resource_key=resource_key,
                            url=f"{BASE_URL}/{file_name}",
                            file_name=file_name,
                            on_attempt=on_attempt,
                            max_retries=2,
                            max_bytes=MAX_FILE_BYTES,
                            sleep_fn=self.sleep_fn,
                        )
                    )
                    if index < len(DATASETS) - 1:
                        self.sleep_fn(self.inter_file_delay_seconds)
        except IngestionTransportError as exc:
            raise ConnectorCollectionError(
                exc.error_code, str(exc), tuple(resources)
            ) from exc

        try:
            records = parse_ourairports_resources(tuple(resources))
        except (OurAirportsDataError, csv.Error, UnicodeDecodeError) as exc:
            raise ConnectorCollectionError(
                "INVALID_DATASET", str(exc), tuple(resources)
            ) from exc

        return ConnectorCollection(
            resources=tuple(resources),
            records=tuple(records),
            warnings=WARNINGS,
        )


def _read_csv(
    resource: RetrievedResource,
    required_fields: tuple[str, ...],
) -> list[dict[str, str]]:
    csv.field_size_limit(10 * 1024 * 1024)
    text = resource.content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    headers = reader.fieldnames or []
    if not headers:
        raise OurAirportsDataError(f"{resource.file_name} has no CSV header.")
    if len(headers) != len(set(headers)):
        raise OurAirportsDataError(f"{resource.file_name} has duplicate column names.")
    missing = sorted(set(required_fields) - set(headers))
    if missing:
        raise OurAirportsDataError(
            f"{resource.file_name} is missing required columns: {', '.join(missing)}."
        )

    rows = []
    for row_number, row in enumerate(reader, start=2):
        if None in row or any(value is None for value in row.values()):
            raise OurAirportsDataError(
                f"{resource.file_name} has a malformed row at line {row_number}."
            )
        rows.append(dict(row))
    if not rows:
        raise OurAirportsDataError(f"{resource.file_name} contains no data rows.")
    return rows


def _value(row: dict[str, str], field: str) -> str:
    return (row.get(field) or "").strip()


def _assert_unique_ids(rows: list[dict[str, str]], dataset_name: str) -> None:
    values = [_value(row, "id") for row in rows]
    if any(not value for value in values):
        raise OurAirportsDataError(f"{dataset_name} contains a blank id.")
    duplicates = [value for value, count in Counter(values).items() if count > 1]
    if duplicates:
        raise OurAirportsDataError(
            f"{dataset_name} contains duplicate ids: {', '.join(duplicates[:5])}."
        )


def _record_draft(
    resource_key: str,
    file_name: str,
    row: dict[str, str],
    *,
    locator_suffix: str = "",
) -> SourceRecordDraft:
    external_id = _value(row, "id")
    if not external_id:
        raise OurAirportsDataError(f"{file_name} contains a record without an id.")
    canonical = json.dumps(
        row, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return SourceRecordDraft(
        resource_key=resource_key,
        external_id=external_id,
        record_locator=f"{file_name}#id={external_id}{locator_suffix}",
        raw_payload=dict(row),
        record_hash=hashlib.sha256(canonical).hexdigest(),
        provenance_type=ProvenanceType.STATIC_REFERENCE,
        parser_version=PARSER_VERSION,
        provenance_notes=(
            "Static OurAirports reference row; it does not establish current "
            "airport or landing-surface operational status."
        ),
    )


def parse_ourairports_resources(
    resources: tuple[RetrievedResource, ...],
) -> list[SourceRecordDraft]:
    """Validate and select six researched airports and related reference rows."""
    resource_by_key = {resource.resource_key: resource for resource in resources}
    required_keys = {definition[0] for definition in DATASETS}
    if set(resource_by_key) != required_keys:
        missing = sorted(required_keys - set(resource_by_key))
        raise OurAirportsDataError(
            f"The OurAirports package is incomplete; missing: {', '.join(missing)}."
        )

    parsed = {
        key: _read_csv(resource_by_key[key], required_fields)
        for key, _, required_fields in DATASETS
    }
    airports = parsed["airports"]
    runways = parsed["runways"]
    countries = parsed["countries"]
    regions = parsed["regions"]
    _assert_unique_ids(airports, "airports.csv")
    _assert_unique_ids(runways, "runways.csv")

    selected_airports: list[dict[str, str]] = []
    selected_by_id: dict[str, dict[str, str]] = {}
    selected_by_ident: dict[str, dict[str, str]] = {}
    matched_code_fields: dict[str, tuple[str, ...]] = {}

    for target_name, target_codes in AIRPORT_TARGETS.items():
        code_set = set(target_codes)

        # Prefer globally meaningful airport identifiers. local_code is not a
        # reliable crosswalk: it can collide with another country's IATA code.
        strong_fields = ("ident", "icao_code", "gps_code")
        strong_matches = [
            row for row in airports
            if _value(row, "iso_country") == "IN"
            and code_set.intersection(
                {_value(row, field) for field in strong_fields}
            )
        ]

        # IATA is a fallback only, and is constrained to the researched country.
        # A strong ICAO/OurAirports identifier always takes precedence.
        matches = strong_matches or [
            row for row in airports
            if _value(row, "iso_country") == "IN"
            and _value(row, "iata_code") in code_set
        ]
        matched_fields = strong_fields if strong_matches else ("iata_code",)

        if len(matches) != 1:
            raise OurAirportsDataError(
                f"{target_name} must match exactly one airport row in India; "
                f"found {len(matches)}."
            )

        airport = matches[0]
        if _value(airport, "iso_country") != "IN":
            raise OurAirportsDataError(f"{target_name} resolved outside India.")
        if not _value(airport, "iso_region"):
            raise OurAirportsDataError(f"{target_name} has no administrative-region code.")
        try:
            latitude = float(_value(airport, "latitude_deg"))
            longitude = float(_value(airport, "longitude_deg"))
        except ValueError as exc:
            raise OurAirportsDataError(
                f"{target_name} has missing or invalid coordinates."
            ) from exc
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise OurAirportsDataError(
                f"{target_name} has coordinates outside valid bounds."
            )

        airport_id = _value(airport, "id")
        airport_ident = _value(airport, "ident")
        if airport_id in selected_by_id or airport_ident in selected_by_ident:
            raise OurAirportsDataError(
                f"{target_name} duplicates a previously selected airport identity."
            )
        selected_airports.append(airport)
        selected_by_id[airport_id] = airport
        selected_by_ident[airport_ident] = airport
        matched_code_fields[airport_id] = tuple(
            field for field in matched_fields
            if _value(airport, field) in code_set
        )

    india_rows = [row for row in countries if _value(row, "code") == "IN"]
    if len(india_rows) != 1:
        raise OurAirportsDataError(
            f"countries.csv must contain exactly one India row; found {len(india_rows)}."
        )

    selected_region_codes = {_value(row, "iso_region") for row in selected_airports}
    selected_regions = [
        row for row in regions
        if _value(row, "iso_country") == "IN"
        and _value(row, "code") in selected_region_codes
    ]
    region_counts = Counter(_value(row, "code") for row in selected_regions)
    missing_regions = sorted(
        code for code in selected_region_codes if region_counts[code] != 1
    )
    if missing_regions:
        raise OurAirportsDataError(
            "regions.csv does not resolve selected airport regions exactly once: "
            + ", ".join(missing_regions)
        )

    selected_runways: list[dict[str, str]] = []
    surface_counts: Counter[str] = Counter()
    for runway in runways:
        airport_ref = _value(runway, "airport_ref")
        airport_ident = _value(runway, "airport_ident")
        by_id = selected_by_id.get(airport_ref)
        by_ident = selected_by_ident.get(airport_ident)
        if by_id is None and by_ident is None:
            continue
        if by_id is None or by_ident is None or by_id is not by_ident:
            raise OurAirportsDataError(
                "A selected landing-surface row has missing or conflicting "
                "airport_ref/airport_ident references."
            )
        selected_runways.append(runway)
        surface_counts[airport_ref] += 1

    missing_surfaces = [
        _value(airport, "ident")
        for airport in selected_airports
        if surface_counts[_value(airport, "id")] == 0
    ]
    if missing_surfaces:
        raise OurAirportsDataError(
            "No landing-surface row was linked for: " + ", ".join(missing_surfaces)
        )

    records = [
        _record_draft(
            "airports", "airports.csv", airport,
            locator_suffix=f";matched_by={'+'.join(matched_code_fields[_value(airport, 'id')])}",
        )
        for airport in selected_airports
    ]
    records.extend(
        _record_draft("runways", "runways.csv", row) for row in selected_runways
    )
    records.append(_record_draft("countries", "countries.csv", india_rows[0]))
    records.extend(
        _record_draft("regions", "regions.csv", row) for row in selected_regions
    )
    return records
