#!/usr/bin/env python3
"""Offline unit tests for the IMD Marine Products Stage C probe. No network."""
import os
import unittest
from unittest.mock import patch

from probe_imd_marine_products import (
    MAX_REQUESTS,
    analyse_payload,
    allowed_imd_url,
    build_plan,
    endpoint_url,
    _load_extra_headers,
    _parse_datetime_value,
)


def port_warning_record(**overrides):
    record = {
        "Port Id": "P-001",
        "Port Name": "Chennai Port",
        "Issued By": "ACWC Chennai",
        "Date of Issue": "2026-12-25",
        "Warning": "No warning",
    }
    record.update(overrides)
    return record


def coastal_record(**overrides):
    record = {
        "Id": "108",
        "Date of Observation": "2026-12-25",
        "Layer": "North Tamil Nadu coast",
        "Issued by": "ACWC CHENNAI",
        "Valid From": "2026-12-25 22:00:00",
        "Validity": "12",
        "TTT Warning": "NIL",
        "Wind": "North Easterly, 10 - 15 Knots",
        "Synoptic Situation": "NIL",
        "Weather": "Isolated rain",
        "Visibility": "Good",
        "Sea Condition": "Smooth to Slight",
        "Port Signal": "NIL at all Ports",
        "Update Time": "2026-12-25 22:27:17",
    }
    record.update(overrides)
    return record


class ImdMarineProductsTests(unittest.TestCase):
    def test_plan_is_bounded_to_three_sequential_requests(self):
        plan = build_plan()
        self.assertEqual(MAX_REQUESTS, 3)
        self.assertEqual(plan["maximum_requests"], 3)
        self.assertEqual(plan["plan_mode_network_requests"], 0)
        self.assertTrue(plan["request_limits"]["sequential"])
        self.assertEqual(plan["request_limits"]["retries"], 0)
        self.assertFalse(plan["request_limits"]["pagination"])

    def test_plan_contains_exact_three_documented_marine_products(self):
        plan = build_plan()
        self.assertEqual(
            [item["name"] for item in plan["products"]],
            ["port_warning", "sea_area_bulletin", "coastal_bulletin"],
        )

    def test_endpoint_urls_use_current_v1_routes(self):
        self.assertEqual(endpoint_url("port_warning"), "https://api.imd.gov.in/api/v1/portwarning")
        self.assertEqual(endpoint_url("sea_area_bulletin"), "https://api.imd.gov.in/api/v1/seabulletin")
        self.assertEqual(endpoint_url("coastal_bulletin"), "https://api.imd.gov.in/api/v1/coastalbulletin")

    def test_only_exact_https_api_host_is_allowed(self):
        self.assertTrue(allowed_imd_url("https://api.imd.gov.in/api/v1/coastalbulletin"))
        self.assertFalse(allowed_imd_url("http://api.imd.gov.in/api/v1/coastalbulletin"))
        self.assertFalse(allowed_imd_url("https://mausam.imd.gov.in/api/coastal_bulletin_api.php"))
        self.assertFalse(allowed_imd_url("https://api.imd.gov.in.example.com/api/v1/coastalbulletin"))
        self.assertFalse(allowed_imd_url("https://example.com/api/v1/coastalbulletin"))
        self.assertFalse(allowed_imd_url("javascript:alert(1)"))

    def test_unknown_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            endpoint_url("legacy_php_endpoint")
        with self.assertRaises(ValueError):
            analyse_payload("legacy_php_endpoint", [])

    def test_valid_port_warning_records_pass_required_fields(self):
        result = analyse_payload("port_warning", [port_warning_record()])
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["record_count"], 1)
        self.assertEqual(result["required_field_missing_counts"]["Port Name"], 0)
        self.assertEqual(result["pilot_coverage_text_candidates"], ["ACWC Chennai", "Chennai Port"])

    def test_valid_coastal_bulletin_records_pass_and_identify_tamil_nadu_candidate(self):
        result = analyse_payload("coastal_bulletin", [coastal_record()])
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["record_count"], 1)
        self.assertIn("North Tamil Nadu coast", result["pilot_coverage_text_candidates"])
        self.assertIn("ACWC CHENNAI", result["pilot_coverage_text_candidates"])

    def test_sea_area_bulletin_accepts_documented_fields(self):
        record = {
            "Id": "109", "Date of Observation": "2026-12-25", "Layer": "South West Bay",
            "Issued by": "ACWC KOLKATA", "Valid From": "2026-12-25 21:00:00",
            "Validity": "12", "TTT Warning": "NIL", "Wind": "East 5-10 Knots",
            "Synoptic Situation": "Seasonal", "Weather": "Rain", "Visibility": "Good",
            "Sea Condition": "Smooth", "Update Time": "2026-12-25 20:40:07",
        }
        result = analyse_payload("sea_area_bulletin", [record])
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["required_field_missing_counts"]["Sea Condition"], 0)

    def test_empty_array_is_valid_empty_feed_not_source_failure(self):
        result = analyse_payload("port_warning", [])
        self.assertEqual(result["status"], "NO_RECORDS")
        self.assertEqual(result["record_count"], 0)
        self.assertTrue(result["warnings"])

    def test_non_array_object_root_requires_schema_review(self):
        result = analyse_payload("coastal_bulletin", {"data": [coastal_record()]})
        self.assertEqual(result["status"], "SCHEMA_REVIEW_REQUIRED")
        self.assertEqual(result["root_type"], "object")
        self.assertIn("data", result["top_level_keys"])

    def test_scalar_json_root_fails(self):
        result = analyse_payload("port_warning", "unexpected")
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(result["quality_issues"])

    def test_non_object_array_entry_is_reported(self):
        result = analyse_payload("port_warning", [port_warning_record(), "bad-row"])
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["non_object_record_count"], 1)

    def test_missing_documented_fields_are_reported(self):
        record = port_warning_record()
        del record["Warning"]
        result = analyse_payload("port_warning", [record])
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["required_field_missing_counts"]["Warning"], 1)

    def test_blank_documented_fields_are_not_silently_treated_as_missing(self):
        result = analyse_payload("port_warning", [port_warning_record(Warning=" ")])
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["required_field_missing_counts"]["Warning"], 0)
        self.assertEqual(result["required_field_blank_counts"]["Warning"], 1)
        self.assertTrue(result["warnings"])

    def test_duplicate_port_ids_are_counted(self):
        result = analyse_payload("port_warning", [
            port_warning_record(), port_warning_record(**{"Port Name": "Kamarajar Port"})
        ])
        self.assertEqual(result["duplicate_identifier_counts"]["Port Id"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_duplicate_bulletin_ids_are_counted(self):
        result = analyse_payload("coastal_bulletin", [coastal_record(), coastal_record()])
        self.assertEqual(result["duplicate_identifier_counts"]["Id"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")

    def test_timestamp_parser_does_not_assign_timezone_to_naive_values(self):
        parseable, aware = _parse_datetime_value("2026-12-25 22:27:17")
        self.assertTrue(parseable)
        self.assertFalse(aware)

    def test_timestamp_parser_recognises_explicit_utc_offset(self):
        parseable, aware = _parse_datetime_value("2026-12-25T22:27:17+05:30")
        self.assertTrue(parseable)
        self.assertTrue(aware)

    def test_unparseable_timestamp_is_not_counted_as_parseable(self):
        parseable, aware = _parse_datetime_value("not-a-date")
        self.assertFalse(parseable)
        self.assertFalse(aware)

    def test_chennai_and_kamarajar_names_remain_separate_source_values(self):
        records = [
            port_warning_record(**{"Port Name": "Chennai Port", "Port Id": "C-1"}),
            port_warning_record(**{"Port Name": "Kamarajar Port", "Port Id": "K-1"}),
        ]
        result = analyse_payload("port_warning", records)
        self.assertEqual(result["record_count"], 2)
        self.assertEqual(result["duplicate_identifier_counts"]["Port Id"], 0)
        self.assertIn("Chennai Port", result["pilot_coverage_text_candidates"])
        self.assertIn("Kamarajar Port", result["pilot_coverage_text_candidates"])

    def test_no_candidate_port_id_is_hardcoded_into_plan(self):
        plan = build_plan()
        urls = " ".join(item["url"] for item in plan["products"])
        self.assertNotIn("?id=", urls)
        self.assertIn("do not infer a port id", " ".join(plan["planned_checks"]).casefold())

    def test_response_summary_explicitly_says_raw_response_is_not_saved(self):
        result = analyse_payload("coastal_bulletin", [coastal_record()])
        self.assertFalse(result["raw_response_saved"])

    def test_extra_headers_are_optional_and_not_needed_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(_load_extra_headers(), {})

    def test_extra_headers_are_read_from_local_environment_without_logging_values(self):
        with patch.dict(os.environ, {"IMD_API_HEADERS_JSON": '{"Authorization":"Bearer local-test"}'}, clear=True):
            headers = _load_extra_headers()
        self.assertEqual(headers, {"Authorization": "Bearer local-test"})

    def test_extra_headers_must_be_valid_json_object(self):
        with patch.dict(os.environ, {"IMD_API_HEADERS_JSON": "not-json"}, clear=True):
            with self.assertRaises(ValueError):
                _load_extra_headers()

    def test_transport_controlled_headers_are_rejected(self):
        with patch.dict(os.environ, {"IMD_API_HEADERS_JSON": '{"Host":"evil.example"}'}, clear=True):
            with self.assertRaises(ValueError):
                _load_extra_headers()


if __name__ == "__main__":
    unittest.main(verbosity=2)
