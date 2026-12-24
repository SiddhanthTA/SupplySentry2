r"""Bounded Open-Meteo Marine feasibility probe for the Chennai pilot.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_open_meteo_marine.py

This is an isolated research probe. It does not write to the application database,
does not require credentials, and performs at most one GET request per location.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


SCRIPT_VERSION = "1.0.1"
API_URL = "https://marine-api.open-meteo.com/v1/marine"
TIMEOUT_SECONDS = 30
USER_AGENT = "SupplySentry2-StageC-MarineFeasibility/1.0 (academic research probe)"

# Keep the list below small and intentional. The requested points are port
# reference coordinates, not berth-level or navigational positions.
LOCATIONS: list[dict[str, Any]] = [
    {
        "slug": "chennai_port",
        "name": "Chennai Port",
        "latitude": 13.101205578857394,
        "longitude": 80.29677825324764,
        "coordinate_source": "Indian Ports Association port details page",
        "coordinate_source_url": "https://ipa.org.in/port/9",
    },
    {
        "slug": "kamarajar_port",
        "name": "Kamarajar Port",
        "latitude": 13.258333333333333,
        "longitude": 80.35,
        "coordinate_source": (
            "Kamarajar Port Limited official document: "
            "13 degrees 15 minutes 30 seconds N, 80 degrees 21 minutes E"
        ),
        "coordinate_source_url": (
            "https://kamarajarport.in/public/assets/docs/uploads/tender_file/"
            "1690355109_8cbda16a6c39565311dd.pdf"
        ),
    },
]

HOURLY_VARIABLES = [
    "wave_height",
    "wave_direction",
    "wave_period",
    "swell_wave_height",
    "swell_wave_direction",
    "swell_wave_period",
    "ocean_current_velocity",
    "ocean_current_direction",
]

CRITICAL_VARIABLES = [
    "wave_height",
    "ocean_current_velocity",
]

FORECAST_DAYS = 3
MIN_CRITICAL_COMPLETENESS_PERCENT = 80.0


def utc_now() -> str:
    """Return an ISO-8601 UTC timestamp for retrieval metadata."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def haversine_km(
    latitude_a: float,
    longitude_a: float,
    latitude_b: float,
    longitude_b: float,
) -> float:
    """Calculate the great-circle distance between two coordinate pairs."""
    earth_radius_km = 6371.0088
    lat_a = math.radians(latitude_a)
    lat_b = math.radians(latitude_b)
    delta_lat = math.radians(latitude_b - latitude_a)
    delta_lon = math.radians(longitude_b - longitude_a)

    value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat_a) * math.cos(lat_b) * math.sin(delta_lon / 2) ** 2
    )
    return 2 * earth_radius_km * math.asin(math.sqrt(min(1.0, value)))


def as_float(value: Any) -> float | None:
    try:
        if value is None:
            return None
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def parse_iso_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None

    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = candidate[:-1] + "+00:00"

    try:
        return datetime.fromisoformat(candidate)
    except ValueError:
        return None


def build_request_url(location: dict[str, Any]) -> str:
    parameters = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "hourly": ",".join(HOURLY_VARIABLES),
        "forecast_days": FORECAST_DAYS,
        "timezone": "UTC",
        "timeformat": "iso8601",
        "cell_selection": "sea",
    }
    return f"{API_URL}?{urlencode(parameters)}"


def request_location(location: dict[str, Any]) -> dict[str, Any]:
    """Make one GET request and return the response plus retrieval metadata."""
    request_url = build_request_url(location)
    request_started_utc = utc_now()
    started = time.perf_counter()

    request = Request(
        request_url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
        method="GET",
    )

    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read()
            status_code = int(response.status)
            headers = response.headers
    except HTTPError as error:
        body_preview = ""
        try:
            body_preview = error.read(1200).decode("utf-8", errors="replace")
        except OSError:
            pass

        return {
            "location": location,
            "request_url": request_url,
            "request_started_utc": request_started_utc,
            "retrieved_at_utc": utc_now(),
            "duration_seconds": round(time.perf_counter() - started, 3),
            "http_status": int(error.code),
            "content_type": (
                error.headers.get("Content-Type")
                if error.headers is not None
                else None
            ),
            "response_bytes": None,
            "error": f"HTTPError: {error.code} {error.reason}",
            "error_preview": body_preview[:500],
            "payload": None,
        }
    except (URLError, TimeoutError, OSError) as error:
        return {
            "location": location,
            "request_url": request_url,
            "request_started_utc": request_started_utc,
            "retrieved_at_utc": utc_now(),
            "duration_seconds": round(time.perf_counter() - started, 3),
            "http_status": None,
            "content_type": None,
            "response_bytes": None,
            "error": f"{type(error).__name__}: {error}",
            "error_preview": None,
            "payload": None,
        }

    retrieved_at_utc = utc_now()
    content_type = headers.get("Content-Type")
    common = {
        "location": location,
        "request_url": request_url,
        "request_started_utc": request_started_utc,
        "retrieved_at_utc": retrieved_at_utc,
        "duration_seconds": round(time.perf_counter() - started, 3),
        "http_status": status_code,
        "content_type": content_type,
        "response_bytes": len(body),
        "raw_sha256": hashlib.sha256(body).hexdigest(),
        "error": None,
        "error_preview": None,
        "payload": None,
    }

    if status_code != 200:
        common["error"] = f"Unexpected HTTP status: {status_code}"
        common["error_preview"] = body[:500].decode("utf-8", errors="replace")
        return common

    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        common["error"] = f"JSON parse error: {type(error).__name__}: {error}"
        common["error_preview"] = body[:500].decode("utf-8", errors="replace")
        return common

    if not isinstance(payload, dict):
        common["error"] = (
            "Unexpected JSON root type: expected an object for a single location"
        )
        return common

    common["payload"] = payload
    common["raw_body_text"] = body.decode("utf-8")
    return common


def summarise_payload(result: dict[str, Any], raw_path: Path) -> dict[str, Any]:
    payload = result["payload"]
    location = result["location"]

    if not isinstance(payload, dict):
        return {
            "location": location["name"],
            "http_status": result["http_status"],
            "parse_status": "NOT_PARSED",
            "error": result["error"],
            "error_preview": result["error_preview"],
        }

    hourly = payload.get("hourly")
    if not isinstance(hourly, dict):
        return {
            "location": location["name"],
            "http_status": result["http_status"],
            "parse_status": "JSON_VALID_BUT_HOURLY_OBJECT_MISSING",
            "response_keys": sorted(payload.keys()),
            "error": "Expected an hourly object was not returned.",
        }

    times = hourly.get("time")
    if not isinstance(times, list):
        times = []

    parsed_times = [parse_iso_time(value) for value in times]
    valid_time_count = sum(value is not None for value in parsed_times)
    valid_time_values = [value for value in parsed_times if value is not None]
    time_strings = [str(value) for value in times]
    duplicate_time_count = len(time_strings) - len(set(time_strings))

    chronological = all(
        valid_time_values[index] <= valid_time_values[index + 1]
        for index in range(len(valid_time_values) - 1)
    )

    time_steps_minutes: list[float] = []
    for index in range(len(valid_time_values) - 1):
        difference = (
            valid_time_values[index + 1] - valid_time_values[index]
        ).total_seconds() / 60
        time_steps_minutes.append(round(difference, 3))

    variable_metrics: dict[str, Any] = {}
    array_lengths_match = True

    for variable in HOURLY_VARIABLES:
        values = hourly.get(variable)
        if not isinstance(values, list):
            variable_metrics[variable] = {
                "present": False,
                "array_length": None,
                "non_null_count": 0,
                "null_count": None,
                "missing_percent": None,
                "numeric_min": None,
                "numeric_max": None,
            }
            array_lengths_match = False
            continue

        if len(values) != len(times):
            array_lengths_match = False

        non_null_values = [value for value in values if value is not None]
        numeric_values = [
            number
            for value in non_null_values
            if (number := as_float(value)) is not None
        ]
        count = len(values)
        missing_count = count - len(non_null_values)
        missing_percent = (
            round((missing_count / count) * 100, 2) if count else None
        )

        variable_metrics[variable] = {
            "present": True,
            "array_length": count,
            "non_null_count": len(non_null_values),
            "null_count": missing_count,
            "missing_percent": missing_percent,
            "numeric_min": min(numeric_values) if numeric_values else None,
            "numeric_max": max(numeric_values) if numeric_values else None,
        }

    requested_lat = float(location["latitude"])
    requested_lon = float(location["longitude"])
    returned_lat = as_float(payload.get("latitude"))
    returned_lon = as_float(payload.get("longitude"))

    grid_offset_km = None
    if returned_lat is not None and returned_lon is not None:
        grid_offset_km = round(
            haversine_km(
                requested_lat,
                requested_lon,
                returned_lat,
                returned_lon,
            ),
            3,
        )

    critical_completeness = {}
    for variable in CRITICAL_VARIABLES:
        missing = variable_metrics[variable]["missing_percent"]
        if missing is None:
            critical_completeness[variable] = None
        else:
            critical_completeness[variable] = round(100.0 - missing, 2)

    critical_values_meet_target = all(
        critical_completeness[variable] is not None
        and critical_completeness[variable]
        >= MIN_CRITICAL_COMPLETENESS_PERCENT
        for variable in CRITICAL_VARIABLES
    )

    all_times_valid = bool(times) and valid_time_count == len(times)
    unique_times = duplicate_time_count == 0

    if (
        all_times_valid
        and chronological
        and unique_times
        and array_lengths_match
        and returned_lat is not None
        and returned_lon is not None
        and critical_values_meet_target
    ):
        preliminary_quality_flag = "MEETS_INITIAL_SCREEN"
    else:
        preliminary_quality_flag = "REVIEW_REQUIRED"

    model_keys = [
        key
        for key in (
            "model",
            "models",
            "model_run",
            "model_run_time",
            "model_initialization_time",
        )
        if key in payload
    ]

    summary = {
        "location": location["name"],
        "http_status": result["http_status"],
        "content_type": result["content_type"],
        "response_bytes": result["response_bytes"],
        "request_started_utc": result["request_started_utc"],
        "retrieved_at_utc": result["retrieved_at_utc"],
        "duration_seconds": result["duration_seconds"],
        "request_url": result["request_url"],
        "raw_sha256": result.get("raw_sha256"),
        "parse_status": "JSON_AND_HOURLY_OBJECT_PARSED",
        "response_keys": sorted(payload.keys()),
        "requested_coordinate": {
            "latitude": requested_lat,
            "longitude": requested_lon,
            "source": location["coordinate_source"],
            "source_url": location["coordinate_source_url"],
        },
        "returned_grid_coordinate": {
            "latitude": returned_lat,
            "longitude": returned_lon,
        },
        "requested_to_grid_offset_km": grid_offset_km,
        "generationtime_ms": payload.get("generationtime_ms"),
        "timezone": payload.get("timezone"),
        "timezone_abbreviation": payload.get("timezone_abbreviation"),
        "utc_offset_seconds": payload.get("utc_offset_seconds"),
        "model_metadata_keys_present": model_keys,
        "model_run_time_status": (
            "PRESENT_IN_RESPONSE" if model_keys else "NOT_EXPOSED_IN_RESPONSE"
        ),
        "hourly_time_count": len(times),
        "valid_iso_time_count": valid_time_count,
        "invalid_time_count": len(times) - valid_time_count,
        "first_forecast_time": times[0] if times else None,
        "last_forecast_time": times[-1] if times else None,
        "timestamps_chronological": chronological,
        "duplicate_timestamp_count": duplicate_time_count,
        "time_step_minutes_observed": sorted(set(time_steps_minutes)),
        "hourly_units": payload.get("hourly_units", {}),
        "variable_metrics": variable_metrics,
        "critical_variable_completeness_percent": critical_completeness,
        "all_requested_variable_arrays_match_time_length": array_lengths_match,
        "preliminary_quality_flag": preliminary_quality_flag,
        "screening_threshold_note": (
            f"Provisional {MIN_CRITICAL_COMPLETENESS_PERCENT:.0f}% "
            "non-null target for wave_height and ocean_current_velocity. "
            "This is a project screening target, not an Open-Meteo guarantee."
        ),
        "raw_response_file": str(raw_path),
    }

    return summary


def write_hourly_rows(
    result: dict[str, Any],
    rows: list[dict[str, Any]],
) -> None:
    payload = result.get("payload")
    if not isinstance(payload, dict):
        return

    hourly = payload.get("hourly")
    if not isinstance(hourly, dict):
        return

    times = hourly.get("time")
    if not isinstance(times, list):
        return

    location = result["location"]
    grid_lat = as_float(payload.get("latitude"))
    grid_lon = as_float(payload.get("longitude"))

    for index, valid_time in enumerate(times):
        row: dict[str, Any] = {
            "location": location["name"],
            "valid_time": valid_time,
            "requested_latitude": location["latitude"],
            "requested_longitude": location["longitude"],
            "grid_latitude": grid_lat,
            "grid_longitude": grid_lon,
        }

        for variable in HOURLY_VARIABLES:
            values = hourly.get(variable)
            row[variable] = (
                values[index]
                if isinstance(values, list) and index < len(values)
                else None
            )

        rows.append(row)


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    repository_root = Path(__file__).resolve().parents[3]
    output_base = (
        repository_root
        / "data"
        / "source-experiments"
        / "stage-c"
        / "open-meteo-marine"
    )
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = output_base / f"run_{run_id}"
    output_dir.mkdir(parents=True, exist_ok=True)

    run_started_utc = utc_now()
    print("SupplySentry2 — Stage C Open-Meteo Marine probe")
    print(f"Script version: {SCRIPT_VERSION}")
    print(f"Run started (UTC): {run_started_utc}")
    print(f"Locations: {len(LOCATIONS)}")
    print(f"Forecast days: {FORECAST_DAYS}")
    print(f"Variables: {', '.join(HOURLY_VARIABLES)}")
    print("Requests: one GET per location; no automatic retries.")
    print(f"Output directory: {output_dir}")
    print("")

    results: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []
    hourly_rows: list[dict[str, Any]] = []

    for location in LOCATIONS:
        print(f"Requesting: {location['name']}")
        result = request_location(location)
        raw_path = output_dir / f"raw_{location['slug']}.json"

        if result.get("http_status") in (401, 403):
            result["stop_reason"] = (
                "HTTP 401/403 received. Stopping further requests; do not bypass access controls."
            )
        elif result.get("http_status") == 429:
            result["stop_reason"] = (
                "HTTP 429 received. Stopping further requests; respect limits."
            )

        if isinstance(result.get("payload"), dict):
            raw_path.write_text(result["raw_body_text"], encoding="utf-8")
            summary = summarise_payload(result, raw_path)
            write_hourly_rows(result, hourly_rows)
        else:
            summary = {
                "location": location["name"],
                "http_status": result.get("http_status"),
                "content_type": result.get("content_type"),
                "response_bytes": result.get("response_bytes"),
                "request_started_utc": result.get("request_started_utc"),
                "retrieved_at_utc": result.get("retrieved_at_utc"),
                "duration_seconds": result.get("duration_seconds"),
                "request_url": result.get("request_url"),
                "parse_status": "NOT_PARSED",
                "error": result.get("error"),
                "error_preview": result.get("error_preview"),
                "stop_reason": result.get("stop_reason"),
            }

        results.append(result)
        summaries.append(summary)

        print(f"  HTTP status: {result.get('http_status')}")
        print(f"  Content-Type: {result.get('content_type')}")
        print(f"  Duration: {result.get('duration_seconds')} seconds")
        print(f"  Parse status: {summary.get('parse_status')}")
        if summary.get("requested_to_grid_offset_km") is not None:
            print(
                "  Requested-to-grid offset: "
                f"{summary['requested_to_grid_offset_km']} km"
            )
        if summary.get("preliminary_quality_flag"):
            print(
                "  Preliminary quality flag: "
                f"{summary['preliminary_quality_flag']}"
            )
        if result.get("error"):
            print(f"  Error: {result['error']}")
            if result.get("error_preview"):
                print(f"  Response preview: {result['error_preview'][:250]}")

        if result.get("http_status") in (401, 403, 429):
            print(f"  {result['stop_reason']}")
            break

        print("")

    same_grid_cell_check = None
    successful_summaries = [
        summary
        for summary in summaries
        if summary.get("returned_grid_coordinate", {}).get("latitude") is not None
        and summary.get("returned_grid_coordinate", {}).get("longitude") is not None
    ]

    if len(successful_summaries) >= 2:
        first_grid = successful_summaries[0]["returned_grid_coordinate"]
        second_grid = successful_summaries[1]["returned_grid_coordinate"]
        grid_distance = haversine_km(
            first_grid["latitude"],
            first_grid["longitude"],
            second_grid["latitude"],
            second_grid["longitude"],
        )
        same_grid_cell_check = {
            "returned_grid_distance_km": round(grid_distance, 3),
            "same_returned_grid_cell": grid_distance < 0.1,
            "interpretation": (
                "The two requested port references resolve to effectively the "
                "same returned grid coordinate."
                if grid_distance < 0.1
                else "The returned grid coordinates are distinct."
            ),
        }

    if hourly_rows:
        csv_path = output_dir / "hourly_sample.csv"
        fieldnames = list(hourly_rows[0].keys())
        with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(hourly_rows)
    else:
        csv_path = None

    run_metadata = {
        "experiment": "open_meteo_marine_stage_c",
        "script_version": SCRIPT_VERSION,
        "run_id_utc": run_id,
        "run_started_utc": run_started_utc,
        "run_finished_utc": utc_now(),
        "provider": "Open-Meteo Marine API",
        "api_url": API_URL,
        "request_configuration": {
            "forecast_days": FORECAST_DAYS,
            "hourly_variables": HOURLY_VARIABLES,
            "timezone": "UTC",
            "timeformat": "iso8601",
            "cell_selection": "sea",
            "timeout_seconds": TIMEOUT_SECONDS,
            "automatic_retries": 0,
        },
        "locations_requested": LOCATIONS,
        "results": summaries,
        "same_grid_cell_check": same_grid_cell_check,
        "hourly_csv": str(csv_path) if csv_path else None,
        "raw_response_files": [
            str(output_dir / f"raw_{location['slug']}.json")
            for location in LOCATIONS
            if (output_dir / f"raw_{location['slug']}.json").exists()
        ],
    }

    summary_path = output_dir / "summary.json"
    write_json(summary_path, run_metadata)

    print("")
    print("===== RUN SUMMARY =====")
    for summary in summaries:
        print(
            f"{summary.get('location')}: "
            f"HTTP={summary.get('http_status')}, "
            f"parse={summary.get('parse_status')}, "
            f"quality={summary.get('preliminary_quality_flag', 'NOT_ASSESSED')}"
        )

    if same_grid_cell_check is not None:
        print(
            "Returned grid points separation: "
            f"{same_grid_cell_check['returned_grid_distance_km']} km"
        )
        print(
            "Same returned grid cell: "
            f"{same_grid_cell_check['same_returned_grid_cell']}"
        )

    print(f"Summary JSON: {summary_path}")
    if csv_path is not None:
        print(f"Hourly CSV: {csv_path}")
    print("Raw responses are saved locally; do not commit them to Git.")
    print("No application database or production connector was modified.")

    return 0 if any(
        summary.get("parse_status") == "JSON_AND_HOURLY_OBJECT_PARSED"
        for summary in summaries
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
