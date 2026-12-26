#!/usr/bin/env python3
"""Permission-gated ArcGIS Traffic Map Service feasibility probe.

The script's live mode is intentionally blocked unless the operator confirms:
1) written Esri permission for a benchmark/availability/feature-extraction test,
2) suitable rights to process result attributes for this research use, and
3) that account billing/credits have been reviewed.

The ArcGIS Location Platform Agreement (revised 2025-11-21) restricts
benchmarking without prior written permission and generally limits Resultant
Output to visualization within Customer Applications, with extraction,
storage and redistribution restrictions. A different signed agreement may
apply; check the exact account/service terms before authorizing live requests.

Offline tests and --show-plan make zero network requests.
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

BASE_URL = "https://traffic.arcgis.com/arcgis/rest/services/World/Traffic/MapServer"
MAX_REQUESTS = 3
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
TIMEOUT_SECONDS = 25
PAUSE_SECONDS = 0.25
PORT_POINTS = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.3500000),
}
# Asia Pacific region layers. India-specific duplicate ids 34/35 are
# intentionally excluded; Esri says to use Asia Pacific 42/43.
TARGET_LAYERS = {
    42: "Live Traffic",
    43: "Traffic",
    48: "Traffic Incidents Detailed",
    63: "Road Closures Detailed",
}
STOP_HTTP_STATUSES = {401, 403, 429, 498, 499}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def bbox_for_port(lat: float, lon: float, half_width_km: float = 3.0) -> str:
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Invalid port reference coordinate.")
    if not (0 < half_width_km <= 3.0):
        raise ValueError("half_width_km must be in (0, 3].")
    dlat = half_width_km / 110.574
    cosine = max(0.01, math.cos(math.radians(lat)))
    dlon = half_width_km / (111.320 * cosine)
    return ",".join(f"{value:.6f}" for value in (lon - dlon, lat - dlat, lon + dlon, lat + dlat))


def build_identify_params(bbox: str) -> dict:
    return {
        "f": "json",
        "geometry": bbox,
        "geometryType": "esriGeometryEnvelope",
        "sr": 4326,
        "layers": "all:" + ",".join(str(layer_id) for layer_id in TARGET_LAYERS),
        "tolerance": 2,
        "mapExtent": bbox,
        "imageDisplay": "1024,768,96",
        "returnGeometry": "true",
        "returnFieldName": "true",
        "returnUnformattedValues": "true",
    }


def build_plan() -> dict:
    requests = [{
        "name": "Traffic MapServer metadata",
        "method": "GET",
        "url": BASE_URL,
        "query": {"f": "pjson"},
        "purpose": "Confirm service accessibility, capabilities, time metadata and Asia Pacific layer IDs.",
    }]
    for port, (lat, lon) in PORT_POINTS.items():
        bbox = bbox_for_port(lat, lon)
        requests.append({
            "name": f"{port} identify",
            "method": "GET",
            "url": f"{BASE_URL}/identify",
            "query": build_identify_params(bbox),
            "purpose": "Inspect feature presence and geometry/attribute schema for live traffic, combined traffic, incidents and closures.",
        })
    return {
        "source": "Esri ArcGIS Traffic Map Service",
        "base_url": BASE_URL,
        "maximum_requests": MAX_REQUESTS,
        "plan_mode_network_requests": 0,
        "requests": requests,
        "layer_ids": TARGET_LAYERS,
        "request_policy": {
            "sequential": True,
            "automatic_retries": False,
            "pagination": False,
            "redirects": False,
            "timeout_seconds": TIMEOUT_SECONDS,
            "maximum_response_bytes": MAX_RESPONSE_BYTES,
            "token_environment_variable": "ARCGIS_TRAFFIC_TOKEN",
            "token_query_parameter": "token",
            "responses_written_to_disk": False,
        },
        "live_access_gates": [
            "Written Esri permission for this availability/benchmark/identify test.",
            "Written or contractual permission for the intended analytical processing of Resultant Output.",
            "Account-specific access and billing/credits reviewed before any request.",
            "Do not run live mode under standard ArcGIS Location Platform terms without resolving the benchmark and visualization-only/extraction restrictions.",
        ],
        "interpretation_guardrails": [
            "Use Asia Pacific layer IDs 42/43/48/63; do not query India duplicate traffic layer IDs 34/35.",
            "Layer 42 is Live Traffic; layer 43 is Traffic (historical and live where available); 48 is detailed incidents; 63 is detailed road closures.",
            "Service documentation says traffic speed and incident data refresh every five minutes; this is a provider refresh statement, not an SLA for every returned feature.",
            "Traffic speed styling is relative to free-flow speed, not a direct km/h value. Do not infer exact numeric speed from a colour class.",
            "A port-area identify result is not proof of gate approach or freight use.",
            "An empty identify result means no feature returned in this query envelope/layer selection, not proof of no traffic.",
            "The result parser emits only per-layer counts and field-name diagnostics; it never writes raw result attributes or geometry.",
        ],
    }


def inspect_metadata(payload) -> dict:
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "MapServer metadata is not a JSON object."}
    if isinstance(payload.get("error"), dict):
        error = payload["error"]
        return {
            "status": "FAIL",
            "arcgis_error_code": error.get("code"),
            "arcgis_error_message_present": bool(error.get("message")),
        }
    layers = payload.get("layers")
    if not isinstance(layers, list):
        return {"status": "FAIL", "reason": "MapServer metadata has no layers array."}
    by_id = {
        item.get("id"): item.get("name")
        for item in layers if isinstance(item, dict) and isinstance(item.get("id"), int)
    }
    missing = [layer_id for layer_id, expected in TARGET_LAYERS.items()
               if by_id.get(layer_id) != expected]
    capabilities = payload.get("capabilities", "")
    has_query = isinstance(capabilities, str) and "query" in capabilities.lower()
    return {
        "status": "PASS" if not missing and has_query else "CONDITIONAL",
        "service_name": payload.get("mapName") or payload.get("serviceDescription"),
        "current_version_present": isinstance(payload.get("currentVersion"), (int, float)),
        "capabilities": capabilities if isinstance(capabilities, str) else None,
        "query_capability": has_query,
        "target_layers_found": {str(i): by_id.get(i) for i in TARGET_LAYERS},
        "target_layers_missing_or_renamed": missing,
        "time_info_present": isinstance(payload.get("timeInfo"), dict),
        "max_record_count": payload.get("maxRecordCount"),
    }


def inspect_identify(payload) -> dict:
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "Identify response is not a JSON object."}
    if isinstance(payload.get("error"), dict):
        error = payload["error"]
        return {
            "status": "FAIL",
            "arcgis_error_code": error.get("code"),
            "arcgis_error_message_present": bool(error.get("message")),
        }
    results = payload.get("results")
    if not isinstance(results, list):
        return {"status": "FAIL", "reason": "Identify response has no results array."}
    counts = {str(layer_id): 0 for layer_id in TARGET_LAYERS}
    geometry_types = {}
    field_names = set()
    unknown_layer_ids = 0
    malformed = 0
    for item in results:
        if not isinstance(item, dict):
            malformed += 1
            continue
        layer_id = item.get("layerId")
        if layer_id not in TARGET_LAYERS:
            unknown_layer_ids += 1
        else:
            counts[str(layer_id)] += 1
        geometry_type = item.get("geometryType")
        if isinstance(geometry_type, str):
            geometry_types[geometry_type] = geometry_types.get(geometry_type, 0) + 1
        attributes = item.get("attributes")
        if isinstance(attributes, dict):
            field_names.update(str(key) for key in attributes.keys())
    exceeded = payload.get("exceededTransferLimit") is True
    issues = []
    if malformed:
        issues.append("Malformed identify result entries were returned.")
    if unknown_layer_ids:
        issues.append("Identify returned a layer ID outside the requested set.")
    if exceeded:
        issues.append("ArcGIS reports that the identify response exceeded its transfer limit.")
    has_live_speed_features = counts.get("42", 0) > 0
    has_any_traffic = has_live_speed_features or counts.get("43", 0) > 0
    has_incidents = counts.get("48", 0) > 0
    has_closures = counts.get("63", 0) > 0
    return {
        "status": "PASS" if results and not issues else "CONDITIONAL",
        "result_count": len(results),
        "per_layer_feature_counts": counts,
        "geometry_type_counts": geometry_types,
        "attribute_field_names": sorted(field_names),
        "unknown_layer_id_count": unknown_layer_ids,
        "malformed_entry_count": malformed,
        "exceeded_transfer_limit": exceeded,
        "live_traffic_features_found": has_live_speed_features,
        "traffic_features_found": has_any_traffic,
        "incident_features_found": has_incidents,
        "closure_features_found": has_closures,
        "empty_result_interpretation": "NO_FEATURES_RETURNED_FOR_THIS_QUERY" if not results else None,
        "issues": issues,
    }


def request_json(name: str, url: str, params: dict, token: str):
    safe_params = dict(params)
    if token:
        safe_params["token"] = token
    full_url = f"{url}?{urlencode(safe_params)}"
    request = Request(
        full_url,
        headers={"Accept": "application/json", "User-Agent": "SupplySentry2-StageC-Feasibility/1.0"},
        method="GET",
    )
    started = time.monotonic()
    opener = build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            body = response.read(MAX_RESPONSE_BYTES + 1)
            content_type = response.headers.get("Content-Type")
    except HTTPError as exc:
        status = exc.code
        body = exc.read(MAX_RESPONSE_BYTES + 1)
        content_type = exc.headers.get("Content-Type")
    except (URLError, TimeoutError, OSError) as exc:
        return {
            "name": name, "http_status": None,
            "error": f"{type(exc).__name__}: {exc}",
            "elapsed_seconds": round(time.monotonic() - started, 3),
        }, None

    log = {
        "name": name, "http_status": status, "content_type": content_type,
        "response_bytes": len(body), "elapsed_seconds": round(time.monotonic() - started, 3),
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
    parser.add_argument("--show-plan", action="store_true")
    parser.add_argument("--run-live", action="store_true")
    parser.add_argument("--confirm-esri-written-permission", action="store_true",
                        help="Confirm written Esri permission for the benchmark/identify test.")
    parser.add_argument("--confirm-esri-analysis-rights", action="store_true",
                        help="Confirm applicable terms permit analytical processing of returned result attributes.")
    parser.add_argument("--confirm-esri-billing-reviewed", action="store_true",
                        help="Confirm account access, usage pricing and credits have been checked.")
    args = parser.parse_args()
    if args.show_plan:
        print(json.dumps(build_plan(), indent=2))
        return 0
    if not args.run_live:
        print("PLAN_ONLY: use --show-plan to inspect the plan; no requests were made.")
        return 0
    required = (
        args.confirm_esri_written_permission,
        args.confirm_esri_analysis_rights,
        args.confirm_esri_billing_reviewed,
    )
    if not all(required):
        print("BLOCKED_ESRI_PERMISSION_OR_BILLING_NOT_CONFIRMED: no request made.")
        print("Obtain written permission for benchmarking/identify, confirm analytical-use rights, and review billing.")
        return 2
    token = os.environ.get("ARCGIS_TRAFFIC_TOKEN", "").strip()
    if not token:
        print("BLOCKED_MISSING_ARCGIS_TOKEN: set ARCGIS_TRAFFIC_TOKEN in this PowerShell session.")
        return 2

    jobs = [("MapServer metadata", BASE_URL, {"f": "pjson"})]
    for port, (lat, lon) in PORT_POINTS.items():
        bbox = bbox_for_port(lat, lon)
        jobs.append((f"{port} identify", f"{BASE_URL}/identify", build_identify_params(bbox)))

    output = {
        "source": "Esri ArcGIS Traffic Map Service",
        "started_at_utc": utc_now(),
        "maximum_requests": MAX_REQUESTS,
        "requests": [],
        "results": {},
        "live_gate_confirmations": {
            "written_permission": True, "analysis_rights": True, "billing_reviewed": True,
        },
        "raw_result_storage": False,
    }
    for name, url, params in jobs:
        log, payload = request_json(name, url, params, token)
        output["requests"].append(log)
        status = log.get("http_status")
        if status in STOP_HTTP_STATUSES:
            output["results"][name] = {"status": "BLOCKED_ACCESS_OR_RATE_LIMIT"}
            break
        if status != 200 or payload is None:
            output["results"][name] = {"status": "REQUEST_OR_JSON_FAILURE"}
            if name == "MapServer metadata":
                break
        elif name == "MapServer metadata":
            metadata_result = inspect_metadata(payload)
            output["results"][name] = metadata_result
            if metadata_result.get("arcgis_error_code") in STOP_HTTP_STATUSES:
                output["results"][name]["status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
                break
            if metadata_result.get("status") != "PASS":
                output["results"][name]["status"] = "METADATA_OR_QUERY_CAPABILITY_NOT_CONFIRMED"
                break
        else:
            identify_result = inspect_identify(payload)
            output["results"][name] = identify_result
            if identify_result.get("arcgis_error_code") in STOP_HTTP_STATUSES:
                output["results"][name]["status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
                break
        time.sleep(PAUSE_SECONDS)

    blocked = any(v.get("status") == "BLOCKED_ACCESS_OR_RATE_LIMIT" for v in output["results"].values())
    metadata_result = output["results"].get("MapServer metadata", {})
    identify_results = [v for k, v in output["results"].items() if k.endswith(" identify")]
    if blocked:
        output["overall_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
    elif not identify_results:
        output["overall_status"] = metadata_result.get("status", "SERVICE_METADATA_UNAVAILABLE")
    elif metadata_result.get("status") == "FAIL":
        output["overall_status"] = "SERVICE_METADATA_UNAVAILABLE"
    elif any(v.get("live_traffic_features_found") for v in identify_results):
        output["overall_status"] = "LIVE_TRAFFIC_FEATURES_RETURNED"
    elif identify_results and all(v.get("status") == "CONDITIONAL" for v in identify_results):
        output["overall_status"] = "CONDITIONAL_OR_NO_FEATURES"
    else:
        output["overall_status"] = "DOCUMENTED_SERVICE_REACHED_NO_LIVE_TRAFFIC_FEATURES_CONFIRMED"
    output["finished_at_utc"] = utc_now()
    output["request_count"] = len(output["requests"])
    output["within_request_cap"] = output["request_count"] <= MAX_REQUESTS
    print(json.dumps(output, indent=2, ensure_ascii=False))
    print("No raw ArcGIS responses, feature attributes or geometry were written to disk.")
    print("Do not interpret map features as a verified freight route or port-gate exposure.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
