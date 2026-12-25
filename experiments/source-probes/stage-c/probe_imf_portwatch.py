#!/usr/bin/env python3
r"""Bounded IMF PortWatch Stage C feasibility probe.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_imf_portwatch.py

This is a small, read-only sample, not a bulk extract. It queries only Indian
port-reference candidates matching Chennai/Madras/Kamarajar/Ennore, then checks
a count, the oldest row and up to five latest daily rows for at most three
candidate port IDs. No API key, login, retry, database or paid service is used.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services"
PORT_REFERENCE = f"{BASE}/PortWatch_ports_database/FeatureServer/0"
DAILY_ACTIVITY = f"{BASE}/Daily_Ports_Data/FeatureServer/0"

TIMEOUT_SECONDS = 35
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_REQUESTS = 12
MAX_REFERENCE_ROWS = 25
MAX_DAILY_CANDIDATES = 3
LATEST_ROWS_PER_PORT = 5
USER_AGENT = "SupplySentry2-StageC-Feasibility/1.0 (academic research)"
OUTPUT_ROOT = Path("data/source-experiments/stage-c/imf-portwatch")

REFERENCE_FIELDS = [
    "ObjectId", "portid", "portname", "country", "ISO3", "fullname",
    "lat", "lon", "LOCODE",
]
DAILY_EXPECTED_FIELDS = [
    "date", "year", "month", "day", "portid", "portname", "country", "ISO3",
    "portcalls_container", "portcalls_dry_bulk", "portcalls_general_cargo",
    "portcalls_roro", "portcalls_tanker", "portcalls_cargo", "portcalls",
    "import_container", "import_dry_bulk", "import_general_cargo",
    "import_roro", "import_tanker", "import_cargo", "import",
    "export_container", "export_dry_bulk", "export_general_cargo",
    "export_roro", "export_tanker", "export_cargo", "export",
]
CALL_FIELDS = [
    "portcalls_container", "portcalls_dry_bulk", "portcalls_general_cargo",
    "portcalls_roro", "portcalls_tanker", "portcalls_cargo", "portcalls",
]
VOLUME_FIELDS = [
    "import_container", "import_dry_bulk", "import_general_cargo",
    "import_roro", "import_tanker", "import_cargo", "import",
    "export_container", "export_dry_bulk", "export_general_cargo",
    "export_roro", "export_tanker", "export_cargo", "export",
]

REQUEST_LOG: list[dict] = []
ERRORS: list[str] = []
STOP_REQUESTS = False


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def epoch_ms_to_utc(value: object) -> str | None:
    try:
        if value is None:
            return None
        return datetime.fromtimestamp(float(value) / 1000, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    except (TypeError, ValueError, OSError, OverflowError):
        return None


def make_output_dir(base: Path, run_id: str) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    target = base / f"run_{run_id}"
    suffix = 1
    while target.exists():
        target = base / f"run_{run_id}_{suffix:02d}"
        suffix += 1
    target.mkdir(parents=True)
    return target


def api_get(name: str, endpoint: str, params: dict[str, object]) -> dict | None:
    global STOP_REQUESTS
    if STOP_REQUESTS:
        return None
    if len(REQUEST_LOG) >= MAX_REQUESTS:
        ERRORS.append(f"{name}: request safety cap ({MAX_REQUESTS}) reached.")
        STOP_REQUESTS = True
        return None

    query = urlencode({key: str(value) for key, value in params.items()})
    url = f"{endpoint}?{query}"
    started = time.perf_counter()
    log = {
        "name": name,
        "url": url,
        "requested_at_utc": utc_now(),
        "http_status": None,
        "content_type": None,
        "response_bytes": 0,
        "duration_seconds": None,
        "outcome": None,
        "error": None,
    }
    REQUEST_LOG.append(log)
    print(f"\n===== {name} =====")
    print(f"Request UTC: {log['requested_at_utc']}")
    try:
        request = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
            method="GET",
        )
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            log["http_status"] = response.status
            log["content_type"] = response.headers.get("Content-Type")
            body = response.read(MAX_RESPONSE_BYTES + 1)
        log["duration_seconds"] = round(time.perf_counter() - started, 3)
        log["response_bytes"] = len(body)
        if len(body) > MAX_RESPONSE_BYTES:
            log["outcome"] = "RESPONSE_SIZE_LIMIT_EXCEEDED"
            log["error"] = f"Response exceeded {MAX_RESPONSE_BYTES} bytes."
            ERRORS.append(f"{name}: {log['error']}")
            print(f"HTTP {log['http_status']} | response exceeded safety cap")
            STOP_REQUESTS = True
            return None
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            log["outcome"] = "JSON_PARSE_FAILED"
            log["error"] = f"{type(exc).__name__}: {exc}"
            ERRORS.append(f"{name}: {log['error']}")
            print(f"HTTP {log['http_status']} | JSON parse failed")
            return None
        if not isinstance(payload, dict):
            log["outcome"] = "UNEXPECTED_JSON_ROOT"
            log["error"] = "Expected a JSON object."
            ERRORS.append(f"{name}: {log['error']}")
            return None
        if isinstance(payload.get("error"), dict):
            arc_error = payload["error"]
            code = arc_error.get("code")
            message = str(arc_error.get("message") or "ArcGIS returned an error.")
            details = arc_error.get("details") or []
            log["outcome"] = "ARCGIS_ERROR"
            log["error"] = {"code": code, "message": message, "details": details}
            ERRORS.append(f"{name}: ArcGIS error {code}: {message}")
            print(f"HTTP {log['http_status']} | ArcGIS error {code}: {message}")
            if code in (401, 403, 429):
                STOP_REQUESTS = True
            return None
        log["outcome"] = "JSON_PARSED"
        print(
            f"HTTP {log['http_status']} | JSON parsed | "
            f"bytes={log['response_bytes']} | duration={log['duration_seconds']}s"
        )
        return payload
    except HTTPError as exc:
        log["http_status"] = exc.code
        log["duration_seconds"] = round(time.perf_counter() - started, 3)
        log["outcome"] = "HTTP_ERROR"
        log["error"] = str(exc)
        ERRORS.append(f"{name}: HTTP {exc.code}: {exc}")
        print(f"HTTP {exc.code} | {exc}")
        if exc.code in (401, 403, 429):
            STOP_REQUESTS = True
            print("Stopping all remaining PortWatch requests after access/rate-limit response.")
        return None
    except (URLError, TimeoutError, OSError) as exc:
        log["duration_seconds"] = round(time.perf_counter() - started, 3)
        log["outcome"] = "REQUEST_FAILED"
        log["error"] = f"{type(exc).__name__}: {exc}"
        ERRORS.append(f"{name}: {log['error']}")
        print(f"Request failed | {log['error']}")
        return None
    finally:
        # Small pause between sequential requests; this is not a retry.
        time.sleep(0.25)


def field_map(metadata: dict | None) -> dict[str, dict]:
    if not metadata or not isinstance(metadata.get("fields"), list):
        return {}
    return {
        str(item.get("name")): item
        for item in metadata["fields"]
        if isinstance(item, dict) and item.get("name")
    }


def metadata_summary(metadata: dict | None) -> dict:
    if not metadata:
        return {"retrieved": False}
    editing = metadata.get("editingInfo") or {}
    fields = field_map(metadata)
    return {
        "retrieved": True,
        "name": metadata.get("name"),
        "type": metadata.get("type"),
        "geometry_type": metadata.get("geometryType"),
        "max_record_count": metadata.get("maxRecordCount"),
        "supports_pagination": (metadata.get("advancedQueryCapabilities") or {}).get("supportsPagination"),
        "last_edit_date_utc": epoch_ms_to_utc(editing.get("lastEditDate")),
        "data_last_edit_date_utc": epoch_ms_to_utc(editing.get("dataLastEditDate")),
        "schema_last_edit_date_utc": epoch_ms_to_utc(editing.get("schemaLastEditDate")),
        "date_fields_time_reference": metadata.get("dateFieldsTimeReference"),
        "field_names": list(fields),
        "fields": [
            {"name": name, "type": item.get("type"), "nullable": item.get("nullable")}
            for name, item in fields.items()
        ],
    }


def classify_candidate(attributes: dict) -> list[str]:
    name = " ".join(
        str(attributes.get(field) or "")
        for field in ("portname", "fullname")
    ).casefold()
    labels = []
    if "chennai" in name or "madras" in name:
        labels.append("CHENNAI_OR_MADRAS")
    if "kamarajar" in name:
        labels.append("KAMARAJAR_EXPLICIT_NAME")
    if "ennore" in name:
        labels.append("ENNORE_NAME_REQUIRES_IDENTITY_REVIEW")
    return labels


def candidate_summary(feature: dict) -> dict:
    attributes = feature.get("attributes") or {}
    geometry = feature.get("geometry") or {}
    lat = attributes.get("lat")
    lon = attributes.get("lon")
    geom_y = geometry.get("y")
    geom_x = geometry.get("x")
    spatial_reference = geometry.get("spatialReference") or {}
    geometry_wkid = spatial_reference.get("latestWkid") or spatial_reference.get("wkid")
    point = None
    if geom_x is not None and geom_y is not None and geometry_wkid in (4326, "4326"):
        try:
            point = {"latitude": float(geom_y), "longitude": float(geom_x), "coordinate_source": "geometry_wgs84"}
        except (TypeError, ValueError):
            point = None
    if point is None and lat is not None and lon is not None:
        try:
            point = {"latitude": float(lat), "longitude": float(lon), "coordinate_source": "latitude_longitude_attributes"}
        except (TypeError, ValueError):
            point = None
    in_pilot_box = None
    if point:
        in_pilot_box = 12.0 <= point["latitude"] <= 14.0 and 79.0 <= point["longitude"] <= 82.0
    return {
        "object_id": attributes.get("ObjectId"),
        "portid": attributes.get("portid"),
        "portname": attributes.get("portname"),
        "fullname": attributes.get("fullname"),
        "country": attributes.get("country"),
        "ISO3": attributes.get("ISO3"),
        "LOCODE": attributes.get("LOCODE"),
        "attribute_lat": lat,
        "attribute_lon": lon,
        "geometry_point": point,
        "geometry_spatial_reference": spatial_reference or None,
        "inside_coarse_pilot_bbox": in_pilot_box,
        "candidate_labels": classify_candidate(attributes),
    }


def parse_date(value: object) -> date | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(float(value) / 1000, timezone.utc).date()
        except (ValueError, OSError, OverflowError):
            return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        pass
    try:
        numeric = float(text)
        return datetime.fromtimestamp(numeric / 1000, timezone.utc).date()
    except (ValueError, OSError, OverflowError):
        return None


def numeric_value(value: object) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def port_id_where_clause(port_id: object, field_metadata: dict) -> str:
    """Build an ArcGIS where clause using the live portid field type."""
    field_type = str(field_metadata.get("type") or "")
    if field_type in {
        "esriFieldTypeSmallInteger", "esriFieldTypeInteger", "esriFieldTypeOID",
        "esriFieldTypeSingle", "esriFieldTypeDouble",
    }:
        numeric_id = numeric_value(port_id)
        if numeric_id is None:
            raise ValueError(f"Numeric portid field received a non-numeric ID: {port_id!r}")
        if field_type in {"esriFieldTypeSmallInteger", "esriFieldTypeInteger", "esriFieldTypeOID"}:
            if not numeric_id.is_integer():
                raise ValueError(f"Integer portid field received a fractional ID: {port_id!r}")
            literal = str(int(numeric_id))
        else:
            literal = format(numeric_id, ".15g")
        return f"portid = {literal}"

    # String, GUID and other non-numeric identifiers are quoted and escaped.
    safe_id = str(port_id).replace("'", "''")
    return f"portid = '{safe_id}'"


def compact_daily_row(attributes: dict, available_fields: set[str]) -> dict:
    keys = [key for key in DAILY_EXPECTED_FIELDS if key in available_fields]
    return {key: attributes.get(key) for key in keys}


def field_quality(rows: list[dict], fields: list[str]) -> dict:
    output = {}
    for field in fields:
        values = [row.get(field) for row in rows]
        numeric = [numeric_value(value) for value in values]
        usable = [value for value in numeric if value is not None]
        output[field] = {
            "rows": len(values),
            "missing_or_non_numeric": len(values) - len(usable),
            "zero_values": sum(1 for value in usable if value == 0),
            "negative_values": sum(1 for value in usable if value < 0),
            "minimum": min(usable) if usable else None,
            "maximum": max(usable) if usable else None,
        }
    return output


def summarize_daily_rows(
    rows: list[dict],
    available_fields: set[str],
    candidate: dict,
    count_value: int | None,
    sample_direction: str,
) -> dict:
    dated_rows = []
    for row in rows:
        parsed = parse_date(row.get("date"))
        dated_rows.append((parsed, row))
    dates = [item[0] for item in dated_rows if item[0] is not None]
    sorted_dates = sorted(set(dates))
    date_duplicates = len(dates) - len(set(dates))
    gaps = []
    for previous, following in zip(sorted_dates, sorted_dates[1:]):
        gap = (following - previous).days
        if gap > 1:
            gaps.append({
                "from": previous.isoformat(),
                "to": following.isoformat(),
                "missing_calendar_days_between": gap - 1,
            })

    latest_date = max(dates) if dates else None
    earliest_date = min(dates) if dates else None
    lag_days = (datetime.now(timezone.utc).date() - latest_date).days if latest_date else None

    component_fields = [field for field in CALL_FIELDS + VOLUME_FIELDS if field in available_fields]

    date_parts_mismatches = []
    identity_mismatches = []
    reconciliation = []
    relationships = [
        ("portcalls_cargo", ["portcalls_container", "portcalls_dry_bulk", "portcalls_general_cargo", "portcalls_roro"]),
        ("portcalls", ["portcalls_cargo", "portcalls_tanker"]),
        ("import_cargo", ["import_container", "import_dry_bulk", "import_general_cargo", "import_roro"]),
        ("import", ["import_cargo", "import_tanker"]),
        ("export_cargo", ["export_container", "export_dry_bulk", "export_general_cargo", "export_roro"]),
        ("export", ["export_cargo", "export_tanker"]),
    ]
    for parsed_date, row in dated_rows:
        if parsed_date is not None:
            expected_parts = (parsed_date.year, parsed_date.month, parsed_date.day)
            actual_parts = (row.get("year"), row.get("month"), row.get("day"))
            try:
                actual_parts = tuple(int(value) for value in actual_parts)
            except (TypeError, ValueError):
                actual_parts = None
            if actual_parts != expected_parts:
                date_parts_mismatches.append({
                    "date": parsed_date.isoformat(),
                    "actual_year_month_day": actual_parts,
                    "expected_year_month_day": expected_parts,
                })
        mismatched_identity_fields = [
            field for field in ("portid", "portname", "country", "ISO3")
            if row.get(field) != candidate.get(field)
        ]
        if mismatched_identity_fields:
            identity_mismatches.append({
                "date": parsed_date.isoformat() if parsed_date else None,
                "fields": mismatched_identity_fields,
            })
        for total_field, component_names in relationships:
            values = [numeric_value(row.get(field)) for field in component_names]
            total = numeric_value(row.get(total_field))
            if total is None or any(value is None for value in values):
                continue
            component_sum = sum(value for value in values if value is not None)
            residual = total - component_sum
            if residual != 0:
                reconciliation.append({
                    "date": parsed_date.isoformat() if parsed_date else None,
                    "total_field": total_field,
                    "component_fields": component_names,
                    "total_value": total,
                    "component_sum": component_sum,
                    "residual": residual,
                })

    output = {
        "port_candidate": candidate,
        "total_daily_rows_for_port": count_value,
        "sample_direction": sample_direction,
        "sample_rows_returned": len(rows),
        "sample_dates_parsed": sum(1 for value in dates),
        "sample_duplicate_dates": date_duplicates,
        "date_parts_mismatches": date_parts_mismatches,
        "row_identity_mismatches": identity_mismatches,
        "additive_reconciliation_residuals": reconciliation,
        "additive_reconciliation_nonzero_count": len(reconciliation),
        "additive_reconciliation_over_one_unit_count": sum(
            1 for item in reconciliation if abs(item["residual"]) > 1
        ),
        "sample_dates": [value.isoformat() for value in sorted_dates],
        "sample_gaps": gaps,
        "sample_earliest_date": earliest_date.isoformat() if earliest_date else None,
        "sample_latest_date": latest_date.isoformat() if latest_date else None,
        "latest_sample_age_days_at_retrieval": lag_days,
        "sample_metric_field_quality": field_quality(rows, component_fields),
        "sample_rows": [
            compact_daily_row(row, available_fields)
            for _, row in sorted(dated_rows, key=lambda item: item[0] or date.min, reverse=True)
        ],
    }
    if latest_date and earliest_date and count_value is not None:
        output["date_span_days_in_sample"] = (latest_date - earliest_date).days
    return output


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a bounded, read-only IMF PortWatch Stage C feasibility sample."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_ROOT,
        help="Base output directory; a timestamped run folder is created inside it.",
    )
    args = parser.parse_args()

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    output_dir = make_output_dir(args.output_dir, run_id)

    summary = {
        "source": "IMF PortWatch",
        "run_id": run_id,
        "started_at_utc": started.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "request_policy": {
            "max_requests": MAX_REQUESTS,
            "timeout_seconds": TIMEOUT_SECONDS,
            "max_response_bytes": MAX_RESPONSE_BYTES,
            "automatic_retries": False,
            "requests_sequential": True,
            "port_reference_candidate_limit": MAX_REFERENCE_ROWS,
            "max_daily_port_candidates": MAX_DAILY_CANDIDATES,
            "latest_rows_per_candidate": LATEST_ROWS_PER_PORT,
            "bulk_download": False,
            "database_changes": False,
        },
        "endpoints": {
            "port_reference_layer": PORT_REFERENCE,
            "daily_port_activity_table": DAILY_ACTIVITY,
        },
        "port_reference_metadata": {},
        "daily_table_metadata": {},
        "candidate_reference_rows": [],
        "candidate_identity_assessment": {},
        "daily_activity_by_candidate": [],
        "request_log": REQUEST_LOG,
        "errors": ERRORS,
        "limitations": [
            "This is a bounded sample, not a bulk download or complete extraction of the daily PortWatch series.",
            "PortWatch activity and trade volumes are estimates derived from satellite/AIS vessel information; they are not individual vessel tracks, manifests, shipment records or confirmed cargo declarations.",
            "An Ennore-named record is not automatically treated as Kamarajar Port. Chennai Port, Kamarajar Port and Ennore-area facilities must remain distinct unless identifiers and location evidence support a precise mapping.",
            "The latest date in a sample is an observation date. The ArcGIS layer edit timestamp is a data-service edit time; these two timestamps are not interchangeable.",
            "Zero values and null/missing values are reported separately. A zero estimate is not automatically proof of no physical activity.",
            "The IMF terms prohibit bulk automated downloads without explicit permission. This probe is deliberately limited to a small number of records; systematic harvesting, persistent production storage, public display and commercial reuse require a separate terms review/permission assessment.",
            "Daily data may be revised as AIS inputs, vessel coverage, port boundaries or methodology change. A sample does not establish revision history or long-term accuracy.",
        ],
        "completion": {},
    }

    print("SupplySentry2 | IMF PortWatch Stage C bounded feasibility probe")
    print(f"Run ID: {run_id}")
    print(f"Started UTC: {summary['started_at_utc']}")
    print("Scope: Indian Chennai / Kamarajar / Ennore-name candidates only")
    print("Requests: sequential, no retries, no API key, no bulk extraction")
    print(f"Safety cap: {MAX_REQUESTS} requests, {LATEST_ROWS_PER_PORT} latest rows per selected candidate")
    print(f"Output: {output_dir}")

    print("\n[1/3] Port-reference layer metadata")
    ref_meta = api_get("PortWatch port-reference metadata", PORT_REFERENCE, {"f": "json"})
    summary["port_reference_metadata"] = metadata_summary(ref_meta)
    if not ref_meta:
        ERRORS.append("Port-reference layer metadata could not be retrieved.")
    else:
        ref_fields = field_map(ref_meta)
        missing_ref_fields = [field for field in ("portid", "portname", "ISO3") if field not in ref_fields]
        summary["port_reference_metadata"]["required_identity_fields_missing"] = missing_ref_fields
        if missing_ref_fields:
            ERRORS.append(f"Port-reference metadata is missing required identity fields: {missing_ref_fields}")

    candidates: list[dict] = []
    ref_query: dict | None = None
    if ref_meta and not STOP_REQUESTS and not missing_ref_fields:
        print("\n[2/3] Narrow Indian port-reference name query")
        available_ref_fields = set(field_map(ref_meta))
        out_fields = [field for field in REFERENCE_FIELDS if field in available_ref_fields]
        name_terms = ("Chennai", "Madras", "Kamarajar", "Ennore")
        searchable_name_fields = [
            field for field in ("portname", "fullname")
            if field in available_ref_fields
        ]
        if not searchable_name_fields:
            ERRORS.append("Port-reference metadata has no portname/fullname field for the bounded candidate search.")
            name_filter = None
        else:
            name_conditions = [
                f"{field} LIKE '%{term}%'"
                for field in searchable_name_fields
                for term in name_terms
            ]
            name_filter = "(" + " OR ".join(name_conditions) + ")"
        where = f"ISO3 = 'IND' AND {name_filter}" if name_filter else None
        if where:
            ref_query = api_get(
                "PortWatch India reference candidates: Chennai / Kamarajar / Ennore names",
                f"{PORT_REFERENCE}/query",
                {
                    "where": where,
                    "outFields": ",".join(out_fields),
                    "returnGeometry": "true",
                    "outSR": "4326",
                    "orderByFields": "portname ASC",
                    "resultRecordCount": MAX_REFERENCE_ROWS,
                    "f": "json",
                },
            )
        if ref_query:
            features = ref_query.get("features")
            if not isinstance(features, list):
                ERRORS.append("Port-reference query response did not contain a features array.")
            else:
                candidates = [candidate_summary(feature) for feature in features if isinstance(feature, dict)]
                summary["candidate_reference_rows"] = candidates
                summary["candidate_identity_assessment"] = {
                    "reference_rows_returned": len(candidates),
                    "exceeded_transfer_limit": bool(ref_query.get("exceededTransferLimit")),
                    "distinct_port_ids": len({str(row.get("portid")) for row in candidates if row.get("portid") not in (None, "")}),
                    "chennai_or_madras_candidates": [
                        row for row in candidates if "CHENNAI_OR_MADRAS" in row["candidate_labels"]
                    ],
                    "explicit_kamarajar_candidates": [
                        row for row in candidates if "KAMARAJAR_EXPLICIT_NAME" in row["candidate_labels"]
                    ],
                    "ennore_name_candidates_for_identity_review": [
                        row for row in candidates if "ENNORE_NAME_REQUIRES_IDENTITY_REVIEW" in row["candidate_labels"]
                    ],
                    "interpretation_rule": "The reference name, portid, LOCODE and point geometry must be reviewed together. An Ennore name match is not proof that the record is Kamarajar Port.",
                }
                if ref_query.get("exceededTransferLimit"):
                    ERRORS.append(
                        "The narrow port-reference query exceeded its transfer limit; candidate list is incomplete. "
                        "No automatic pagination or wider query will be attempted."
                    )

    daily_meta = None
    if ref_meta and not STOP_REQUESTS and candidates and not any("exceededTransferLimit" in error for error in ERRORS):
        print("\n[3/3] Daily port-activity table metadata and bounded port-day checks")
        daily_meta = api_get("PortWatch Daily_Ports_Data table metadata", DAILY_ACTIVITY, {"f": "json"})
        summary["daily_table_metadata"] = metadata_summary(daily_meta)
        daily_fields = set(field_map(daily_meta))
        missing_daily_fields = [
            field for field in ("date", "portid", "portname", "portcalls", "import", "export")
            if field not in daily_fields
        ]
        summary["daily_table_metadata"]["required_daily_fields_missing"] = missing_daily_fields
        if missing_daily_fields:
            ERRORS.append(f"Daily activity table is missing expected core fields: {missing_daily_fields}")

        if daily_meta and not STOP_REQUESTS and not missing_daily_fields:
            # Select up to three unique candidate IDs. Chennai and explicit
            # Kamarajar matches rank ahead of Ennore-only candidates.
            priority = {"CHENNAI_OR_MADRAS": 0, "KAMARAJAR_EXPLICIT_NAME": 1, "ENNORE_NAME_REQUIRES_IDENTITY_REVIEW": 2}
            candidates_sorted = sorted(
                candidates,
                key=lambda row: (
                    min((priority.get(label, 9) for label in row["candidate_labels"]), default=9),
                    str(row.get("portname") or ""),
                ),
            )
            selected = []
            seen_ids = set()
            for candidate in candidates_sorted:
                port_id = candidate.get("portid")
                if port_id in (None, "") or str(port_id) in seen_ids:
                    continue
                seen_ids.add(str(port_id))
                selected.append(candidate)
                if len(selected) >= MAX_DAILY_CANDIDATES:
                    break
            summary["candidate_identity_assessment"]["selected_daily_query_candidates"] = selected
            summary["candidate_identity_assessment"]["not_daily_queried_due_to_candidate_cap"] = [
                row for row in candidates_sorted
                if row.get("portid") not in (None, "") and str(row.get("portid")) not in seen_ids
            ]
            if not selected:
                ERRORS.append("Reference candidates were returned, but none had a usable PortWatch portid.")

            daily_rows_by_candidate = []
            for candidate in selected:
                if STOP_REQUESTS:
                    break
                port_id = candidate["portid"]
                port_id_field = field_map(daily_meta).get("portid", {})
                try:
                    where_port = port_id_where_clause(port_id, port_id_field)
                except ValueError as exc:
                    ERRORS.append(
                        f"Cannot safely query daily table for candidate {candidate.get('portname')}: {exc}"
                    )
                    continue

                count_payload = api_get(
                    f"Daily activity count — {candidate.get('portname')} ({candidate['portid']})",
                    f"{DAILY_ACTIVITY}/query",
                    {
                        "where": where_port,
                        "returnCountOnly": "true",
                        "f": "json",
                    },
                )
                total_count = count_payload.get("count") if count_payload else None

                oldest_payload = api_get(
                    f"Oldest daily activity row — {candidate.get('portname')} ({candidate['portid']})",
                    f"{DAILY_ACTIVITY}/query",
                    {
                        "where": where_port,
                        "outFields": ",".join(field for field in DAILY_EXPECTED_FIELDS if field in daily_fields),
                        "returnGeometry": "false",
                        "orderByFields": "date ASC",
                        "resultRecordCount": "1",
                        "f": "json",
                    },
                ) if not STOP_REQUESTS else None

                latest_payload = api_get(
                    f"Latest daily activity sample — {candidate.get('portname')} ({candidate['portid']})",
                    f"{DAILY_ACTIVITY}/query",
                    {
                        "where": where_port,
                        "outFields": ",".join(field for field in DAILY_EXPECTED_FIELDS if field in daily_fields),
                        "returnGeometry": "false",
                        "orderByFields": "date DESC",
                        "resultRecordCount": LATEST_ROWS_PER_PORT,
                        "f": "json",
                    },
                ) if not STOP_REQUESTS else None

                oldest_features = oldest_payload.get("features", []) if oldest_payload else []
                latest_features = latest_payload.get("features", []) if latest_payload else []
                oldest_rows = [
                    feature.get("attributes", {})
                    for feature in oldest_features
                    if isinstance(feature, dict) and isinstance(feature.get("attributes"), dict)
                ]
                latest_rows = [
                    feature.get("attributes", {})
                    for feature in latest_features
                    if isinstance(feature, dict) and isinstance(feature.get("attributes"), dict)
                ]
                oldest_summary = summarize_daily_rows(
                    oldest_rows, daily_fields, candidate, total_count, "oldest one row"
                )
                latest_summary = summarize_daily_rows(
                    latest_rows, daily_fields, candidate, total_count, "latest up to five rows"
                )
                daily_rows_by_candidate.append({
                    "candidate": candidate,
                    "total_daily_rows_for_port": total_count,
                    "oldest_record": oldest_summary.get("sample_rows", [None])[0] if oldest_summary.get("sample_rows") else None,
                    "oldest_record_date": oldest_summary.get("sample_earliest_date"),
                    "latest_sample": latest_summary,
                })
                print(
                    f"Port ID {candidate['portid']} ({candidate.get('portname')}): "
                    f"daily_rows={total_count} | oldest={oldest_summary.get('sample_earliest_date')} | "
                    f"latest={latest_summary.get('sample_latest_date')} | "
                    f"recent_sample_rows={latest_summary.get('sample_rows_returned')}"
                )
            summary["daily_activity_by_candidate"] = daily_rows_by_candidate

    summary["request_log"] = REQUEST_LOG
    summary["errors"] = ERRORS
    summary["completion"] = {
        "requests_made": len(REQUEST_LOG),
        "within_request_cap": len(REQUEST_LOG) <= MAX_REQUESTS,
        "port_reference_metadata_retrieved": bool(ref_meta),
        "reference_query_executed": ref_query is not None,
        "reference_candidate_count": len(candidates),
        "daily_table_metadata_retrieved": bool(daily_meta),
        "daily_candidate_results": len(summary["daily_activity_by_candidate"]),
        "errors_count": len(ERRORS),
        "stopped_after_access_or_rate_limit": STOP_REQUESTS,
    }

    summary_path = output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n===== FINAL SUMMARY =====")
    print(f"Requests made: {len(REQUEST_LOG)} / {MAX_REQUESTS}")
    print(f"Port-reference candidates: {len(candidates)}")
    for row in candidates:
        print(
            f"  {row.get('portname')} | portid={row.get('portid')} | LOCODE={row.get('LOCODE')} | "
            f"labels={','.join(row.get('candidate_labels', [])) or 'unclassified'}"
        )
    print(f"Daily candidate samples: {len(summary['daily_activity_by_candidate'])}")
    if ref_query is not None and not candidates:
        print("No matching Chennai/Kamarajar/Ennore-name candidates were returned; daily table was not queried.")
    missing_daily_summary = (summary.get("daily_table_metadata") or {}).get("required_daily_fields_missing") or []
    if missing_daily_summary:
        print(f"Daily-table core fields missing: {missing_daily_summary}")
    print(f"Errors recorded: {len(ERRORS)}")
    print(f"Summary: {summary_path}")
    print("No bulk data was downloaded. No database or production project files were changed.")
    print("Do not interpret aggregate activity estimates as vessel-level tracking or confirmed shipment records.")

    successful_preflight = bool(ref_meta) and ref_query is not None
    daily_stage_valid = (
        not candidates
        or (
            bool(daily_meta)
            and not (summary.get("daily_table_metadata") or {}).get("required_daily_fields_missing")
            and len(summary["daily_activity_by_candidate"]) > 0
        )
    )
    return 0 if not ERRORS and successful_preflight and daily_stage_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
