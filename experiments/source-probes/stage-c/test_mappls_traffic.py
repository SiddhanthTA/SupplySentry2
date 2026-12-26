#!/usr/bin/env python3
"""Offline tests for the Mappls World traffic probe. No network or API key required."""
import unittest
from probe_mappls_traffic import (
    MAX_REQUESTS, PORT_POINTS, bbox_for_port, build_plan,
    find_traffic_dataset, inspect_flow, inspect_incidents,
)


class MapplsTrafficProbeTests(unittest.TestCase):
    def test_plan_is_five_requests_and_has_zero_plan_mode_network_calls(self):
        plan = build_plan()
        self.assertEqual(plan["maximum_requests"], MAX_REQUESTS)
        self.assertEqual(len(plan["requests"]), 5)
        self.assertEqual(plan["plan_mode_network_requests"], 0)

    def test_plan_separates_each_port_flow_and_incident_request(self):
        names = [item["name"] for item in build_plan()["requests"]]
        self.assertEqual(names[0], "Mappls World coverage catalogue")
        self.assertIn("Chennai Port traffic flow", names)
        self.assertIn("Kamarajar Port traffic flow", names)
        self.assertIn("Chennai Port traffic incidents", names)
        self.assertIn("Kamarajar Port traffic incidents", names)

    def test_plan_does_not_allow_output_files_or_pagination(self):
        policy = build_plan()["request_policy"]
        self.assertFalse(policy["response_files_written"])
        self.assertFalse(policy["pagination"])
        self.assertFalse(policy["automatic_retries"])

    def test_port_bboxes_are_valid_wgs84_and_separate(self):
        first = bbox_for_port(*PORT_POINTS["Chennai Port"])
        second = bbox_for_port(*PORT_POINTS["Kamarajar Port"])
        self.assertNotEqual(first, second)
        for value in (first, second):
            coords = [float(x) for x in value.split(",")]
            self.assertEqual(len(coords), 4)
            self.assertLess(coords[0], coords[2])
            self.assertLess(coords[1], coords[3])
            self.assertGreaterEqual(coords[0], -180)
            self.assertLessEqual(coords[2], 180)
            self.assertGreaterEqual(coords[1], -90)
            self.assertLessEqual(coords[3], 90)

    def test_bbox_rejects_invalid_coordinate_or_oversize_radius(self):
        with self.assertRaises(ValueError):
            bbox_for_port(91, 80)
        with self.assertRaises(ValueError):
            bbox_for_port(13, 80, 3.1)

    def test_coverage_finds_traffic_speeds_dataset(self):
        result = find_traffic_dataset({"datasets": [
            {"key": "roads.signals", "status": "unavailable"},
            {"key": "traffic.speeds", "status": "estimated", "bounds": [68, 6, 97, 37]},
        ]})
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["dataset_status"], "estimated")
        self.assertTrue(result["bounds_present"])

    def test_coverage_missing_dataset_is_conditional_not_zero(self):
        result = find_traffic_dataset({"datasets": [{"key": "roads.signals", "status": "unavailable"}]})
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_live_measured_flow_requires_explicit_measured_flag_segment_ids_and_fields(self):
        bbox = "80.20,13.00,80.40,13.20"
        payload = {
            "status": "live", "estimated": False, "updatedAt": "2026-12-26T08:00:00Z",
            "source": "traffic.speeds", "items": [
                {"mid": "road-1", "location": {"lat": 13.10, "lng": 80.30},
                 "speedKmh": 22.5, "freeFlowKmh": 42, "level": "slow",
                 "updatedAt": "2026-12-26T08:00:00Z"}
            ]
        }
        result = inspect_flow(payload, bbox)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["data_class"], "MEASURED_LIVE_CANDIDATE")
        self.assertEqual(result["within_bbox_count"], 1)

    def test_live_without_estimated_false_is_not_a_measured_pass(self):
        result = inspect_flow({"status": "live", "items": []}, "80.2,13.0,80.4,13.2")
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_estimated_flow_is_not_misclassified_as_measured(self):
        result = inspect_flow(
            {"status": "estimated", "estimated": True,
             "items": [{"location": {"lat": 13.1, "lng": 80.3}, "speedKmh": 20}]},
            "80.2,13.0,80.4,13.2",
        )
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["data_class"], "ESTIMATED_ONLY")

    def test_stale_flow_is_not_current_live_candidate(self):
        result = inspect_flow(
            {"status": "stale", "estimated": False,
             "items": [{"mid": "r1", "location": {"lat": 13.1, "lng": 80.3}, "speedKmh": 20}]},
            "80.2,13.0,80.4,13.2",
        )
        self.assertEqual(result["data_class"], "STALE_MEASURED_DATA")
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_scheduled_flow_is_kept_separate_from_measured_and_estimated(self):
        result = inspect_flow({"status": "scheduled", "items": []}, "80.2,13.0,80.4,13.2")
        self.assertEqual(result["data_class"], "SCHEDULED_DATA")

    def test_unavailable_flow_is_not_treated_as_zero_speed(self):
        result = inspect_flow({"status": "unavailable", "items": []}, "80.2,13.0,80.4,13.2")
        self.assertEqual(result["data_class"], "NO_DATA")
        self.assertEqual(result["status"], "NO_DATA")

    def test_flow_rejects_invalid_coordinates_and_missing_speed(self):
        result = inspect_flow(
            {"status": "live", "estimated": False,
             "items": [{"mid": "r", "location": {"lat": 200, "lng": 80.3}, "speedKmh": "slow"}]},
            "80.2,13.0,80.4,13.2",
        )
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(result["issues"])

    def test_flow_marks_feature_limit_as_possible_truncation(self):
        result = inspect_flow(
            {"status": "live", "estimated": False,
             "items": [{"mid": f"r{i}", "location": {"lat": 13.1, "lng": 80.3},
                        "speedKmh": 20} for i in range(200)]},
            "80.2,13.0,80.4,13.2",
        )
        self.assertTrue(result["feature_limit_reached"])

    def test_live_empty_incident_list_is_valid_no_event_observation(self):
        result = inspect_incidents({"status": "live", "items": [], "updatedAt": "2026-12-26T08:00:00Z"})
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["interpretation"], "LIVE_FEED_NO_EVENTS")

    def test_unavailable_incidents_mean_no_feed_not_no_events(self):
        result = inspect_incidents({"status": "unavailable", "reason": "no_data", "items": []})
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["interpretation"], "NO_INCIDENT_FEED")

    def test_incident_parser_counts_fields_but_does_not_retain_description(self):
        result = inspect_incidents({"status": "live", "items": [
            {"id": "secret-id", "kind": "incident", "type": "accident",
             "location": {"lat": 13.1, "lng": 80.3}, "severity": "high",
             "startedAt": "2026-12-26T07:00:00Z", "updatedAt": "2026-12-26T07:20:00Z",
             "description": "must not be present in summary"}
        ]})
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["incident_count"], 1)
        self.assertEqual(result["valid_location_count"], 1)
        self.assertNotIn("description", result)
        self.assertNotIn("secret-id", str(result))


if __name__ == "__main__":
    unittest.main(verbosity=2)
