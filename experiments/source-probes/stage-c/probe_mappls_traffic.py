#!/usr/bin/env python3
r"""Permission-aware, bounded Mappls World traffic feasibility probe.

Run from repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_mappls_traffic.py --show-plan

A live check requires a Mappls World key in MAPPLS_WORLD_API_KEY and both
--run-live and --confirm-mappls-world-test-rights. This uses the Mappls World
Platform API (api.mappls.world), not the separate Mappls India Maps SDK.

No responses or derived traffic records are written to disk. Current API
reference pages state these endpoints send no Cache-Control header, so their
answers are not cacheable under the published acceptable-use rules.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

BASE_URL = "https://api.mappls.world/v1"
MAX_REQUESTS = 5
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
TIMEOUT_SECONDS = 25
FLOW_LIMIT = 200
PAUSE_SECONDS = 0.25
USER_AGENT = "SupplySentry2-StageC-Feasibility/1.0 (academic research)"
PORT_POINTS = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.3500000),
}
KNOWN_STATUSES = {"live", "scheduled", "estimated", "stale", "unavailable"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def bbox_for_port(lat: float, lon: float, half_width_km: float = 3.0) -> str:
    """Build a small WGS84 envelope around a project reference point."""
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Invalid port reference coordinate.")
    if not (0 < half_width_km <= 3.0):
        raise ValueError("half_width_km must be in (0, 3].")
    dlat = half_width_km / 110.574
    cosine = max(0.01, math.cos(math.radians(lat)))
    dlon = half_width_km / (111.320 * cosine)
    return ",".join(f"{value:.6f}" for value in (lon - dlon, lat - dlat, lon + dlon, lat + dlat))


def build_plan() -> dict:
    requests = [{
        "name": "Mappls World coverage catalogue",
        "method": "GET",
        "url": f"{BASE_URL}/coverage",
        "query": {},
        "purpose": "Inspect the provisioned traffic.speeds dataset state and published coverage bounds.",
    }]
    for port, (lat, lon) in PORT_POINTS.items():
        bbox = bbox_for_port(lat, lon)
        requests.extend([
            {
                "name": f"{port} traffic flow",
                "method": "GET",
                "url": f"{BASE_URL}/live/traffic/flow",
                "query": {"bbox": bbox, "limit": FLOW_LIMIT},
                "purpose": "Classify the returned road traffic as measured, stale, scheduled, estimated or unavailable.",
            },
            {
                "name": f"{port} traffic incidents",
                "method": "GET",
                "url": f"{BASE_URL}/live/incidents",
                "query": {"bbox": bbox, "limit": 100},
                "purpose": "Distinguish an active incident feed with zero events from no ingested feed.",
            },
        ])
    return {
        "source": "Mappls World Platform traffic",
        "api_base": BASE_URL,
        "maximum_requests": MAX_REQUESTS,
        "plan_mode_network_requests": 0,
        "requests": requests,
        "request_policy": {
            "sequential": True,
            "automatic_retries": False,
            "pagination": False,
            "redirects": False,
            "timeout_seconds": TIMEOUT_SECONDS,
            "maximum_response_bytes": MAX_RESPONSE_BYTES,
            "flow_limit": FLOW_LIMIT,
            "incident_limit_per_port": 100,
            "api_key_header": "X-Mappls-Key",
            "api_key_environment_variable": "MAPPLS_WORLD_API_KEY",
            "database_changes": False,
            "response_files_written": False,
        },
        "interpretation_guardrails": [
            "This is Mappls World Platform, not the classic Mappls India Maps SDK traffic overlay or route_eta product.",
            "status=live plus estimated=false and road Mappls IDs is the only measured-live candidate.",
            "status=stale is previously measured but not current; status=estimated is modelled typical traffic; status=scheduled is timetable-derived; unavailable is no feed/data.",
            "A live incident feed with an empty items array is not equivalent to status=unavailable.",
            "The coverage documentation's current public example labels traffic.speeds as estimated; this does not establish Chennai or port-area status.",
            "Chennai Port and Kamarajar Port are queried separately using project reference points, not surveyed port gates or freight-route geometry.",
            "No Cache-Control header is documented for these endpoints; the probe does not save responses or derived records.",
            "The Mappls World terms restrict retention, redistribution and using API data to build another map/search/routing product; obtain written clarification before SupplySentry integration.",
        ],
        "documented_limits": {
            "free_plan_requests_per_month_per_project": 50000,
            "free_plan_requests_per_minute_per_key": 60,
            "bbox_max_degrees_per_side": 3,
            "traffic_freshness_window_minutes": 10,
        },
    }


def _valid_coordinate(lat, lon) -> bool:
    return (
        isinstance(lat, (int, float)) and not isinstance(lat, bool)
        and isinstance(lon, (int, float)) and not isinstance(lon, bool)
        and math.isfinite(lat) and math.isfinite(lon)
        and -90 <= lat <= 90 and -180 <= lon <= 180
    )


def _valid_utc_timestamp(value) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except ValueError:
        return False


def find_traffic_dataset(payload) -> dict:
    """Find traffic.speeds without retaining unrelated coverage response content."""
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "Coverage response is not a JSON object."}
    matches = []

    def walk(value):
        if isinstance(value, dict):
            if value.get("key") == "traffic.speeds":
                matches.append(value)
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(payload)
    if not matches:
        return {"status": "CONDITIONAL", "reason": "traffic.speeds dataset entry was not found."}
    entry = matches[0]
    status = entry.get("status")
    if status not in KNOWN_STATUSES:
        return {"status": "CONDITIONAL", "reason": "traffic.speeds has an unknown or missing status."}
    return {
        "status": "PASS",
        "dataset_status": status,
        "updated_at_present": _valid_utc_timestamp(entry.get("updatedAt")),
        "bounds_present": isinstance(entry.get("bounds"), list) and len(entry["bounds"]) == 4,
    }


def inspect_flow(payload, bbox: str) -> dict:
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "Flow response is not a JSON object."}
    status = payload.get("status")
    if status not in KNOWN_STATUSES:
        return {"status": "FAIL", "reason": "Missing or unrecognized flow status."}
    items = payload.get("items")
    if not isinstance(items, list):
        return {"status": "FAIL", "reason": "Flow response does not contain an items array."}
    estimated = payload.get("estimated")
    if status in {"live", "stale"} and estimated is not False:
        return {
            "status": "CONDITIONAL",
            "reason": "Measured status did not explicitly declare estimated=false.",
            "provider_status": status,
        }
    if status == "estimated" and estimated is not True:
        return {"status": "CONDITIONAL", "reason": "Estimated status did not explicitly declare estimated=true."}
    if status == "unavailable" and items:
        return {"status": "FAIL", "reason": "Unavailable response unexpectedly contains items."}

    min_lon, min_lat, max_lon, max_lat = (float(x) for x in bbox.split(","))
    valid_speed = valid_location = within_bbox = segment_ids = item_timestamps = malformed = 0
    for item in items:
        if not isinstance(item, dict):
            malformed += 1
            continue
        speed = item.get("speedKmh")
        if (isinstance(speed, (int, float)) and not isinstance(speed, bool)
                and math.isfinite(speed) and 0 <= speed <= 250):
            valid_speed += 1
        location = item.get("location")
        if isinstance(location, dict) and _valid_coordinate(location.get("lat"), location.get("lng")):
            valid_location += 1
            if min_lat <= location["lat"] <= max_lat and min_lon <= location["lng"] <= max_lon:
                within_bbox += 1
        if isinstance(item.get("mid"), str) and item["mid"].strip():
            segment_ids += 1
        if _valid_utc_timestamp(item.get("updatedAt")):
            item_timestamps += 1

    issues = []
    if malformed:
        issues.append("One or more items were not objects.")
    if items and valid_speed != len(items):
        issues.append("Some items have missing or out-of-range speedKmh values.")
    if items and valid_location != len(items):
        issues.append("Some items have invalid or missing WGS84 locations.")
    if items and within_bbox != len(items):
        issues.append("Some returned item locations fall outside the requested bbox.")
    if status in {"live", "stale"} and items and segment_ids != len(items):
        issues.append("Some measured rows lack a road-segment Mappls ID.")

    if status == "live":
        data_class = "MEASURED_LIVE_CANDIDATE"
    elif status == "stale":
        data_class = "STALE_MEASURED_DATA"
    elif status == "estimated":
        data_class = "ESTIMATED_ONLY"
    elif status == "scheduled":
        data_class = "SCHEDULED_DATA"
    else:
        data_class = "NO_DATA"

    if status == "unavailable":
        result_status = "NO_DATA"
    elif status == "live" and items and not issues:
        result_status = "PASS"
    else:
        result_status = "CONDITIONAL"

    return {
        "status": result_status,
        "data_class": data_class,
        "provider_status": status,
        "estimated": estimated,
        "item_count": len(items),
        "valid_speed_count": valid_speed,
        "valid_location_count": valid_location,
        "within_bbox_count": within_bbox,
        "road_segment_id_count": segment_ids,
        "item_timestamp_count": item_timestamps,
        "response_updated_at_valid": _valid_utc_timestamp(payload.get("updatedAt")),
        "source_present": isinstance(payload.get("source"), str),
        "issues": issues,
        "feature_limit_reached": len(items) >= FLOW_LIMIT,
    }


def inspect_incidents(payload) -> dict:
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "Incident response is not a JSON object."}
    status = payload.get("status")
    items = payload.get("items")
    if status not in KNOWN_STATUSES or not isinstance(items, list):
        return {"status": "FAIL", "reason": "Incident response lacks a recognized status or items array."}
    if status == "unavailable" and items:
        return {"status": "FAIL", "reason": "Unavailable incident response unexpectedly contains items."}
    field_counts = {field: 0 for field in ("id", "kind", "type", "severity", "startedAt", "endsAt", "updatedAt")}
    valid_locations = malformed = 0
    for item in items:
        if not isinstance(item, dict):
            malformed += 1
            continue
        for field in field_counts:
            if item.get(field) not in (None, ""):
                field_counts[field] += 1
        location = item.get("location")
        if isinstance(location, dict) and _valid_coordinate(location.get("lat"), location.get("lng")):
            valid_locations += 1

    if status == "unavailable":
        interpretation = "NO_INCIDENT_FEED"
    elif status == "live" and not items:
        interpretation = "LIVE_FEED_NO_EVENTS"
    elif status == "live":
        interpretation = "LIVE_INCIDENTS_RETURNED"
    elif status == "stale":
        interpretation = "STALE_INCIDENT_FEED"
    elif status == "estimated":
        interpretation = "ESTIMATED_INCIDENT_DATA"
    else:
        interpretation = "SCHEDULED_INCIDENT_DATA"

    quality_issues = []
    if malformed:
        quality_issues.append("Malformed incident entries were returned.")
    if items and valid_locations != len(items):
        quality_issues.append("Some incidents have missing or invalid coordinates.")
    return {
        "status": "PASS" if status == "live" and not quality_issues else "CONDITIONAL",
        "provider_status": status,
        "interpretation": interpretation,
        "incident_count": len(items),
        "valid_location_count": valid_locations,
        "field_presence_counts": field_counts,
        "malformed_item_count": malformed,
        "response_updated_at_valid": _valid_utc_timestamp(payload.get("updatedAt")),
        "quality_issues": quality_issues,
    }


def request_json(name: str, url: str, params: dict, api_key: str):
    query = urlencode(params)
    full_url = f"{url}?{query}" if query else url
    request = Request(
        full_url,
        headers={
            "X-Mappls-Key": api_key,
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="GET",
    )
    started = time.monotonic()
    opener = build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            body = response.read(MAX_RESPONSE_BYTES + 1)
            headers = response.headers
    except HTTPError as exc:
        status = exc.code
        body = exc.read(MAX_RESPONSE_BYTES + 1)
        headers = exc.headers
    except (URLError, TimeoutError, OSError) as exc:
        return {
            "name": name, "http_status": None,
            "error": f"{type(exc).__name__}: {exc}",
            "elapsed_seconds": round(time.monotonic() - started, 3),
        }, None

    log = {
        "name": name,
        "http_status": status,
        "content_type": headers.get("Content-Type"),
        "cache_control_present": bool(headers.get("Cache-Control")),
        "date_header_present": bool(headers.get("Date")),
        "response_bytes": len(body),
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    if len(body) > MAX_RESPONSE_BYTES:
        log["error"] = "Response exceeded the 2 MiB cap."
        return log, None
    try:
        payload = json.loads(body.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = None
    return log, payload if isinstance(payload, dict) else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show-plan", action="store_true", help="Print the plan without network requests.")
    parser.add_argument("--run-live", action="store_true", help="Run the five-request bounded live check.")
    parser.add_argument("--confirm-mappls-world-test-rights", action="store_true",
                        help="Confirm you reviewed the current Mappls World terms and have permission for this transient test.")
    args = parser.parse_args()
    plan = build_plan()
    if args.show_plan:
        print(json.dumps(plan, indent=2))
        return 0
    if not args.run_live:
        print("PLAN_ONLY: use --show-plan to inspect the bounded plan; no requests were made.")
        return 0
    if not args.confirm_mappls_world_test_rights:
        print("BLOCKED_TERMS_NOT_CONFIRMED: no request made. Review Mappls World terms and confirm transient test use.")
        return 2
    api_key = os.environ.get("MAPPLS_WORLD_API_KEY", "").strip()
    if not api_key:
        print("BLOCKED_MISSING_API_KEY: set MAPPLS_WORLD_API_KEY in this PowerShell session.")
        return 2

    jobs = [("coverage", f"{BASE_URL}/coverage", {})]
    for port, (lat, lon) in PORT_POINTS.items():
        bbox = bbox_for_port(lat, lon)
        jobs.extend([
            (f"{port} traffic_flow", f"{BASE_URL}/live/traffic/flow",
             {"bbox": bbox, "limit": FLOW_LIMIT}),
            (f"{port} incidents", f"{BASE_URL}/live/incidents",
             {"bbox": bbox, "limit": 100}),
        ])

    output = {
        "source": "Mappls World Platform traffic",
        "started_at_utc": utc_now(),
        "maximum_requests": MAX_REQUESTS,
        "requests": [],
        "results": {},
        "overall_status": None,
        "storage_note": "No API response, traffic record, ID, coordinate, description or derived record was written to disk.",
    }
    for name, url, params in jobs:
        log, payload = request_json(name, url, params, api_key)
        output["requests"].append(log)
        if log.get("http_status") in {401, 403, 429}:
            output["results"][name] = {"status": "BLOCKED_ACCESS_OR_RATE_LIMIT"}
            break
        if log.get("http_status") != 200 or payload is None:
            output["results"][name] = {"status": "REQUEST_OR_JSON_FAILURE"}
            continue
        if name == "coverage":
            output["results"][name] = find_traffic_dataset(payload)
        elif name.endswith("traffic_flow"):
            port = name.removesuffix(" traffic_flow")
            output["results"][name] = inspect_flow(payload, bbox_for_port(*PORT_POINTS[port]))
        else:
            output["results"][name] = inspect_incidents(payload)
        time.sleep(PAUSE_SECONDS)

    flow_results = [v for k, v in output["results"].items() if k.endswith("traffic_flow")]
    measured = any(v.get("data_class") == "MEASURED_LIVE_CANDIDATE" for v in flow_results)
    estimated_or_empty = any(v.get("data_class") in {"ESTIMATED_ONLY", "NO_DATA"} for v in flow_results)
    if any(v.get("status") == "BLOCKED_ACCESS_OR_RATE_LIMIT" for v in output["results"].values()):
        overall = "BLOCKED_ACCESS_OR_RATE_LIMIT"
    elif measured:
        overall = "MEASURED_TRAFFIC_RETURNED_AT_LEAST_ONE_PORT"
    elif estimated_or_empty:
        overall = "NO_MEASURED_TRAFFIC_IN_TESTED_PORT_AREAS"
    else:
        overall = "CONDITIONAL_REVIEW"
    output["overall_status"] = overall
    output["finished_at_utc"] = utc_now()
    output["request_count"] = len(output["requests"])
    output["within_request_cap"] = output["request_count"] <= MAX_REQUESTS
    print(json.dumps(output, indent=2, ensure_ascii=False))
    print("Interpretation reminder: one live traffic sample is not proof of port-gate or freight-route coverage.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
