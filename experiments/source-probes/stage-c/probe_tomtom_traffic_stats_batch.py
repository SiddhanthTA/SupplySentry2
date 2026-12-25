#!/usr/bin/env python3
"""Bounded inventory/preflight for TomTom Traffic Stats Batch sample delivery.

This first pass only lists blob metadata. It does not download Avro files.
SAS credentials are entered interactively, never passed on the command line,
printed, persisted, or included in output URLs.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse, parse_qs
from urllib.request import Request, build_opener, HTTPRedirectHandler

SCRIPT_VERSION = "1.0.0"
AZURE_API_VERSION = "2023-11-03"
MAX_RESULTS_PER_PREFIX = 5000
MAX_RESPONSE_BYTES = 32 * 1024 * 1024
TIMEOUT_SECONDS = 30
MAX_REQUESTS = 2
OUTPUT_ROOT = Path("data/source-experiments/stage-c/tomtom-traffic-stats-batch")
PREFIXES = ("segmentsV6/", "all/")
MAP_VERSION_RE = re.compile(r"^\d{4}\.\d{2}\.\d+$")
TILE_RE = re.compile(r"^\d+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def validate_storage_names(account: str, container: str) -> None:
    if not re.fullmatch(r"[a-z0-9]{3,24}", account):
        raise ValueError("Storage account name is not in the expected Azure format.")
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{1,61}[a-z0-9])?", container):
        raise ValueError("Container name is not in the expected Azure format.")


def normalize_sas_token(value: str) -> str:
    token = value.strip().lstrip("?&")
    if not token or "\n" in token or "\r" in token or "://" in token:
        raise ValueError("Enter the SAS query string only, not a full URL.")
    parts = parse_qs(token, keep_blank_values=True)
    if "sig" not in parts:
        raise ValueError("The supplied value does not look like an Azure SAS query string.")
    permissions = parts.get("sp", [""])[0]
    if "l" not in permissions:
        raise ValueError("The SAS token does not advertise list permission; stop and check the delivery details.")
    return token


def sas_expiry_status(token: str) -> dict:
    values = parse_qs(token, keep_blank_values=True)
    expiry = values.get("se", [None])[0]
    permissions = values.get("sp", [""])[0]
    result = {
        "expiry_present": bool(expiry),
        "read_permission_advertised": "r" in permissions,
        "list_permission_advertised": "l" in permissions,
        "expiry_utc": expiry,
        "expired": False,
    }
    if expiry:
        try:
            parsed = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            result["expired"] = parsed <= datetime.now(timezone.utc)
        except ValueError:
            result["expiry_parse_warning"] = "SAS expiry could not be parsed; Azure will decide validity."
    return result


def build_list_url(account: str, container: str, token: str, prefix: str) -> str:
    validate_storage_names(account, container)
    if prefix not in PREFIXES:
        raise ValueError("Only the two documented Traffic Stats Batch prefixes may be listed.")
    query = urlencode({
        "restype": "container",
        "comp": "list",
        "prefix": prefix,
        "maxresults": str(MAX_RESULTS_PER_PREFIX),
    })
    return f"https://{account}.blob.core.windows.net/{container}?{token}&{query}"


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _child_text(element: ET.Element, wanted: str) -> str | None:
    for child in element.iter():
        if _local_name(child.tag) == wanted and child is not element:
            return child.text
    return None


def parse_blob_listing(xml_bytes: bytes) -> dict:
    root = ET.fromstring(xml_bytes)
    blobs = []
    for element in root.iter():
        if _local_name(element.tag) != "Blob":
            continue
        name = _child_text(element, "Name")
        if not name:
            continue
        size_text = _child_text(element, "Content-Length")
        try:
            size = int(size_text) if size_text is not None else None
        except ValueError:
            size = None
        blobs.append({
            "name": name,
            "size_bytes": size,
            "last_modified": _child_text(element, "Last-Modified"),
            "etag": _child_text(element, "Etag"),
            "content_type": _child_text(element, "Content-Type"),
        })
    marker = None
    for element in root.iter():
        if _local_name(element.tag) == "NextMarker":
            marker = element.text or None
            break
    return {"blobs": blobs, "has_more": bool(marker)}


def classify_blob_path(name: str) -> dict | None:
    parts = [part for part in name.strip("/").split("/") if part]
    if len(parts) >= 5 and parts[0] == "segmentsV6" and parts[1] == "OPEN_DSEG":
        map_version, tile = parts[2], parts[3]
        if MAP_VERSION_RE.fullmatch(map_version) and TILE_RE.fullmatch(tile):
            return {
                "kind": "road_network",
                "map_version": map_version,
                "tile_id": tile,
                "date": None,
            }
    if len(parts) >= 6 and parts[0] == "all" and parts[1] == "OPEN_DSEG":
        map_version, tile, date = parts[2], parts[3], parts[4]
        if MAP_VERSION_RE.fullmatch(map_version) and TILE_RE.fullmatch(tile) and DATE_RE.fullmatch(date):
            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                return None
            return {
                "kind": "traffic_stats",
                "map_version": map_version,
                "tile_id": tile,
                "date": date,
            }
    return None


def build_pair_candidates(blobs: list[dict]) -> list[dict]:
    networks = defaultdict(list)
    stats = defaultdict(list)
    for blob in blobs:
        parsed = classify_blob_path(blob["name"])
        if not parsed:
            continue
        enriched = {**blob, **parsed}
        key = (parsed["map_version"], parsed["tile_id"])
        if parsed["kind"] == "road_network":
            networks[key].append(enriched)
        else:
            stats[(parsed["map_version"], parsed["tile_id"], parsed["date"])].append(enriched)

    candidates = []
    for (map_version, tile, date), stat_files in stats.items():
        network_files = networks.get((map_version, tile), [])
        if not network_files:
            continue
        network_bytes = sum(item["size_bytes"] or 0 for item in network_files)
        stats_bytes = sum(item["size_bytes"] or 0 for item in stat_files)
        candidates.append({
            "map_version": map_version,
            "tile_id": tile,
            "date": date,
            "network_file_count": len(network_files),
            "traffic_file_count": len(stat_files),
            "network_bytes_total": network_bytes,
            "traffic_bytes_total": stats_bytes,
            "combined_bytes": network_bytes + stats_bytes,
            "network_paths": [item["name"] for item in network_files],
            "traffic_paths": [item["name"] for item in stat_files],
        })
    candidates.sort(key=lambda item: (item["combined_bytes"], item["date"], item["tile_id"]))
    return candidates[:20]


def _read_listing(account: str, container: str, token: str, prefix: str) -> dict:
    url = build_list_url(account, container, token, prefix)
    request = Request(url, headers={
        "x-ms-version": AZURE_API_VERSION,
        "User-Agent": "SupplySentry2-StageC-TomTomBatchInventory/1.0",
    })
    opener = build_opener(NoRedirectHandler())
    started = time.monotonic()
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
            status = response.status
            headers = response.headers
    except HTTPError as exc:
        return {
            "prefix": prefix,
            "http_status": exc.code,
            "status": "BLOCKED_OR_FAILED",
            "azure_error_code": exc.headers.get("x-ms-error-code") if exc.headers else None,
            "request_id": exc.headers.get("x-ms-request-id") if exc.headers else None,
            "duration_seconds": round(time.monotonic() - started, 3),
            "blobs": [],
            "has_more": False,
        }
    except (URLError, TimeoutError, OSError):
        return {
            "prefix": prefix,
            "http_status": None,
            "status": "REQUEST_FAILED",
            "error_type": "network_or_io_error",
            "duration_seconds": round(time.monotonic() - started, 3),
            "blobs": [],
            "has_more": False,
        }

    if status != 200:
        return {
            "prefix": prefix,
            "http_status": status,
            "status": "UNEXPECTED_HTTP_STATUS",
            "duration_seconds": round(time.monotonic() - started, 3),
            "blobs": [],
            "has_more": False,
        }
    if len(body) > MAX_RESPONSE_BYTES:
        return {
            "prefix": prefix,
            "http_status": status,
            "status": "RESPONSE_SIZE_CAP_EXCEEDED",
            "duration_seconds": round(time.monotonic() - started, 3),
            "blobs": [],
            "has_more": True,
        }
    try:
        parsed = parse_blob_listing(body)
    except ET.ParseError:
        return {
            "prefix": prefix,
            "http_status": status,
            "status": "INVALID_XML",
            "duration_seconds": round(time.monotonic() - started, 3),
            "blobs": [],
            "has_more": False,
        }

    return {
        "prefix": prefix,
        "http_status": status,
        "status": "PASS",
        "duration_seconds": round(time.monotonic() - started, 3),
        "response_bytes": len(body),
        "request_id": headers.get("x-ms-request-id"),
        **parsed,
    }


def build_plan() -> dict:
    return {
        "experiment": "TomTom Traffic Stats Batch sample inventory",
        "script_version": SCRIPT_VERSION,
        "mode": "inventory_only",
        "maximum_network_requests": MAX_REQUESTS,
        "requests": [
            {"method": "GET", "prefix": "segmentsV6/", "purpose": "List road-network Avro blob metadata only."},
            {"method": "GET", "prefix": "all/", "purpose": "List hourly traffic-stat Avro blob metadata only."},
        ],
        "limits": {
            "max_blobs_per_prefix": MAX_RESULTS_PER_PREFIX,
            "max_xml_bytes_per_response": MAX_RESPONSE_BYTES,
            "timeout_seconds": TIMEOUT_SECONDS,
            "retries": 0,
            "pagination_followed": False,
            "file_downloads": 0,
            "avro_parsing": 0,
        },
        "credentials": "Interactive hidden SAS prompt; never printed, saved, or put on command line.",
        "outputs": ["summary.json", "blob_inventory.csv"],
        "network_requests_in_plan_mode": 0,
    }


def write_outputs(run_dir: Path, summary: dict, blobs: list[dict]) -> tuple[Path, Path]:
    run_dir.mkdir(parents=True, exist_ok=True)
    summary_path = run_dir / "summary.json"
    manifest_path = run_dir / "blob_inventory.csv"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    fields = [
        "name", "kind", "map_version", "tile_id", "date",
        "size_bytes", "last_modified", "etag", "content_type",
    ]
    with manifest_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for blob in blobs:
            parsed = classify_blob_path(blob["name"]) or {}
            writer.writerow({**blob, **parsed})
    return summary_path, manifest_path


def run_inventory() -> int:
    print("TomTom Traffic Stats Batch: bounded sample inventory")
    print("This run lists blob metadata only. It downloads zero files and does not parse Avro.")
    print("Start the 60-day Traffic Stats Batch evaluation in MyTomTom and select a sample area first.")
    print("If the portal asks for payment details, a paid plan, or a purchase commitment, stop without proceeding.")
    confirmation = input("Have you started the Batch evaluation and received the Azure delivery details? Type YES to continue: ").strip()
    if confirmation != "YES":
        print("BLOCKED: evaluation/delivery confirmation was not provided. No network requests made.")
        return 2

    sample_label = input("Sample area label shown by TomTom (do not enter credentials here): ").strip()[:120]
    account = input("Azure storage account name: ").strip()
    container = input("Azure container name: ").strip()
    try:
        validate_storage_names(account, container)
    except ValueError as exc:
        print(f"BLOCKED: {exc}")
        return 2

    token = getpass.getpass("Azure SAS token (input hidden; paste the query string only): ")
    try:
        token = normalize_sas_token(token)
    except ValueError as exc:
        print(f"BLOCKED: {exc}")
        return 2
    expiry = sas_expiry_status(token)
    if expiry["expired"]:
        print("BLOCKED: the SAS token appears expired. No network requests made.")
        return 2
    if not expiry["read_permission_advertised"]:
        print("WARNING: token does not advertise read permission; listing may work, but a later file read may not.")
    print("SAS credential accepted for local use; value will not be printed or saved.")
    del token

    # Re-read the secret only inside this function, so it is never serialized.
    token = getpass.getpass("Enter the same SAS token again to authorize the two bounded listings (input hidden): ")
    try:
        token = normalize_sas_token(token)
    except ValueError as exc:
        print(f"BLOCKED: {exc}")
        return 2
    expiry = sas_expiry_status(token)
    if expiry["expired"]:
        print("BLOCKED: the SAS token appears expired. No network requests made.")
        return 2

    started = utc_now()
    results = []
    all_blobs = []
    for prefix in PREFIXES:
        result = _read_listing(account, container, token, prefix)
        results.append({key: value for key, value in result.items() if key != "blobs"})
        if result.get("status") == "PASS":
            for blob in result["blobs"]:
                blob["prefix"] = prefix
                all_blobs.append(blob)
        else:
            print(f"{prefix} inventory: {result.get('status')} | HTTP {result.get('http_status')}")
            if result.get("http_status") in (401, 403, 429):
                print("STOP: access/rate-limit response. No retry or alternate access path will be attempted.")
                break
        print(f"{prefix} inventory: HTTP {result.get('http_status')} | blobs={len(result.get('blobs', []))} | more={result.get('has_more', False)}")
    del token

    pairs = build_pair_candidates(all_blobs)
    prefix_summaries = {}
    for result in results:
        prefix_summaries[result["prefix"]] = {
            key: result.get(key)
            for key in ("status", "http_status", "duration_seconds", "response_bytes", "has_more", "azure_error_code", "request_id")
            if key in result
        }
    summary = {
        "experiment": "TomTom Traffic Stats Batch sample inventory",
        "script_version": SCRIPT_VERSION,
        "started_at_utc": started,
        "finished_at_utc": utc_now(),
        "sample_area_label": sample_label or None,
        "storage_credentials": {
            "account_name_recorded": False,
            "container_name_recorded": False,
            "sas_value_recorded": False,
            "sas_expiry_present": expiry["expiry_present"],
            "sas_expiry_utc": expiry.get("expiry_utc"),
            "read_permission_advertised": expiry["read_permission_advertised"],
            "list_permission_advertised": expiry["list_permission_advertised"],
        },
        "request_count": len(results),
        "maximum_requests": MAX_REQUESTS,
        "listings": prefix_summaries,
        "inventory": {
            "blob_count": len(all_blobs),
            "total_bytes": sum(blob.get("size_bytes") or 0 for blob in all_blobs),
            "road_network_blob_count": sum(bool(classify_blob_path(blob["name"]) and classify_blob_path(blob["name"])["kind"] == "road_network") for blob in all_blobs),
            "traffic_stats_blob_count": sum(bool(classify_blob_path(blob["name"]) and classify_blob_path(blob["name"])["kind"] == "traffic_stats") for blob in all_blobs),
            "unclassified_blob_count": sum(classify_blob_path(blob["name"]) is None for blob in all_blobs),
            "listing_complete": all(item.get("status") == "PASS" and not item.get("has_more") for item in results) and len(results) == len(PREFIXES),
        },
        "matched_tile_date_candidates": pairs,
        "interpretation_limits": [
            "Tile IDs are partitioning identifiers; the ID alone does not reveal geography.",
            "A matching map-version/tile path is necessary for dsegId joins but does not prove Chennai coverage.",
            "Actual segment geometry must be inspected before assigning any segment to Chennai Port or Kamarajar Port.",
            "No Avro file has been downloaded or parsed in this inventory phase.",
            "If a listing has a continuation marker, inventory is partial and no download should be selected from it yet.",
        ],
        "warnings": [],
    }
    if any(item.get("status") != "PASS" for item in results):
        summary["warnings"].append("One or more prefix listings failed; investigate only the reported status and do not retry automatically.")
    if any(item.get("has_more") for item in results):
        summary["warnings"].append("At least one prefix exceeded the one-page 5,000-blob listing cap; inventory is partial.")
    if not pairs:
        summary["warnings"].append("No same-map-version, same-tile road-network/traffic-stat file pair was identified in the listed objects.")
    run_dir = OUTPUT_ROOT / ("run_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    summary_path, manifest_path = write_outputs(run_dir, summary, all_blobs)

    print("\n===== TOMTOM BATCH INVENTORY SUMMARY =====")
    print(f"Blob objects listed: {summary['inventory']['blob_count']}")
    print(f"Road-network files: {summary['inventory']['road_network_blob_count']}")
    print(f"Traffic-stat files: {summary['inventory']['traffic_stats_blob_count']}")
    print(f"Matched map-version/tile/date candidates: {len(pairs)}")
    print(f"Inventory complete: {summary['inventory']['listing_complete']}")
    for index, pair in enumerate(pairs[:5], start=1):
        print(
            f"Candidate {index}: tile={pair['tile_id']} | map={pair['map_version']} | date={pair['date']} | "
            f"network={pair['network_bytes_total']} bytes | stats={pair['traffic_bytes_total']} bytes | "
            f"combined={pair['combined_bytes']} bytes"
        )
    for warning in summary["warnings"]:
        print(f"Warning: {warning}")
    print(f"Summary: {summary_path}")
    print(f"Manifest: {manifest_path}")
    print("No files were downloaded. Keep the inventory output local; never share SAS credentials.")
    return 0 if summary["inventory"]["listing_complete"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="TomTom Traffic Stats Batch bounded inventory preflight")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--show-plan", action="store_true", help="Print the no-network request plan.")
    mode.add_argument("--inventory", action="store_true", help="Interactively list sample blob metadata only.")
    args = parser.parse_args()
    if args.show_plan:
        print(json.dumps(build_plan(), indent=2))
        return 0
    return run_inventory()


if __name__ == "__main__":
    raise SystemExit(main())
