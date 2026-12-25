#!/usr/bin/env python3
"""Bounded, fail-closed IMD Marine Products feasibility probe for Stage C.

Plan mode and offline analysis require no network. Live requests are disabled
unless the user has explicit provider confirmation for the current v1 endpoints
and the limited academic test described in the report. The probe never stores
raw IMD response bodies or request credentials.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

API_ROOT = "https://api.imd.gov.in/api/v1"
SCRIPT_VERSION = "1.0.0"
USER_AGENT = "SupplySentry2-StageC-IMD-Marine-Feasibility/1.0 (bounded academic sample)"
MAX_REQUESTS = 3
TIMEOUT_SECONDS = 30
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
OUTPUT_ROOT = Path("data/source-experiments/stage-c/imd-marine-products")
ALLOWED_HOSTS = {"api.imd.gov.in"}

ENDPOINTS: dict[str, dict[str, Any]] = {
    "port_warning": {
        "path": "/portwarning",
        "required_fields": ["Port Id", "Port Name", "Issued By", "Date of Issue", "Warning"],
        "id_fields": ["Port Id"],
        "text_fields": ["Port Name", "Issued By"],
        "time_fields": ["Date of Issue"],
    },
    "sea_area_bulletin": {
        "path": "/seabulletin",
        "required_fields": [
            "Id", "Date of Observation", "Layer", "Issued by", "Valid From",
            "Validity", "TTT Warning", "Wind", "Synoptic Situation", "Weather",
            "Visibility", "Sea Condition", "Update Time",
        ],
        "id_fields": ["Id"],
        "text_fields": ["Layer", "Issued by"],
        "time_fields": ["Date of Observation", "Valid From", "Update Time"],
    },
    "coastal_bulletin": {
        "path": "/coastalbulletin",
        "required_fields": [
            "Id", "Date of Observation", "Layer", "Issued by", "Valid From",
            "Validity", "TTT Warning", "Wind", "Synoptic Situation", "Weather",
            "Visibility", "Sea Condition", "Port Signal", "Update Time",
        ],
        "id_fields": ["Id"],
        "text_fields": ["Layer", "Issued by"],
        "time_fields": ["Date of Observation", "Valid From", "Update Time"],
    },
}
PILOT_TERMS = ("chennai", "ennore", "kamarajar", "tamil nadu")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def endpoint_url(name: str) -> str:
    if name not in ENDPOINTS:
        raise ValueError("Unknown IMD marine endpoint: " + name)
    return API_ROOT + ENDPOINTS[name]["path"]


def allowed_imd_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme == "https" and (parsed.hostname or "").lower() in ALLOWED_HOSTS
    except ValueError:
        return False


def build_plan() -> dict[str, Any]:
    return {
        "source": "India Meteorological Department Marine Products",
        "script_version": SCRIPT_VERSION,
        "api_reference": "https://api.imd.gov.in/public/api_reference.html",
        "api_root": API_ROOT,
        "products": [
            {"name": name, "url": endpoint_url(name), "required_fields": spec["required_fields"]}
            for name, spec in ENDPOINTS.items()
        ],
        "maximum_requests": MAX_REQUESTS,
        "request_order": list(ENDPOINTS),
        "request_limits": {
            "sequential": True,
            "retries": 0,
            "pagination": False,
            "timeout_seconds": TIMEOUT_SECONDS,
            "maximum_response_bytes_each": MAX_RESPONSE_BYTES,
            "api_key_or_account_assumed": False,
            "credential_values_logged_or_saved": False,
            "raw_response_bodies_saved": False,
            "redirects_followed": False,
            "database_changes": False,
        },
        "live_access_gate": (
            "Live requests require explicit provider confirmation for the current v1 endpoints, "
            "the test request volume, temporary response inspection and local derived summary. "
            "The old PHP IP-whitelisting instruction is not assumed to govern v1."
        ),
        "planned_checks": [
            "HTTPS and exact api.imd.gov.in host allow-list; no redirects or alternate hosts.",
            "One GET per documented v1 endpoint; stop on 401, 403 or 429; no retries.",
            "HTTP status, content type, response bytes, duration and SHA-256 of response bytes.",
            "JSON validity, root shape, record count and record-object consistency.",
            "Required-field presence, blank values, observed keys and duplicate identifiers.",
            "Parseable issue/observation/valid-from/update timestamps without inventing a timezone.",
            "Pilot text candidates for Chennai, Ennore, Kamarajar and Tamil Nadu coastal layers.",
            "Keep Chennai Port and Kamarajar Port distinct; do not infer a port ID from a name.",
            "Preserve warning and bulletin semantics; never equate a warning with confirmed disruption.",
        ],
        "plan_mode_network_requests": 0,
    }


def _field_value(record: dict[str, Any], field: str) -> Any:
    if field in record:
        return record[field]
    wanted = re.sub(r"\s+", " ", field.strip()).casefold()
    for key, value in record.items():
        if isinstance(key, str) and re.sub(r"\s+", " ", key.strip()).casefold() == wanted:
            return value
    return None


def _parse_datetime_value(value: Any) -> tuple[bool, bool]:
    if not isinstance(value, str) or not value.strip():
        return False, False
    raw = value.strip()
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return False, False
    return True, parsed.tzinfo is not None and parsed.utcoffset() is not None


def analyse_payload(name: str, payload: Any, http_status: int = 200) -> dict[str, Any]:
    """Validate response structure without retaining raw response records."""
    if name not in ENDPOINTS:
        raise ValueError("Unknown IMD marine endpoint: " + name)
    if http_status != 200:
        return {
            "status": "HTTP_ERROR",
            "http_status": http_status,
            "record_count": 0,
            "quality_issues": ["Expected HTTP 200 for a JSON sample."],
        }
    if isinstance(payload, list):
        records = payload
        root_type = "array"
    elif isinstance(payload, dict):
        records = None
        root_type = "object"
    else:
        return {
            "status": "FAIL",
            "root_type": type(payload).__name__,
            "record_count": 0,
            "quality_issues": ["JSON root must be an array or object."],
        }

    issues: list[str] = []
    warnings: list[str] = []
    spec = ENDPOINTS[name]
    if records is None:
        warnings.append("JSON root is an object; documented examples show arrays. Inspect provider schema before adapting parser.")
        records_for_checks: list[Any] = []
        record_count: int | None = None
        top_level_keys = sorted(str(k) for k in payload.keys())
    else:
        record_count = len(records)
        records_for_checks = records
        top_level_keys = []

    non_object_count = sum(not isinstance(item, dict) for item in records_for_checks)
    if non_object_count:
        issues.append("One or more array entries are not JSON objects.")
    object_records = [item for item in records_for_checks if isinstance(item, dict)]
    sample_keys = sorted({str(key) for row in object_records[:10] for key in row.keys()})

    missing_counts: dict[str, int] = {}
    blank_counts: dict[str, int] = {}
    for field in spec["required_fields"]:
        missing = 0
        blank = 0
        for row in object_records:
            value = _field_value(row, field)
            if value is None:
                missing += 1
            elif isinstance(value, str) and not value.strip():
                blank += 1
        missing_counts[field] = missing
        blank_counts[field] = blank
    if any(missing_counts.values()):
        issues.append("One or more documented required fields are absent from records.")
    if any(blank_counts.values()):
        warnings.append("One or more documented fields are present but blank; interpret by product semantics.")

    duplicate_counts: dict[str, int] = {}
    for field in spec["id_fields"]:
        values: list[str] = []
        for row in object_records:
            value = _field_value(row, field)
            if value is not None and str(value).strip():
                values.append(str(value).strip())
        duplicate_counts[field] = len(values) - len(set(values))
    if any(duplicate_counts.values()):
        issues.append("Duplicate identifier values were found within the response.")

    time_stats: dict[str, dict[str, int]] = {}
    for field in spec["time_fields"]:
        parseable = 0
        timezone_aware = 0
        for row in object_records:
            parsed, aware = _parse_datetime_value(_field_value(row, field))
            parseable += int(parsed)
            timezone_aware += int(aware)
        time_stats[field] = {
            "parseable_count": parseable,
            "timezone_aware_count": timezone_aware,
            "timezone_naive_count": max(parseable - timezone_aware, 0),
            "unparseable_or_missing_count": len(object_records) - parseable,
        }

    coverage_values: list[str] = []
    for row in object_records:
        for field in spec["text_fields"]:
            value = _field_value(row, field)
            if isinstance(value, str) and value.strip():
                coverage_values.append(value.strip())
    coverage_values = sorted(set(coverage_values), key=str.casefold)
    coverage_hits = [
        value for value in coverage_values
        if any(term in value.casefold() for term in PILOT_TERMS)
    ]

    if records is not None and len(records) == 0:
        status = "NO_RECORDS"
        warnings.append("Endpoint returned a valid empty array; this is not proof that the product is unavailable.")
    elif records is None:
        status = "SCHEMA_REVIEW_REQUIRED"
    elif issues or warnings:
        status = "CONDITIONAL" if object_records else "FAIL"
    else:
        status = "PASS"

    return {
        "status": status,
        "root_type": root_type,
        "record_count": record_count,
        "object_record_count": len(object_records),
        "non_object_record_count": non_object_count,
        "top_level_keys": top_level_keys,
        "sample_record_keys": sample_keys,
        "required_field_missing_counts": missing_counts,
        "required_field_blank_counts": blank_counts,
        "duplicate_identifier_counts": duplicate_counts,
        "timestamp_parseability": time_stats,
        "pilot_coverage_text_candidates": coverage_hits,
        "distinct_product_text_values": len(coverage_values),
        "quality_issues": issues,
        "warnings": warnings,
        "raw_response_saved": False,
        "interpretation_guardrails": [
            "No timezone is assigned to timezone-naive source timestamps.",
            "A warning/bulletin is not proof of port closure, route disruption or shipment impact.",
            "Port Warning IDs are not guessed; official mappings are required.",
            "Chennai Port and Kamarajar Port remain separate entities.",
        ],
    }


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _load_extra_headers() -> dict[str, str]:
    raw = os.environ.get("IMD_API_HEADERS_JSON", "").strip()
    if not raw:
        return {}
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("IMD_API_HEADERS_JSON is not valid JSON.") from exc
    if not isinstance(payload, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in payload.items()):
        raise ValueError("IMD_API_HEADERS_JSON must be a JSON object of string header names and values.")
    forbidden = {"host", "content-length", "connection", "transfer-encoding"}
    if any(k.casefold() in forbidden for k in payload):
        raise ValueError("IMD_API_HEADERS_JSON contains a transport-controlled header.")
    return payload


def fetch_one(name: str, extra_headers: dict[str, str]) -> tuple[int | None, bytes | None, dict[str, Any]]:
    url = endpoint_url(name)
    if not allowed_imd_url(url):
        raise ValueError("Refusing non-allow-listed IMD URL.")
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    headers.update(extra_headers)
    request = Request(url, headers=headers, method="GET")
    opener = build_opener(NoRedirectHandler())
    started = time.monotonic()
    log: dict[str, Any] = {
        "endpoint": name,
        "url": url,
        "started_at_utc": utc_now(),
        "credential_header_names_only": sorted(extra_headers),
    }
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            final_url = response.geturl()
            if not allowed_imd_url(final_url):
                raise ValueError("IMD response resolved to a non-allow-listed URL; body not read.")
            content_length = response.headers.get("Content-Length")
            if content_length and content_length.isdigit() and int(content_length) > MAX_RESPONSE_BYTES:
                raise ValueError("Response Content-Length exceeds the configured size cap.")
            body = response.read(MAX_RESPONSE_BYTES + 1)
            if len(body) > MAX_RESPONSE_BYTES:
                raise ValueError("Response body exceeds the configured size cap.")
            log.update({
                "http_status": status,
                "content_type": response.headers.get("Content-Type"),
                "response_bytes": len(body),
                "response_sha256": hashlib.sha256(body).hexdigest(),
                "duration_seconds": round(time.monotonic() - started, 3),
            })
            return status, body, log
    except HTTPError as exc:
        log.update({
            "http_status": exc.code,
            "content_type": exc.headers.get("Content-Type") if exc.headers else None,
            "duration_seconds": round(time.monotonic() - started, 3),
            "error": "HTTP error; response body not retained.",
        })
        if exc.code in (301, 302, 303, 307, 308):
            log["redirect_blocked"] = True
        return exc.code, None, log
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        log.update({
            "http_status": None,
            "duration_seconds": round(time.monotonic() - started, 3),
            "error": type(exc).__name__ + ": " + str(exc),
        })
        return None, None, log


def run_probe(confirm_provider_authorized: bool, output_root: Path = OUTPUT_ROOT) -> dict[str, Any]:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = output_root / ("run_" + run_id)
    run_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {
        "source": "India Meteorological Department Marine Products",
        "script_version": SCRIPT_VERSION,
        "run_id": run_id,
        "started_at_utc": utc_now(),
        "overall_technical_status": "NOT_RUN",
        "authorization_confirmed_by_user": bool(confirm_provider_authorized),
        "requests": [],
        "endpoint_results": {},
        "warnings": [],
        "errors": [],
        "raw_responses_saved": False,
        "credentials_saved": False,
    }
    if not confirm_provider_authorized:
        summary["overall_technical_status"] = "BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED"
        summary["warnings"].append(
            "No network request was made. Obtain IMD clarification/authorization for the current v1 endpoints and this limited academic test before using --confirm-provider-authorized."
        )
    else:
        try:
            extra_headers = _load_extra_headers()
        except ValueError as exc:
            summary["overall_technical_status"] = "LOCAL_CONFIGURATION_ERROR"
            summary["errors"].append(str(exc))
            extra_headers = {}
        if summary["overall_technical_status"] == "NOT_RUN":
            for name in ENDPOINTS:
                status, body, log = fetch_one(name, extra_headers)
                summary["requests"].append(log)
                if status in (401, 403, 429):
                    summary["overall_technical_status"] = "BLOCKED_ACCESS_OR_RATE_LIMIT"
                    summary["errors"].append("Stopped immediately on HTTP " + str(status) + "; no retries or bypass.")
                    break
                if status != 200 or body is None:
                    summary["endpoint_results"][name] = {
                        "status": "REQUEST_FAILED",
                        "http_status": status,
                        "quality_issues": ["No valid HTTP 200 response body was available."],
                    }
                    continue
                try:
                    payload = json.loads(body.decode("utf-8-sig"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    summary["endpoint_results"][name] = {
                        "status": "JSON_PARSE_FAIL",
                        "http_status": status,
                        "quality_issues": [type(exc).__name__ + ": " + str(exc)],
                    }
                    continue
                summary["endpoint_results"][name] = analyse_payload(name, payload, status)
                time.sleep(0.25)
            if summary["overall_technical_status"] == "NOT_RUN":
                statuses = [item.get("status") for item in summary["endpoint_results"].values()]
                if len(statuses) != len(ENDPOINTS):
                    summary["overall_technical_status"] = "INCOMPLETE"
                elif any(item in ("FAIL", "JSON_PARSE_FAIL", "REQUEST_FAILED") for item in statuses):
                    summary["overall_technical_status"] = "PARTIAL_OR_FAILED"
                elif any(item in ("CONDITIONAL", "SCHEMA_REVIEW_REQUIRED") for item in statuses):
                    summary["overall_technical_status"] = "CONDITIONAL"
                else:
                    summary["overall_technical_status"] = "PASS_OR_EMPTY_FEEDS"
    summary["requests_made"] = len(summary["requests"])
    summary["requests_within_cap"] = summary["requests_made"] <= MAX_REQUESTS
    summary["finished_at_utc"] = utc_now()
    summary_path = run_dir / "summary.json"
    summary["summary_path"] = str(summary_path)
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Bounded IMD marine Stage C feasibility probe.")
    parser.add_argument("--show-plan", action="store_true", help="Print the plan without network requests.")
    parser.add_argument(
        "--confirm-provider-authorized",
        action="store_true",
        help="Confirm that IMD has explicitly authorized these v1 requests and temporary local analysis.",
    )
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    args = parser.parse_args()
    print("SupplySentry2 | IMD Marine Products Stage C probe")
    print("Script version: " + SCRIPT_VERSION)
    print("Python: " + sys.version.split()[0])
    if args.show_plan:
        print(json.dumps(build_plan(), indent=2, ensure_ascii=False))
        print("\nNo network requests made.")
        return 0
    summary = run_probe(args.confirm_provider_authorized, args.output_dir)
    print("Run ID: " + summary["run_id"])
    print("Requests: " + str(summary["requests_made"]) + "/" + str(MAX_REQUESTS))
    print("Overall technical status: " + summary["overall_technical_status"])
    for name, result in summary["endpoint_results"].items():
        print("  " + name + ": " + str(result.get("status")))
        if result.get("record_count") is not None:
            print("    records: " + str(result.get("record_count")))
        if result.get("pilot_coverage_text_candidates"):
            print("    pilot text candidates: " + "; ".join(result["pilot_coverage_text_candidates"]))
    for warning in summary["warnings"]:
        print("Warning: " + warning)
    for error in summary["errors"]:
        print("Error: " + error)
    print("Summary: " + summary["summary_path"])
    print("Raw API response bodies and credential values were not saved.")
    return 0 if summary["overall_technical_status"] in (
        "BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED", "PASS_OR_EMPTY_FEEDS", "CONDITIONAL"
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
