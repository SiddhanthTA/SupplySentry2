#!/usr/bin/env python3
r"""Bounded Stage D2-C AviationWeather.gov coverage probe.

Run from the repository root with Python 3.12:
    py -3.12 .\experiments\source-probes\stage-d\probe_aviationweather_d2c.py --show-plan
    py -3.12 .\experiments\source-probes\stage-d\probe_aviationweather_d2c.py --confirm-bounded-test

The probe uses the documented production /api/site routes, one ICAO station
per request, and only METAR and TAF. It makes at most 12 sequential requests
for six airport identifiers, pauses between requests, never retries, and
stops on HTTP 401, 403, or 429. It stores compact field/time summaries only;
raw provider response bodies are not written to disk.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://aviationweather.gov/api/site"
OUTPUT_ROOT = Path("data/source-experiments/stage-d/aviationweather")
STAGE_C_BASE = Path("data/source-experiments/stage-c/aviationweather")
TIMEOUT_SECONDS = 30
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
REQUEST_DELAY_SECONDS = 1.0
USER_AGENT = "SupplySentry2-StageD2C-Feasibility/1.0 (academic research)"
PRODUCTS = ("metar", "taf")

# These six ICAO identifiers are the exact airport crosswalk targets already
# validated in the Stage C OurAirports report. VOVZ and VOVI are distinct sites.
STATIONS = (
    {"icao": "VOMM", "role": "pilot airport"},
    {"icao": "VABB", "role": "fallback-region airport"},
    {"icao": "VOVZ", "role": "separate non-scheduled facility comparator"},
    {"icao": "VOVI", "role": "scheduled-commercial airport serving Visakhapatnam region"},
    {"icao": "VECC", "role": "India coverage comparator"},
    {"icao": "VOCI", "role": "India coverage comparator"},
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def epoch_utc(value) -> str | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
        if number <= 0:
            return None
        return datetime.fromtimestamp(number, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def build_request_specs(stations=STATIONS) -> list[dict]:
    specs = []
    for station in stations:
        for product in PRODUCTS:
            query = urlencode({"ids": station["icao"], "format": "json"})
            specs.append({
                "station": dict(station),
                "product": product.upper(),
                "url": f"{BASE_URL}/{product}?{query}",
            })
    return specs


def parse_provider_time(value) -> datetime | None:
    """Parse epoch seconds or an ISO-8601 timestamp without retaining it."""
    if value is None or isinstance(value, bool) or value == "":
        return None
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(float(value), timezone.utc)
        except (ValueError, OverflowError, OSError):
            return None
    text = str(value).strip()
    if not text:
        return None
    try:
        numeric = float(text)
        if numeric > 0:
            return datetime.fromtimestamp(numeric, timezone.utc)
    except (ValueError, OverflowError, OSError):
        pass
    try:
        normalized = text[:-1] + "+00:00" if text.endswith("Z") else text
        parsed = datetime.fromisoformat(normalized)
        return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def freshness_bucket(retrieved_at: datetime, source_time: datetime | None) -> str:
    if source_time is None:
        return "UNAVAILABLE_OR_UNPARSEABLE"
    age_hours = (retrieved_at - source_time).total_seconds() / 3600
    if age_hours < -0.25:
        return "FUTURE_TIMESTAMP_OVER_15_MINUTES"
    if age_hours < 1:
        return "UNDER_1_HOUR"
    if age_hours < 3:
        return "1_TO_3_HOURS"
    if age_hours < 6:
        return "3_TO_6_HOURS"
    if age_hours < 24:
        return "6_TO_24_HOURS"
    return "OVER_24_HOURS"


def timestamp_progression(previous, current) -> str:
    old_time, new_time = parse_provider_time(previous), parse_provider_time(current)
    if old_time is None:
        return "BASELINE_TIMESTAMP_UNAVAILABLE"
    if new_time is None:
        return "CURRENT_TIMESTAMP_UNAVAILABLE"
    if new_time > old_time:
        return "TIMESTAMP_ADVANCED"
    if new_time == old_time:
        return "TIMESTAMP_UNCHANGED"
    return "NEW_SAMPLE_TIMESTAMP_OLDER"


def load_stage_c_vomm_timestamps(summary_path: Path | None) -> dict:
    """Load VOMM comparison baselines in memory; never copy exact values to D2 output."""
    if summary_path is None or not summary_path.is_file():
        return {}
    try:
        payload = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    baselines = {}
    for result in payload.get("results", []):
        if not isinstance(result, dict):
            continue
        product = str(result.get("product", "")).upper()
        if product not in {"METAR", "TAF"}:
            continue
        for record in result.get("records", []):
            if not isinstance(record, dict) or str(record.get("icaoId") or "").upper() != "VOMM":
                continue
            value = (record.get("obsTime_utc") or record.get("obsTime") or record.get("reportTime")) if product == "METAR" else (record.get("issueTime") or record.get("bulletinTime"))
            parsed = parse_provider_time(value)
            if parsed is not None:
                baselines[product] = parsed
    return baselines


def compact_record(record: dict, product: str, retrieved_at: datetime) -> dict:
    """Retain schema/presence diagnostics, not source observation/forecast values."""
    fields = set(record)
    if product == "METAR":
        source_time = parse_provider_time(record.get("obsTime") or record.get("reportTime"))
        return {
            "icaoId": record.get("icaoId"),
            "top_level_field_names": sorted(fields),
            "observation_timestamp_present": any(key in fields and record.get(key) not in (None, "") for key in ("obsTime", "reportTime")),
            "observation_freshness_bucket": freshness_bucket(retrieved_at, source_time),
            "location_coordinate_pair_present": record.get("lat") is not None and record.get("lon") is not None,
            "weather_fields_present": sorted(key for key in ("temp", "dewp", "wdir", "wspd", "wgst", "visib", "altim", "fltCat", "clouds") if key in fields and record.get(key) is not None),
        }
    forecasts = record.get("fcsts")
    segments = forecasts if isinstance(forecasts, list) else []
    source_time = parse_provider_time(record.get("issueTime") or record.get("bulletinTime"))
    return {
        "icaoId": record.get("icaoId"),
        "top_level_field_names": sorted(fields),
        "issue_timestamp_present": any(key in fields and record.get(key) not in (None, "") for key in ("issueTime", "bulletinTime")),
        "issue_freshness_bucket": freshness_bucket(retrieved_at, source_time),
        "validity_start_present": record.get("validTimeFrom") not in (None, ""),
        "validity_end_present": record.get("validTimeTo") not in (None, ""),
        "forecast_segment_count": len(segments),
        "forecast_segment_field_names": sorted({key for item in segments if isinstance(item, dict) for key in item}),
        "forecast_segment_time_fields_present": bool(segments) and all(
            isinstance(item, dict)
            and item.get("timeFrom") not in (None, "")
            and item.get("timeTo") not in (None, "")
            for item in segments
        ),
    }


def request_one(spec: dict, opener=None, previous_vomm_timestamp=None) -> dict:
    opener = opener or urlopen
    requested_at = utc_now()
    request = Request(
        spec["url"],
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        method="GET",
    )
    started = time.perf_counter()
    result = {
        "station": {"icao": spec["station"]["icao"], "role": spec["station"]["role"]},
        "requested_icao": spec["station"]["icao"],
        "product": spec["product"],
        "url": spec["url"],
        "requested_at_utc": requested_at,
        "retrieved_at_utc": None,
        "http_status": None,
        "duration_seconds": None,
        "content_type": None,
        "response_bytes": 0,
        "sha256": None,
        "outcome": None,
        "record_count": 0,
        "top_level_fields": [],
        "records": [],
        "error": None,
    }
    try:
        with opener(request, timeout=TIMEOUT_SECONDS) as response:
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
            body = response.read(MAX_RESPONSE_BYTES + 1)
        result["retrieved_at_utc"] = utc_now()
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["response_bytes"] = len(body)
        if len(body) > MAX_RESPONSE_BYTES:
            result["outcome"] = "RESPONSE_SIZE_LIMIT_EXCEEDED"
            result["error"] = f"Response exceeded the {MAX_RESPONSE_BYTES}-byte safety cap."
            return result
        result["sha256"] = hashlib.sha256(body).hexdigest()

        if result["http_status"] == 204:
            result["outcome"] = "HTTP_204_VALID_NO_DATA"
            if spec["station"]["icao"] == "VOMM":
                result["vomm_timestamp_progression"] = "CURRENT_SAMPLE_NO_DATA"
            return result
        if result["http_status"] != 200:
            result["outcome"] = "UNEXPECTED_HTTP_STATUS"
            result["error"] = f"Expected HTTP 200 or valid HTTP 204, received {result['http_status']}."
            return result
        if not body:
            result["outcome"] = "HTTP_200_EMPTY_BODY"
            return result

        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            result["outcome"] = "JSON_PARSE_FAILED"
            result["error"] = f"{type(exc).__name__}: {exc}"
            return result

        records = payload if isinstance(payload, list) else [payload]
        if not records:
            result["outcome"] = "JSON_PARSED_NO_RECORDS"
            if spec["station"]["icao"] == "VOMM":
                result["vomm_timestamp_progression"] = "CURRENT_SAMPLE_NO_RECORDS"
            return result
        if not all(isinstance(item, dict) for item in records):
            result["outcome"] = "JSON_PARSED_UNEXPECTED_SHAPE"
            result["top_level_fields"] = []
            return result

        retrieved_dt = datetime.now(timezone.utc)
        result["record_count"] = len(records)
        result["top_level_fields"] = sorted({key for item in records for key in item})
        result["returned_station_ids"] = sorted({str(item.get("icaoId") or "").upper() for item in records})
        result["records"] = [compact_record(item, spec["product"], retrieved_dt) for item in records]
        requested_id = spec["station"]["icao"]
        if any(item.get("error") for item in records):
            result["outcome"] = "API_ERROR_OBJECT"
        elif result["returned_station_ids"] != [requested_id]:
            result["outcome"] = "PARSED_STATION_ID_MISMATCH"
        else:
            result["outcome"] = "JSON_AND_RECORDS_PARSED"
        if requested_id == "VOMM":
            if result["outcome"] != "JSON_AND_RECORDS_PARSED":
                result["vomm_timestamp_progression"] = "CURRENT_RESULT_NOT_COMPARABLE"
            else:
                time_field = ("obsTime", "reportTime") if spec["product"] == "METAR" else ("issueTime", "bulletinTime")
                current_time = next((item.get(key) for item in records for key in time_field if item.get(key) not in (None, "")), None)
                result["vomm_timestamp_progression"] = timestamp_progression(previous_vomm_timestamp, current_time)
        return result
    except HTTPError as exc:
        result["retrieved_at_utc"] = utc_now()
        result["http_status"] = exc.code
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        if exc.code == 204:
            result["outcome"] = "HTTP_204_VALID_NO_DATA"
            if spec["station"]["icao"] == "VOMM":
                result["vomm_timestamp_progression"] = "CURRENT_SAMPLE_NO_DATA"
            return result
        result["outcome"] = "HTTP_ERROR"
        result["error"] = str(exc)
        if exc.code in (401, 403, 429):
            result["stop_remaining_requests"] = True
        return result
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        result["retrieved_at_utc"] = utc_now()
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "REQUEST_FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result
    except Exception as exc:
        result["retrieved_at_utc"] = utc_now()
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "UNEXPECTED_ERROR"
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result


def collect(stations=STATIONS, opener=None, sleep_fn=time.sleep, previous_vomm_timestamps=None) -> list[dict]:
    results = []
    for index, spec in enumerate(build_request_specs(stations)):
        if index:
            sleep_fn(REQUEST_DELAY_SECONDS)
        previous = (previous_vomm_timestamps or {}).get(spec["product"]) if spec["station"]["icao"] == "VOMM" else None
        item = request_one(spec, opener=opener, previous_vomm_timestamp=previous)
        results.append(item)
        if item.get("stop_remaining_requests"):
            break
    return results


def latest_summary(folder: Path) -> Path | None:
    matches = sorted(folder.glob("run_*/summary.json"), key=lambda item: item.parent.name)
    return matches[-1] if matches else None


def build_plan() -> dict:
    specs = build_request_specs()
    return {
        "script_version": "1.0.0",
        "mode": "PLAN_ONLY",
        "base_url": BASE_URL,
        "products": list(PRODUCTS),
        "stations": list(STATIONS),
        "requests_planned": len(specs),
        "requests_made": 0,
        "stage_c_vomm_baseline_default": str(latest_summary(STAGE_C_BASE)) if latest_summary(STAGE_C_BASE) else "NOT_FOUND",
        "request_policy": {
            "one_station_per_request": True,
            "sequential": True,
            "delay_between_requests_seconds": REQUEST_DELAY_SECONDS,
            "timeout_seconds": TIMEOUT_SECONDS,
            "max_response_bytes": MAX_RESPONSE_BYTES,
            "automatic_retries": False,
            "stop_on_http_status": [401, 403, 429],
            "raw_response_bodies_saved": False,
        },
        "request_urls": [item["url"] for item in specs],
        "notes": [
            "Uses the production /api/site routes documented on the main AviationWeather.gov Data API page.",
            "A valid HTTP 204 is recorded as no data, not as an endpoint failure.",
            "A no-data response for one station/product is not evidence that the airport is closed or has no flights.",
            "This is one bounded snapshot; only VOMM can be compared with the earlier Stage C sample.",
            "No flight status, delay, cancellation, cargo status, runway closure or airport disruption is inferred.",
        ],
    }


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Bounded Stage D2-C AviationWeather.gov probe")
    parser.add_argument("--show-plan", action="store_true", help="Print the request plan without network calls.")
    parser.add_argument("--confirm-bounded-test", action="store_true", help="Explicitly execute the bounded 12-request technical test. This does not confirm storage or redistribution rights.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT, help="Base directory for local ignored research output.")
    parser.add_argument("--stage-c-summary", type=Path, help="Optional exact Stage C VOMM summary to compare in memory.")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    plan = build_plan()
    if args.show_plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 0
    if not args.confirm_bounded_test:
        print("BLOCKED_EXPLICIT_TEST_CONFIRMATION_REQUIRED: no network requests made.")
        print("Review the official API guidance and the D2-C runbook, then rerun with --confirm-bounded-test.")
        return 2

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output_dir / f"run_{run_id}"
    suffix = 1
    while output_dir.exists():
        output_dir = args.output_dir / f"run_{run_id}_{suffix:02d}"
        suffix += 1
    output_dir.mkdir(parents=True, exist_ok=False)

    print("SupplySentry2 | Stage D2-C AviationWeather.gov bounded probe")
    print(f"Run ID: {run_id}")
    print(f"Stations: {', '.join(item['icao'] for item in STATIONS)}")
    print("Products: METAR and TAF")
    print(f"Maximum requests: {plan['requests_planned']} | delay: {REQUEST_DELAY_SECONDS:.1f}s | retries: 0")
    print(f"Output: {output_dir}")

    stage_c_summary = args.stage_c_summary or latest_summary(STAGE_C_BASE)
    baseline_timestamps = load_stage_c_vomm_timestamps(stage_c_summary)
    if stage_c_summary:
        print(f"Stage C VOMM comparison baseline: {stage_c_summary}")
    else:
        print("Stage C VOMM comparison baseline: NOT FOUND; freshness checks continue, cross-run comparison unavailable")
    results = collect(previous_vomm_timestamps=baseline_timestamps)
    for item in results:
        print(
            f"{item['requested_icao']} {item['product']}: HTTP {item['http_status']} | "
            f"{item['outcome']} | records={item['record_count']} | bytes={item['response_bytes']}"
        )
        if item.get("error"):
            print(f"  Detail: {item['error']}")
    summary = {
        "source": "AviationWeather.gov",
        "experiment": "supply_sentry_stage_d2c_aviationweather_probe",
        "script_version": "1.0.0",
        "run_id": run_id,
        "started_at_utc": started.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "base_url": BASE_URL,
        "request_policy": {**plan["request_policy"], "requests_planned": plan["requests_planned"], "requests_made": len(results)},
        "results": results,
        "completion": {
            "all_planned_requests_attempted": len(results) == plan["requests_planned"],
            "requests_made": len(results),
            "requests_planned": plan["requests_planned"],
            "stopped_early": len(results) < plan["requests_planned"],
        },
        "limitations": plan["notes"],
        "raw_provider_response_bodies_saved": False,
        "record_level_weather_values_saved": False,
        "exact_provider_timestamps_saved": False,
        "provider_coordinates_saved": False,
        "retained_content_scope": "Technical request diagnostics, station identifiers, record counts, field-presence/schema metadata, coarse freshness buckets and qualitative VOMM timestamp progression only. No observation or forecast values, exact timestamps, coordinates, station names or raw response bodies are retained.",
        "stage_c_vomm_baseline": str(stage_c_summary) if stage_c_summary else None,
    }
    summary_path = output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Summary: {summary_path}")
    print("Raw provider response bodies were not saved.")
    print("No database or production project files were changed.")
    accepted_outcomes = {"JSON_AND_RECORDS_PARSED", "HTTP_204_VALID_NO_DATA"}
    all_results_acceptable = all(item.get("outcome") in accepted_outcomes for item in results)
    return 0 if len(results) == plan["requests_planned"] and all_results_acceptable else 1


if __name__ == "__main__":
    raise SystemExit(main())
