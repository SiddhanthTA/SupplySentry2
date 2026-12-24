#!/usr/bin/env python3
r"""Bounded GDACS multi-hazard GeoJSON probe for SupplySentry2 Stage C.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_gdacs.py

Uses only Python's standard library. Makes one date-bounded request for
earthquake, tropical-cyclone and flood records at selected alert levels.
No retries or pagination are performed. Raw output stays local.
"""
from __future__ import annotations

import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH"
EVENT_TYPES = ("EQ", "TC", "FL")
ALERT_LEVELS = ("red", "orange", "green")
TIMEOUT_SECONDS = 30
MAX_RECORDS_PER_RESPONSE = 100
USER_AGENT = "SupplySentry2-StageC-Feasibility/1.0 (academic research)"
OUTPUT_ROOT = Path("data/source-experiments/stage-c/gdacs")

# Coarse local screening box around Chennai–Ennore–Kamarajar.
# This is a screening aid, not an official hazard boundary or risk radius.
PILOT_BBOX = {
    "min_lon": 79.0,
    "min_lat": 12.0,
    "max_lon": 82.0,
    "max_lat": 14.0,
}


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def coordinate_pairs(node):
    """Yield coordinate pairs from nested GeoJSON coordinate arrays."""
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


def first_present(mapping: dict, names: tuple[str, ...]):
    for name in names:
        value = mapping.get(name)
        if value not in (None, ""):
            return value
    return None


def summarize_payload(payload: object) -> dict:
    summary = {
        "payload_type": type(payload).__name__,
        "top_level_keys": sorted(payload.keys()) if isinstance(payload, dict) else [],
        "geojson_type": payload.get("type") if isinstance(payload, dict) else None,
        "feature_count": 0,
        "feature_property_keys": [],
        "geometry_type_counts": {},
        "event_type_counts": {},
        "alert_level_counts": {},
        "features_with_geometry": 0,
        "features_with_any_coordinate_vertex_in_pilot_bbox": 0,
        "duplicate_event_id_count": 0,
        "event_id_sample": [],
        "feature_samples": [],
        "shape_check": "UNEXPECTED_TOP_LEVEL_SHAPE",
    }
    features = payload.get("features") if isinstance(payload, dict) else None
    if not isinstance(features, list):
        return summary

    summary["feature_count"] = len(features)
    summary["shape_check"] = (
        "GEOJSON_FEATURE_COLLECTION"
        if payload.get("type") == "FeatureCollection"
        else "FEATURES_ARRAY_PRESENT_NONSTANDARD_TYPE"
    )

    property_keys = set()
    geometry_types = Counter()
    event_types = Counter()
    alert_levels = Counter()
    event_ids = []
    feature_samples = []
    features_with_geometry = 0
    features_in_bbox = 0

    for feature in features:
        if not isinstance(feature, dict):
            continue
        properties = feature.get("properties")
        if not isinstance(properties, dict):
            properties = {}
        property_keys.update(properties.keys())

        geometry = feature.get("geometry")
        geometry_type = geometry.get("type") if isinstance(geometry, dict) else None
        if len(feature_samples) < 5:
            feature_samples.append({
                "feature_id": feature.get("id"),
                "geometry_type": geometry_type,
                "properties": properties,
            })
        if isinstance(geometry, dict):
            features_with_geometry += 1
            geometry_type = geometry.get("type")
            if geometry_type:
                geometry_types[str(geometry_type)] += 1
            coords = geometry.get("coordinates")
            in_bbox = any(
                PILOT_BBOX["min_lon"] <= lon <= PILOT_BBOX["max_lon"]
                and PILOT_BBOX["min_lat"] <= lat <= PILOT_BBOX["max_lat"]
                for lon, lat in coordinate_pairs(coords)
            )
            if in_bbox:
                features_in_bbox += 1

        event_type = first_present(properties, ("eventtype", "eventType", "event_type"))
        alert_level = first_present(properties, ("alertlevel", "alertLevel", "alert_level"))
        event_id = first_present(
            properties, ("eventid", "eventId", "event_id", "id")
        ) or feature.get("id")
        if event_type is not None:
            event_types[str(event_type)] += 1
        if alert_level is not None:
            alert_levels[str(alert_level)] += 1
        if event_id is not None:
            event_ids.append(str(event_id))

    counts = Counter(event_ids)
    duplicates = sum(count - 1 for count in counts.values() if count > 1)
    summary.update({
        "feature_property_keys": sorted(property_keys),
        "geometry_type_counts": dict(geometry_types),
        "event_type_counts": dict(event_types),
        "alert_level_counts": dict(alert_levels),
        "features_with_geometry": features_with_geometry,
        "features_with_any_coordinate_vertex_in_pilot_bbox": features_in_bbox,
        "duplicate_event_id_count": duplicates,
        "event_id_sample": list(dict.fromkeys(event_ids))[:15],
        "feature_samples": feature_samples,
    })
    return summary


def main() -> int:
    started_at = datetime.now(timezone.utc)
    started_at_utc = utc_iso(started_at)
    run_id = started_at.strftime("%Y%m%dT%H%M%SZ")
    from_date = (started_at.date() - timedelta(days=14)).isoformat()
    to_date = started_at.date().isoformat()

    params = {
        "eventlist": ";".join(EVENT_TYPES),
        "fromdate": from_date,
        "todate": to_date,
        "alertlevel": ";".join(ALERT_LEVELS),
    }
    url = f"{BASE_URL}?{urlencode(params)}"
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/geo+json, application/json",
        },
    )

    output_dir = OUTPUT_ROOT / f"run_{run_id}"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("SupplySentry2 | GDACS Stage C probe")
    print(f"Run ID: {run_id}")
    print(f"Started UTC: {started_at_utc}")
    print(f"Event types: {', '.join(EVENT_TYPES)}")
    print(f"Alert levels: {', '.join(ALERT_LEVELS)}")
    print(f"Date window: {from_date} through {to_date} (UTC dates)")
    print("Requests: one; no retries; no pagination; 30-second timeout")
    print(f"Output: {output_dir}")

    result = {
        "run_id": run_id,
        "started_at_utc": started_at_utc,
        "request": {
            "url": url,
            "event_types": list(EVENT_TYPES),
            "alert_levels": list(ALERT_LEVELS),
            "from_date": from_date,
            "to_date": to_date,
            "pagination_used": False,
            "maximum_records_per_response_documented": MAX_RECORDS_PER_RESPONSE,
            "pilot_bbox_for_coarse_local_screening": PILOT_BBOX,
        },
        "http_status": None,
        "duration_seconds": None,
        "content_type": None,
        "response_bytes": 0,
        "sha256": None,
        "outcome": None,
        "error": None,
        "data": None,
        "limitations": [
            "One bounded page only; the API documentation states a maximum of 100 records per response.",
            "A response containing 100 records may be truncated relative to the full search result; pagination was intentionally not tested.",
            "The pilot bounding-box count checks whether any coordinate vertex falls inside a coarse box; it is not a polygon-intersection or hazard-impact calculation.",
            "GDACS alert levels and automatic impact estimates are model outputs and require validation against authoritative sources.",
            "A disaster record does not prove that a port, road, airport, route or shipment was disrupted.",
            "This probe does not establish long-term storage, dashboard display or redistribution rights.",
        ],
    }

    started_request = time.perf_counter()
    body = b""
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read()
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
        result["duration_seconds"] = round(time.perf_counter() - started_request, 3)
        result["response_bytes"] = len(body)
        result["sha256"] = hashlib.sha256(body).hexdigest()
        (output_dir / "raw_response.json").write_bytes(body)

        if not body:
            result["outcome"] = "EMPTY_BODY"
        else:
            try:
                payload = json.loads(body.decode("utf-8"))
                result["data"] = summarize_payload(payload)
                if result["data"]["shape_check"] == "GEOJSON_FEATURE_COLLECTION":
                    result["outcome"] = "GEOJSON_FEATURE_COLLECTION_PARSED"
                elif result["data"]["shape_check"] == "FEATURES_ARRAY_PRESENT_NONSTANDARD_TYPE":
                    result["outcome"] = "JSON_FEATURES_ARRAY_PARSED_NONSTANDARD"
                else:
                    result["outcome"] = "JSON_PARSED_UNEXPECTED_SHAPE"
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                result["outcome"] = "JSON_PARSE_FAILED"
                result["error"] = f"{type(exc).__name__}: {exc}"
    except HTTPError as exc:
        body = exc.read()
        result["http_status"] = exc.code
        result["duration_seconds"] = round(time.perf_counter() - started_request, 3)
        result["response_bytes"] = len(body)
        result["sha256"] = hashlib.sha256(body).hexdigest()
        result["outcome"] = "HTTP_ERROR"
        result["error"] = str(exc)
        (output_dir / "raw_response.json").write_bytes(body)
        if exc.code in (401, 403, 429):
            result["stop_reason"] = "Access/rate-limit response; do not retry or bypass."
    except (URLError, TimeoutError, OSError) as exc:
        result["duration_seconds"] = round(time.perf_counter() - started_request, 3)
        result["outcome"] = "REQUEST_FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        result["duration_seconds"] = round(time.perf_counter() - started_request, 3)
        result["outcome"] = "UNEXPECTED_ERROR"
        result["error"] = f"{type(exc).__name__}: {exc}"

    summary_path = output_dir / "summary.json"
    summary_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(
        f"GDACS: HTTP {result['http_status']} | {result['outcome']} | "
        f"bytes={result['response_bytes']} | duration={result['duration_seconds']}s"
    )
    if isinstance(result.get("data"), dict):
        data = result["data"]
        print(
            f"Features: {data['feature_count']} | "
            f"types={data['event_type_counts']} | "
            f"alerts={data['alert_level_counts']}"
        )
        print(
            "Features with a coordinate vertex in pilot bbox: "
            f"{data['features_with_any_coordinate_vertex_in_pilot_bbox']}"
        )
        if data["feature_count"] >= MAX_RECORDS_PER_RESPONSE:
            print("WARNING: response reached the documented 100-record cap; results may be incomplete.")
    if result.get("error"):
        print(f"Error: {result['error']}")
    print(f"Summary: {summary_path}")
    print("No database or production project files were changed.")
    return 0 if result["outcome"] == "GEOJSON_FEATURE_COLLECTION_PARSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
