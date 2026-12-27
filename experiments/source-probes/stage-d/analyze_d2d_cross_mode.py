#!/usr/bin/env python3
"""Offline-only Stage D2-D reconciliation of GDACS, USGS MCS 2026 and UN/LOCODE evidence.

Run from the repository root with Python 3.12:
    py -3.12 .\\experiments\\source-probes\\stage-d\\analyze_d2d_cross_mode.py --show-plan
    py -3.12 .\\experiments\\source-probes\\stage-d\\analyze_d2d_cross_mode.py

This analyzer reuses Stage C outputs. It does not call provider endpoints, access a
project database, modify source evidence, or change production application code.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import sys
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
REPO_ROOT = Path.cwd()
STAGE_C_ROOT = Path("data/source-experiments/stage-c")
STAGE_D_ROOT = Path("data/source-experiments/stage-d")
DEFAULT_GDACS_ROOT = STAGE_C_ROOT / "gdacs-pagination"
DEFAULT_USGS_ROOT = STAGE_C_ROOT / "usgs-mcs-2026"
DEFAULT_UNLOCODE_ROOT = STAGE_C_ROOT / "unlocode"
DEFAULT_OUTPUT_ROOT = STAGE_D_ROOT / "d2-d-cross-mode"

GDACS_REQUIRED_COLUMNS = (
    "event_id", "event_type", "alert_level", "fromdate", "todate",
    "datemodified", "fromdate_timezone_status", "geometry_type", "coordinates_valid",
    "pilot_bbox_coordinate_match", "nearest_port_distance_km",
)
UNLOCODE_REQUIRED_COLUMNS = (
    "unlocode", "name", "function", "function_flags", "status", "change",
    "date_yymm", "coordinates_raw", "latitude_decimal", "longitude_decimal",
    "matched_target_groups", "remarks",
)
TARGET_MATERIALS = ("Lithium", "Nickel", "Cobalt", "Graphite", "Copper", "Rare earths")
PILOT_UNLOCODE_CODES = ("INMAA", "INENR", "INKAT", "INKTP", "INNSA", "INHAL", "INKOC")


class EvidenceError(RuntimeError):
    """Raised when an existing Stage C evidence package is missing or inconsistent."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise EvidenceError(f"Required JSON evidence is missing: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"Could not read valid JSON from {path}: {type(exc).__name__}: {exc}") from exc
    if not isinstance(value, dict):
        raise EvidenceError(f"Expected a JSON object in {path}")
    return value


def latest_run(root: Path, required_files: tuple[str, ...]) -> Path | None:
    """Find the newest run folder containing every explicitly required file."""
    if not root.is_dir():
        return None
    candidates = sorted(
        (child for child in root.glob("run_*") if child.is_dir()),
        key=lambda item: item.name,
        reverse=True,
    )
    for candidate in candidates:
        if all((candidate / name).is_file() for name in required_files):
            return candidate
    return None


def resolve_run_dir(explicit: str | None, root: Path, required_files: tuple[str, ...], label: str) -> Path:
    if explicit:
        path = Path(explicit)
        if not path.is_dir():
            raise EvidenceError(f"{label} run directory does not exist: {path}")
        return path
    found = latest_run(root, required_files)
    if found is None:
        needed = ", ".join(required_files)
        raise EvidenceError(
            f"Could not find a complete {label} Stage C run under {root}. "
            f"Expected one run folder containing: {needed}. Supply --{label.lower()}-run-dir if it is elsewhere."
        )
    return found


def read_csv_rows(path: Path, required_columns: tuple[str, ...]) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        raise EvidenceError(f"Required CSV evidence is missing: {path}")
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fields = reader.fieldnames or []
            if not fields:
                raise EvidenceError(f"CSV has no header row: {path}")
            if len(fields) != len(set(fields)):
                raise EvidenceError(f"CSV contains duplicate header names: {path}")
            missing = [field for field in required_columns if field not in fields]
            if missing:
                raise EvidenceError(f"CSV {path} is missing required columns: {missing}")
            rows = []
            for line_number, row in enumerate(reader, start=2):
                if None in row:
                    raise EvidenceError(f"CSV {path} has excess columns at line {line_number}")
                rows.append({key: (value or "").strip() for key, value in row.items()})
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise EvidenceError(f"Could not read CSV {path}: {type(exc).__name__}: {exc}") from exc
    return fields, rows


def as_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if value is None:
        return None
    normalized = str(value).strip().casefold()
    if normalized in {"true", "1", "yes", "y"}:
        return True
    if normalized in {"false", "0", "no", "n"}:
        return False
    return None


def as_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError, OverflowError):
        return None


def analyze_gdacs(run_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    summary_path = run_dir / "gdacs_final_validation_summary.json"
    events_path = run_dir / "gdacs_final_validation_events.csv"
    source_summary = load_json(summary_path)
    _, rows = read_csv_rows(events_path, GDACS_REQUIRED_COLUMNS)

    if source_summary.get("network_requests_made") != 0:
        raise EvidenceError("GDACS D2 analysis must use the offline saved-page audit, not make new requests.")
    totals = source_summary.get("record_totals")
    if not isinstance(totals, dict):
        raise EvidenceError("GDACS saved-page audit is missing record_totals.")
    reported_features = totals.get("features")
    if not isinstance(reported_features, int) or reported_features != len(rows):
        raise EvidenceError(
            f"GDACS event CSV row count ({len(rows)}) does not match audited feature count ({reported_features})."
        )

    event_ids = [row["event_id"] for row in rows if row["event_id"]]
    unique_ids = len(set(event_ids))
    if len(event_ids) != len(rows):
        raise EvidenceError("GDACS audit CSV contains one or more rows without an event ID.")
    if unique_ids != len(event_ids):
        raise EvidenceError("GDACS audit CSV contains duplicate event IDs; source evidence needs review.")
    reported_unique = totals.get("unique_event_ids_across_pages")
    if reported_unique is not None and reported_unique != unique_ids:
        raise EvidenceError("GDACS event CSV unique-ID count disagrees with the saved audit summary.")
    if totals.get("duplicate_event_ids_within_or_across_pages", 0) != 0:
        raise EvidenceError("The saved GDACS audit summary reports duplicate event IDs; investigate the original Stage C evidence.")

    event_counts = Counter(row["event_type"] or "(blank)" for row in rows)
    alert_counts = Counter(row["alert_level"].upper() or "(blank)" for row in rows)
    geometry_counts = Counter(row["geometry_type"] or "(blank)" for row in rows)
    timezone_status_counts = Counter(row["fromdate_timezone_status"] or "(blank)" for row in rows)
    bbox_matches = sum(as_bool(row["pilot_bbox_coordinate_match"]) is True for row in rows)
    valid_coordinate_rows = sum(as_bool(row["coordinates_valid"]) is True for row in rows)
    nearest_distance_values = [
        value for row in rows if (value := as_float(row["nearest_port_distance_km"])) is not None
    ]
    distances_within_250_km = sum(value <= 250 for value in nearest_distance_values)

    page_summaries = source_summary.get("input_pages")
    page_counts: list[dict[str, Any]] = []
    if isinstance(page_summaries, list):
        for page in page_summaries:
            if isinstance(page, dict):
                page_counts.append({
                    "page": page.get("page"),
                    "feature_count": page.get("feature_count"),
                    "reached_page_size": page.get("reached_configured_page_size"),
                })

    recorded_event_counts = source_summary.get("event_type_counts")
    if isinstance(recorded_event_counts, dict) and recorded_event_counts != dict(event_counts):
        raise EvidenceError("GDACS event-type distribution in the event CSV disagrees with the saved audit summary.")
    recorded_alert_counts = source_summary.get("alert_level_counts")
    if isinstance(recorded_alert_counts, dict) and recorded_alert_counts != dict(alert_counts):
        raise EvidenceError("GDACS alert-level distribution in the event CSV disagrees with the saved audit summary.")

    proximity = source_summary.get("features_within_distance_thresholds_of_either_port", {})
    if not isinstance(proximity, dict):
        proximity = {}
    return {
        "source": "GDACS",
        "stage_c_run_id": run_dir.name,
        "evidence_status": "RECONCILED_OFFLINE_SAVED_PAGE_AUDIT",
        "features_audited": len(rows),
        "unique_event_ids": unique_ids,
        "event_type_counts": dict(sorted(event_counts.items())),
        "alert_level_counts": dict(sorted(alert_counts.items())),
        "geometry_type_counts": dict(sorted(geometry_counts.items())),
        "valid_coordinate_rows": valid_coordinate_rows,
        "pilot_bbox_coordinate_matches": bbox_matches,
        "rows_with_nearest_port_distance": len(nearest_distance_values),
        "rows_within_250_km_by_recorded_nearest_vertex_distance": distances_within_250_km,
        "timezone_status_counts_for_fromdate": dict(sorted(timezone_status_counts.items())),
        "timezone_naive_timestamp_counts_from_audit": source_summary.get("timezone_naive_timestamp_counts", {}),
        "timestamp_status_counts_from_audit": source_summary.get("timestamp_status_counts", {}),
        "pages": page_counts,
        "pages_reaching_page_size": totals.get("pages_reaching_configured_page_size"),
        "full_query_completeness_proven": totals.get("full_query_completeness_proven", False),
        "recorded_distance_threshold_counts": proximity,
        "timestamp_parse_failures": source_summary.get("timestamp_parse_failure_counts", {}),
        "missing_required_properties": source_summary.get("required_property_missing_counts", {}),
        "rights_status": (source_summary.get("rights_review") or {}).get("status", "NOT_RECORDED"),
        "request_count_for_d2": 0,
        "interpretation_limits": [
            "The audited records are a bounded two-page Stage C sample, not an exhaustive result inventory.",
            "All event dates in the supplied sample are timezone-naive; this analyzer does not infer UTC.",
            "Point/vertex-to-port distance is only a coarse proximity screen, not a hazard footprint or impact radius.",
            "A GDACS event or alert does not prove disruption to a specific asset, route, port or shipment.",
            "Automatic alerts and impact estimates require confirmation against authoritative national/scientific sources.",
            "Storage, derived-analysis, dashboard-display and redistribution rights remain conditional pending review.",
        ],
    }, [
        {"dimension": "event_type", "value": key, "record_count": count}
        for key, count in sorted(event_counts.items())
    ] + [
        {"dimension": "alert_level", "value": key, "record_count": count}
        for key, count in sorted(alert_counts.items())
    ]


def import_usgs_parser():
    stage_c_probe_dir = Path(__file__).resolve().parents[1] / "stage-c"
    stage_c_probe_text = str(stage_c_probe_dir)
    if stage_c_probe_text not in sys.path:
        sys.path.insert(0, stage_c_probe_text)
    try:
        return importlib.import_module("probe_usgs_mcs_2026")
    except ImportError as exc:
        raise EvidenceError(
            "Could not import the current Stage C USGS MCS parser. "
            "Run this script from the repository containing experiments/source-probes/stage-c."
        ) from exc


def analyze_usgs(run_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    summary = load_json(run_dir / "summary.json")
    csv_path = run_dir / "MCS2026_Commodities_Data.csv"
    if not csv_path.is_file():
        raise EvidenceError(f"USGS source CSV is missing: {csv_path}")
    expected_hash = (summary.get("csv_file") or {}).get("sha256")
    if not expected_hash:
        raise EvidenceError("USGS Stage C summary has no CSV SHA-256 to verify the downloaded file.")
    actual_hash = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if actual_hash != expected_hash:
        raise EvidenceError(
            f"USGS source CSV SHA-256 mismatch. Expected {expected_hash}; found {actual_hash}."
        )

    parser_module = import_usgs_parser()
    parser_version = getattr(parser_module, "SCRIPT_VERSION", None)
    if parser_version != "1.0.1":
        raise EvidenceError(
            f"Expected the reviewed Stage C USGS parser v1.0.1; found {parser_version!r}. "
            "Review the parser change before continuing D2-D."
        )
    decoded, encoding = parser_module.decode_csv_bytes(csv_path.read_bytes())
    parsed = parser_module.analyse_csv_text(decoded)
    if parsed.get("status") not in {"PASS", "CONDITIONAL"}:
        raise EvidenceError(
            "Current USGS v1.0.1 parser could not validate the existing source CSV: "
            + str(parsed.get("failure") or parsed.get("quality_issues") or parsed.get("missing_required_columns"))
        )
    selected_rows = parsed.get("selected_material_rows")
    if not isinstance(selected_rows, list):
        raise EvidenceError("Current USGS parser did not return selected target-material rows.")
    resolved = parsed.get("resolved_columns") or {}

    def cell(row: dict[str, Any], key: str) -> str:
        name = resolved.get(key)
        return str(row.get(name) or "").strip() if name else ""

    material_rows: list[dict[str, Any]] = []
    material_summary = parsed.get("selected_materials") or {}
    for material in TARGET_MATERIALS:
        detail = material_summary.get(material)
        if not isinstance(detail, dict):
            raise EvidenceError(f"Current USGS parser did not return target group: {material}")
        years = detail.get("year_labels", [])
        units = detail.get("units_as_published", {})
        material_rows.append({
            "material": material,
            "selected_rows": detail.get("row_count", 0),
            "world_production_or_reserves_rows": detail.get("world_production_or_reserves_section_rows", 0),
            "world_total_label_rows": detail.get("world_total_label_rows", 0),
            "distinct_country_count_in_world_sections": detail.get("distinct_country_count_in_world_sections", 0),
            "year_labels": ";".join(str(item) for item in years),
            "year_2025_rows": detail.get("year_2025_rows", 0),
            "year_2025_estimate_marker_rows": detail.get("year_2025_rows_with_estimate_marker_in_notes", 0),
            "units_as_published": ";".join(sorted(str(item) for item in units)),
            "value_kinds_as_published": ";".join(sorted(str(item) for item in (detail.get("value_kinds_as_published") or {}))),
        })

    xml_requests = [
        item for item in (summary.get("requests") or [])
        if isinstance(item, dict) and item.get("purpose") == "MCS 2026 XML metadata"
    ]
    xml_statuses = [item.get("http_status") for item in xml_requests]
    return {
        "source": "USGS Mineral Commodity Summaries 2026",
        "stage_c_run_id": summary.get("run_id"),
        "evidence_status": "SOURCE_FILE_HASH_VERIFIED_AND_REPARSED_WITH_V1_0_1",
        "parser_version": getattr(parser_module, "SCRIPT_VERSION", "UNKNOWN"),
        "csv_file_name": csv_path.name,
        "csv_bytes": csv_path.stat().st_size,
        "csv_sha256_expected": expected_hash,
        "csv_sha256_actual": actual_hash,
        "csv_sha256_matches": True,
        "csv_encoding_reused": encoding,
        "source_rows_reparsed": parsed.get("row_count"),
        "source_columns": parsed.get("column_count"),
        "selected_target_material_rows": parsed.get("selected_material_row_count"),
        "selected_target_rows_missing_required_dimensions": parsed.get("missing_required_dimension_counts", {}),
        "full_export_missing_dimension_counts_diagnostic": parsed.get("all_rows_missing_dimension_counts", {}),
        "duplicate_candidate_target_row_keys": parsed.get("duplicate_candidate_row_keys"),
        "target_materials": material_summary,
        "xml_metadata_http_statuses": xml_statuses,
        "xml_metadata_note": (
            "The optional XML metadata request returned HTTP 502 in the Stage C run; "
            "it was not retried and is not required to parse the already downloaded CSV."
            if 502 in xml_statuses else "No Stage C XML HTTP 502 was recorded in the supplied run summary."
        ),
        "rights_status": "CC0_1_0_DATA_RELEASE_CREDIT_USGS",
        "interpretation_limits": [
            "MCS is annual mineral production/reserves and U.S. salient-statistics context, not a live disruption feed.",
            "It does not establish Indian import flows, a specific supplier relationship, shipments or current mine outages.",
            "Preserve units, section/statistic definitions, years, country and notes; do not combine unlike measures.",
            "Published markers such as W, NA, dashes, blanks and qualified text are not zero.",
            "2025 values are estimates where the USGS publication identifies them as estimates.",
            "Rare-earth world production/reserves are group-level; do not present them as country production for each magnet rare-earth element.",
            "The source data release is marked CC0 1.0; cite USGS and assess third-party content in the companion PDF separately.",
        ],
    }, material_rows


def analyze_unlocode(run_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    summary = load_json(run_dir / "summary.json")
    if summary.get("outcome") != "ARCHIVE_VERIFIED_AND_CODE_LISTS_PARSED":
        raise EvidenceError(
            "UN/LOCODE Stage C run is not a completed archive-and-parse run: "
            + str(summary.get("outcome"))
        )
    archive_path = run_dir / "unlocode-latest.zip"
    if not archive_path.is_file():
        raise EvidenceError(f"UN/LOCODE source archive is missing: {archive_path}")
    archive_info = summary.get("archive") or {}
    expected_hash = archive_info.get("zip_sha256")
    if not expected_hash:
        raise EvidenceError("UN/LOCODE Stage C summary has no archive SHA-256.")
    actual_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if actual_hash != expected_hash:
        raise EvidenceError(
            f"UN/LOCODE ZIP SHA-256 mismatch. Expected {expected_hash}; found {actual_hash}."
        )
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            bad_member = archive.testzip()
            if bad_member:
                raise EvidenceError(f"UN/LOCODE ZIP CRC failed for archive member: {bad_member}")
            members = [item.filename for item in archive.infolist() if not item.is_dir()]
    except (OSError, zipfile.BadZipFile) as exc:
        raise EvidenceError(f"UN/LOCODE archive cannot be opened as a valid ZIP: {exc}") from exc

    analysis = summary.get("analysis")
    if not isinstance(analysis, dict):
        raise EvidenceError("UN/LOCODE Stage C summary is missing parsed analysis data.")
    global_data = analysis.get("global") or {}
    india_data = analysis.get("india") or {}
    if not global_data or not india_data:
        raise EvidenceError("UN/LOCODE Stage C summary is missing global or India analysis blocks.")
    _, rows = read_csv_rows(run_dir / "india_location_matches.csv", UNLOCODE_REQUIRED_COLUMNS)
    if len(rows) != india_data.get("target_name_match_records"):
        raise EvidenceError(
            "UN/LOCODE location-match CSV row count does not match the Stage C summary."
        )
    codes_present = Counter(row["unlocode"].upper() for row in rows if row["unlocode"])
    focus_rows = [row for row in rows if row["unlocode"].upper() in PILOT_UNLOCODE_CODES]
    found_focus = {row["unlocode"].upper() for row in focus_rows}
    missing_focus = sorted(set(PILOT_UNLOCODE_CODES) - found_focus)
    candidates = []
    for row in sorted(focus_rows, key=lambda item: (item["unlocode"], item["name"], item["change"])):
        candidates.append({
            "unlocode": row["unlocode"].upper(),
            "name": row["name"],
            "function": row["function"],
            "function_flags": row["function_flags"],
            "status": row["status"],
            "change": row.get("change", ""),
            "date_yymm": row["date_yymm"],
            "coordinates_raw": row["coordinates_raw"],
            "latitude_decimal": row["latitude_decimal"],
            "longitude_decimal": row["longitude_decimal"],
            "approx_km_to_chennai_reference": row.get("approx_km_to_chennai_reference", ""),
            "approx_km_to_kamarajar_reference": row.get("approx_km_to_kamarajar_reference", ""),
            "matched_target_groups": row["matched_target_groups"],
            "remarks": row["remarks"],
        })

    India_rows = india_data.get("records_parsed")
    india_coord_rows = india_data.get("coordinates_parsed")
    india_coordinate_coverage = (
        round(india_coord_rows / India_rows, 4)
        if isinstance(India_rows, int) and India_rows > 0 and isinstance(india_coord_rows, int)
        else None
    )
    pub = summary.get("publications_page") or {}
    return {
        "source": "UN/LOCODE",
        "stage_c_run_id": summary.get("run_id"),
        "evidence_status": "ARCHIVE_HASH_AND_CRC_VERIFIED; INDIA_LOCATION_MATCHES_RECONCILED",
        "production_edition_text": pub.get("production_edition_text"),
        "pre_release_last_updated_text": pub.get("prerelease_last_updated_text"),
        "global_location_rows": global_data.get("records_parsed"),
        "global_duplicate_country_location_keys": global_data.get("duplicate_country_location_keys"),
        "india_location_rows": India_rows,
        "india_unique_country_location_keys": india_data.get("unique_country_location_keys"),
        "india_rows_with_coordinates": india_data.get("records_with_coordinates"),
        "india_coordinates_parsed": india_coord_rows,
        "india_coordinates_parse_failures": india_data.get("coordinates_unparsed_or_invalid"),
        "india_parseable_coordinate_share": india_coordinate_coverage,
        "india_candidate_name_match_rows": len(rows),
        "pilot_reference_codes_found": sorted(found_focus),
        "pilot_reference_codes_not_found": missing_focus,
        "pilot_candidate_code_occurrences": dict(sorted(codes_present.items())),
        "india_duplicate_country_location_keys": global_data.get("india_duplicate_country_location_keys", []),
        "archive_file_name": archive_path.name,
        "archive_bytes": archive_path.stat().st_size,
        "archive_sha256_expected": expected_hash,
        "archive_sha256_actual": actual_hash,
        "archive_sha256_matches": True,
        "archive_crc_test": "PASSED",
        "code_list_members": [name for name in members if "codelistpart" in name.casefold()],
        "rights_status": "UNRESOLVED_DATASET_SCOPE_CLARIFICATION_REQUIRED",
        "interpretation_limits": [
            "A UN/LOCODE identifies a trade/transport location, not necessarily an individual terminal, berth or gate.",
            "Function 1 indicates that a maritime port exists within the coded location; it does not mean the code denotes only that port.",
            "Published coordinates are degree-minute values at one-minute resolution (roughly 1.8 km), not terminal-grade coordinates.",
            "Status codes and change indicators are data-maintenance attributes, not real-time operating status.",
            "Duplicate country/location codes must be interpreted with Change, Date and names; do not blindly deduplicate.",
            "The rolling pre-release can change before formal publication; the tested snapshot must remain versioned by hash and retrieval date.",
            "The site footer's CC BY 4.0 reference and general terms have an unresolved scope relationship for the raw dataset and derived uses.",
        ],
    }, candidates


def analyze_evidence(gdacs_run_dir: Path, usgs_run_dir: Path, unlocode_run_dir: Path) -> tuple[dict[str, Any], dict[str, list[dict[str, Any]]]]:
    gdacs, gdacs_counts = analyze_gdacs(gdacs_run_dir)
    usgs, usgs_rows = analyze_usgs(usgs_run_dir)
    unlocode, unlocode_rows = analyze_unlocode(unlocode_run_dir)
    run_ids = {
        "gdacs": gdacs_run_dir.name,
        "usgs_mcs_2026": usgs_run_dir.name,
        "unlocode": unlocode_run_dir.name,
    }
    evidence_rows = [
        {
            "source": "GDACS",
            "source_role": "Cross-mode multi-hazard discovery and contextual alerting",
            "evidence_status": gdacs["evidence_status"],
            "unique_contribution": "Identifies candidate earthquake, tropical-cyclone and flood events for later asset/corridor investigation.",
            "principal_limit": "The supplied 200-record, two-page sample is remote from the pilot; both pages hit the 100-record cap and the full search result is incomplete/unknown.",
            "rights_status": gdacs["rights_status"],
        },
        {
            "source": "USGS MCS 2026",
            "source_role": "Annual mineral production, reserves and U.S. salient-statistics benchmark context",
            "evidence_status": usgs["evidence_status"],
            "unique_contribution": "Provides annual country-level world production/reserves context for the six target mineral groups.",
            "principal_limit": "Not live disruption or Indian import-dependency evidence; rare-earth world tables are group-level.",
            "rights_status": usgs["rights_status"],
        },
        {
            "source": "UN/LOCODE",
            "source_role": "Multimodal trade/transport location identifiers and candidate cross-source matching reference",
            "evidence_status": unlocode["evidence_status"],
            "unique_contribution": "Adds standardized five-character trade-location codes and transport-function indicators across modes.",
            "principal_limit": "Area-level identity and one-minute coordinates are not terminal/gate geocoding; dataset reuse terms remain unresolved.",
            "rights_status": unlocode["rights_status"],
        },
    ]
    summary = {
        "analysis": "stage_d2d_cross_mode_individual_source_evidence_reconciliation",
        "analyzer_version": VERSION,
        "created_at_utc": utc_now(),
        "stage_c_run_ids": run_ids,
        "network_requests": 0,
        "database_connections": 0,
        "source_evidence_rows": evidence_rows,
        "sources": {"gdacs": gdacs, "usgs_mcs_2026": usgs, "unlocode": unlocode},
        "batch_level_observations_not_a_d3_or_d4_decision": [
            "The three sources represent different information classes: hazard discovery, annual mineral context and location reference.",
            "They are not substitutes for one another. Their usefulness as a combined portfolio and their gaps must be decided in D3/D4.",
            "UN/LOCODE candidates can help identify locations but do not replace precise asset/terminal references already required by operational sources.",
            "GDACS hazard events require separate geographic/asset matching and authoritative validation before any disruption inference.",
            "USGS MCS requires a separate trade-flow or supplier-dependency source before drawing India import exposure conclusions.",
        ],
        "stage_and_decision_boundaries": [
            "This is D2-D individual-source evidence reconciliation only.",
            "No final source portfolio is selected here; D3 and D4 remain separate.",
            "D2-D does not close Stage C or approve production integration.",
            "No connectors, database tables, agents, frontend features or production pipelines are created.",
        ],
    }
    tables = {
        "gdacs_event_distribution": gdacs_counts,
        "usgs_material_coverage": usgs_rows,
        "unlocode_pilot_candidates": unlocode_rows,
        "source_evidence": evidence_rows,
    }
    return summary, tables


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_plan(gdacs_dir: Path | None = None, usgs_dir: Path | None = None, unlocode_dir: Path | None = None) -> dict[str, Any]:
    gdacs = gdacs_dir or latest_run(DEFAULT_GDACS_ROOT, ("gdacs_final_validation_summary.json", "gdacs_final_validation_events.csv"))
    usgs = usgs_dir or latest_run(DEFAULT_USGS_ROOT, ("summary.json", "MCS2026_Commodities_Data.csv"))
    unlocode = unlocode_dir or latest_run(DEFAULT_UNLOCODE_ROOT, ("summary.json", "unlocode-latest.zip", "india_location_matches.csv"))
    return {
        "batch": "D2-D Cross-mode/supporting individual source evidence reconciliation",
        "analyzer_version": VERSION,
        "default_inputs": {
            "gdacs_run_dir": str(gdacs) if gdacs else None,
            "usgs_run_dir": str(usgs) if usgs else None,
            "unlocode_run_dir": str(unlocode) if unlocode else None,
        },
        "network_requests": 0,
        "database_connections": 0,
        "writes_to_stage_c_inputs": False,
        "provider_requests": "None. Reuses the completed Stage C outputs only.",
        "planned_checks": {
            "gdacs": [
                "Reconcile audited event CSV row count and unique IDs against the saved Stage C audit summary.",
                "Report event/alert distributions, geometry, basic coordinate validity, pilot proximity and timestamp timezone status.",
                "Preserve the 100-record page cap, two-page non-exhaustive status and conditional rights limitations.",
            ],
            "usgs_mcs_2026": [
                "Verify the existing CSV SHA-256 against its Stage C manifest.",
                "Reparse the existing CSV using the current Stage C v1.0.1 parser; do not download it again.",
                "Summarize six target material groups, world production/reserves country coverage, years, units and 2025 estimate markers.",
                "Keep optional XML HTTP 502 separate from CSV validity; preserve the aggregated rare-earth interpretation limit.",
            ],
            "unlocode": [
                "Verify the existing ZIP SHA-256 and all ZIP CRC records; do not download a new rolling pre-release.",
                "Reconcile India location-match CSV rows with the Stage C parsed summary.",
                "Expose separate Chennai, Ennore, Kattupalli, JNPT/Nhava Sheva, Haldia and Kochi candidate rows without upgrading them to terminal truth.",
                "Report missing/invalid coordinate coverage, duplicate/change/status context and unresolved dataset-specific reuse terms.",
            ],
        },
        "outputs": [
            "summary.json", "source_evidence.csv", "gdacs_event_distribution.csv",
            "usgs_material_coverage.csv", "unlocode_pilot_candidates.csv",
        ],
        "limitations": [
            "The analyzer validates the supplied Stage C snapshots, not current provider state.",
            "The latest UN/LOCODE pre-release may have changed since the saved snapshot; this run does not refresh it.",
            "This batch is not the D3 source-combination/gap analysis or the D4 final selection.",
        ],
        "no_network_requests_in_plan_mode": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gdacs-run-dir", help="Exact Stage C GDACS pagination run directory, if not in the default location.")
    parser.add_argument("--usgs-run-dir", help="Exact Stage C USGS MCS 2026 run directory, if not in the default location.")
    parser.add_argument("--unlocode-run-dir", help="Exact Stage C UN/LOCODE run directory, if not in the default location.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_ROOT, help="Output root for the offline D2-D analysis.")
    parser.add_argument("--show-plan", action="store_true", help="Print resolved input paths and checks without reading source files or making requests.")
    args = parser.parse_args(argv)

    gdacs_dir = Path(args.gdacs_run_dir) if args.gdacs_run_dir else latest_run(
        DEFAULT_GDACS_ROOT, ("gdacs_final_validation_summary.json", "gdacs_final_validation_events.csv")
    )
    usgs_dir = Path(args.usgs_run_dir) if args.usgs_run_dir else latest_run(
        DEFAULT_USGS_ROOT, ("summary.json", "MCS2026_Commodities_Data.csv")
    )
    unlocode_dir = Path(args.unlocode_run_dir) if args.unlocode_run_dir else latest_run(
        DEFAULT_UNLOCODE_ROOT, ("summary.json", "unlocode-latest.zip", "india_location_matches.csv")
    )

    plan = build_plan(gdacs_dir, usgs_dir, unlocode_dir)
    print("SupplySentry2 | D2-D cross-mode evidence analyzer")
    print(f"Analyzer version: {VERSION}")
    print(f"Python: {sys.version.split()[0]}")
    if args.show_plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        print("\nNo network requests or database connections made.")
        return 0

    missing = [name for name, path in (
        ("GDACS", gdacs_dir), ("USGS MCS 2026", usgs_dir), ("UN/LOCODE", unlocode_dir)
    ) if path is None or not Path(path).is_dir()]
    if missing:
        print("ERROR: missing Stage C evidence run(s): " + ", ".join(missing), file=sys.stderr)
        print("Use --gdacs-run-dir, --usgs-run-dir and --unlocode-run-dir to point to the existing run folders.", file=sys.stderr)
        return 2

    try:
        summary, tables = analyze_evidence(Path(gdacs_dir), Path(usgs_dir), Path(unlocode_dir))
        output_run = args.output_dir / f"run_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
        output_run.mkdir(parents=True, exist_ok=False)
        for name, rows in tables.items():
            write_csv(output_run / f"{name}.csv", rows)
        summary["output_directory"] = str(output_run)
        summary_path = output_run / "summary.json"
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    except (EvidenceError, OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    print("\n===== D2-D OFFLINE ANALYSIS SUMMARY =====")
    print(f"GDACS: {summary['sources']['gdacs']['features_audited']} audited events | "
          f"{summary['sources']['gdacs']['pilot_bbox_coordinate_matches']} pilot-box matches | "
          f"{summary['sources']['gdacs']['rows_within_250_km_by_recorded_nearest_vertex_distance']} within 250 km by recorded point/vertex screen")
    print(f"USGS MCS: {summary['sources']['usgs_mcs_2026']['source_rows_reparsed']} CSV rows | "
          f"{summary['sources']['usgs_mcs_2026']['selected_target_material_rows']} target-material rows | "
          f"parser={summary['sources']['usgs_mcs_2026']['parser_version']}")
    print(f"UN/LOCODE: {summary['sources']['unlocode']['global_location_rows']} global locations | "
          f"{summary['sources']['unlocode']['india_location_rows']} India locations | "
          f"{summary['sources']['unlocode']['india_candidate_name_match_rows']} candidate-name matches")
    print("Network requests: 0 | Database connections: 0")
    print(f"Summary: {summary_path}")
    print("CSVs: source_evidence.csv, gdacs_event_distribution.csv, usgs_material_coverage.csv, unlocode_pilot_candidates.csv")
    print("No Stage C evidence, database, production files or Git-tracked data were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
