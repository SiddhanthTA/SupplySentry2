#!/usr/bin/env python3
r"""Bounded AviationWeather.gov METAR/TAF probe for Chennai airport (VOMM).

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_aviationweather.py

Uses only Python's standard library. Makes one small request per product,
does not retry, and stores raw responses locally (never commit the outputs).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://aviationweather.gov/api/site"
STATION = "VOMM"
TIMEOUT_SECONDS = 30
USER_AGENT = "SupplySentry2-StageC-Feasibility/1.0 (academic research; contact: project maintainer)"
OUTPUT_ROOT = Path("data/source-experiments/stage-c/aviationweather")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def request_json(product: str) -> dict:
    params = urlencode({"ids": STATION, "format": "json"})
    url = f"{BASE_URL}/{product}?{params}"
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    started = time.perf_counter()
    result = {
        "product": product.upper(),
        "url": url,
        "retrieved_at_utc": utc_now(),
        "http_status": None,
        "duration_seconds": None,
        "content_type": None,
        "response_bytes": 0,
        "sha256": None,
        "outcome": None,
        "record_count": 0,
        "records": [],
        "error": None,
    }
    try:
        with urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            body = response.read()
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["response_bytes"] = len(body)
        result["sha256"] = hashlib.sha256(body).hexdigest()
        if not body:
            result["outcome"] = "EMPTY_BODY"
            return result
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            result["outcome"] = "JSON_PARSE_FAILED"
            result["error"] = str(exc)
            result["raw_text"] = body.decode("utf-8", errors="replace")
            return result
        records = payload if isinstance(payload, list) else [payload]
        result["record_count"] = len(records)
        result["records"] = records
        if not records:
            result["outcome"] = "JSON_PARSED_NO_RECORDS"
        elif all(isinstance(item, dict) for item in records):
            result["outcome"] = "JSON_AND_RECORDS_PARSED"
        else:
            result["outcome"] = "JSON_PARSED_UNEXPECTED_SHAPE"
        return result
    except HTTPError as exc:
        result["http_status"] = exc.code
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "HTTP_ERROR"
        result["error"] = str(exc)
        if exc.code in (401, 403, 429):
            result["stop_remaining_requests"] = True
        return result
    except (URLError, TimeoutError, OSError) as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "REQUEST_FAILED"
        result["error"] = str(exc)
        return result
    except Exception as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "UNEXPECTED_ERROR"
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result


def record_summary(product_result: dict) -> dict:
    records = product_result.get("records", [])
    fields = sorted({key for record in records if isinstance(record, dict) for key in record})
    summary = {
        "product": product_result["product"],
        "outcome": product_result["outcome"],
        "http_status": product_result["http_status"],
        "record_count": product_result["record_count"],
        "top_level_fields": fields,
        "records": [],
    }
    for record in records:
        if not isinstance(record, dict):
            continue
        if product_result["product"] == "METAR":
            obs_time = record.get("obsTime")
            try:
                obs_time_utc = datetime.fromtimestamp(float(obs_time), timezone.utc).isoformat().replace("+00:00", "Z") if obs_time is not None else None
            except (TypeError, ValueError, OSError):
                obs_time_utc = None
            summary["records"].append({
                "icaoId": record.get("icaoId"),
                "name": record.get("name"),
                "obsTime": obs_time,
                "obsTime_utc": obs_time_utc,
                "reportTime": record.get("reportTime"),
                "receiptTime": record.get("receiptTime"),
                "lat": record.get("lat"),
                "lon": record.get("lon"),
                "temp": record.get("temp"),
                "dewp": record.get("dewp"),
                "wdir": record.get("wdir"),
                "wspd": record.get("wspd"),
                "wgst": record.get("wgst"),
                "visib": record.get("visib"),
                "altim": record.get("altim"),
                "fltCat": record.get("fltCat"),
                "rawOb": record.get("rawOb"),
            })
        else:
            summary["records"].append({
                key: record.get(key)
                for key in (
                    "icaoId", "name", "issueTime", "bulletinTime", "validTimeFrom",
                    "validTimeTo", "validTime", "rawTAF", "rawTaf", "fcsts"
                )
                if key in record
            })
    return summary


def main() -> int:
    started_at = datetime.now(timezone.utc)
    started_at_utc = started_at.isoformat(timespec="seconds").replace("+00:00", "Z")
    run_id = started_at.strftime("%Y%m%dT%H%M%SZ")
    output_dir = OUTPUT_ROOT / f"run_{run_id}"
    output_dir.mkdir(parents=True, exist_ok=True)
    print("SupplySentry2 | AviationWeather.gov Stage C probe")
    print(f"Run ID: {run_id}")
    print(f"Station: {STATION}")
    print(f"Started UTC: {started_at_utc}")
    print("Requests: one METAR + one TAF; no retries; 30-second timeout")
    print(f"Output: {output_dir}")
    results = []
    for product in ("metar", "taf"):
        result = request_json(product)
        results.append(result)
        raw_path = output_dir / f"{product}.json"
        raw_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(
            f"{product.upper()}: HTTP {result['http_status']} | "
            f"{result['outcome']} | records={result['record_count']} | "
            f"bytes={result['response_bytes']} | duration={result['duration_seconds']}s"
        )
        if result.get("stop_remaining_requests"):
            print("Stopping after access/rate-limit response; no further requests will be made.")
            break
        time.sleep(1)
    summary = {
        "run_id": run_id,
        "started_at_utc": started_at_utc,
        "station": STATION,
        "base_url": BASE_URL,
        "request_policy": {"max_requests": 2, "timeout_seconds": TIMEOUT_SECONDS, "automatic_retries": False},
        "results": [record_summary(item) for item in results],
        "limitations": [
            "This is a bounded endpoint/structure sample, not a forecast-accuracy test.",
            "METAR observations and TAF forecasts are different products and must remain separate.",
            "A weather report does not prove a flight delay, cancellation, airport closure or cargo disruption.",
            "The probe does not yet establish long-term storage, display or redistribution rights.",
        ],
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Summary: {output_dir / 'summary.json'}")
    print("No database or production project files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
