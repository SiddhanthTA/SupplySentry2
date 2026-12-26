#!/usr/bin/env python3
"""Offline regression tests for D2-B road evidence analysis. No network."""
import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from analyze_d2b_road import (
    MAPPLS_STAGE_C_NOTE, as_number, min_geometry_distance_m,
    main, summarize_followup, summarize_osm, summarize_reclaim_stage_c,
)


class D2BRoadAnalyzerTests(unittest.TestCase):
    def test_number_parser_rejects_bool_nan_and_infinity(self):
        self.assertEqual(as_number("12.5"), 12.5)
        self.assertIsNone(as_number(True))
        self.assertIsNone(as_number("nan"))
        self.assertIsNone(as_number("inf"))

    def test_osm_summary_counts_unique_way_ids_and_hgv_tag_coverage(self):
        summary = {"run_id": "fixture", "pbf_scan": {"object_counts": {"way": 2}, "pilot": {"road_way_counts_by_highway_class": {"primary": 2}}}}
        rows = [
            {"osm_id": "1", "vehicle_road_candidate": "True", "hgv": "yes", "nearest_chennai_port_vertex_km": "0.5"},
            {"osm_id": "2", "vehicle_road_candidate": "True", "hgv": "", "nearest_chennai_port_vertex_km": "2.0"},
            {"osm_id": "2", "vehicle_road_candidate": "False", "hgv": "", "nearest_chennai_port_vertex_km": "2.0"},
        ]
        assets = [{"asset_tag_candidate": "True", "target_name_match": "False"}, {"asset_tag_candidate": "False", "target_name_match": "True"}]
        result, tags = summarize_osm(summary, rows, assets)
        self.assertEqual(result["road_csv_row_count"], 3)
        self.assertEqual(result["unique_osm_way_ids"], 2)
        self.assertEqual(result["duplicate_osm_way_id_count"], 1)
        self.assertEqual(result["vehicle_road_candidate_csv_rows"], 2)
        self.assertEqual(result["hgv_tag_value_counts"], {"yes": 1})
        self.assertEqual(tags["hgv"]["missing_count"], 2)
        self.assertEqual(result["asset_tag_candidate_count"], 1)

    def test_osm_distance_screen_does_not_claim_gate_connectivity(self):
        summary = {"pbf_scan": {"pilot": {}}}
        rows = [{"osm_id": "10", "nearest_chennai_port_vertex_km": "0.4"}]
        result, _ = summarize_osm(summary, rows, [])
        self.assertEqual(result["port_vertex_distance_screen"]["Chennai Port"]["ways_with_vertex_within_1km"], 1)
        self.assertTrue(any("does not prove gate access" in item for item in result["limitations"]))

    def test_reclaim_summary_separates_port_membership_and_road_metrics(self):
        summary = {
            "run_id": "reclaim-fixture", "request_count": 8,
            "technical_status": "PASS", "coverage_status": "BUS_SPEED_RECORDS_FOUND_AROUND_BOTH_PORT_REFERENCE_POINTS",
            "overall_status": "CONDITIONAL_TECHNICAL_SCREEN_PASS_RIGHTS_REVIEW_OPEN",
            "city_catalogue": {"status": "PASS"}, "city_summary": {"status": "CONDITIONAL"},
            "speed_queries": {
                "Chennai Port": {"feature_count": 250, "record_cap_reached": True, "query_completeness_known": False},
                "Kamarajar Port": {"feature_count": 13, "record_cap_reached": False, "query_completeness_known": True},
            },
            "active_alert_queries": {"Chennai Port": {"status": "CONDITIONAL", "feature_count": 0}},
        }
        speeds = [
            {"road_id": "same", "speed_kmph_now": "10", "speed_kmph_typical": "18", "free_flow_kmph": "25", "congestion": "0.6", "buses_last_hour": "4", "length_m": "900", "matched_query_ports": "Chennai Port;Kamarajar Port", "distance_to_port_reference_m": "100"},
            {"road_id": "c2", "speed_kmph_now": "20", "matched_query_ports": "Chennai Port", "distance_to_port_reference_m": "250"},
        ]
        result, metrics, alerts = summarize_reclaim_stage_c(summary, speeds)
        self.assertEqual(result["port_membership_rows"]["Chennai Port"], 2)
        self.assertEqual(result["port_membership_rows"]["Kamarajar Port"], 1)
        self.assertEqual(result["per_port"][0]["metrics"]["speed_kmph_now"]["median"], 15.0)
        self.assertEqual(result["road_ids_matching_both_port_query_circles"], 1)
        self.assertEqual(result["per_port"][0]["stage_c_record_cap_reached"], True)
        self.assertEqual(next(row for row in metrics if row["metric"] == "speed_kmph_now")["median"], 15.0)
        self.assertEqual(alerts[0]["raw_alert_content_saved"], False)

    def test_bus_speed_semantics_not_misrepresented_as_freight(self):
        summary = {"speed_queries": {"Chennai Port": {}, "Kamarajar Port": {}}}
        result, _, _ = summarize_reclaim_stage_c(summary, [])
        self.assertIn("not freight-truck", result["interpretation"])
        self.assertIn("Kamarajar reference longitude", result["geographic_caveat"])

    def test_geometry_distance_for_line_crossing_reference_point_is_near_zero(self):
        geometry = {"type": "LineString", "coordinates": [[80.29, 13.10], [80.31, 13.10]]}
        distance = min_geometry_distance_m(geometry, (80.30, 13.10))
        self.assertIsNotNone(distance)
        self.assertLess(distance, 1.0)

    def test_geometry_distance_rejects_invalid_coordinate(self):
        geometry = {"type": "LineString", "coordinates": [[200, 13.1], [80.3, 13.2]]}
        self.assertIsNone(min_geometry_distance_m(geometry, (80.3, 13.1)))

    def test_followup_summary_distinguishes_record_cap_and_bus_speed_semantics(self):
        summary = {
            "run_id_utc": "fixture", "overall_status": "BOTH_PORTS_RETRIEVED",
            "request_count": 2, "database_connections": 0,
            "raw_bus_speed_data_saved": True, "police_alert_endpoints_requested": False,
            "results": {
                "Chennai Port": {"status": "PASS", "record_limit_reached": True},
                "Kamarajar Port": {"status": "PASS", "record_limit_reached": False},
            },
        }
        feature = {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[80.29, 13.10], [80.31, 13.10]]}, "properties": {"id": "r1", "speed_kmph_now": 20, "buses_last_hour": 4}}
        result, rows = summarize_followup(summary, {"features": [feature]}, {"features": [feature]})
        self.assertEqual(result["status"], "ANALYZED")
        self.assertTrue(result["per_port"][0]["record_limit_reached"])
        self.assertEqual(result["per_port"][0]["features_with_line_within_1km"], 1)
        self.assertIn("not a known hard maximum", result["limit_semantics"])
        self.assertEqual(len(rows), 2)

    def test_mappls_stage_c_evidence_says_unavailable_feed_is_not_zero_incidents(self):
        self.assertEqual(MAPPLS_STAGE_C_NOTE["incidents"]["interpretation"], "NO_INCIDENT_FEED; not evidence of zero real-world incidents.")
        self.assertEqual(MAPPLS_STAGE_C_NOTE["flow"]["Chennai Port"]["provider_status"], "estimated")

    def test_mappls_note_preserves_terminal_evidence_provenance(self):
        self.assertIn("User-provided Stage C terminal output", MAPPLS_STAGE_C_NOTE["evidence_basis"])
        self.assertEqual(MAPPLS_STAGE_C_NOTE["requests_http_200"], "5/5")

    def test_summarizer_does_not_echo_police_alert_content_or_ids(self):
        summary = {
            "speed_queries": {"Chennai Port": {}, "Kamarajar Port": {}},
            "active_alert_queries": {"Chennai Port": {"status": "PASS", "feature_count": 1, "description": "secret"}},
        }
        result, _, alerts = summarize_reclaim_stage_c(summary, [])
        self.assertNotIn("secret", json.dumps(result))
        self.assertNotIn("description", json.dumps(alerts))

    def test_end_to_end_main_writes_outputs_without_network_or_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            osm_summary = root / "osm-summary.json"
            osm_roads = root / "roads.csv"
            osm_assets = root / "assets.csv"
            reclaim_summary = root / "reclaim-summary.json"
            reclaim_speeds = root / "speeds.csv"
            out = root / "out"
            osm_summary.write_text(json.dumps({"run_id": "osm-fixture", "pbf_scan": {"pilot": {"road_way_counts_by_highway_class": {"primary": 1}}}}), encoding="utf-8")
            reclaim_summary.write_text(json.dumps({"run_id": "reclaim-fixture", "request_count": 8, "speed_queries": {"Chennai Port": {}, "Kamarajar Port": {}}}), encoding="utf-8")
            for path, fields, rows in (
                (osm_roads, ["osm_id", "vehicle_road_candidate", "hgv", "nearest_chennai_port_vertex_km", "nearest_kamarajar_port_vertex_km"], [{"osm_id": "1", "vehicle_road_candidate": "True", "hgv": "", "nearest_chennai_port_vertex_km": "1.2", "nearest_kamarajar_port_vertex_km": "3.4"}]),
                (osm_assets, ["asset_tag_candidate", "target_name_match"], [{"asset_tag_candidate": "False", "target_name_match": "True"}]),
                (reclaim_speeds, ["road_id", "speed_kmph_now", "matched_query_ports", "distance_to_port_reference_m"], [{"road_id": "r1", "speed_kmph_now": "12", "matched_query_ports": "Chennai Port", "distance_to_port_reference_m": "300"}]),
            ):
                with path.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.DictWriter(handle, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(rows)
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                status = main([
                    "--osm-summary", str(osm_summary), "--osm-roads", str(osm_roads),
                    "--osm-assets", str(osm_assets), "--reclaim-summary", str(reclaim_summary),
                    "--reclaim-speeds", str(reclaim_speeds), "--output-dir", str(out),
                ])
            self.assertEqual(status, 0)
            written = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(written["network_requests"], 0)
            self.assertEqual(written["database_connections"], 0)
            self.assertEqual(written["sources"]["reclaim_city_expanded_followup"]["status"], "NOT_RUN_OR_INPUTS_NOT_FOUND")
            self.assertEqual(written["sources"]["mappls_world_traffic"]["overall_status"], "NO_MEASURED_TRAFFIC_IN_TESTED_PORT_AREAS")
            for filename in ("source_evidence.csv", "osm_road_classes.csv", "osm_road_tag_coverage.csv", "reclaim_bus_speed_metrics.csv", "reclaim_alert_summary.csv", "reclaim_expanded_speed_metrics.csv"):
                self.assertTrue((out / filename).is_file(), filename)


if __name__ == "__main__":
    unittest.main(verbosity=2)