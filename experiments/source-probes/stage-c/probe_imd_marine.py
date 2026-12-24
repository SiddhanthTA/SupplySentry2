#!/usr/bin/env python3
"""Bounded, read-only Stage C preflight for documented IMD marine products.

Makes one GET to the public marine bulletin page, then at most one GET to each
documented v1 marine endpoint. No credentials, retries, hidden endpoints,
browser automation, or access-control workarounds are used.
Run from the repository root with: py -3.12 .\experiments\source-probes\stage-c\probe_imd_marine.py
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

VERSION = "1.0.0"
TIMEOUT = 25
BASE = "https://api.imd.gov.in/api/v1"
PUBLIC_PAGE = "https://mausam.imd.gov.in/responsive/text_bulletins.php"
ENDPOINTS = [
    ("port_warning", f"{BASE}/portwarning"),
    ("sea_area_bulletin", f"{BASE}/seabulletin"),
    ("coastal_bulletin", f"{BASE}/coastalbulletin"),
]
STOP_STATUSES = {401, 403, 429}
OUT_ROOT = Path("data/source-experiments/stage-c/imd-marine")


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        text = " ".join(data.split())
        if text:
            self.parts.append(text)


def utc_now():
    return datetime.now(timezone.utc)


def iso(value):
    return value.isoformat(timespec="seconds").replace("+00:00", "Z")


def compact_sample(obj):
    """Return only a few useful fields; never dump a full bulletin/feed."""
    preferred = {
        "port_warning": ["Port Id", "Port Name", "Issued By", "Date of Issue", "Warning"],
        "sea_area_bulletin": ["Id", "Date of Observation", "Layer", "Issued by",
                              "Valid From", "Validity", "TTT Warning", "Wind",
                              "Weather", "Visibility", "Sea Condition", "Update Time"],
        "coastal_bulletin": ["Id", "Date of Observation", "Layer", "Issued by",
                             "Valid From", "Validity", "TTT Warning", "Wind",
                             "Weather", "Visibility", "Sea Condition", "Port Signal",
                             "Update Time"],
    }
    if isinstance(obj, list):
        items = obj[:2]
        return {
            "top_level_type": "array",
            "record_count_returned": len(obj),
            "sample_records": [
                {k: item.get(k) for k in preferred.get(CURRENT_NAME, []) if k in item}
                if isinstance(item, dict) else {"item_type": type(item).__name__}
                for item in items
            ],
            "sample_record_keys": sorted(items[0].keys()) if items and isinstance(items[0], dict) else [],
        }
    if isinstance(obj, dict):
        data = obj.get("data")
        return {
            "top_level_type": "object",
            "top_level_keys": sorted(obj.keys()),
            "data_type": type(data).__name__ if data is not None else None,
            "data_count": len(data) if isinstance(data, (list, dict)) else None,
            "sample_data_keys": sorted(data[0].keys()) if isinstance(data, list) and data and isinstance(data[0], dict) else [],
        }
    return {"top_level_type": type(obj).__name__}


CURRENT_NAME = ""


def request_once(name, url):
    started = utc_now()
    tick = time.perf_counter()
    req = Request(url, headers={
        "User-Agent": "SupplySentry2-StageC-Research/1.0 (read-only feasibility probe)",
        "Accept": "application/json,text/html;q=0.9,*/*;q=0.5",
    })
    try:
        with urlopen(req, timeout=TIMEOUT) as response:
            body = response.read()
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            final_url = response.geturl()
        error = None
    except HTTPError as exc:
        body = exc.read(2048)
        status = exc.code
        content_type = exc.headers.get("Content-Type", "") if exc.headers else ""
        final_url = exc.geturl()
        error = f"HTTPError: {exc.reason}"
    except (URLError, TimeoutError, OSError) as exc:
        body = b""
        status = None
        content_type = ""
        final_url = url
        error = f"{type(exc).__name__}: {exc}"

    result = {
        "name": name,
        "url": url,
        "final_url": final_url,
        "request_started_utc": iso(started),
        "retrieved_at_utc": iso(utc_now()),
        "duration_seconds": round(time.perf_counter() - tick, 3),
        "http_status": status,
        "content_type": content_type,
        "response_bytes": len(body),
        "error": error,
    }
    if not body:
        result["parse_status"] = "NO_BODY"
        return result

    if "json" in content_type.lower() or body.lstrip().startswith((b"{", b"[")):
        try:
            obj = json.loads(body.decode("utf-8-sig"))
            result["parse_status"] = "JSON_PARSED"
            result["summary"] = compact_sample(obj) if name != "public_marine_page" else {
                "unexpected_json_type": type(obj).__name__
            }
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            result["parse_status"] = "JSON_PARSE_FAILED"
            result["parse_error"] = str(exc)
    elif name == "public_marine_page":
        parser = TextExtractor()
        try:
            parser.feed(body.decode("utf-8", errors="replace"))
            text = " ".join(parser.parts)
            terms = ["Port Warnings", "Coastal Weather Forecast Bulletins",
                     "Sea Area Bulletins", "Fishermen Warnings"]
            result["parse_status"] = "HTML_TEXT_EXTRACTED"
            result["summary"] = {
                "page_title_or_heading_excerpt": text[:500],
                "marine_product_labels_found": {term: term.lower() in text.lower() for term in terms},
            }
        except Exception as exc:
            result["parse_status"] = "HTML_PARSE_FAILED"
            result["parse_error"] = f"{type(exc).__name__}: {exc}"
    else:
        result["parse_status"] = "NON_JSON_RESPONSE"
        result["body_excerpt"] = body[:300].decode("utf-8", errors="replace")
    return result


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = OUT_ROOT / f"run_{run_id}"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"SupplySentry2 Stage C | IMD Marine Products {VERSION}")
    print("Requests: public bulletin page + up to 3 documented marine API endpoints")
    print("No credentials, retries, or access-control workarounds.")
    print(f"Output: {out_dir.resolve()}")

    results = []
    page = request_once("public_marine_page", PUBLIC_PAGE)
    results.append(page)
    print(f"Public marine page: HTTP {page['http_status']} | {page.get('parse_status', 'UNKNOWN')}")

    api_blocked = False
    for name, url in ENDPOINTS:
        if api_blocked:
            results.append({
                "name": name, "url": url, "http_status": None,
                "parse_status": "NOT_ATTEMPTED_AFTER_ACCESS_GATE",
                "note": "Stopped after an earlier documented API endpoint returned 401, 403 or 429."
            })
            continue
        print(f"Requesting {name} ...")
        result = request_once(name, url)
        results.append(result)
        print(f"  HTTP {result['http_status']} | {result.get('parse_status', 'UNKNOWN')} | {result.get('response_bytes', 0)} bytes")
        if result.get("http_status") in STOP_STATUSES:
            api_blocked = True
            print("  Access/rate-limit gate detected. Stopping further API calls; no bypass or retry.")

    summary = {
        "experiment": "imd_marine_stage_c_preflight",
        "script_version": VERSION,
        "run_id_utc": run_id,
        "run_finished_utc": iso(utc_now()),
        "scope": "One public page request and at most one GET per documented API endpoint.",
        "results": results,
        "notes": [
            "HTTP success does not establish freshness, geographic suitability, or permission for automated reuse.",
            "A public web page and a machine-to-machine API are separate access paths.",
            "A 401/403/429 is treated as an access/rate-limit gate; the script does not retry or bypass it.",
            "The script stores compact metadata and selected sample fields only, not complete source payloads."
        ]
    }
    summary_path = out_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSummary: {summary_path.resolve()}")
    print("Share the terminal output and summary.json. Do not share credentials or personal account data.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
