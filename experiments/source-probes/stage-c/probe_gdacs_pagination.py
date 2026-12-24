#!/usr/bin/env python3
r"""Bounded GDACS pagination verification for SupplySentry2 Stage C.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_gdacs_pagination.py

Makes exactly two GET requests for the same 14-day search:
one default first page and one explicit pagenumber=2 request.
No retries and no unbounded pagination. Raw output stays local.
"""
from __future__ import annotations

import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH"
EVENT_TYPES = ("EQ", "TC", "FL")
ALERT_LEVELS = ("red", "orange", "green")
PAGE_SIZE = 100
TIMEOUT_SECONDS = 30
USER_AGENT = "SupplySentry2-StageC-Feasibility/1.0 (academic research)"
OUTPUT_ROOT = Path("data/source-experiments/stage-c/gdacs-pagination")


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def extract_event_ids(payload: object) -> list[str]:
    if not isinstance(payload, dict) or not isinstance(payload.get("features"), list):
        return []
    ids = []
    for feature in payload["features"]:
        if not isinstance(feature, dict):
            continue
        props = feature.get("properties")
        if not isinstance(props, dict):
            continue
        event_id = props.get("eventid")
        if event_id not in (None, ""):
            ids.append(str(event_id))
    return ids


def fetch_page(output_dir: Path, label: str, params: dict) -> dict:
    url = f"{BASE_URL}?{urlencode(params)}"
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/geo+json, application/json",
        },
    )
    result = {
        "label": label,
        "url": url,
        "http_status": None,
        "duration_seconds": None,
        "content_type": None,
        "response_bytes": 0,
        "sha256": None,
        "outcome": None,
        "error": None,
        "geojson_type": None,
        "feature_count": 0,
        "event_id_count": 0,
        "unique_event_id_count": 0,
        "duplicate_event_id_count": 0,
        "event_type_counts": {},
        "alert_level_counts": {},
        "event_ids": [],
    }
    started = time.perf_counter()
    body = b""
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read()
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type")
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["response_bytes"] = len(body)
        result["sha256"] = hashlib.sha256(body).hexdigest()
        (output_dir / f"raw_response_{label}.json").write_bytes(body)

        payload = json.loads(body.decode("utf-8")) if body else None
        if not isinstance(payload, dict) or not isinstance(payload.get("features"), list):
            result["outcome"] = "JSON_PARSED_UNEXPECTED_SHAPE"
            result["geojson_type"] = payload.get("type") if isinstance(payload, dict) else None
            return result

        features = payload["features"]
        ids = extract_event_ids(payload)
        id_counts = Counter(ids)
        event_types = Counter()
        alert_levels = Counter()
        for feature in features:
            if not isinstance(feature, dict):
                continue
            props = feature.get("properties")
            if not isinstance(props, dict):
                continue
            if props.get("eventtype") not in (None, ""):
                event_types[str(props["eventtype"])] += 1
            if props.get("alertlevel") not in (None, ""):
                alert_levels[str(props["alertlevel"])] += 1

        result.update({
            "outcome": (
                "GEOJSON_FEATURE_COLLECTION_PARSED"
                if payload.get("type") == "FeatureCollection"
                else "JSON_FEATURES_ARRAY_PARSED_NONSTANDARD"
            ),
            "geojson_type": payload.get("type"),
            "feature_count": len(features),
            "event_id_count": len(ids),
            "unique_event_id_count": len(id_counts),
            "duplicate_event_id_count": sum(count - 1 for count in id_counts.values() if count > 1),
            "event_type_counts": dict(event_types),
            "alert_level_counts": dict(alert_levels),
            "event_ids": ids,
        })
    except HTTPError as exc:
        body = exc.read()
        result["http_status"] = exc.code
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["response_bytes"] = len(body)
        result["sha256"] = hashlib.sha256(body).hexdigest()
        result["outcome"] = "HTTP_ERROR"
        result["error"] = str(exc)
        (output_dir / f"raw_response_{label}.json").write_bytes(body)
        if exc.code in (401, 403, 429):
            result["stop_reason"] = "Access/rate-limit response; do not retry or bypass."
    except (URLError, TimeoutError, OSError) as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "REQUEST_FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "JSON_PARSE_FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "UNEXPECTED_ERROR"
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def main() -> int:
    started_at = datetime.now(timezone.utc)
    run_id = started_at.strftime("%Y%m%dT%H%M%SZ")
    started_at_utc = utc_iso(started_at)
    from_date = (started_at.date() - timedelta(days=14)).isoformat()
    to_date = started_at.date().isoformat()
    output_dir = OUTPUT_ROOT / f"run_{run_id}"
    output_dir.mkdir(parents=True, exist_ok=True)

    common_params = {
        "eventlist": ";".join(EVENT_TYPES),
        "fromdate": from_date,
        "todate": to_date,
        "alertlevel": ";".join(ALERT_LEVELS),
        "pagesize": str(PAGE_SIZE),
    }
    page_1 = fetch_page(output_dir, "page_1_default", common_params)
    page_2_params = {**common_params, "pagenumber": "2"}
    page_2 = fetch_page(output_dir, "page_2_pagenumber_2", page_2_params)

    ids_1 = set(page_1.get("event_ids", []))
    ids_2 = set(page_2.get("event_ids", []))
    comparison = {
        "page_1_unique_ids": len(ids_1),
        "page_2_unique_ids": len(ids_2),
        "page_2_ids_overlapping_page_1": len(ids_1.intersection(ids_2)),
        "page_2_new_unique_ids": len(ids_2 - ids_1),
        "page_2_is_distinct_from_page_1": bool(ids_2) and ids_2 != ids_1,
        "two_page_window_is_proven_complete": False,
        "interpretation": (
            "Page 2 returned event IDs not present on the default first page; "
            "this supports pagination, but does not prove the full search is exhausted."
            if ids_2 - ids_1
            else "No new page-2 event IDs were confirmed. Inspect page status/counts; "
                 "pagination is not yet validated."
        ),
    }
    summary = {
        "run_id": run_id,
        "started_at_utc": started_at_utc,
        "request": {
            "event_types": list(EVENT_TYPES),
            "alert_levels": list(ALERT_LEVELS),
            "from_date": from_date,
            "to_date": to_date,
            "pagesize": PAGE_SIZE,
            "page_requests": [
                "default first page (no pagenumber parameter)",
                "explicit pagenumber=2",
            ],
            "request_count": 2,
            "timeout_seconds": TIMEOUT_SECONDS,
            "retries": 0,
        },
        "pages": [page_1, page_2],
        "comparison": comparison,
        "limitations": [
            "This is a two-page pagination test, not an exhaustive multi-page harvest.",
            "A full 100-record page may indicate more results; this script does not continue beyond page 2.",
            "Distinct page IDs demonstrate that pagenumber=2 returns additional records, not that all matching records have been retrieved.",
            "A zero local-coordinate count would not prove absence of nearby impact; event geometry and hazard-specific impact areas need separate spatial analysis.",
            "GDACS alerts and automatic impact estimates require validation against authoritative sources.",
            "An event record does not prove that a port, road, airport, route or shipment was disrupted.",
            "This test does not establish storage, dashboard display or redistribution rights.",
        ],
    }
    summary_path = output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("SupplySentry2 | GDACS pagination probe")
    print(f"Run ID: {run_id}")
    print(f"Date window: {from_date} through {to_date} (UTC dates)")
    print(f"Requests: 2; default first page + pagenumber=2; no retries; {TIMEOUT_SECONDS}-second timeout")
    for page in (page_1, page_2):
        print(
            f"{page['label']}: HTTP {page['http_status']} | {page['outcome']} | "
            f"features={page['feature_count']} | bytes={page['response_bytes']} | "
            f"duration={page['duration_seconds']}s"
        )
        if page.get("event_type_counts"):
            print(f"  types={page['event_type_counts']} | alerts={page['alert_level_counts']}")
        if page.get("error"):
            print(f"  error={page['error']}")
    print(
        "Page comparison: "
        f"overlap={comparison['page_2_ids_overlapping_page_1']} | "
        f"new page-2 IDs={comparison['page_2_new_unique_ids']}"
    )
    print(comparison["interpretation"])
    print(f"Summary: {summary_path}")
    print("No database or production project files were changed.")

    return 0 if all(
        page["outcome"] == "GEOJSON_FEATURE_COLLECTION_PARSED"
        and page["http_status"] == 200
        for page in (page_1, page_2)
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
