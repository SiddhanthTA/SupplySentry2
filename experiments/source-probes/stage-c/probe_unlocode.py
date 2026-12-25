#!/usr/bin/env python3
r"""Bounded UN/LOCODE Stage C validation for SupplySentry2.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_unlocode.py

The probe checks the official UNECE publications page and the public latest
pre-release ZIP, downloads only after a live size/disk preflight and explicit
console confirmation, verifies ZIP CRCs and SHA-256, parses the official CSV
code-list parts, and audits global/India schema and pilot-name coverage.

It uses only the Python 3.12 standard library. It does not modify the project
database, production code, agents, frontend, or Git-tracked data.

The archive and generated CSV/JSON outputs are local research files. Keep them
out of Git. The provider's data reuse terms are not fully clear; this probe is
for bounded local, non-commercial feasibility review only, not redistribution
or public production use.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from html.parser import HTMLParser
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import time
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import zipfile

VERSION = "1.0.0"
PUBLICATIONS_URL = "https://unlocode.unece.org/publications/"
PRERELEASE_URL = "https://unlocode.unece.org/downloads/unlocode-latest.zip"
USER_AGENT = "SupplySentry2-StageC-UNLOCODE-Feasibility/1.0 (academic research)"
TIMEOUT_SECONDS = 45
CHUNK_BYTES = 1024 * 1024
MAX_PAGE_BYTES = 2_000_000
MAX_ARCHIVE_BYTES = 100_000_000
MAX_UNCOMPRESSED_BYTES = 300_000_000
PILOT_REFERENCES = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.35),
}

# These are candidate-name searches, not assertions that a terminal has its
# own UN/LOCODE. UN/LOCODE generally identifies a trade/transport location.
TARGET_TERMS = {
    "Chennai / Madras": ("chennai", "madras"),
    "Ennore / Kamarajar": ("ennore", "ennur", "kamarajar"),
    "Kattupalli": ("kattupalli", "kattupalle"),
    "Tuticorin / Thoothukudi": ("tuticorin", "thoothukudi"),
    "Cochin / Kochi": ("cochin", "kochi"),
    "Mumbai / JNPT / Nhava Sheva": ("mumbai", "nhava sheva", "jawaharlal nehru", "jnpt"),
    "Visakhapatnam / Vizag": ("visakhapatnam", "vizag"),
    "Kolkata / Haldia": ("kolkata", "calcutta", "haldia"),
    "Bengaluru / Bangalore": ("bengaluru", "bangalore"),
    "Delhi": ("new delhi", "delhi"),
    "Hyderabad": ("hyderabad",),
}

# The published Function value is an eight-position string. The last
# position can contain 8 (inland water) or legacy B (border).
FUNCTION_ALLOWED = (
    set("-01A"), set("-2"), set("-3"), set("-4"),
    set("-5"), set("-6"), set("-7"), set("-8B"),
)
CURRENT_STATUS_CODES = {"AM", "RL", "RQ", "XX"}
LEGACY_STATUS_CODES = {"AA", "AC", "AF", "AI", "AS", "AQ", "RN"}
# QQ and RR occur in older UN/LOCODE documentation. They are not part of
# Recommendation 16's 2020 active/legacy tables, so retain a separate bucket.
HISTORICAL_STATUS_CODES = {"QQ", "RR"}
KNOWN_STATUSES = CURRENT_STATUS_CODES | LEGACY_STATUS_CODES | HISTORICAL_STATUS_CODES
KNOWN_CHANGE_INDICATORS = {"", "+", "#", "X", "|", "=", "!"}
COORDINATE_RE = re.compile(r"^(\d{2})(\d{2})([NS])\s+(\d{3})(\d{2})([EW])$")


class PageText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data and data.strip():
            self.parts.append(data.strip())

    def get_text(self) -> str:
        return " ".join(self.parts)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def request_once(url: str, method: str = "GET", max_bytes: int | None = None) -> tuple[bytes, dict]:
    request = Request(
        url,
        method=method,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html, application/zip, application/octet-stream;q=0.9, */*;q=0.5",
        },
    )
    started = time.perf_counter()
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            headers = {
                "http_status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "content_length": response.headers.get("Content-Length"),
                "last_modified": response.headers.get("Last-Modified"),
                "etag": response.headers.get("ETag"),
                "duration_seconds": round(time.perf_counter() - started, 3),
            }
            if method == "HEAD":
                return b"", headers
            body = response.read(max_bytes + 1 if max_bytes is not None else -1)
            if max_bytes is not None and len(body) > max_bytes:
                raise ValueError(f"Response exceeded the {max_bytes}-byte safety limit.")
            headers["response_bytes"] = len(body)
            headers["duration_seconds"] = round(time.perf_counter() - started, 3)
            return body, headers
    except HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("Provider returned HTTP 429. Stop and respect the provider limit.") from exc
        if exc.code in (401, 403):
            raise RuntimeError(f"Provider returned HTTP {exc.code}. Stop; do not bypass access controls.") from exc
        raise RuntimeError(f"Provider request failed with HTTP {exc.code}: {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Provider request failed: {exc.reason}") from exc


def parse_page_metadata(page_bytes: bytes) -> dict:
    parser = PageText()
    parser.feed(page_bytes.decode("utf-8", errors="replace"))
    page_text = " ".join(parser.parts)
    prerelease_date = None
    match = re.search(r"Last updated:\s*([A-Za-z]+\s+\d{1,2},\s+\d{4})", page_text, re.IGNORECASE)
    if match:
        prerelease_date = match.group(1)
    production_edition = None
    match = re.search(r"UN/?LOCODE Publication\s*-\s*(20\d{2}-[12])", page_text, re.IGNORECASE)
    if match:
        production_edition = match.group(1)
    return {
        "page_sha256": hashlib.sha256(page_bytes).hexdigest(),
        "production_edition_text": production_edition,
        "prerelease_last_updated_text": prerelease_date,
        "mentions_production": "Production" in page_text,
        "mentions_prerelease": "Pre-Release" in page_text,
        "page_text_excerpt": page_text[:1200],
    }


def download_archive(destination: Path, expected_length: int | None) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    part_path = destination.with_suffix(destination.suffix + ".part")
    if destination.exists() or part_path.exists():
        raise FileExistsError(
            f"Archive path already exists: {destination} (or its .part file). "
            "Use a new --output-dir; the probe will not overwrite previous evidence."
        )

    request = Request(
        PRERELEASE_URL,
        headers={"User-Agent": USER_AGENT, "Accept": "application/zip, application/octet-stream"},
    )
    digest = hashlib.sha256()
    downloaded = 0
    started = time.perf_counter()
    last_report = 0
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response, part_path.open("xb") as output:
            if response.status != 200:
                raise RuntimeError(f"Unexpected ZIP download HTTP status: {response.status}")
            response_length = response.headers.get("Content-Length")
            if expected_length is not None and response_length:
                if int(response_length) != expected_length:
                    raise RuntimeError(
                        "GET Content-Length differs from preflight HEAD; refusing to save a mismatched archive."
                    )
            while True:
                chunk = response.read(CHUNK_BYTES)
                if not chunk:
                    break
                downloaded += len(chunk)
                if downloaded > MAX_ARCHIVE_BYTES:
                    raise RuntimeError(f"Archive exceeded the {MAX_ARCHIVE_BYTES}-byte safety limit.")
                digest.update(chunk)
                output.write(chunk)
                if downloaded - last_report >= 2 * 1024 * 1024:
                    print(f"  Downloaded {downloaded / (1024**2):.1f} MiB")
                    last_report = downloaded
        if downloaded == 0:
            raise RuntimeError("The provider returned an empty archive.")
        if expected_length is not None and downloaded != expected_length:
            raise RuntimeError(
                f"Downloaded {downloaded} bytes but preflight reported {expected_length}; "
                f"incomplete file retained as {part_path}."
            )
        os.replace(part_path, destination)
    except Exception:
        # Retain partial data for inspection; it is never treated as valid.
        raise

    return {
        "download_action": "DOWNLOADED",
        "file_size_bytes": downloaded,
        "sha256": digest.hexdigest(),
        "download_duration_seconds": round(time.perf_counter() - started, 3),
    }


def normalized(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", value.casefold())).strip()


def parse_coordinates(value: str) -> tuple[float | None, float | None, str | None]:
    value = (value or "").strip().upper()
    if not value:
        return None, None, None
    match = COORDINATE_RE.fullmatch(value)
    if not match:
        return None, None, "FORMAT"
    lat_deg, lat_min, lat_hemi, lon_deg, lon_min, lon_hemi = match.groups()
    lat_deg, lat_min = int(lat_deg), int(lat_min)
    lon_deg, lon_min = int(lon_deg), int(lon_min)
    if lat_min > 59 or lon_min > 59 or lat_deg > 90 or lon_deg > 180:
        return None, None, "RANGE"
    if lat_deg == 90 and lat_min != 0:
        return None, None, "RANGE"
    if lon_deg == 180 and lon_min != 0:
        return None, None, "RANGE"
    latitude = lat_deg + lat_min / 60
    longitude = lon_deg + lon_min / 60
    if lat_hemi == "S":
        latitude *= -1
    if lon_hemi == "W":
        longitude *= -1
    return latitude, longitude, None


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi, d_lambda = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    value = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(min(1.0, value))))


def function_is_valid(value: str) -> bool:
    return len(value) == 8 and all(char in FUNCTION_ALLOWED[i] for i, char in enumerate(value))


def function_flags(value: str) -> list[str]:
    if len(value) != 8:
        return []
    result = []
    for position, char in enumerate(value):
        if char == "-":
            continue
        if position == 0 and char == "0":
            result.append("not-officially-functional")
        elif position == 0 and char == "A":
            result.append("special-economic-zone")
        elif position == 7 and char == "B":
            result.append("legacy-border")
        elif position == 7 and char == "8":
            result.append("inland-water")
        elif char.isdigit() and char != "0":
            result.append({
                1: "maritime", 2: "rail", 3: "road", 4: "air",
                5: "postal", 6: "multimodal", 7: "fixed-transport",
            }.get(int(char), f"position-{position + 1}"))
    return result


def discover_code_files(infos: list[zipfile.ZipInfo]) -> list[str]:
    names = [item.filename for item in infos if not item.is_dir()]
    parts = [
        name for name in names
        if re.search(r"UNLOCODE\s*CodeListPart\d+\.csv$", PurePosixPath(name).name, re.IGNORECASE)
    ]
    if parts:
        return sorted(parts, key=lambda name: int(re.search(r"Part(\d+)", PurePosixPath(name).name, re.IGNORECASE).group(1)))
    fallbacks = [
        name for name in names
        if PurePosixPath(name).name.casefold() in {"code-list.csv", "codelist.csv", "unlocode codelist.csv"}
    ]
    return sorted(fallbacks)


def decode_csv(data: bytes) -> tuple[str, str]:
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise UnicodeError("CSV member is neither valid UTF-8 nor Windows-1252.")


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def match_targets(name: str, name_ascii: str) -> list[str]:
    haystack = normalized(f"{name} {name_ascii}")
    return [
        label for label, terms in TARGET_TERMS.items()
        if any(normalized(term) in haystack for term in terms)
    ]


def parse_code_lists(archive_path: Path, run_dir: Path) -> dict:
    all_records = 0
    india_records = 0
    country_counts = Counter()
    status_counts = Counter()
    change_counts = Counter()
    field_count_distribution = Counter()
    encoding_counts = Counter()
    parse_errors = []
    invalid_code_count = 0
    invalid_function_count = 0
    no_function_marked_count = 0
    invalid_iata_count = 0
    iata_dash_placeholder_count = 0
    invalid_status_count = 0
    historical_status_count = 0
    current_status_count = 0
    legacy_status_count = 0
    blank_status_count = 0
    invalid_change_count = 0
    invalid_date_count = 0
    function_status_swaps = 0
    records_with_extra_fields = 0
    short_support_rows_skipped = 0
    country_header_rows_skipped = 0
    non_location_support_rows_skipped = 0
    coordinate_nonempty = 0
    coordinate_valid = 0
    coordinate_invalid = 0
    india_coordinate_nonempty = 0
    india_coordinate_valid = 0
    india_coordinate_invalid = 0
    india_nearest_by_port = {name: None for name in PILOT_REFERENCES}
    duplicate_code_counts = Counter()
    exact_record_counts = Counter()
    india_subdivisions = Counter()
    india_status_counts = Counter()
    india_change_counts = Counter()
    india_function_counts = Counter()
    india_matches: list[dict] = []
    part_summaries = []
    max_anomaly_rows = 200
    anomaly_rows = []

    with zipfile.ZipFile(archive_path, "r") as archive:
        infos = archive.infolist()
        archive_uncompressed_size = sum(item.file_size for item in infos)
        if archive_uncompressed_size > MAX_UNCOMPRESSED_BYTES:
            raise RuntimeError(
                f"Archive expands to {archive_uncompressed_size} bytes, beyond the "
                f"{MAX_UNCOMPRESSED_BYTES}-byte safety limit."
            )
        bad_member = archive.testzip()
        if bad_member:
            raise RuntimeError(f"ZIP CRC validation failed for member: {bad_member}")
        code_files = discover_code_files(infos)
        if not code_files:
            raise RuntimeError("No recognised UN/LOCODE CSV code-list member was found in the ZIP.")
        if len(code_files) not in (1, 3):
            parse_errors.append(
                f"Expected one consolidated CSV or three CodeListPart CSVs; found {len(code_files)}."
            )

        for member_name in code_files:
            raw = archive.read(member_name)
            decoded, encoding = decode_csv(raw)
            encoding_counts[encoding] += 1
            reader = csv.reader(io.StringIO(decoded, newline=""))
            part_rows = 0
            part_data_rows = 0
            part_india_rows = 0
            for line_number, row in enumerate(reader, start=1):
                if not row or all(not value.strip() for value in row):
                    continue
                part_rows += 1
                field_count_distribution[str(len(row))] += 1
                lowered = [value.strip().casefold() for value in row[:12]]
                if len(row) >= 12 and lowered[:4] in (
                    ["change", "country", "location", "name"],
                    ["ch", "country", "location", "name"],
                ):
                    continue

                if len(row) < 12:
                    is_country_support_row = (
                        len(row) == 2
                        and (
                            row[0].strip().casefold() in {"country", "country code"}
                            or (
                                re.fullmatch(r"[A-Za-z]{2}", row[0].strip()) is not None
                                and bool(row[1].strip())
                            )
                        )
                    )
                    if is_country_support_row:
                        short_support_rows_skipped += 1
                        continue
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "FIELD_COUNT_BELOW_12",
                            "field_count": len(row),
                            "sample": "|".join(row)[:300],
                        })
                    continue

                if len(row) > 12:
                    records_with_extra_fields += 1
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "FIELD_COUNT_ABOVE_12",
                            "field_count": len(row),
                            "sample": "|".join(row)[:300],
                        })

                fields = [value.strip() for value in row[:12]]
                change, country, location, name, name_ascii, subdivision, function, status, date, iata, coordinates, remarks = fields

                # Published files may contain country-heading/support rows
                # whose location element is blank. They are not location codes.
                if not location:
                    if name.startswith("."):
                        country_header_rows_skipped += 1
                    else:
                        non_location_support_rows_skipped += 1
                    continue
                if not country:
                    non_location_support_rows_skipped += 1
                    continue

                country = country.upper()
                location = location.upper()
                source_function_field = function
                source_status_field = status.upper()
                status = status.upper()
                change = change.strip()
                part_data_rows += 1
                all_records += 1
                country_counts[country] += 1

                # Some distributed releases have placed Function and Status in
                # opposite columns. Detect the unambiguous 2-char/8-char case,
                # normalize for analysis, and preserve the source values.
                if (
                    len(function) == 2
                    and function in KNOWN_STATUSES
                    and len(status) == 8
                    and function_is_valid(status)
                ):
                    function, status = status, function
                    function_status_swaps += 1
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "FUNCTION_STATUS_COLUMNS_SWAPPED",
                            "field_count": len(row),
                            "sample": "|".join(fields)[:300],
                        })

                status_counts[status or "(blank)"] += 1
                change_counts[change or "(blank)"] += 1

                if len(country) != 2 or not country.isalpha() or not re.fullmatch(r"[A-Z2-9]{3}", location):
                    invalid_code_count += 1
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "INVALID_CODE_SHAPE",
                            "field_count": len(row),
                            "sample": "|".join(fields)[:300],
                        })
                if not function_is_valid(function):
                    invalid_function_count += 1
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "INVALID_FUNCTION_SHAPE",
                            "field_count": len(row),
                            "sample": "|".join(fields)[:300],
                        })
                elif set(function) == {"-"}:
                    no_function_marked_count += 1
                if iata == "---":
                    iata_dash_placeholder_count += 1
                elif iata and not re.fullmatch(r"[A-Z]{3}", iata.upper()):
                    invalid_iata_count += 1
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "INVALID_IATA_SHAPE",
                            "field_count": len(row),
                            "sample": "|".join(fields)[:300],
                        })
                if not status:
                    blank_status_count += 1
                elif status in CURRENT_STATUS_CODES:
                    current_status_count += 1
                elif status in LEGACY_STATUS_CODES:
                    legacy_status_count += 1
                elif status in HISTORICAL_STATUS_CODES:
                    historical_status_count += 1
                else:
                    invalid_status_count += 1
                    if len(anomaly_rows) < max_anomaly_rows:
                        anomaly_rows.append({
                            "source_file": member_name,
                            "line_number": line_number,
                            "issue": "UNRECOGNIZED_STATUS_CODE",
                            "field_count": len(row),
                            "sample": "|".join(fields)[:300],
                        })
                if change not in KNOWN_CHANGE_INDICATORS:
                    invalid_change_count += 1
                if date and not re.fullmatch(r"\d{4}", date):
                    invalid_date_count += 1
                elif date and int(date[2:]) not in range(1, 13):
                    invalid_date_count += 1

                duplicate_code_counts[(country, location)] += 1
                exact_record_key = (
                    change, country, location, name, subdivision, function, status, date, coordinates,
                )
                exact_record_counts[exact_record_key] += 1

                if coordinates:
                    coordinate_nonempty += 1
                    lat, lon, error = parse_coordinates(coordinates)
                    if error:
                        coordinate_invalid += 1
                    else:
                        coordinate_valid += 1

                if country != "IN":
                    continue

                india_records += 1
                part_india_rows += 1
                india_subdivisions[subdivision or "(blank)"] += 1
                india_status_counts[status or "(blank)"] += 1
                india_change_counts[change or "(blank)"] += 1
                if coordinates:
                    india_coordinate_nonempty += 1
                    lat, lon, error = parse_coordinates(coordinates)
                    if error:
                        india_coordinate_invalid += 1
                    else:
                        india_coordinate_valid += 1
                        for port_name, (port_lat, port_lon) in PILOT_REFERENCES.items():
                            distance = haversine_km(lat, lon, port_lat, port_lon)
                            current_nearest = india_nearest_by_port[port_name]
                            if current_nearest is None or distance < current_nearest["distance_km"]:
                                india_nearest_by_port[port_name] = {
                                    "unlocode": country + location,
                                    "name": name,
                                    "subdivision": subdivision,
                                    "latitude_decimal": round(lat, 6),
                                    "longitude_decimal": round(lon, 6),
                                    "distance_km": round(distance, 3),
                                }
                if len(function) == 8:
                    for position, char in enumerate(function):
                        if char != "-":
                            india_function_counts[f"position_{position + 1}:{char}"] += 1

                matched = match_targets(name, name_ascii)
                if not matched:
                    continue
                lat, lon, coordinate_error = parse_coordinates(coordinates)
                india_matches.append({
                    "source_file": PurePosixPath(member_name).name,
                    "change": change,
                    "country": country,
                    "location": location,
                    "unlocode": country + location,
                    "name": name,
                    "name_without_diacritics": name_ascii,
                    "subdivision": subdivision,
                    "function": function,
                    "function_flags": ";".join(function_flags(function)),
                    "status": status,
                    "source_function_column": source_function_field,
                    "source_status_column": source_status_field,
                    "date_yymm": date,
                    "iata": iata,
                    "coordinates_raw": coordinates,
                    "latitude_decimal": f"{lat:.6f}" if lat is not None else "",
                    "longitude_decimal": f"{lon:.6f}" if lon is not None else "",
                    "coordinate_parse_error": coordinate_error or "",
                    "approx_km_to_chennai_reference": (
                        f"{haversine_km(lat, lon, *PILOT_REFERENCES['Chennai Port']):.3f}"
                        if lat is not None and lon is not None else ""
                    ),
                    "approx_km_to_kamarajar_reference": (
                        f"{haversine_km(lat, lon, *PILOT_REFERENCES['Kamarajar Port']):.3f}"
                        if lat is not None and lon is not None else ""
                    ),
                    "matched_target_groups": ";".join(matched),
                    "remarks": remarks,
                })
            part_summaries.append({
                "member": member_name,
                "member_bytes": len(raw),
                "encoding": encoding,
                "nonempty_rows": part_rows,
                "data_rows_parsed": part_data_rows,
                "india_rows": part_india_rows,
            })

    if all_records == 0:
        raise RuntimeError("No valid UN/LOCODE data rows were parsed from the recognised CSV members.")

    duplicate_code_keys = [
        {"country": key[0], "location": key[1], "occurrences": count}
        for key, count in duplicate_code_counts.items() if count > 1
    ]
    duplicate_exact_records = sum(count - 1 for count in exact_record_counts.values() if count > 1)
    duplicate_code_keys.sort(key=lambda item: (-item["occurrences"], item["country"], item["location"]))
    india_duplicate_code_keys = [
        item for item in duplicate_code_keys if item["country"] == "IN"
    ]

    match_fields = [
        "source_file", "change", "country", "location", "unlocode", "name",
        "name_without_diacritics", "subdivision", "function", "function_flags",
        "status", "source_function_column", "source_status_column",
        "date_yymm", "iata", "coordinates_raw", "latitude_decimal",
        "longitude_decimal", "coordinate_parse_error",
        "approx_km_to_chennai_reference", "approx_km_to_kamarajar_reference",
        "matched_target_groups", "remarks",
    ]
    write_csv(run_dir / "india_location_matches.csv", india_matches, match_fields)
    write_csv(
        run_dir / "india_status_counts.csv",
        [{"status": key, "records": value} for key, value in sorted(india_status_counts.items())],
        ["status", "records"],
    )
    write_csv(
        run_dir / "india_change_counts.csv",
        [{"change_indicator": key, "records": value} for key, value in sorted(india_change_counts.items())],
        ["change_indicator", "records"],
    )
    write_csv(
        run_dir / "india_subdivision_counts.csv",
        [{"subdivision": key, "records": value} for key, value in sorted(india_subdivisions.items())],
        ["subdivision", "records"],
    )
    write_csv(
        run_dir / "india_function_position_counts.csv",
        [{"function_position": key, "records": value} for key, value in sorted(india_function_counts.items())],
        ["function_position", "records"],
    )
    write_csv(
        run_dir / "schema_anomalies_sample.csv",
        anomaly_rows,
        ["source_file", "line_number", "issue", "field_count", "sample"],
    )

    return {
        "code_list_members": part_summaries,
        "global": {
            "records_parsed": all_records,
            "records_by_country": dict(sorted(country_counts.items())),
            "status_counts": dict(sorted(status_counts.items())),
            "change_indicator_counts": dict(sorted(change_counts.items())),
            "field_count_distribution": dict(sorted(field_count_distribution.items())),
            "csv_encodings": dict(encoding_counts),
            "records_with_invalid_code_shape": invalid_code_count,
            "records_with_invalid_function_shape": invalid_function_count,
            "records_with_no_function_marked": no_function_marked_count,
            "records_with_invalid_iata_shape": invalid_iata_count,
            "records_with_iata_dash_placeholder": iata_dash_placeholder_count,
            "records_with_unknown_status": invalid_status_count,
            "records_with_current_recommendation_status": current_status_count,
            "records_with_legacy_recommendation_status": legacy_status_count,
            "records_with_historical_status_not_in_2020_recommendation": historical_status_count,
            "records_with_blank_status": blank_status_count,
            "records_with_unknown_change_indicator": invalid_change_count,
            "records_with_invalid_yymm_date": invalid_date_count,
            "records_with_function_status_columns_swapped": function_status_swaps,
            "records_with_extra_fields_beyond_12": records_with_extra_fields,
            "short_country_support_rows_skipped": short_support_rows_skipped,
            "country_header_rows_skipped": country_header_rows_skipped,
            "non_location_support_rows_skipped": non_location_support_rows_skipped,
            "records_with_coordinates": coordinate_nonempty,
            "coordinates_parsed": coordinate_valid,
            "coordinates_unparsed_or_invalid": coordinate_invalid,
            "duplicate_country_location_keys": len(duplicate_code_keys),
            "duplicate_country_location_key_samples": duplicate_code_keys[:50],
            "india_duplicate_country_location_keys": india_duplicate_code_keys,
            "exact_duplicate_record_excess_occurrences": duplicate_exact_records,
            "parse_anomaly_sample_count": len(anomaly_rows),
            "parse_notes": parse_errors,
        },
        "india": {
            "records_parsed": india_records,
            "unique_country_location_keys": len({
                key for key in duplicate_code_counts if key[0] == "IN"
            }),
            "status_counts": dict(sorted(india_status_counts.items())),
            "change_indicator_counts": dict(sorted(india_change_counts.items())),
            "subdivision_counts": dict(sorted(india_subdivisions.items())),
            "function_position_counts": dict(sorted(india_function_counts.items())),
            "records_with_coordinates": india_coordinate_nonempty,
            "coordinates_parsed": india_coordinate_valid,
            "coordinates_unparsed_or_invalid": india_coordinate_invalid,
            "nearest_coordinate_location_to_each_pilot_port": india_nearest_by_port,
            "target_name_match_records": len(india_matches),
            "target_name_match_groups": sorted({
                group for record in india_matches
                for group in record["matched_target_groups"].split(";") if group
            }),
            "target_matches": india_matches,
        },
        "outputs": {
            "india_location_matches_csv": str(run_dir / "india_location_matches.csv"),
            "india_status_counts_csv": str(run_dir / "india_status_counts.csv"),
            "india_change_counts_csv": str(run_dir / "india_change_counts.csv"),
            "india_subdivision_counts_csv": str(run_dir / "india_subdivision_counts.csv"),
            "india_function_position_counts_csv": str(run_dir / "india_function_position_counts.csv"),
            "schema_anomalies_sample_csv": str(run_dir / "schema_anomalies_sample.csv"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the bounded UN/LOCODE Stage C validation batch.")
    parser.add_argument(
        "--output-dir",
        help="Optional output root on a drive with sufficient free space. A UTC run folder is created inside it.",
    )
    args = parser.parse_args()

    started = utc_now()
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    project_root = Path.cwd()
    output_root = Path(args.output_dir).expanduser().resolve() if args.output_dir else (
        project_root / "data" / "source-experiments" / "stage-c" / "unlocode"
    )
    run_dir = output_root / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=False)
    archive_path = run_dir / "unlocode-latest.zip"
    summary_path = run_dir / "summary.json"

    summary = {
        "probe": "UNECE UN/LOCODE latest pre-release",
        "probe_version": VERSION,
        "run_id": run_id,
        "started_at_utc": utc_iso(started),
        "publications_url": PUBLICATIONS_URL,
        "prerelease_url": PRERELEASE_URL,
        "requests_policy": "One publications-page GET, one archive HEAD, and one archive GET only after explicit confirmation; no retries.",
        "intended_scope": "Local, bounded, non-commercial academic feasibility review. No redistribution or public deployment.",
        "limitations": [
            "The UN/LOCODE entry identifies a trade/transport location, not necessarily an individual terminal or facility.",
            "Function 1 means a maritime port exists within the coded location; it does not mean the code denotes only that port.",
            "Published coordinates are degrees/minutes with one-minute resolution, approximately 1.8 km; they are not terminal-grade coordinates.",
            "A code may appear more than once because of change/reference entries; duplicate country+location pairs must be interpreted with Change and Date, not blindly deduplicated.",
            "Status and function indicators describe data attributes; they do not independently prove current physical operation or commercial suitability.",
            "The latest pre-release is continuously maintained and may change before an official production release.",
            "Official website terms and the page's CC BY 4.0 footer create an unresolved scope question for dataset reuse; no integration or redistribution approval is inferred.",
        ],
    }

    try:
        print("SupplySentry2 | UN/LOCODE Stage C validation")
        print(f"Run ID: {run_id}")
        print(f"Output directory: {run_dir}")
        print("Step 1/5: Reading official UNECE publications metadata...")
        page_bytes, page_http = request_once(PUBLICATIONS_URL, "GET", MAX_PAGE_BYTES)
        page_metadata = parse_page_metadata(page_bytes)
        summary["publications_page"] = {"http": page_http, **page_metadata}
        if page_http.get("http_status") != 200:
            raise RuntimeError("UNECE publications page did not return HTTP 200.")
        if not page_metadata["mentions_prerelease"]:
            raise RuntimeError("The publications page no longer advertises a pre-release; inspect the page before proceeding.")

        print("Step 2/5: Checking latest pre-release archive size and metadata...")
        try:
            _, head_headers = request_once(PRERELEASE_URL, "HEAD")
            summary["archive_head"] = head_headers
        except RuntimeError as exc:
            # Some static hosts do not implement HEAD. A controlled GET remains
            # bounded by MAX_ARCHIVE_BYTES, but 401/403/429 are never bypassed.
            if "HTTP 405" not in str(exc) and "HTTP 501" not in str(exc):
                raise
            head_headers = {"http_status": None, "head_not_supported": True}
            summary["archive_head"] = head_headers

        content_length = head_headers.get("content_length")
        expected_length = int(content_length) if content_length and content_length.isdigit() else None
        if expected_length is not None and expected_length > MAX_ARCHIVE_BYTES:
            raise RuntimeError(
                f"Live archive size {expected_length} exceeds the {MAX_ARCHIVE_BYTES}-byte safety limit."
            )
        if expected_length is None:
            required_free = 400 * 1024 * 1024
        else:
            required_free = 2 * expected_length + 200 * 1024 * 1024
        free_bytes = shutil.disk_usage(run_dir).free
        summary["disk_preflight"] = {
            "free_bytes": free_bytes,
            "required_free_bytes": required_free,
            "passed": free_bytes >= required_free,
        }
        if free_bytes < required_free:
            raise RuntimeError(
                f"Insufficient free space: {free_bytes} bytes available; {required_free} required."
            )

        print("Step 3/5: Explicit confirmation before downloading the official pre-release ZIP.")
        print("The website terms limit general site materials to personal, non-commercial use and restrict redistribution/derivative works.")
        print("The page also states UN/CEFACT standards are free under CC BY 4.0; applicability to the data file needs clarification.")
        print("This probe keeps the archive and outputs local; do not publish or redistribute them.")
        confirmation = input(
            f"Type DOWNLOAD to fetch the latest UN/LOCODE pre-release ZIP to {archive_path}: "
        ).strip()
        if confirmation != "DOWNLOAD":
            summary["download"] = {"download_action": "NOT_DOWNLOADED_USER_DECLINED"}
            summary["outcome"] = "PREFLIGHT_COMPLETE_DOWNLOAD_NOT_CONFIRMED"
            summary["finished_at_utc"] = utc_iso(utc_now())
            summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
            print("Download cancelled. Preflight summary:", summary_path)
            return 0

        download_result = download_archive(archive_path, expected_length)
        summary["download"] = download_result

        print("Step 4/5: Verifying ZIP integrity and parsing official code-list CSV parts...")
        analysis = parse_code_lists(archive_path, run_dir)
        summary["archive"] = {
            "file_name": archive_path.name,
            "file_size_bytes": archive_path.stat().st_size,
            "zip_sha256": download_result["sha256"],
            "crc_test": "PASSED",
            "member_inventory": [],
        }
        with zipfile.ZipFile(archive_path, "r") as archive:
            summary["archive"]["member_inventory"] = [
                {
                    "name": info.filename,
                    "compressed_bytes": info.compress_size,
                    "uncompressed_bytes": info.file_size,
                    "is_directory": info.is_dir(),
                }
                for info in archive.infolist()
            ]
        summary["analysis"] = analysis

        print("Step 5/5: Writing final summary...")
        finished = utc_now()
        summary["finished_at_utc"] = utc_iso(finished)
        summary["duration_seconds"] = round((finished - started).total_seconds(), 3)
        summary["outcome"] = "ARCHIVE_VERIFIED_AND_CODE_LISTS_PARSED"
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        global_data = analysis["global"]
        india_data = analysis["india"]
        print(f"ZIP: DOWNLOADED_AND_CRC_VERIFIED | bytes={archive_path.stat().st_size}")
        print(f"Global location rows parsed: {global_data['records_parsed']}")
        print(f"India location rows: {india_data['records_parsed']}")
        print(f"India target-name match rows: {india_data['target_name_match_records']}")
        print(f"Invalid code/function/unrecognized-status/date counts: {global_data['records_with_invalid_code_shape']}/"
              f"{global_data['records_with_invalid_function_shape']}/"
              f"{global_data['records_with_unknown_status']}/"
              f"{global_data['records_with_invalid_yymm_date']}")
        print(f"Historical status values outside 2020 Recommendation table: "
              f"{global_data['records_with_historical_status_not_in_2020_recommendation']}")
        print(f"IATA '---' placeholders: {global_data['records_with_iata_dash_placeholder']}")
        print(f"India coordinates parsed: {india_data['coordinates_parsed']} / "
              f"{india_data['records_with_coordinates']}")
        print("Summary:", summary_path)
        print("Matches:", run_dir / "india_location_matches.csv")
        print("No database, production files or Git-tracked data were changed.")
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
