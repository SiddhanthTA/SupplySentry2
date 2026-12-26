#!/usr/bin/env python3
"""Offline regression tests for the D2-B Reclaim.city follow-up. No network."""
import contextlib
import io
import unittest
from datetime import datetime, timezone

from probe_reclaim_city_d2b import (
    LIMIT, MAX_REQUESTS, PORTS, build_plan, build_query,
    inspect_speed_payload, main,
)


def make_feature(road_id="chennai:road-1", coordinates=None, profile=None):
    coordinates = coordinates or [[80.3000, 13.1010], [80.3010, 13.1020]]
    profile = profile if profile is not None else [18.0] * 24
    return {
        "type": "Feature", "id": road_id,
        "geometry": {"type": "LineString", "coordinates": coordinates},
        "properties": {
            "id": road_id, "from_stop": "Stop A", "to_stop": "Stop B",
            "length_m": 950, "speed_kmph_now": 11.5,
            "speed_kmph_typical": 19.0, "free_flow_kmph": 29.0,
            "congestion": 0.60, "buses_last_hour": 4,
            "typical_hour": 12, "typical_kmph_by_hour": profile,
        },
    }


def make_collection(features=None):
    return {
        "type": "FeatureCollection", "city": "chennai", "when": "now",
        "window_days": 7, "now_window_min": 60, "hour": 12,
        "count": len(features or []),
        "freshness": {"source_updated": 1798269000, "fetched": 1798269010, "ok": True},
        "features": [] if features is None else features,
    }


class ReclaimD2BProbeTests(unittest.TestCase):
    def test_plan_is_two_sequential_read_only_speed_requests(self):
        plan = build_plan()
        self.assertEqual(plan["maximum_requests"], MAX_REQUESTS)
        self.assertEqual(plan["plan_mode_network_requests"], 0)
        self.assertEqual(len(plan["requests"]), 2)
        self.assertTrue(all(item["url"].endswith("/chennai/speeds") for item in plan["requests"]))
        self.assertFalse(plan["request_policy"]["police_alert_endpoints_requested"])
        self.assertFalse(plan["request_policy"]["automatic_retries"])
        self.assertFalse(plan["request_policy"]["pagination"])
        self.assertTrue(any("Kamarajar" in note and "catalogue bbox" in note for note in plan["interpretation_guardrails"]))

    def test_plan_queries_both_port_reference_points_separately(self):
        names = [item["name"] for item in build_plan()["requests"]]
        self.assertEqual(names, ["Chennai Port expanded MTC bus-speed query", "Kamarajar Port expanded MTC bus-speed query"])
        self.assertNotEqual(build_query("Chennai Port"), build_query("Kamarajar Port"))

    def test_documented_limit_is_used_but_not_claimed_as_provider_maximum(self):
        self.assertEqual(LIMIT, 5000)
        policy = build_plan()["request_policy"]
        self.assertIn("not a provider maximum", policy["limit_semantics"])
        self.assertEqual(build_query("Chennai Port")["limit"], "5000")

    def test_query_uses_provider_recommended_minimum_bus_threshold_and_profile(self):
        query = build_query("Chennai Port")
        self.assertEqual(query["min_buses"], "3")
        self.assertEqual(query["profile"], "1")
        self.assertEqual(query["when"], "now")
        self.assertEqual(query["radius"], "5000")

    def test_unknown_port_is_rejected(self):
        with self.assertRaises(ValueError):
            build_query("Ennore Port")

    def test_valid_feature_collection_passes_and_reports_semantics(self):
        result = inspect_speed_payload(make_collection([make_feature()]), "Chennai Port")
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["feature_count"], 1)
        self.assertEqual(result["valid_linestring_feature_count"], 1)
        self.assertEqual(result["hourly_profiles_with_24_values"], 1)
        self.assertIn("not freight-truck", result["interpretation"])

    def test_non_object_root_fails(self):
        result = inspect_speed_payload([make_feature()], "Chennai Port")
        self.assertEqual(result["status"], "FAIL")

    def test_wrong_geojson_root_is_conditional(self):
        payload = make_collection([make_feature()])
        payload["type"] = "Feature"
        result = inspect_speed_payload(payload, "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(any("FeatureCollection" in issue for issue in result["issues"]))

    def test_wrong_city_is_conditional(self):
        payload = make_collection([make_feature()])
        payload["city"] = "mumbai"
        result = inspect_speed_payload(payload, "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_missing_features_array_fails(self):
        payload = make_collection([make_feature()])
        del payload["features"]
        result = inspect_speed_payload(payload, "Chennai Port")
        self.assertEqual(result["status"], "FAIL")

    def test_empty_feature_collection_is_conditional_not_proof_of_coverage(self):
        result = inspect_speed_payload(make_collection([]), "Kamarajar Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["feature_count"], 0)
        self.assertTrue(any("coverage" in issue for issue in result["issues"]))

    def test_duplicate_road_ids_are_flagged(self):
        result = inspect_speed_payload(make_collection([make_feature(), make_feature()]), "Chennai Port")
        self.assertEqual(result["duplicate_road_id_count"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_invalid_linestring_coordinates_are_flagged(self):
        feature = make_feature(coordinates=[[200, 13.1], [80.3, 13.2]])
        result = inspect_speed_payload(make_collection([feature]), "Chennai Port")
        self.assertEqual(result["valid_linestring_feature_count"], 0)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_invalid_nonempty_numeric_values_are_flagged(self):
        feature = make_feature()
        feature["properties"]["speed_kmph_now"] = "slow"
        result = inspect_speed_payload(make_collection([feature]), "Chennai Port")
        self.assertEqual(result["invalid_numeric_property_counts"]["speed_kmph_now"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_hourly_profile_must_contain_24_values(self):
        result = inspect_speed_payload(make_collection([make_feature(profile=[10.0] * 23)]), "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["hourly_profiles_with_24_values"], 0)

    def test_missing_road_id_is_flagged_even_if_feature_has_an_id(self):
        feature = make_feature()
        feature["properties"].pop("id")
        result = inspect_speed_payload(make_collection([feature]), "Chennai Port")
        self.assertTrue(any("lack a provider road ID property" in issue for issue in result["issues"]))

    def test_record_cap_marker_is_explicit(self):
        features = [make_feature(road_id=f"road-{index}") for index in range(LIMIT)]
        result = inspect_speed_payload(make_collection(features), "Chennai Port")
        self.assertTrue(result["record_limit_reached"])

    def test_plan_mode_has_no_network_request(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main(["--show-plan"])
        self.assertEqual(status, 0)
        self.assertIn("No network requests made", output.getvalue())

    def test_live_mode_without_explicit_confirmation_is_blocked(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main(["--run-live"])
        self.assertEqual(status, 2)
        self.assertIn("BLOCKED_TERMS_NOT_CONFIRMED", output.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)