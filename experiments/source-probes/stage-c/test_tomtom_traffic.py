#!/usr/bin/env python3
"""Offline tests for the TomTom Stage C probe. No network and no API key required."""
import unittest
from probe_tomtom_traffic import (
    MAX_REQUESTS, FLOW_POINTS, build_plan, inspect_flow, inspect_incidents,
)

class TomTomProbeTests(unittest.TestCase):
    def test_plan_is_bounded_to_three_sequential_requests(self):
        plan = build_plan()
        self.assertEqual(plan["maximum_requests"], 3)
        self.assertEqual(plan["plan_mode_network_requests"], 0)
        self.assertEqual(plan["limits"]["retries"], 0)
        self.assertFalse(plan["limits"]["pagination"])
        self.assertEqual(len(plan["requests"]), MAX_REQUESTS)

    def test_plan_separates_orbis_incidents_from_legacy_flow_segment_api(self):
        plan = build_plan()
        self.assertIn("Orbis v2", plan["requests"][0]["name"])
        self.assertTrue(all("Legacy Maps v4" in x["name"] for x in plan["requests"][1:]))

    def test_two_flow_points_are_separate_pilot_samples(self):
        self.assertEqual(len(FLOW_POINTS), 2)
        self.assertIn("Ennore_approach_candidate", FLOW_POINTS)
        self.assertIn("Kamarajar_approach_candidate", FLOW_POINTS)

    def test_valid_flow_payload_passes_and_preserves_units_fields(self):
        payload = {"flowSegmentData": {
            "frc": "FRC2", "currentSpeed": 32, "freeFlowSpeed": 55,
            "currentTravelTime": 120, "freeFlowTravelTime": 70,
            "confidence": 0.82, "roadClosure": False,
            "coordinates": {"coordinate": [{"latitude": 13.15, "longitude": 80.29}]}
        }}
        result = inspect_flow(payload)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["sample"]["currentSpeed"], 32)
        self.assertEqual(result["sample"]["confidence"], 0.82)

    def test_flow_missing_fields_is_conditional(self):
        result = inspect_flow({"flowSegmentData": {"currentSpeed": 20}})
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertIn("freeFlowSpeed", result["fields_missing"])

    def test_flow_non_object_fails(self):
        self.assertEqual(inspect_flow([])["status"], "FAIL")

    def test_flow_wrong_numeric_type_is_conditional(self):
        payload = {"flowSegmentData": {
            "currentSpeed": "fast", "freeFlowSpeed": 50,
            "currentTravelTime": 10, "freeFlowTravelTime": 8,
            "confidence": 0.5, "roadClosure": True, "coordinates": {}
        }}
        self.assertEqual(inspect_flow(payload)["status"], "CONDITIONAL")

    def test_valid_incident_array_passes(self):
        payload = {"data": {"incidents": [{
            "type": "Feature", "geometry": {"type": "Point", "coordinates": [80.3, 13.1]},
            "properties": {"iconCategory": "jam", "description": "Traffic"}
        }]}}
        result = inspect_incidents(payload)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["incident_count"], 1)
        self.assertEqual(result["category_counts"], {"jam": 1})

    def test_empty_incident_array_is_valid_observation(self):
        result = inspect_incidents({"data": {"incidents": []}})
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["incident_count"], 0)

    def test_missing_incident_array_is_conditional_not_zero(self):
        result = inspect_incidents({"data": {}})
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_incident_non_json_root_fails(self):
        self.assertEqual(inspect_incidents("bad")["status"], "FAIL")

if __name__ == "__main__":
    unittest.main(verbosity=2)
