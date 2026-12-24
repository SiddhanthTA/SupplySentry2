#!/usr/bin/env python3
r"""Consolidated offline GDACS audit for saved Stage C pagination pages.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\validate_gdacs_saved_pages.py --run-dir .\data\source-experiments\stage-c\gdacs-pagination\run_20261224T125127Z

This script makes NO network requests. It audits the two saved GeoJSON
responses and the pagination summary, including IDs, schema presence, values,
timestamp parsing/window overlap, coordinate validity and pilot proximity.
It conditionally recommends event-detail/geometry retrieval only if at least
one returned event is within the configurable screening distance. This
distance is a prioritisation threshold, not a GDACS impact radius.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from typing import Any

PILOT_BBOX = {
    "min_lon": 79.0,
    "min_lat": 12.0,
    "max_lon": 82.0,
    "max_lat": 14.0,
}
PORTS = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.35),
}
EARTH_RADIUS_KM = 6371.0088
DISTANCE_BANDS_KM = (25, 50, 100, 250)
DETAIL_REVIEW_THRESHOLD_KM = 250
REQUIRED_PROPERTIES = (
    "eventid",
    "eventtype",
    "alertlevel",
    "fromdate",
    "todate",
    "datemodified",
)
DESCRIPTIVE_PROPERTIES = ("name", "country")
ALLOWED_EVENT_TYPES = {"EQ", "TC", "FL"}
ALLOWED_ALERT_LEVELS = {"GREEN", "ORANGE", "RED"}


def parse_iso(value: Any) -> tuple[datetime | None, str | None]:
    """Parse an ISO timestamp without assuming a timezone when it is absent."""
    if not isinstance(value, str) or not value.strip():
        return None, "MISSING_OR_NON_STRING"
    candidate = value.strip()
    try:
        parsed = datetime.fromisoformat(candidate.replace("Z", "+00:00"))
    except ValueError:
        return None, "INVALID_ISO_TIMESTAMP"
    return parsed, ("OFFSET_AWARE" if parsed.tzinfo is not None else "TIMEZONE_NAIVE")


def coordinate_pairs(node: Any):
    """Yield numeric GeoJSON [longitude, latitude] coordinate pairs."""
    if not isinstance(node, list):
        return
    if (
        len(node) >= 2
        and isinstance(node[0], (int, float))
        and isinstance(node[1], (int, float))
        and not isinstance(node[0], bool)
        and not isinstance(node[1], bool)
    ):
        yield float(node[0]), float(node[1])
        return
    for child in node:
        yield from coordinate_pairs(child)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def read_feature_collection(path: Path) -> tuple[list[dict], dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection":
        raise ValueError(f"{path.name} is not a GeoJSON FeatureCollection")
    features = payload.get("features")
    if not isinstance(features, list):
        raise ValueError(f"{path.name} has no features array")
    return features, payload


def event_geometry_info(feature: dict) -> dict:
    geometry = feature.get("geometry")
    if not isinstance(geometry, dict):
        return {
            "geometry_type": None,
            "coordinates": [],
            "coordinate_count": 0,
            "coordinate_values_valid": False,
            "coordinate_issue": "MISSING_GEOMETRY_OBJECT",
        }
    geometry_type = geometry.get("type")
    coordinates = list(coordinate_pairs(geometry.get("coordinates")))
    if not coordinates:
        return {
            "geometry_type": geometry_type,
            "coordinates": [],
            "coordinate_count": 0,
            "coordinate_values_valid": False,
            "coordinate_issue": "MISSING_OR_UNRECOGNIZED_COORDINATES",
        }

    invalid = []
    for lon, lat in coordinates:
        if not math.isfinite(lon) or not math.isfinite(lat):
            invalid.append("NON_FINITE")
        elif not (-180 <= lon <= 180 and -90 <= lat <= 90):
            invalid.append("OUT_OF_RANGE")
    return {
        "geometry_type": geometry_type,
        "coordinates": coordinates,
        "coordinate_count": len(coordinates),
        "coordinate_values_valid": not invalid,
        "coordinate_issue": ",".join(sorted(set(invalid))) if invalid else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run-dir",
        required=True,
        type=Path,
        help="Saved GDACS pagination run directory containing both raw pages and summary.json.",
    )
    args = parser.parse_args()
    run_dir = args.run_dir
    if not run_dir.is_dir():
        raise FileNotFoundError(f"Run directory does not exist: {run_dir}")

    page_inputs = (
        ("page_1_default", run_dir / "raw_response_page_1_default.json"),
        ("page_2_pagenumber_2", run_dir / "raw_response_page_2_pagenumber_2.json"),
    )
    summary_path = run_dir / "summary.json"
    if not summary_path.is_file():
        raise FileNotFoundError(f"Pagination summary is missing: {summary_path}")
    pagination = json.loads(summary_path.read_text(encoding="utf-8"))
    request_info = pagination.get("request", {}) if isinstance(pagination, dict) else {}
    window_start = date.fromisoformat(request_info["from_date"]) if request_info.get("from_date") else None
    window_end = date.fromisoformat(request_info["to_date"]) if request_info.get("to_date") else None
    page_size = int(request_info.get("pagesize", 100))

    rows: list[dict] = []
    page_summaries = []
    event_ids_by_page: dict[str, list[str]] = {}
    property_presence = Counter()
    event_type_counts = Counter()
    alert_counts = Counter()
    geometry_counts = Counter()
    timestamp_status_counts = Counter()
    timestamp_naive_fields = Counter()
    timestamp_parse_failures = Counter()
    missing_required = Counter()
    missing_descriptive = Counter()
    invalid_coordinates = Counter()
    invalid_event_types = []
    invalid_alert_levels = []
    date_anomalies = []
    window_non_overlap = []
    modification_after_window = []
    url_property_keys = Counter()
    feature_count_total = 0
    coordinate_features = 0
    bbox_matches = 0
    page_full_flags = []

    for page_label, path in page_inputs:
        if not path.is_file():
            raise FileNotFoundError(f"Expected saved response is missing: {path}")
        features, _ = read_feature_collection(path)
        feature_count_total += len(features)
        page_ids: list[str] = []
        page_missing_ids = 0
        page_geometry_count = Counter()
        page_bbox_matches = 0

        for index, feature in enumerate(features):
            if not isinstance(feature, dict):
                rows.append({
                    "page": page_label,
                    "feature_index": index,
                    "event_id": None,
                    "audit_flags": "FEATURE_NOT_OBJECT",
                })
                continue

            props = feature.get("properties")
            if not isinstance(props, dict):
                props = {}
            for key, value in props.items():
                if value not in (None, ""):
                    property_presence[key] += 1
                    if isinstance(value, str) and value.startswith(("http://", "https://")):
                        url_property_keys[key] += 1

            event_id_raw = props.get("eventid")
            event_id = str(event_id_raw).strip() if event_id_raw not in (None, "") else ""
            if event_id:
                page_ids.append(event_id)
            else:
                page_missing_ids += 1

            flags: list[str] = []
            for key in REQUIRED_PROPERTIES:
                if props.get(key) in (None, ""):
                    missing_required[key] += 1
                    flags.append(f"MISSING_{key.upper()}")
            for key in DESCRIPTIVE_PROPERTIES:
                if props.get(key) in (None, ""):
                    missing_descriptive[key] += 1

            event_type = str(props.get("eventtype") or "").strip().upper()
            alert_level = str(props.get("alertlevel") or "").strip().upper()
            if event_type:
                event_type_counts[event_type] += 1
                if event_type not in ALLOWED_EVENT_TYPES:
                    invalid_event_types.append({"event_id": event_id or None, "value": event_type})
                    flags.append("UNEXPECTED_EVENT_TYPE")
            if alert_level:
                alert_counts[alert_level] += 1
                if alert_level not in ALLOWED_ALERT_LEVELS:
                    invalid_alert_levels.append({"event_id": event_id or None, "value": alert_level})
                    flags.append("UNEXPECTED_ALERT_LEVEL")

            time_values = {}
            parsed_times = {}
            for field in ("fromdate", "todate", "datemodified"):
                parsed, status = parse_iso(props.get(field))
                timestamp_status_counts[f"{field}:{status}"] += 1
                if status == "TIMEZONE_NAIVE":
                    timestamp_naive_fields[field] += 1
                elif status in ("INVALID_ISO_TIMESTAMP", "MISSING_OR_NON_STRING"):
                    timestamp_parse_failures[field] += 1
                    if status == "INVALID_ISO_TIMESTAMP":
                        flags.append(f"INVALID_{field.upper()}")
                time_values[field] = props.get(field)
                parsed_times[field] = parsed

            start_dt = parsed_times.get("fromdate")
            end_dt = parsed_times.get("todate")
            modified_dt = parsed_times.get("datemodified")
            start_day = start_dt.date() if start_dt else None
            end_day = end_dt.date() if end_dt else None
            modified_day = modified_dt.date() if modified_dt else None

            if start_day and end_day and start_day > end_day:
                anomaly = {"event_id": event_id or None, "issue": "FROMDATE_AFTER_TODATE"}
                date_anomalies.append(anomaly)
                flags.append("FROMDATE_AFTER_TODATE")
            if start_day and end_day and window_start and window_end:
                overlaps_window = not (end_day < window_start or start_day > window_end)
                if not overlaps_window:
                    item = {
                        "event_id": event_id or None,
                        "fromdate": time_values["fromdate"],
                        "todate": time_values["todate"],
                        "query_from_date": window_start.isoformat(),
                        "query_to_date": window_end.isoformat(),
                    }
                    window_non_overlap.append(item)
                    flags.append("EVENT_WINDOW_NON_OVERLAP")
            if modified_day and window_end and modified_day > window_end:
                modification_after_window.append({
                    "event_id": event_id or None,
                    "datemodified": time_values["datemodified"],
                })

            geom = event_geometry_info(feature)
            geometry_type = geom["geometry_type"]
            if geometry_type:
                geometry_counts[str(geometry_type)] += 1
                page_geometry_count[str(geometry_type)] += 1
            if geom["coordinate_count"]:
                coordinate_features += 1
            else:
                flags.append("NO_COORDINATES")
            if not geom["coordinate_values_valid"]:
                invalid_coordinates[geom["coordinate_issue"] or "UNKNOWN"] += 1
                flags.append("INVALID_COORDINATES")

            in_bbox = any(
                PILOT_BBOX["min_lon"] <= lon <= PILOT_BBOX["max_lon"]
                and PILOT_BBOX["min_lat"] <= lat <= PILOT_BBOX["max_lat"]
                for lon, lat in geom["coordinates"]
            )
            if in_bbox:
                page_bbox_matches += 1
                bbox_matches += 1

            distances = {}
            if geom["coordinates"] and geom["coordinate_values_valid"]:
                for port_name, (port_lat, port_lon) in PORTS.items():
                    distances[port_name] = min(
                        haversine_km(port_lat, port_lon, lat, lon)
                        for lon, lat in geom["coordinates"]
                    )
            nearest_port = min(distances, key=distances.get) if distances else None
            nearest_distance = distances[nearest_port] if nearest_port else None

            rows.append({
                "page": page_label,
                "feature_index": index,
                "event_id": event_id or None,
                "event_type": event_type or None,
                "alert_level": alert_level or None,
                "country": props.get("country"),
                "event_name": props.get("name"),
                "fromdate": time_values.get("fromdate"),
                "todate": time_values.get("todate"),
                "datemodified": time_values.get("datemodified"),
                "fromdate_timezone_status": (
                    "OFFSET_AWARE" if start_dt is not None and start_dt.tzinfo is not None
                    else "TIMEZONE_NAIVE" if start_dt is not None
                    else "UNPARSED"
                ),
                "geometry_type": geometry_type,
                "coordinate_count": geom["coordinate_count"],
                "coordinates_valid": geom["coordinate_values_valid"],
                "pilot_bbox_coordinate_match": in_bbox,
                "min_distance_to_chennai_port_km": round(distances["Chennai Port"], 3) if "Chennai Port" in distances else None,
                "min_distance_to_kamarajar_port_km": round(distances["Kamarajar Port"], 3) if "Kamarajar Port" in distances else None,
                "nearest_port": nearest_port,
                "nearest_port_distance_km": round(nearest_distance, 3) if nearest_distance is not None else None,
                "audit_flags": ";".join(flags),
            })

        id_counts = Counter(page_ids)
        event_ids_by_page[page_label] = page_ids
        page_full = len(features) >= page_size
        page_full_flags.append(page_full)
        page_summaries.append({
            "page": page_label,
            "feature_count": len(features),
            "event_ids_present": len(page_ids),
            "missing_event_ids": page_missing_ids,
            "duplicate_event_ids_within_page": sum(count - 1 for count in id_counts.values() if count > 1),
            "geometry_type_counts": dict(page_geometry_count),
            "features_with_any_coordinate_vertex_in_pilot_bbox": page_bbox_matches,
            "reached_configured_page_size": page_full,
        })

    all_ids = [event_id for ids in event_ids_by_page.values() for event_id in ids]
    all_id_counts = Counter(all_ids)
    cross_page_overlap = sorted(
        set(event_ids_by_page.get("page_1_default", []))
        .intersection(event_ids_by_page.get("page_2_pagenumber_2", []))
    )
    duplicate_across_combined = sum(count - 1 for count in all_id_counts.values() if count > 1)

    valid_distance_rows = [row for row in rows if row.get("nearest_port_distance_km") is not None]
    threshold_counts = {
        f"{threshold}_km": sum(row["nearest_port_distance_km"] <= threshold for row in valid_distance_rows)
        for threshold in DISTANCE_BANDS_KM
    }
    nearest_events = sorted(valid_distance_rows, key=lambda row: row["nearest_port_distance_km"])
    candidate_events = [
        row for row in valid_distance_rows
        if row["nearest_port_distance_km"] <= DETAIL_REVIEW_THRESHOLD_KM or row["pilot_bbox_coordinate_match"]
    ]

    if candidate_events:
        detail_status = "CANDIDATES_IDENTIFIED_REVIEW_UP_TO_THREE"
        detail_candidates = candidate_events[:3]
    else:
        detail_status = "SKIPPED_NO_RETURNED_EVENT_WITHIN_SCREENING_THRESHOLD"
        detail_candidates = []

    csv_path = run_dir / "gdacs_final_validation_events.csv"
    fieldnames = [
        "page", "feature_index", "event_id", "event_type", "alert_level",
        "country", "event_name", "fromdate", "todate", "datemodified",
        "fromdate_timezone_status", "geometry_type", "coordinate_count",
        "coordinates_valid", "pilot_bbox_coordinate_match",
        "min_distance_to_chennai_port_km", "min_distance_to_kamarajar_port_km",
        "nearest_port", "nearest_port_distance_km", "audit_flags",
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "analysis": "consolidated_offline_GDACS_saved_page_audit",
        "run_directory": str(run_dir),
        "network_requests_made": 0,
        "query_window": {
            "from_date": window_start.isoformat() if window_start else None,
            "to_date": window_end.isoformat() if window_end else None,
            "date_semantics": "Calendar-date comparison only; timestamp timezone is recorded separately and is not inferred.",
        },
        "input_pages": page_summaries,
        "record_totals": {
            "features": feature_count_total,
            "records_with_event_id": len(all_ids),
            "unique_event_ids_across_pages": len(all_id_counts),
            "duplicate_event_ids_within_or_across_pages": duplicate_across_combined,
            "event_ids_overlapping_between_pages": len(cross_page_overlap),
            "overlapping_event_ids": cross_page_overlap,
            "pages_reaching_configured_page_size": sum(page_full_flags),
            "full_query_completeness_proven": False,
        },
        "property_presence_nonempty_counts": dict(sorted(property_presence.items())),
        "url_property_presence_counts": dict(sorted(url_property_keys.items())),
        "required_property_missing_counts": dict(missing_required),
        "descriptive_property_missing_counts": dict(missing_descriptive),
        "event_type_counts": dict(event_type_counts),
        "unexpected_event_type_values": invalid_event_types,
        "alert_level_counts": dict(alert_counts),
        "unexpected_alert_level_values": invalid_alert_levels,
        "timestamp_status_counts": dict(timestamp_status_counts),
        "timezone_naive_timestamp_counts": dict(timestamp_naive_fields),
        "timestamp_parse_failure_counts": dict(timestamp_parse_failures),
        "timestamp_interpretation": (
            "Naive timestamps are preserved as timezone-naive. No UTC offset is assigned by this audit. "
            "Use the provider's timestamp semantics before converting or comparing instants."
        ),
        "event_start_after_event_end_anomalies": date_anomalies,
        "events_not_overlapping_requested_calendar_window": window_non_overlap,
        "events_modified_after_query_end_date": modification_after_window,
        "geometry_type_counts": dict(geometry_counts),
        "features_with_coordinate_data": coordinate_features,
        "invalid_coordinate_counts": dict(invalid_coordinates),
        "pilot_bbox": PILOT_BBOX,
        "features_with_any_coordinate_vertex_in_pilot_bbox": bbox_matches,
        "distance_method": (
            "Haversine distance from each port reference coordinate to the nearest returned GeoJSON coordinate vertex. "
            "This is not a hazard footprint, impact radius, or route-exposure calculation."
        ),
        "features_within_distance_thresholds_of_either_port": threshold_counts,
        "nearest_five_events_to_either_port": [
            {
                "event_id": row.get("event_id"),
                "event_type": row.get("event_type"),
                "alert_level": row.get("alert_level"),
                "country": row.get("country"),
                "event_name": row.get("event_name"),
                "nearest_port": row.get("nearest_port"),
                "distance_km": row.get("nearest_port_distance_km"),
            }
            for row in nearest_events[:5]
        ],
        "event_detail_geometry_follow_up": {
            "status": detail_status,
            "screening_threshold_km": DETAIL_REVIEW_THRESHOLD_KM,
            "selected_events": [
                {
                    "event_id": row.get("event_id"),
                    "event_type": row.get("event_type"),
                    "alert_level": row.get("alert_level"),
                    "nearest_port": row.get("nearest_port"),
                    "distance_km": row.get("nearest_port_distance_km"),
                }
                for row in detail_candidates
            ],
            "request_count": 0,
            "reason": (
                "No returned event met the pilot proximity screening threshold; detail and polygon retrieval "
                "would not add a useful pilot-specific test to this sample."
                if not detail_candidates
                else "At most three candidate events were identified for a separate, explicit bounded detail check."
            ),
        },
        "snapshot_update_check": {
            "status": "NOT_RUN",
            "reason": "No specific update-semantics question remains for the geographically remote sample; no additional API request was made.",
        },
        "rights_review": {
            "status": "CONDITIONAL_MANUAL_REVIEW_REQUIRED",
            "attribution_requested_by_quick_start": "Global Disaster Awareness and Coordination System, GDACS",
            "note": (
                "The reviewed quick-start requests source acknowledgement and links to the disclaimer. "
                "The disclaimer addresses model uncertainty, verification and timeliness, but this offline audit "
                "does not establish every condition for automated retrieval, raw retention, derived analysis, dashboard "
                "display or redistribution. Confirm the intended use before integration."
            ),
        },
        "outputs": {
            "summary_json": str(run_dir / "gdacs_final_validation_summary.json"),
            "event_csv": str(csv_path),
        },
        "limitations": [
            "Only the two saved pages are audited; omitted pages are not retrieved.",
            "Both pages reaching the configured page size means query completeness remains unproven.",
            "The audit does not infer UTC for timestamps that have no explicit timezone offset.",
            "The 250 km threshold is a project screening choice, not a provider-defined impact radius.",
            "All returned geometries in this sample are point geometries; point-to-port distance is not an impact calculation.",
            "GDACS automatic alerts and impact estimates require confirmation against authoritative sources.",
            "This audit does not establish actual port, road, airport, route or shipment disruption.",
        ],
    }

    output_summary = run_dir / "gdacs_final_validation_summary.json"
    output_summary.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("SupplySentry2 | Consolidated offline GDACS saved-page audit")
    print(f"Input run: {run_dir}")
    print("Network requests: 0")
    print(f"Features audited: {feature_count_total} | unique event IDs: {len(all_id_counts)}")
    print(f"Duplicate IDs within/across pages: {duplicate_across_combined} | page overlap: {len(cross_page_overlap)}")
    print(f"Missing required property counts: {dict(missing_required)}")
    print(f"Event types: {dict(event_type_counts)} | alert levels: {dict(alert_counts)}")
    print(f"Geometry types: {dict(geometry_counts)} | invalid coordinate groups: {dict(invalid_coordinates)}")
    print(f"Timezone-naive timestamp counts: {dict(timestamp_naive_fields)}")
    print(f"Time ordering anomalies: {len(date_anomalies)} | outside query-window overlap: {len(window_non_overlap)}")
    print(f"Pilot bbox matches: {bbox_matches} | distance bands: {threshold_counts}")
    print(f"Event-detail/geometry follow-up: {detail_status} | requests made: 0")
    print(f"Snapshot update check: {summary['snapshot_update_check']['status']}")
    print(f"Rights status: {summary['rights_review']['status']}")
    print(f"Summary: {output_summary}")
    print(f"CSV: {csv_path}")
    print("No API requests, database changes or production project changes were made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
