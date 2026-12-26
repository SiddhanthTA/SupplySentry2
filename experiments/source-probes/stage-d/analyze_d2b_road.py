#!/usr/bin/env python3
"""Offline D2-B analysis of existing road-source evidence and Reclaim follow-up."""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.0.0"
STAGE_C = Path("data/source-experiments/stage-c")
STAGE_D = Path("data/source-experiments/stage-d/d2-b-road")
PORTS = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.3500000),
}
OSM_TAGS = (
    "name", "ref", "surface", "smoothness", "maxspeed", "lanes", "oneway",
    "access", "motor_vehicle", "motorcar", "hgv", "bridge", "tunnel", "junction",
)
MAPPLS_STAGE_C_NOTE = {
    "evidence_basis": "User-provided Stage C terminal output from 2026-12-26; not re-fetched or independently replayed by this analyzer.",
    "requests_http_200": "5/5",
    "coverage_catalogue": "traffic.speeds status=estimated; updatedAt/bounds absent in the captured response.",
    "flow": {
        "Chennai Port": {"valid_speed_location_samples": 25, "provider_status": "estimated", "road_segment_ids": 0, "item_timestamps": 0},
        "Kamarajar Port": {"valid_speed_location_samples": 25, "provider_status": "estimated", "road_segment_ids": 0, "item_timestamps": 0},
    },
    "incidents": {
        "provider_status": "unavailable", "reason": "no_data", "items": 0,
        "interpretation": "NO_INCIDENT_FEED; not evidence of zero real-world incidents.",
    },
    "headers": "Cache-Control absent on both flow and incident responses; no response or derived records were saved.",
    "overall_status": "NO_MEASURED_TRAFFIC_IN_TESTED_PORT_AREAS",
    "decision_boundary": "Retain as a conditional evidence note for D2/D3; no repeat request is planned because this result lacks measured segment-level traffic and the missing retention header is a material constraint.",
}


def latest_run(root: Path, filename: str = "summary.json") -> Path | None:
    if not root.is_dir():
        return None
    matches = sorted(root.glob(f"run_*/{filename}"), key=lambda path: path.parent.name)
    return matches[-1] if matches else None


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def as_number(value):
    if value is None or value == "" or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def as_bool(value) -> bool:
    return value is True or str(value).strip().lower() in {"1", "true", "yes"}


def median(values: list[float]) -> float | None:
    return round(statistics.median(values), 4) if values else None


def summarize_osm(summary: dict, road_rows: list[dict], asset_rows: list[dict]) -> dict:
    scan = summary.get("pbf_scan") or {}
    pilot = scan.get("pilot") or {}
    seen_ids = [str(row.get("osm_id", "")).strip() for row in road_rows if str(row.get("osm_id", "")).strip()]
    tag_coverage = {}
    for tag in OSM_TAGS:
        tag_coverage[tag] = {
            "nonempty_count": sum(1 for row in road_rows if row.get(tag) not in (None, "")),
            "missing_count": sum(1 for row in road_rows if row.get(tag) in (None, "")),
        }
    vehicle_candidates = [row for row in road_rows if as_bool(row.get("vehicle_road_candidate"))]
    hgv_values = {}
    for row in road_rows:
        value = (row.get("hgv") or "").strip()
        if value:
            hgv_values[value] = hgv_values.get(value, 0) + 1
    distances = {}
    for port, field in (
        ("Chennai Port", "nearest_chennai_port_vertex_km"),
        ("Kamarajar Port", "nearest_kamarajar_port_vertex_km"),
    ):
        values = [value for row in road_rows if (value := as_number(row.get(field))) is not None]
        distances[port] = {
            "road_way_rows_with_distance": len(values),
            "nearest_recorded_way_vertex_km": min(values) if values else None,
            "median_nearest_way_vertex_km": median(values),
            "ways_with_vertex_within_1km": sum(value <= 1 for value in values),
            "ways_with_vertex_within_5km": sum(value <= 5 for value in values),
            "ways_with_vertex_within_25km": sum(value <= 25 for value in values),
        }
    asset_candidates = sum(1 for row in asset_rows if as_bool(row.get("asset_tag_candidate")))
    target_name_matches = sum(1 for row in asset_rows if as_bool(row.get("target_name_match")))
    return {
        "status": "ANALYZED" if road_rows else "NO_ROAD_ROWS",
        "run_id": summary.get("run_id"),
        "provider_page_metadata": summary.get("provider_page_metadata"),
        "provider_file_metadata": summary.get("provider_file_metadata"),
        "object_counts": scan.get("object_counts"),
        "pilot_summary_from_stage_c": pilot,
        "road_csv_row_count": len(road_rows),
        "unique_osm_way_ids": len(set(seen_ids)),
        "duplicate_osm_way_id_count": len(seen_ids) - len(set(seen_ids)),
        "vehicle_road_candidate_csv_rows": len(vehicle_candidates),
        "road_class_counts": pilot.get("road_way_counts_by_highway_class", {}),
        "road_tag_coverage": tag_coverage,
        "hgv_tag_value_counts": hgv_values,
        "asset_csv_row_count": len(asset_rows),
        "asset_tag_candidate_count": asset_candidates,
        "target_name_match_count_in_asset_csv": target_name_matches,
        "port_vertex_distance_screen": distances,
        "limitations": [
            "Road proximity is measured to a recorded way vertex; it does not prove gate access, legal access, or freight use.",
            "OSM way membership counts are not a complete routable graph and do not establish grade-separated junction connectivity.",
            "An absent hgv/access tag is unknown, not permission for heavy vehicles.",
            "The PBF is a current map snapshot, not a traffic observation or historical time series.",
        ],
    }, tag_coverage


def summarize_reclaim_stage_c(summary: dict, speed_rows: list[dict]) -> tuple[dict, list[dict], list[dict]]:
    per_port = []
    ids = []
    metric_names = ("speed_kmph_now", "speed_kmph_typical", "free_flow_kmph", "congestion", "buses_last_hour", "length_m", "typical_profile_non_null_hours")
    speed_values: dict[str, list[float]] = {key: [] for key in metric_names}
    port_metric_values: dict[str, dict[str, list[float]]] = {port: {key: [] for key in metric_names} for port in PORTS}
    distance_values: dict[str, list[float]] = {port: [] for port in PORTS}
    port_counts = {port: 0 for port in PORTS}
    id_memberships: dict[str, set[str]] = {}
    for row in speed_rows:
        rid = (row.get("road_id") or "").strip()
        if rid:
            ids.append(rid)
        for field in speed_values:
            value = as_number(row.get(field))
            if value is not None:
                speed_values[field].append(value)
        membership = (row.get("matched_query_ports") or row.get("query_port") or "").split(";")
        membership = [value.strip() for value in membership if value.strip()]
        if rid:
            id_memberships[rid] = set(membership)
        for port in PORTS:
            if port in membership:
                port_counts[port] += 1
                distance = as_number(row.get("distance_to_port_reference_m"))
                if distance is not None:
                    distance_values[port].append(distance)
                for field in metric_names:
                    value = as_number(row.get(field))
                    if value is not None:
                        port_metric_values[port][field].append(value)
    speed_queries = summary.get("speed_queries") or {}
    for port in PORTS:
        item = speed_queries.get(port) or {}
        per_port.append({
            "port": port,
            "stage_c_feature_count": item.get("feature_count"),
            "stage_c_valid_feature_count": item.get("valid_feature_count"),
            "stage_c_record_cap_reached": item.get("record_cap_reached"),
            "stage_c_query_completeness_known": item.get("query_completeness_known"),
            "stage_c_distance_to_reference_median": median(distance_values[port]),
            "stage_c_csv_rows": port_counts[port],
            "metrics": {field: {"non_null_count": len(values), "median": median(values)} for field, values in port_metric_values[port].items()},
            "freshness": item.get("freshness"),
            "query_parameters": item.get("query_parameters"),
        })
    overlap = sum(1 for ports in id_memberships.values() if {"Chennai Port", "Kamarajar Port"}.issubset(ports))
    metrics = [{"metric": key, "non_null_count": len(values), "median": median(values), "minimum": min(values) if values else None, "maximum": max(values) if values else None} for key, values in speed_values.items()]
    alerts = []
    for group_name in ("active_alert_queries", "alert_history_queries"):
        group = summary.get(group_name) or {}
        for port in PORTS:
            value = group.get(port) or {}
            alerts.append({
                "query_group": group_name, "port": port,
                "status": value.get("status"),
                "feature_count": value.get("feature_count"),
                "page_incomplete": value.get("page_incomplete"),
                "next_offset_present": value.get("next_offset_present"),
                "raw_alert_content_saved": False,
                "alert_ids_saved": False,
                "source_post_urls_saved": False,
            })
    return ({
        "status": "ANALYZED" if speed_rows else "NO_SPEED_CSV_ROWS",
        "run_id": summary.get("run_id"),
        "request_count": summary.get("request_count"),
        "technical_status": summary.get("technical_status"),
        "coverage_status": summary.get("coverage_status"),
        "overall_status": summary.get("overall_status"),
        "city_catalogue_status": (summary.get("city_catalogue") or {}).get("status"),
        "city_catalogue_bbox": (summary.get("city_catalogue") or {}).get("bbox"),
        "city_catalogue_warnings": (summary.get("city_catalogue") or {}).get("warnings", []),
        "city_summary_status": (summary.get("city_summary") or {}).get("status"),
        "speed_csv_rows": len(speed_rows),
        "unique_road_id_count": len(set(ids)),
        "duplicate_road_id_count_in_csv": len(ids) - len(set(ids)),
        "port_membership_rows": port_counts,
        "road_ids_matching_both_port_query_circles": overlap,
        "per_port": per_port,
        "interpretation": "MTC bus-speed observations include stop/signal time and are not freight-truck speed or truck travel-time measurements.",
        "geographic_caveat": "The Stage C Chennai catalogue bbox ends at the Kamarajar reference longitude; its 5 km query circle extends beyond that advertised bbox. Do not interpret the circle as complete geographic coverage.",
        "alert_summary": "Counts/status only; this analyzer does not retain police-alert text, IDs or source-post URLs.",
    }, metrics, alerts)


def haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlon, dlat = lon2 - lon1, lat2 - lat1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6_371_008.8 * 2 * math.asin(min(1.0, math.sqrt(h)))


def point_segment_distance_m(point, start, end) -> float:
    # Local equirectangular projection is adequate for short road segments around Chennai.
    lat0 = math.radians(point[1])
    scale_x = 6_371_008.8 * math.cos(lat0)
    scale_y = 6_371_008.8
    p = (math.radians(point[0]) * scale_x, math.radians(point[1]) * scale_y)
    a = (math.radians(start[0]) * scale_x, math.radians(start[1]) * scale_y)
    b = (math.radians(end[0]) * scale_x, math.radians(end[1]) * scale_y)
    dx, dy = b[0] - a[0], b[1] - a[1]
    denominator = dx * dx + dy * dy
    t = 0.0 if denominator == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / denominator))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def min_geometry_distance_m(geometry: dict, point: tuple[float, float]) -> float | None:
    if not isinstance(geometry, dict) or geometry.get("type") != "LineString":
        return None
    coords = geometry.get("coordinates")
    if not isinstance(coords, list) or len(coords) < 2:
        return None
    valid = []
    for pair in coords:
        if not isinstance(pair, list) or len(pair) < 2:
            return None
        lon, lat = as_number(pair[0]), as_number(pair[1])
        if lon is None or lat is None or not (-180 <= lon <= 180 and -90 <= lat <= 90):
            return None
        valid.append((lon, lat))
    return min(point_segment_distance_m(point, a, b) for a, b in zip(valid, valid[1:]))


def summarize_followup(summary: dict, chennai_payload: dict | None, kamarajar_payload: dict | None) -> tuple[dict, list[dict]]:
    records = []
    per_port = []
    for port, payload in (("Chennai Port", chennai_payload), ("Kamarajar Port", kamarajar_payload)):
        features = payload.get("features", []) if isinstance(payload, dict) else []
        point = (PORTS[port][1], PORTS[port][0])
        distances, speeds, counts = [], [], []
        invalid = 0
        ids = []
        for feature in features:
            props = feature.get("properties", {}) if isinstance(feature, dict) else {}
            geometry = feature.get("geometry") if isinstance(feature, dict) else None
            distance = min_geometry_distance_m(geometry, point)
            if distance is None:
                invalid += 1
            else:
                distances.append(distance)
            for field, out in (("speed_kmph_now", speeds), ("buses_last_hour", counts)):
                value = as_number(props.get(field)) if isinstance(props, dict) else None
                if value is not None:
                    out.append(value)
            road_id = props.get("id") if isinstance(props, dict) else None
            if isinstance(road_id, str) and road_id:
                ids.append(road_id)
        result = (summary.get("results") or {}).get(port, {})
        per_port.append({
            "port": port, "provider_status": result.get("status"),
            "feature_count": len(features), "unique_road_ids": len(set(ids)),
            "invalid_or_missing_linestring_count": invalid,
            "median_distance_to_project_reference_m": median(distances),
            "nearest_line_distance_to_project_reference_m": min(distances) if distances else None,
            "features_with_line_within_1km": sum(value <= 1000 for value in distances),
            "features_with_line_within_5km": sum(value <= 5000 for value in distances),
            "median_current_bus_speed_kmph": median(speeds),
            "median_buses_last_hour": median(counts),
            "record_limit_reached": result.get("record_limit_reached"),
            "freshness": result.get("freshness"),
        })
        records.append({"port": port, "feature_count": len(features), "invalid_geometry_count": invalid})
    return ({
        "status": "ANALYZED" if summary else "MISSING_FOLLOWUP_SUMMARY",
        "run_id_utc": summary.get("run_id_utc"),
        "overall_status": summary.get("overall_status"),
        "request_count": summary.get("request_count"),
        "database_connections": summary.get("database_connections"),
        "raw_bus_speed_data_saved": summary.get("raw_bus_speed_data_saved"),
        "police_alert_endpoints_requested": summary.get("police_alert_endpoints_requested"),
        "per_port": per_port,
        "limit_semantics": "5,000 is the documented API default used for this query, not a known hard maximum; a hit at 5,000 leaves completeness unresolved.",
    }, records)


def write_csv(path: Path, rows: list[dict]) -> None:
    fields = sorted({key for row in rows for key in row}) if rows else ["status"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value for key, value in row.items()})


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show-plan", action="store_true")
    parser.add_argument("--osm-summary", type=Path)
    parser.add_argument("--osm-roads", type=Path)
    parser.add_argument("--osm-assets", type=Path)
    parser.add_argument("--reclaim-summary", type=Path)
    parser.add_argument("--reclaim-speeds", type=Path)
    parser.add_argument("--reclaim-followup-summary", type=Path)
    parser.add_argument("--chennai-followup-geojson", type=Path)
    parser.add_argument("--kamarajar-followup-geojson", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(argv)
    cwd = Path.cwd()
    osm_summary = args.osm_summary or latest_run(cwd / STAGE_C / "geofabrik-osm")
    reclaim_summary = args.reclaim_summary or latest_run(cwd / STAGE_C / "reclaim-city-traffic")
    follow_summary = args.reclaim_followup_summary or latest_run(cwd / STAGE_D / "reclaim-followup")
    osm_roads = args.osm_roads or (osm_summary.parent / "pilot_road_features.csv" if osm_summary else None)
    osm_assets = args.osm_assets or (osm_summary.parent / "pilot_asset_features.csv" if osm_summary else None)
    reclaim_speeds = args.reclaim_speeds or (reclaim_summary.parent / "bus_speeds.csv" if reclaim_summary else None)
    chennai_json = args.chennai_followup_geojson or (follow_summary.parent / "chennai_mtc_bus_speeds.geojson" if follow_summary else None)
    kamarajar_json = args.kamarajar_followup_geojson or (follow_summary.parent / "kamarajar_mtc_bus_speeds.geojson" if follow_summary else None)
    required = {
        "osm": [osm_summary, osm_roads, osm_assets],
        "reclaim_stage_c": [reclaim_summary, reclaim_speeds],
    }
    missing = []
    for group, paths in required.items():
        if any(path is None or not path.is_file() for path in paths):
            missing.append(f"{group}: expected {len(paths)} local files; one or more are missing")
    followup_present = all(path is not None and path.is_file() for path in (follow_summary, chennai_json, kamarajar_json))
    followup_partial = any(path is not None and path.is_file() for path in (follow_summary, chennai_json, kamarajar_json)) and not followup_present
    plan = {
        "script_version": VERSION, "mode": "OFFLINE_ONLY",
        "network_requests": 0, "database_connections": 0,
        "required_inputs": {key: [str(path) if path else None for path in values] for key, values in required.items()},
        "optional_followup_inputs": [str(path) if path else None for path in (follow_summary, chennai_json, kamarajar_json)],
        "followup_group_status": "READY" if followup_present else "PARTIAL_INPUTS" if followup_partial else "NOT_YET_RUN_OR_NOT_FOUND",
        "missing_required_groups": missing,
        "outputs": ["summary.json", "source_evidence.csv", "osm_road_classes.csv", "osm_road_tag_coverage.csv", "reclaim_bus_speed_metrics.csv", "reclaim_alert_summary.csv", "reclaim_expanded_speed_metrics.csv"],
    }
    if args.show_plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 1 if missing else 0
    if missing:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        print("Required Stage C inputs missing. No provider probe will be rerun automatically.")
        return 1

    osm, _ = summarize_osm(load_json(osm_summary), read_rows(osm_roads), read_rows(osm_assets))
    reclaim, reclaim_metrics, alert_summary = summarize_reclaim_stage_c(load_json(reclaim_summary), read_rows(reclaim_speeds))
    followup = {"status": "NOT_RUN_OR_INPUTS_NOT_FOUND"}
    followup_rows = []
    if followup_present:
        followup, followup_rows = summarize_followup(
            load_json(follow_summary), load_json(chennai_json), load_json(kamarajar_json)
        )
    elif followup_partial:
        followup = {"status": "INCOMPLETE_LOCAL_INPUT_SET", "note": "All three follow-up files are required; no request is made by this analyzer."}

    output_dir = args.output_dir or STAGE_D / f"run_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    output_dir.mkdir(parents=True, exist_ok=False)
    evidence = [
        {"source": "OSM / Geofabrik", "evidence_status": "EXISTING_STAGE_C_LOCAL_DATA_ANALYZED", "analysis_status": osm["status"], "new_provider_requests": 0, "signal_type": "Static mapped road network and asset candidates"},
        {"source": "Reclaim.city", "evidence_status": "EXISTING_STAGE_C_LOCAL_DATA_ANALYZED", "analysis_status": reclaim["status"], "new_provider_requests": 0, "signal_type": "MTC bus-speed road observations and alert count/status only"},
        {"source": "Reclaim.city expanded speed follow-up", "evidence_status": followup.get("status"), "analysis_status": followup.get("overall_status"), "new_provider_requests": followup.get("request_count", 0) if followup_present else 0, "signal_type": "Expanded MTC bus-speed response; not freight-truck speed"},
        {"source": "Mappls World Traffic", "evidence_status": "PRIOR_USER_SUPPLIED_STAGE_C_TERMINAL_EVIDENCE", "analysis_status": MAPPLS_STAGE_C_NOTE["overall_status"], "new_provider_requests": 0, "signal_type": "Estimated traffic samples; no measured segment-level feed shown"},
    ]
    result = {
        "experiment": "supply_sentry_stage_d2b_road_offline_analysis",
        "script_version": VERSION,
        "run_id_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "output_directory": str(output_dir),
        "network_requests": 0, "database_connections": 0,
        "inputs": plan,
        "sources": {"osm_geofabrik": osm, "reclaim_city_stage_c": reclaim, "reclaim_city_expanded_followup": followup, "mappls_world_traffic": MAPPLS_STAGE_C_NOTE},
        "source_evidence": evidence,
        "decision_boundary": "Individual evidence analysis only. No D2 outcome, D3 source combination or D4 portfolio is selected by this script.",
        "synthetic_data_note": "No synthetic records are included or counted as real-world evidence. Synthetic freight scenarios may be designed separately for agent workflow tests after source evaluation.",
    }
    (output_dir / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_csv(output_dir / "source_evidence.csv", evidence)
    class_rows = [{"highway_class": key, "pilot_way_count": value} for key, value in (osm.get("road_class_counts") or {}).items()]
    write_csv(output_dir / "osm_road_classes.csv", class_rows)
    tag_rows = [{"tag": key, **value} for key, value in osm["road_tag_coverage"].items()]
    write_csv(output_dir / "osm_road_tag_coverage.csv", tag_rows)
    write_csv(output_dir / "reclaim_bus_speed_metrics.csv", reclaim_metrics)
    write_csv(output_dir / "reclaim_alert_summary.csv", alert_summary)
    expanded_rows = [row for row in (followup.get("per_port") or [])]
    write_csv(output_dir / "reclaim_expanded_speed_metrics.csv", expanded_rows)
    print("D2-B offline analysis complete; network requests=0; database connections=0")
    print(f"OSM road rows: {osm['road_csv_row_count']} | vehicle candidates: {osm['vehicle_road_candidate_csv_rows']}")
    print(f"Reclaim Stage C bus-speed rows: {reclaim['speed_csv_rows']} | unique road IDs: {reclaim['unique_road_id_count']}")
    print(f"Reclaim expanded follow-up: {followup.get('status')}")
    print(f"Output: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())