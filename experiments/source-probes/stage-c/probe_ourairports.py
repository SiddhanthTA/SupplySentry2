#!/usr/bin/env python3
r"""Bounded OurAirports reference-data snapshot and validation probe.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_ourairports.py

Downloads four official CSV snapshots (airports, runways, countries, regions),
then checks schema, identifiers, coordinates, India coverage, selected airport
crosswalks and runway foreign keys. Standard library only. No API key, account,
database, production connector or automatic retry is used.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "https://davidmegginson.github.io/ourairports-data"
TIMEOUT_SECONDS = 45
MAX_FILE_BYTES = 35 * 1024 * 1024
USER_AGENT = "SupplySentry2-StageC-Feasibility/1.0 (academic research)"
OUTPUT_ROOT = Path("data/source-experiments/stage-c/ourairports")

DATASETS = {
    "airports": {
        "filename": "airports.csv",
        "required": ["id", "ident", "type", "name", "latitude_deg", "longitude_deg", "iso_country"],
    },
    "runways": {
        "filename": "runways.csv",
        "required": ["id", "airport_ref", "airport_ident", "length_ft", "width_ft", "surface", "closed"],
    },
    "countries": {
        "filename": "countries.csv",
        "required": ["id", "code", "name"],
    },
    "regions": {
        "filename": "regions.csv",
        "required": ["id", "code", "iso_country", "name"],
    },
}

# These airports are coverage comparators, not assumptions about source completeness.
# VOMM is the primary cross-check against the earlier AviationWeather.gov sample.
TARGET_AIRPORTS = {
    "Chennai": {"codes": ["VOMM", "MAA"], "role": "pilot airport"},
    "Mumbai": {"codes": ["VABB", "BOM"], "role": "fallback-region comparator"},
    # The 2026 IATA-code transfer means these are two separate aerodromes, not duplicate airport records.
    "Visakhapatnam — INS Dega (VOVZ)": {"codes": ["VOVZ"], "role": "legacy civil enclave / non-scheduled and military-use reference"},
    "Bhogapuram — Alluri Sitarama Raju International Airport (VOVI / VTZ)": {
        "codes": ["VOVI", "VTZ"],
        "role": "current scheduled-commercial airport serving the Visakhapatnam region",
    },
    "Kolkata": {"codes": ["VECC", "CCU"], "role": "India coverage comparator"},
    "Cochin": {"codes": ["VOCI", "COK"], "role": "India coverage comparator"},
}
AIRPORT_CODE_FIELDS = ("ident", "icao_code", "gps_code", "iata_code", "local_code")
CLOSED_TYPES = {"closed", "closed_airport"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download and validate a bounded OurAirports CSV snapshot.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_ROOT,
        help="Base output directory; a timestamped run folder is created inside it.",
    )
    return parser.parse_args()


def make_run_dir(base: Path, run_id: str) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    candidate = base / f"run_{run_id}"
    suffix = 1
    while candidate.exists():
        candidate = base / f"run_{run_id}_{suffix:02d}"
        suffix += 1
    candidate.mkdir(parents=True)
    return candidate


def download_csv(key: str, output_dir: Path) -> dict:
    spec = DATASETS[key]
    url = f"{BASE_URL}/{spec['filename']}"
    destination = output_dir / spec["filename"]
    partial = destination.with_suffix(destination.suffix + ".part")
    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/csv, text/plain, application/octet-stream;q=0.9, */*;q=0.5",
        },
        method="GET",
    )
    started = time.perf_counter()
    result = {
        "dataset": key,
        "url": url,
        "retrieved_at_utc": utc_now(),
        "http_status": None,
        "final_url": None,
        "content_type": None,
        "content_length_header": None,
        "last_modified": None,
        "etag": None,
        "bytes_downloaded": 0,
        "duration_seconds": None,
        "sha256": None,
        "outcome": None,
        "error": None,
    }
    digest = hashlib.sha256()
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            result["http_status"] = response.status
            result["final_url"] = response.geturl()
            result["content_type"] = response.headers.get("Content-Type")
            result["content_length_header"] = response.headers.get("Content-Length")
            result["last_modified"] = response.headers.get("Last-Modified")
            result["etag"] = response.headers.get("ETag")
            declared = response.headers.get("Content-Length")
            if declared:
                try:
                    declared_bytes = int(declared)
                except ValueError:
                    declared_bytes = None
                if declared_bytes is not None and declared_bytes > MAX_FILE_BYTES:
                    result["outcome"] = "SAFETY_SIZE_LIMIT_EXCEEDED"
                    result["error"] = f"Declared file size {declared_bytes} exceeds {MAX_FILE_BYTES} bytes."
                    return result
            with partial.open("wb") as output:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    result["bytes_downloaded"] += len(chunk)
                    if result["bytes_downloaded"] > MAX_FILE_BYTES:
                        raise ValueError(f"Downloaded data exceeded {MAX_FILE_BYTES} byte safety cap.")
                    digest.update(chunk)
                    output.write(chunk)
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["sha256"] = digest.hexdigest()
        if result["http_status"] != 200:
            result["outcome"] = "UNEXPECTED_HTTP_STATUS"
            result["error"] = f"Expected HTTP 200, received {result['http_status']}."
            partial.unlink(missing_ok=True)
            return result
        if result["bytes_downloaded"] == 0:
            result["outcome"] = "EMPTY_BODY"
            partial.unlink(missing_ok=True)
            return result
        partial.replace(destination)
        result["outcome"] = "DOWNLOADED"
        result["local_path"] = str(destination)
        return result
    except HTTPError as exc:
        result["http_status"] = exc.code
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "HTTP_ERROR"
        result["error"] = str(exc)
        result["stop_remaining_requests"] = exc.code in (401, 403, 429)
        partial.unlink(missing_ok=True)
        return result
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "DOWNLOAD_FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        partial.unlink(missing_ok=True)
        return result
    except Exception as exc:
        result["duration_seconds"] = round(time.perf_counter() - started, 3)
        result["outcome"] = "UNEXPECTED_ERROR"
        result["error"] = f"{type(exc).__name__}: {exc}"
        partial.unlink(missing_ok=True)
        return result


def read_csv(path: Path, required_fields: list[str]) -> tuple[list[str], list[dict]]:
    csv.field_size_limit(10 * 1024 * 1024)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate CSV header names in {path.name}.")
        missing = [field for field in required_fields if field not in headers]
        if missing:
            raise ValueError(f"{path.name} is missing required columns: {missing}")
        rows = []
        for row in reader:
            if None in row:
                raise ValueError(f"{path.name} contains a row with more values than header columns.")
            rows.append({key: (value or "").strip() for key, value in row.items()})
    return headers, rows


def number(value: str) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def count_nonempty(rows: list[dict], field: str) -> dict:
    count = sum(1 for row in rows if row.get(field, "").strip() != "")
    return {"populated": count, "missing": len(rows) - count, "completeness_pct": round(count * 100 / len(rows), 2) if rows else None}


def duplicate_values(values: list[str], limit: int = 30) -> dict:
    counts = Counter(value for value in values if value)
    duplicates = [{"value": value, "count": count} for value, count in counts.items() if count > 1]
    duplicates.sort(key=lambda item: (-item["count"], item["value"]))
    return {"duplicate_key_count": len(duplicates), "excess_occurrences": sum(item["count"] - 1 for item in duplicates), "examples": duplicates[:limit]}


def coordinate_audit(rows: list[dict]) -> dict:
    missing_pairs = 0
    one_sided = 0
    invalid = 0
    zero_zero = 0
    parsed = 0
    for row in rows:
        lat_raw, lon_raw = row.get("latitude_deg", ""), row.get("longitude_deg", "")
        if not lat_raw and not lon_raw:
            missing_pairs += 1
            continue
        if not lat_raw or not lon_raw:
            one_sided += 1
            continue
        lat, lon = number(lat_raw), number(lon_raw)
        if lat is None or lon is None or not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            invalid += 1
            continue
        parsed += 1
        if lat == 0 and lon == 0:
            zero_zero += 1
    return {
        "rows": len(rows),
        "valid_coordinate_pairs": parsed,
        "missing_both": missing_pairs,
        "only_one_coordinate_present": one_sided,
        "invalid_or_out_of_range": invalid,
        "zero_zero_pairs_flagged": zero_zero,
        "valid_pair_pct_of_all_rows": round(parsed * 100 / len(rows), 2) if rows else None,
    }


def airport_code_values(row: dict) -> dict:
    return {field: row.get(field) or None for field in AIRPORT_CODE_FIELDS if field in row}


def summarize_airport(row: dict, matched_by: list[str]) -> dict:
    return {
        "id": row.get("id"),
        "ident": row.get("ident"),
        "name": row.get("name"),
        "type": row.get("type"),
        "municipality": row.get("municipality"),
        "iso_country": row.get("iso_country"),
        "iso_region": row.get("iso_region"),
        "codes": airport_code_values(row),
        "latitude_deg": row.get("latitude_deg") or None,
        "longitude_deg": row.get("longitude_deg") or None,
        "elevation_ft": row.get("elevation_ft") or None,
        "scheduled_service": row.get("scheduled_service") or None,
        "matched_by": matched_by,
    }


def main() -> int:
    args = parse_args()
    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    output_dir = make_run_dir(args.output_dir, run_id)
    print("SupplySentry2 | OurAirports Stage C reference-data probe")
    print(f"Run ID: {run_id}")
    print(f"Started UTC: {started.isoformat(timespec='seconds').replace('+00:00', 'Z')}")
    print("Datasets: airports.csv, runways.csv, countries.csv, regions.csv")
    print("Request policy: one sequential GET per file; 45-second timeout; no retries")
    print(f"Per-file safety cap: {MAX_FILE_BYTES // (1024 * 1024)} MiB")
    print(f"Output: {output_dir}")

    downloads = []
    downloaded_paths = {}
    for key in DATASETS:
        result = download_csv(key, output_dir)
        downloads.append(result)
        print(
            f"{key.upper()}: HTTP {result['http_status']} | {result['outcome']} | "
            f"bytes={result['bytes_downloaded']} | duration={result['duration_seconds']}s"
        )
        if result.get("error"):
            print(f"  Detail: {result['error']}")
            break
        downloaded_paths[key] = output_dir / DATASETS[key]["filename"]
        time.sleep(0.5)

    summary = {
        "source": "OurAirports",
        "run_id": run_id,
        "started_at_utc": started.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "base_url": BASE_URL,
        "request_policy": {
            "max_requests": len(DATASETS),
            "requests_made": len(downloads),
            "timeout_seconds": TIMEOUT_SECONDS,
            "automatic_retries": False,
            "sequential_requests": True,
            "per_file_max_bytes": MAX_FILE_BYTES,
        },
        "downloads": downloads,
        "dataset_audit": {},
        "limitations": [
            "This is a static reference snapshot, not live flight status, schedules, delays, NOTAMs, airport closure confirmation or cargo movement data.",
            "The provider releases the datasets to the public domain but gives no guarantee of accuracy or fitness for use.",
            "A file Last-Modified timestamp is not proof that every underlying airport or runway record was surveyed or updated on that date.",
            "Community-maintained coordinates, codes and runway attributes require independent verification before operational use.",
            "A runway row or closed flag is reference data and is not proof of current operational availability or regulatory approval.",
            "The selected airport list is a pilot/fallback coverage check, not an exhaustive assessment of all Indian airports.",
        ],
        "errors": [],
    }

    parsed = {}
    for key in downloaded_paths:
        try:
            headers, rows = read_csv(downloaded_paths[key], DATASETS[key]["required"])
            parsed[key] = rows
            summary["dataset_audit"][key] = {
                "filename": DATASETS[key]["filename"],
                "row_count": len(rows),
                "column_count": len(headers),
                "columns": headers,
                "required_columns_present": True,
                "outcome": "PARSED",
            }
            print(f"{key.upper()} CSV: PARSED | rows={len(rows)} | columns={len(headers)}")
        except Exception as exc:
            message = f"{key}: {type(exc).__name__}: {exc}"
            summary["errors"].append(message)
            summary["dataset_audit"][key] = {"outcome": "PARSE_FAILED", "error": message}
            print(f"{key.upper()} CSV: PARSE_FAILED | {message}")

    airports = parsed.get("airports", [])
    runways = parsed.get("runways", [])
    countries = parsed.get("countries", [])
    regions = parsed.get("regions", [])

    airport_ids = {row.get("id") for row in airports if row.get("id")}
    airport_id_to_ident = {row.get("id"): row.get("ident") for row in airports if row.get("id")}
    airport_idents = {row.get("ident") for row in airports if row.get("ident")}
    india_ids = {row.get("id") for row in airports if row.get("iso_country") == "IN" and row.get("id")}
    india_idents = {row.get("ident") for row in airports if row.get("iso_country") == "IN" and row.get("ident")}

    if airports:
        india = [row for row in airports if row.get("iso_country") == "IN"]
        airport_ids = {row.get("id") for row in airports if row.get("id")}
        airport_id_to_ident = {row.get("id"): row.get("ident") for row in airports if row.get("id")}
        airport_idents = {row.get("ident") for row in airports if row.get("ident")}
        india_ids = {row.get("id") for row in india if row.get("id")}
        india_idents = {row.get("ident") for row in india if row.get("ident")}
        target_matches = {}
        for target, spec in TARGET_AIRPORTS.items():
            target_codes = set(spec["codes"])
            matches = []
            for row in india:
                matched_by = [
                    field for field in AIRPORT_CODE_FIELDS
                    if row.get(field, "") and row.get(field, "") in target_codes
                ]
                if matched_by:
                    matches.append((row, matched_by))
            target_matches[target] = matches

        india_types = Counter(row.get("type") or "(blank)" for row in india)
        india_service = Counter(row.get("scheduled_service") or "(blank)" for row in india)
        global_types = Counter(row.get("type") or "(blank)" for row in airports)
        airport_schema = summary["dataset_audit"]["airports"]
        airport_schema["quality"] = {
            "global_type_counts": dict(sorted(global_types.items())),
            "unexpected_airport_type_values": sorted({
                row.get("type", "") for row in airports
                if row.get("type", "") and row.get("type", "") not in {
                    "balloonport", "closed", "closed_airport", "heliport", "large_airport",
                    "medium_airport", "seaplane_base", "small_airport"
                }
            }),
            "airport_type_dictionary_csv_mismatch": {
                "documented_closed_value": "closed_airport",
                "observed_csv_closed_value": "closed",
                "observed_closed_rows": global_types.get("closed", 0),
                "mismatch_present": global_types.get("closed", 0) > 0,
                "note": "The OurAirports data dictionary lists closed_airport, while the downloaded CSV uses closed. This known provider-side documentation/data mismatch is recorded separately, not treated as corrupt data.",
            },
            "unexpected_scheduled_service_values": sorted({
                row.get("scheduled_service", "") for row in airports
                if row.get("scheduled_service", "") and row.get("scheduled_service", "") not in {"yes", "no"}
            }),
            "india": {
                "row_count": len(india),
                "type_counts": dict(sorted(india_types.items())),
                "scheduled_service_counts": dict(sorted(india_service.items())),
                "field_completeness": {
                    field: count_nonempty(india, field)
                    for field in (
                        "id", "ident", "name", "type", "latitude_deg", "longitude_deg",
                        "iso_region", "municipality", "scheduled_service", "icao_code",
                        "gps_code", "iata_code", "local_code"
                    ) if field in (airport_schema.get("columns") or [])
                },
                "coordinate_audit": coordinate_audit(india),
            },
            "global_coordinate_audit": coordinate_audit(airports),
            "duplicate_ids": duplicate_values([row.get("id", "") for row in airports]),
            "duplicate_idents": duplicate_values([row.get("ident", "") for row in airports]),
            "india_code_collisions": {
                field: duplicate_values([row.get(field, "") for row in india])
                for field in AIRPORT_CODE_FIELDS if field in (airport_schema.get("columns") or [])
            },
        }

        country_codes = {row.get("code") for row in countries if row.get("code")}
        region_codes = {row.get("code") for row in regions if row.get("code")}
        india_region_refs = [row.get("iso_region", "") for row in india if row.get("iso_region")]
        airport_schema["quality"]["country_crosswalk"] = {
            "india_rows_country_code_IN": sum(1 for row in india if row.get("iso_country") == "IN"),
            "IN_present_in_countries_csv": "IN" in country_codes if countries else None,
        }
        airport_schema["quality"]["region_crosswalk"] = {
            "india_rows_with_iso_region": len(india_region_refs),
            "india_region_references_resolved": sum(1 for code in india_region_refs if code in region_codes) if regions else None,
            "india_region_references_unresolved": sorted({code for code in india_region_refs if code not in region_codes})[:50] if regions else None,
            "regions_dataset_available": bool(regions),
        }

        target_output = {}
        for target, spec in TARGET_AIRPORTS.items():
            matches = target_matches[target]
            target_output[target] = {
                "role": spec["role"],
                "expected_codes": spec["codes"],
                "match_count": len(matches),
                "matches": [],
            }
            for row, matched_by in matches:
                runway_rows = [
                    runway for runway in runways
                    if runway.get("airport_ref") == row.get("id") or runway.get("airport_ident") == row.get("ident")
                ]
                target_output[target]["matches"].append({
                    "airport": summarize_airport(row, matched_by),
                    "runway_count": len(runway_rows),
                    "runway_summary": {
                        "surface_counts": dict(sorted(Counter(r.get("surface") or "(blank)" for r in runway_rows).items())),
                        "closed_value_counts": dict(sorted(Counter(r.get("closed") or "(blank)" for r in runway_rows).items())),
                        "lighted_value_counts": dict(sorted(Counter(r.get("lighted") or "(blank)" for r in runway_rows).items())),
                        "length_ft_populated": sum(1 for r in runway_rows if r.get("length_ft")),
                        "width_ft_populated": sum(1 for r in runway_rows if r.get("width_ft")),
                    },
                    "runways_or_landing_surfaces": [
                        {
                            field: runway.get(field) or None
                            for field in (
                                "id", "airport_ident", "length_ft", "width_ft", "surface",
                                "closed", "lighted", "le_ident", "he_ident",
                                "le_latitude_deg", "le_longitude_deg",
                                "he_latitude_deg", "he_longitude_deg"
                            )
                        }
                        for runway in runway_rows
                    ],
                })
        airport_schema["quality"]["selected_airport_crosswalk"] = target_output
        airport_schema["quality"]["vomm_crosscheck"] = {
            "purpose": "Identifier-level cross-check against the earlier AviationWeather.gov VOMM sample.",
            "ourairports_match_count": target_output["Chennai"]["match_count"],
            "matched_codes": [match["airport"]["codes"] for match in target_output["Chennai"]["matches"]],
            "note": "This validates reference identifiers only; it does not compare live weather, flight operations or prove that the station and airport are operationally equivalent.",
        }

    if countries:
        country_codes = [row.get("code", "") for row in countries]
        summary["dataset_audit"]["countries"]["quality"] = {
            "duplicate_codes": duplicate_values(country_codes),
            "IN_rows": [row for row in countries if row.get("code") == "IN"],
        }
    if regions:
        summary["dataset_audit"]["regions"]["quality"] = {
            "duplicate_codes": duplicate_values([row.get("code", "") for row in regions]),
            "India_region_rows": sum(1 for row in regions if row.get("iso_country") == "IN"),
        }

    if runways:
        airport_ref_blank = 0
        airport_ident_blank = 0
        airport_ref_unresolved = 0
        airport_ident_unresolved = 0
        cross_reference_disagreements = 0
        india_runways = []
        for row in runways:
            ref, ident = row.get("airport_ref", ""), row.get("airport_ident", "")
            if not ref:
                airport_ref_blank += 1
            elif ref not in airport_ids:
                airport_ref_unresolved += 1
            if not ident:
                airport_ident_blank += 1
            elif ident not in airport_idents:
                airport_ident_unresolved += 1
            if ref and ident and ref in airport_id_to_ident and airport_id_to_ident[ref] != ident:
                cross_reference_disagreements += 1
            if ref in india_ids or ident in india_idents:
                india_runways.append(row)
        summary["dataset_audit"]["runways"]["quality"] = {
            "duplicate_ids": duplicate_values([row.get("id", "") for row in runways]),
            "airport_ref_blank": airport_ref_blank,
            "airport_ident_blank": airport_ident_blank,
            "airport_ref_unresolved": airport_ref_unresolved,
            "airport_ident_unresolved": airport_ident_unresolved,
            "airport_ref_vs_ident_disagreements": cross_reference_disagreements,
            "india_runway_row_count": len(india_runways),
            "india": {
                "surface_counts": dict(sorted(Counter(row.get("surface") or "(blank)" for row in india_runways).items())),
                "closed_value_counts": dict(sorted(Counter(row.get("closed") or "(blank)" for row in india_runways).items())),
                "lighted_value_counts": dict(sorted(Counter(row.get("lighted") or "(blank)" for row in india_runways).items())),
                "field_completeness": {
                    field: count_nonempty(india_runways, field)
                    for field in (
                        "airport_ident", "airport_ref", "length_ft", "width_ft", "surface",
                        "closed", "lighted", "le_ident", "he_ident", "le_latitude_deg",
                        "le_longitude_deg", "he_latitude_deg", "he_longitude_deg"
                    ) if field in summary["dataset_audit"]["runways"].get("columns", [])
                },
                "length_values_parseable": sum(1 for row in india_runways if number(row.get("length_ft", "")) is not None),
                "width_values_parseable": sum(1 for row in india_runways if number(row.get("width_ft", "")) is not None),
            },
        }

    for result in downloads:
        if result.get("outcome") != "DOWNLOADED":
            summary["errors"].append(f"{result['dataset']} download did not complete: {result.get('outcome')}")

    summary["completion"] = {
        "downloaded_datasets": sorted(downloaded_paths.keys()),
        "parsed_datasets": sorted(parsed.keys()),
        "all_four_downloaded": len(downloaded_paths) == len(DATASETS),
        "all_four_parsed": len(parsed) == len(DATASETS) and not summary["errors"],
    }
    summary_path = output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Output summary: {summary_path}")
    print(f"Downloaded: {', '.join(sorted(downloaded_paths)) or 'none'}")
    print(f"Parsed: {', '.join(sorted(parsed)) or 'none'}")
    if airports:
        india_count = sum(1 for row in airports if row.get("iso_country") == "IN")
        print(f"Airport rows: global={len(airports)} | India={india_count}")
        for target, spec in TARGET_AIRPORTS.items():
            matches = sum(
                1 for row in airports
                if row.get("iso_country") == "IN"
                and any(row.get(field, "") in spec["codes"] for field in AIRPORT_CODE_FIELDS)
            )
            print(f"{target}: matching India airport rows={matches}")
    if runways:
        print(f"Runway/landing-surface rows: global={len(runways)}")
    print("Raw CSV snapshots and summary remain local; do not commit experiment outputs.")
    print("No database or production project files were changed.")
    return 0 if summary["completion"]["all_four_parsed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
