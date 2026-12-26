"""Offline regression tests for the bounded D2-C AviationWeather probe."""
from __future__ import annotations

import contextlib
import io
import json
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

import probe_aviationweather_d2c as probe


class FakeResponse:
    def __init__(self, status=200, body=b"[]", headers=None):
        self.status = status
        self._body = body
        self.headers = headers or {"Content-Type": "application/json"}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self._body[:size]


class ProbeTests(unittest.TestCase):
    def test_plan_has_two_products_for_six_distinct_airports(self):
        specs = probe.build_request_specs()
        self.assertEqual(len(specs), 12)
        self.assertEqual({item["product"] for item in specs}, {"METAR", "TAF"})
        self.assertEqual({item["station"]["icao"] for item in specs}, {"VOMM", "VABB", "VOVZ", "VOVI", "VECC", "VOCI"})
        self.assertEqual(len({(item["station"]["icao"], item["product"]) for item in specs}), 12)

    def test_urls_use_documented_production_api_site_routes(self):
        specs = probe.build_request_specs()
        self.assertTrue(all(item["url"].startswith("https://aviationweather.gov/api/site/") for item in specs))
        self.assertTrue(all("/api/data/" not in item["url"] for item in specs))
        self.assertTrue(all("format=json" in item["url"] and "ids=" in item["url"] for item in specs))

    def test_vovz_and_vovi_are_not_merged(self):
        by_code = {item["icao"]: item for item in probe.STATIONS}
        self.assertNotEqual(by_code["VOVZ"]["icao"], by_code["VOVI"]["icao"])
        self.assertEqual(by_code["VOVZ"]["role"], "separate non-scheduled facility comparator")
        self.assertEqual(by_code["VOVI"]["role"], "scheduled-commercial airport serving Visakhapatnam region")

    def test_http_204_is_a_valid_no_data_result(self):
        result = probe.request_one(probe.build_request_specs()[0], opener=lambda *a, **k: FakeResponse(204, b""))
        self.assertEqual(result["outcome"], "HTTP_204_VALID_NO_DATA")
        self.assertEqual(result["record_count"], 0)
        self.assertEqual(result["vomm_timestamp_progression"], "CURRENT_SAMPLE_NO_DATA")
        self.assertIsNone(result["error"])

    def test_http_error_204_is_also_treated_as_valid_no_data(self):
        spec = probe.build_request_specs()[0]
        def opener(request, timeout):
            raise HTTPError(request.full_url, 204, "No Content", {}, None)
        result = probe.request_one(spec, opener=opener)
        self.assertEqual(result["outcome"], "HTTP_204_VALID_NO_DATA")
        self.assertIsNone(result["error"])

    def test_metar_schema_and_freshness_are_retained_without_weather_values(self):
        payload = [{"icaoId": "VOMM", "name": "Chennai", "obsTime": 1798115400, "lat": 12.99, "lon": 80.17,
                    "temp": 27, "dewp": 23, "fltCat": "MVFR", "rawOb": "DO_NOT_COPY", "clouds": [{"cover": "FEW"}]}]
        result = probe.request_one(probe.build_request_specs()[0], opener=lambda *a, **k: FakeResponse(200, json.dumps(payload).encode()))
        self.assertEqual(result["outcome"], "JSON_AND_RECORDS_PARSED")
        self.assertEqual(result["records"][0]["icaoId"], "VOMM")
        record = result["records"][0]
        self.assertTrue(record["observation_timestamp_present"])
        self.assertIn("temp", record["weather_fields_present"])
        self.assertIn("rawOb", record["top_level_field_names"])
        self.assertNotIn("obsTime", record)
        self.assertNotIn("temp", record)
        self.assertNotIn("rawOb", record)
        self.assertNotIn("lat", record)

    def test_taf_record_keeps_issue_validity_and_segment_time_semantics(self):
        payload = [{"icaoId": "VOMM", "issueTime": "2026-12-26T10:00:00Z", "validTimeFrom": 1798365600,
                    "validTimeTo": 1798473600, "fcsts": [{"timeFrom": 1798365600, "timeTo": 1798372800, "fcstChange": "TEMPO"}]}]
        spec = next(item for item in probe.build_request_specs() if item["product"] == "TAF")
        result = probe.request_one(spec, opener=lambda *a, **k: FakeResponse(200, json.dumps(payload).encode()))
        self.assertEqual(result["outcome"], "JSON_AND_RECORDS_PARSED")
        record = result["records"][0]
        self.assertTrue(record["issue_timestamp_present"])
        self.assertTrue(record["validity_start_present"])
        self.assertTrue(record["validity_end_present"])
        self.assertEqual(record["forecast_segment_count"], 1)
        self.assertIn("timeFrom", record["forecast_segment_field_names"])
        self.assertTrue(record["forecast_segment_time_fields_present"])
        self.assertNotIn("issueTime", record)
        self.assertNotIn("validTimeFrom", record)
        self.assertNotIn("fcsts", record)

    def test_station_identifier_mismatch_is_not_silently_accepted(self):
        payload = [{"icaoId": "VABB", "name": "Mumbai"}]
        result = probe.request_one(probe.build_request_specs()[0], opener=lambda *a, **k: FakeResponse(200, json.dumps(payload).encode()))
        self.assertEqual(result["outcome"], "PARSED_STATION_ID_MISMATCH")

    def test_mixed_station_ids_are_not_accepted_as_a_match(self):
        payload = [{"icaoId": "VOMM", "name": "Chennai"}, {"icaoId": "VABB", "name": "Mumbai"}]
        result = probe.request_one(probe.build_request_specs()[0], opener=lambda *a, **k: FakeResponse(200, json.dumps(payload).encode()))
        self.assertEqual(result["outcome"], "PARSED_STATION_ID_MISMATCH")

    def test_http_200_empty_body_is_distinct_from_malformed_json(self):
        result = probe.request_one(probe.build_request_specs()[0], opener=lambda *a, **k: FakeResponse(200, b""))
        self.assertEqual(result["outcome"], "HTTP_200_EMPTY_BODY")
        self.assertEqual(result["record_count"], 0)

    def test_malformed_json_is_explicit(self):
        result = probe.request_one(probe.build_request_specs()[0], opener=lambda *a, **k: FakeResponse(200, b"not-json"))
        self.assertEqual(result["outcome"], "JSON_PARSE_FAILED")

    def test_access_or_rate_limit_response_stops_remaining_requests_without_retry(self):
        calls = []

        def opener(request, timeout):
            calls.append(request.full_url)
            raise HTTPError(request.full_url, 403, "Forbidden", {}, None)

        delays = []
        results = probe.collect(opener=opener, sleep_fn=delays.append)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0]["stop_remaining_requests"])
        self.assertEqual(results[0]["http_status"], 403)
        self.assertEqual(delays, [])

    def test_requests_are_sequential_and_paused_between_calls(self):
        calls, delays = [], []

        def opener(request, timeout):
            calls.append(request.full_url)
            return FakeResponse(204, b"")

        results = probe.collect(stations=probe.STATIONS[:2], opener=opener, sleep_fn=delays.append)
        self.assertEqual(len(results), 4)
        self.assertEqual(len(calls), 4)
        self.assertEqual(delays, [probe.REQUEST_DELAY_SECONDS] * 3)


    def test_vomm_timestamp_progression_is_qualitative_and_does_not_retain_exact_time(self):
        spec = probe.build_request_specs()[0]
        payload = [{"icaoId": "VOMM", "obsTime": 1798371000, "temp": 28, "lat": 12.99, "lon": 80.17}]
        result = probe.request_one(spec, opener=lambda *a, **k: FakeResponse(200, json.dumps(payload).encode()),
                                   previous_vomm_timestamp="2026-12-24T12:30:00Z")
        self.assertEqual(result["vomm_timestamp_progression"], "TIMESTAMP_ADVANCED")
        serialized = json.dumps(result)
        self.assertNotIn('"obsTime":', serialized)
        self.assertNotIn('"temp": 28', serialized)
        self.assertNotIn('"lat": 12.99', serialized)


    def test_vomm_timestamp_is_not_compared_when_returned_station_mismatches(self):
        spec = probe.build_request_specs()[0]
        payload = [{"icaoId": "VABB", "obsTime": 1798371000}]
        result = probe.request_one(spec, opener=lambda *a, **k: FakeResponse(200, json.dumps(payload).encode()),
                                   previous_vomm_timestamp="2026-12-24T12:30:00Z")
        self.assertEqual(result["outcome"], "PARSED_STATION_ID_MISMATCH")
        self.assertEqual(result["vomm_timestamp_progression"], "CURRENT_RESULT_NOT_COMPARABLE")

    def test_each_documented_stop_status_stops_without_retry(self):
        for status in (401, 403, 429):
            with self.subTest(status=status):
                calls = []
                def opener(request, timeout):
                    calls.append(request.full_url)
                    raise HTTPError(request.full_url, status, "Blocked", {}, None)
                delays = []
                results = probe.collect(opener=opener, sleep_fn=delays.append)
                self.assertEqual(len(calls), 1)
                self.assertEqual(len(results), 1)
                self.assertTrue(results[0]["stop_remaining_requests"])
                self.assertEqual(results[0]["http_status"], status)
                self.assertEqual(delays, [])

    def test_plan_mode_makes_no_network_calls(self):
        output = io.StringIO()
        with patch.object(probe, "urlopen") as mocked, contextlib.redirect_stdout(output):
            code = probe.main(["--show-plan"])
        self.assertEqual(code, 0)
        mocked.assert_not_called()
        plan = json.loads(output.getvalue())
        self.assertEqual(plan["requests_made"], 0)
        self.assertEqual(plan["requests_planned"], 12)

    def test_live_mode_requires_explicit_bounded_test_confirmation(self):
        output = io.StringIO()
        with patch.object(probe, "urlopen") as mocked, contextlib.redirect_stdout(output):
            code = probe.main([])
        self.assertEqual(code, 2)
        mocked.assert_not_called()
        self.assertIn("BLOCKED_EXPLICIT_TEST_CONFIRMATION_REQUIRED", output.getvalue())


if __name__ == "__main__":
    unittest.main()
