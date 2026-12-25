#!/usr/bin/env python3
r"""Bounded NGA World Port Index (WPI) Stage C validation for SupplySentry2.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_nga_world_port_index.py

This probe can download the official NGA World Port Index CSV (Pub. 150) once,
after a bounded HEAD/disk preflight and explicit DOWNLOAD confirmation, or parse
a complete CSV exported manually from the official NGA WPI Viewer when the
publication-download endpoint is unavailable. Both paths record file integrity
and audit the current CSV schema, India records, pilot place-name matches,
UN/LOCODE crosswalks, port coordinates, selected harbor/depth/vessel/facility
attributes, duplicates and missingness.

It uses only the Python 3.12 standard library. It does not create an account,
request editing rights, use an API key, modify PostgreSQL, or change production
application files. No automatic retries are made.

The CSV and generated reports stay in the local ignored Stage C output folder.
Do not commit or redistribute them. NGA identifies its WPI port data as public
domain, but the dataset's navigation disclaimer must be retained; the WPI is
not a live status, closure, congestion, berth-availability or vessel-tracking
feed, and its values are not a substitute for current nautical publications.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import sys
import time
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

VERSION = "1.1.0"
PUBLICATION_URL = "https://msi.nga.mil/Publications/WPI"
DOWNLOAD_URL = (
    "https://msi.nga.mil/api/publications/download"
    "?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv"
)
USER_AGENT = "SupplySentry2-StageC-NGA-WPI-Feasibility/1.0 (academic research)"
TIMEOUT_SECONDS = 45
CHUNK_BYTES = 1024 * 1024
MAX_CSV_BYTES = 50 * 1024 * 1024
MAX_TEXT_SAMPLE = 200

PILOT_REFERENCES = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.35),
}

# Candidate names are intentionally bounded to the pilot and useful comparators.
# These are search terms, not assertions that every match is a distinct port.
TARGET_TERMS = {
    "Chennai / Madras": ("chennai", "madras"),
    "Ennore / Kamarajar": ("ennore", "ennur", "kamarajar"),
    "Kattupalli": ("kattupalli", "kattupalle"),
    "Royapuram": ("royapuram",),
    "JNPT / Nhava Sheva": ("jawaharlal nehru", "nhava sheva", "jnpt"),
    "Haldia": ("haldia",),
    "Tuticorin / Thoothukudi": ("tuticorin", "thoothukudi"),
    "Kochi / Cochin": ("kochi", "cochin"),
    "Visakhapatnam / Vizag": ("visakhapatnam", "vizag"),
    "Mumbai": ("mumbai",),
    "Kolkata": ("kolkata", "calcutta"),
}

# UN/LOCODEs observed in the completed India cross-reference experiment.
# They are a comparison shortlist, not a claim that every one is an individual port.
PILOT_UNLOCODES = {
    "INMAA", "INENR", "INKAT", "INKTP", "INNSA", "INHAL", "INRYP"
}

REQUIRED_COLUMNS = (
    "World Port Index Number",
    "Main Port Name",
    "UN/LOCODE",
    "Country Code",
    "Latitude",
    "Longitude",
)

ATTRIBUTE_FIELDS = (
    "Harbor Size",
    "Harbor Type",
    "Harbor Use",
    "Shelter Afforded",
    "Tidal Range (m)",
    "Entrance Width (m)",
    "Channel Depth (m)",
    "Anchorage Depth (m)",
    "Cargo Pier Depth (m)",
    "Oil Terminal Depth (m)",
    "LNG Terminal Depth (m)",
    "Maximum Vessel Length (m)",
    "Maximum Vessel Beam (m)",
    "Maximum Vessel Draft (m)",
    "Facilities - Wharves",
    "Facilities - Anchorage",
    "Facilities - Container",
    "Facilities - Oil Terminal",
    "Facilities - LNG Terminal",
    "Entrance Restriction - Tide",
    "Entrance Restriction - Heavy Swell",
    "Entrance Restriction - Ice",
    "Entrance Restriction - Other",
    "First Port of Entry",
    "Traffic Separation Scheme",
    "Vessel Traffic Service",
    "Pilotage - Compulsory",
    "Pilotage - Available",
    "Tugs - Assistance",
)

NUMERIC_FIELDS = (
    "Latitude",
    "Longitude",
    "Tidal Range (m)",
    "Entrance Width (m)",
    "Channel Depth (m)",
    "Anchorage Depth (m)",
    "Cargo Pier Depth (m)",
    "Oil Terminal Depth (m)",
    "LNG Terminal Depth (m)",
    "Maximum Vessel Length (m)",
    "Maximum Vessel Beam (m)",
    "Maximum Vessel Draft (m)",
)

# NGA's Explanation of Data Fields lists human-readable field names first and
# the actual downloaded CSV aliases in brackets. Resolve both forms instead
# of assuming the prose labels are literal CSV headers.
CSV_HEADER_ALIASES = {
    "World Port Index Number": ("wpinumber",),
    "Main Port Name": ("main_port_",),
    "Alternate Port Name": ("alternate_",),
    "UN/LOCODE": ("unlocode",),
    "Country Code": ("countryCode",),
    "Region Name": ("regionname",),
    "Harbor Size": ("harbor_siz",),
    "Harbor Type": ("harbor_typ",),
    "Harbor Use": ("harbor_use",),
    "Shelter Afforded": ("shelter_af",),
    "Tidal Range (m)": ("tidal_rang",),
    "Entrance Width (m)": ("entrance_w",),
    "Channel Depth (m)": ("channel_de",),
    "Anchorage Depth (m)": ("anchorage_",),
    "Cargo Pier Depth (m)": ("cargo_pier",),
    "Oil Terminal Depth (m)": ("oil_termin",),
    "LNG Terminal Depth (m)": ("lng_termin",),
    "Maximum Vessel Length (m)": ("maxvessell",),
    "Maximum Vessel Beam (m)": ("maxvesselb",),
    "Maximum Vessel Draft (m)": ("maxvesseld",),
    "Entrance Restriction - Tide": ("ent_restri",),
    "Entrance Restriction - Heavy Swell": ("ent_rest_1",),
    "Entrance Restriction - Ice": ("ent_rest_2",),
    "Entrance Restriction - Other": ("ent_rest_3",),
    "First Port of Entry": ("first_port",),
    "Traffic Separation Scheme": ("tss",),
    "Vessel Traffic Service": ("vts",),
    "Pilotage - Compulsory": ("pilotage_c",),
    "Pilotage - Available": ("pilotage_a",),
    "Tugs - Assistance": ("tugs_assis",),
    "Facilities - Wharves": ("fac_wharve",),
    "Facilities - Anchorage": ("fac_anchor",),
    "Facilities - Container": ("fac_contai",),
    "Facilities - Oil Terminal": ("fac_oilter",),
    "Facilities - LNG Terminal": ("fac_lngter",),
}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def normalize_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (value or "").casefold())


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", value.casefold())).strip()


def request_once(url: str, method: str = "HEAD") -> tuple[bytes, dict]:
    req = Request(
        url,
        method=method,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/csv, application/csv, application/octet-stream, */*;q=0.5",
        },
    )
    started = time.perf_counter()
    try:
        with urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            meta = {
                "http_status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "content_length": response.headers.get("Content-Length"),
                "content_disposition": response.headers.get("Content-Disposition"),
                "last_modified": response.headers.get("Last-Modified"),
                "etag": response.headers.get("ETag"),
                "final_url": response.geturl(),
                "duration_seconds": round(time.perf_counter() - started, 3),
            }
            if method == "HEAD":
                return b"", meta
            body = response.read(MAX_CSV_BYTES + 1)
            if len(body) > MAX_CSV_BYTES:
                raise RuntimeError(f"CSV exceeded the {MAX_CSV_BYTES}-byte safety limit.")
            meta["response_bytes"] = len(body)
            meta["duration_seconds"] = round(time.perf_counter() - started, 3)
            return body, meta
    except HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("NGA returned HTTP 429. Stop and respect the service limit.") from exc
        if exc.code in (401, 403):
            raise RuntimeError(f"NGA returned HTTP {exc.code}. Stop; do not bypass access controls.") from exc
        raise RuntimeError(f"NGA request failed with HTTP {exc.code}: {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"NGA request failed: {exc.reason}") from exc


def download_csv(destination: Path, expected_length: int | None) -> dict:
    if destination.exists() or destination.with_suffix(destination.suffix + ".part").exists():
        raise FileExistsError(
            f"CSV or partial file already exists at {destination}. "
            "Use a new --output-dir; previous evidence will not be overwritten."
        )

    req = Request(
        DOWNLOAD_URL,
        headers={"User-Agent": USER_AGENT, "Accept": "text/csv, application/csv, application/octet-stream"},
    )
    part_path = destination.with_suffix(destination.suffix + ".part")
    digest = hashlib.sha256()
    downloaded = 0
    started = time.perf_counter()
    last_report = 0
    try:
        with urlopen(req, timeout=TIMEOUT_SECONDS) as response, part_path.open("xb") as output:
            if response.status != 200:
                raise RuntimeError(f"Unexpected WPI download HTTP status: {response.status}")
            response_length = response.headers.get("Content-Length")
            if expected_length is not None and response_length:
                if int(response_length) != expected_length:
                    raise RuntimeError("GET Content-Length differs from HEAD preflight.")
            final_url = response.geturl()
            content_type = response.headers.get("Content-Type")
            content_disposition = response.headers.get("Content-Disposition")
            while True:
                chunk = response.read(CHUNK_BYTES)
                if not chunk:
                    break
                downloaded += len(chunk)
                if downloaded > MAX_CSV_BYTES:
                    raise RuntimeError(f"WPI CSV exceeded the {MAX_CSV_BYTES}-byte safety limit.")
                digest.update(chunk)
                output.write(chunk)
                if downloaded - last_report >= 2 * 1024 * 1024:
                    print(f"  Downloaded {downloaded / (1024**2):.1f} MiB")
                    last_report = downloaded
        if downloaded == 0:
            raise RuntimeError("NGA returned an empty WPI CSV.")
        if expected_length is not None and downloaded != expected_length:
            raise RuntimeError(
                f"Downloaded {downloaded} bytes but HEAD reported {expected_length}; "
                f"partial file retained at {part_path}."
            )
        os.replace(part_path, destination)
    except Exception:
        # Keep any partial file for diagnosis; it is never treated as a valid CSV.
        raise

    return {
        "download_action": "DOWNLOADED",
        "file_size_bytes": downloaded,
        "sha256": digest.hexdigest(),
        "download_duration_seconds": round(time.perf_counter() - started, 3),
        "final_url": final_url,
        "content_type": content_type,
        "content_disposition": content_disposition,
    }


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi, d_lam = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    value = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(min(1.0, value))))


def parse_number(value: str) -> tuple[float | None, str | None]:
    raw = (value or "").strip()
    if not raw:
        return None, "BLANK"
    try:
        number = float(raw.replace(",", ""))
    except ValueError:
        return None, "NON_NUMERIC"
    if not math.isfinite(number):
        return None, "NON_FINITE"
    return number, None


def find_field(headers: list[str], requested: str) -> str | None:
    exact = {normalize_header(h): h for h in headers}
    candidates = (requested, *CSV_HEADER_ALIASES.get(requested, ()))
    for candidate in candidates:
        match = exact.get(normalize_header(candidate))
        if match is not None:
            return match
    return None


def match_targets(main_name: str, alternate_name: str, unlocode: str) -> list[str]:
    text = normalize_text(f"{main_name} {alternate_name} {unlocode}")
    matched = []
    for label, terms in TARGET_TERMS.items():
        if any(normalize_text(term) in text for term in terms):
            matched.append(label)
    return matched


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def analyze_csv(csv_path: Path, run_dir: Path) -> dict:
    raw = csv_path.read_bytes()
    encoding = None
    decoded = None
    for candidate in ("utf-8-sig", "cp1252"):
        try:
            decoded = raw.decode(candidate)
            encoding = candidate
            break
        except UnicodeDecodeError:
            continue
    if decoded is None:
        raise RuntimeError("The downloaded WPI file is neither valid UTF-8 nor Windows-1252.")

    reader = csv.DictReader(io.StringIO(decoded, newline=""))
    headers = reader.fieldnames or []
    if not headers:
        raise RuntimeError("WPI CSV has no header row.")
    requested_fields = set(REQUIRED_COLUMNS) | set(ATTRIBUTE_FIELDS) | set(NUMERIC_FIELDS)
    fields = {name: find_field(headers, name) for name in requested_fields}
    missing_required = [name for name in REQUIRED_COLUMNS if fields.get(name) is None]
    optional_fields_missing = sorted(
        name for name in (set(ATTRIBUTE_FIELDS) | set(NUMERIC_FIELDS)) if fields.get(name) is None
    )
    if missing_required:
        raise RuntimeError(
            "WPI CSV is missing required columns: " + ", ".join(missing_required)
            + f". Actual header count={len(headers)}; first headers={headers[:20]}"
        )

    wpi_id_field = fields["World Port Index Number"]
    main_name_field = fields["Main Port Name"]
    alt_name_field = fields.get("Alternate Port Name")
    unlocode_field = fields["UN/LOCODE"]
    country_code_field = fields["Country Code"]
    country_name_field = find_field(headers, "Country Name")
    lat_field = fields["Latitude"]
    lon_field = fields["Longitude"]

    rows_total = 0
    india_count = 0
    country_code_counts = Counter()
    country_name_counts = Counter()
    india_country_codes = Counter()
    india_detection_basis = Counter()
    global_port_ids = Counter()
    india_port_ids = Counter()
    global_unlocodes = Counter()
    india_unlocodes = Counter()
    blank_wpi_ids = 0
    blank_unlocodes = 0
    field_count_distribution = Counter()
    anomalies = []
    max_anomalies = 300
    numeric_stats = {}
    field_coverage = []
    candidate_rows = []
    nearest = {name: None for name in PILOT_REFERENCES}
    target_group_counts = Counter()
    unlocode_crosswalk = Counter()
    india_valid_coordinates = 0
    india_missing_coordinates = 0
    india_nonnumeric_coordinates = 0
    india_invalid_coordinates = 0
    india_zero_coordinates = 0
    global_valid_coordinates = 0
    global_missing_coordinates = 0
    global_nonnumeric_coordinates = 0
    global_invalid_coordinates = 0
    global_zero_coordinates = 0

    india_numeric_field_counters = {
        name: Counter() for name in NUMERIC_FIELDS if fields.get(name) is not None
    }
    india_attribute_counters = {
        name: Counter() for name in ATTRIBUTE_FIELDS if fields.get(name) is not None
    }
    numeric_value_lists = {
        name: [] for name in NUMERIC_FIELDS
        if fields.get(name) is not None and name not in {"Latitude", "Longitude"}
    }

    for line_number, record in enumerate(reader, start=2):
        if record is None:
            continue
        rows_total += 1
        field_count_distribution[str(len(record))] += 1

        # DictReader uses a None key if a row has extra columns.
        extras = record.get(None)
        if extras:
            if len(anomalies) < max_anomalies:
                anomalies.append({
                    "line_number": line_number,
                    "issue": "ROW_HAS_EXTRA_FIELDS",
                    "extra_field_count": len(extras),
                    "sample": str(extras)[:300],
                })

        wpi_id = (record.get(wpi_id_field) or "").strip()
        main_name = (record.get(main_name_field) or "").strip()
        alt_name = (record.get(alt_name_field) or "").strip() if alt_name_field else ""
        unlocode_raw = (record.get(unlocode_field) or "").strip()
        unlocode = re.sub(r"\s+", "", unlocode_raw).upper()
        country_code = (record.get(country_code_field) or "").strip().upper()
        country_name = (record.get(country_name_field) or "").strip() if country_name_field else ""

        if not wpi_id:
            blank_wpi_ids += 1
        else:
            global_port_ids[wpi_id] += 1
        if not unlocode:
            blank_unlocodes += 1
        else:
            global_unlocodes[unlocode] += 1
        if country_code:
            country_code_counts[country_code] += 1
        if country_name:
            country_name_counts[country_name] += 1

        lat, lat_error = parse_number(record.get(lat_field) or "")
        lon, lon_error = parse_number(record.get(lon_field) or "")
        coord_error = None
        if lat_error == "BLANK" or lon_error == "BLANK":
            coord_error = "MISSING"
            global_missing_coordinates += 1
        elif lat_error or lon_error:
            coord_error = "NON_NUMERIC_OR_NON_FINITE"
            global_nonnumeric_coordinates += 1
        elif not (-90 <= lat <= 90 and -180 <= lon <= 180):
            coord_error = "OUT_OF_RANGE"
            global_invalid_coordinates += 1
        else:
            global_valid_coordinates += 1
            if lat == 0 and lon == 0:
                global_zero_coordinates += 1

        # Country Code uses the GENC standard. Confirm using country name where
        # the file includes it, rather than silently assuming ISO semantics.
        is_india = (
            country_code in {"IN", "IND"}
            or normalize_text(country_code) == "india"
            or normalize_text(country_name) == "india"
            or re.fullmatch(r"IN[A-Z0-9]{3}", unlocode) is not None
        )
        if not is_india:
            continue

        if country_code in {"IN", "IND"} or normalize_text(country_code) == "india":
            india_detection_basis["country_code"] += 1
        elif normalize_text(country_name) == "india":
            india_detection_basis["country_name"] += 1
        else:
            india_detection_basis["unlocode_country_prefix"] += 1

        india_count += 1
        if country_code:
            india_country_codes[country_code] += 1
        if wpi_id:
            india_port_ids[wpi_id] += 1
        if unlocode:
            india_unlocodes[unlocode] += 1

        if coord_error == "MISSING":
            india_missing_coordinates += 1
        elif coord_error == "NON_NUMERIC_OR_NON_FINITE":
            india_nonnumeric_coordinates += 1
        elif coord_error == "OUT_OF_RANGE":
            india_invalid_coordinates += 1
            if len(anomalies) < max_anomalies:
                anomalies.append({
                    "line_number": line_number,
                    "issue": "INDIA_COORDINATE_OUT_OF_RANGE",
                    "wpi_number": wpi_id,
                    "port_name": main_name,
                    "latitude_raw": record.get(lat_field),
                    "longitude_raw": record.get(lon_field),
                })
        else:
            india_valid_coordinates += 1
            if lat == 0 and lon == 0:
                india_zero_coordinates += 1

        if unlocode in PILOT_UNLOCODES:
            unlocode_crosswalk[unlocode] += 1

        matched = match_targets(main_name, alt_name, unlocode)
        for group in matched:
            target_group_counts[group] += 1

        nearest_distances = {}
        if coord_error is None:
            for port_name, (port_lat, port_lon) in PILOT_REFERENCES.items():
                distance = haversine_km(lat, lon, port_lat, port_lon)
                nearest_distances[port_name] = distance
                current = nearest[port_name]
                if current is None or distance < current["distance_km"]:
                    nearest[port_name] = {
                        "wpi_number": wpi_id,
                        "main_port_name": main_name,
                        "alternate_port_name": alt_name,
                        "unlocode": unlocode,
                        "latitude": round(lat, 6),
                        "longitude": round(lon, 6),
                        "distance_km": round(distance, 3),
                    }

        for name, field in india_numeric_field_counters.items():
            raw_value = (record.get(fields[name]) or "").strip()
            if not raw_value:
                field["blank"] += 1
            else:
                number, error = parse_number(raw_value)
                if error:
                    field["non_numeric"] += 1
                else:
                    field["numeric"] += 1
                    if number == 0:
                        field["zero"] += 1
                    if name not in {"Latitude", "Longitude"}:
                        numeric_value_lists[name].append(number)

        for name, field in india_attribute_counters.items():
            value = (record.get(fields[name]) or "").strip()
            field[value or "(blank)"] += 1

        if matched or unlocode in PILOT_UNLOCODES:
            candidate_rows.append({
                "wpi_number": wpi_id,
                "main_port_name": main_name,
                "alternate_port_name": alt_name,
                "unlocode": unlocode,
                "country_code": country_code,
                "country_name": country_name,
                "latitude_raw": record.get(lat_field) or "",
                "longitude_raw": record.get(lon_field) or "",
                "latitude_decimal": f"{lat:.6f}" if coord_error is None else "",
                "longitude_decimal": f"{lon:.6f}" if coord_error is None else "",
                "coordinate_issue": coord_error or "",
                "km_to_chennai_reference": (
                    f"{nearest_distances['Chennai Port']:.3f}" if "Chennai Port" in nearest_distances else ""
                ),
                "km_to_kamarajar_reference": (
                    f"{nearest_distances['Kamarajar Port']:.3f}" if "Kamarajar Port" in nearest_distances else ""
                ),
                "matched_target_groups": ";".join(matched),
                **{
                    name: (record.get(fields[name]) or "").strip()
                    for name in ATTRIBUTE_FIELDS if fields.get(name) is not None
                },
                **{
                    name: (record.get(fields[name]) or "").strip()
                    for name in NUMERIC_FIELDS if fields.get(name) is not None and name not in {"Latitude", "Longitude"}
                },
            })

    # Detect duplicate WPI IDs and UN/LOCODEs in the global and India data.
    duplicate_wpi_ids = [
        {"wpi_number": key, "occurrences": count}
        for key, count in global_port_ids.items() if count > 1
    ]
    duplicate_india_wpi_ids = [
        {"wpi_number": key, "occurrences": count}
        for key, count in india_port_ids.items() if count > 1
    ]
    duplicate_global_unlocodes = [
        {"unlocode": key, "occurrences": count}
        for key, count in global_unlocodes.items() if count > 1
    ]
    duplicate_india_unlocodes = [
        {"unlocode": key, "occurrences": count}
        for key, count in india_unlocodes.items() if count > 1
    ]

    # Build a compact, auditable attribute coverage table for India records.
    for name in ATTRIBUTE_FIELDS:
        if name in india_attribute_counters:
            counter = india_attribute_counters[name]
            field_coverage.append({
                "field": name,
                "present_nonblank": india_count - counter.get("(blank)", 0),
                "blank": counter.get("(blank)", 0),
                "distinct_values": len([key for key in counter if key != "(blank)"]),
                "value_counts_json": json.dumps(dict(counter), ensure_ascii=False, sort_keys=True),
            })

    # Numeric ranges are descriptive summaries only. Zero values are kept and
    # reported separately; they are not silently converted to missing values.
    for name, values in numeric_value_lists.items():
        if values:
            ordered = sorted(values)
            middle = len(ordered) // 2
            median = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
            numeric_stats[name] = {
                "numeric_count": len(values),
                "zero_count": sum(1 for value in values if value == 0),
                "minimum": min(values),
                "median": round(median, 3),
                "maximum": max(values),
            }

    candidate_fields = list(dict.fromkeys([
        "wpi_number", "main_port_name", "alternate_port_name", "unlocode",
        "country_code", "country_name", "latitude_raw", "longitude_raw",
        "latitude_decimal", "longitude_decimal", "coordinate_issue",
        "km_to_chennai_reference", "km_to_kamarajar_reference",
        "matched_target_groups",
        *ATTRIBUTE_FIELDS,
        *[name for name in NUMERIC_FIELDS if name not in {"Latitude", "Longitude"}],
    ]))
    write_csv(run_dir / "india_wpi_candidates.csv", candidate_rows, candidate_fields)
    write_csv(
        run_dir / "india_attribute_coverage.csv",
        field_coverage,
        ["field", "present_nonblank", "blank", "distinct_values", "value_counts_json"],
    )
    write_csv(
        run_dir / "schema_anomalies_sample.csv",
        anomalies[:MAX_TEXT_SAMPLE],
        ["line_number", "issue", "extra_field_count", "wpi_number", "port_name", "latitude_raw", "longitude_raw"],
    )

    return {
        "csv_encoding": encoding,
        "csv_header_count": len(headers),
        "csv_headers": headers,
        "required_fields_present": [name for name in REQUIRED_COLUMNS if fields.get(name) is not None],
        "missing_required_fields": missing_required,
        "optional_requested_fields_missing": optional_fields_missing,
        "resolved_csv_headers": {
            name: fields[name] for name in sorted(fields) if fields.get(name) is not None
        },
        "rows_total": rows_total,
        "field_count_distribution": dict(sorted(field_count_distribution.items())),
        "global": {
            "unique_country_codes": dict(sorted(country_code_counts.items())),
            "top_country_names": dict(country_name_counts.most_common(40)),
            "records_with_blank_wpi_number": blank_wpi_ids,
            "records_with_blank_unlocode": blank_unlocodes,
            "records_with_valid_coordinates": global_valid_coordinates,
            "records_with_missing_coordinates": global_missing_coordinates,
            "records_with_nonnumeric_or_nonfinite_coordinates": global_nonnumeric_coordinates,
            "records_with_out_of_range_coordinates": global_invalid_coordinates,
            "records_with_zero_zero_coordinates": global_zero_coordinates,
            "duplicate_wpi_number_keys": len(duplicate_wpi_ids),
            "duplicate_wpi_number_samples": duplicate_wpi_ids[:100],
            "duplicate_unlocode_keys": len(duplicate_global_unlocodes),
            "duplicate_unlocode_samples": duplicate_global_unlocodes[:100],
            "attribute_fields_available": sorted(india_attribute_counters),
        },
        "india": {
            "records": india_count,
            "unique_wpi_numbers": len(india_port_ids),
            "unique_unlocodes": len(india_unlocodes),
            "country_codes_observed": dict(sorted(india_country_codes.items())),
            "india_filter_basis_counts": dict(sorted(india_detection_basis.items())),
            "records_with_valid_coordinates": india_valid_coordinates,
            "records_with_missing_coordinates": india_missing_coordinates,
            "records_with_nonnumeric_or_nonfinite_coordinates": india_nonnumeric_coordinates,
            "records_with_out_of_range_coordinates": india_invalid_coordinates,
            "records_with_zero_zero_coordinates": india_zero_coordinates,
            "duplicate_wpi_number_keys": duplicate_india_wpi_ids,
            "duplicate_unlocode_keys": duplicate_india_unlocodes,
            "candidate_records": len(candidate_rows),
            "target_name_match_group_counts": dict(sorted(target_group_counts.items())),
            "pilot_unlocode_crosswalk_counts": dict(sorted(unlocode_crosswalk.items())),
            "nearest_india_wpi_point_to_each_pilot_port": nearest,
            "attribute_value_counts": {
                name: dict(sorted(counter.items()))
                for name, counter in sorted(india_attribute_counters.items())
            },
            "numeric_field_summaries": numeric_stats,
        },
        "outputs": {
            "india_wpi_candidates_csv": str(run_dir / "india_wpi_candidates.csv"),
            "india_attribute_coverage_csv": str(run_dir / "india_attribute_coverage.csv"),
            "schema_anomalies_sample_csv": str(run_dir / "schema_anomalies_sample.csv"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the bounded NGA WPI Stage C validation batch.")
    parser.add_argument(
        "--output-dir",
        help="Optional output root on a drive with sufficient free space. A UTC run folder is created inside it.",
    )
    parser.add_argument(
        "--input-csv",
        help=(
            "Parse a CSV already exported from the official NGA WPI Viewer. "
            "This avoids the publication-download endpoint when it is unavailable."
        ),
    )
    args = parser.parse_args()
    input_path = Path(args.input_csv).expanduser().resolve() if args.input_csv else None

    started = utc_now()
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    project_root = Path.cwd()
    output_root = Path(args.output_dir).expanduser().resolve() if args.output_dir else (
        project_root / "data" / "source-experiments" / "stage-c" / "nga-world-port-index"
    )
    run_dir = output_root / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=False)
    csv_path = run_dir / "UpdatedPub150.csv"
    summary_path = run_dir / "summary.json"

    summary = {
        "probe": "NGA World Port Index (Pub. 150) official CSV",
        "probe_version": VERSION,
        "run_id": run_id,
        "started_at_utc": utc_iso(started),
        "publication_url": PUBLICATION_URL,
        "download_url": DOWNLOAD_URL,
        "input_mode": "LOCAL_NGA_VIEWER_EXPORT" if input_path else "OFFICIAL_PUBLICATION_CSV_ENDPOINT",
        "input_csv_path": str(input_path) if input_path else None,
        "intended_scope": "Local, bounded, non-commercial academic feasibility review. No editor access or public redistribution.",
        "requests_policy": (
            "No network requests; parse the user-supplied local CSV."
            if input_path
            else "One CSV HEAD and one CSV GET after explicit user confirmation; no automatic retries."
        ),
        "limitations": [
            "WPI is a selected list of major ports and shipping facilities, not an exhaustive register of every coastal place or terminal.",
            "The CSV describes reference characteristics, facilities and services; it is not live port activity, vessel tracking, congestion, closure, berth availability or cargo volume.",
            "A WPI coordinate is a port reference point, not a terminal gate, berth or channel geometry.",
            "Fields with Unknown, blanks or zero values must be preserved and interpreted according to the field documentation; no missing value is inferred to mean No.",
            "WPI values are not a replacement for current charts, sailing directions, notices to mariners or port authority operational information.",
            "WPI data are identified as public domain in NGA/ArcGIS metadata; retain source attribution and the NGA no-endorsement / no-liability disclaimer.",
        ],
    }

    try:
        print("SupplySentry2 | NGA World Port Index Stage C validation")
        print(f"Run ID: {run_id}")
        print(f"Output directory: {run_dir}")

        if input_path:
            print("Step 1/4: Validating user-supplied local WPI Viewer CSV...")
            if not input_path.is_file():
                raise FileNotFoundError(f"Input CSV does not exist or is not a file: {input_path}")
            input_size = input_path.stat().st_size
            if input_size == 0:
                raise RuntimeError("The supplied WPI CSV is empty.")
            if input_size > MAX_CSV_BYTES:
                raise RuntimeError(
                    f"Input CSV size {input_size} exceeds the {MAX_CSV_BYTES}-byte safety cap."
                )
            input_digest = hashlib.sha256(input_path.read_bytes()).hexdigest()
            source_file_info = {
                "input_method": "LOCAL_NGA_VIEWER_EXPORT",
                "file_path": str(input_path),
                "file_size_bytes": input_size,
                "sha256": input_digest,
                "provenance_note": (
                    "User-supplied file. Confirm that it was exported from the official NGA "
                    "World Port Index Viewer; this probe does not independently verify the download origin."
                ),
            }
            summary["input_file"] = source_file_info
            csv_path = input_path
        else:
            print("Step 1/4: Checking official WPI CSV metadata...")
            try:
                _, head_meta = request_once(DOWNLOAD_URL, "HEAD")
                summary["download_head"] = head_meta
            except RuntimeError as exc:
                if "HTTP 405" not in str(exc) and "HTTP 501" not in str(exc):
                    raise
                head_meta = {"http_status": None, "head_not_supported": True}
                summary["download_head"] = head_meta

            length_text = head_meta.get("content_length")
            expected_length = int(length_text) if length_text and length_text.isdigit() else None
            if expected_length is not None and expected_length > MAX_CSV_BYTES:
                raise RuntimeError(
                    f"Live CSV size {expected_length} exceeds the {MAX_CSV_BYTES}-byte safety cap."
                )
            required_free = (expected_length + 128 * 1024 * 1024) if expected_length is not None else 256 * 1024 * 1024
            free_bytes = shutil.disk_usage(run_dir).free
            summary["disk_preflight"] = {
                "free_bytes": free_bytes,
                "required_free_bytes": required_free,
                "passed": free_bytes >= required_free,
            }
            if free_bytes < required_free:
                raise RuntimeError(f"Insufficient disk space: {free_bytes} free; {required_free} required.")

            print("Step 2/4: Explicit confirmation before downloading official UpdatedPub150.csv.")
            print("The official field guide describes port characteristics, known facilities and available services.")
            print("WPI data are marked public domain in NGA/ArcGIS metadata; preserve NGA source credit and disclaimers.")
            print("This is a local reference-data test only; it does not query port operations or navigation conditions.")
            confirmation = input(f"Type DOWNLOAD to fetch the official WPI CSV to {csv_path}: ").strip()
            if confirmation != "DOWNLOAD":
                summary["download"] = {"download_action": "NOT_DOWNLOADED_USER_DECLINED"}
                summary["outcome"] = "PREFLIGHT_COMPLETE_DOWNLOAD_NOT_CONFIRMED"
                summary["finished_at_utc"] = utc_iso(utc_now())
                summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
                print("Download cancelled. Preflight summary:", summary_path)
                return 0

            download = download_csv(csv_path, expected_length)
            summary["download"] = download
            source_file_info = {
                "input_method": "OFFICIAL_PUBLICATION_CSV_ENDPOINT",
                **download,
                "file_size_bytes": download["file_size_bytes"],
                "file_path": str(csv_path),
            }

        print("Step 3/4: Parsing full WPI CSV and validating global/India rows...")
        analysis = analyze_csv(csv_path, run_dir)
        summary["analysis"] = analysis

        print("Step 4/4: Writing final summary...")
        finished = utc_now()
        summary["finished_at_utc"] = utc_iso(finished)
        summary["duration_seconds"] = round((finished - started).total_seconds(), 3)
        summary["outcome"] = "LOCAL_VIEWER_CSV_PARSED" if input_path else "CSV_DOWNLOADED_AND_PARSED"
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        india_data = analysis["india"]
        print(
            f"CSV: {source_file_info['input_method']} | bytes={source_file_info['file_size_bytes']} "
            f"| sha256={source_file_info['sha256']}"
        )
        print(f"Rows: {analysis['rows_total']} | headers: {analysis['csv_header_count']}")
        print(f"India rows: {india_data['records']}")
        print(f"Candidate rows: {india_data['candidate_records']}")
        print(f"India valid/missing/nonnumeric/out-of-range coordinates: "
              f"{india_data['records_with_valid_coordinates']}/"
              f"{india_data['records_with_missing_coordinates']}/"
              f"{india_data['records_with_nonnumeric_or_nonfinite_coordinates']}/"
              f"{india_data['records_with_out_of_range_coordinates']}")
        print(f"Duplicate India WPI numbers: {len(india_data['duplicate_wpi_number_keys'])}")
        print(f"Duplicate India UN/LOCODEs: {len(india_data['duplicate_unlocode_keys'])}")
        print("Summary:", summary_path)
        print("India candidates:", run_dir / "india_wpi_candidates.csv")
        print("Attribute coverage:", run_dir / "india_attribute_coverage.csv")
        print("No database, production project files or Git-tracked data were changed.")
        return 0

    except Exception as exc:
        summary["outcome"] = "FAILED"
        summary["error"] = f"{type(exc).__name__}: {exc}"
        summary["finished_at_utc"] = utc_iso(utc_now())
        try:
            summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        print("Partial summary:", summary_path, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
