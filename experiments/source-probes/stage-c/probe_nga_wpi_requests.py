#!/usr/bin/env python3
r"""Small NGA WPI connectivity diagnostic using the third-party requests library.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_nga_wpi_requests.py

This is a deliberately small diagnostic, not the bulk-data probe. It performs
at most four GET requests: service metadata, layer metadata, record count and
one sample feature. It uses normal TLS certificate verification, explicit
connect/read timeouts and zero configured retries. No key, account, billing,
database or production project changes are involved.

Install requests for this Python interpreter only if it is missing:
    py -3.12 -m pip install requests
"""
from __future__ import annotations

import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import requests
    from requests.adapters import HTTPAdapter
except ImportError:
    raise SystemExit(
        "The 'requests' package is not installed for Python 3.12.\n"
        "Install it with: py -3.12 -m pip install requests"
    )

VERSION = "1.0.0"
SERVICE_URL = (
    "https://vcps.nga.mil/nauticalpubs-feature/rest/services/"
    "WPI/World_Port_Index_Viewer/FeatureServer"
)
LAYER_URL = SERVICE_URL + "/0"
QUERY_URL = LAYER_URL + "/query"
TIMEOUT = (12, 30)
USER_AGENT = "SupplySentry2-StageC-NGA-WPI-Requests-Diagnostic/1.0 (academic research)"


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def main() -> int:
    started = now_utc()
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    repo_root = Path(__file__).resolve().parents[3]
    output_dir = (
        repo_root / "data" / "source-experiments" / "stage-c"
        / "nga-wpi-requests-diagnostic" / f"run_{run_id}"
    )
    output_dir.mkdir(parents=True, exist_ok=False)
    summary_path = output_dir / "summary.json"

    summary = {
        "probe": "NGA WPI requests connectivity diagnostic",
        "version": VERSION,
        "run_id": run_id,
        "started_at_utc": iso(started),
        "python_version": platform.python_version(),
        "requests_version": requests.__version__,
        "service_url": SERVICE_URL,
        "layer_url": LAYER_URL,
        "timeout_seconds": {"connect": TIMEOUT[0], "read": TIMEOUT[1]},
        "configured_retries": 0,
        "tls_verification": True,
        "proxy_environment": {
            "http_proxy_present": bool(__import__("os").environ.get("HTTP_PROXY") or __import__("os").environ.get("http_proxy")),
            "https_proxy_present": bool(__import__("os").environ.get("HTTPS_PROXY") or __import__("os").environ.get("https_proxy")),
            "no_proxy_present": bool(__import__("os").environ.get("NO_PROXY") or __import__("os").environ.get("no_proxy")),
            "values_recorded": False,
        },
        "output_directory": str(output_dir),
        "requests": [],
        "interpretation": [
            "This probe checks a small sample only; it does not download the full WPI dataset.",
            "A successful response establishes technical reachability from this machine only.",
            "Public access does not settle automated-use, storage, display or redistribution rights.",
        ],
    }

    # Requests has no retry policy here. Keep one Session for the four sequential
    # calls and close it deterministically when the diagnostic ends.
    session = requests.Session()
    session.headers.update({
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    })
    adapter = HTTPAdapter(max_retries=0)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    def get_json(step: str, url: str, params: dict) -> dict:
        print(step)
        started_request = time.perf_counter()
        try:
            response = session.get(
                url,
                params=params,
                timeout=TIMEOUT,
                allow_redirects=True,
                verify=True,
            )
            duration = round(time.perf_counter() - started_request, 3)
            request_info = {
                "step": step,
                "http_status": response.status_code,
                "content_type": response.headers.get("Content-Type"),
                "content_length_header": response.headers.get("Content-Length"),
                "response_bytes": len(response.content),
                "elapsed_seconds": duration,
                "final_url": response.url,
                "redirect_count": len(response.history),
            }
            summary["requests"].append(request_info)
            response.raise_for_status()
            try:
                payload = response.json()
            except requests.exceptions.JSONDecodeError as exc:
                raise RuntimeError(
                    f"{step}: HTTP {response.status_code} did not contain valid JSON. "
                    f"Response preview: {response.text[:500]!r}"
                ) from exc
            if isinstance(payload, dict) and payload.get("error"):
                error = payload["error"]
                raise RuntimeError(
                    f"{step}: ArcGIS error {error.get('code')}: "
                    f"{error.get('message')} {error.get('details', [])}"
                )
            if not isinstance(payload, dict):
                raise RuntimeError(f"{step}: expected a JSON object, received {type(payload).__name__}.")
            request_info["json_top_level_keys"] = sorted(payload.keys())
            print(
                f"  HTTP {response.status_code} | {request_info['content_type']} | "
                f"{request_info['response_bytes']} bytes | {duration:.3f}s"
            )
            return payload
        except requests.exceptions.RequestException as exc:
            duration = round(time.perf_counter() - started_request, 3)
            error_info = {
                "step": step,
                "exception_type": type(exc).__name__,
                "error": str(exc),
                "elapsed_seconds": duration,
            }
            summary["requests"].append(error_info)
            raise RuntimeError(f"{step}: {type(exc).__name__}: {exc}") from exc

    try:
        print("SupplySentry2 | NGA WPI requests diagnostic")
        print(f"Run ID: {run_id}")
        service = get_json(
            "Step 1/4: Requesting FeatureServer service metadata...",
            SERVICE_URL,
            {"f": "pjson"},
        )
        summary["service_metadata"] = {
            key: service.get(key) for key in (
                "currentVersion", "serviceDescription", "supportedQueryFormats",
                "maxRecordCount", "layers", "tables", "capabilities",
            )
        }
        layers = service.get("layers") or []
        if not any(item.get("id") == 0 for item in layers):
            raise RuntimeError("Service response did not advertise expected layer ID 0.")

        layer = get_json(
            "Step 2/4: Requesting layer metadata and field schema...",
            LAYER_URL,
            {"f": "pjson"},
        )
        fields = layer.get("fields") or []
        oid_field = layer.get("objectIdField") or next(
            (field.get("name") for field in fields if field.get("type") == "esriFieldTypeOID"),
            None,
        )
        if not oid_field:
            raise RuntimeError("Layer metadata did not expose an ObjectID field.")
        summary["layer_metadata"] = {
            key: layer.get(key) for key in (
                "id", "name", "type", "geometryType", "objectIdField",
                "maxRecordCount", "capabilities", "advancedQueryCapabilities",
                "extent", "spatialReference",
            )
        }
        summary["object_id_field"] = oid_field
        summary["fields"] = fields

        count_result = get_json(
            "Step 3/4: Requesting total feature count...",
            QUERY_URL,
            {"where": "1=1", "returnCountOnly": "true", "f": "json"},
        )
        count = count_result.get("count")
        if not isinstance(count, int) or count < 0:
            raise RuntimeError(f"Unexpected count response: {count_result}")
        summary["advertised_record_count"] = count

        sample = get_json(
            "Step 4/4: Requesting one sample port feature...",
            QUERY_URL,
            {
                "where": "1=1",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "4326",
                "orderByFields": oid_field,
                "resultRecordCount": 1,
                "f": "json",
            },
        )
        features = sample.get("features")
        if not isinstance(features, list) or len(features) != 1:
            raise RuntimeError(f"Expected one sample feature; received {features!r}")
        first = features[0]
        summary["sample_feature"] = {
            "attributes": first.get("attributes"),
            "geometry": first.get("geometry"),
        }
        summary["outcome"] = "REQUESTS_METADATA_COUNT_AND_SAMPLE_QUERIES_SUCCEEDED"
        summary["finished_at_utc"] = iso(now_utc())
        summary["duration_seconds"] = round((now_utc() - started).total_seconds(), 3)
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"SUCCESS: service metadata, schema, count ({count}) and one sample feature retrieved.")
        print("Summary:", summary_path)
        print("No bulk download, database write or production project change was made.")
        return 0
    except Exception as exc:
        summary["outcome"] = "FAILED_OR_BLOCKED"
        summary["error"] = f"{type(exc).__name__}: {exc}"
        summary["finished_at_utc"] = iso(now_utc())
        summary["duration_seconds"] = round((now_utc() - started).total_seconds(), 3)
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"ERROR: {type(exc).__name__}: {exc}")
        print("Partial summary:", summary_path)
        return 1
    finally:
        session.close()


if __name__ == "__main__":
    raise SystemExit(main())
