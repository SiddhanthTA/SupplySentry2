#!/usr/bin/env python3
r"""Bounded Reclaim.city Chennai traffic feasibility probe for SupplySentry2 Stage C.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\test_reclaim_city_traffic.py
    py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py --show-plan
    py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py

The probe uses only Python's standard library and makes at most eight
sequential GET requests. It tests Chennai MTC bus-speed observations and
Greater Chennai Traffic Police alerts in separate 5 km circles around
Chennai Port and Kamarajar Port.

Bus-speed GeoJSON may be saved under the provider's stated CC BY 4.0 terms,
with attribution. Police alert records and text are source-owner material:
they are analysed in memory only. The probe does not save raw alert bodies,
alert text, alert IDs or source-post URLs.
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
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

API_HOST = "api.reclaim.city"
BASE_URL = f"https://{API_HOST}/traffic/v1"
CITIES_URL = f"{BASE_URL}/cities"
CITY_ID = "chennai"
SCRIPT_VERSION = "1.0.1"

# Project pilot reference points. These are not verified truck gates or access roads.
PORTS = {
    "Chennai Port": {"lat": 13.1012056, "lon": 80.2967783},
    "Kamarajar Port": {"lat": 13.2583333, "lon": 80.3500000},
}

RADIUS_METRES = 5000
MIN_BUSES = 3
MAX_SPEED_FEATURES = 250
MAX_ALERT_FEATURES = 100
HISTORY_DAYS_INCLUSIVE = 30
MAX_LIVE_FRESHNESS_AGE_SECONDS = 30 * 60
MAX_REQUESTS = 8
TIMEOUT_SECONDS = 35
MAX_RESPONSE_BYTES = 8 * 1024 * 1024
PAUSE_BETWEEN_REQUESTS_SECONDS = 0.25
USER_AGENT = (
    "SupplySentry2-StageC-ReclaimCity/1.0 "
    "(bounded academic feasibility test; https://github.com/SiddhanthTA/SupplySentry2)"
)
OUTPUT_ROOT = Path("data/source-experiments/stage-c/reclaim-city-traffic")
IST = timezone(timedelta(hours=5, minutes=30), name="IST")
EARTH_RADIUS_METRES = 6_371_008.8

BUS_SPEED_ATTRIBUTION = (
    'Bus-speed measurements: Reclaim.city, derived from MTC public vehicle data; '
    "licensed CC BY 4.0. Credit Reclaim.city and the operator, with a link to "
    "https://reclaimchennai.city/ and https://api.reclaim.city/docs/#traffic."
)

@dataclass
class RequestState:
    request_log: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stopped: bool = False


class SameHostHTTPSRedirectHandler(HTTPRedirectHandler):
    """Allow redirects only to HTTPS URLs on the documented API host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlparse(urljoin(req.full_url, newurl))
        if target.scheme.lower() != "https" or target.hostname != API_HOST:
            raise HTTPError(
                req.full_url,
                code,
                "Redirect outside the HTTPS api.reclaim.city host was refused.",
                headers,
                fp,
            )
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = build_opener(SameHostHTTPSRedirectHandler())


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def ist_now() -> datetime:
    return datetime.now(IST)


def build_history_window(now: datetime | None = None) -> tuple[str, str]:
    """Return a 30-calendar-date inclusive window using the API's IST date semantics."""
    current = now.astimezone(IST) if now is not None else ist_now()
    end_day = current.date()
    start_day = end_day - timedelta(days=HISTORY_DAYS_INCLUSIVE - 1)
    return start_day.isoformat(), end_day.isoformat()


def make_output_dir(base: Path, run_id: str) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    target = base / f"run_{run_id}"
    suffix = 1
    while target.exists():
        target = base / f"run_{run_id}_{suffix:02d}"
        suffix += 1
    target.mkdir(parents=True)
    return target


def is_json_content_type(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    media_type = value.split(";", 1)[0].strip().lower()
    return media_type in {
        "application/json",
        "application/geo+json",
        "application/vnd.geo+json",
    }


def build_url(path: str, params: dict[str, Any] | None = None) -> str:
    if not path.startswith("/") or "://" in path:
        raise ValueError("API path must be a relative path beginning with '/'.")
    url = f"{BASE_URL}{path}"
    if params:
        url += "?" + urlencode({key: str(value) for key, value in params.items()})
    return url


def build_speed_params(port_name: str) -> dict[str, Any]:
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    point = PORTS[port_name]
    return {
        "when": "now",
        "min_buses": MIN_BUSES,
        "profile": "1",
        "lat": f"{point['lat']:.7f}",
        "lon": f"{point['lon']:.7f}",
        "radius": RADIUS_METRES,
        "limit": MAX_SPEED_FEATURES,
    }


def build_active_alert_params(port_name: str) -> dict[str, Any]:
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    point = PORTS[port_name]
    return {
        "state": "active",
        "lat": f"{point['lat']:.7f}",
        "lon": f"{point['lon']:.7f}",
        "radius": RADIUS_METRES,
        "limit": MAX_ALERT_FEATURES,
    }


def build_history_params(
    port_name: str,
    since: str,
    until: str,
) -> dict[str, Any]:
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    point = PORTS[port_name]
    return {
        "since": since,
        "until": until,
        "lat": f"{point['lat']:.7f}",
        "lon": f"{point['lon']:.7f}",
        "radius": RADIUS_METRES,
        "offset": 0,
        "limit": MAX_ALERT_FEATURES,
    }


def build_plan(now: datetime | None = None) -> dict[str, Any]:
    since, until = build_history_window(now)
    return {
        "source": "Reclaim.city Traffic API",
        "api_base": BASE_URL,
        "official_documentation": "https://api.reclaim.city/docs/#traffic",
        "openapi": "https://api.reclaim.city/traffic/v1/openapi.json",
        "city_catalogue_endpoint": CITIES_URL,
        "city_summary_endpoint": f"{BASE_URL}/{CITY_ID}",
        "city_id": CITY_ID,
        "city_datasets_expected_from_current_docs": {
            "police_alerts": True,
            "observed_bus_speeds": True,
            "official_congestion_places": False,
            "traffic_cameras": False,
        },
        "pilot_points": [
            {"port": name, **point, "radius_m": RADIUS_METRES}
            for name, point in PORTS.items()
        ],
        "history_window_ist": {"since_inclusive": since, "until_inclusive": until},
        "request_sequence": [
            "1. Read the city catalogue once and confirm Chennai dataset availability.",
            "2. Read the Chennai source summary once to inspect record counts and freshness.",
            "3-4. Read one current bus-speed GeoJSON sample per port, min_buses=3, with the 24-hour typical profile.",
            "5-6. Read active police alerts separately within each port circle.",
            "7-8. Read one page of the preceding 30 IST calendar dates of placed police alerts for each port circle.",
        ],
        "request_policy": {
            "maximum_requests": MAX_REQUESTS,
            "sequential": True,
            "automatic_retries": False,
            "pagination": False,
            "api_key": False,
            "account_or_signup": False,
            "paid_access": False,
            "database_changes": False,
            "timeout_seconds": TIMEOUT_SECONDS,
            "response_size_cap_bytes": MAX_RESPONSE_BYTES,
            "inter_request_pause_seconds": PAUSE_BETWEEN_REQUESTS_SECONDS,
            "speed_feature_limit_per_port": MAX_SPEED_FEATURES,
            "active_alert_limit_per_port": MAX_ALERT_FEATURES,
            "history_page_limit_per_port": MAX_ALERT_FEATURES,
            "bus_minimum_observations": MIN_BUSES,
            "radius_m": RADIUS_METRES,
            "live_freshness_review_threshold_seconds": MAX_LIVE_FRESHNESS_AGE_SECONDS,
        },
        "storage_policy": {
            "bus_speed_geojson": "Saved locally; provider states its own bus-speed measurements are CC BY 4.0 with attribution.",
            "police_alerts": "Parsed in memory only. Do not save raw alert bodies, alert IDs, alert text or source-post URLs.",
            "generated_outputs": "Local only; excluded from Git by the Stage C output .gitignore rule.",
        },
        "interpretation_guardrails": [
            "MTC bus speeds describe bus movement, including time at stops and signals; they are not truck, car or freight-vehicle speeds.",
            "Port coordinates are project reference points, not verified gate coordinates or truck-route geometries.",
            "The published Chennai catalogue bbox places the Kamarajar Port reference longitude at its eastern boundary; its 5 km query circle extends beyond the catalogue extent.",
            "A road segment near a port point is not proof that it connects to a port gate or is used by freight vehicles.",
            "Police alerts are derived from police publications and mapped by Reclaim.city; place matching can be wrong or omit vague locations.",
            "An empty result is an empty response for the tested radius and time window, not proof that the city has no traffic or alerts.",
            "Chennai has no official congestion-hotspot or camera dataset listed in the current city catalogue; those endpoints are not queried.",
            "Bus-speed CC BY 4.0 rights do not grant rights to raw MTC positions or police alerts.",
        ],
        "plan_mode_network_requests": 0,
    }


def _header_value(headers: Any, name: str) -> str | None:
    try:
        return headers.get(name)
    except AttributeError:
        return None


def get_json(
    name: str,
    path: str,
    params: dict[str, Any] | None,
    state: RequestState,
) -> tuple[dict[str, Any] | None, bytes | None]:
    """Perform one bounded JSON GET; never retry and stop on access/rate-limit failures."""
    if state.stopped:
        return None, None
    if len(state.request_log) >= MAX_REQUESTS:
        state.errors.append(f"{name}: maximum request cap ({MAX_REQUESTS}) reached.")
        state.stopped = True
        return None, None

    url = build_url(path, params)
    started = time.perf_counter()
    log: dict[str, Any] = {
        "name": name,
        "url": url,
        "requested_at_utc": utc_now(),
        "http_status": None,
        "content_type": None,
        "content_length": None,
        "cache_control": None,
        "age_header": None,
        "date_header": None,
        "etag": None,
        "last_modified": None,
        "response_bytes": 0,
        "duration_seconds": None,
        "outcome": None,
        "error": None,
    }
    state.request_log.append(log)
    print(f"\n===== {name} =====")
    print(f"Request UTC: {log['requested_at_utc']}")
    try:
        request = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json, application/geo+json",
            },
            method="GET",
        )
        with OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
            final_url = response.geturl()
            parsed_final = urlparse(final_url)
            if parsed_final.scheme.lower() != "https" or parsed_final.hostname != API_HOST:
                raise ValueError("Final response URL is not the approved HTTPS API host.")
            log["final_url"] = final_url
            log["http_status"] = response.status
            log["content_type"] = _header_value(response.headers, "Content-Type")
            log["content_length"] = _header_value(response.headers, "Content-Length")
            log["cache_control"] = _header_value(response.headers, "Cache-Control")
            log["age_header"] = _header_value(response.headers, "Age")
            log["date_header"] = _header_value(response.headers, "Date")
            log["etag"] = _header_value(response.headers, "ETag")
            log["last_modified"] = _header_value(response.headers, "Last-Modified")
            declared_length = log["content_length"]
            if declared_length:
                try:
                    if int(declared_length) > MAX_RESPONSE_BYTES:
                        raise ValueError(
                            f"Declared response size exceeds {MAX_RESPONSE_BYTES} bytes."
                        )
                except ValueError as exc:
                    if "Declared response size" in str(exc):
                        raise
            body = response.read(MAX_RESPONSE_BYTES + 1)

        log["duration_seconds"] = round(time.perf_counter() - started, 3)
        log["response_bytes"] = len(body)
        if len(body) > MAX_RESPONSE_BYTES:
            raise ValueError(f"Response exceeded {MAX_RESPONSE_BYTES} bytes.")
        if log["http_status"] != 200:
            log["outcome"] = "UNEXPECTED_HTTP_STATUS"
            log["error"] = f"Expected HTTP 200, received {log['http_status']}."
            state.errors.append(f"{name}: {log['error']}")
            print(log["error"])
            return None, None
        if not is_json_content_type(log["content_type"]):
            log["outcome"] = "UNEXPECTED_CONTENT_TYPE"
            log["error"] = f"Expected JSON content type; received {log['content_type']!r}."
            state.errors.append(f"{name}: {log['error']}")
            print(log["error"])
            return None, None
        try:
            payload = json.loads(body.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            log["outcome"] = "JSON_PARSE_FAILED"
            log["error"] = f"{type(exc).__name__}: {exc}"
            state.errors.append(f"{name}: {log['error']}")
            print(f"JSON parse failed: {log['error']}")
            return None, None
        if not isinstance(payload, dict):
            log["outcome"] = "UNEXPECTED_JSON_ROOT"
            log["error"] = "Expected a JSON object at the response root."
            state.errors.append(f"{name}: {log['error']}")
            return None, None

        log["outcome"] = "JSON_PARSED"
        print(
            f"HTTP {log['http_status']} | JSON parsed | bytes={log['response_bytes']} | "
            f"duration={log['duration_seconds']}s"
        )
        return payload, body

    except HTTPError as exc:
        log["http_status"] = exc.code
        log["content_type"] = _header_value(exc.headers, "Content-Type")
        log["outcome"] = "HTTP_ERROR"
        log["error"] = f"HTTP {exc.code}: {exc.reason}"
        state.errors.append(f"{name}: {log['error']}")
        print(log["error"])
        if exc.code in (401, 403, 413, 429, 503):
            state.stopped = True
            state.warnings.append(
                f"Remaining requests stopped after HTTP {exc.code}; no retry or workaround attempted."
            )
        return None, None
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        log["outcome"] = "REQUEST_FAILED"
        log["error"] = f"{type(exc).__name__}: {exc}"
        state.errors.append(f"{name}: {log['error']}")
        print(f"Request failed: {log['error']}")
        if isinstance(exc, ValueError) and (
            "response size" in str(exc).lower()
            or "response exceeded" in str(exc).lower()
            or "redirect" in str(exc).lower()
            or "final response url" in str(exc).lower()
        ):
            state.stopped = True
        return None, None
    finally:
        log["duration_seconds"] = round(time.perf_counter() - started, 3)
        time.sleep(PAUSE_BETWEEN_REQUESTS_SECONDS)


def analyse_city_catalogue(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("cities"), list):
        return {
            "status": "FAIL",
            "city_found": False,
            "dataset_flags": {},
            "issues": ["City catalogue root must contain a cities array."],
        }
    matches = [
        row for row in payload["cities"]
        if isinstance(row, dict) and row.get("id") == CITY_ID
    ]
    if len(matches) != 1:
        return {
            "status": "FAIL",
            "city_found": False,
            "dataset_flags": {},
            "issues": [f"Expected exactly one {CITY_ID!r} catalogue row; found {len(matches)}."],
        }
    row = matches[0]
    flags = {
        "alerts": row.get("alerts"),
        "speeds": row.get("speeds"),
        "hotspots": row.get("hotspots"),
        "cameras": row.get("cameras"),
    }
    issues = []
    warnings = []
    for key in ("alerts", "speeds"):
        if flags[key] is not True:
            issues.append(f"Chennai catalogue does not advertise {key}=true.")
    bbox = row.get("bbox")
    if not (
        isinstance(bbox, list)
        and len(bbox) == 4
        and all(_number(value) is not None for value in bbox)
    ):
        issues.append("Chennai catalogue row has no valid [min_lon,min_lat,max_lon,max_lat] bbox.")
        bbox = None
    else:
        min_lon, min_lat, max_lon, max_lat = map(float, bbox)
        for name, point in PORTS.items():
            if not (min_lon <= point["lon"] <= max_lon and min_lat <= point["lat"] <= max_lat):
                issues.append(f"{name} reference point falls outside the published Chennai city bbox.")
            else:
                edge_distance_deg = min(
                    abs(point["lon"] - min_lon),
                    abs(max_lon - point["lon"]),
                    abs(point["lat"] - min_lat),
                    abs(max_lat - point["lat"]),
                )
                if edge_distance_deg <= 0.005:
                    warnings.append(
                        f"{name} reference point is at or near the published Chennai city bbox edge; "
                        "its 5 km query circle extends beyond the catalogue extent."
                    )
    return {
        "status": "PASS" if not issues else "CONDITIONAL",
        "city_found": True,
        "name": row.get("name"),
        "state": row.get("state"),
        "bbox": bbox,
        "dataset_flags": flags,
        "issues": issues,
        "warnings": warnings,
    }


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


def _integer(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _epoch_seconds_to_utc(value: Any) -> str | None:
    numeric = _number(value)
    if numeric is None:
        return None
    try:
        return datetime.fromtimestamp(numeric, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    except (OSError, OverflowError, ValueError):
        return None


def _local_xy_metres(lon: float, lat: float, origin_lon: float, origin_lat: float) -> tuple[float, float]:
    """Local equirectangular projection, appropriate for a 5 km pilot-radius check."""
    x = math.radians(lon - origin_lon) * EARTH_RADIUS_METRES * math.cos(math.radians(origin_lat))
    y = math.radians(lat - origin_lat) * EARTH_RADIUS_METRES
    return x, y


def point_to_segment_distance_metres(
    point_xy: tuple[float, float],
    start_xy: tuple[float, float],
    end_xy: tuple[float, float],
) -> float:
    px, py = point_xy
    ax, ay = start_xy
    bx, by = end_xy
    dx, dy = bx - ax, by - ay
    denominator = dx * dx + dy * dy
    if denominator == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denominator))
    closest_x = ax + t * dx
    closest_y = ay + t * dy
    return math.hypot(px - closest_x, py - closest_y)


def _valid_position(value: Any) -> tuple[float, float] | None:
    if not isinstance(value, (list, tuple)) or len(value) < 2:
        return None
    lon, lat = _number(value[0]), _number(value[1])
    if lon is None or lat is None or not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
        return None
    return lon, lat


def _line_distance_metres(
    coordinates: Any,
    origin_lon: float,
    origin_lat: float,
) -> tuple[float | None, int, int]:
    if not isinstance(coordinates, list) or len(coordinates) < 2:
        return None, 0, 1
    points = [_valid_position(item) for item in coordinates]
    invalid = sum(item is None for item in points)
    if invalid:
        return None, len(points), invalid
    projected = [
        _local_xy_metres(lon, lat, origin_lon, origin_lat)
        for lon, lat in points if lon is not None and lat is not None
    ]
    origin = (0.0, 0.0)
    distances = [
        point_to_segment_distance_metres(origin, projected[index], projected[index + 1])
        for index in range(len(projected) - 1)
    ]
    return min(distances) if distances else None, len(points), 0


def geometry_distance_metres(
    geometry: Any,
    origin_lon: float,
    origin_lat: float,
) -> tuple[float | None, int, int]:
    """Return nearest geometry distance, coordinate count and invalid coordinate count."""
    if not isinstance(geometry, dict):
        return None, 0, 1
    kind = geometry.get("type")
    if kind == "Point":
        position = _valid_position(geometry.get("coordinates"))
        if position is None:
            return None, 0, 1
        x, y = _local_xy_metres(position[0], position[1], origin_lon, origin_lat)
        return math.hypot(x, y), 1, 0
    if kind == "LineString":
        return _line_distance_metres(geometry.get("coordinates"), origin_lon, origin_lat)
    if kind == "MultiLineString":
        lines = geometry.get("coordinates")
        if not isinstance(lines, list):
            return None, 0, 1
        results = [
            _line_distance_metres(line, origin_lon, origin_lat)
            for line in lines
        ]
        valid_distances = [item[0] for item in results if item[0] is not None]
        return (
            min(valid_distances) if valid_distances else None,
            sum(item[1] for item in results),
            sum(item[2] for item in results),
        )
    if kind == "MultiPoint":
        points = geometry.get("coordinates")
        if not isinstance(points, list):
            return None, 0, 1
        valid = [_valid_position(item) for item in points]
        invalid = sum(item is None for item in valid)
        distances = []
        for position in valid:
            if position is not None:
                x, y = _local_xy_metres(position[0], position[1], origin_lon, origin_lat)
                distances.append(math.hypot(x, y))
        return min(distances) if distances else None, len(points), invalid
    if kind == "GeometryCollection":
        geometries = geometry.get("geometries")
        if not isinstance(geometries, list):
            return None, 0, 1
        results = [
            geometry_distance_metres(item, origin_lon, origin_lat)
            for item in geometries
        ]
        valid_distances = [item[0] for item in results if item[0] is not None]
        return (
            min(valid_distances) if valid_distances else None,
            sum(item[1] for item in results),
            sum(item[2] for item in results),
        )
    return None, 0, 1


def _compact_freshness(value: Any) -> dict[str, Any] | None:
    """Keep only documented freshness metadata, including per-source nested blocks."""
    if not isinstance(value, dict):
        return None
    allowed = ("source_updated", "fetched", "ok", "error", "consecutive_failures", "last_ok")
    result: dict[str, Any] = {}
    for key, item in value.items():
        if key in allowed and not isinstance(item, (dict, list)):
            result[key] = item
        elif isinstance(item, dict):
            nested = _compact_freshness(item)
            if nested:
                result[str(key)] = nested
    return result or None


def _freshness_summary(payload: Any) -> dict[str, Any] | None:
    """Extract freshness metadata only; never retain arbitrary source records."""
    if not isinstance(payload, dict):
        return None
    return _compact_freshness(payload.get("freshness"))


def _freshness_age_seconds(freshness: Any) -> int | None:
    if not isinstance(freshness, dict):
        return None
    source_updated = _number(freshness.get("source_updated"))
    if source_updated is None:
        return None
    return int(time.time() - source_updated)


def analyse_city_summary(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return {"status": "FAIL", "issues": ["City summary must be a JSON object."]}
    # Preserve only compact aggregate metadata and freshness; avoid copying unrelated payloads.
    allowed = (
        "city", "active_alerts", "city_median_kmph_now", "roads_measured",
        "hotspots_count", "cameras_count", "alerts_count", "speed_count",
    )
    summary = {key: payload[key] for key in allowed if key in payload}
    freshness = _freshness_summary(payload)
    if freshness is not None:
        summary["freshness"] = freshness
    if not summary:
        return {"status": "CONDITIONAL", "issues": ["No recognized aggregate summary fields or freshness metadata were present."]}
    return {"status": "PASS", "summary": summary, "issues": []}


def _feature_collection(payload: Any, expected_city: str) -> tuple[list[Any] | None, list[str]]:
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection":
        return None, ["Response root is not a GeoJSON FeatureCollection."]
    if payload.get("city") not in (None, expected_city):
        return None, [f"Response city is {payload.get('city')!r}, expected {expected_city!r}."]
    features = payload.get("features")
    if not isinstance(features, list):
        return None, ["FeatureCollection has no features array."]
    count = payload.get("count")
    if isinstance(count, int) and not isinstance(count, bool) and count != len(features):
        return features, [f"Top-level count {count} does not match {len(features)} features."]
    return features, []


def analyse_speed_collection(payload: Any, port_name: str) -> dict[str, Any]:
    """Validate one port's bus-speed GeoJSON while preserving only licensed speed data."""
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    features, issues = _feature_collection(payload, CITY_ID)
    if features is None:
        return {
            "status": "FAIL",
            "feature_count": 0,
            "valid_feature_count": 0,
            "features": [],
            "quality_issues": issues,
            "warnings": [],
            "freshness": None,
        }

    point = PORTS[port_name]
    warnings: list[str] = []
    freshness = _freshness_summary(payload)
    freshness_age = _freshness_age_seconds(freshness)
    if freshness is None:
        warnings.append("Speed response did not expose the documented freshness block.")
    elif freshness.get("ok") is False:
        warnings.append("The provider reports its last speed-source refresh failed; response may be a cached last-good copy.")
    if freshness_age is not None and freshness_age > MAX_LIVE_FRESHNESS_AGE_SECONDS:
        warnings.append(
            f"Speed source_updated is {freshness_age} seconds old, beyond the {MAX_LIVE_FRESHNESS_AGE_SECONDS}-second review threshold."
        )
    rows: list[dict[str, Any]] = []
    ids: list[str] = []
    geometry_type_counts: Counter[str] = Counter()
    missing: Counter[str] = Counter()
    invalid_geometry_count = 0
    outside_radius_count = 0
    below_bus_threshold_count = 0
    bad_profiles = 0

    if payload.get("when") not in (None, "now"):
        issues.append(f"Response when value is {payload.get('when')!r}, expected 'now'.")
    now_window = payload.get("now_window_min")
    window_days = payload.get("window_days")
    if now_window is not None and now_window != 60:
        warnings.append(f"Documented last-hour window is 60 minutes; response reports {now_window!r}.")
    if window_days is not None and window_days != 7:
        warnings.append(f"Documented typical-speed window is 7 days; response reports {window_days!r}.")

    for index, feature in enumerate(features):
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            invalid_geometry_count += 1
            issues.append(f"Feature {index} is not a GeoJSON Feature.")
            continue
        props = feature.get("properties")
        if not isinstance(props, dict):
            props = {}
            issues.append(f"Feature {index} has no properties object.")
        geometry = feature.get("geometry")
        if not isinstance(geometry, dict):
            invalid_geometry_count += 1
            issues.append(f"Feature {index} has no geometry object.")
            continue
        geometry_type = str(geometry.get("type") or "missing")
        geometry_type_counts[geometry_type] += 1
        if geometry_type != "LineString":
            invalid_geometry_count += 1
            issues.append(f"Feature {index} geometry type is {geometry_type!r}, expected LineString.")
            continue
        distance_m, coordinate_count, invalid_coordinates = geometry_distance_metres(
            geometry, point["lon"], point["lat"]
        )
        if distance_m is None or coordinate_count < 2 or invalid_coordinates:
            invalid_geometry_count += 1
            issues.append(f"Feature {index} has invalid LineString coordinates.")
            continue
        if distance_m > RADIUS_METRES + 100:
            outside_radius_count += 1
            warnings.append(
                f"Road feature {props.get('id')!r} is {distance_m:.1f} m from the port reference point, outside the requested radius plus 100 m tolerance."
            )

        road_id = props.get("id")
        if not isinstance(road_id, str) or not road_id.strip():
            issues.append(f"Feature {index} has no stable road id.")
            road_id = None
        else:
            ids.append(road_id)

        buses = _integer(props.get("buses_last_hour"))
        if buses is None:
            missing["buses_last_hour"] += 1
        elif buses < MIN_BUSES:
            below_bus_threshold_count += 1
            warnings.append(
                f"Road {road_id or index} has {buses} buses, below requested min_buses={MIN_BUSES}."
            )

        required_fields = ("from_stop", "to_stop", "length_m", "speed_kmph_now")
        for name in required_fields:
            if props.get(name) in (None, ""):
                missing[name] += 1
        for name in ("speed_kmph_now", "speed_kmph_typical", "free_flow_kmph", "congestion", "length_m"):
            value = props.get(name)
            if value is not None and _number(value) is None:
                issues.append(f"Road {road_id or index} has a non-numeric {name}.")
        if _number(props.get("speed_kmph_now")) is not None and _number(props.get("speed_kmph_now")) < 0:
            issues.append(f"Road {road_id or index} has a negative current bus speed.")
        if _number(props.get("free_flow_kmph")) is not None and _number(props.get("free_flow_kmph")) <= 0:
            issues.append(f"Road {road_id or index} has a non-positive free-flow speed.")

        profile = props.get("typical_kmph_by_hour")
        profile_non_null = None
        if profile is not None:
            if not isinstance(profile, list) or len(profile) != 24:
                bad_profiles += 1
                issues.append(f"Road {road_id or index} typical_kmph_by_hour is not a 24-value array.")
            else:
                profile_non_null = sum(value is not None for value in profile)
                for value in profile:
                    if value is not None and (_number(value) is None or _number(value) < 0):
                        issues.append(f"Road {road_id or index} has an invalid hourly typical-speed value.")
                        break
        else:
            missing["typical_kmph_by_hour"] += 1

        rows.append({
            "road_id": road_id,
            "from_stop": props.get("from_stop"),
            "to_stop": props.get("to_stop"),
            "length_m": props.get("length_m"),
            "speed_kmph_now": props.get("speed_kmph_now"),
            "speed_kmph_typical": props.get("speed_kmph_typical"),
            "free_flow_kmph": props.get("free_flow_kmph"),
            "congestion": props.get("congestion"),
            "buses_last_hour": buses,
            "typical_hour": props.get("typical_hour"),
            "typical_profile_non_null_hours": profile_non_null,
            "typical_kmph_by_hour": json.dumps(profile, separators=(",", ":")) if isinstance(profile, list) else None,
            "distance_to_port_reference_m": round(distance_m, 1),
            "query_port": port_name,
        })

    duplicate_ids = sum(count - 1 for count in Counter(ids).values() if count > 1)
    if duplicate_ids:
        issues.append(f"{duplicate_ids} duplicate road id(s) found within the {port_name} query.")
    cap_reached = len(features) >= MAX_SPEED_FEATURES
    if cap_reached:
        warnings.append(
            f"Speed query reached its {MAX_SPEED_FEATURES}-feature limit; corridor completeness is unknown."
        )
    if not features:
        warnings.append(f"No MTC bus-speed road features were returned within {RADIUS_METRES} m of {port_name}.")
    if outside_radius_count:
        warnings.append(f"{outside_radius_count} feature(s) were beyond the query-radius tolerance.")
    if missing:
        warnings.append("Some documented speed fields were missing; inspect the missing-field counts.")

    status = "FAIL" if issues else ("CONDITIONAL" if warnings else "PASS")
    return {
        "status": status,
        "port": port_name,
        "feature_count": len(features),
        "valid_feature_count": len(rows),
        "invalid_geometry_count": invalid_geometry_count,
        "duplicate_road_id_count": duplicate_ids,
        "outside_radius_count": outside_radius_count,
        "below_bus_threshold_count": below_bus_threshold_count,
        "record_cap_reached": cap_reached,
        "query_completeness_known": not cap_reached,
        "missing_field_counts": dict(missing),
        "geometry_type_counts": dict(geometry_type_counts),
        "response_window": {
            "when": payload.get("when"),
            "hour_ist": payload.get("hour"),
            "now_window_min": now_window,
            "window_days": window_days,
            "count": payload.get("count"),
        },
        "freshness": freshness,
        "freshness_source_age_seconds": freshness_age,
        "quality_issues": issues,
        "warnings": warnings,
        "features": rows,
    }


def _geometry_coordinates_min_distance(
    geometry: Any,
    point: dict[str, float],
) -> tuple[float | None, int, int]:
    return geometry_distance_metres(geometry, point["lon"], point["lat"])


def analyse_alert_collection(
    payload: Any,
    port_name: str,
    collection_kind: str,
) -> dict[str, Any]:
    """Aggregate an alert response in memory without retaining alert records or text."""
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    features, issues = _feature_collection(payload, CITY_ID)
    if features is None:
        return {
            "status": "FAIL",
            "port": port_name,
            "collection_kind": collection_kind,
            "feature_count": 0,
            "quality_issues": issues,
            "warnings": [],
            "freshness": None,
        }

    point = PORTS[port_name]
    type_counts: Counter[str] = Counter()
    kind_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    geometry_counts: Counter[str] = Counter()
    missing: Counter[str] = Counter()
    distance_values: list[float] = []
    start_values: list[float] = []
    end_values: list[float] = []
    severity_values: list[float] = []
    invalid_geometry_count = 0
    text_present_count = 0
    source_url_present_count = 0
    place_present_count = 0
    route_ids_present_count = 0

    for index, feature in enumerate(features):
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            invalid_geometry_count += 1
            issues.append(f"Alert feature {index} is not a GeoJSON Feature.")
            continue
        props = feature.get("properties")
        if not isinstance(props, dict):
            props = {}
            issues.append(f"Alert feature {index} has no properties object.")
        geometry = feature.get("geometry")
        if isinstance(geometry, dict):
            geometry_counts[str(geometry.get("type") or "missing")] += 1
            distance_m, coordinate_count, invalid_coordinates = _geometry_coordinates_min_distance(
                geometry, point
            )
            if distance_m is not None:
                distance_values.append(distance_m)
            if not coordinate_count or invalid_coordinates:
                invalid_geometry_count += 1
        else:
            geometry_counts["missing"] += 1
            invalid_geometry_count += 1

        for field_name, counter in (
            ("type", type_counts),
            ("kind", kind_counts),
            ("status", status_counts),
        ):
            value = props.get(field_name)
            if value in (None, ""):
                missing[field_name] += 1
            else:
                counter[str(value)] += 1

        start = _number(props.get("start"))
        end = _number(props.get("end"))
        severity = _number(props.get("severity"))
        if start is None:
            missing["start"] += 1
        else:
            start_values.append(start)
        if end is None:
            missing["end"] += 1
        else:
            end_values.append(end)
        if severity is not None:
            severity_values.append(severity)
            if not (0.0 <= severity <= 1.0):
                issues.append(f"Alert feature {index} has severity outside the documented 0-1 range.")
        if start is not None and end is not None and end < start:
            issues.append(f"Alert feature {index} has an end time earlier than its start time.")

        text_present_count += bool(isinstance(props.get("text"), str) and props.get("text").strip())
        source_url_present_count += bool(isinstance(props.get("source_url"), str) and props.get("source_url").strip())
        place_present_count += bool(isinstance(props.get("place"), str) and props.get("place").strip())
        route_ids_present_count += bool(props.get("route_ids"))

        # Deliberately do not copy alert IDs, text, source URLs, or properties into output.
        for name in ("agency", "id", "text", "source_url", "place"):
            if name not in props or props.get(name) in (None, ""):
                if name in ("agency", "id"):
                    missing[name] += 1

    warnings: list[str] = []
    freshness = _freshness_summary(payload)
    freshness_age = _freshness_age_seconds(freshness)
    if freshness is None:
        warnings.append(f"{collection_kind} alert response did not expose the documented freshness block.")
    elif freshness.get("ok") is False:
        warnings.append(f"The provider reports its last {collection_kind} alert-source refresh failed; response may be a cached last-good copy.")
    if collection_kind == "active" and freshness_age is not None and freshness_age > MAX_LIVE_FRESHNESS_AGE_SECONDS:
        warnings.append(
            f"Active-alert source_updated is {freshness_age} seconds old, beyond the {MAX_LIVE_FRESHNESS_AGE_SECONDS}-second review threshold."
        )
    if not features:
        warnings.append(f"No {collection_kind} police alerts were returned near {port_name}.")
    if invalid_geometry_count:
        warnings.append(f"{invalid_geometry_count} alert feature(s) had missing or invalid geometry.")
    if collection_kind == "history":
        total = _integer(payload.get("total"))
        next_offset = payload.get("next_offset")
        page_limit = payload.get("limit")
        page_offset = payload.get("offset")
        page_incomplete = next_offset is not None or (total is not None and total > len(features))
    else:
        total = _integer(payload.get("count"))
        next_offset = None
        page_limit = payload.get("limit")
        page_offset = payload.get("offset")
        page_incomplete = False

    if page_incomplete:
        warnings.append(
            "Alert response is paginated/truncated; only the first bounded page is analysed."
        )
    if distance_values and max(distance_values) > RADIUS_METRES + 100:
        warnings.append(
            "One or more returned alert geometries lie beyond the requested radius plus 100 m tolerance."
        )

    return {
        "status": "FAIL" if issues else ("CONDITIONAL" if warnings else "PASS"),
        "port": port_name,
        "collection_kind": collection_kind,
        "feature_count": len(features),
        "reported_total": total,
        "page_limit": page_limit,
        "page_offset": page_offset,
        "next_offset_present": next_offset is not None,
        "page_incomplete": page_incomplete,
        "alert_type_counts": dict(sorted(type_counts.items())),
        "alert_kind_counts": dict(sorted(kind_counts.items())),
        "alert_status_counts": dict(sorted(status_counts.items())),
        "geometry_type_counts": dict(sorted(geometry_counts.items())),
        "missing_field_counts": dict(sorted(missing.items())),
        "features_with_place_count": place_present_count,
        "features_with_text_count": text_present_count,
        "features_with_source_url_count": source_url_present_count,
        "features_with_route_ids_count": route_ids_present_count,
        "geometry_distance_m": {
            "minimum": round(min(distance_values), 1) if distance_values else None,
            "maximum": round(max(distance_values), 1) if distance_values else None,
            "within_requested_radius_count": sum(value <= RADIUS_METRES + 100 for value in distance_values),
        },
        "event_start_range_utc": {
            "earliest": _epoch_seconds_to_utc(min(start_values)) if start_values else None,
            "latest": _epoch_seconds_to_utc(max(start_values)) if start_values else None,
        },
        "event_end_range_utc": {
            "earliest": _epoch_seconds_to_utc(min(end_values)) if end_values else None,
            "latest": _epoch_seconds_to_utc(max(end_values)) if end_values else None,
        },
        "severity_range": {
            "minimum": min(severity_values) if severity_values else None,
            "maximum": max(severity_values) if severity_values else None,
        },
        "freshness": freshness,
        "freshness_source_age_seconds": freshness_age,
        "quality_issues": issues,
        "warnings": warnings,
        "raw_alert_content_saved": False,
        "alert_ids_saved": False,
        "source_post_urls_saved": False,
    }


def merge_speed_rows(results: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate cross-port road IDs while retaining the circles that matched."""
    merged: dict[str, dict[str, Any]] = {}
    for port_name, result in results.items():
        for row in result.get("features", []):
            key = row.get("road_id")
            if not key:
                key = f"{port_name}:{row.get('from_stop')}:{row.get('to_stop')}:{row.get('distance_to_port_reference_m')}"
            if key not in merged:
                merged[key] = dict(row)
                merged[key]["matched_query_ports"] = [port_name]
            elif port_name not in merged[key]["matched_query_ports"]:
                merged[key]["matched_query_ports"].append(port_name)
    return list(merged.values())


def write_speed_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    fields = [
        "road_id", "from_stop", "to_stop", "length_m", "speed_kmph_now",
        "speed_kmph_typical", "free_flow_kmph", "congestion", "buses_last_hour",
        "typical_hour", "typical_profile_non_null_hours", "typical_kmph_by_hour",
        "distance_to_port_reference_m", "query_port", "matched_query_ports",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            output = dict(row)
            output["matched_query_ports"] = ";".join(row.get("matched_query_ports", []))
            writer.writerow(output)


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bounded, read-only Reclaim.city Chennai traffic feasibility probe."
    )
    parser.add_argument(
        "--show-plan",
        action="store_true",
        help="Print the request plan without making network requests.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_ROOT,
        help="Base output directory; a timestamped run folder is created inside it.",
    )
    args = parser.parse_args()

    plan = build_plan()
    print("SupplySentry2 | Reclaim.city Chennai traffic feasibility probe")
    print(f"Script version: {SCRIPT_VERSION}")
    print(f"Python: {sys.version.split()[0]}")
    if args.show_plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        print("\nNo network requests made.")
        return 0

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    since, until = build_history_window()
    output_dir = make_output_dir(args.output_dir, run_id)
    state = RequestState()

    summary: dict[str, Any] = {
        "source": "Reclaim.city Traffic API",
        "script_version": SCRIPT_VERSION,
        "run_id": run_id,
        "started_at_utc": started.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "history_window_ist": {"since_inclusive": since, "until_inclusive": until},
        "request_policy": plan["request_policy"],
        "endpoints": {
            "cities": CITIES_URL,
            "city_summary": f"{BASE_URL}/{CITY_ID}",
            "speeds": f"{BASE_URL}/{CITY_ID}/speeds",
            "active_alerts": f"{BASE_URL}/{CITY_ID}/alerts",
            "alert_history": f"{BASE_URL}/{CITY_ID}/alerts/history",
        },
        "attribution": {
            "bus_speed_data": BUS_SPEED_ATTRIBUTION,
            "bus_speed_license": "CC BY 4.0, as stated by Reclaim.city",
            "police_alert_terms": "Underlying police alert content remains source-owner material; no raw alert content is saved.",
        },
        "port_queries": {},
        "city_catalogue": None,
        "city_summary": None,
        "speed_queries": {},
        "active_alert_queries": {},
        "alert_history_queries": {},
        "unique_speed_road_count": 0,
        "request_log": state.request_log,
        "warnings": state.warnings,
        "errors": state.errors,
        "overall_status": "NOT_RUN",
        "technical_status": "NOT_RUN",
        "coverage_status": "NOT_ASSESSED",
        "usage_rights_status": "BUS_SPEEDS_CC_BY_4.0; POLICE_ALERT_REUSE_REQUIRES_SEPARATE_REVIEW",
        "raw_alert_content_saved": False,
    }

    print(f"Run ID: {run_id}")
    print(f"History window IST: {since} through {until}")
    print(f"Maximum requests: {MAX_REQUESTS}")
    print(f"Output: {output_dir}")

    catalogue_payload, catalogue_body = get_json("Chennai traffic city catalogue", "/cities", None, state)
    if catalogue_payload is not None:
        catalogue = analyse_city_catalogue(catalogue_payload)
        summary["city_catalogue"] = catalogue
        write_json(output_dir / "city_catalogue_chennai.json", catalogue)
        state.warnings.extend(catalogue.get("issues", []))
        state.warnings.extend(catalogue.get("warnings", []))
        if catalogue.get("status") == "FAIL" or not catalogue.get("city_found"):
            state.errors.extend(catalogue.get("issues", []))
    else:
        summary["city_catalogue"] = {"status": "REQUEST_FAILED"}

    catalogue_ok = bool(
        catalogue_payload is not None
        and isinstance(summary["city_catalogue"], dict)
        and summary["city_catalogue"].get("city_found")
    )
    flags = summary["city_catalogue"].get("dataset_flags", {}) if catalogue_ok else {}

    if catalogue_ok and not state.stopped:
        city_payload, _ = get_json("Chennai traffic source summary", f"/{CITY_ID}", None, state)
        if city_payload is not None:
            summary["city_summary"] = analyse_city_summary(city_payload)
            if summary["city_summary"].get("issues"):
                state.warnings.extend(summary["city_summary"]["issues"])
            write_json(output_dir / "city_summary.json", summary["city_summary"])
        else:
            summary["city_summary"] = {"status": "REQUEST_FAILED"}

    # Speeds: one current-hour sample per pilot port. Typical comparison fields
    # and the 24-hour profile are returned in the same response.
    speed_results: dict[str, dict[str, Any]] = {}
    if flags.get("speeds") is True and not state.stopped:
        for port_name in PORTS:
            if state.stopped:
                break
            payload, body = get_json(
                f"{port_name} MTC bus speeds",
                f"/{CITY_ID}/speeds",
                build_speed_params(port_name),
                state,
            )
            if payload is None:
                summary["speed_queries"][port_name] = {"status": "REQUEST_FAILED"}
                continue
            result = analyse_speed_collection(payload, port_name)
            speed_results[port_name] = result
            summary["speed_queries"][port_name] = {
                key: value for key, value in result.items() if key != "features"
            }
            state.warnings.extend(result.get("warnings", []))
            state.errors.extend(result.get("quality_issues", []))
            # Bus-speed data are licensed CC BY 4.0 with attribution.
            raw_name = "raw_speed_chennai.geojson" if port_name == "Chennai Port" else "raw_speed_kamarajar.geojson"
            raw_path = output_dir / raw_name
            if body is not None:
                raw_path.write_bytes(body)
                summary["speed_queries"][port_name]["raw_file"] = {
                    "path": str(raw_path),
                    "bytes": len(body),
                    "sha256": hashlib.sha256(body).hexdigest(),
                    "license": "CC BY 4.0",
                }

    merged_speed_rows = merge_speed_rows(speed_results)
    summary["unique_speed_road_count"] = len(merged_speed_rows)
    if merged_speed_rows:
        csv_path = output_dir / "bus_speeds.csv"
        write_speed_csv(csv_path, merged_speed_rows)
        summary["bus_speeds_csv"] = {"path": str(csv_path), "rows": len(merged_speed_rows)}

    # Police alerts: inspect in memory and retain only counts/quality summaries.
    if flags.get("alerts") is True and not state.stopped:
        for port_name in PORTS:
            if state.stopped:
                break
            payload, _ = get_json(
                f"{port_name} active police alerts",
                f"/{CITY_ID}/alerts",
                build_active_alert_params(port_name),
                state,
            )
            if payload is None:
                summary["active_alert_queries"][port_name] = {"status": "REQUEST_FAILED"}
                continue
            result = analyse_alert_collection(payload, port_name, "active")
            summary["active_alert_queries"][port_name] = result
            state.warnings.extend(result.get("warnings", []))
            state.errors.extend(result.get("quality_issues", []))

        for port_name in PORTS:
            if state.stopped:
                break
            payload, _ = get_json(
                f"{port_name} 30-day police alert history",
                f"/{CITY_ID}/alerts/history",
                build_history_params(port_name, since, until),
                state,
            )
            if payload is None:
                summary["alert_history_queries"][port_name] = {"status": "REQUEST_FAILED"}
                continue
            result = analyse_alert_collection(payload, port_name, "history")
            summary["alert_history_queries"][port_name] = result
            state.warnings.extend(result.get("warnings", []))
            state.errors.extend(result.get("quality_issues", []))
    else:
        summary["warnings"].append("Chennai alerts are not advertised by the city catalogue or requests were stopped before alert tests.")

    # Preserve compact city-level freshness only; no alert text or records are retained.
    summary["finished_at_utc"] = utc_now()
    summary["request_count"] = len(state.request_log)
    summary["requests_within_cap"] = summary["request_count"] <= MAX_REQUESTS

    speed_query_names = list(PORTS)
    queried_speed_names = [name for name in speed_query_names if name in speed_results]
    speed_responses_valid = (
        flags.get("speeds") is True
        and len(queried_speed_names) == len(PORTS)
        and all(result.get("status") != "FAIL" for result in speed_results.values())
    )
    speed_records_by_port = {
        name: speed_results.get(name, {}).get("feature_count", 0)
        for name in PORTS
    }
    if speed_responses_valid and all(count > 0 for count in speed_records_by_port.values()):
        summary["coverage_status"] = "BUS_SPEED_RECORDS_FOUND_AROUND_BOTH_PORT_REFERENCE_POINTS"
    elif speed_responses_valid:
        summary["coverage_status"] = "NO_BUS_SPEED_COVERAGE_FOR_AT_LEAST_ONE_PORT_SNAPSHOT"
    else:
        summary["coverage_status"] = "INCOMPLETE_OR_UNAVAILABLE"

    request_failures = [
        entry for entry in state.request_log
        if entry.get("outcome") not in ("JSON_PARSED",)
    ]
    structural_failures = bool(state.errors)
    if state.stopped and any(entry.get("http_status") in (401, 403, 429, 503) for entry in state.request_log):
        summary["technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
    elif request_failures or structural_failures:
        summary["technical_status"] = "CONDITIONAL"
    else:
        summary["technical_status"] = "PASS"

    # Usage rights for bus-speed measurements and police alerts are separate.
    has_truncated_speed = any(
        result.get("record_cap_reached") for result in speed_results.values()
    )
    has_truncated_alerts = any(
        result.get("page_incomplete")
        for group in (summary["active_alert_queries"], summary["alert_history_queries"])
        for result in group.values() if isinstance(result, dict)
    )
    if summary["technical_status"] == "PASS" and summary["coverage_status"] == "BUS_SPEED_RECORDS_FOUND_AROUND_BOTH_PORT_REFERENCE_POINTS" and not has_truncated_speed and not has_truncated_alerts:
        summary["overall_status"] = "CONDITIONAL_TECHNICAL_SCREEN_PASS_RIGHTS_REVIEW_OPEN"
    elif summary["technical_status"] == "BLOCKED_ACCESS_OR_RATE_LIMIT":
        summary["overall_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
    else:
        summary["overall_status"] = "CONDITIONAL_COVERAGE_OR_DATA_QUALITY_REVIEW"

    summary["limitations"] = [
        "MTC speed data are bus observations, not truck/car speeds or freight travel times.",
        "The two search centres are project port reference coordinates, not verified gate coordinates.",
        "A road line within 5 km of a reference point is not proof that it connects to the port gate or is used by freight vehicles.",
        "Police alerts are source-owner content derived from official police publications; no raw alert content, IDs or post URLs are saved.",
        "No separate permission for storing/republishing police alert content is inferred from the bus-speed CC BY 4.0 licence.",
        "Chennai official congestion hotspots and camera datasets are not listed by the current city catalogue and were not queried.",
        "Traffic API responses are cached; this one-time test is not a freshness/repeatability study or a continuous feed monitor.",
        "An empty alert or speed result is limited to the tested radius and time window.",
    ]

    summary_path = output_dir / "summary.json"
    write_json(summary_path, summary)

    print("\n===== FINAL SUMMARY =====")
    print(f"Requests: {summary['request_count']}/{MAX_REQUESTS}")
    print(f"Technical status: {summary['technical_status']}")
    print(f"Coverage status: {summary['coverage_status']}")
    print(f"Overall status: {summary['overall_status']}")
    print(f"Unique bus-speed road IDs: {summary['unique_speed_road_count']}")
    for port_name in PORTS:
        speed_result = summary["speed_queries"].get(port_name, {})
        active_result = summary["active_alert_queries"].get(port_name, {})
        history_result = summary["alert_history_queries"].get(port_name, {})
        print(
            f"{port_name}: speed features={speed_result.get('feature_count', 'NOT RUN')} | "
            f"active alerts={active_result.get('feature_count', 'NOT RUN')} | "
            f"30-day history={history_result.get('feature_count', 'NOT RUN')}"
        )
    for warning in summary["warnings"]:
        print(f"Warning: {warning}")
    for error in summary["errors"]:
        print(f"Review: {error}")
    print(f"Summary: {summary_path}")
    print(f"Output: {output_dir}")
    print("Bus speeds are MTC bus observations, not freight-truck speeds.")
    print("Police alert text/IDs/source-post URLs were analysed in memory only and were not saved.")
    return 0 if summary["technical_status"] in ("PASS", "CONDITIONAL") else 1


if __name__ == "__main__":
    raise SystemExit(main())
