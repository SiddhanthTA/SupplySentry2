#!/usr/bin/env python3
"""Bounded D2-B Reclaim.city road-speed follow-up.

The existing Stage C query used a project-side 250-feature cap. This follow-up
uses the API's documented default limit (5,000) once per pilot reference point
so we can see whether the earlier Chennai sample was truncated by our own cap.
It queries only bus speeds. It does not request police alerts or raw bus GPS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

VERSION = "1.0.1"
BASE_URL = "https://api.reclaim.city/traffic/v1"
CITY_ID = "chennai"
MAX_REQUESTS = 2
LIMIT = 5000  # Documented API default, not a confirmed provider maximum.
RADIUS_METRES = 5000
MIN_BUSES = 3
TIMEOUT_SECONDS = 35
MAX_RESPONSE_BYTES = 24 * 1024 * 1024
PAUSE_SECONDS = 0.5
USER_AGENT = (
    "SupplySentry2-D2B-ReclaimCity/1.0 "
    "(bounded academic source evaluation; https://github.com/SiddhanthTA/SupplySentry2)"
)
OUTPUT_ROOT = Path("data/source-experiments/stage-d/d2-b-road/reclaim-followup")
PORTS = {
    "Chennai Port": {"lat": 13.1012056, "lon": 80.2967783},
    "Kamarajar Port": {"lat": 13.2583333, "lon": 80.3500000},
}
REQUIRED_PROPERTIES = (
    "id", "from_stop", "to_stop", "length_m", "speed_kmph_now",
    "speed_kmph_typical", "free_flow_kmph", "congestion", "buses_last_hour",
    "typical_hour", "typical_kmph_by_hour",
)
NUMERIC_PROPERTIES = (
    "length_m", "speed_kmph_now", "speed_kmph_typical", "free_flow_kmph",
    "congestion", "buses_last_hour", "typical_hour",
)


class SameHostHTTPSRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != "https" or target.hostname != "api.reclaim.city":
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def build_query(port_name: str) -> dict[str, str]:
    if port_name not in PORTS:
        raise ValueError(f"Unknown pilot port: {port_name}")
    point = PORTS[port_name]
    return {
        "when": "now", "min_buses": str(MIN_BUSES), "profile": "1",
        "lat": f"{point['lat']:.7f}", "lon": f"{point['lon']:.7f}",
        "radius": str(RADIUS_METRES), "limit": str(LIMIT),
    }


def build_plan() -> dict:
    requests = [{
        "name": f"{port_name} expanded MTC bus-speed query",
        "method": "GET", "url": f"{BASE_URL}/{CITY_ID}/speeds",
        "query": build_query(port_name),
        "purpose": "Check whether the earlier local 250-feature cap truncated the result.",
    } for port_name in PORTS]
    return {
        "source": "Reclaim.city Traffic API, Chennai MTC bus-speed observations",
        "official_documentation": "https://api.reclaim.city/docs/#traffic",
        "openapi": "https://api.reclaim.city/traffic/v1/openapi.json",
        "api_base": BASE_URL, "maximum_requests": MAX_REQUESTS,
        "plan_mode_network_requests": 0, "requests": requests,
        "request_policy": {
            "sequential": True, "automatic_retries": False, "pagination": False,
            "api_key": False, "timeout_seconds": TIMEOUT_SECONDS,
            "maximum_response_bytes": MAX_RESPONSE_BYTES,
            "inter_request_pause_seconds": PAUSE_SECONDS,
            "city": CITY_ID, "radius_m": RADIUS_METRES,
            "minimum_buses_last_hour": MIN_BUSES,
            "response_limit": LIMIT,
            "limit_semantics": "Documented API default; not a provider maximum or completeness guarantee.",
            "database_connections": 0,
            "police_alert_endpoints_requested": False,
        },
        "storage_and_rights": {
            "bus_speed_measurements": "Reclaim.city states its own Traffic API bus-speed measurements are CC BY 4.0 and may be saved and republished with attribution.",
            "attribution": "MTC bus-speed measurements via reclaim.city; CC BY 4.0. https://api.reclaim.city/docs/",
            "police_alerts": "Not requested. Underlying police alerts remain source-owner material and require separate permission.",
        },
        "interpretation_guardrails": [
            "These are MTC bus observations, not freight-truck, car or shipment travel speeds.",
            "Bus speeds include stops and signal delays and are a traffic-context proxy only.",
            "If exactly 5,000 features are returned, completeness remains unknown because this probe does not paginate.",
            "min_buses=3 follows the provider's recommendation for a firmer estimate; it excludes roads with fewer observations.",
            "The 5 km circles are centred on project reference coordinates, not verified port gates or truck routes.",
            "The existing Chennai catalogue bbox ends at the Kamarajar reference longitude; the Kamarajar 5 km query circle extends beyond that advertised bbox, so do not treat the circle as complete coverage.",
            "Roads near a reference point are not proven to connect to a port gate or carry freight.",
            "Only bus-speed records are saved; no raw positions, police alerts, alert IDs, text or source-post URLs are requested or saved.",
            "Provider documentation contains different cache descriptions; this is one bounded retrieval, not a polling loop.",
        ],
    }


def _number(value):
    if value is None or isinstance(value, bool) or value == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def _valid_coordinate(lon, lat) -> bool:
    return (
        isinstance(lon, (int, float)) and not isinstance(lon, bool)
        and isinstance(lat, (int, float)) and not isinstance(lat, bool)
        and math.isfinite(lon) and math.isfinite(lat)
        and -180 <= lon <= 180 and -90 <= lat <= 90
    )


def inspect_speed_payload(payload: object, port_name: str) -> dict:
    if not isinstance(payload, dict):
        return {"status": "FAIL", "issues": ["Response root is not a JSON object."]}
    issues = []
    if payload.get("type") != "FeatureCollection":
        issues.append("Response type is not FeatureCollection.")
    if payload.get("city") != CITY_ID:
        issues.append(f"Response city is not {CITY_ID!r}.")
    features = payload.get("features")
    if not isinstance(features, list):
        return {"status": "FAIL", "port": port_name,
                "issues": issues + ["Response does not contain a features array."]}

    geometry_types: dict[str, int] = {}
    property_counts = {field: 0 for field in REQUIRED_PROPERTIES}
    invalid_numeric = {field: 0 for field in NUMERIC_PROPERTIES}
    valid_lines = 0
    invalid_features = 0
    ids = []
    for feature in features:
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            invalid_features += 1
            continue
        props = feature.get("properties")
        if not isinstance(props, dict):
            invalid_features += 1
            continue
        for field in REQUIRED_PROPERTIES:
            value = props.get(field)
            if value is not None and value != "":
                property_counts[field] += 1
        for field in NUMERIC_PROPERTIES:
            if props.get(field) not in (None, "") and _number(props.get(field)) is None:
                invalid_numeric[field] += 1
        road_id = props.get("id") or feature.get("id")
        if isinstance(road_id, str) and road_id.strip():
            ids.append(road_id.strip())
        geometry = feature.get("geometry")
        geometry_type = geometry.get("type") if isinstance(geometry, dict) else "MISSING"
        geometry_types[geometry_type or "MISSING"] = geometry_types.get(geometry_type or "MISSING", 0) + 1
        coords = geometry.get("coordinates") if isinstance(geometry, dict) else None
        if geometry_type == "LineString" and isinstance(coords, list) and len(coords) >= 2:
            if all(isinstance(pair, (list, tuple)) and len(pair) >= 2
                   and _valid_coordinate(pair[0], pair[1]) for pair in coords):
                valid_lines += 1

    if invalid_features:
        issues.append("One or more feature entries have an invalid Feature/properties structure.")
    if features and valid_lines != len(features):
        issues.append("Some returned features do not have a valid LineString geometry.")
    if features and any(invalid_numeric.values()):
        issues.append("One or more non-empty numeric properties contain invalid values.")
    if features and property_counts["id"] != len(features):
        issues.append("One or more road features lack a provider road ID property.")
    duplicate_ids = len(ids) - len(set(ids))
    if duplicate_ids:
        issues.append("Duplicate road IDs were found within the response.")

    freshness = payload.get("freshness") if isinstance(payload.get("freshness"), dict) else {}
    profile_lengths = []
    profile_invalid_values = 0
    for feature in features:
        props = feature.get("properties", {}) if isinstance(feature, dict) else {}
        profile = props.get("typical_kmph_by_hour") if isinstance(props, dict) else None
        if isinstance(profile, list):
            profile_lengths.append(len(profile))
            profile_invalid_values += sum(1 for value in profile if value is not None and _number(value) is None)
    if profile_lengths and any(length != 24 for length in profile_lengths):
        issues.append("One or more hourly typical-speed profiles do not contain 24 values.")
    if profile_invalid_values:
        issues.append("One or more hourly profiles contain non-numeric non-null values.")

    if not features:
        issues.append("The query returned no features; coverage for this point/time was not demonstrated.")
    count_reported = payload.get("count")
    status = "PASS" if not issues else "CONDITIONAL"
    return {
        "status": status, "port": port_name, "city": payload.get("city"),
        "when": payload.get("when"), "window_days": payload.get("window_days"),
        "now_window_min": payload.get("now_window_min"), "hour": payload.get("hour"),
        "feature_count": len(features), "count_reported": count_reported,
        "reported_count_matches_features": count_reported == len(features) if count_reported is not None else None,
        "valid_linestring_feature_count": valid_lines,
        "invalid_feature_count": invalid_features,
        "unique_road_id_count": len(set(ids)), "duplicate_road_id_count": duplicate_ids,
        "geometry_type_counts": geometry_types,
        "property_presence_counts": property_counts,
        "invalid_numeric_property_counts": invalid_numeric,
        "hourly_profile_count": len(profile_lengths),
        "hourly_profiles_with_24_values": sum(length == 24 for length in profile_lengths),
        "hourly_profile_invalid_value_count": profile_invalid_values,
        "freshness": {key: freshness.get(key) for key in ("source_updated", "fetched", "ok") if key in freshness},
        "query_limit": LIMIT, "record_limit_reached": len(features) >= LIMIT,
        "issues": issues,
        "interpretation": "Observed MTC bus speeds; not freight-truck speeds.",
    }


def request_json(port_name: str, api_params: dict[str, str]) -> tuple[dict, dict | None, bytes | None]:
    url = f"{BASE_URL}/{CITY_ID}/speeds?{urlencode(api_params)}"
    request = Request(url, headers={
        "Accept": "application/geo+json, application/json",
        "User-Agent": USER_AGENT,
    }, method="GET")
    started = time.monotonic()
    opener = build_opener(SameHostHTTPSRedirectHandler())
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            status, headers = response.status, response.headers
            body = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        status, headers = exc.code, exc.headers
        body = exc.read(MAX_RESPONSE_BYTES + 1)
    except (URLError, TimeoutError, OSError) as exc:
        return ({"port": port_name, "http_status": None, "outcome": "REQUEST_FAILED",
                 "error": f"{type(exc).__name__}: {exc}",
                 "elapsed_seconds": round(time.monotonic() - started, 3)}, None, None)

    log = {
        "port": port_name, "url": f"{BASE_URL}/{CITY_ID}/speeds",
        "http_status": status, "content_type": headers.get("Content-Type"),
        "cache_control": headers.get("Cache-Control"), "date_header": headers.get("Date"),
        "response_bytes": len(body), "elapsed_seconds": round(time.monotonic() - started, 3),
        "outcome": "HTTP_RESPONSE",
    }
    if len(body) > MAX_RESPONSE_BYTES:
        log.update(outcome="RESPONSE_TOO_LARGE", error="Response exceeded safety cap; response not saved.")
        return log, None, None
    if status != 200:
        log["outcome"] = "HTTP_ERROR"
        return log, None, None
    try:
        payload = json.loads(body.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        log.update(outcome="INVALID_JSON", error=f"{type(exc).__name__}: {exc}")
        return log, None, None
    if not isinstance(payload, dict):
        log["outcome"] = "INVALID_JSON_ROOT"
        return log, None, None
    log["outcome"] = "JSON_PARSED"
    return log, payload, body


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show-plan", action="store_true", help="Print requests without network activity.")
    parser.add_argument("--run-live", action="store_true", help="Run the two bounded bus-speed reads.")
    parser.add_argument(
        "--confirm-reclaim-bus-speed-terms", action="store_true",
        help="Confirm review of current Reclaim.city bus-speed terms and transient academic use.",
    )
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    args = parser.parse_args(argv)
    plan = build_plan()
    print("SupplySentry2 | D2-B Reclaim.city expanded bus-speed follow-up")
    print(f"Script version: {VERSION}")
    if args.show_plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        print("No network requests made.")
        return 0
    if not args.run_live:
        print("PLAN_ONLY: pass --run-live after reviewing the plan. No requests made.")
        return 0
    if not args.confirm_reclaim_bus_speed_terms:
        print("BLOCKED_TERMS_NOT_CONFIRMED: no requests made.")
        return 2

    output_root = args.output_dir.expanduser().resolve()
    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    output_dir = output_root / f"run_{run_id}"
    output_dir.mkdir(parents=True, exist_ok=False)
    summary = {
        "experiment": "supply_sentry_stage_d2b_reclaim_city_expanded_bus_speeds",
        "script_version": VERSION, "run_id_utc": run_id,
        "started_at_utc": utc_now(), "request_policy": plan["request_policy"],
        "source": "Reclaim.city Traffic API", "city": CITY_ID,
        "attribution": plan["storage_and_rights"]["attribution"],
        "planned_requests": plan["requests"],
        "requests": [], "results": {}, "database_connections": 0,
        "police_alert_endpoints_requested": False,
        "raw_bus_speed_data_saved": False,
        "decision_boundary": "Evidence collection only. No D2 source evaluation or D3/D4 selection is made here.",
    }
    for index, port_name in enumerate(PORTS):
        log, payload, body = request_json(port_name, build_query(port_name))
        summary["requests"].append(log)
        if log.get("http_status") in {401, 403, 429}:
            summary["results"][port_name] = {"status": "BLOCKED_ACCESS_OR_RATE_LIMIT"}
            break
        if payload is None or body is None:
            summary["results"][port_name] = {"status": log.get("outcome", "REQUEST_FAILED")}
            if index == 0:
                continue
        else:
            result = inspect_speed_payload(payload, port_name)
            summary["results"][port_name] = result
            if result["status"] in {"PASS", "CONDITIONAL"}:
                filename = "chennai_mtc_bus_speeds.geojson" if port_name == "Chennai Port" else "kamarajar_mtc_bus_speeds.geojson"
                target = output_dir / filename
                target.write_bytes(body)
                result["saved_file"] = filename
                result["saved_bytes"] = len(body)
                result["saved_sha256"] = hashlib.sha256(body).hexdigest()
                result["saved_license"] = "CC BY 4.0 (per Reclaim.city documentation)"
                summary["raw_bus_speed_data_saved"] = True
        if index < len(PORTS) - 1:
            time.sleep(PAUSE_SECONDS)

    summary["request_count"] = len(summary["requests"])
    summary["within_request_cap"] = summary["request_count"] <= MAX_REQUESTS
    summary["finished_at_utc"] = utc_now()
    summary["output_directory"] = str(output_dir)
    summary["overall_status"] = (
        "BLOCKED_ACCESS_OR_RATE_LIMIT"
        if any(value.get("status") == "BLOCKED_ACCESS_OR_RATE_LIMIT" for value in summary["results"].values())
        else "BOTH_PORTS_RETRIEVED"
        if len(summary["results"]) == len(PORTS) and all(value.get("status") == "PASS" for value in summary["results"].values())
        else "BOTH_PORTS_RESPONDED_CONDITIONALLY"
        if len(summary["results"]) == len(PORTS) and all(value.get("status") in {"PASS", "CONDITIONAL"} for value in summary["results"].values())
        else "PARTIAL_OR_FAILED_RETRIEVAL"
    )
    summary_path = output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n===== FINAL SUMMARY =====")
    print(f"Requests: {summary['request_count']}/{MAX_REQUESTS}")
    print(f"Overall status: {summary['overall_status']}")
    for port_name, result in summary["results"].items():
        print(f"{port_name}: status={result.get('status')} | features={result.get('feature_count', 'n/a')} | cap_reached={result.get('record_limit_reached', 'n/a')}")
    print(f"Summary: {summary_path}")
    print(f"Output: {output_dir}")
    print("Reminder: MTC bus observations are not freight-truck speeds.")
    if summary["overall_status"] == "BLOCKED_ACCESS_OR_RATE_LIMIT":
        return 2
    return 0 if summary["overall_status"] in {"BOTH_PORTS_RETRIEVED", "BOTH_PORTS_RESPONDED_CONDITIONALLY"} else 1


if __name__ == "__main__":
    raise SystemExit(main())