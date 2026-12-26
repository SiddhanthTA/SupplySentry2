#!/usr/bin/env python3
"""Offline regression tests for the Reclaim.city Stage C probe. No network."""
import csv
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from probe_reclaim_city_traffic import (
    CITY_ID,
    MAX_ALERT_FEATURES,
    MAX_REQUESTS,
    MAX_SPEED_FEATURES,
    MIN_BUSES,
    PORTS,
    RADIUS_METRES,
    IST,
    analyse_alert_collection,
    analyse_city_catalogue,
    analyse_city_summary,
    analyse_speed_collection,
    build_active_alert_params,
    build_history_params,
    build_history_window,
    build_plan,
    build_speed_params,
    geometry_distance_metres,
    is_json_content_type,
    merge_speed_rows,
    point_to_segment_distance_metres,
    write_speed_csv,
)


def make_city_catalogue():
    return {
        "cities": [{
            "id": "chennai",
            "name": "Chennai",
            "state": "Tamil Nadu",
            "bbox": [79.95, 12.75, 80.35, 13.35],
            "alerts": True,
            "speeds": True,
            "hotspots": False,
            "cameras": False,
        }]
    }


def make_speed_feature(
    road_id="chennai:road-1",
    coordinates=None,
    buses=4,
    profile=None,
):
    if coordinates is None:
        coordinates = [[80.3000, 13.1010], [80.3010, 13.1020]]
    if profile is None:
        profile = [18.0] * 24
    return {
        "type": "Feature",
        "id": road_id,
        "geometry": {"type": "LineString", "coordinates": coordinates},
        "properties": {
            "id": road_id,
            "from_stop": "Stop A",
            "to_stop": "Stop B",
            "length_m": 950,
            "speed_kmph_now": 11.5,
            "speed_kmph_typical": 19.0,
            "free_flow_kmph": 29.0,
            "congestion": 0.60,
            "buses_last_hour": buses,
            "typical_hour": 12,
            "typical_kmph_by_hour": profile,
        },
    }


def make_speed_collection(features=None):
    now_epoch = int(datetime.now(timezone.utc).timestamp())
    return {
        "type": "FeatureCollection",
        "city": "chennai",
        "when": "now",
        "hour": 12,
        "window_days": 7,
        "now_window_min": 60,
        "count": len(features or []),
        "freshness": {"source_updated": now_epoch, "fetched": now_epoch, "ok": True},
        "features": [] if features is None else features,
    }


def make_alert_feature(alert_id="police-alert-secret", geometry=None):
    if geometry is None:
        geometry = {
            "type": "GeometryCollection",
            "geometries": [
                {"type": "Point", "coordinates": [80.3000, 13.1010]},
                {"type": "LineString", "coordinates": [[80.3000, 13.1010], [80.3010, 13.1020]]},
            ],
        }
    return {
        "type": "Feature",
        "id": alert_id,
        "geometry": geometry,
        "properties": {
            "id": alert_id,
            "type": "diversion",
            "kind": "unplanned",
            "status": "active",
            "agency": "Greater Chennai Traffic Police",
            "place": "Test Junction",
            "text": "PRIVATE TEST ALERT TEXT MUST NOT BE STORED",
            "source_url": "https://x.com/example/status/123456",
            "route_ids": ["M1"],
            "start": 1798260000,
            "end": 1798263600,
            "severity": 0.7,
        },
    }


def make_alert_collection(features=None, **extra):
    now_epoch = int(datetime.now(timezone.utc).timestamp())
    payload = {
        "type": "FeatureCollection",
        "city": "chennai",
        "count": len(features or []),
        "freshness": {"source_updated": now_epoch, "fetched": now_epoch, "ok": True},
        "features": [] if features is None else features,
    }
    payload.update(extra)
    return payload


class ReclaimCityProbeTests(unittest.TestCase):
    def test_speed_params_use_now_three_bus_filter_and_separate_port_points(self):
        chennai = build_speed_params("Chennai Port")
        kamarajar = build_speed_params("Kamarajar Port")
        self.assertEqual(chennai["when"], "now")
        self.assertEqual(chennai["min_buses"], MIN_BUSES)
        self.assertEqual(chennai["profile"], "1")
        self.assertEqual(chennai["radius"], RADIUS_METRES)
        self.assertEqual(chennai["limit"], MAX_SPEED_FEATURES)
        self.assertNotEqual(chennai["lat"], kamarajar["lat"])
        self.assertNotEqual(chennai["lon"], kamarajar["lon"])

    def test_active_alert_queries_are_separate_and_spatially_bounded(self):
        chennai = build_active_alert_params("Chennai Port")
        kamarajar = build_active_alert_params("Kamarajar Port")
        self.assertEqual(chennai["state"], "active")
        self.assertEqual(chennai["radius"], RADIUS_METRES)
        self.assertEqual(chennai["limit"], MAX_ALERT_FEATURES)
        self.assertNotEqual(chennai["lat"], kamarajar["lat"])

    def test_history_params_use_inclusive_dates_first_page_and_separate_ports(self):
        chennai = build_history_params("Chennai Port", "2026-11-27", "2026-12-26")
        kamarajar = build_history_params("Kamarajar Port", "2026-11-27", "2026-12-26")
        self.assertEqual(chennai["since"], "2026-11-27")
        self.assertEqual(chennai["until"], "2026-12-26")
        self.assertEqual(chennai["offset"], 0)
        self.assertEqual(chennai["limit"], MAX_ALERT_FEATURES)
        self.assertNotEqual(chennai["lat"], kamarajar["lat"])

    def test_history_window_is_30_inclusive_ist_calendar_dates(self):
        now = datetime(2026, 12, 26, 12, 50, tzinfo=IST)
        since, until = build_history_window(now)
        self.assertEqual(since, "2026-11-27")
        self.assertEqual(until, "2026-12-26")

    def test_plan_has_eight_request_cap_and_no_network_in_plan_mode(self):
        plan = build_plan(datetime(2026, 12, 26, 12, 0, tzinfo=IST))
        self.assertEqual(plan["api_base"], "https://api.reclaim.city/traffic/v1")
        self.assertEqual(plan["maximum_requests"], MAX_REQUESTS)
        self.assertEqual(plan["request_policy"]["maximum_requests"], 8)
        self.assertEqual(plan["plan_mode_network_requests"], 0)
        self.assertIn("bus-speed GeoJSON", plan["request_sequence"][2])
        self.assertIn("police alert history", plan["request_sequence"][4])
        self.assertFalse(plan["city_datasets_expected_from_current_docs"]["official_congestion_places"])
        self.assertFalse(plan["city_datasets_expected_from_current_docs"]["traffic_cameras"])

    def test_city_catalogue_finds_chennai_and_both_port_points_within_bbox(self):
        result = analyse_city_catalogue(make_city_catalogue())
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["city_found"])
        self.assertEqual(result["dataset_flags"]["alerts"], True)
        self.assertEqual(result["dataset_flags"]["speeds"], True)
        self.assertEqual(result["dataset_flags"]["hotspots"], False)
        self.assertEqual(result["dataset_flags"]["cameras"], False)
        self.assertTrue(any("Kamarajar Port" in warning and "bbox edge" in warning for warning in result["warnings"]))

    def test_city_catalogue_rejects_missing_city(self):
        result = analyse_city_catalogue({"cities": []})
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["city_found"])

    def test_city_catalogue_flags_invalid_bbox(self):
        payload = make_city_catalogue()
        payload["cities"][0]["bbox"] = [1, 2, 3]
        result = analyse_city_catalogue(payload)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertIsNone(result["bbox"])

    def test_json_content_type_accepts_json_media_types_and_rejects_html(self):
        self.assertTrue(is_json_content_type("application/json"))
        self.assertTrue(is_json_content_type("application/json; charset=utf-8"))
        self.assertTrue(is_json_content_type("application/geo+json"))
        self.assertFalse(is_json_content_type("text/html"))
        self.assertFalse(is_json_content_type(None))

    def test_city_summary_keeps_aggregate_fields_and_freshness_only(self):
        payload = {
            "city": "chennai",
            "active_alerts": 4,
            "city_median_kmph_now": 18.5,
            "roads_measured": 325,
            "freshness": {"source_updated": 1798269000, "fetched": 1798269010, "ok": True},
            "unrelated_records": [{"text": "not copied"}],
        }
        result = analyse_city_summary(payload)
        self.assertEqual(result["status"], "PASS")
        compact = json.dumps(result)
        self.assertIn("freshness", compact)
        self.assertNotIn("unrelated_records", compact)
        self.assertNotIn("not copied", compact)

    def test_city_summary_compacts_nested_per_source_freshness(self):
        payload = {
            "city": "chennai",
            "freshness": {
                "alerts": {"source_updated": 100, "fetched": 110, "ok": True},
                "speeds": {"source_updated": 200, "fetched": 210, "ok": False, "error": "feed timeout"},
            },
        }
        result = analyse_city_summary(payload)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["summary"]["freshness"]["speeds"]["ok"], False)

    def test_point_to_segment_distance_detects_line_crossing_reference_point(self):
        distance = point_to_segment_distance_metres((0.0, 0.0), (-100.0, 20.0), (100.0, 20.0))
        self.assertAlmostEqual(distance, 20.0, places=6)

    def test_point_to_segment_distance_handles_zero_length_segment(self):
        distance = point_to_segment_distance_metres((3.0, 4.0), (0.0, 0.0), (0.0, 0.0))
        self.assertEqual(distance, 5.0)

    def test_geometry_distance_handles_line_string(self):
        port = PORTS["Chennai Port"]
        geometry = {
            "type": "LineString",
            "coordinates": [
                [port["lon"] - 0.01, port["lat"] + 0.01],
                [port["lon"] + 0.01, port["lat"] - 0.01],
            ],
        }
        distance, coordinate_count, invalid = geometry_distance_metres(
            geometry, port["lon"], port["lat"]
        )
        self.assertIsNotNone(distance)
        self.assertLess(distance, 10.0)
        self.assertEqual(coordinate_count, 2)
        self.assertEqual(invalid, 0)

    def test_geometry_distance_handles_geometry_collection(self):
        port = PORTS["Kamarajar Port"]
        geometry = {
            "type": "GeometryCollection",
            "geometries": [
                {"type": "Point", "coordinates": [port["lon"], port["lat"]]},
                {"type": "LineString", "coordinates": [[port["lon"], port["lat"]], [port["lon"] + .001, port["lat"]]]},
            ],
        }
        distance, coordinate_count, invalid = geometry_distance_metres(
            geometry, port["lon"], port["lat"]
        )
        self.assertEqual(distance, 0.0)
        self.assertGreaterEqual(coordinate_count, 3)
        self.assertEqual(invalid, 0)

    def test_geometry_distance_rejects_invalid_positions(self):
        port = PORTS["Chennai Port"]
        distance, coordinate_count, invalid = geometry_distance_metres(
            {"type": "Point", "coordinates": [400, 13]}, port["lon"], port["lat"]
        )
        self.assertIsNone(distance)
        self.assertEqual(coordinate_count, 0)
        self.assertEqual(invalid, 1)

    def test_valid_speed_feature_collection_passes_and_preserves_metrics(self):
        result = analyse_speed_collection(
            make_speed_collection([make_speed_feature()]),
            "Chennai Port",
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["feature_count"], 1)
        self.assertEqual(result["valid_feature_count"], 1)
        row = result["features"][0]
        self.assertEqual(row["buses_last_hour"], 4)
        self.assertEqual(row["speed_kmph_now"], 11.5)
        self.assertEqual(row["speed_kmph_typical"], 19.0)
        self.assertEqual(row["typical_profile_non_null_hours"], 24)
        self.assertLess(row["distance_to_port_reference_m"], RADIUS_METRES)

    def test_empty_speed_feature_collection_is_conditional_not_a_parser_failure(self):
        result = analyse_speed_collection(make_speed_collection([]), "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["feature_count"], 0)
        self.assertTrue(any("No MTC bus-speed" in item for item in result["warnings"]))

    def test_speed_parser_rejects_wrong_city(self):
        payload = make_speed_collection([make_speed_feature()])
        payload["city"] = "mumbai"
        result = analyse_speed_collection(payload, "Chennai Port")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("Response city", result["quality_issues"][0])

    def test_speed_parser_rejects_non_linestring_geometry(self):
        feature = make_speed_feature()
        feature["geometry"] = {"type": "Point", "coordinates": [80.3, 13.1]}
        result = analyse_speed_collection(make_speed_collection([feature]), "Chennai Port")
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["invalid_geometry_count"], 1)

    def test_speed_parser_flags_duplicate_road_ids(self):
        feature = make_speed_feature()
        result = analyse_speed_collection(
            make_speed_collection([feature, feature.copy()]),
            "Chennai Port",
        )
        self.assertEqual(result["duplicate_road_id_count"], 1)
        self.assertEqual(result["status"], "FAIL")

    def test_speed_parser_checks_minimum_bus_observation_threshold(self):
        result = analyse_speed_collection(
            make_speed_collection([make_speed_feature(buses=1)]),
            "Chennai Port",
        )
        self.assertEqual(result["below_bus_threshold_count"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_speed_parser_flags_provider_refresh_failure(self):
        payload = make_speed_collection([make_speed_feature()])
        payload["freshness"]["ok"] = False
        result = analyse_speed_collection(payload, "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(any("last speed-source refresh failed" in item for item in result["warnings"]))

    def test_speed_parser_rejects_incomplete_typical_hour_profile(self):
        result = analyse_speed_collection(
            make_speed_collection([make_speed_feature(profile=[10.0] * 23)]),
            "Chennai Port",
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("24-value array" in item for item in result["quality_issues"]))

    def test_speed_parser_marks_feature_limit_as_incomplete(self):
        features = [
            make_speed_feature(road_id=f"chennai:road-{index}")
            for index in range(MAX_SPEED_FEATURES)
        ]
        result = analyse_speed_collection(make_speed_collection(features), "Chennai Port")
        self.assertTrue(result["record_cap_reached"])
        self.assertFalse(result["query_completeness_known"])
        self.assertTrue(any("completeness is unknown" in item for item in result["warnings"]))

    def test_speed_parser_flags_road_beyond_query_radius(self):
        feature = make_speed_feature(
            coordinates=[[80.40, 13.20], [80.41, 13.21]]
        )
        result = analyse_speed_collection(make_speed_collection([feature]), "Chennai Port")
        self.assertEqual(result["outside_radius_count"], 1)
        self.assertTrue(result["warnings"])

    def test_speed_merge_deduplicates_overlap_and_keeps_both_port_memberships(self):
        chennai = analyse_speed_collection(
            make_speed_collection([make_speed_feature(road_id="same-road")]),
            "Chennai Port",
        )
        kamarajar = analyse_speed_collection(
            make_speed_collection([make_speed_feature(road_id="same-road")]),
            "Kamarajar Port",
        )
        merged = merge_speed_rows({"Chennai Port": chennai, "Kamarajar Port": kamarajar})
        self.assertEqual(len(merged), 1)
        self.assertEqual(
            merged[0]["matched_query_ports"],
            ["Chennai Port", "Kamarajar Port"],
        )

    def test_alert_summary_counts_categories_but_does_not_retain_raw_alert_content(self):
        result = analyse_alert_collection(
            make_alert_collection([make_alert_feature()]),
            "Chennai Port",
            "active",
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["alert_type_counts"], {"diversion": 1})
        self.assertEqual(result["alert_kind_counts"], {"unplanned": 1})
        self.assertEqual(result["features_with_text_count"], 1)
        compact = json.dumps(result)
        self.assertNotIn("police-alert-secret", compact)
        self.assertNotIn("PRIVATE TEST ALERT TEXT", compact)
        self.assertNotIn("https://x.com/example/status/123456", compact)
        self.assertFalse(result["raw_alert_content_saved"])
        self.assertFalse(result["alert_ids_saved"])
        self.assertFalse(result["source_post_urls_saved"])

    def test_empty_active_alert_collection_is_valid_empty_result(self):
        result = analyse_alert_collection(
            make_alert_collection([]),
            "Kamarajar Port",
            "active",
        )
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["feature_count"], 0)
        self.assertFalse(result["raw_alert_content_saved"])

    def test_alert_parser_flags_provider_refresh_failure(self):
        payload = make_alert_collection([make_alert_feature()])
        payload["freshness"]["ok"] = False
        result = analyse_alert_collection(payload, "Chennai Port", "active")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(any("last active alert-source refresh failed" in item for item in result["warnings"]))

    def test_alert_history_detects_additional_pages_without_pagination(self):
        payload = make_alert_collection(
            [make_alert_feature()],
            total=150,
            limit=MAX_ALERT_FEATURES,
            offset=0,
            next_offset=MAX_ALERT_FEATURES,
        )
        result = analyse_alert_collection(payload, "Chennai Port", "history")
        self.assertTrue(result["page_incomplete"])
        self.assertTrue(result["next_offset_present"])
        self.assertTrue(any("first bounded page" in item for item in result["warnings"]))

    def test_alert_history_no_next_offset_is_complete_for_returned_page(self):
        payload = make_alert_collection(
            [make_alert_feature()],
            total=1,
            limit=MAX_ALERT_FEATURES,
            offset=0,
            next_offset=None,
        )
        result = analyse_alert_collection(payload, "Chennai Port", "history")
        self.assertFalse(result["page_incomplete"])

    def test_alert_parser_rejects_wrong_geojson_root(self):
        result = analyse_alert_collection(
            {"type": "Feature", "properties": {}},
            "Chennai Port",
            "active",
        )
        self.assertEqual(result["status"], "FAIL")

    def test_alert_parser_checks_severity_and_start_end_order(self):
        feature = make_alert_feature()
        feature["properties"]["severity"] = 1.5
        feature["properties"]["start"] = 200
        feature["properties"]["end"] = 100
        result = analyse_alert_collection(make_alert_collection([feature]), "Chennai Port", "active")
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("severity outside" in issue for issue in result["quality_issues"]))
        self.assertTrue(any("end time earlier" in issue for issue in result["quality_issues"]))

    def test_alert_parser_records_missing_geometry_without_saving_alert(self):
        feature = make_alert_feature()
        feature["geometry"] = None
        result = analyse_alert_collection(
            make_alert_collection([feature]),
            "Chennai Port",
            "active",
        )
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["features_with_text_count"], 1)
        self.assertNotIn("PRIVATE TEST ALERT", json.dumps(result))

    def test_speed_csv_writes_deduplicated_road_rows(self):
        result = analyse_speed_collection(
            make_speed_collection([make_speed_feature()]),
            "Chennai Port",
        )
        merged = merge_speed_rows({"Chennai Port": result})
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "bus_speeds.csv"
            write_speed_csv(output, merged)
            with output.open(encoding="utf-8-sig", newline="") as handle:
                row = next(csv.DictReader(handle))
        self.assertEqual(row["road_id"], "chennai:road-1")
        self.assertEqual(row["matched_query_ports"], "Chennai Port")
        self.assertEqual(row["speed_kmph_now"], "11.5")


if __name__ == "__main__":
    unittest.main(verbosity=2)
