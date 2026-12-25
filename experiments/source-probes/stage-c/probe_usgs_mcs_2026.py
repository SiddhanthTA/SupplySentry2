#!/usr/bin/env python3
"""Bounded USGS Mineral Commodity Summaries 2026 Stage C feasibility probe.

Uses the official ScienceBase public search/item API to locate the MCS 2026
Commodity Salient U.S. and World Statistics item, then downloads only its
MCS2026_Commodities_Data.csv file and one associated XML metadata file if
available. No login, API key, paid service, retries, pagination or database
changes. Generated outputs stay local and must not be committed.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from typing import Any

SCRIPT_VERSION = "1.0.1"
SCIENCEBASE = "https://www.sciencebase.gov/catalog"
SEARCH_QUERY = "Mineral Commodity Summaries 2026"
TARGET_TITLE_PHRASE = "Commodity Salient U.S. and World Statistics"
TARGET_CSV_NAME = "MCS2026_Commodities_Data.csv"
DOI = "https://doi.org/10.5066/P1WKQ63T"
PUBLICATION_DOI = "https://doi.org/10.3133/mcs2026"
USER_AGENT = "SupplySentry2-StageC-Research/1.0 (bounded academic feasibility test)"
REQUEST_TIMEOUT_SECONDS = 45
MAX_REQUESTS = 4
MAX_SEARCH_BYTES = 5 * 1024 * 1024
MAX_ITEM_BYTES = 8 * 1024 * 1024
MAX_CSV_BYTES = 20 * 1024 * 1024
MAX_METADATA_BYTES = 5 * 1024 * 1024
OUTPUT_ROOT = Path("data/source-experiments/stage-c/usgs-mcs-2026")
ALLOWED_HOST_SUFFIXES = (".sciencebase.gov", ".usgs.gov")
COUNTRY_AGGREGATES = {
    "", "world", "world total", "worldwide", "other countries",
    "other areas", "total", "united states total",
}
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
    "chapter", "section", "commodity", "country", "statistics",
    "statistics_detail", "unit", "year", "value",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def allowed_official_url(url: str) -> bool:
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        return False
    return host == "sciencebase.gov" or host == "usgs.gov" or any(
        host.endswith(suffix) for suffix in ALLOWED_HOST_SUFFIXES
    )


def get_bytes(url: str, max_bytes: int, purpose: str) -> tuple[int | None, bytes | None, dict[str, Any]]:
    """One bounded GET. Never retries; rejects redirects outside official USGS hosts."""
    started = time.monotonic()
    log: dict[str, Any] = {
        "purpose": purpose, "url": url, "http_status": None,
        "content_type": None, "content_length_header": None,
        "bytes_received": 0, "duration_ms": None, "error": None,
    }
    if not allowed_official_url(url):
        log["error"] = "Refused URL outside the official ScienceBase/USGS host allowlist."
        return None, None, log
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            final_url = response.geturl()
            if not allowed_official_url(final_url):
                log["error"] = f"Redirected outside the official host allowlist: {urlparse(final_url).hostname}"
                return None, None, log
            status = getattr(response, "status", 200)
            log["http_status"] = status
            log["content_type"] = response.headers.get("Content-Type")
            log["content_length_header"] = response.headers.get("Content-Length")
            if log["content_length_header"]:
                try:
                    if int(log["content_length_header"]) > max_bytes:
                        log["error"] = f"Declared response size exceeds {max_bytes} bytes."
                        return status, None, log
                except ValueError:
                    pass
            body = response.read(max_bytes + 1)
            if len(body) > max_bytes:
                log["error"] = f"Response exceeded the {max_bytes}-byte cap."
                return status, None, log
            log["bytes_received"] = len(body)
            return status, body, log
    except HTTPError as exc:
        log["http_status"] = exc.code
        log["content_type"] = exc.headers.get("Content-Type") if exc.headers else None
        log["error"] = f"HTTP {exc.code}: {exc.reason}"
        return exc.code, None, log
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        log["error"] = f"{type(exc).__name__}: {exc}"
        return None, None, log
    finally:
        log["duration_ms"] = round((time.monotonic() - started) * 1000, 1)


def parse_json_bytes(body: bytes, description: str) -> dict[str, Any]:
    try:
        payload = json.loads(body.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{description} was not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"{description} JSON root must be an object.")
    return payload


def select_release_item(payload: dict[str, Any]) -> dict[str, Any]:
    """Select exactly one 2026 commodity/world-statistics child item."""
    items = payload.get("items")
    if not isinstance(items, list):
        raise ValueError("ScienceBase search response did not contain an items array.")
    matches = []
    for item in items:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "")
        if "2026" in title and TARGET_TITLE_PHRASE.casefold() in title.casefold():
            matches.append(item)
    if len(matches) != 1:
        raise ValueError(
            "Expected exactly one MCS 2026 'Commodity Salient U.S. and World Statistics' "
            f"ScienceBase item; found {len(matches)}. No substitute item will be guessed."
        )
    selected = matches[0]
    if not selected.get("id"):
        raise ValueError("The selected ScienceBase result did not include an item id.")
    return selected


def collect_file_entries(item: dict[str, Any]) -> list[dict[str, Any]]:
    """Collect ordinary files and facet files without downloading unrelated files."""
    collected: list[dict[str, Any]] = []
    for entry in item.get("files", []) if isinstance(item.get("files"), list) else []:
        if isinstance(entry, dict):
            collected.append(entry)
    facets = item.get("facets", [])
    if isinstance(facets, list):
        for facet in facets:
            if not isinstance(facet, dict):
                continue
            for entry in facet.get("files", []) if isinstance(facet.get("files"), list) else []:
                if isinstance(entry, dict):
                    collected.append(entry)
    # Preserve first occurrence when the same attachment appears in both locations.
    unique: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in collected:
        key = (str(entry.get("name") or ""), str(entry.get("url") or ""))
        unique[key] = entry
    return list(unique.values())


def select_csv_file(files: list[dict[str, Any]]) -> dict[str, Any]:
    matches = [
        f for f in files
        if str(f.get("name") or "").casefold() == TARGET_CSV_NAME.casefold()
    ]
    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one {TARGET_CSV_NAME} attachment on the selected item; "
            f"found {len(matches)}."
        )
    selected = matches[0]
    if not selected.get("url"):
        raise ValueError("The target CSV attachment did not include a download URL.")
    if not allowed_official_url(str(selected["url"])):
        raise ValueError("The CSV attachment URL is not on an official ScienceBase/USGS host.")
    try:
        declared_size = int(selected.get("size")) if selected.get("size") is not None else None
    except (TypeError, ValueError):
        declared_size = None
    if declared_size is not None and declared_size > MAX_CSV_BYTES:
        raise ValueError(f"The target CSV's declared size exceeds {MAX_CSV_BYTES} bytes.")
    return selected


def select_metadata_file(files: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates = [
        f for f in files
        if str(f.get("name") or "").casefold().endswith(".xml")
        and f.get("url")
        and allowed_official_url(str(f.get("url")))
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda x: (
        "mcs2026" not in str(x.get("name") or "").casefold(),
        "metadata" not in str(x.get("name") or "").casefold(),
        str(x.get("name") or "").casefold(),
    ))
    return candidates[0]


def decode_csv_bytes(body: bytes) -> tuple[str, str]:
    """Decode UTF-8 (with optional BOM), falling back to Windows-1252 without data loss."""
    try:
        return body.decode("utf-8-sig"), "utf-8-sig"
    except UnicodeDecodeError:
        try:
            return body.decode("cp1252"), "cp1252"
        except UnicodeDecodeError as exc:
            raise ValueError(f"CSV encoding is not UTF-8 or Windows-1252: {exc}") from exc


def normalized_header_map(fieldnames: list[str] | None) -> dict[str, str]:
    result: dict[str, str] = {}
    for field in fieldnames or []:
        normalized = re.sub(r"[^a-z0-9]", "", field.casefold())
        result[normalized] = field
    return result


def resolve_columns(fieldnames: list[str] | None) -> dict[str, str | None]:
    header_map = normalized_header_map(fieldnames)
    resolved: dict[str, str | None] = {}
    for key, aliases in FIELD_ALIASES.items():
        found = None
        for alias in aliases:
            found = header_map.get(re.sub(r"[^a-z0-9]", "", alias.casefold()))
            if found:
                break
        resolved[key] = found
    return resolved


def _value_kind(raw: str | None) -> str:
    value = (raw or "").strip()
    if not value:
        return "blank"
    numeric = value.replace(",", "").replace(" ", "")
    numeric = numeric.replace("−", "-")
    if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", numeric):
        return "numeric"
    if value.casefold() in {"w", "na", "n/a", "xx", "—", "–", "-", "--", "*"}:
        return "published_marker"
    return "text_or_qualified_value"


def _year_label(raw: str | None) -> str:
    return (raw or "").strip()


def analyse_csv_text(text: str) -> dict[str, Any]:
    """Parse and summarize the full CSV while preserving published strings and units."""
    reader = csv.DictReader(io.StringIO(text, newline=""))
    fieldnames = reader.fieldnames or []
    columns = resolve_columns(fieldnames)
    missing_columns = [name for name in REQUIRED_FIELDS if not columns.get(name)]
    if missing_columns:
        return {
            "status": "FAIL", "failure": "Required source columns are missing.",
            "fieldnames": fieldnames, "resolved_columns": columns,
            "missing_required_columns": missing_columns, "row_count": 0,
            "selected_materials": {},
        }

    rows = [row for row in reader if any((value or "").strip() for value in row.values())]
    if not rows:
        return {
            "status": "FAIL", "failure": "CSV contains no non-empty data rows.",
            "fieldnames": fieldnames, "resolved_columns": columns,
            "missing_required_columns": [], "row_count": 0,
            "selected_materials": {},
        }

    def get(row: dict[str, str], key: str) -> str:
        name = columns.get(key)
        return (row.get(name) or "").strip() if name else ""

    selected_by_material: dict[str, list[dict[str, str]]] = {name: [] for name, _ in MATERIAL_PATTERNS}
    selected_rows: list[dict[str, str]] = []
    all_rows_missing_dimension_counts: Counter[str] = Counter()
    selected_missing_dimension_counts: Counter[str] = Counter()
    duplicate_keys: Counter[tuple[str, ...]] = Counter()
    value_kind_counts: Counter[str] = Counter()
    year_labels: set[str] = set()

    for row in rows:
        dims = {key: get(row, key) for key in REQUIRED_FIELDS}
        for key, value in dims.items():
            if not value:
                all_rows_missing_dimension_counts[key] += 1
        if dims["year"]:
            year_labels.add(_year_label(dims["year"]))
        value_kind_counts[_value_kind(dims["value"])] += 1
        duplicate_key = tuple(dims[key] for key in REQUIRED_FIELDS)
        duplicate_keys[duplicate_key] += 1

        search_text = f"{dims['chapter']} {dims['commodity']}"
        matched = [
            name for name, pattern in MATERIAL_PATTERNS
            if pattern.search(search_text)
        ]
        if matched:
            selected_rows.append(row)
            for key, value in dims.items():
                if not value:
                    selected_missing_dimension_counts[key] += 1
            for material in matched:
                selected_by_material[material].append(row)

    duplicate_row_count = sum(count - 1 for count in duplicate_keys.values() if count > 1)
    selected_materials: dict[str, Any] = {}
    total_world_rows = 0
    materials_without_world_country_rows = []
    for material, material_rows in selected_by_material.items():
        countries: set[str] = set()
        world_section_rows = 0
        world_total_rows = 0
        section_counts: Counter[str] = Counter()
        unit_counts: Counter[str] = Counter()
        years: set[str] = set()
        year_2025_rows = 0
        year_2025_estimate_marker_rows = 0
        material_value_kinds: Counter[str] = Counter()

        for row in material_rows:
            chapter = get(row, "chapter")
            commodity = get(row, "commodity")
            country = get(row, "country")
            section = get(row, "section")
            unit = get(row, "unit")
            year = get(row, "year")
            raw_value = get(row, "value")
            notes = " ".join((get(row, "notes"), get(row, "other_notes"))).strip()
            section_counts[section or "(blank)"] += 1
            unit_counts[unit or "(blank)"] += 1
            material_value_kinds[_value_kind(raw_value)] += 1
            if year:
                years.add(year)
            if year == "2025":
                year_2025_rows += 1
                if re.search(r"\b(?:estimated|estimate|est\.?|e)\b", notes, re.I):
                    year_2025_estimate_marker_rows += 1
            if "world" in section.casefold() and (
                "production" in section.casefold() or "reserv" in section.casefold()
            ):
                world_section_rows += 1
                country_key = re.sub(r"\s+", " ", country.casefold()).strip()
                if country_key in {"world", "world total", "worldwide"}:
                    world_total_rows += 1
                elif country_key not in COUNTRY_AGGREGATES:
                    countries.add(country)

        total_world_rows += world_section_rows
        if world_section_rows == 0 or not countries:
            materials_without_world_country_rows.append(material)
        selected_materials[material] = {
            "row_count": len(material_rows),
            "chapter_values": sorted({get(r, "chapter") for r in material_rows if get(r, "chapter")}),
            "commodity_values": sorted({get(r, "commodity") for r in material_rows if get(r, "commodity")}),
            "sections": dict(sorted(section_counts.items())),
            "world_production_or_reserves_section_rows": world_section_rows,
            "world_total_label_rows": world_total_rows,
            "distinct_country_count_in_world_sections": len(countries),
            "country_names_sample": sorted(countries)[:40],
            "year_labels": sorted(years),
            "year_2025_rows": year_2025_rows,
            "year_2025_rows_with_estimate_marker_in_notes": year_2025_estimate_marker_rows,
            "units_as_published": dict(sorted(unit_counts.items())),
            "value_kinds_as_published": dict(sorted(material_value_kinds.items())),
        }

    exact_duplicate_keys = sum(
        count - 1 for count in duplicate_keys.values() if count > 1
    )
    quality_issues = []
    if len(selected_rows) == 0:
        quality_issues.append("No rows matched the six target mineral groups.")
    if materials_without_world_country_rows:
        quality_issues.append(
            "No country-level world production/reserves rows were identified for: "
            + ", ".join(materials_without_world_country_rows)
        )
    if selected_missing_dimension_counts:
        quality_issues.append(
            "One or more required row dimensions are blank in the selected target-material rows."
        )
    if exact_duplicate_keys:
        quality_issues.append(
            f"{exact_duplicate_keys} duplicate candidate row key(s) require inspection."
        )
    status = "PASS" if not quality_issues else "CONDITIONAL"
    return {
        "status": status,
        "row_count": len(rows),
        "column_count": len(fieldnames),
        "fieldnames": fieldnames,
        "resolved_columns": columns,
        "missing_required_columns": [],
        "selected_material_row_count": len(selected_rows),
        "selected_materials": selected_materials,
        "selected_material_rows": selected_rows,
        "all_rows_year_labels": sorted(year_labels),
        "missing_required_dimension_counts": dict(selected_missing_dimension_counts),
        "all_rows_missing_dimension_counts": dict(all_rows_missing_dimension_counts),
        "duplicate_candidate_row_keys": exact_duplicate_keys,
        "value_kinds_as_published": dict(sorted(value_kind_counts.items())),
        "world_production_or_reserves_section_rows": total_world_rows,
        "quality_issues": quality_issues,
        "interpretation_guardrails": [
            "Keep values as published; W, NA, dashes, qualifiers and blanks are not zero.",
            "Never combine rows with different units or statistic definitions.",
            "Keep country, section, year and source notes attached to every value.",
            "Do not interpret 2025 estimates as final observed production.",
            "World production/reserves are not import flows, mine-origin proof or live disruption data.",
        ],
    }


def parse_metadata_xml(body: bytes) -> dict[str, Any]:
    try:
        root = ET.fromstring(body)
    except ET.ParseError as exc:
        return {"parse_status": "FAIL", "error": str(exc), "attribute_labels": []}
    labels = []
    definitions = []
    for element in root.findall(".//attrlabl"):
        if element.text and element.text.strip():
            labels.append(element.text.strip())
    for element in root.findall(".//attrdef"):
        if element.text and element.text.strip():
            definitions.append(element.text.strip())
    return {
        "parse_status": "PASS",
        "root_tag": root.tag,
        "attribute_label_count": len(labels),
        "attribute_labels": labels[:100],
        "attribute_definitions_sample": definitions[:30],
        "metadata_text_length": len(" ".join(t.strip() for t in root.itertext() if t and t.strip())),
    }


def write_selected_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_plan() -> dict[str, Any]:
    return {
        "source": "USGS Mineral Commodity Summaries 2026 Data Release",
        "doi": DOI,
        "publication_doi": PUBLICATION_DOI,
        "sciencebase_search": (
            f"{SCIENCEBASE}/items?{urlencode({'q': SEARCH_QUERY, 'format': 'json', 'max': 100})}"
        ),
        "target_item_title_phrase": TARGET_TITLE_PHRASE,
        "target_csv": TARGET_CSV_NAME,
        "target_materials": [name for name, _ in MATERIAL_PATTERNS],
        "maximum_requests": MAX_REQUESTS,
        "request_sequence": [
            "1. Search official ScienceBase catalog for the 2026 commodity/world-statistics child item.",
            "2. Fetch that item's JSON and locate exactly one target CSV plus an associated XML metadata file if present.",
            "3. Download only MCS2026_Commodities_Data.csv.",
            "4. Download one associated XML metadata file when supplied.",
        ],
        "request_limits": {
            "timeout_seconds": REQUEST_TIMEOUT_SECONDS,
            "search_max_bytes": MAX_SEARCH_BYTES,
            "item_metadata_max_bytes": MAX_ITEM_BYTES,
            "csv_max_bytes": MAX_CSV_BYTES,
            "xml_metadata_max_bytes": MAX_METADATA_BYTES,
            "requests_sequential": True,
            "retries": 0,
            "pagination": False,
            "login_or_api_key": False,
            "paid_access": False,
            "database_changes": False,
        },
        "planned_checks": [
            "Exact 2026 child-item identity and unique target file attachment.",
            "HTTP status, content type, declared and actual file size, final URL host.",
            "CSV encoding, header schema, row/column counts and malformed rows.",
            "Presence of lithium, nickel, cobalt, graphite, copper and rare-earth records.",
            "World production/reserves sections and country-level coverage by target material.",
            "Year labels, unit labels, country names, and exact published value strings.",
            "Blank required dimensions in selected target rows; retain full-export missingness as a separate diagnostic.",
            "Duplicate candidate keys, withheld/NA/dash/text values."
            "2025 estimate notes, metadata attribute labels and source-version information.",
        ],
        "rights": "USGS marks the data release CC0 1.0; credit USGS and retain the source citation. Check individual third-party items in the companion PDF before reusing them.",
        "no_network_requests_in_plan_mode": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Bounded USGS MCS 2026 Stage C source probe.")
    parser.add_argument("--show-plan", action="store_true", help="Print the bounded plan without network requests.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    args = parser.parse_args()

    print("SupplySentry2 | USGS Mineral Commodity Summaries 2026 feasibility probe")
    print(f"Script version: {SCRIPT_VERSION}")
    print(f"Python: {sys.version.split()[0]}")
    if args.show_plan:
        print(json.dumps(build_plan(), indent=2, ensure_ascii=False))
        print("\nNo network requests made.")
        return 0

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = args.output_dir / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)
    started = utc_now()
    plan = build_plan()
    summary: dict[str, Any] = {
        "source": "USGS Mineral Commodity Summaries 2026 Data Release",
        "doi": DOI,
        "publication_doi": PUBLICATION_DOI,
        "run_id": run_id,
        "script_version": SCRIPT_VERSION,
        "started_at_utc": started,
        "request_policy": plan["request_limits"],
        "requests": [],
        "overall_technical_status": "NOT_RUN",
        "metadata": None,
        "csv_analysis": None,
        "warnings": [],
        "errors": [],
    }
    print(f"Run ID: {run_id}")
    print(f"Started UTC: {started}")
    print(f"Maximum requests: {MAX_REQUESTS}, sequential, no retries")
    print(f"Output: {run_dir}")

    search_url = plan["sciencebase_search"]
    status, body, log = get_bytes(search_url, MAX_SEARCH_BYTES, "ScienceBase search")
    summary["requests"].append(log)
    if status in (401, 403, 429):
        summary["overall_technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
        summary["errors"].append(f"Stopped on HTTP {status}; no retries or bypass.")
    elif status != 200 or body is None:
        summary["overall_technical_status"] = "SEARCH_FAILED"
        summary["errors"].append(log.get("error") or f"ScienceBase search HTTP {status}.")
    else:
        try:
            search_payload = parse_json_bytes(body, "ScienceBase search")
            selected_item = select_release_item(search_payload)
            item_id = str(selected_item["id"])
            item_url = f"{SCIENCEBASE}/item/{item_id}?format=json"
            item_status, item_body, item_log = get_bytes(item_url, MAX_ITEM_BYTES, "ScienceBase item metadata")
            summary["requests"].append(item_log)
            if item_status in (401, 403, 429):
                summary["overall_technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
                summary["errors"].append(f"Stopped on HTTP {item_status}; no retries or bypass.")
            elif item_status != 200 or item_body is None:
                summary["overall_technical_status"] = "ITEM_METADATA_FAILED"
                summary["errors"].append(item_log.get("error") or f"Item metadata HTTP {item_status}.")
            else:
                item = parse_json_bytes(item_body, "ScienceBase item metadata")
                title = str(item.get("title") or selected_item.get("title") or "")
                if "2026" not in title or TARGET_TITLE_PHRASE.casefold() not in title.casefold():
                    raise ValueError(f"Fetched item title did not match the intended 2026 MCS item: {title!r}")
                files = collect_file_entries(item)
                csv_file = select_csv_file(files)
                xml_file = select_metadata_file(files)
                summary["sciencebase_item"] = {
                    "id": item_id, "title": title, "item_url": item_url,
                    "file_count": len(files),
                    "target_csv": {
                        "name": csv_file.get("name"), "declared_size": csv_file.get("size"),
                        "content_type": csv_file.get("contentType"),
                    },
                    "metadata_xml": (
                        {"name": xml_file.get("name"), "declared_size": xml_file.get("size")}
                        if xml_file else None
                    ),
                }

                csv_status, csv_body, csv_log = get_bytes(
                    str(csv_file["url"]), MAX_CSV_BYTES, "MCS 2026 commodity statistics CSV"
                )
                summary["requests"].append(csv_log)
                if csv_status in (401, 403, 429):
                    summary["overall_technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
                    summary["errors"].append(f"Stopped on HTTP {csv_status}; no retries or bypass.")
                elif csv_status != 200 or csv_body is None:
                    summary["overall_technical_status"] = "CSV_DOWNLOAD_FAILED"
                    summary["errors"].append(csv_log.get("error") or f"CSV HTTP {csv_status}.")
                else:
                    csv_path = run_dir / TARGET_CSV_NAME
                    csv_path.write_bytes(csv_body)
                    csv_text, encoding = decode_csv_bytes(csv_body)
                    analysis = analyse_csv_text(csv_text)
                    summary["csv_file"] = {
                        "path": str(csv_path), "bytes": len(csv_body),
                        "sha256": __import__("hashlib").sha256(csv_body).hexdigest(),
                        "encoding": encoding, "content_type": csv_log.get("content_type"),
                    }
                    summary["csv_analysis"] = {
                        key: value for key, value in analysis.items()
                        if key != "selected_material_rows"
                    }
                    if analysis.get("fieldnames") and analysis.get("selected_material_rows") is not None:
                        selected_path = run_dir / "selected-material-rows.csv"
                        write_selected_csv(
                            selected_path, analysis["fieldnames"], analysis["selected_material_rows"]
                        )
                        summary["selected_rows_csv"] = {
                            "path": str(selected_path),
                            "rows": len(analysis["selected_material_rows"]),
                        }

                    if xml_file:
                        if len(summary["requests"]) < MAX_REQUESTS:
                            xml_status, xml_body, xml_log = get_bytes(
                                str(xml_file["url"]), MAX_METADATA_BYTES, "MCS 2026 XML metadata"
                            )
                            summary["requests"].append(xml_log)
                            if xml_status == 200 and xml_body is not None:
                                xml_path = run_dir / Path(str(xml_file.get("name") or "metadata.xml")).name
                                xml_path.write_bytes(xml_body)
                                summary["metadata"] = {
                                    "path": str(xml_path),
                                    "bytes": len(xml_body),
                                    **parse_metadata_xml(xml_body),
                                }
                            else:
                                summary["warnings"].append(
                                    "An XML metadata file was listed but could not be retrieved or parsed."
                                )
                        else:
                            summary["warnings"].append("Request cap reached before XML metadata retrieval.")
                    else:
                        summary["warnings"].append(
                            "No standalone XML file was attached to the selected item; inspect item metadata and CSV notes."
                        )

                    analysis_status = analysis.get("status", "FAIL")
                    if analysis_status == "FAIL":
                        summary["overall_technical_status"] = "DATA_SCHEMA_OR_PARSE_FAIL"
                        summary["errors"].extend(
                            [analysis.get("failure", "CSV analysis failed.")]
                            + analysis.get("missing_required_columns", [])
                        )
                    elif analysis_status == "CONDITIONAL" or summary["warnings"] or (
                        summary.get("metadata") and summary["metadata"].get("parse_status") != "PASS"
                    ):
                        summary["overall_technical_status"] = "CONDITIONAL"
                    else:
                        summary["overall_technical_status"] = "PASS"
        except (ValueError, KeyError, TypeError) as exc:
            summary["overall_technical_status"] = "DISCOVERY_OR_VALIDATION_FAIL"
            summary["errors"].append(f"{type(exc).__name__}: {exc}")

    summary["requests_made"] = len(summary["requests"])
    summary["requests_within_cap"] = len(summary["requests"]) <= MAX_REQUESTS
    summary["finished_at_utc"] = utc_now()
    summary_path = run_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n===== FINAL SUMMARY =====")
    print(f"Requests: {summary['requests_made']}/{MAX_REQUESTS}")
    if summary.get("sciencebase_item"):
        print(f"ScienceBase item: {summary['sciencebase_item']['title']}")
        print(f"CSV: {summary['sciencebase_item']['target_csv']['name']}")
    if summary.get("csv_analysis"):
        analysis = summary["csv_analysis"]
        print(f"CSV rows/columns: {analysis.get('row_count', 0)}/{analysis.get('column_count', 0)}")
        print(f"Selected mineral rows: {analysis.get('selected_material_row_count', 0)}")
        for material, details in analysis.get("selected_materials", {}).items():
            print(
                f"  {material}: {details['row_count']} rows | "
                f"{details['distinct_country_count_in_world_sections']} countries | "
                f"world-section rows={details['world_production_or_reserves_section_rows']}"
            )
        print(f"CSV quality status: {analysis.get('status')}")
        if analysis.get("quality_issues"):
            for issue in analysis["quality_issues"]:
                print(f"  Review: {issue}")
    if summary.get("metadata"):
        print(
            f"XML metadata: {summary['metadata'].get('parse_status')} | "
            f"{summary['metadata'].get('attribute_label_count', 0)} attribute labels"
        )
    print(f"Overall technical status: {summary['overall_technical_status']}")
    for warning in summary["warnings"]:
        print(f"Warning: {warning}")
    for error in summary["errors"]:
        print(f"Error: {error}")
    print(f"Summary: {summary_path}")
    print("This is annual mineral context, not live supply disruption, import flow or shipment tracking.")
    return 0 if summary["overall_technical_status"] in ("PASS", "CONDITIONAL") else 1


if __name__ == "__main__":
    raise SystemExit(main())
