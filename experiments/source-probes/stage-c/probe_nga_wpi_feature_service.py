#!/usr/bin/env python3
r"""Bounded live-query feasibility test for NGA's WPI ArcGIS Feature Service.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_nga_wpi_feature_service.py

Uses Python 3.12 standard library only. Reads public service metadata, obtains
the advertised record count, then retrieves all records in bounded pages.
Stops on access/rate-limit errors, unexpected schemas, pagination anomalies,
or the configured safety cap. No retries, keys, accounts, billing or database
writes. Results are local and excluded from Git.
"""
from __future__ import annotations

import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

VERSION = "1.0.0"
SERVICE_URL = (
    "https://vcps.nga.mil/nauticalpubs-feature/rest/services/"
    "WPI/World_Port_Index_Viewer/FeatureServer"
)
LAYER_ID = 0
PAGE_SIZE = 3000
MAX_RECORDS = 50000
TIMEOUT_SECONDS = 40
USER_AGENT = "SupplySentry2-StageC-NGA-WPI-FeatureService/1.0 (academic feasibility research)"


def utc_now():
    return datetime.now(timezone.utc)


def iso(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def get_json(url: str, params: dict | None = None) -> tuple[dict, dict]:
    full_url = url + (("?" + urlencode(params)) if params else "")
    request = Request(full_url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    })
    started = time.perf_counter()
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            body = response.read(20 * 1024 * 1024 + 1)
            if len(body) > 20 * 1024 * 1024:
                raise RuntimeError("One ArcGIS JSON response exceeded the 20 MiB safety cap.")
            meta = {
                "http_status": status,
                "content_type": response.headers.get("Content-Type"),
                "last_modified": response.headers.get("Last-Modified"),
                "etag": response.headers.get("ETag"),
                "final_url": response.geturl(),
                "response_bytes": len(body),
                "duration_seconds": round(time.perf_counter() - started, 3),
            }
    except HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("NGA returned HTTP 429. Stop and respect the service limit.") from exc
        if exc.code in (401, 403):
            raise RuntimeError(f"NGA returned HTTP {exc.code}. Stop; do not bypass access controls.") from exc
        raise RuntimeError(f"ArcGIS request failed with HTTP {exc.code}: {full_url}") from exc
    except URLError as exc:
        raise RuntimeError(f"ArcGIS request failed: {exc.reason}") from exc

    try:
        payload = json.loads(body.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError("ArcGIS endpoint did not return valid UTF-8 JSON.") from exc
    if isinstance(payload, dict) and payload.get("error"):
        err = payload["error"]
        raise RuntimeError(
            f"ArcGIS error {err.get('code')}: {err.get('message')} "
            f"{err.get('details', [])}"
        )
    return payload, meta


def write_csv(path: Path, features: list[dict], fields: list[dict]) -> None:
    names = [f.get("name") for f in fields if f.get("name")]
    if not names:
        names = sorted({k for feat in features for k in feat.get("attributes", {})})
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=names, extrasaction="ignore")
        writer.writeheader()
        for feature in features:
            writer.writerow(feature.get("attributes") or {})


def main() -> int:
    started = utc_now()
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    root = Path(__file__).resolve().parents[3]
    out = root / "data" / "source-experiments" / "stage-c" / "nga-wpi-feature-service" / f"run_{run_id}"
    out.mkdir(parents=True, exist_ok=False)
    summary_path = out / "summary.json"
    layer_url = f"{SERVICE_URL}/{LAYER_ID}"
    query_url = f"{layer_url}/query"
    summary = {
        "probe": "NGA WPI ArcGIS Feature Service",
        "version": VERSION,
        "run_id": run_id,
        "started_at_utc": iso(started),
        "service_url": SERVICE_URL,
        "layer_id": LAYER_ID,
        "requested_page_size": PAGE_SIZE,
        "max_records_safety_cap": MAX_RECORDS,
        "timeout_seconds": TIMEOUT_SECONDS,
        "automatic_retries": False,
        "authentication": "No key or account supplied or assumed.",
        "output_directory": str(out),
        "purpose": "Verify whether WPI can be retrieved programmatically from the official NGA ArcGIS service.",
        "limitations": [
            "This is a reference-data retrieval test, not live port operations or vessel tracking.",
            "A successful public query does not by itself settle reuse, retention, display or redistribution terms.",
            "Service metadata and records may change; preserve retrieval time and source metadata.",
        ],
    }
    try:
        print("SupplySentry2 | NGA WPI ArcGIS Feature Service validation")
        print(f"Run ID: {run_id}")
        print("Step 1/4: Reading FeatureServer service metadata...")
        service, service_http = get_json(SERVICE_URL, {"f": "pjson"})
        summary["service_http"] = service_http
        summary["service_metadata"] = {
            k: service.get(k) for k in (
                "currentVersion", "serviceDescription", "hasVersionedData",
                "supportsDisconnectedEditing", "supportedQueryFormats",
                "maxRecordCount", "layers", "tables", "capabilities",
            )
        }
        layer_entry = next((x for x in service.get("layers", []) if x.get("id") == LAYER_ID), None)
        if layer_entry is None:
            raise RuntimeError(f"Expected layer {LAYER_ID} not advertised by FeatureServer.")

        print("Step 2/4: Reading WPI layer schema and query capabilities...")
        layer, layer_http = get_json(layer_url, {"f": "pjson"})
        summary["layer_http"] = layer_http
        fields = layer.get("fields", [])
        field_names = [f.get("name") for f in fields if f.get("name")]
        layer_limit = layer.get("maxRecordCount") or service.get("maxRecordCount") or PAGE_SIZE
        page_size = min(PAGE_SIZE, int(layer_limit))
        advanced = layer.get("advancedQueryCapabilities") or {}
        summary["pagination_capabilities"] = {
            "supports_pagination": advanced.get("supportsPagination"),
            "supports_order_by": advanced.get("supportsOrderBy"),
            "effective_page_size": page_size,
        }
        if advanced.get("supportsPagination") is False:
            raise RuntimeError(
                "The Feature Service explicitly reports that pagination is unsupported. "
                "No bulk query attempted; an ObjectID-based retrieval strategy is needed."
            )
        summary["layer_metadata"] = {
            k: layer.get(k) for k in (
                "id", "name", "type", "geometryType", "objectIdField",
                "globalIdField", "displayField", "maxRecordCount",
                "capabilities", "advancedQueryCapabilities",
                "extent", "spatialReference",
            )
        }
        summary["fields"] = fields
        if not field_names:
            raise RuntimeError("Layer metadata contains no field definitions.")
        oid_field = layer.get("objectIdField") or next(
            (f["name"] for f in fields if f.get("type") == "esriFieldTypeOID"), None
        )
        if not oid_field:
            raise RuntimeError("Could not identify the layer ObjectID field.")
        summary["object_id_field"] = oid_field

        print("Step 3/4: Checking count and retrieving bounded pages...")
        count_payload, count_http = get_json(query_url, {
            "where": "1=1", "returnCountOnly": "true", "f": "json"
        })
        count = count_payload.get("count")
        if not isinstance(count, int) or count < 0:
            raise RuntimeError(f"Unexpected count response: {count_payload}")
        summary["count_http"] = count_http
        summary["advertised_record_count"] = count
        if count > MAX_RECORDS:
            raise RuntimeError(
                f"Advertised count {count} exceeds safety cap {MAX_RECORDS}; "
                "no bulk retrieval attempted. Review paging strategy first."
            )

        features = []
        page_log = []
        offset = 0
        while offset < count:
            params = {
                "where": "1=1",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "4326",
                "orderByFields": oid_field,
                "resultOffset": offset,
                "resultRecordCount": page_size,
                "f": "json",
            }
            page, page_http = get_json(query_url, params)
            batch = page.get("features")
            if not isinstance(batch, list):
                raise RuntimeError(f"Page at offset {offset} has no features array.")
            page_log.append({
                "offset": offset,
                "returned": len(batch),
                "exceeded_transfer_limit": page.get("exceededTransferLimit"),
                "http": page_http,
            })
            if not batch and offset < count:
                raise RuntimeError(f"Empty page at offset {offset} before advertised count {count}.")
            features.extend(batch)
            if len(features) > MAX_RECORDS:
                raise RuntimeError(f"Retrieved rows exceeded safety cap {MAX_RECORDS}.")
            if page.get("exceededTransferLimit") and len(batch) >= page_size:
                pass
            offset += len(batch)
            print(f"  Retrieved {len(features)} / {count} records")
            if len(batch) < page_size and len(features) < count:
                raise RuntimeError(
                    f"Short page ({len(batch)}) before advertised count reached; "
                    "possible service pagination inconsistency."
                )

        summary["pages"] = page_log
        summary["retrieved_record_count"] = len(features)
        if len(features) != count:
            raise RuntimeError(f"Retrieved {len(features)} records but count endpoint advertised {count}.")

        ids = []
        missing_object_ids = 0
        for feature in features:
            value = (feature.get("attributes") or {}).get(oid_field)
            if value is None:
                missing_object_ids += 1
            else:
                ids.append(value)
        summary["object_id_validation"] = {
            "missing": missing_object_ids,
            "unique": len(set(ids)),
            "duplicate_count": len(ids) - len(set(ids)),
        }
        if missing_object_ids or len(set(ids)) != len(features):
            raise RuntimeError("ObjectID missingness or duplicates detected in retrieved feature set.")

        print("Step 4/4: Saving local audit files...")
        raw_path = out / "features.json"
        raw_bytes = json.dumps(features, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        raw_path.write_bytes(raw_bytes)
        digest = hashlib.sha256(raw_bytes).hexdigest()
        csv_path = out / "features.csv"
        write_csv(csv_path, features, fields)
        summary["saved_data"] = {
            "features_json": str(raw_path),
            "features_json_bytes": len(raw_bytes),
            "features_json_sha256": digest,
            "features_csv": str(csv_path),
            "features_csv_bytes": csv_path.stat().st_size,
        }
        summary["outcome"] = "FEATURE_SERVICE_QUERIED_AND_ALL_RECORDS_RETRIEVED"
        summary["finished_at_utc"] = iso(utc_now())
        summary["duration_seconds"] = round((utc_now() - started).total_seconds(), 3)
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Result: {len(features)} records retrieved in {len(page_log)} page(s).")
        print("Summary:", summary_path)
        print("CSV:", csv_path)
        print("No database, production project files or Git-tracked data were changed.")
        return 0
    except Exception as exc:
        summary["outcome"] = "FAILED_OR_BLOCKED"
        summary["error"] = f"{type(exc).__name__}: {exc}"
        summary["finished_at_utc"] = iso(utc_now())
        summary["duration_seconds"] = round((utc_now() - started).total_seconds(), 3)
        try:
            summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass
        print(f"ERROR: {type(exc).__name__}: {exc}")
        print("Partial summary:", summary_path)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
