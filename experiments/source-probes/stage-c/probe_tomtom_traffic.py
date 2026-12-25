#!/usr/bin/env python3
"""Bounded TomTom Traffic Stage C probe. Live requests only when explicitly invoked."""
from __future__ import annotations
import argparse, json, os, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler

MAX_REQUESTS = 3
MAX_BYTES = 2 * 1024 * 1024
TIMEOUT = 20
OUT = Path("experiments/source-probes/stage-c/output/tomtom")
# Candidate points are pilot-area road-proximity samples, not surveyed road assets.
FLOW_POINTS = {
    "Ennore_approach_candidate": (13.1580, 80.2950),
    "Kamarajar_approach_candidate": (13.2460, 80.3250),
}
# WGS84 bbox: minLon,minLat,maxLon,maxLat; deliberately covers both port areas.
PILOT_BBOX = "80.245,13.045,80.405,13.325"
INCIDENT_URL = "https://api.tomtom.com/maps/orbis/traffic/incidents/details"
FLOW_URL = "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json"

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def build_plan():
    return {
        "source": "TomTom Traffic",
        "maximum_requests": MAX_REQUESTS,
        "plan_mode_network_requests": 0,
        "requests": [
            {"name": "Orbis v2 Incident Details", "method": "GET", "url": INCIDENT_URL,
             "query": {"apiVersion": "2", "bbox": PILOT_BBOX, "timeValidity": "present"},
             "purpose": "Structured incidents intersecting the Chennai-Ennore-Kamarajar pilot bbox."},
            *[{"name": "Legacy Maps v4 Flow Segment Data", "method": "GET", "url": FLOW_URL,
               "query": {"point": f"{lat},{lon}", "unit": "kmph"},
               "purpose": f"Road-segment flow near {name}."}
              for name, (lat, lon) in FLOW_POINTS.items()],
        ],
        "limits": {"sequential_requests_only": True, "retries": 0, "pagination": False,
                   "redirects": False, "timeout_seconds": TIMEOUT, "max_response_bytes": MAX_BYTES,
                   "raw_payloads_saved": True, "api_key_logged_or_saved": False},
        "notes": [
            "Incident Details is Orbis v2.",
            "Flow Segment Data is the documented TomTom Maps v4 endpoint, not Orbis v2.",
            "Candidate flow coordinates require road-snapping/geometry confirmation before operational interpretation.",
            "HTTP 200 alone is not a pass; response structure and fields are inspected.",
        ],
    }

def safe_json(body):
    try:
        return json.loads(body.decode("utf-8-sig"))
    except Exception:
        return None

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_json(name, url, params, key, extra_headers=None):
    safe_params = dict(params)
    headers = {"TomTom-Api-Key": key, "Accept": "application/json",
               "User-Agent": "SupplySentry-StageC-Feasibility/1.0"}
    if name.startswith("flow_"):
        # Legacy Maps v4 Flow Segment Data documents key as a required query parameter.
        safe_params["key"] = key
    query = urlencode(safe_params)
    full_url = f"{url}?{query}"
    if extra_headers:
        headers.update(extra_headers)
    req = Request(full_url, headers=headers, method="GET")
    started = time.monotonic()
    try:
        opener = build_opener(NoRedirect())
        with opener.open(req, timeout=TIMEOUT) as response:
            status = response.status
            body = response.read(MAX_BYTES + 1)
            content_type = response.headers.get("Content-Type", "")
            date_header = response.headers.get("Date")
    except HTTPError as exc:
        status = exc.code
        body = exc.read(MAX_BYTES + 1)
        content_type = exc.headers.get("Content-Type", "")
        date_header = exc.headers.get("Date")
    except (URLError, TimeoutError, OSError) as exc:
        return {"name": name, "status": None, "error": f"{type(exc).__name__}: {exc}",
                "elapsed_seconds": round(time.monotonic() - started, 3)}, None
    elapsed = round(time.monotonic() - started, 3)
    if len(body) > MAX_BYTES:
        return {"name": name, "status": status, "error": "Response exceeded 2 MiB cap",
                "bytes_received_at_least": len(body), "elapsed_seconds": elapsed}, None
    payload = safe_json(body)
    return {
        "name": name, "status": status, "content_type": content_type,
        "date_header": date_header, "bytes": len(body), "elapsed_seconds": elapsed,
        "json_valid": payload is not None,
        "response_sha256": __import__("hashlib").sha256(body).hexdigest(),
    }, (body, payload)

def inspect_flow(payload):
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "Response is not a JSON object"}
    data = payload.get("flowSegmentData", payload)
    if not isinstance(data, dict):
        return {"status": "FAIL", "reason": "flowSegmentData object missing"}
    fields = ["frc", "currentSpeed", "freeFlowSpeed", "currentTravelTime",
              "freeFlowTravelTime", "confidence", "roadClosure", "coordinates"]
    present = [f for f in fields if f in data]
    issues = [f"Missing expected field: {f}" for f in fields if f not in data]
    for f in ("currentSpeed", "freeFlowSpeed", "currentTravelTime", "freeFlowTravelTime", "confidence"):
        if f in data and not isinstance(data[f], (int, float)):
            issues.append(f"{f} is not numeric")
    if "roadClosure" in data and not isinstance(data["roadClosure"], bool):
        issues.append("roadClosure is not boolean")
    return {"status": "PASS" if not issues else "CONDITIONAL",
            "fields_present": present, "fields_missing": [f for f in fields if f not in data],
            "sample": {k: data.get(k) for k in fields if k in data},
            "issues": issues,
            "interpretation": "A point query returns the nearest road segment; confirm returned geometry before assigning it to a specific road."}

def inspect_incidents(payload):
    if not isinstance(payload, dict):
        return {"status": "FAIL", "reason": "Response is not a JSON object"}
    data = payload.get("data", payload)
    incidents = data.get("incidents") if isinstance(data, dict) else None
    if not isinstance(incidents, list):
        return {"status": "CONDITIONAL", "reason": "Expected incidents array not found",
                "top_level_keys": list(payload.keys())[:30]}
    categories = {}
    missing_geometry = 0
    for item in incidents:
        if not isinstance(item, dict):
            continue
        props = item.get("properties") or {}
        cat = str(props.get("iconCategory", "MISSING"))
        categories[cat] = categories.get(cat, 0) + 1
        if not item.get("geometry"):
            missing_geometry += 1
    return {"status": "PASS", "incident_count": len(incidents),
            "category_counts": categories, "missing_geometry_count": missing_geometry,
            "sample_keys": list(incidents[0].keys()) if incidents else [],
            "sample_properties": (incidents[0].get("properties") or {}) if incidents else {},
            "note": "Empty array is a valid zero-incident observation for this query time and bbox, not proof of permanent absence."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show-plan", action="store_true")
    args = parser.parse_args()
    plan = build_plan()
    if args.show_plan:
        print(json.dumps(plan, indent=2))
        return 0
    key = os.environ.get("TOMTOM_API_KEY", "").strip()
    if not key:
        print("BLOCKED_MISSING_TOMTOM_API_KEY. Set TOMTOM_API_KEY in this PowerShell session.")
        return 2
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = OUT / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    summary = {"source": "TomTom Traffic", "run_id": run_id, "started_at_utc": utc_now(),
               "plan": plan, "requests": [], "results": {}, "warnings": [], "errors": []}
    jobs = [("incident_details_orbis_v2", INCIDENT_URL,
             {"apiVersion": "2", "bbox": PILOT_BBOX, "timeValidity": "present"},
             {"TomTom-Api-Version": "2", "Attributes": "incidents(type,geometry(type,coordinates),properties(*))"})]
    jobs.extend((f"flow_{name}", FLOW_URL,
                 {"point": f"{lat},{lon}", "unit": "kmph"},
                 {}) for name, (lat, lon) in FLOW_POINTS.items())
    for name, url, params, headers in jobs:
        log, result = request_json(name, url, params, key, headers)
        summary["requests"].append(log)
        status = log.get("status")
        if status in (401, 403, 429):
            summary["errors"].append(f"Stopped on HTTP {status}; no retries or bypass.")
            summary["overall_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
            break
        if result is None:
            summary["results"][name] = {"status": "REQUEST_FAILED", "error": log.get("error")}
            summary["warnings"].append(f"{name}: request failed or response exceeded cap.")
            continue
        body, payload = result
        (run_dir / f"{name}.json").write_bytes(body)
        if status != 200 or payload is None:
            summary["results"][name] = {"status": "HTTP_OR_JSON_FAILURE"}
            summary["warnings"].append(f"{name}: HTTP {status}, valid JSON={payload is not None}")
            continue
        inspected = inspect_incidents(payload) if name.startswith("incident") else inspect_flow(payload)
        summary["results"][name] = {"http_status": status, **inspected}
    if "overall_status" not in summary:
        states = [v.get("status") for v in summary["results"].values()]
        summary["overall_status"] = "PASS" if len(states) == 3 and all(s == "PASS" for s in states) else "CONDITIONAL"
    summary["finished_at_utc"] = utc_now()
    summary["request_count"] = len(summary["requests"])
    summary["within_request_cap"] = summary["request_count"] <= MAX_REQUESTS
    summary_path = run_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n===== TOMTOM STAGE C SUMMARY =====")
    for req in summary["requests"]:
        print(f"{req['name']}: HTTP {req.get('status')} | {req.get('bytes', 0)} bytes | {req.get('elapsed_seconds')}s")
    for name, result in summary["results"].items():
        print(f"{name}: {result.get('status')} | {result.get('incident_count', result.get('sample', {}))}")
    print(f"Overall: {summary['overall_status']}")
    for warning in summary["warnings"]: print(f"Warning: {warning}")
    for error in summary["errors"]: print(f"Error: {error}")
    print(f"Summary: {summary_path}")
    print("No key is written to the output. Review response terms before any reuse beyond this bounded test.")
    return 0 if summary["overall_status"] in ("PASS", "CONDITIONAL") else 1

if __name__ == "__main__":
    raise SystemExit(main())
