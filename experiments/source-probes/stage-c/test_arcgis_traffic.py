#!/usr/bin/env python3
"""Offline tests for the ArcGIS Traffic Service probe. No network or token required."""
import unittest
from probe_arcgis_traffic import (
    BASE_URL, MAX_REQUESTS, PORT_POINTS, TARGET_LAYERS, bbox_for_port,
    build_identify_params, build_plan, inspect_identify, inspect_metadata,
)


class ArcGISTrafficProbeTests(unittest.TestCase):
    def test_plan_is_bounded_and_plan_mode_has_zero_requests(self):
        plan = build_plan()
        self.assertEqual(plan["maximum_requests"], MAX_REQUESTS)
        self.assertEqual(plan["plan_mode_network_requests"], 0)
        self.assertEqual(len(plan["requests"]), 3)

    def test_plan_uses_official_mapserver_root_and_identify_operation(self):
        plan = build_plan()
        self.assertEqual(plan["requests"][0]["url"], BASE_URL)
        self.assertTrue(all(x["url"].endswith("/identify") for x in plan["requests"][1:]))

    def test_asia_pacific_layer_ids_are_used_not_india_duplicates(self):
        self.assertEqual(TARGET_LAYERS, {
            42: "Live Traffic", 43: "Traffic",
            48: "Traffic Incidents Detailed", 63: "Road Closures Detailed",
        })
        self.assertNotIn(34, TARGET_LAYERS)
        self.assertNotIn(35, TARGET_LAYERS)

    def test_port_envelopes_are_valid_and_separate(self):
        a = bbox_for_port(*PORT_POINTS["Chennai Port"])
        b = bbox_for_port(*PORT_POINTS["Kamarajar Port"])
        self.assertNotEqual(a, b)
        for bbox in (a, b):
            values = [float(x) for x in bbox.split(",")]
            self.assertEqual(len(values), 4)
            self.assertLess(values[0], values[2])
            self.assertLess(values[1], values[3])
            self.assertGreaterEqual(values[0], -180)
            self.assertLessEqual(values[2], 180)
            self.assertGreaterEqual(values[1], -90)
            self.assertLessEqual(values[3], 90)

    def test_bbox_rejects_invalid_coordinates(self):
        with self.assertRaises(ValueError):
            bbox_for_port(100, 80)

    def test_identify_plan_uses_envelope_and_selected_layers(self):
        params = build_identify_params("80.20,13.00,80.40,13.20")
        self.assertEqual(params["geometryType"], "esriGeometryEnvelope")
        self.assertEqual(params["sr"], 4326)
        self.assertEqual(params["layers"], "all:42,43,48,63")
        self.assertEqual(params["returnGeometry"], "true")

    def test_metadata_confirms_expected_layers_and_query_capability(self):
        payload = {
            "mapName": "World Traffic",
            "currentVersion": 11.3,
            "capabilities": "Map,Query,Data",
            "layers": [{"id": i, "name": name} for i, name in TARGET_LAYERS.items()],
            "timeInfo": {"timeExtent": [1, 2]},
            "maxRecordCount": 1000,
        }
        result = inspect_metadata(payload)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["query_capability"])
        self.assertEqual(len(result["target_layers_missing_or_renamed"]), 0)

    def test_metadata_with_missing_layer_is_conditional(self):
        payload = {
            "capabilities": "Map,Query",
            "layers": [{"id": i, "name": name} for i, name in TARGET_LAYERS.items() if i != 42],
        }
        result = inspect_metadata(payload)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertIn(42, result["target_layers_missing_or_renamed"])

    def test_metadata_error_envelope_preserves_authorization_code(self):
        result = inspect_metadata({"error": {"code": 498, "message": "Invalid token"}})
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["arcgis_error_code"], 498)
        self.assertTrue(result["arcgis_error_message_present"])

    def test_identify_counts_features_by_layer_without_retaining_attribute_values(self):
        result = inspect_identify({"results": [
            {"layerId": 42, "layerName": "Live Traffic", "geometryType": "esriGeometryPolyline",
             "attributes": {"OBJECTID": 1, "Speed": 23, "FromStreet": "A"}},
            {"layerId": 48, "layerName": "Traffic Incidents Detailed", "geometryType": "esriGeometryPoint",
             "attributes": {"OBJECTID": 2, "Severity": "Major", "Description": "do not retain"}},
            {"layerId": 63, "layerName": "Road Closures Detailed", "geometryType": "esriGeometryPolygon",
             "attributes": {"OBJECTID": 3, "Reason": "Construction"}},
        ]})
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["per_layer_feature_counts"]["42"], 1)
        self.assertEqual(result["per_layer_feature_counts"]["48"], 1)
        self.assertEqual(result["per_layer_feature_counts"]["63"], 1)
        self.assertIn("Description", result["attribute_field_names"])
        self.assertNotIn("do not retain", str(result))
        self.assertNotIn('"Speed": 23', str(result))

    def test_empty_identify_is_not_construed_as_no_traffic_citywide(self):
        result = inspect_identify({"results": []})
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["empty_result_interpretation"], "NO_FEATURES_RETURNED_FOR_THIS_QUERY")

    def test_transfer_limit_is_flagged_instead_of_paginated(self):
        result = inspect_identify({"results": [{"layerId": 42}], "exceededTransferLimit": True})
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(result["exceeded_transfer_limit"])

    def test_unknown_layer_id_is_flagged(self):
        result = inspect_identify({"results": [{"layerId": 999, "attributes": {}}]})
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["unknown_layer_id_count"], 1)

    def test_arcgis_error_envelope_is_reported_without_error_text(self):
        result = inspect_identify({"error": {"code": 498, "message": "Token expired"}})
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["arcgis_error_code"], 498)
        self.assertTrue(result["arcgis_error_message_present"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
