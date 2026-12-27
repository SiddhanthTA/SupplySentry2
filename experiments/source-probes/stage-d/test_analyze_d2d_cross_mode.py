#!/usr/bin/env python3
"""Offline regression tests for the D2-D cross-mode evidence analyzer."""
from __future__ import annotations

import contextlib
import csv
from collections import Counter
import hashlib
import io
import types
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import analyze_d2d_cross_mode as analyzer


class D2DCrossModeAnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.original_usgs_import = analyzer.import_usgs_parser
        analyzer.import_usgs_parser = self._fixture_usgs_parser
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.gdacs_dir = self.root / "gdacs" / "run_20261224T125127Z"
        self.usgs_dir = self.root / "usgs" / "run_20261225T122542Z"
        self.unlocode_dir = self.root / "unlocode" / "run_20261225T064619Z"
        self.gdacs_dir.mkdir(parents=True)
        self.usgs_dir.mkdir(parents=True)
        self.unlocode_dir.mkdir(parents=True)
        self._make_gdacs()
        self._make_usgs()
        self._make_unlocode()

    def tearDown(self):
        analyzer.import_usgs_parser = self.original_usgs_import
        self.temp.cleanup()

    @staticmethod
    def _fixture_usgs_parser():
        """Small deterministic stand-in for the already Stage-C-tested parser API.

        The real analyzer imports the repository's probe_usgs_mcs_2026.py v1.0.1.
        These D2 unit tests isolate the adapter contract and use synthetic source rows.
        """
        def decode_csv_bytes(data: bytes):
            return data.decode("utf-8-sig"), "utf-8-sig"

        def analyse_csv_text(text: str):
            rows = list(csv.DictReader(io.StringIO(text)))
            groups = {
                "Lithium": "lithium", "Nickel": "nickel", "Cobalt": "cobalt",
                "Graphite": "graphite", "Copper": "copper", "Rare earths": "rare earth",
            }
            selected = [row for row in rows if any(token in (row.get("MCS chapter", "") + " " + row.get("Commodity", "")).casefold() for token in groups.values())]
            details = {}
            for label, token in groups.items():
                matched = [row for row in selected if token in (row.get("MCS chapter", "") + " " + row.get("Commodity", "")).casefold()]
                world = [row for row in matched if "world" in row.get("Section", "").casefold() and "production" in row.get("Section", "").casefold()]
                details[label] = {
                    "row_count": len(matched),
                    "world_production_or_reserves_section_rows": len(world),
                    "world_total_label_rows": 0,
                    "distinct_country_count_in_world_sections": len({row.get("Country") for row in world if row.get("Country")}),
                    "country_names_sample": sorted({row.get("Country") for row in world if row.get("Country")}),
                    "year_labels": sorted({row.get("Year") for row in matched if row.get("Year")}),
                    "year_2025_rows": sum(row.get("Year") == "2025" for row in matched),
                    "year_2025_rows_with_estimate_marker_in_notes": sum(row.get("Year") == "2025" and "estim" in row.get("Notes", "").casefold() for row in matched),
                    "units_as_published": dict(Counter(row.get("Unit", "") for row in matched)),
                    "value_kinds_as_published": {"numeric": len(matched)},
                }
            return {
                "status": "PASS",
                "row_count": len(rows),
                "column_count": len(rows[0]) if rows else 0,
                "selected_material_row_count": len(selected),
                "selected_material_rows": selected,
                "selected_materials": details,
                "resolved_columns": {
                    "chapter": "MCS chapter", "section": "Section", "commodity": "Commodity",
                    "country": "Country", "unit": "Unit", "year": "Year",
                },
                "missing_required_dimension_counts": {},
                "all_rows_missing_dimension_counts": {},
                "duplicate_candidate_row_keys": 0,
            }

        return types.SimpleNamespace(
            SCRIPT_VERSION="1.0.1",
            decode_csv_bytes=decode_csv_bytes,
            analyse_csv_text=analyse_csv_text,
        )

    @staticmethod
    def write_csv(path: Path, fieldnames: list[str], rows: list[dict]):
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def _make_gdacs(self):
        fields = [
            "page", "feature_index", "event_id", "event_type", "alert_level",
            "country", "event_name", "fromdate", "todate", "datemodified",
            "fromdate_timezone_status", "geometry_type", "coordinate_count",
            "coordinates_valid", "pilot_bbox_coordinate_match",
            "min_distance_to_chennai_port_km", "min_distance_to_kamarajar_port_km",
            "nearest_port", "nearest_port_distance_km", "audit_flags",
        ]
        rows = [
            {
                "page": "page_1_default", "feature_index": 0, "event_id": "EQ-1",
                "event_type": "EQ", "alert_level": "GREEN", "country": "Myanmar",
                "event_name": "Sample earthquake", "fromdate": "2026-12-20T00:00:00",
                "todate": "2026-12-20T00:00:00", "datemodified": "2026-12-20T01:00:00",
                "fromdate_timezone_status": "TIMEZONE_NAIVE", "geometry_type": "Point",
                "coordinate_count": 1, "coordinates_valid": "True",
                "pilot_bbox_coordinate_match": "False", "min_distance_to_chennai_port_km": "1700.0",
                "min_distance_to_kamarajar_port_km": "1692.0", "nearest_port": "Kamarajar Port",
                "nearest_port_distance_km": "1692.0", "audit_flags": "",
            },
            {
                "page": "page_2_pagenumber_2", "feature_index": 0, "event_id": "FL-2",
                "event_type": "FL", "alert_level": "ORANGE", "country": "Bangladesh",
                "event_name": "Sample flood", "fromdate": "2026-12-21T00:00:00",
                "todate": "2026-12-21T00:00:00", "datemodified": "2026-12-21T01:00:00",
                "fromdate_timezone_status": "TIMEZONE_NAIVE", "geometry_type": "Point",
                "coordinate_count": 1, "coordinates_valid": "True",
                "pilot_bbox_coordinate_match": "False", "min_distance_to_chennai_port_km": "900.0",
                "min_distance_to_kamarajar_port_km": "910.0", "nearest_port": "Chennai Port",
                "nearest_port_distance_km": "900.0", "audit_flags": "",
            },
        ]
        self.write_csv(self.gdacs_dir / "gdacs_final_validation_events.csv", fields, rows)
        summary = {
            "run_directory": str(self.gdacs_dir),
            "network_requests_made": 0,
            "input_pages": [
                {"page": "page_1_default", "feature_count": 1},
                {"page": "page_2_pagenumber_2", "feature_count": 1},
            ],
            "record_totals": {
                "features": 2, "unique_event_ids_across_pages": 2,
                "duplicate_event_ids_within_or_across_pages": 0,
                "pages_reaching_configured_page_size": 2,
                "full_query_completeness_proven": False,
            },
            "features_within_distance_thresholds_of_either_port": {
                "25": 0, "50": 0, "100": 0, "250": 0,
            },
            "timestamp_parse_failure_counts": {},
            "required_property_missing_counts": {},
            "rights_review": {"status": "CONDITIONAL_MANUAL_REVIEW_REQUIRED"},
        }
        (self.gdacs_dir / "gdacs_final_validation_summary.json").write_text(
            json.dumps(summary), encoding="utf-8"
        )

    def _make_usgs(self):
        fields = [
            "MCS chapter", "Section", "Commodity", "Country", "Statistics",
            "Statistics_detail", "Unit", "Year", "Value", "Notes", "Other notes",
            "Is critical mineral 2025",
        ]
        rows = []
        materials = [
            ("Lithium", "Lithium"), ("Nickel", "Nickel"), ("Cobalt", "Cobalt"),
            ("Graphite", "Graphite"), ("Copper", "Copper"), ("Rare Earths", "Rare earths"),
        ]
        for chapter, commodity in materials:
            rows.append({
                "MCS chapter": chapter,
                "Section": "World Mine Production and Reserves",
                "Commodity": commodity,
                "Country": "Australia",
                "Statistics": "Mine production",
                "Statistics_detail": "World mine production",
                "Unit": "metric tons",
                "Year": "2025",
                "Value": "100",
                "Notes": "Estimated",
                "Other notes": "",
                "Is critical mineral 2025": "Yes",
            })
        text_buffer = io.StringIO()
        writer = csv.DictWriter(text_buffer, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
        csv_path = self.usgs_dir / "MCS2026_Commodities_Data.csv"
        csv_path.write_text(text_buffer.getvalue(), encoding="utf-8")
        digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
        summary = {
            "source": "USGS Mineral Commodity Summaries 2026 Data Release",
            "run_id": self.usgs_dir.name.removeprefix("run_"),
            "csv_file": {"sha256": digest, "bytes": csv_path.stat().st_size},
            "requests": [
                {"purpose": "ScienceBase search", "http_status": 200},
                {"purpose": "ScienceBase item metadata", "http_status": 200},
                {"purpose": "MCS 2026 commodity statistics CSV", "http_status": 200},
                {"purpose": "MCS 2026 XML metadata", "http_status": 502},
            ],
        }
        (self.usgs_dir / "summary.json").write_text(json.dumps(summary), encoding="utf-8")

    def _make_unlocode(self):
        archive_path = self.unlocode_dir / "unlocode-latest.zip"
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("UNLOCODE CodeListPart1.csv", "Change,Country,Location,Name\n,IN,MAA,Chennai\n")
        digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        fields = [
            "source_file", "change", "country", "location", "unlocode", "name",
            "name_without_diacritics", "subdivision", "function", "function_flags",
            "status", "source_function_column", "source_status_column", "date_yymm",
            "iata", "coordinates_raw", "latitude_decimal", "longitude_decimal",
            "coordinate_parse_error", "approx_km_to_chennai_reference",
            "approx_km_to_kamarajar_reference", "matched_target_groups", "remarks",
        ]
        rows = []
        examples = [
            ("INMAA", "Chennai (ex Madras)", "1-2345--", "AA", "1246N 08018E", "2.464", "Chennai / Madras"),
            ("INENR", "Ennore", "1-------", "AA", "", "", "Ennore / Kamarajar"),
            ("INKAT", "Kattupalli", "1-------", "AM", "1316N 08020E", "4.633", "Kattupalli"),
            ("INKTP", "Kattupalli Port", "1-------", "AM", "1315N 08021E", "5.872", "Kattupalli"),
            ("INNSA", "Jawaharlal Nehru / Nhava Sheva", "1-------", "AM", "", "", "Mumbai / JNPT / Nhava Sheva"),
            ("INNSA", "Nhava Sheva", "1-------", "#", "", "", "Mumbai / JNPT / Nhava Sheva"),
            ("INHAL", "Haldia", "1-------", "AM", "", "", "Kolkata / Haldia"),
            ("INKOC", "Kochi", "1-------", "X", "", "", "Cochin / Kochi"),
        ]
        for code, name, function, status, coords, chennai_km, group in examples:
            rows.append({
                "source_file": "UNLOCODE CodeListPart1.csv", "change": "", "country": code[:2],
                "location": code[2:], "unlocode": code, "name": name,
                "name_without_diacritics": name, "subdivision": "TN" if code in {"INMAA", "INENR", "INKAT", "INKTP"} else "",
                "function": function, "function_flags": "maritime", "status": status,
                "source_function_column": function, "source_status_column": status,
                "date_yymm": "2511", "iata": "", "coordinates_raw": coords,
                "latitude_decimal": "13.0" if coords else "", "longitude_decimal": "80.0" if coords else "",
                "coordinate_parse_error": "", "approx_km_to_chennai_reference": chennai_km,
                "approx_km_to_kamarajar_reference": "4.6" if code == "INKAT" else "",
                "matched_target_groups": group, "remarks": "",
            })
        self.write_csv(self.unlocode_dir / "india_location_matches.csv", fields, rows)
        summary = {
            "probe": "UNECE UN/LOCODE latest pre-release",
            "run_id": self.unlocode_dir.name.removeprefix("run_"),
            "outcome": "ARCHIVE_VERIFIED_AND_CODE_LISTS_PARSED",
            "publications_page": {
                "production_edition_text": "2025-1",
                "prerelease_last_updated_text": "November 5, 2026",
            },
            "archive": {
                "file_name": archive_path.name,
                "file_size_bytes": archive_path.stat().st_size,
                "zip_sha256": digest,
                "crc_test": "PASSED",
            },
            "analysis": {
                "global": {
                    "records_parsed": 116476,
                    "duplicate_country_location_keys": 139,
                    "india_duplicate_country_location_keys": [
                        {"country": "IN", "location": "NSA", "occurrences": 2}
                    ],
                },
                "india": {
                    "records_parsed": 1341,
                    "unique_country_location_keys": 1339,
                    "records_with_coordinates": 918,
                    "coordinates_parsed": 911,
                    "coordinates_unparsed_or_invalid": 7,
                    "target_name_match_records": len(rows),
                },
            },
        }
        (self.unlocode_dir / "summary.json").write_text(json.dumps(summary), encoding="utf-8")

    def test_complete_stage_c_evidence_is_reconciled_without_live_requests(self):
        summary, tables = analyzer.analyze_evidence(self.gdacs_dir, self.usgs_dir, self.unlocode_dir)
        self.assertEqual(summary["network_requests"], 0)
        self.assertEqual(summary["database_connections"], 0)
        self.assertEqual(summary["sources"]["gdacs"]["features_audited"], 2)
        self.assertEqual(summary["sources"]["gdacs"]["full_query_completeness_proven"], False)
        self.assertEqual(summary["sources"]["usgs_mcs_2026"]["parser_version"], "1.0.1")
        self.assertEqual(summary["sources"]["usgs_mcs_2026"]["selected_target_material_rows"], 6)
        self.assertEqual(len(tables["usgs_material_coverage"]), 6)
        self.assertIn("INENR", {row["unlocode"] for row in tables["unlocode_pilot_candidates"]})
        self.assertIn("INNSA", {row["unlocode"] for row in tables["unlocode_pilot_candidates"]})
        self.assertEqual(summary["sources"]["unlocode"]["india_parseable_coordinate_share"], 0.6793)

    def test_gdacs_row_count_must_match_saved_audit(self):
        path = self.gdacs_dir / "gdacs_final_validation_summary.json"
        summary = json.loads(path.read_text(encoding="utf-8"))
        summary["record_totals"]["features"] = 99
        path.write_text(json.dumps(summary), encoding="utf-8")
        with self.assertRaisesRegex(analyzer.EvidenceError, "row count"):
            analyzer.analyze_gdacs(self.gdacs_dir)

    def test_gdacs_duplicate_event_ids_are_not_accepted_as_unique_evidence(self):
        path = self.gdacs_dir / "gdacs_final_validation_events.csv"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        rows[1]["event_id"] = rows[0]["event_id"]
        self.write_csv(path, list(rows[0]), rows)
        with self.assertRaisesRegex(analyzer.EvidenceError, "duplicate event IDs"):
            analyzer.analyze_gdacs(self.gdacs_dir)

    def test_gdacs_audit_must_be_offline(self):
        path = self.gdacs_dir / "gdacs_final_validation_summary.json"
        summary = json.loads(path.read_text(encoding="utf-8"))
        summary["network_requests_made"] = 1
        path.write_text(json.dumps(summary), encoding="utf-8")
        with self.assertRaisesRegex(analyzer.EvidenceError, "offline"):
            analyzer.analyze_gdacs(self.gdacs_dir)

    def test_usgs_parser_version_must_match_reviewed_version(self):
        analyzer.import_usgs_parser = lambda: types.SimpleNamespace(SCRIPT_VERSION="1.0.2")
        with self.assertRaisesRegex(analyzer.EvidenceError, "Expected the reviewed Stage C USGS parser v1.0.1"):
            analyzer.analyze_usgs(self.usgs_dir)

    def test_usgs_csv_hash_must_match_stage_c_manifest(self):
        path = self.usgs_dir / "MCS2026_Commodities_Data.csv"
        with path.open("a", encoding="utf-8") as handle:
            handle.write("\n")
        with self.assertRaisesRegex(analyzer.EvidenceError, "SHA-256 mismatch"):
            analyzer.analyze_usgs(self.usgs_dir)

    def test_usgs_missing_csv_is_reported_not_downloaded(self):
        (self.usgs_dir / "MCS2026_Commodities_Data.csv").unlink()
        with self.assertRaisesRegex(analyzer.EvidenceError, "source CSV is missing"):
            analyzer.analyze_usgs(self.usgs_dir)

    def test_unlocode_archive_hash_must_match_stage_c_manifest(self):
        path = self.unlocode_dir / "unlocode-latest.zip"
        with path.open("ab") as handle:
            handle.write(b"tamper")
        with self.assertRaisesRegex(analyzer.EvidenceError, "SHA-256 mismatch"):
            analyzer.analyze_unlocode(self.unlocode_dir)

    def test_unlocode_bad_zip_is_rejected(self):
        path = self.unlocode_dir / "unlocode-latest.zip"
        path.write_bytes(b"not a ZIP archive")
        summary_path = self.unlocode_dir / "summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        summary["archive"]["zip_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        summary_path.write_text(json.dumps(summary), encoding="utf-8")
        with self.assertRaisesRegex(analyzer.EvidenceError, "valid ZIP"):
            analyzer.analyze_unlocode(self.unlocode_dir)

    def test_unlocode_csv_row_count_must_match_stage_c_summary(self):
        path = self.unlocode_dir / "summary.json"
        summary = json.loads(path.read_text(encoding="utf-8"))
        summary["analysis"]["india"]["target_name_match_records"] += 1
        path.write_text(json.dumps(summary), encoding="utf-8")
        with self.assertRaisesRegex(analyzer.EvidenceError, "row count"):
            analyzer.analyze_unlocode(self.unlocode_dir)

    def test_latest_run_picker_requires_the_complete_input_set(self):
        root = self.root / "runs"
        incomplete = root / "run_20261226T000000Z"
        complete = root / "run_20261225T000000Z"
        incomplete.mkdir(parents=True)
        complete.mkdir(parents=True)
        (incomplete / "summary.json").write_text("{}")
        (complete / "summary.json").write_text("{}")
        (complete / "data.csv").write_text("x\n1\n")
        selected = analyzer.latest_run(root, ("summary.json", "data.csv"))
        self.assertEqual(selected, complete)

    def test_cli_writes_all_expected_outputs_and_declares_offline_execution(self):
        output_root = self.root / "out"
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = analyzer.main([
                "--gdacs-run-dir", str(self.gdacs_dir),
                "--usgs-run-dir", str(self.usgs_dir),
                "--unlocode-run-dir", str(self.unlocode_dir),
                "--output-dir", str(output_root),
            ])
        self.assertEqual(code, 0, stdout.getvalue())
        run_dir = next(output_root.glob("run_*"))
        expected = {
            "summary.json", "source_evidence.csv", "gdacs_event_distribution.csv",
            "usgs_material_coverage.csv", "unlocode_pilot_candidates.csv",
        }
        self.assertEqual({path.name for path in run_dir.iterdir()}, expected)
        written = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(written["network_requests"], 0)
        self.assertEqual(written["database_connections"], 0)
        self.assertIn("Stage C evidence", stdout.getvalue())

    def test_plan_resolves_paths_without_touching_evidence(self):
        plan = analyzer.build_plan(self.gdacs_dir, self.usgs_dir, self.unlocode_dir)
        self.assertEqual(plan["network_requests"], 0)
        self.assertEqual(plan["database_connections"], 0)
        self.assertEqual(plan["default_inputs"]["gdacs_run_dir"], str(self.gdacs_dir))
        self.assertTrue(plan["no_network_requests_in_plan_mode"] is True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
