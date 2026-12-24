#!/usr/bin/env python3
r"""Offline GDACS pilot-proximity analysis for saved pagination responses.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\analyze_gdacs_pilot_proximity.py --run-dir .\data\source-experiments\stage-c\gdacs-pagination\run_20261224T125127Z

This script makes no network requests. It reads the two raw GeoJSON pages
saved by probe_gdacs_pagination.py and computes coarse coordinate and
straight-line proximity screens for the Chennai and Kamarajar port points.
Distance to an event point/geometry vertex is NOT a hazard-impact radius.
It does not determine damage, exposure, closure or shipment disruption.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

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


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return great-circle distance between two coordinate pairs."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def coordinate_pairs(node):
    """Yield longitude/latitude pairs from nested GeoJSON coordinates."""
    if not isinstance(node, list):
        return
    if (
        len(node) >= 2
        and isinstance(node[0], (int, float))
        and isinstance(node[1], (int, float))
    ):
        yield float(node[0]), float(node[1])
        return
    for child in node:
        yield from coordinate_pairs(child)


def read_page(path: Path, page_label: str) -> tuple[list[dict], dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection":
        raise ValueError(f"{path} is not a GeoJSON FeatureCollection")
    features = payload.get("features")
    if not isinstance(features, list):
        raise ValueError(f"{path} has no features array")
    return features, {
        "page": page_label,
        "file": str(path),
        "feature_count": len(features),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run-dir",
        required=True,
        type=Path,
        help="Existing local run directory containing both saved raw_response_*.json files.",
    )
    args = parser.parse_args()
    run_dir = args.run_dir
    if not run_dir.is_dir():
        raise FileNotFoundError(f"Run directory does not exist: {run_dir}")

    inputs = [
        ("page_1_default", run_dir / "raw_response_page_1_default.json"),
        ("page_2_pagenumber_2", run_dir / "raw_response_page_2_pagenumber_2.json"),
    ]
    all_rows: list[dict] = []
    page_summaries = []
    geometry_counts = Counter()
    event_type_counts = Counter()
    alert_counts = Counter()
    missing_geometry = 0

    for page_label, input_path in inputs:
        if not input_path.is_file():
            raise FileNotFoundError(f"Expected raw page file is missing: {input_path}")
        features, page_info = read_page(input_path, page_label)
        page_bbox_count = 0
        for feature in features:
            if not isinstance(feature, dict):
                continue
            props = feature.get("properties")
            if not isinstance(props, dict):
                props = {}
            geometry = feature.get("geometry")
            geometry_type = geometry.get("type") if isinstance(geometry, dict) else None
            coords = list(coordinate_pairs(geometry.get("coordinates"))) if isinstance(geometry, dict) else []
            if not coords:
                missing_geometry += 1
                continue

            geometry_counts[str(geometry_type or "UNKNOWN")] += 1
            event_type = str(props.get("eventtype") or "UNKNOWN")
            alert_level = str(props.get("alertlevel") or "UNKNOWN")
            event_type_counts[event_type] += 1
            alert_counts[alert_level] += 1

            in_bbox = any(
                PILOT_BBOX["min_lon"] <= lon <= PILOT_BBOX["max_lon"]
                and PILOT_BBOX["min_lat"] <= lat <= PILOT_BBOX["max_lat"]
                for lon, lat in coords
            )
            if in_bbox:
                page_bbox_count += 1

            row = {
                "page": page_label,
                "event_id": props.get("eventid"),
                "event_type": event_type,
                "alert_level": alert_level,
                "country": props.get("country"),
                "event_name": props.get("name") or props.get("eventname"),
                "fromdate": props.get("fromdate"),
                "todate": props.get("todate"),
                "datemodified": props.get("datemodified"),
                "geometry_type": geometry_type,
                "coordinate_vertex_count": len(coords),
                "pilot_bbox_coordinate_match": in_bbox,
                "min_distance_to_chennai_port_km": None,
                "min_distance_to_kamarajar_port_km": None,
                "nearest_pilot_port": None,
                "nearest_pilot_port_distance_km": None,
            }

            distances = {}
            for port_name, (port_lat, port_lon) in PORTS.items():
                distance = min(
                    haversine_km(port_lat, port_lon, lat, lon)
                    for lon, lat in coords
                )
                distances[port_name] = distance
            row["min_distance_to_chennai_port_km"] = round(distances["Chennai Port"], 3)
            row["min_distance_to_kamarajar_port_km"] = round(distances["Kamarajar Port"], 3)
            nearest_port = min(distances, key=distances.get)
            row["nearest_pilot_port"] = nearest_port
            row["nearest_pilot_port_distance_km"] = round(distances[nearest_port], 3)
            all_rows.append(row)

        page_summaries.append({
            **page_info,
            "features_with_coordinate_data": len(features) - sum(
                1 for feature in features
                if not isinstance(feature, dict)
                or not isinstance(feature.get("geometry"), dict)
                or not list(coordinate_pairs(feature.get("geometry", {}).get("coordinates")))
            ),
            "features_with_any_coordinate_vertex_in_pilot_bbox": page_bbox_count,
        })

    csv_path = run_dir / "pilot_proximity_events.csv"
    if all_rows:
        with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(all_rows[0].keys()))
            writer.writeheader()
            writer.writerows(all_rows)

    summary = {
        "analysis": "offline_saved_GDACS_page_proximity_screen",
        "input_run_directory": str(run_dir),
        "network_requests_made": 0,
        "pilot_bbox": PILOT_BBOX,
        "port_reference_coordinates": {
            name: {"latitude": coords[0], "longitude": coords[1]}
            for name, coords in PORTS.items()
        },
        "distance_method": "Haversine great-circle distance from port reference point to nearest coordinate vertex in each returned event geometry.",
        "page_summaries": page_summaries,
        "total_features_with_coordinate_data": len(all_rows),
        "geometry_type_counts": dict(geometry_counts),
        "event_type_counts": dict(event_type_counts),
        "alert_level_counts": dict(alert_counts),
        "features_with_any_coordinate_vertex_in_pilot_bbox": sum(
            page["features_with_any_coordinate_vertex_in_pilot_bbox"]
            for page in page_summaries
        ),
        "features_within_distance_thresholds_of_either_port": {
            f"{threshold}_km": sum(
                row["nearest_pilot_port_distance_km"] <= threshold
                for row in all_rows
            )
            for threshold in (25, 50, 100, 250)
        },
        "nearest_events_by_port": {},
        "missing_geometry_or_coordinates": missing_geometry,
        "outputs": {
            "summary_json": str(run_dir / "pilot_proximity_summary.json"),
            "event_csv": str(csv_path),
        },
        "limitations": [
            "This analysis uses the saved GeoJSON returned features only; it does not retrieve omitted pages.",
            "Straight-line distance to a point or geometry vertex is a proximity screen, not an impact radius or exposure calculation.",
            "GDACS event centroids/points can be spatially coarse; polygon or hazard-specific impact geometry may need separate retrieval and validation.",
            "A nearby event does not prove damage, transport closure, route disruption or shipment exposure.",
            "GDACS alerts and automatic impact estimates require validation against authoritative sources.",
        ],
    }

    for port_name, (port_lat, port_lon) in PORTS.items():
        ranked = sorted(
            all_rows,
            key=lambda row: row[f"min_distance_to_{'chennai' if port_name == 'Chennai Port' else 'kamarajar'}_port_km"],
        )[:5]
        summary["nearest_events_by_port"][port_name] = [
            {
                "event_id": row["event_id"],
                "event_type": row["event_type"],
                "alert_level": row["alert_level"],
                "country": row["country"],
                "event_name": row["event_name"],
                "distance_km": row[f"min_distance_to_{'chennai' if port_name == 'Chennai Port' else 'kamarajar'}_port_km"],
            }
            for row in ranked
        ]

    summary_path = run_dir / "pilot_proximity_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("SupplySentry2 | Offline GDACS pilot proximity analysis")
    print(f"Input run: {run_dir}")
    print(f"Network requests: 0")
    for page in page_summaries:
        print(
            f"{page['page']}: features={page['feature_count']} | "
            f"with coordinates={page['features_with_coordinate_data']} | "
            f"inside pilot bbox={page['features_with_any_coordinate_vertex_in_pilot_bbox']}"
        )
    print(f"Total analyzed events: {len(all_rows)}")
    print(f"Geometry types: {dict(geometry_counts)}")
    print(f"Within distance thresholds of either port: {summary['features_within_distance_thresholds_of_either_port']}")
    for port_name, nearby in summary["nearest_events_by_port"].items():
        print(f"Nearest events to {port_name}:")
        for event in nearby[:3]:
            print(
                f"  {event['distance_km']} km | {event['event_type']} | "
                f"{event['alert_level']} | {event['country']} | {event['event_id']}"
            )
    print(f"Summary: {summary_path}")
    print(f"CSV: {csv_path}")
    print("No API requests, database changes or production project changes were made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
