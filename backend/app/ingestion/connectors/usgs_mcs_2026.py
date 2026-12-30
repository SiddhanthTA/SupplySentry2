"""USGS Mineral Commodity Summaries 2026 annual benchmark connector."""

import csv
import hashlib
import io
import json
import re
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode, urljoin, urlsplit

import httpx

from app.models.enums import IngestionAttemptStatus, ProvenanceType

from ..contracts import (
    ConnectorCollection,
    ConnectorCollectionError,
    ResourceAttempt,
    RetrievedResource,
    SourceRecordDraft,
)
from ..http import safe_request_url

PARSER_VERSION = "usgs-mcs-2026-1.0.1"
SCIENCEBASE_ROOT = "https://www.sciencebase.gov/catalog"
SEARCH_QUERY = "Mineral Commodity Summaries 2026"
TARGET_TITLE_PHRASE = "Commodity Salient U.S. and World Statistics"
TARGET_CSV_NAME = "MCS2026_Commodities_Data.csv"
DATASET_DOI = "https://doi.org/10.5066/P1WKQ63T"
PUBLICATION_DOI = "https://doi.org/10.3133/mcs2026"
TERMS_URL = "https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release"
CC0_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
USER_AGENT = "SupplySentry2/1.0 (USGS MCS 2026 academic benchmark import)"
MAX_SEARCH_BYTES = 5 * 1024 * 1024
MAX_ITEM_BYTES = 8 * 1024 * 1024
MAX_CSV_BYTES = 20 * 1024 * 1024
MAX_REDIRECTS = 5
MAX_RETRIES = 2
MAX_RETRY_DELAY_SECONDS = 30.0
RETRYABLE_STATUSES = {500, 502, 503, 504}
REDIRECT_STATUSES = {301, 302, 303, 307, 308}
ALLOWED_HOST_SUFFIXES = (".sciencebase.gov", ".usgs.gov")

MATERIAL_PATTERNS = (
    ("Lithium", re.compile(r"\blithium\b", re.I)),
    ("Nickel", re.compile(r"\bnickel\b", re.I)),
    ("Cobalt", re.compile(r"\bcobalt\b", re.I)),
    ("Graphite", re.compile(r"\bgraphite\b", re.I)),
    ("Copper", re.compile(r"\bcopper\b", re.I)),
    ("Rare earths", re.compile(r"\brare\s+earths?\b", re.I)),
)
FIELD_ALIASES = {
    "chapter": ("mcs chapter", "chapter"),
    "section": ("section",),
    "commodity": ("commodity",),
    "country": ("country",),
    "statistics": ("statistics", "statistic"),
    "statistics_detail": ("statistics_detail", "statistics detail"),
    "unit": ("unit",),
    "year": ("year",),
    "value": ("value",),
    "notes": ("notes",),
    "other_notes": ("other notes",),
    "critical_mineral": ("is critical mineral 2025", "is critical mineral"),
}
REQUIRED_FIELDS = (
    "chapter",
    "section",
    "commodity",
    "country",
    "statistics",
    "statistics_detail",
    "unit",
    "year",
    "value",
)
COUNTRY_AGGREGATES = {
    "",
    "world",
    "world total",
    "worldwide",
    "other countries",
    "other areas",
    "total",
    "united states total",
}
INTERPRETATION_GUARDRAILS = [
    "This is an annual mineral benchmark, not a live supply-chain disruption feed.",
    (
        "World production and reserves are not import flows, mine-origin proof or "
        "India-specific supplier dependencies."
    ),
    (
        "Keep values, units, W, NA, dashes, qualifiers and blanks exactly as published; "
        "none is converted to zero."
    ),
    "Do not combine rows with different units or statistic definitions.",
    (
        "Do not interpret 2025 estimates as final observed production; retain the original "
        "notes and estimate markers."
    ),
    (
        "Rare-earth country-level production and reserve rows are group-level and do not "
        "represent every magnet rare-earth element."
    ),
]


class UsgsMcsDataError(ValueError):
    """The USGS release or its selected CSV rows fail the tested data contract."""


class UsgsTransportError(RuntimeError):
    def __init__(self, error_code: str, message: str) -> None:
        super().__init__(message)
        self.error_code = error_code


class UsgsMcs2026Connector:
    source_code = "USGS_MCS_2026"
    parser_version = PARSER_VERSION
    provenance_type = ProvenanceType.HISTORICAL_BENCHMARK

    def __init__(
        self,
        *,
        client_factory: Callable[[], httpx.Client] | None = None,
        sleep_fn=time.sleep,
    ) -> None:
        self.client_factory = client_factory or self._default_client
        self.sleep_fn = sleep_fn

    @staticmethod
    def _default_client() -> httpx.Client:
        return httpx.Client(
            timeout=httpx.Timeout(connect=10.0, read=45.0, write=10.0, pool=10.0),
            follow_redirects=False,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "*/*",
                "Accept-Encoding": "identity",
            },
        )

    def collect(
        self,
        *,
        on_attempt: Callable[[ResourceAttempt], None],
    ) -> ConnectorCollection:
        resources: list[RetrievedResource] = []
        search_url = (
            f"{SCIENCEBASE_ROOT}/items?"
            + urlencode({"q": SEARCH_QUERY, "format": "json", "max": 100})
        )

        try:
            with self.client_factory() as client:
                search_body, _ = self._get_bytes(
                    client,
                    resource_key="sciencebase_search",
                    url=search_url,
                    max_bytes=MAX_SEARCH_BYTES,
                    expected_kind="json",
                    on_attempt=on_attempt,
                )
                search_payload = _parse_json(search_body, "ScienceBase search response")
                selected = select_release_item(search_payload)
                item_id = str(selected["id"])

                item_url = f"{SCIENCEBASE_ROOT}/item/{item_id}?format=json"
                item_body, _ = self._get_bytes(
                    client,
                    resource_key="sciencebase_item",
                    url=item_url,
                    max_bytes=MAX_ITEM_BYTES,
                    expected_kind="json",
                    on_attempt=on_attempt,
                )
                item = _parse_json(item_body, "ScienceBase item metadata")
                item_title = str(item.get("title") or selected.get("title") or "")
                if (
                    "2026" not in item_title
                    or TARGET_TITLE_PHRASE.casefold() not in item_title.casefold()
                ):
                    raise UsgsMcsDataError(
                        "Fetched ScienceBase item title does not match the intended "
                        "2026 commodity/world-statistics item."
                    )
                if str(item.get("id") or item_id) != item_id:
                    raise UsgsMcsDataError(
                        "ScienceBase item metadata ID does not match the selected search result."
                    )

                files = collect_file_entries(item)
                csv_entry = select_csv_file(files)
                csv_url = str(csv_entry["url"])
                resource_body, response = self._get_bytes(
                    client,
                    resource_key="mcs2026_csv",
                    url=csv_url,
                    max_bytes=MAX_CSV_BYTES,
                    expected_kind="csv",
                    on_attempt=on_attempt,
                )
                retrieved_at = response["retrieved_at"]
                dataset_metadata = {
                    "sciencebase_item_id": item_id,
                    "sciencebase_item_title": item_title,
                    "sciencebase_item_url": safe_request_url(item_url),
                    "data_release_doi": DATASET_DOI,
                    "publication_doi": PUBLICATION_DOI,
                    "licence_name": "CC0 1.0 Universal",
                    "licence_url": CC0_URL,
                    "attribution_text": (
                        "National Minerals Information Center, 2026, Mineral Commodity "
                        "Summaries 2026 Data Release, U.S. Geological Survey, "
                        "https://doi.org/10.5066/P1WKQ63T."
                    ),
                    "source_limitations": INTERPRETATION_GUARDRAILS,
                    "scope": (
                        "Annual production and reserve benchmark rows for lithium, "
                        "nickel, cobalt, natural graphite, copper and rare-earth groups."
                    ),
                    "stage_c_reference_sha256": (
                        "582a0aa231aea53d8a97dc8d1cd3dfa5f885cf3760353e3d"
                        "029d7f0ae4fbaaf5"
                    ),
                }
                resource = RetrievedResource(
                    resource_key="mcs2026_csv",
                    url=safe_request_url(response["final_url"]),
                    file_name=TARGET_CSV_NAME,
                    content=resource_body,
                    media_type=response["media_type"],
                    content_encoding=response["content_encoding"] or "identity",
                    etag=response["etag"],
                    last_modified=response["last_modified"],
                    retrieved_at=retrieved_at,
                    sha256=hashlib.sha256(resource_body).hexdigest(),
                    dataset_version="MCS 2026 data release; DOI 10.5066/P1WKQ63T",
                    metadata=dataset_metadata,
                )
                resources.append(resource)
        except (UsgsTransportError, UsgsMcsDataError) as exc:
            error_code = (
                exc.error_code if isinstance(exc, UsgsTransportError)
                else "INVALID_DATASET"
            )
            raise ConnectorCollectionError(error_code, str(exc), tuple(resources)) from exc

        try:
            records, parse_summary, warnings = parse_usgs_mcs_resource(resources[0])
        except (UsgsMcsDataError, csv.Error, UnicodeDecodeError) as exc:
            raise ConnectorCollectionError(
                "INVALID_DATASET", str(exc), tuple(resources)
            ) from exc

        enriched_resource = replace(
            resources[0],
            metadata={**(resources[0].metadata or {}), "csv_analysis": parse_summary},
        )
        return ConnectorCollection(
            resources=(enriched_resource,),
            records=tuple(records),
            warnings=tuple(warnings),
        )

    def _get_bytes(
        self,
        client: httpx.Client,
        *,
        resource_key: str,
        url: str,
        max_bytes: int,
        expected_kind: str,
        on_attempt: Callable[[ResourceAttempt], None],
    ) -> tuple[bytes, dict]:
        if not allowed_official_url(url):
            raise UsgsTransportError(
                "URL_NOT_ALLOWED",
                "Refused a URL outside the official ScienceBase/USGS HTTPS hosts.",
            )

        for attempt_number in range(1, MAX_RETRIES + 2):
            started_at = datetime.now(UTC)
            current_url = url
            redirect_count = 0
            http_status = None
            response_hash = None
            response_bytes = None
            retry_delay = None
            error_code = None
            error_message = None
            attempt_status = IngestionAttemptStatus.FAILED
            should_retry = False
            body = None
            response_metadata = {}

            try:
                while True:
                    with client.stream(
                        "GET",
                        current_url,
                        follow_redirects=False,
                    ) as response:
                        http_status = response.status_code
                        if http_status in REDIRECT_STATUSES:
                            location = response.headers.get("Location")
                            if not location:
                                raise UsgsTransportError(
                                    "REDIRECT_WITHOUT_LOCATION",
                                    "ScienceBase returned a redirect without a Location header.",
                                )
                            redirect_count += 1
                            next_url = urljoin(current_url, location)
                            if redirect_count > MAX_REDIRECTS:
                                raise UsgsTransportError(
                                    "TOO_MANY_REDIRECTS",
                                    "The official dataset URL exceeded the redirect limit.",
                                )
                            if not allowed_official_url(next_url):
                                raise UsgsTransportError(
                                    "REDIRECT_HOST_NOT_ALLOWED",
                                    "The official dataset URL redirected outside the "
                                    "ScienceBase/USGS HTTPS host allowlist.",
                                )
                            current_url = next_url
                            continue

                        if http_status == 429:
                            attempt_status = IngestionAttemptStatus.RATE_LIMITED
                            error_code = "HTTP_429"
                            error_message = "ScienceBase returned HTTP 429 (rate limited)."
                            should_retry = attempt_number <= MAX_RETRIES
                            if should_retry:
                                retry_delay = _retry_delay(
                                    response.headers.get("Retry-After"), attempt_number
                                )
                        elif http_status in RETRYABLE_STATUSES:
                            attempt_status = (
                                IngestionAttemptStatus.RETRYABLE_FAILURE
                                if attempt_number <= MAX_RETRIES
                                else IngestionAttemptStatus.FAILED
                            )
                            error_code = f"HTTP_{http_status}"
                            error_message = f"ScienceBase returned HTTP {http_status}."
                            should_retry = attempt_number <= MAX_RETRIES
                            if should_retry:
                                retry_delay = _retry_delay(None, attempt_number)
                        elif http_status != 200:
                            error_code = f"HTTP_{http_status}"
                            error_message = f"Expected HTTP 200, received {http_status}."
                            break
                        else:
                            declared_length = response.headers.get("Content-Length")
                            if declared_length:
                                try:
                                    if int(declared_length) > max_bytes:
                                        raise UsgsTransportError(
                                            "RESPONSE_TOO_LARGE",
                                            f"The response exceeds the {max_bytes}-byte cap.",
                                        )
                                except ValueError:
                                    pass

                            chunks = []
                            received = 0
                            for chunk in response.iter_bytes():
                                received += len(chunk)
                                if received > max_bytes:
                                    raise UsgsTransportError(
                                        "RESPONSE_TOO_LARGE",
                                        f"The response exceeded the {max_bytes}-byte cap.",
                                    )
                                chunks.append(chunk)
                            body = b"".join(chunks)
                            if not body:
                                raise UsgsTransportError(
                                    "EMPTY_RESPONSE",
                                    "ScienceBase returned an empty response body.",
                                )

                            raw_media_type = response.headers.get("Content-Type", "")
                            media_type = raw_media_type.split(";", 1)[0].strip().lower()
                            if expected_kind == "json" and media_type not in {
                                "application/json",
                                "application/geo+json",
                                "text/json",
                            }:
                                raise UsgsTransportError(
                                    "UNEXPECTED_CONTENT_TYPE",
                                    "ScienceBase metadata response was not JSON.",
                                )
                            if expected_kind == "csv" and media_type not in {
                                "text/csv",
                                "application/csv",
                                "application/octet-stream",
                                "text/plain",
                                "application/vnd.ms-excel",
                            }:
                                raise UsgsTransportError(
                                    "UNEXPECTED_CONTENT_TYPE",
                                    "The selected MCS attachment was not served as CSV.",
                                )

                            attempt_status = IngestionAttemptStatus.SUCCEEDED
                            response_hash = hashlib.sha256(body).hexdigest()
                            response_bytes = len(body)
                            response_metadata = {
                                "final_url": current_url,
                                "media_type": media_type or None,
                                "content_encoding": response.headers.get("Content-Encoding"),
                                "etag": response.headers.get("ETag"),
                                "last_modified": response.headers.get("Last-Modified"),
                                "retrieved_at": datetime.now(UTC),
                            }
                            break
            except UsgsTransportError as exc:
                error_code = exc.error_code
                error_message = str(exc)
                attempt_status = IngestionAttemptStatus.FAILED
            except httpx.TimeoutException:
                error_code = "REQUEST_TIMEOUT"
                error_message = "The ScienceBase request timed out."
                attempt_status = IngestionAttemptStatus.TIMED_OUT
                should_retry = attempt_number <= MAX_RETRIES
                if should_retry:
                    retry_delay = _retry_delay(None, attempt_number)
            except httpx.RequestError as exc:
                error_code = "NETWORK_ERROR"
                error_message = type(exc).__name__
                attempt_status = (
                    IngestionAttemptStatus.RETRYABLE_FAILURE
                    if attempt_number <= MAX_RETRIES
                    else IngestionAttemptStatus.FAILED
                )
                should_retry = attempt_number <= MAX_RETRIES
                if should_retry:
                    retry_delay = _retry_delay(None, attempt_number)

            on_attempt(
                ResourceAttempt(
                    resource_key=resource_key,
                    request_url=safe_request_url(url),
                    attempt_number=attempt_number,
                    status=attempt_status,
                    started_at=started_at,
                    completed_at=datetime.now(UTC),
                    http_status=http_status,
                    response_sha256=response_hash,
                    response_bytes=response_bytes,
                    retry_delay_seconds=retry_delay,
                    error_code=error_code,
                    error_message=error_message,
                )
            )

            if body is not None:
                return body, response_metadata
            if should_retry:
                self.sleep_fn(retry_delay or 0.0)
                continue
            raise UsgsTransportError(
                error_code or "RETRIEVAL_FAILED",
                error_message or "The ScienceBase resource could not be retrieved.",
            )

        raise UsgsTransportError(
            "RETRIEVAL_FAILED", "The ScienceBase resource could not be retrieved."
        )


def allowed_official_url(url: str) -> bool:
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower()
        port = parsed.port
    except ValueError:
        return False
    if parsed.scheme != "https" or parsed.username or parsed.password or port not in (None, 443):
        return False
    return (
        host in {"sciencebase.gov", "usgs.gov"}
        or any(host.endswith(suffix) for suffix in ALLOWED_HOST_SUFFIXES)
    )


def _retry_delay(retry_after: str | None, attempt_number: int) -> float:
    seconds = float(2 ** (attempt_number - 1))
    if retry_after:
        try:
            seconds = float(retry_after)
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(retry_after)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=UTC)
                seconds = max(
                    0.0,
                    (retry_at.astimezone(UTC) - datetime.now(UTC)).total_seconds(),
                )
            except (TypeError, ValueError, OverflowError):
                pass
    return min(max(seconds, 0.0), MAX_RETRY_DELAY_SECONDS)


def _parse_json(body: bytes, description: str) -> dict:
    try:
        payload = json.loads(body.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise UsgsMcsDataError(f"{description} was not valid UTF-8 JSON.") from exc
    if not isinstance(payload, dict):
        raise UsgsMcsDataError(f"{description} JSON root must be an object.")
    return payload


def select_release_item(payload: dict) -> dict:
    """Select one exact 2026 ScienceBase child item; never guess a substitute."""
    items = payload.get("items")
    if not isinstance(items, list):
        raise UsgsMcsDataError("ScienceBase search response has no items array.")
    matches = []
    for item in items:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "")
        if "2026" in title and TARGET_TITLE_PHRASE.casefold() in title.casefold():
            matches.append(item)
    if len(matches) != 1:
        raise UsgsMcsDataError(
            "Expected exactly one MCS 2026 commodity/world-statistics ScienceBase "
            f"item; found {len(matches)}. No substitute item will be guessed."
        )
    if not matches[0].get("id"):
        raise UsgsMcsDataError("The selected ScienceBase item has no ID.")
    return matches[0]


def collect_file_entries(item: dict) -> list[dict]:
    """Read the item manifest without downloading unrelated attachments."""
    entries = []
    ordinary = item.get("files", [])
    if isinstance(ordinary, list):
        entries.extend(entry for entry in ordinary if isinstance(entry, dict))
    facets = item.get("facets", [])
    if isinstance(facets, list):
        for facet in facets:
            if isinstance(facet, dict) and isinstance(facet.get("files"), list):
                entries.extend(
                    entry for entry in facet["files"] if isinstance(entry, dict)
                )
    unique = {}
    for entry in entries:
        key = (str(entry.get("name") or ""), str(entry.get("url") or ""))
        unique[key] = entry
    return list(unique.values())


def select_csv_file(files: list[dict]) -> dict:
    matches = [
        entry for entry in files
        if str(entry.get("name") or "").casefold() == TARGET_CSV_NAME.casefold()
    ]
    if len(matches) != 1:
        raise UsgsMcsDataError(
            f"Expected exactly one {TARGET_CSV_NAME} attachment; found {len(matches)}."
        )
    selected = matches[0]
    url = str(selected.get("url") or "")
    if not url or not allowed_official_url(url):
        raise UsgsMcsDataError(
            "The selected MCS CSV attachment URL is missing or outside official hosts."
        )
    try:
        declared_size = (
            int(selected["size"]) if selected.get("size") is not None else None
        )
    except (TypeError, ValueError):
        declared_size = None
    if declared_size is not None and declared_size > MAX_CSV_BYTES:
        raise UsgsMcsDataError(
            f"The selected CSV declares a size above the {MAX_CSV_BYTES}-byte cap."
        )
    return selected


def decode_csv_bytes(body: bytes) -> tuple[str, str]:
    """Decode UTF-8 with BOM or Windows-1252 without converting published values."""
    try:
        return body.decode("utf-8-sig"), "utf-8-sig"
    except UnicodeDecodeError:
        try:
            return body.decode("cp1252"), "cp1252"
        except UnicodeDecodeError as exc:
            raise UsgsMcsDataError(
                "The MCS CSV is neither valid UTF-8 nor Windows-1252."
            ) from exc


def _normalized_header_map(fieldnames: list[str]) -> dict[str, str]:
    return {
        re.sub(r"[^a-z0-9]", "", field.casefold()): field
        for field in fieldnames
    }


def _resolve_columns(fieldnames: list[str]) -> dict[str, str | None]:
    header_map = _normalized_header_map(fieldnames)
    resolved = {}
    for key, aliases in FIELD_ALIASES.items():
        resolved[key] = next(
            (
                header_map.get(re.sub(r"[^a-z0-9]", "", alias.casefold()))
                for alias in aliases
                if header_map.get(re.sub(r"[^a-z0-9]", "", alias.casefold()))
            ),
            None,
        )
    return resolved


def _value(row: dict[str, str], columns: dict[str, str | None], key: str) -> str:
    column = columns.get(key)
    return (row.get(column) or "").strip() if column else ""


def _value_kind(raw: str) -> str:
    value = raw.strip()
    if not value:
        return "blank"
    numeric = value.replace(",", "").replace(" ", "").replace("−", "-")
    if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", numeric):
        return "numeric"
    if value.casefold() in {"w", "na", "n/a", "xx", "—", "–", "-", "--", "*"}:
        return "published_marker"
    return "text_or_qualified_value"


def _reporting_period(year_label: str) -> tuple[datetime | None, datetime | None]:
    if not re.fullmatch(r"\d{4}", year_label):
        return None, None
    year = int(year_label)
    if year < 1800 or year > 2200:
        return None, None
    return (
        datetime(year, 1, 1, tzinfo=UTC),
        datetime(year, 12, 31, 23, 59, 59, tzinfo=UTC),
    )


def parse_usgs_mcs_resource(
    resource: RetrievedResource,
) -> tuple[list[SourceRecordDraft], dict, list[str]]:
    """Parse all selected target-material rows; never coerce published values."""
    text, encoding = decode_csv_bytes(resource.content)
    reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    fieldnames = reader.fieldnames or []
    if not fieldnames:
        raise UsgsMcsDataError("The MCS CSV has no header row.")
    if len(fieldnames) != len(set(fieldnames)):
        raise UsgsMcsDataError("The MCS CSV contains duplicate column names.")

    columns = _resolve_columns(fieldnames)
    missing_columns = [key for key in REQUIRED_FIELDS if not columns.get(key)]
    if missing_columns:
        raise UsgsMcsDataError(
            "The MCS CSV is missing required columns: " + ", ".join(missing_columns)
        )

    rows = []
    for line_number, row in enumerate(reader, start=2):
        if None in row or any(value is None for value in row.values()):
            raise UsgsMcsDataError(
                f"The MCS CSV has a malformed row at line {line_number}."
            )
        if any((value or "").strip() for value in row.values()):
            rows.append((line_number, dict(row)))
    if not rows:
        raise UsgsMcsDataError("The MCS CSV contains no data rows.")

    selected = []
    selected_by_material = {name: 0 for name, _ in MATERIAL_PATTERNS}
    all_missing = Counter()
    selected_missing = Counter()
    duplicate_candidate_keys = Counter()
    all_years = set()
    for line_number, row in rows:
        dimensions = {key: _value(row, columns, key) for key in REQUIRED_FIELDS}
        for key, value in dimensions.items():
            if not value:
                all_missing[key] += 1
        year = dimensions["year"]
        if year:
            all_years.add(year)
        duplicate_key = tuple(dimensions[key] for key in REQUIRED_FIELDS)
        duplicate_candidate_keys[duplicate_key] += 1

        search_text = f"{dimensions['chapter']} {dimensions['commodity']}"
        materials = [
            name for name, pattern in MATERIAL_PATTERNS if pattern.search(search_text)
        ]
        if not materials:
            continue
        for key, value in dimensions.items():
            if not value:
                selected_missing[key] += 1
        for material in materials:
            selected_by_material[material] += 1
        selected.append((line_number, row, dimensions, materials))

    if not selected:
        raise UsgsMcsDataError("No rows matched the six researched mineral groups.")
    missing_materials = [
        material for material, count in selected_by_material.items() if count == 0
    ]
    if missing_materials:
        raise UsgsMcsDataError(
            "The MCS CSV is missing target material groups: " + ", ".join(missing_materials)
        )
    if selected_missing:
        details = ", ".join(
            f"{key}={count}" for key, count in sorted(selected_missing.items())
        )
        raise UsgsMcsDataError(
            "Selected target-material rows have blank required dimensions: " + details
        )

    duplicate_count = sum(
        count - 1 for count in duplicate_candidate_keys.values() if count > 1
    )
    item_metadata = resource.metadata or {}
    item_id = str(item_metadata.get("sciencebase_item_id") or "unknown")
    item_title = str(item_metadata.get("sciencebase_item_title") or "")
    records = []
    material_counts = Counter()
    world_country_counts = Counter()
    year_2025_rows = 0
    year_2025_estimate_markers = 0
    value_kinds = Counter()

    for line_number, row, dimensions, materials in selected:
        canonical = json.dumps(
            row, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        record_hash = hashlib.sha256(canonical).hexdigest()
        reporting_start, reporting_end = _reporting_period(dimensions["year"])
        notes = " ".join(
            filter(
                None,
                (
                    _value(row, columns, "notes"),
                    _value(row, columns, "other_notes"),
                ),
            )
        )
        if dimensions["year"] == "2025":
            year_2025_rows += 1
            if re.search(r"\b(?:estimated|estimate|est\.?|e)\b", notes, re.I):
                year_2025_estimate_markers += 1
        value_kinds[_value_kind(dimensions["value"])] += 1
        section_lower = dimensions["section"].casefold()
        if "world" in section_lower and (
            "production" in section_lower or "reserv" in section_lower
        ):
            country = re.sub(r"\s+", " ", dimensions["country"].casefold()).strip()
            if country not in COUNTRY_AGGREGATES:
                world_country_counts.update(materials)
        for material in materials:
            material_counts[material] += 1

        records.append(
            SourceRecordDraft(
                resource_key=resource.resource_key,
                external_id=f"mcs2026-row-{record_hash[:40]}",
                record_locator=(
                    f"{TARGET_CSV_NAME}#row={line_number};"
                    f"materials={'+'.join(materials)}"
                ),
                raw_payload={
                    "dataset": {
                        "edition": "2026",
                        "sciencebase_item_id": item_id,
                        "sciencebase_item_title": item_title,
                        "data_release_doi": DATASET_DOI,
                        "publication_doi": PUBLICATION_DOI,
                        "license": "CC0 1.0 Universal",
                        "encoding": encoding,
                    },
                    "matched_material_groups": materials,
                    "source_row": row,
                },
                record_hash=record_hash,
                provenance_type=ProvenanceType.HISTORICAL_BENCHMARK,
                parser_version=PARSER_VERSION,
                reporting_period_start=reporting_start,
                reporting_period_end=reporting_end,
                provenance_notes=(
                    "USGS MCS 2026 annual historical benchmark. Preserve the source "
                    "row's units, statistic definition, value markers and notes. "
                    "This record does not establish India-specific import dependency "
                    "or a live supply-chain disruption."
                ),
            )
        )

    warnings = list(INTERPRETATION_GUARDRAILS)
    if duplicate_count:
        warnings.append(
            f"{duplicate_count} duplicate candidate row key(s) found. Rows were "
            "preserved by full-row hash; no key-only deduplication was performed."
        )
    if not world_country_counts:
        warnings.append(
            "No country-level world production/reserves rows were identified."
        )

    summary = {
        "parser_version": PARSER_VERSION,
        "encoding": encoding,
        "row_count": len(rows),
        "column_count": len(fieldnames),
        "fieldnames": fieldnames,
        "resolved_columns": columns,
        "selected_material_row_count": len(records),
        "selected_rows_by_material": dict(sorted(material_counts.items())),
        "world_country_rows_by_material": dict(sorted(world_country_counts.items())),
        "year_labels": sorted(all_years),
        "year_2025_rows": year_2025_rows,
        "year_2025_rows_with_estimate_markers_in_notes": year_2025_estimate_markers,
        "selected_missing_required_dimensions": dict(selected_missing),
        "all_rows_missing_dimensions": dict(all_missing),
        "duplicate_candidate_row_keys": duplicate_count,
        "value_kinds_as_published": dict(sorted(value_kinds.items())),
        "interpretation_guardrails": INTERPRETATION_GUARDRAILS,
    }
    return records, summary, warnings
