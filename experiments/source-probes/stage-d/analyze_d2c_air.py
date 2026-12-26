#!/usr/bin/env python3
"""Offline-only Stage D2-C analysis of AviationWeather.gov and OurAirports evidence."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.0.0"
STAGE_C = Path("data/source-experiments/stage-c")
STAGE_D = Path("data/source-experiments/stage-d")
OUT = STAGE_D / "d2-c-air"
AIRPORT_CODE_FIELDS = ("ident", "icao_code", "gps_code", "iata_code", "local_code")
TARGET_AIRPORTS = (
    {"key": "chennai", "label": "Chennai International Airport", "codes": ("VOMM", "MAA"), "role": "pilot airport"},
    {"key": "mumbai", "label": "Chhatrapati Shivaji Maharaj International Airport", "codes": ("VABB", "BOM"), "role": "fallback-region airport"},
    {"key": "visakhapatnam_ins_dega", "label": "Visakhapatnam Airport / INS Dega", "codes": ("VOVZ",), "role": "separate non-scheduled facility comparator"},
    {"key": "bhogapuram", "label": "Bhogapuram / Alluri Sitarama Raju International Airport", "codes": ("VOVI", "VTZ"), "role": "scheduled-commercial airport serving Visakhapatnam region"},
    {"key": "kolkata", "label": "Netaji Subhas Chandra Bose International Airport", "codes": ("VECC", "CCU"), "role": "India coverage comparator"},
    {"key": "cochin", "label": "Cochin International Airport", "codes": ("VOCI", "COK"), "role": "India coverage comparator"},
)
REQUIRED_DATASETS = {
    "airports": ("airports.csv", ("id", "ident", "type", "name", "latitude_deg", "longitude_deg", "iso_country", "iso_region")),
    "runways": ("runways.csv", ("id", "airport_ref", "airport_ident", "length_ft", "width_ft", "surface", "closed")),
    "countries": ("countries.csv", ("id", "code", "name")),
    "regions": ("regions.csv", ("id", "code", "iso_country", "name")),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def latest_summary(folder: Path) -> Path | None:
    matches = sorted(folder.glob("run_*/summary.json"), key=lambda item: item.parent.name)
    return matches[-1] if matches else None


def as_number(value) -> float | None:
    if value is None or isinstance(value, bool) or value == "":
        return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def read_csv(path: Path, required_fields: tuple[str, ...]) -> tuple[list[str], list[dict]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate CSV headers in {path.name}")
        missing = [field for field in required_fields if field not in headers]
        if missing:
            raise ValueError(f"{path.name} is missing required columns: {missing}")
        rows = []
        for row in reader:
            if None in row:
                raise ValueError(f"{path.name} contains a row with excess columns")
            rows.append({key: (value or "").strip() for key, value in row.items()})
    return headers, rows


def verify_file_hash(path: Path, expected: str | None) -> dict:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {
        "path": str(path),
        "expected_sha256": expected,
        "actual_sha256": digest,
        "matches_summary": digest == expected if expected else None,
    }


def count_duplicate_values(rows: list[dict], field: str) -> dict:
    counts: dict[str, int] = {}
    for row in rows:
        value = (row.get(field) or "").strip()
        if value:
            counts[value] = counts.get(value, 0) + 1
    duplicates = sorted((key, value) for key, value in counts.items() if value > 1)
    return {"duplicate_value_count": len(duplicates), "excess_occurrences": sum(count - 1 for _, count in duplicates), "examples": [{"value": key, "count": count} for key, count in duplicates[:20]]}


def airport_matches(rows: list[dict], codes: tuple[str, ...]) -> list[dict]:
    wanted = {code.upper() for code in codes}
    matches = []
    for row in rows:
        if row.get("iso_country") != "IN":
            continue
        matched_by = [field for field in AIRPORT_CODE_FIELDS if row.get(field, "").upper() in wanted]
        if matched_by:
            matches.append({"row": row, "matched_by": matched_by})
    return matches


def analyze_ourairports(summary_path: Path) -> dict:
    summary = load_json(summary_path)
    folder = summary_path.parent
    downloads = {item.get("dataset"): item for item in summary.get("downloads", []) if isinstance(item, dict)}
    dataset_rows: dict[str, list[dict]] = {}
    dataset_audit: dict[str, dict] = {}
    errors: list[str] = []
    hashes: dict[str, dict] = {}
    for key, (filename, required) in REQUIRED_DATASETS.items():
        path = folder / filename
        if not path.is_file():
            errors.append(f"Missing OurAirports CSV: {path}")
            dataset_audit[key] = {"status": "MISSING_FILE", "path": str(path)}
            continue
        try:
            headers, rows = read_csv(path, required)
            hash_result = verify_file_hash(path, downloads.get(key, {}).get("sha256"))
            hashes[key] = hash_result
            recorded_count = (summary.get("dataset_audit", {}).get(key) or {}).get("row_count")
            count_matches = recorded_count == len(rows) if recorded_count is not None else None
            dataset_rows[key] = rows
            dataset_audit[key] = {
                "status": "PARSED",
                "row_count": len(rows),
                "recorded_row_count": recorded_count,
                "row_count_matches_stage_c_summary": count_matches,
                "column_count": len(headers),
                "columns": headers,
                "sha256_check": hash_result,
            }
            if hash_result["matches_summary"] is False:
                errors.append(f"OurAirports {filename} SHA-256 does not match Stage C summary")
            if count_matches is False:
                errors.append(f"OurAirports {filename} row count does not match Stage C summary")
        except Exception as exc:
            errors.append(f"{key}: {type(exc).__name__}: {exc}")
            dataset_audit[key] = {"status": "PARSE_FAILED", "error": f"{type(exc).__name__}: {exc}"}

    airports = dataset_rows.get("airports", [])
    runways = dataset_rows.get("runways", [])
    countries = dataset_rows.get("countries", [])
    regions = dataset_rows.get("regions", [])
    if not airports or not runways or not countries or not regions:
        return {
            "status": "INCOMPLETE_REQUIRED_DATASETS",
            "stage_c_run_id": summary.get("run_id"),
            "input_summary": str(summary_path),
            "datasets": dataset_audit,
            "sha256_checks": hashes,
            "errors": errors,
            "airport_targets": [],
            "airport_counts": {},
            "runway_linkage": {},
        }

    india = [row for row in airports if row.get("iso_country") == "IN"]
    airport_id_to_ident = {row.get("id"): row.get("ident") for row in airports if row.get("id")}
    airport_ident_to_id = {row.get("ident"): row.get("id") for row in airports if row.get("ident")}
    duplicate_airport_ids = count_duplicate_values(airports, "id")
    duplicate_airport_idents = count_duplicate_values(airports, "ident")
    country_codes = {row.get("code") for row in countries if row.get("code")}
    region_codes = {row.get("code") for row in regions if row.get("code")}
    unresolved_country = sorted({row.get("iso_country") for row in airports if row.get("iso_country") and row.get("iso_country") not in country_codes})
    unresolved_region = sorted({row.get("iso_region") for row in airports if row.get("iso_region") and row.get("iso_region") not in region_codes})

    india_ids = {row.get("id") for row in india if row.get("id")}
    india_idents = {row.get("ident") for row in india if row.get("ident")}
    india_runways = [row for row in runways if row.get("airport_ref") in india_ids or row.get("airport_ident") in india_idents]
    unresolved_ref = sum(1 for row in runways if row.get("airport_ref") and row.get("airport_ref") not in airport_id_to_ident)
    unresolved_ident = sum(1 for row in runways if row.get("airport_ident") and row.get("airport_ident") not in airport_ident_to_id)
    missing_ref = sum(1 for row in runways if not row.get("airport_ref"))
    missing_ident = sum(1 for row in runways if not row.get("airport_ident"))
    crosswalk_disagreements = sum(
        1 for row in runways
        if row.get("airport_ref") in airport_id_to_ident and row.get("airport_ident")
        and airport_id_to_ident[row["airport_ref"]] != row["airport_ident"]
    )

    target_rows = []
    targets_detail = []
    for target in TARGET_AIRPORTS:
        matches = airport_matches(airports, target["codes"])
        detail_matches = []
        for match in matches:
            airport = match["row"]
            by_ref = [row for row in runways if row.get("airport_ref") == airport.get("id")]
            by_ident = [row for row in runways if row.get("airport_ident") == airport.get("ident")]
            ref_ids = {row.get("id") for row in by_ref}
            ident_ids = {row.get("id") for row in by_ident}
            linked = {row.get("id"): row for row in by_ref + by_ident}
            landing_surfaces = list(linked.values())
            surface_counts: dict[str, int] = {}
            closed_counts: dict[str, int] = {}
            for surface in landing_surfaces:
                surface_name = surface.get("surface") or "(blank)"
                closed_value = surface.get("closed") or "(blank)"
                surface_counts[surface_name] = surface_counts.get(surface_name, 0) + 1
                closed_counts[closed_value] = closed_counts.get(closed_value, 0) + 1
            airport_summary = {
                "id": airport.get("id"),
                "ident": airport.get("ident"),
                "name": airport.get("name"),
                "type": airport.get("type"),
                "municipality": airport.get("municipality"),
                "iso_country": airport.get("iso_country"),
                "iso_region": airport.get("iso_region"),
                "latitude_deg": as_number(airport.get("latitude_deg")),
                "longitude_deg": as_number(airport.get("longitude_deg")),
                "scheduled_service": airport.get("scheduled_service"),
                "codes": {field: airport.get(field) or None for field in AIRPORT_CODE_FIELDS},
                "matched_by": match["matched_by"],
            }
            detail_matches.append({
                "airport": airport_summary,
                "landing_surface_count": len(landing_surfaces),
                "landing_surface_ids_match_between_both_foreign_keys": ref_ids == ident_ids,
                "surface_counts": dict(sorted(surface_counts.items())),
                "closed_value_counts": dict(sorted(closed_counts.items())),
                "landing_surfaces": [
                    {field: row.get(field) or None for field in (
                        "id", "airport_ref", "airport_ident", "length_ft", "width_ft", "surface", "closed", "lighted",
                        "le_ident", "he_ident", "le_latitude_deg", "le_longitude_deg", "he_latitude_deg", "he_longitude_deg"
                    )}
                    for row in sorted(landing_surfaces, key=lambda item: item.get("id", ""))
                ],
            })
        target_row = {
            "target_key": target["key"],
            "target": target["label"],
            "role": target["role"],
            "expected_codes": list(target["codes"]),
            "match_count": len(matches),
            "matches": detail_matches,
        }
        targets_detail.append(target_row)
        target_rows.append({
            "target_key": target["key"], "target": target["label"], "role": target["role"],
            "expected_codes": list(target["codes"]), "match_count": len(matches),
            "matched_idents": [item["airport"]["ident"] for item in detail_matches],
            "matched_names": [item["airport"]["name"] for item in detail_matches],
            "scheduled_service_values": [item["airport"]["scheduled_service"] for item in detail_matches],
            "landing_surface_counts": [item["landing_surface_count"] for item in detail_matches],
            "foreign_key_agreement": all(item["landing_surface_ids_match_between_both_foreign_keys"] for item in detail_matches),
        })

    vovz = next(item for item in target_rows if item["target_key"] == "visakhapatnam_ins_dega")
    vovi = next(item for item in target_rows if item["target_key"] == "bhogapuram")
    visakhapatnam_separation = {
        "vovz_match_count": vovz["match_count"],
        "vovi_match_count": vovi["match_count"],
        "separate_target_groups": True,
        "overlapping_airport_record_ids": sorted(
            {str(match["airport"]["id"]) for match in next(x for x in targets_detail if x["target_key"] == "visakhapatnam_ins_dega")["matches"]}
            & {str(match["airport"]["id"]) for match in next(x for x in targets_detail if x["target_key"] == "bhogapuram")["matches"]}
        ),
        "interpretation": "INS Dega (VOVZ) and Bhogapuram (VOVI / IATA VTZ) are evaluated as separate airport records; do not merge them because they serve the same wider region.",
    }

    return {
        "status": "ANALYZED" if not errors else "ANALYZED_WITH_INPUT_ERRORS",
        "stage_c_run_id": summary.get("run_id"),
        "input_summary": str(summary_path),
        "datasets": dataset_audit,
        "sha256_checks": hashes,
        "airport_counts": {
            "global_airport_facility_rows": len(airports),
            "india_airport_facility_rows": len(india),
            "india_rows_not_equal_to_commercial_airport_count": True,
            "duplicate_global_ids": duplicate_airport_ids,
            "duplicate_global_idents": duplicate_airport_idents,
            "india_rows_with_coordinates": sum(1 for row in india if as_number(row.get("latitude_deg")) is not None and as_number(row.get("longitude_deg")) is not None),
            "india_rows_with_icao_code": sum(1 for row in india if row.get("icao_code")),
            "india_rows_with_iata_code": sum(1 for row in india if row.get("iata_code")),
            "unresolved_country_codes": unresolved_country,
            "unresolved_region_codes": unresolved_region,
            "observed_closed_type_rows_global": sum(1 for row in airports if row.get("type") == "closed"),
            "observed_closed_type_dictionary_note": "Stage C documented the CSV value 'closed' versus dictionary value 'closed_airport'; preserve this discrepancy as source documentation drift, not automatic parse corruption.",
        },
        "runway_linkage": {
            "global_landing_surface_rows": len(runways),
            "india_landing_surface_rows": len(india_runways),
            "duplicate_landing_surface_ids": count_duplicate_values(runways, "id"),
            "airport_ref_blank": missing_ref,
            "airport_ident_blank": missing_ident,
            "airport_ref_unresolved": unresolved_ref,
            "airport_ident_unresolved": unresolved_ident,
            "airport_ref_vs_ident_disagreements": crosswalk_disagreements,
            "selected_airports": [
                {"target_key": item["target_key"], "target": item["target"], "matched_idents": item["matched_idents"],
                 "landing_surface_counts": item["landing_surface_counts"], "foreign_key_agreement": item["foreign_key_agreement"]}
                for item in target_rows
            ],
            "semantics": "Each runways.csv row represents one landing surface; this can be a runway, helipad or waterway, not necessarily a conventional runway.",
        },
        "airport_targets": targets_detail,
        "visakhapatnam_code_transition": visakhapatnam_separation,
        "errors": errors,
    }


def analyze_aviationweather(stage_c_path: Path, d2_path: Path) -> dict:
    """Analyze diagnostic-only probe output; no weather values are retained."""
    stage_c = load_json(stage_c_path)
    d2 = load_json(d2_path)
    d2_results = [item for item in d2.get("results", []) if isinstance(item, dict)]
    coverage_rows = []
    schema_rows = []
    for station in TARGET_AIRPORTS:
        icao_codes = [code for code in station["codes"] if len(code) == 4]
        for icao in icao_codes:
            for product in ("METAR", "TAF"):
                result = next((item for item in d2_results
                               if str(item.get("requested_icao") or "").upper() == icao
                               and str(item.get("product", "")).upper() == product), None)
                records = result.get("records", []) if result else []
                matching_records = [record for record in records if isinstance(record, dict)
                                    and str(record.get("icaoId") or "").upper() == icao]
                returned_ids = result.get("returned_station_ids", []) if result else []
                if result is None:
                    outcome = "MISSING_REQUEST_RESULT"
                else:
                    outcome = result.get("outcome") or "UNKNOWN_OUTCOME"
                coverage_rows.append({
                    "target_key": station["key"], "airport": station["label"], "role": station["role"],
                    "icao": icao, "product": product,
                    "http_status": result.get("http_status") if result else None,
                    "outcome": outcome,
                    "record_count": result.get("record_count", 0) if result else 0,
                    "returned_station_ids": returned_ids,
                    "station_id_matches_request": bool(matching_records) and returned_ids == [icao],
                    "data_present": bool(matching_records),
                    "valid_no_data_response": bool(result and result.get("http_status") == 204 and outcome == "HTTP_204_VALID_NO_DATA"),
                    "retrieved_at_utc": result.get("retrieved_at_utc") if result else None,
                    "response_bytes": result.get("response_bytes") if result else None,
                    "duration_seconds": result.get("duration_seconds") if result else None,
                })
                for record in matching_records:
                    schema_rows.append({
                        "target_key": station["key"], "airport": station["label"], "icao": icao,
                        "product": product,
                        "top_level_field_names": record.get("top_level_field_names", []),
                        "observation_timestamp_present": record.get("observation_timestamp_present") if product == "METAR" else None,
                        "observation_freshness_bucket": record.get("observation_freshness_bucket") if product == "METAR" else None,
                        "location_coordinate_pair_present": record.get("location_coordinate_pair_present") if product == "METAR" else None,
                        "weather_fields_present": record.get("weather_fields_present", []) if product == "METAR" else [],
                        "issue_timestamp_present": record.get("issue_timestamp_present") if product == "TAF" else None,
                        "issue_freshness_bucket": record.get("issue_freshness_bucket") if product == "TAF" else None,
                        "validity_start_present": record.get("validity_start_present") if product == "TAF" else None,
                        "validity_end_present": record.get("validity_end_present") if product == "TAF" else None,
                        "forecast_segment_count": record.get("forecast_segment_count") if product == "TAF" else None,
                        "forecast_segment_field_names": record.get("forecast_segment_field_names", []) if product == "TAF" else [],
                        "forecast_segment_time_fields_present": record.get("forecast_segment_time_fields_present") if product == "TAF" else None,
                    })

    vomm_comparisons = []
    for product in ("METAR", "TAF"):
        result = next((item for item in d2_results if item.get("requested_icao") == "VOMM" and item.get("product") == product), {})
        vomm_comparisons.append({
            "station": "VOMM", "product": product,
            "stage_c_run_id": stage_c.get("run_id"), "d2_run_id": d2.get("run_id"),
            "timestamp_progression": result.get("vomm_timestamp_progression", "NOT_ASSESSED"),
            "freshness_bucket": next((row.get("observation_freshness_bucket") if product == "METAR" else row.get("issue_freshness_bucket")
                                      for row in schema_rows if row.get("icao") == "VOMM" and row.get("product") == product), None),
            "interpretation": "Qualitative timestamp progression only; exact timestamps and source values were not retained, and this is not a forecast-accuracy or service-level reliability test.",
        })

    valid_results = sum(1 for item in d2_results if item.get("http_status") == 200 and item.get("outcome") == "JSON_AND_RECORDS_PARSED")
    valid_empty = sum(1 for item in d2_results if item.get("http_status") == 204 and item.get("outcome") == "HTTP_204_VALID_NO_DATA")
    planned_results = (d2.get("request_policy") or {}).get("requests_planned", 12)
    missing_request_results = max(0, planned_results - len(d2_results))
    accepted_outcomes = {"JSON_AND_RECORDS_PARSED", "HTTP_204_VALID_NO_DATA"}
    unexpected_results = [
        {"requested_icao": item.get("requested_icao"), "product": item.get("product"), "http_status": item.get("http_status"), "outcome": item.get("outcome")}
        for item in d2_results if item.get("outcome") not in accepted_outcomes
    ]
    complete = missing_request_results == 0 and not unexpected_results and len(d2_results) == planned_results
    return {
        "status": "ANALYZED" if complete else "ANALYZED_WITH_INCOMPLETE_OR_UNEXPECTED_RESULTS",
        "stage_c_input": str(stage_c_path),
        "d2_input": str(d2_path),
        "d2_run_id": d2.get("run_id"),
        "request_count_planned": (d2.get("request_policy") or {}).get("requests_planned"),
        "request_count_made": len(d2_results),
        "missing_request_results": missing_request_results,
        "unexpected_results": unexpected_results,
        "request_coverage_complete": complete,
        "parsed_http_200_results": valid_results,
        "valid_http_204_no_data_results": valid_empty,
        "airport_product_coverage": coverage_rows,
        "record_schema_diagnostics": schema_rows,
        "vomm_cross_run_timestamp_comparison": vomm_comparisons,
        "semantics": {
            "metar": "Terminal weather observation. Observation/report time is distinct from retrieval time.",
            "taf": "Terminal aerodrome forecast. Issue time and validity interval are distinct from retrieval time and from METAR observation time.",
            "not_supported": ["flight delay", "flight cancellation", "airport closure", "runway restriction", "cargo disruption", "aircraft movement"],
        },
        "retention_note": "The provider page reviewed documents machine-to-machine access and technical limits but does not settle storage/redistribution rights. The probe retained only technical diagnostics, field-presence metadata, coarse freshness buckets and qualitative VOMM timestamp progression; no weather values, exact timestamps, coordinates, station names or raw response bodies were saved.",
        "limitations": [
            "The six-airport sample is a bounded coverage check, not an exhaustive Indian/global station inventory.",
            "One D2 snapshot per station/product does not establish repeatability for the five non-VOMM airports.",
            "Only VOMM can be compared with the earlier Stage C sample; qualitative timestamp progression is not forecast accuracy.",
            "HTTP 204 means the requested product had no available data for that query/time; it is not an airport closure or zero-flight signal.",
            "METAR/TAF are weather products, not flight operations, cargo status, NOTAMs or confirmed airport disruption.",
        ],
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    fields = sorted({key for row in rows for key in row}) if rows else ["status"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value for key, value in row.items()})


def discover_inputs(args) -> dict:
    root = Path.cwd()
    return {
        "ourairports": args.ourairports_summary or latest_summary(root / STAGE_C / "ourairports"),
        "aviationweather_stage_c": args.aviationweather_stage_c_summary or latest_summary(root / STAGE_C / "aviationweather"),
        "aviationweather_d2": args.aviationweather_d2_summary or latest_summary(root / STAGE_D / "aviationweather"),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Offline-only D2-C air evidence analyzer")
    parser.add_argument("--show-plan", action="store_true", help="Show discovered inputs and outputs; zero network/database activity.")
    parser.add_argument("--ourairports-summary", type=Path)
    parser.add_argument("--aviationweather-stage-c-summary", type=Path)
    parser.add_argument("--aviationweather-d2-summary", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(argv)

    inputs = discover_inputs(args)
    missing = [f"{key}: expected an existing summary.json" for key, path in inputs.items() if path is None or not path.is_file()]
    plan = {
        "script_version": VERSION,
        "mode": "OFFLINE_ONLY",
        "network_requests": 0,
        "database_connections": 0,
        "inputs": {key: str(path) if path else None for key, path in inputs.items()},
        "missing_inputs": missing,
        "outputs": ["summary.json", "source_evidence.csv", "airport_reference_crosswalk.csv", "landing_surface_summary.csv", "weather_station_coverage.csv", "weather_schema_diagnostics.csv", "vomm_cross_run_comparison.csv"],
        "notes": [
            "Reuses the validated Stage C OurAirports CSV snapshots; does not download or refresh them.",
            "The live probe stores only request diagnostics, field-presence metadata, coarse freshness buckets and qualitative VOMM timestamp progression; it does not retain weather values, exact timestamps, coordinates or raw bodies.",
            "Compares the new VOMM sample with the earlier Stage C VOMM sample only; does not claim service reliability or forecast accuracy.",
            "No data source is approved for production integration and D3/D4 remain separate.",
        ],
    }
    if args.show_plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 1 if missing else 0

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output_dir or OUT / f"run_{run_id}"
    suffix = 1
    while output_dir.exists():
        output_dir = (args.output_dir or OUT) / f"run_{run_id}_{suffix:02d}"
        suffix += 1
    output_dir.mkdir(parents=True, exist_ok=False)

    sources = {}
    errors = []
    evidence = []
    airport_crosswalk_rows = []
    landing_surface_rows = []
    weather_rows = []
    vomm_rows = []
    schema_rows = []

    if "ourairports" in {item.split(":")[0] for item in missing}:
        sources["ourairports"] = {"status": "MISSING_INPUT"}
    else:
        try:
            ourairports = analyze_ourairports(inputs["ourairports"])
            sources["ourairports"] = ourairports
            if ourairports.get("errors"):
                errors.extend(ourairports["errors"])
            for item in ourairports.get("airport_targets", []):
                airport_crosswalk_rows.append({key: item.get(key) for key in ("target_key", "target", "role", "expected_codes", "match_count")}
                                              | {"matched_airports": item.get("matches")})
                for match in item.get("matches", []):
                    airport = match.get("airport", {})
                    for surface in match.get("landing_surfaces", []):
                        landing_surface_rows.append({"target_key": item.get("target_key"), "airport": item.get("target"),
                                                      "airport_ident": airport.get("ident"), **surface})
            evidence.append({"source": "OurAirports", "status": ourairports.get("status"), "new_network_requests": 0,
                             "role": "Static airport identity, coordinate and landing-surface reference."})
        except Exception as exc:
            sources["ourairports"] = {"status": "ANALYSIS_FAILED", "error": f"{type(exc).__name__}: {exc}"}
            errors.append(sources["ourairports"]["error"])

    missing_keys = {item.split(":")[0] for item in missing}
    if "aviationweather_stage_c" in missing_keys or "aviationweather_d2" in missing_keys:
        sources["aviationweather"] = {"status": "MISSING_INPUT", "stage_c": str(inputs["aviationweather_stage_c"] or ""),
                                      "d2": str(inputs["aviationweather_d2"] or "")}
    elif sources.get("ourairports", {}).get("status") == "ANALYSIS_FAILED":
        sources["aviationweather"] = {"status": "NOT_ANALYZED_DUE_TO_AIRPORT_INPUT_FAILURE"}
    else:
        try:
            aviation = analyze_aviationweather(inputs["aviationweather_stage_c"], inputs["aviationweather_d2"])
            sources["aviationweather"] = aviation
            weather_rows = aviation.get("airport_product_coverage", [])
            vomm_rows = aviation.get("vomm_cross_run_timestamp_comparison", [])
            schema_rows = aviation.get("record_schema_diagnostics", [])
            evidence.append({"source": "AviationWeather.gov", "status": aviation.get("status"),
                             "new_network_requests_during_analysis": 0, "probe_requests_already_recorded": aviation.get("request_count_made"),
                             "role": "Airport-level METAR observation and TAF forecast context, subject to access/usage review."})
            if aviation.get("status") != "ANALYZED":
                errors.append("AviationWeather D2-C evidence is incomplete or contains unexpected request outcomes; inspect the per-station coverage matrix.")
        except Exception as exc:
            sources["aviationweather"] = {"status": "ANALYSIS_FAILED", "error": f"{type(exc).__name__}: {exc}"}
            errors.append(sources["aviationweather"]["error"])

    if missing:
        errors.extend(missing)
    result = {
        "experiment": "supply_sentry_stage_d2c_air_offline_analysis",
        "script_version": VERSION,
        "run_id_utc": run_id,
        "output_directory": str(output_dir),
        "network_requests": 0,
        "database_connections": 0,
        "inputs": plan["inputs"],
        "missing_inputs": missing,
        "errors": errors,
        "sources": sources,
        "source_evidence": evidence,
        "decision_boundary": "Individual D2-C evidence analysis only. Outcomes remain provisional until D3/D4; no production connector or integration approval is created.",
        "raw_provider_data_copied": False,
        "synthetic_data_created": False,
    }
    (output_dir / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_csv(output_dir / "source_evidence.csv", evidence)
    write_csv(output_dir / "airport_reference_crosswalk.csv", airport_crosswalk_rows)
    write_csv(output_dir / "landing_surface_summary.csv", landing_surface_rows)
    write_csv(output_dir / "weather_station_coverage.csv", weather_rows)
    write_csv(output_dir / "vomm_cross_run_comparison.csv", vomm_rows)
    write_csv(output_dir / "weather_schema_diagnostics.csv", schema_rows)

    print("D2-C offline analysis finished | network requests=0 | database connections=0")
    print(f"Output: {output_dir}")
    print(f"Missing inputs: {len(missing)} / 3")
    print(f"Errors: {len(errors)}")
    for item in missing:
        print(f"WARNING: {item}")
    if sources.get("ourairports", {}).get("status") not in (None, "MISSING_INPUT"):
        counts = sources["ourairports"].get("airport_counts", {})
        print(f"OurAirports: India facilities={counts.get('india_airport_facility_rows')} | selected airport targets={len(sources['ourairports'].get('airport_targets', []))}")
    if sources.get("aviationweather", {}).get("status") == "ANALYZED":
        print(f"AviationWeather.gov: requests recorded={sources['aviationweather'].get('request_count_made')} | valid HTTP 204 no-data={sources['aviationweather'].get('valid_http_204_no_data_results')}")
    return 1 if missing or errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
