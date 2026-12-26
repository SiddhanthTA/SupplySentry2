#!/usr/bin/env python3
"""Bounded USGS ComCat earthquake comparison probe for SupplySentry2 Stage C.

Compares a fixed historical window with the already completed GDACS sample.
Two 250 km radius queries keep Chennai Port and Kamarajar Port distinct.
At most two event-detail documents are inspected; product attachments are
never downloaded. Generated experiment outputs stay local and uncommitted.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from typing import Any

BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
USER_AGENT = "SupplySentry2-StageC-USGS-Earthquake-Research/1.0 (bounded academic feasibility test)"
SCRIPT_VERSION = "1.0.1"
WINDOW_START = "2026-12-10T00:00:00"
WINDOW_END = "2026-12-24T23:59:59"
RADIUS_KM = 250.0
MAX_RECORDS_PER_QUERY = 1000
MAX_DETAIL_EVENTS = 2
MAX_REQUESTS = 4
TIMEOUT_SECONDS = 45
MAX_QUERY_BYTES = 5 * 1024 * 1024
MAX_DETAIL_BYTES = 2 * 1024 * 1024
OUTPUT_ROOT = Path("data/source-experiments/stage-c/usgs-earthquake-feeds")
GDACS_DEFAULT_RUN_DIR = Path(
    "data/source-experiments/stage-c/gdacs-pagination/run_20261224T125127Z"
)
GDACS_PAGE_FILES = (
    "raw_response_page_1_default.json",
    "raw_response_page_2_pagenumber_2.json",
)
PILOT_BBOX = {"min_lon": 79.0, "min_lat": 12.0, "max_lon": 82.0, "max_lat": 14.0}
PORTS = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.35),
}
EARTH_RADIUS_KM = 6371.0088
ALLOWED_HOSTS = {"earthquake.usgs.gov"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def allowed_usgs_url(url: str) -> bool:
    """Accept HTTPS URLs on genuine USGS domains only."""
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
    except ValueError:
        return False
    return parsed.scheme.lower() == "https" and (
        host in ALLOWED_HOSTS or host == "usgs.gov" or host.endswith(".usgs.gov")
    )


def is_json_content_type(content_type: Any) -> bool:
    """Accept documented JSON media types, ignoring optional charset parameters."""
    if not isinstance(content_type, str):
        return False
    media_type = content_type.split(";", 1)[0].strip().lower()
    return media_type in {
        "application/json",
        "application/geo+json",
        "application/vnd.geo+json",
    }


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle point-to-point distance, in kilometres."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def build_query_url(port_name: str) -> str:
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    latitude, longitude = PORTS[port_name]
    params = {
        "format": "geojson",
        "starttime": WINDOW_START,
        "endtime": WINDOW_END,
        "eventtype": "earthquake",
        "latitude": f"{latitude:.7f}",
        "longitude": f"{longitude:.7f}",
        "maxradiuskm": f"{RADIUS_KM:.1f}",
        "orderby": "time",
        "limit": str(MAX_RECORDS_PER_QUERY),
        "nodata": "204",
    }
    return f"{BASE_URL}?{urlencode(params)}"


def _epoch_ms_to_utc(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    try:
        return datetime.fromtimestamp(value / 1000.0, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    except (OverflowError, OSError, ValueError):
        return None


def _window_epoch_ms() -> tuple[int, int]:
    start = datetime.fromisoformat(WINDOW_START).replace(tzinfo=timezone.utc)
    end = datetime.fromisoformat(WINDOW_END).replace(tzinfo=timezone.utc)
    return int(start.timestamp() * 1000), int(end.timestamp() * 1000)


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


def analyse_geojson(payload: Any, port_name: str, http_status: int = 200) -> dict[str, Any]:
    """Validate one port-specific response while preserving published values."""
    if http_status == 204:
        return {
            "status": "NO_DATA_204",
            "feature_count": 0,
            "events": [],
            "quality_issues": [],
            "warnings": ["USGS returned the documented no-data HTTP 204 response for this query."],
            "metadata": None,
            "query_completeness_known": True,
        }
    if http_status != 200:
        return {
            "status": "HTTP_ERROR",
            "feature_count": 0,
            "events": [],
            "quality_issues": [f"Unexpected HTTP status {http_status}."],
            "warnings": [],
            "metadata": None,
            "query_completeness_known": False,
        }
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection":
        return {
            "status": "FAIL",
            "feature_count": 0,
            "events": [],
            "quality_issues": ["Response root is not a GeoJSON FeatureCollection."],
            "warnings": [],
            "metadata": None,
            "query_completeness_known": False,
        }
    features = payload.get("features")
    metadata = payload.get("metadata")
    if not isinstance(features, list):
        return {
            "status": "FAIL",
            "feature_count": 0,
            "events": [],
            "quality_issues": ["FeatureCollection has no features array."],
            "warnings": [],
            "metadata": metadata if isinstance(metadata, dict) else None,
            "query_completeness_known": False,
        }
    if not isinstance(metadata, dict):
        metadata = {}
    issues: list[str] = []
    warnings: list[str] = []
    if (
        isinstance(metadata.get("count"), int)
        and not isinstance(metadata.get("count"), bool)
        and metadata["count"] != len(features)
    ):
        issues.append(
            f"GeoJSON metadata count {metadata['count']} does not match {len(features)} returned features."
        )
    cap_reached = len(features) >= MAX_RECORDS_PER_QUERY
    if cap_reached:
        warnings.append(
            f"Query reached the configured {MAX_RECORDS_PER_QUERY}-record cap; result completeness is unknown."
        )

    start_ms, end_ms = _window_epoch_ms()
    centre_lat, centre_lon = PORTS[port_name]
    ids: list[str] = []
    events: list[dict[str, Any]] = []
    missing_optional: Counter[str] = Counter()
    duplicate_ids = 0
    invalid_features = 0
    outside_window = 0
    outside_radius = 0

    for index, feature in enumerate(features):
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            invalid_features += 1
            issues.append(f"Feature index {index} is not a GeoJSON Feature.")
            continue
        props = feature.get("properties")
        geometry = feature.get("geometry")
        if not isinstance(props, dict):
            props = {}
        if not isinstance(geometry, dict) or geometry.get("type") != "Point":
            invalid_features += 1
            issues.append(f"Feature index {index} does not have Point geometry.")
            continue
        coordinates = geometry.get("coordinates")
        if not isinstance(coordinates, list) or len(coordinates) < 2:
            invalid_features += 1
            issues.append(f"Feature index {index} has no [longitude, latitude] coordinates.")
            continue
        lon, lat = _number(coordinates[0]), _number(coordinates[1])
        depth = _number(coordinates[2]) if len(coordinates) >= 3 else None
        if lon is None or lat is None or not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
            invalid_features += 1
            issues.append(f"Feature index {index} has invalid WGS84 coordinates.")
            continue

        event_id = str(feature.get("id") or "").strip()
        event_time_ms = props.get("time")
        updated_ms = props.get("updated")
        event_time = _epoch_ms_to_utc(event_time_ms)
        updated_time = _epoch_ms_to_utc(updated_ms)
        if not event_id:
            issues.append(f"Feature index {index} is missing its stable GeoJSON feature id.")
        if event_time is None:
            issues.append(f"Feature {event_id or index} has a missing or invalid origin time.")
        elif event_time_ms < start_ms or event_time_ms > end_ms:
            outside_window += 1
            issues.append(f"Feature {event_id or index} origin time is outside the requested UTC window.")

        distance_to_query_port = haversine_km(centre_lat, centre_lon, lat, lon)
        if distance_to_query_port > RADIUS_KM + 1.0:
            outside_radius += 1
            issues.append(
                f"Feature {event_id or index} lies {distance_to_query_port:.2f} km from the query centre, outside the requested radius."
            )
        if event_id:
            ids.append(event_id)

        magnitude = _number(props.get("mag"))
        if props.get("mag") is not None and magnitude is None:
            warnings.append(f"Feature {event_id or index} has a non-numeric magnitude value.")
        for field in (
            "mag", "magType", "place", "updated", "status", "net", "code",
            "sig", "alert", "tsunami", "felt", "cdi", "mmi", "nst", "dmin",
            "rms", "gap", "horizontalError", "depthError", "locationSource",
            "magSource", "magError", "magNst",
        ):
            if props.get(field) in (None, ""):
                missing_optional[field] += 1
        if props.get("type") not in (None, "", "earthquake"):
            issues.append(f"Feature {event_id or index} has unexpected event type {props.get('type')!r}.")

        distances = {
            name: haversine_km(port_lat, port_lon, lat, lon)
            for name, (port_lat, port_lon) in PORTS.items()
        }
        events.append({
            "id": event_id or None,
            "net": props.get("net"),
            "code": props.get("code"),
            "ids": props.get("ids"),
            "time": event_time,
            "time_epoch_ms": event_time_ms if isinstance(event_time_ms, (int, float)) else None,
            "updated": updated_time,
            "updated_epoch_ms": updated_ms if isinstance(updated_ms, (int, float)) else None,
            "mag": props.get("mag"),
            "magType": props.get("magType"),
            "place": props.get("place"),
            "status": props.get("status"),
            "alert": props.get("alert"),
            "sig": props.get("sig"),
            "tsunami": props.get("tsunami"),
            "event_type": props.get("type"),
            "felt": props.get("felt"),
            "cdi": props.get("cdi"),
            "mmi": props.get("mmi"),
            "nst": props.get("nst"),
            "dmin": props.get("dmin"),
            "rms": props.get("rms"),
            "gap": props.get("gap"),
            "horizontalError": props.get("horizontalError"),
            "depthError": props.get("depthError"),
            "locationSource": props.get("locationSource"),
            "magSource": props.get("magSource"),
            "magError": props.get("magError"),
            "magNst": props.get("magNst"),
            "longitude": lon,
            "latitude": lat,
            "depth_km": depth,
            "distance_to_query_port_km": round(distance_to_query_port, 3),
            "query_port": port_name,
            "distance_to_chennai_km": round(distances["Chennai Port"], 3),
            "distance_to_kamarajar_km": round(distances["Kamarajar Port"], 3),
            "detail_url": props.get("detail"),
            "url": props.get("url"),
            "feature_types": props.get("types"),
        })

    id_counts = Counter(ids)
    duplicate_ids = sum(count - 1 for count in id_counts.values() if count > 1)
    if duplicate_ids:
        issues.append(f"{duplicate_ids} duplicate feature id(s) occurred within the {port_name} response.")
    if outside_window:
        warnings.append(f"{outside_window} event(s) fell outside the requested UTC window.")
    if outside_radius:
        warnings.append(f"{outside_radius} event(s) fell outside the requested radius.")
    return {
        "status": "CONDITIONAL" if issues or warnings else "PASS",
        "feature_count": len(features),
        "valid_event_count": len(events),
        "invalid_feature_count": invalid_features,
        "duplicate_id_count": duplicate_ids,
        "events_outside_window": outside_window,
        "events_outside_radius": outside_radius,
        "missing_optional_field_counts": dict(missing_optional),
        "events": events,
        "quality_issues": issues,
        "warnings": warnings,
        "query_completeness_known": not cap_reached,
        "record_cap_reached": cap_reached,
        "metadata": {
            "generated": _epoch_ms_to_utc(metadata.get("generated")),
            "generated_epoch_ms": metadata.get("generated"),
            "count": metadata.get("count"),
            "title": metadata.get("title"),
            "url": metadata.get("url"),
            "status": metadata.get("status"),
            "api": metadata.get("api"),
        },
    }


def merge_port_events(
    merged: dict[str, dict[str, Any]], port_events: list[dict[str, Any]], port_name: str
) -> None:
    """Deduplicate expected overlap between the two circles, retaining query membership."""
    for event in port_events:
        event_id = event.get("id")
        if not event_id:
            continue
        existing = merged.get(event_id)
        if existing is not None:
            if port_name not in existing["matched_query_ports"]:
                existing["matched_query_ports"].append(port_name)
        else:
            event["matched_query_ports"] = [port_name]
            merged[event_id] = event


def identity_tokens_for_usgs(event: dict[str, Any]) -> set[str]:
    tokens = set()
    for value in (event.get("id"), event.get("code")):
        if value:
            tokens.add(str(value).strip().casefold())
    if event.get("net") and event.get("code"):
        tokens.add(f"{event['net']}{event['code']}".strip().casefold())
    for value in str(event.get("ids") or "").split(","):
        token = value.strip().strip(",").casefold()
        if token:
            tokens.add(token)
    return tokens


def analyse_gdacs_saved_sample(run_dir: Path, usgs_events: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize the already-saved two-page GDACS sample; makes no network calls."""
    missing = [name for name in GDACS_PAGE_FILES if not (run_dir / name).is_file()]
    if missing:
        return {
            "status": "UNAVAILABLE",
            "run_dir": str(run_dir),
            "missing_files": missing,
            "note": "Saved GDACS pages were not found; live USGS results remain independently usable.",
        }

    gdacs_ids: set[str] = set()
    feature_count = 0
    earthquake_count = 0
    within = {name: 0 for name in PORTS}
    pilot_bbox_count = 0
    issues: list[str] = []
    for filename in GDACS_PAGE_FILES:
        path = run_dir / filename
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            issues.append(f"{filename}: {type(exc).__name__}: {exc}")
            continue
        if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection" or not isinstance(payload.get("features"), list):
            issues.append(f"{filename}: not a valid GeoJSON FeatureCollection.")
            continue
        for feature in payload["features"]:
            if not isinstance(feature, dict):
                issues.append(f"{filename}: non-object feature found.")
                continue
            feature_count += 1
            props = feature.get("properties") if isinstance(feature.get("properties"), dict) else {}
            event_type = str(props.get("eventtype") or "").upper()
            if event_type == "EQ":
                earthquake_count += 1
            event_id = props.get("eventid") or props.get("event_id") or feature.get("id")
            if event_id:
                gdacs_ids.add(str(event_id).strip().casefold())
            geometry = feature.get("geometry")
            coordinates = geometry.get("coordinates") if isinstance(geometry, dict) and geometry.get("type") == "Point" else None
            if not isinstance(coordinates, list) or len(coordinates) < 2:
                continue
            lon, lat = _number(coordinates[0]), _number(coordinates[1])
            if lon is None or lat is None or not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
                continue
            if PILOT_BBOX["min_lon"] <= lon <= PILOT_BBOX["max_lon"] and PILOT_BBOX["min_lat"] <= lat <= PILOT_BBOX["max_lat"]:
                pilot_bbox_count += 1
            for name, (port_lat, port_lon) in PORTS.items():
                if haversine_km(port_lat, port_lon, lat, lon) <= RADIUS_KM:
                    within[name] += 1

    usgs_tokens: set[str] = set()
    for event in usgs_events:
        usgs_tokens.update(identity_tokens_for_usgs(event))
    exact_id_matches = sorted(gdacs_ids & usgs_tokens)
    return {
        "status": "PASS" if not issues else "CONDITIONAL",
        "run_dir": str(run_dir),
        "time_window": {"start_utc": WINDOW_START, "end_utc": WINDOW_END},
        "feature_count": feature_count,
        "earthquake_feature_count": earthquake_count,
        "unique_gdacs_event_ids": len(gdacs_ids),
        "pilot_bbox_point_count": pilot_bbox_count,
        "within_250km_by_port": within,
        "exact_identifier_matches": exact_id_matches,
        "usgs_identity_token_count": len(usgs_tokens),
        "issues": issues,
        "limitations": [
            "The two saved GDACS pages each reached the 100-record page cap; the sample is not a complete inventory.",
            "No fuzzy event-time match is attempted because the reviewed GDACS timestamps are timezone-naive and their timezone convention remains unresolved.",
            "Exact identifier equality is a strict cross-source match only; absence of a match does not prove the sources describe different physical events.",
            "Distance is epicentre-to-port point proximity, not a seismic impact footprint or evidence of damage.",
        ],
    }


def build_comparator_assessment(
    usgs_events: list[dict[str, Any]],
    gdacs_result: dict[str, Any] | None,
    query_results_complete: bool = True,
) -> dict[str, Any]:
    usgs_within = {
        name: sum(
            1 for event in usgs_events
            if _number(event.get("distance_to_" + ("chennai" if name == "Chennai Port" else "kamarajar") + "_km")) is not None
            and _number(event.get("distance_to_" + ("chennai" if name == "Chennai Port" else "kamarajar") + "_km")) <= RADIUS_KM
        )
        for name in PORTS
    }
    result = {
        "usgs_unique_event_count": len(usgs_events),
        "usgs_within_250km_by_port": usgs_within,
        "gdacs_comparison_available": bool(gdacs_result and gdacs_result.get("status") != "UNAVAILABLE"),
        "exact_identifier_match_count": len((gdacs_result or {}).get("exact_identifier_matches", [])),
        "exact_identifier_matches": (gdacs_result or {}).get("exact_identifier_matches", []),
    }
    if not query_results_complete:
        result["assessment"] = "USGS_QUERY_RESULTS_INCOMPLETE"
        result["interpretation"] = (
            "At least one port query failed validation, failed retrieval, or reached its record cap. "
            "The returned records are partial evidence; do not infer that no local events exist or "
            "make a source-retention decision from this run."
        )
    elif not usgs_events:
        result["assessment"] = "NO_USGS_EARTHQUAKE_RECORDS_IN_THE_TESTED_PORT_RADII_AND_WINDOW"
        result["interpretation"] = (
            "This fixed sample provides no local records to add to the saved GDACS sample; "
            "it does not establish that earthquakes are irrelevant in other periods."
        )
    elif not result["gdacs_comparison_available"]:
        result["assessment"] = "USGS_LOCAL_RECORDS_FOUND_GDACS_BASELINE_UNAVAILABLE"
        result["interpretation"] = (
            "USGS returned local candidate records, but incremental value cannot be assessed "
            "without the existing saved GDACS pages."
        )
    else:
        gdacs_within = (gdacs_result or {}).get("within_250km_by_port", {})
        if all(gdacs_within.get(name, 0) == 0 for name in PORTS) and any(usgs_within.values()):
            result["assessment"] = "USGS_LOCAL_RECORDS_ADDED_RELATIVE_TO_RETRIEVED_GDACS_SAMPLE"
            result["interpretation"] = (
                "USGS returned one or more epicentres within the pilot screening radii while "
                "the retrieved GDACS pages contained none. This is incremental evidence only "
                "relative to those two saved pages, not proof of uniqueness versus the full GDACS result set."
            )
        elif result["exact_identifier_match_count"]:
            result["assessment"] = "CROSS_SOURCE_IDENTIFIER_OVERLAP_FOUND"
            result["interpretation"] = (
                "At least one exact USGS/GDACS identifier token matched. Compare fields and products "
                "before deciding whether USGS adds material information."
            )
        else:
            result["assessment"] = "NO_EXACT_ID_OVERLAP_INCREMENTAL_VALUE_UNRESOLVED"
            result["interpretation"] = (
                "The bounded samples have no exact shared identifier token; different source IDs "
                "or incomplete GDACS pages prevent treating this as proof of distinct physical events."
            )
    result["decision_rule"] = (
        "Retain USGS only if it adds useful local event coverage, reliable identifiers, "
        "material event-detail products or other evidence beyond GDACS; otherwise mark it redundant."
    )
    return result


def select_detail_events(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Choose at most two unique events with an official detail URL."""
    unique: dict[str, dict[str, Any]] = {}
    for event in events:
        event_id = event.get("id")
        url = event.get("detail_url")
        if event_id and isinstance(url, str) and allowed_usgs_url(url):
            unique[event_id] = event
    def rank(event: dict[str, Any]) -> tuple[float, float, float]:
        sig = _number(event.get("sig"))
        mag = _number(event.get("mag"))
        updated = _number(event.get("updated_epoch_ms"))
        return (sig if sig is not None else -1.0, mag if mag is not None else -99.0, updated if updated is not None else -1.0)
    return sorted(unique.values(), key=rank, reverse=True)[:MAX_DETAIL_EVENTS]


def analyse_event_detail(payload: Any, expected_event_id: str) -> dict[str, Any]:
    if not isinstance(payload, dict) or payload.get("type") != "Feature":
        return {"status": "FAIL", "issues": ["Detail response root is not a GeoJSON Feature."]}
    actual_id = str(payload.get("id") or "").strip()
    if actual_id != expected_event_id:
        return {
            "status": "FAIL",
            "event_id": actual_id or None,
            "issues": [f"Detail id {actual_id!r} does not match requested event {expected_event_id!r}."],
        }
    props = payload.get("properties") if isinstance(payload.get("properties"), dict) else {}
    products = props.get("products")
    if products is None:
        products = {}
    if not isinstance(products, dict):
        return {"status": "CONDITIONAL", "event_id": actual_id, "issues": ["Detail products field is not an object."]}
    product_counts = {}
    product_statuses = Counter()
    for product_type, entries in products.items():
        if isinstance(entries, list):
            product_counts[str(product_type)] = len(entries)
            for entry in entries:
                if isinstance(entry, dict) and entry.get("status"):
                    product_statuses[str(entry["status"])] += 1
        else:
            product_counts[str(product_type)] = 0
    return {
        "status": "PASS",
        "event_id": actual_id,
        "product_type_counts": dict(sorted(product_counts.items())),
        "product_status_counts": dict(sorted(product_statuses.items())),
        "product_attachment_downloaded": False,
    }


def get_bytes(url: str, max_bytes: int, purpose: str) -> tuple[int | None, bytes | None, dict[str, Any]]:
    started = time.monotonic()
    log: dict[str, Any] = {
        "purpose": purpose, "url": url, "final_url": None, "http_status": None,
        "content_type": None, "content_length_header": None,
        "bytes_received": 0, "duration_ms": None, "error": None,
    }
    if not allowed_usgs_url(url):
        log["error"] = "Refused URL outside the official earthquake.usgs.gov / USGS host allowlist."
        return None, None, log
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/geo+json, application/json"})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            final_url = response.geturl()
            log["final_url"] = final_url
            if not allowed_usgs_url(final_url):
                log["error"] = f"Redirected outside the USGS host allowlist: {urlparse(final_url).hostname}"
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


def write_events_csv(path: Path, events: list[dict[str, Any]]) -> None:
    fields = [
        "id", "net", "code", "ids", "time", "updated", "mag", "magType", "place",
        "status", "alert", "sig", "tsunami", "event_type", "longitude", "latitude",
        "depth_km", "distance_to_chennai_km", "distance_to_kamarajar_km",
        "query_port", "matched_query_ports", "distance_to_query_port_km",
        "feature_types", "url", "detail_url",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for event in events:
            row = dict(event)
            row["matched_query_ports"] = ";".join(event.get("matched_query_ports", []))
            writer.writerow(row)


def build_plan() -> dict[str, Any]:
    return {
        "source": "USGS ANSS Comprehensive Earthquake Catalog (ComCat)",
        "api": BASE_URL,
        "official_documentation": "https://earthquake.usgs.gov/fdsnws/event/1/application",
        "geojson_summary_format": "https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php",
        "fixed_gdacs_comparison_window_utc": {"start": WINDOW_START, "end": WINDOW_END},
        "port_queries": [
            {"port": name, "latitude": coords[0], "longitude": coords[1], "radius_km": RADIUS_KM}
            for name, coords in PORTS.items()
        ],
        "query_parameters": {
            "format": "geojson",
            "eventtype": "earthquake",
            "orderby": "time",
            "limit_per_port_query": MAX_RECORDS_PER_QUERY,
            "no_data_status": 204,
        },
        "maximum_requests": MAX_REQUESTS,
        "request_sequence": [
            "1. Query the fixed GDACS comparison window within 250 km of Chennai Port.",
            "2. Query the same window within 250 km of Kamarajar Port.",
            "3-4. Inspect the detail GeoJSON for at most two unique returned events, if available.",
        ],
        "validation": [
            "HTTP status, content type, elapsed time, response bytes, final URL host and response-size cap.",
            "GeoJSON FeatureCollection, metadata count, Feature type, Point geometry, coordinate ranges and stable IDs.",
            "UTC origin times within the fixed comparison window; updated timestamps and feed-generation metadata.",
            "Magnitude and magType kept separate; depth retained in kilometres; optional PAGER alert, significance, tsunami flag and source identifiers retained as published.",
            "Duplicate IDs within each query, expected cross-query overlap, 1,000-record truncation and events outside the requested radius.",
            "Haversine distance to both ports and 25/50/100/250 km screening bands; point proximity is not hazard impact.",
            "At most two event-detail documents: matching ID and product-type/status inventory only; no product attachment downloads.",
            "Offline comparison to the previously saved two-page GDACS sample, including exact identifiers and per-port proximity; no new GDACS requests.",
        ],
        "limits": {
            "timeout_seconds": TIMEOUT_SECONDS,
            "query_response_max_bytes": MAX_QUERY_BYTES,
            "detail_response_max_bytes": MAX_DETAIL_BYTES,
            "requests_sequential": True,
            "retries": 0,
            "pagination": False,
            "api_key": False,
            "paid_access": False,
            "database_changes": False,
            "raw_outputs_committed": False,
        },
        "rights_and_interpretation": "USGS earthquake data are generally U.S. public domain; cite USGS and preserve source/version context. Confirm record-specific contributor terms where supplied. Earthquake epicentres, magnitude, PAGER fields and optional products do not prove damage or transport disruption.",
        "plan_mode_network_requests": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Bounded USGS Earthquake / GDACS comparator for Stage C.")
    parser.add_argument("--show-plan", action="store_true", help="Print the plan without network requests.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--gdacs-run-dir", type=Path, default=GDACS_DEFAULT_RUN_DIR)
    parser.add_argument("--skip-gdacs-comparison", action="store_true")
    args = parser.parse_args()

    print("SupplySentry2 | USGS Earthquake Feeds / ComCat comparison probe")
    print(f"Script version: {SCRIPT_VERSION}")
    print(f"Python: {sys.version.split()[0]}")
    if args.show_plan:
        print(json.dumps(build_plan(), indent=2, ensure_ascii=False))
        print("\nNo network requests made.")
        return 0

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = args.output_dir / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {
        "source": "USGS ANSS Comprehensive Earthquake Catalog (ComCat)",
        "script_version": SCRIPT_VERSION,
        "run_id": run_id,
        "retrieved_at_utc": utc_now(),
        "comparison_window_utc": {"start": WINDOW_START, "end": WINDOW_END},
        "request_policy": build_plan()["limits"],
        "requests": [],
        "query_results_complete": True,
        "port_queries": {},
        "events": [],
        "event_details": [],
        "gdacs_comparison": None,
        "overall_technical_status": "NOT_RUN",
        "warnings": [],
        "errors": [],
    }
    print(f"Run ID: {run_id}")
    print(f"Comparison window UTC: {WINDOW_START} through {WINDOW_END}")
    print(f"Maximum requests: {MAX_REQUESTS} (2 port queries + up to 2 detail documents)")
    print(f"Output: {run_dir}")

    all_events_by_id: dict[str, dict[str, Any]] = {}
    stopped = False
    query_failed = False
    for port_name in PORTS:
        if stopped:
            break
        url = build_query_url(port_name)
        status, body, log = get_bytes(url, MAX_QUERY_BYTES, f"{port_name} 250 km earthquake query")
        summary["requests"].append(log)
        if status in (401, 403, 429):
            stopped = True
            summary["errors"].append(f"Stopped on HTTP {status}; no retries or bypass.")
            summary["overall_technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
            summary["query_results_complete"] = False
            break
        if status == 204:
            analysis = analyse_geojson(None, port_name, http_status=204)
        elif status == 200 and body is not None:
            raw_path = run_dir / f"raw_response_{'chennai' if port_name == 'Chennai Port' else 'kamarajar'}.geojson"
            raw_path.write_bytes(body)
            if not is_json_content_type(log.get("content_type")):
                analysis = {
                    "status": "FAIL", "feature_count": 0, "events": [],
                    "quality_issues": [
                        f"Expected a JSON media type but received {log.get('content_type')!r}."
                    ],
                    "warnings": [], "metadata": None,
                    "query_completeness_known": False,
                }
            else:
                try:
                    payload = json.loads(body.decode("utf-8-sig"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    analysis = {
                        "status": "FAIL", "feature_count": 0, "events": [],
                        "quality_issues": [f"Invalid JSON: {type(exc).__name__}: {exc}"],
                        "warnings": [], "metadata": None,
                        "query_completeness_known": False,
                    }
                else:
                    analysis = analyse_geojson(payload, port_name, http_status=200)
            summary.setdefault("raw_responses", []).append({
                "port": port_name, "path": str(raw_path), "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
            })
        else:
            query_failed = True
            summary["query_results_complete"] = False
            analysis = {
                "status": "REQUEST_FAILED", "feature_count": 0, "events": [],
                "quality_issues": [log.get("error") or f"Unexpected HTTP status {status}."],
                "warnings": [], "metadata": None,
                "query_completeness_known": False,
            }
        if analysis.get("status") == "FAIL" or not analysis.get("query_completeness_known", False):
            summary["query_results_complete"] = False
            if analysis.get("status") == "FAIL":
                query_failed = True
        summary["port_queries"][port_name] = {
            key: value for key, value in analysis.items() if key != "events"
        }
        summary["warnings"].extend(analysis.get("warnings", []))
        summary["errors"].extend(analysis.get("quality_issues", []))
        merge_port_events(all_events_by_id, analysis.get("events", []), port_name)

    summary["events"] = list(all_events_by_id.values())
    if not stopped and not query_failed:
        detail_candidates = select_detail_events(summary["events"])
        for event in detail_candidates:
            if len(summary["requests"]) >= MAX_REQUESTS or stopped:
                break
            url = str(event["detail_url"])
            status, body, log = get_bytes(url, MAX_DETAIL_BYTES, f"Detail GeoJSON for event {event['id']}")
            summary["requests"].append(log)
            if status in (401, 403, 429):
                stopped = True
                summary["errors"].append(f"Stopped on HTTP {status}; no retries or bypass.")
                summary["overall_technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
                break
            if status != 200 or body is None:
                detail_error = log.get("error") or f"HTTP {status}"
                summary["event_details"].append({
                    "event_id": event["id"], "status": "RETRIEVAL_FAILED",
                    "error": detail_error,
                })
                summary["warnings"].append(f"Optional detail request for {event['id']} failed: {detail_error}")
                continue
            detail_path = run_dir / f"detail_{event['id'].replace('/', '_')}.geojson"
            detail_path.write_bytes(body)
            if not is_json_content_type(log.get("content_type")):
                detail_result = {
                    "status": "FAIL",
                    "issues": [f"Expected a JSON media type but received {log.get('content_type')!r}."],
                }
            else:
                try:
                    detail_payload = json.loads(body.decode("utf-8-sig"))
                    detail_result = analyse_event_detail(detail_payload, str(event["id"]))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    detail_result = {"status": "FAIL", "issues": [f"Invalid detail JSON: {type(exc).__name__}: {exc}"]}
            detail_result.update({"path": str(detail_path), "bytes": len(body)})
            summary["event_details"].append(detail_result)
            if detail_result.get("status") != "PASS":
                summary["warnings"].extend(detail_result.get("issues", []))

    if not args.skip_gdacs_comparison:
        summary["gdacs_comparison"] = analyse_gdacs_saved_sample(args.gdacs_run_dir, summary["events"])
        if summary["gdacs_comparison"].get("status") == "CONDITIONAL":
            summary["warnings"].extend(summary["gdacs_comparison"].get("issues", []))
        elif summary["gdacs_comparison"].get("status") == "UNAVAILABLE":
            summary["warnings"].append("Saved GDACS sample comparison unavailable; USGS query results remain recorded.")
    summary["comparator_assessment"] = build_comparator_assessment(
        summary["events"],
        summary.get("gdacs_comparison"),
        query_results_complete=summary["query_results_complete"],
    )

    if summary["events"]:
        csv_path = run_dir / "usgs_earthquake_events.csv"
        write_events_csv(csv_path, summary["events"])
        summary["events_csv"] = {"path": str(csv_path), "rows": len(summary["events"])}

    if summary["overall_technical_status"] != "BLOCKED_ACCESS_OR_RATE_LIMIT":
        if query_failed:
            summary["overall_technical_status"] = "REQUEST_FAILED"
        elif summary["errors"]:
            summary["overall_technical_status"] = "CONDITIONAL"
        elif any(
            result.get("status") == "CONDITIONAL"
            for result in summary["port_queries"].values()
        ):
            summary["overall_technical_status"] = "CONDITIONAL"
        elif any(detail.get("status") != "PASS" for detail in summary["event_details"]):
            summary["overall_technical_status"] = "CONDITIONAL"
        else:
            summary["overall_technical_status"] = "PASS"

    summary["unique_usgs_event_count"] = len(summary["events"])
    summary["request_count"] = len(summary["requests"])
    summary["requests_within_cap"] = len(summary["requests"]) <= MAX_REQUESTS
    summary["finished_at_utc"] = utc_now()
    summary_path = run_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n===== FINAL SUMMARY =====")
    print(f"Requests: {summary['request_count']}/{MAX_REQUESTS}")
    for port_name, result in summary["port_queries"].items():
        print(f"{port_name}: HTTP result={result.get('status')} | features={result.get('feature_count', 0)} | valid={result.get('valid_event_count', 0)}")
    print(f"Unique USGS events after cross-port deduplication: {summary['unique_usgs_event_count']}")
    print(f"Both port queries complete below cap: {summary['query_results_complete']}")
    for detail in summary["event_details"]:
        print(f"Detail {detail.get('event_id')}: {detail.get('status')} | products={detail.get('product_type_counts', {})}")
    if summary.get("gdacs_comparison"):
        gd = summary["gdacs_comparison"]
        print(f"Saved GDACS comparison: {gd.get('status')} | records={gd.get('feature_count')} | EQ={gd.get('earthquake_feature_count')} | exact ID matches={len(gd.get('exact_identifier_matches', []))}")
        print(f"GDACS within 250 km: {gd.get('within_250km_by_port', {})}")
    if summary.get("comparator_assessment"):
        print(f"Comparator assessment: {summary['comparator_assessment'].get('assessment')}")
        print(summary["comparator_assessment"].get("interpretation", ""))
    print(f"Overall technical status: {summary['overall_technical_status']}")
    for warning in summary["warnings"]:
        print(f"Warning: {warning}")
    for error in summary["errors"]:
        print(f"Review: {error}")
    print(f"Summary: {summary_path}")
    print("Epicentre proximity is a screening measure, not a hazard footprint or proof of transport disruption.")
    return 0 if summary["overall_technical_status"] in ("PASS", "CONDITIONAL") else 1


if __name__ == "__main__":
    raise SystemExit(main())
