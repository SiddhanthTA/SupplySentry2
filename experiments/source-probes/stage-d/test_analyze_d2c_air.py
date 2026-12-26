"""Offline regression tests for the D2-C air evidence analyzer."""
from __future__ import annotations

import contextlib
import csv
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import analyze_d2c_air as analyzer


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def epoch(value: str) -> int:
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=timezone.utc).timestamp())


class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.our_dir = self.root / "ourairports" / "run_20261225T100403Z"
        self.our_dir.mkdir(parents=True)
        self.stage_c_aw = self.root / "aviationweather_stage_c" / "run_20261224T123358Z"
        self.stage_c_aw.mkdir(parents=True)
        self.d2_aw = self.root / "aviationweather_d2" / "run_20261226T170000Z"
        self.d2_aw.mkdir(parents=True)
        self.our_summary = self._make_ourairports()
        self.stage_c_summary = self._make_stage_c_aw()
        self.d2_summary = self._make_d2_aw()

    def tearDown(self):
        self.temp.cleanup()

    def _make_ourairports(self) -> Path:
        airport_fields = ["id", "ident", "type", "name", "latitude_deg", "longitude_deg", "iso_country", "iso_region",
                          "municipality", "scheduled_service", "icao_code", "gps_code", "iata_code", "local_code"]
        airports = [
            {"id": "1", "ident": "VOMM", "type": "large_airport", "name": "Chennai International Airport", "latitude_deg": "12.990005", "longitude_deg": "80.169296", "iso_country": "IN", "iso_region": "IN-TN", "municipality": "Chennai", "scheduled_service": "yes", "icao_code": "VOMM", "gps_code": "VOMM", "iata_code": "MAA", "local_code": ""},
            {"id": "2", "ident": "VABB", "type": "large_airport", "name": "Mumbai Airport", "latitude_deg": "19.0896", "longitude_deg": "72.8656", "iso_country": "IN", "iso_region": "IN-MH", "municipality": "Mumbai", "scheduled_service": "yes", "icao_code": "VABB", "gps_code": "VABB", "iata_code": "BOM", "local_code": ""},
            {"id": "3", "ident": "VEVZ", "type": "medium_airport", "name": "Visakhapatnam Airport / INS Dega", "latitude_deg": "17.7212", "longitude_deg": "83.2245", "iso_country": "IN", "iso_region": "IN-AP", "municipality": "Visakhapatnam", "scheduled_service": "no", "icao_code": "VOVZ", "gps_code": "VOVZ", "iata_code": "", "local_code": ""},
            {"id": "4", "ident": "VOVI", "type": "large_airport", "name": "Bhogapuram Airport", "latitude_deg": "18.0", "longitude_deg": "83.5", "iso_country": "IN", "iso_region": "IN-AP", "municipality": "Bhogapuram", "scheduled_service": "yes", "icao_code": "VOVI", "gps_code": "VOVI", "iata_code": "VTZ", "local_code": ""},
            {"id": "5", "ident": "VECC", "type": "large_airport", "name": "Kolkata Airport", "latitude_deg": "22.6547", "longitude_deg": "88.4467", "iso_country": "IN", "iso_region": "IN-WB", "municipality": "Kolkata", "scheduled_service": "yes", "icao_code": "VECC", "gps_code": "VECC", "iata_code": "CCU", "local_code": ""},
            {"id": "6", "ident": "VOCI", "type": "large_airport", "name": "Cochin Airport", "latitude_deg": "10.152", "longitude_deg": "76.4019", "iso_country": "IN", "iso_region": "IN-KL", "municipality": "Kochi", "scheduled_service": "yes", "icao_code": "VOCI", "gps_code": "VOCI", "iata_code": "COK", "local_code": ""},
        ]
        runway_fields = ["id", "airport_ref", "airport_ident", "length_ft", "width_ft", "surface", "closed", "lighted", "le_ident", "he_ident"]
        runways = [
            {"id": "101", "airport_ref": "1", "airport_ident": "VOMM", "length_ft": "12000", "width_ft": "150", "surface": "ASP", "closed": "0", "lighted": "1", "le_ident": "07", "he_ident": "25"},
            {"id": "102", "airport_ref": "1", "airport_ident": "VOMM", "length_ft": "9000", "width_ft": "150", "surface": "ASP", "closed": "0", "lighted": "1", "le_ident": "12", "he_ident": "30"},
            {"id": "103", "airport_ref": "2", "airport_ident": "VABB", "length_ft": "11000", "width_ft": "150", "surface": "ASP", "closed": "0", "lighted": "1", "le_ident": "09", "he_ident": "27"},
            {"id": "104", "airport_ref": "3", "airport_ident": "VEVZ", "length_ft": "6000", "width_ft": "100", "surface": "ASP", "closed": "0", "lighted": "0", "le_ident": "10", "he_ident": "28"},
            {"id": "105", "airport_ref": "4", "airport_ident": "VOVI", "length_ft": "12000", "width_ft": "150", "surface": "CON", "closed": "0", "lighted": "1", "le_ident": "10", "he_ident": "28"},
            {"id": "106", "airport_ref": "5", "airport_ident": "VECC", "length_ft": "12000", "width_ft": "150", "surface": "ASP", "closed": "0", "lighted": "1", "le_ident": "01", "he_ident": "19"},
            {"id": "107", "airport_ref": "6", "airport_ident": "VOCI", "length_ft": "11000", "width_ft": "150", "surface": "ASP", "closed": "0", "lighted": "1", "le_ident": "09", "he_ident": "27"},
        ]
        country_fields = ["id", "code", "name"]
        country_rows = [{"id": "1", "code": "IN", "name": "India"}]
        region_fields = ["id", "code", "iso_country", "name"]
        region_rows = [
            {"id": str(index), "code": code, "iso_country": "IN", "name": code}
            for index, code in enumerate(("IN-TN", "IN-MH", "IN-AP", "IN-WB", "IN-KL"), start=1)
        ]
        data = {
            "airports": ("airports.csv", airport_fields, airports),
            "runways": ("runways.csv", runway_fields, runways),
            "countries": ("countries.csv", country_fields, country_rows),
            "regions": ("regions.csv", region_fields, region_rows),
        }
        downloads, dataset_audit = [], {}
        for key, (filename, fields, rows) in data.items():
            path = self.our_dir / filename
            write_csv(path, fields, rows)
            digest = analyzer.hashlib.sha256(path.read_bytes()).hexdigest()
            downloads.append({"dataset": key, "sha256": digest})
            dataset_audit[key] = {"row_count": len(rows), "columns": fields}
        summary = {
            "source": "OurAirports", "run_id": "20261225T100403Z", "downloads": downloads,
            "dataset_audit": dataset_audit, "completion": {"all_four_downloaded": True, "all_four_parsed": True},
        }
        path = self.our_dir / "summary.json"
        path.write_text(json.dumps(summary), encoding="utf-8")
        return path

    def _make_stage_c_aw(self) -> Path:
        summary = {
            "source": "AviationWeather.gov", "run_id": "20261224T123358Z", "started_at_utc": "2026-12-24T12:33:58Z",
            "results": [
                {"product": "METAR", "records": [{"icaoId": "VOMM", "obsTime": epoch("2026-12-24T12:30:00Z"), "obsTime_utc": "2026-12-24T12:30:00Z", "lat": 12.994, "lon": 80.18}]},
                {"product": "TAF", "records": [{"icaoId": "VOMM", "issueTime": "2026-12-24T11:00:00Z", "validTimeFrom": "2026-12-24T12:00:00Z", "validTimeTo": "2026-12-25T18:00:00Z"}]},
            ],
        }
        path = self.stage_c_aw / "summary.json"
        path.write_text(json.dumps(summary), encoding="utf-8")
        return path

    def _make_d2_aw(self) -> Path:
        results = []
        for code in ("VOMM", "VABB", "VOVZ", "VOVI", "VECC", "VOCI"):
            for product in ("METAR", "TAF"):
                item = {
                    "requested_icao": code, "station": {"icao": code}, "product": product,
                    "http_status": 204, "outcome": "HTTP_204_VALID_NO_DATA", "record_count": 0,
                    "retrieved_at_utc": "2026-12-26T17:00:00Z", "records": [],
                }
                results.append(item)
        # Chennai METAR and TAF both have records in the D2 snapshot.
        results[0].update({
            "http_status": 200, "outcome": "JSON_AND_RECORDS_PARSED", "record_count": 1,
            "returned_station_ids": ["VOMM"],
            "records": [{"icaoId": "VOMM", "top_level_field_names": ["icaoId", "obsTime", "lat", "lon", "temp", "fltCat"],
                         "observation_timestamp_present": True, "observation_freshness_bucket": "UNDER_1_HOUR",
                         "location_coordinate_pair_present": True, "weather_fields_present": ["temp", "fltCat"]}],
            "vomm_timestamp_progression": "TIMESTAMP_ADVANCED",
        })
        results[1].update({
            "http_status": 200, "outcome": "JSON_AND_RECORDS_PARSED", "record_count": 1,
            "returned_station_ids": ["VOMM"],
            "records": [{"icaoId": "VOMM", "top_level_field_names": ["icaoId", "issueTime", "validTimeFrom", "validTimeTo", "fcsts"],
                         "issue_timestamp_present": True, "issue_freshness_bucket": "1_TO_3_HOURS",
                         "validity_start_present": True, "validity_end_present": True,
                         "forecast_segment_count": 2, "forecast_segment_field_names": ["timeFrom", "timeTo", "fcstChange"],
                         "forecast_segment_time_fields_present": True}],
            "vomm_timestamp_progression": "TIMESTAMP_ADVANCED",
        })
        summary = {
            "source": "AviationWeather.gov", "run_id": "20261226T170000Z", "started_at_utc": "2026-12-26T17:00:00Z",
            "request_policy": {"requests_planned": 12, "requests_made": 12}, "results": results,
        }
        path = self.d2_aw / "summary.json"
        path.write_text(json.dumps(summary), encoding="utf-8")
        return path

    def test_ourairports_selected_airport_crosswalk_rebuilds_six_separate_targets(self):
        result = analyzer.analyze_ourairports(self.our_summary)
        self.assertEqual(result["status"], "ANALYZED")
        self.assertEqual(len(result["airport_targets"]), 6)
        self.assertTrue(all(item["match_count"] == 1 for item in result["airport_targets"]))

    def test_ins_dega_and_bhogapuram_remain_distinct_records(self):
        result = analyzer.analyze_ourairports(self.our_summary)
        transition = result["visakhapatnam_code_transition"]
        self.assertEqual(transition["vovz_match_count"], 1)
        self.assertEqual(transition["vovi_match_count"], 1)
        self.assertEqual(transition["overlapping_airport_record_ids"], [])
        self.assertNotEqual(
            result["airport_targets"][2]["matches"][0]["airport"]["id"],
            result["airport_targets"][3]["matches"][0]["airport"]["id"],
        )

    def test_duplicate_landing_surface_ids_are_reported(self):
        runway_path = self.our_dir / "runways.csv"
        with runway_path.open("r", encoding="utf-8-sig") as handle:
            existing = list(csv.DictReader(handle))
        duplicate = dict(existing[0])
        duplicate["airport_ref"] = "2"
        duplicate["airport_ident"] = "VABB"
        fields = list(existing[0])
        write_csv(runway_path, fields, existing + [duplicate])
        summary = json.loads(self.our_summary.read_text(encoding="utf-8"))
        summary["downloads"] = [
            {**item, "sha256": analyzer.hashlib.sha256((self.our_dir / (item["dataset"] + ".csv") if item["dataset"] != "airports" else self.our_dir / "airports.csv").read_bytes()).hexdigest()}
            if item["dataset"] == "runways" else item
            for item in summary["downloads"]
        ]
        summary["dataset_audit"]["runways"]["row_count"] = len(existing) + 1
        self.our_summary.write_text(json.dumps(summary), encoding="utf-8")
        result = analyzer.analyze_ourairports(self.our_summary)
        duplicates = result["runway_linkage"]["duplicate_landing_surface_ids"]
        self.assertEqual(duplicates["duplicate_value_count"], 1)
        self.assertEqual(duplicates["excess_occurrences"], 1)

    def test_selected_airport_runway_linkage_uses_both_foreign_keys(self):
        result = analyzer.analyze_ourairports(self.our_summary)
        chennai = next(item for item in result["airport_targets"] if item["target_key"] == "chennai")
        self.assertEqual(chennai["matches"][0]["landing_surface_count"], 2)
        self.assertTrue(chennai["matches"][0]["landing_surface_ids_match_between_both_foreign_keys"])

    def test_each_runways_row_is_labelled_as_landing_surface_not_conventional_runway(self):
        result = analyzer.analyze_ourairports(self.our_summary)
        self.assertIn("helipad or waterway", result["runway_linkage"]["semantics"])

    def test_snapshot_sha256_is_recomputed_against_stage_c_manifest(self):
        result = analyzer.analyze_ourairports(self.our_summary)
        self.assertTrue(all(item["matches_summary"] for item in result["sha256_checks"].values()))

    def test_modified_snapshot_file_is_reported_as_hash_mismatch(self):
        path = self.our_dir / "airports.csv"
        path.write_text(path.read_text(encoding="utf-8-sig") + "", encoding="utf-8")
        # Change a byte without changing the original Stage C hash manifest.
        with path.open("a", encoding="utf-8") as handle:
            handle.write("\n")
        result = analyzer.analyze_ourairports(self.our_summary)
        self.assertFalse(result["sha256_checks"]["airports"]["matches_summary"])
        self.assertTrue(any("SHA-256" in error for error in result["errors"]))

    def test_vomm_timestamp_comparison_uses_observation_and_taf_issue_times(self):
        airport_result = analyzer.analyze_ourairports(self.our_summary)
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        metar = next(item for item in result["vomm_cross_run_timestamp_comparison"] if item["product"] == "METAR")
        taf = next(item for item in result["vomm_cross_run_timestamp_comparison"] if item["product"] == "TAF")
        self.assertEqual(metar["timestamp_progression"], "TIMESTAMP_ADVANCED")
        self.assertEqual(metar["freshness_bucket"], "UNDER_1_HOUR")
        self.assertEqual(taf["timestamp_progression"], "TIMESTAMP_ADVANCED")
        self.assertEqual(taf["freshness_bucket"], "1_TO_3_HOURS")

    def test_one_valid_204_is_not_counted_as_failure_or_data_present(self):
        airport_result = analyzer.analyze_ourairports(self.our_summary)
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        self.assertEqual(result["valid_http_204_no_data_results"], 10)
        self.assertTrue(any(row["valid_no_data_response"] and not row["data_present"] for row in result["airport_product_coverage"]))

    def test_weather_schema_diagnostics_retain_presence_not_provider_values(self):
        airport_result = analyzer.analyze_ourairports(self.our_summary)
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        chennai = next(row for row in result["record_schema_diagnostics"] if row["icao"] == "VOMM" and row["product"] == "METAR")
        self.assertTrue(chennai["observation_timestamp_present"])
        self.assertTrue(chennai["location_coordinate_pair_present"])
        self.assertIn("temp", chennai["weather_fields_present"])
        self.assertNotIn("lat", chennai)
        self.assertNotIn("temperature_c", chennai)

    def test_coverage_matrix_has_six_airports_by_two_products(self):
        airport_result = analyzer.analyze_ourairports(self.our_summary)
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        self.assertEqual(len(result["airport_product_coverage"]), 12)


    def test_incomplete_or_unexpected_provider_probe_results_are_not_marked_complete(self):
        data = json.loads(self.d2_summary.read_text())
        data["results"] = data["results"][:-1]
        self.d2_summary.write_text(json.dumps(data))
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        self.assertEqual(result["status"], "ANALYZED_WITH_INCOMPLETE_OR_UNEXPECTED_RESULTS")
        self.assertEqual(result["missing_request_results"], 1)
        self.assertFalse(result["request_coverage_complete"])

    def test_empty_api_sample_does_not_create_weather_airport_join(self):
        data = json.loads(self.d2_summary.read_text())
        for item in data["results"]:
            item["http_status"] = 204
            item["outcome"] = "HTTP_204_VALID_NO_DATA"
            item["record_count"] = 0
            item["records"] = []
        self.d2_summary.write_text(json.dumps(data))
        airport_result = analyzer.analyze_ourairports(self.our_summary)
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        self.assertEqual(result["record_schema_diagnostics"], [])
        self.assertTrue(all(not row["data_present"] for row in result["airport_product_coverage"]))


    def test_station_mismatch_is_not_attributed_to_requested_airport(self):
        data = json.loads(self.d2_summary.read_text())
        data["results"][0].update({
            "http_status": 200, "outcome": "PARSED_STATION_ID_MISMATCH", "record_count": 1,
            "returned_station_ids": ["VABB"],
            "records": [{"icaoId": "VABB", "top_level_field_names": ["icaoId", "obsTime"],
                         "observation_timestamp_present": True, "observation_freshness_bucket": "UNDER_1_HOUR"}],
        })
        self.d2_summary.write_text(json.dumps(data))
        airport_result = analyzer.analyze_ourairports(self.our_summary)
        result = analyzer.analyze_aviationweather(self.stage_c_summary, self.d2_summary)
        chennai = next(row for row in result["airport_product_coverage"] if row["icao"] == "VOMM" and row["product"] == "METAR")
        self.assertFalse(chennai["station_id_matches_request"])
        self.assertFalse(chennai["data_present"])
        self.assertFalse(any(row["icao"] == "VOMM" and row["product"] == "METAR" for row in result["record_schema_diagnostics"]))

    def test_d2_weather_summary_does_not_hold_exact_weather_values(self):
        data = json.loads(self.d2_summary.read_text())
        serialized = json.dumps(data)
        self.assertNotIn('"obsTime":', serialized)
        self.assertNotIn('"issueTime":', serialized)
        self.assertNotIn('"temp": 28', serialized)
        self.assertNotIn('"lat": 12.994', serialized)


    def test_missing_csv_is_reported_without_attempting_new_download(self):
        (self.our_dir / "regions.csv").unlink()
        result = analyzer.analyze_ourairports(self.our_summary)
        self.assertEqual(result["status"], "INCOMPLETE_REQUIRED_DATASETS")
        self.assertTrue(any("regions.csv" in item for item in result["errors"]))


    def test_cli_analyzer_writes_expected_outputs_offline(self):
        output_dir = self.root / "analyzer_output"
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = analyzer.main([
                "--ourairports-summary", str(self.our_summary),
                "--aviationweather-stage-c-summary", str(self.stage_c_summary),
                "--aviationweather-d2-summary", str(self.d2_summary),
                "--output-dir", str(output_dir),
            ])
        self.assertEqual(code, 0, stdout.getvalue())
        expected = {
            "summary.json", "source_evidence.csv", "airport_reference_crosswalk.csv",
            "landing_surface_summary.csv", "weather_station_coverage.csv",
            "weather_schema_diagnostics.csv", "vomm_cross_run_comparison.csv",
        }
        self.assertEqual({path.name for path in output_dir.iterdir()}, expected)
        result = json.loads((output_dir / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(result["network_requests"], 0)
        self.assertEqual(result["database_connections"], 0)
        self.assertEqual(result["sources"]["aviationweather"]["request_count_made"], 12)

    def test_latest_summary_selects_lexicographically_latest_utc_run(self):
        folder = self.root / "runs"
        (folder / "run_20261225T000000Z").mkdir(parents=True)
        (folder / "run_20261226T000000Z").mkdir(parents=True)
        for child in folder.iterdir():
            (child / "summary.json").write_text("{}")
        self.assertEqual(analyzer.latest_summary(folder).parent.name, "run_20261226T000000Z")


if __name__ == "__main__":
    unittest.main()
