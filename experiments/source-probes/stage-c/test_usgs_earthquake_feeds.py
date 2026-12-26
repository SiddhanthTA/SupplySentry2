#!/usr/bin/env python3
"""Offline tests for the USGS Earthquake / GDACS Stage C probe. No network."""
import csv
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from probe_usgs_earthquake_feeds import (
    GDACS_PAGE_FILES,
    MAX_DETAIL_EVENTS,
    MAX_RECORDS_PER_QUERY,
    PORTS,
    RADIUS_KM,
    WINDOW_END,
    WINDOW_START,
    allowed_usgs_url,
    analyse_event_detail,
    analyse_gdacs_saved_sample,
    analyse_geojson,
    build_plan,
    build_query_url,
    haversine_km,
    is_json_content_type,
    merge_port_events,
    select_detail_events,
    write_events_csv,
)


def epoch_ms(value: str) -> int:
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp() * 1000)


START_MS = epoch_ms(WINDOW_START)
END_MS = epoch_ms(WINDOW_END)


def make_feature(
    event_id="us7000abcd",
    lon=80.30,
    lat=13.10,
    event_time=epoch_ms("2026-12-15T10:00:00"),
    updated=epoch_ms("2026-12-15T10:05:00"),
    detail_url="https://earthquake.usgs.gov/earthquakes/feed/v1.0/detail/us7000abcd.geojson",
):
    return {
        "type": "Feature",
        "id": event_id,
        "properties": {
            "mag": 4.3,
            "place": "Test event location",
            "time": event_time,
            "updated": updated,
            "status": "reviewed",
            "net": "us",
            "code": event_id,
            "ids": f",{event_id},",
            "magType": "mb",
            "alert": None,
            "sig": 280,
            "tsunami": 0,
            "type": "earthquake",
            "detail": detail_url,
            "url": "https://earthquake.usgs.gov/earthquakes/eventpage/us7000abcd",
            "types": ",origin,phase-data,",
        },
        "geometry": {"type": "Point", "coordinates": [lon, lat, 10.0]},
    }


def make_collection(features=None):
    features = [make_feature()] if features is None else features
    return {
        "type": "FeatureCollection",
        "metadata": {
            "generated": epoch_ms("2026-12-25T12:00:00"),
            "count": len(features),
            "title": "Test earthquake query",
            "status": 200,
        },
        "features": features,
    }


class UsgsEarthquakeProbeTests(unittest.TestCase):
    def test_builds_distinct_fixed_window_port_circle_queries(self):
        chennai = parse_qs(urlparse(build_query_url("Chennai Port")).query)
        kamarajar = parse_qs(urlparse(build_query_url("Kamarajar Port")).query)
        self.assertEqual(chennai["starttime"], [WINDOW_START])
        self.assertEqual(chennai["endtime"], [WINDOW_END])
        self.assertEqual(chennai["eventtype"], ["earthquake"])
        self.assertEqual(chennai["maxradiuskm"], [str(RADIUS_KM)])
        self.assertEqual(chennai["latitude"], [f"{PORTS['Chennai Port'][0]:.7f}"])
        self.assertEqual(kamarajar["latitude"], [f"{PORTS['Kamarajar Port'][0]:.7f}"])
        self.assertNotEqual(chennai["latitude"], kamarajar["latitude"])
        self.assertEqual(chennai["format"], ["geojson"])
        self.assertEqual(chennai["limit"], ["1000"])
        self.assertNotIn("minmagnitude", chennai)

    def test_haversine_distance_is_zero_for_same_point_and_positive_between_ports(self):
        lat, lon = PORTS["Chennai Port"]
        self.assertAlmostEqual(haversine_km(lat, lon, lat, lon), 0.0, places=6)
        other_lat, other_lon = PORTS["Kamarajar Port"]
        distance = haversine_km(lat, lon, other_lat, other_lon)
        self.assertGreater(distance, 10.0)
        self.assertLess(distance, 30.0)

    def test_valid_feature_collection_is_parsed_with_units_and_times_preserved(self):
        result = analyse_geojson(make_collection(), "Chennai Port")
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["feature_count"], 1)
        self.assertEqual(result["valid_event_count"], 1)
        event = result["events"][0]
        self.assertEqual(event["id"], "us7000abcd")
        self.assertEqual(event["mag"], 4.3)
        self.assertEqual(event["magType"], "mb")
        self.assertEqual(event["depth_km"], 10.0)
        self.assertTrue(event["time"].endswith("Z"))
        self.assertTrue(event["updated"].endswith("Z"))
        self.assertEqual(event["event_type"], "earthquake")

    def test_http_204_is_a_valid_no_data_result(self):
        result = analyse_geojson(None, "Chennai Port", http_status=204)
        self.assertEqual(result["status"], "NO_DATA_204")
        self.assertEqual(result["feature_count"], 0)
        self.assertEqual(result["events"], [])
        self.assertEqual(result["quality_issues"], [])
        self.assertTrue(result["query_completeness_known"])

    def test_json_content_type_accepts_json_and_rejects_html(self):
        self.assertTrue(is_json_content_type("application/json"))
        self.assertTrue(is_json_content_type("application/json; charset=utf-8"))
        self.assertTrue(is_json_content_type("application/geo+json"))
        self.assertFalse(is_json_content_type("text/html"))
        self.assertFalse(is_json_content_type(None))

    def test_record_cap_marks_query_completeness_unknown(self):
        features = [
            make_feature(event_id=f"us7000{i:04d}")
            for i in range(MAX_RECORDS_PER_QUERY)
        ]
        result = analyse_geojson(make_collection(features), "Chennai Port")
        self.assertEqual(result["feature_count"], MAX_RECORDS_PER_QUERY)
        self.assertTrue(result["record_cap_reached"])
        self.assertFalse(result["query_completeness_known"])
        self.assertTrue(any("completeness is unknown" in warning for warning in result["warnings"]))

    def test_non_feature_collection_root_fails_closed(self):
        result = analyse_geojson({"type": "Feature", "geometry": None}, "Chennai Port")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("FeatureCollection", result["quality_issues"][0])

    def test_missing_features_array_fails_closed(self):
        result = analyse_geojson({"type": "FeatureCollection", "metadata": {}}, "Chennai Port")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("features array", result["quality_issues"][0])

    def test_invalid_geometry_or_coordinate_range_is_reported(self):
        feature = make_feature()
        feature["geometry"] = {"type": "LineString", "coordinates": []}
        result = analyse_geojson(make_collection([feature]), "Chennai Port")
        self.assertEqual(result["invalid_feature_count"], 1)
        self.assertTrue(result["quality_issues"])

        feature = make_feature(lon=220.0)
        result = analyse_geojson(make_collection([feature]), "Chennai Port")
        self.assertEqual(result["invalid_feature_count"], 1)
        self.assertTrue(any("WGS84" in issue for issue in result["quality_issues"]))

    def test_duplicate_ids_within_one_query_are_not_silently_dropped(self):
        feature = make_feature()
        result = analyse_geojson(make_collection([feature, feature.copy()]), "Chennai Port")
        self.assertEqual(result["duplicate_id_count"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(any("duplicate feature id" in issue for issue in result["quality_issues"]))

    def test_event_outside_fixed_time_window_is_flagged(self):
        feature = make_feature(event_time=START_MS - 1000)
        result = analyse_geojson(make_collection([feature]), "Chennai Port")
        self.assertEqual(result["events_outside_window"], 1)
        self.assertTrue(any("outside the requested UTC window" in issue for issue in result["quality_issues"]))

    def test_metadata_count_mismatch_is_conditional(self):
        payload = make_collection([make_feature()])
        payload["metadata"]["count"] = 7
        result = analyse_geojson(payload, "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(any("metadata count" in issue for issue in result["quality_issues"]))

    def test_event_type_must_be_earthquake(self):
        feature = make_feature()
        feature["properties"]["type"] = "quarry blast"
        result = analyse_geojson(make_collection([feature]), "Chennai Port")
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertTrue(any("unexpected event type" in issue for issue in result["quality_issues"]))

    def test_overlapping_port_queries_are_deduplicated_but_membership_is_preserved(self):
        event_a = make_feature()
        event_b = make_feature(event_id="us7000efgh")
        merged = {}
        merge_port_events(merged, [event_a], "Chennai Port")
        merge_port_events(merged, [event_a.copy(), event_b], "Kamarajar Port")
        self.assertEqual(set(merged), {"us7000abcd", "us7000efgh"})
        self.assertEqual(merged["us7000abcd"]["matched_query_ports"], ["Chennai Port", "Kamarajar Port"])
        self.assertEqual(merged["us7000efgh"]["matched_query_ports"], ["Kamarajar Port"])

    def test_detail_document_must_match_requested_event_and_reports_products(self):
        detail = {
            "type": "Feature",
            "id": "us7000abcd",
            "properties": {
                "products": {
                    "shakemap": [{"status": "UPDATE"}],
                    "dyfi": [{"status": "UPDATE"}, {"status": "DELETE"}],
                }
            },
        }
        result = analyse_event_detail(detail, "us7000abcd")
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["product_type_counts"], {"dyfi": 2, "shakemap": 1})
        self.assertEqual(result["product_status_counts"], {"DELETE": 1, "UPDATE": 2})
        self.assertFalse(result["product_attachment_downloaded"])

        mismatch = analyse_event_detail(detail, "different-id")
        self.assertEqual(mismatch["status"], "FAIL")

    def test_selects_at_most_two_unique_events_for_detail_inspection(self):
        events = [
            {"id": f"us7000{i}", "detail_url": f"https://earthquake.usgs.gov/detail/{i}",
             "sig": i, "mag": i / 10, "updated_epoch_ms": i}
            for i in range(5)
        ]
        events.append(events[0].copy())
        selected = select_detail_events(events)
        self.assertEqual(len(selected), MAX_DETAIL_EVENTS)
        self.assertEqual(selected[0]["id"], "us70004")

    def test_gdacs_saved_sample_comparison_counts_local_events_and_exact_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            near = {
                "type": "Feature",
                "id": "gdacs-1",
                "properties": {"eventid": "us7000abcd", "eventtype": "EQ"},
                "geometry": {"type": "Point", "coordinates": [80.31, 13.11]},
            }
            far = {
                "type": "Feature",
                "id": "gdacs-2",
                "properties": {"eventid": "gdacs-2", "eventtype": "EQ"},
                "geometry": {"type": "Point", "coordinates": [95.0, 20.0]},
            }
            (run_dir / GDACS_PAGE_FILES[0]).write_text(
                json.dumps({"type": "FeatureCollection", "features": [near]}), encoding="utf-8"
            )
            (run_dir / GDACS_PAGE_FILES[1]).write_text(
                json.dumps({"type": "FeatureCollection", "features": [far]}), encoding="utf-8"
            )
            usgs = [{
                "id": "us7000abcd", "code": "us7000abcd", "net": "us",
                "ids": ",us7000abcd,", "sig": 200,
            }]
            result = analyse_gdacs_saved_sample(run_dir, usgs)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["feature_count"], 2)
            self.assertEqual(result["earthquake_feature_count"], 2)
            self.assertEqual(result["within_250km_by_port"]["Chennai Port"], 1)
            self.assertEqual(result["exact_identifier_matches"], ["us7000abcd"])
            self.assertTrue(any("timezone-naive" in item for item in result["limitations"]))

    def test_missing_gdacs_saved_pages_are_reported_as_unavailable_not_api_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = analyse_gdacs_saved_sample(Path(tmp), [])
            self.assertEqual(result["status"], "UNAVAILABLE")
            self.assertEqual(len(result["missing_files"]), 2)

    def test_comparator_reports_no_local_usgs_records_without_overclaiming(self):
        from probe_usgs_earthquake_feeds import build_comparator_assessment
        result = build_comparator_assessment([], {"status": "PASS", "within_250km_by_port": {}})
        self.assertEqual(
            result["assessment"],
            "NO_USGS_EARTHQUAKE_RECORDS_IN_THE_TESTED_PORT_RADII_AND_WINDOW",
        )
        self.assertIn("other periods", result["interpretation"])

    def test_incomplete_usgs_queries_do_not_claim_that_no_events_were_found(self):
        from probe_usgs_earthquake_feeds import build_comparator_assessment
        result = build_comparator_assessment(
            [],
            {"status": "PASS", "within_250km_by_port": {}},
            query_results_complete=False,
        )
        self.assertEqual(result["assessment"], "USGS_QUERY_RESULTS_INCOMPLETE")
        self.assertIn("do not infer", result["interpretation"])

    def test_comparator_calls_usgs_records_incremental_only_relative_to_saved_gdacs_pages(self):
        from probe_usgs_earthquake_feeds import build_comparator_assessment
        usgs = [{
            "id": "us7000abcd",
            "distance_to_chennai_km": 30.0,
            "distance_to_kamarajar_km": 40.0,
        }]
        gdacs = {
            "status": "PASS",
            "within_250km_by_port": {"Chennai Port": 0, "Kamarajar Port": 0},
            "exact_identifier_matches": [],
        }
        result = build_comparator_assessment(usgs, gdacs)
        self.assertEqual(
            result["assessment"],
            "USGS_LOCAL_RECORDS_ADDED_RELATIVE_TO_RETRIEVED_GDACS_SAMPLE",
        )
        self.assertIn("not proof of uniqueness", result["interpretation"])

    def test_comparator_does_not_call_different_ids_proof_of_distinct_events(self):
        from probe_usgs_earthquake_feeds import build_comparator_assessment
        usgs = [{
            "id": "us7000abcd",
            "distance_to_chennai_km": 30.0,
            "distance_to_kamarajar_km": 40.0,
        }]
        gdacs = {
            "status": "PASS",
            "within_250km_by_port": {"Chennai Port": 5, "Kamarajar Port": 4},
            "exact_identifier_matches": [],
        }
        result = build_comparator_assessment(usgs, gdacs)
        self.assertEqual(
            result["assessment"],
            "NO_EXACT_ID_OVERLAP_INCREMENTAL_VALUE_UNRESOLVED",
        )
        self.assertIn("proof of distinct physical events", result["interpretation"])

    def test_event_csv_preserves_both_port_query_memberships(self):
        event = make_feature()
        parsed = analyse_geojson(make_collection([event]), "Chennai Port")["events"][0]
        merged = {}
        merge_port_events(merged, [parsed], "Chennai Port")
        merge_port_events(merged, [parsed.copy()], "Kamarajar Port")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "events.csv"
            write_events_csv(output, list(merged.values()))
            with output.open(encoding="utf-8-sig", newline="") as handle:
                row = next(csv.DictReader(handle))
        self.assertEqual(row["matched_query_ports"], "Chennai Port;Kamarajar Port")

    def test_plan_has_official_endpoint_four_request_cap_and_no_network_in_plan_mode(self):
        plan = build_plan()
        self.assertEqual(plan["api"], "https://earthquake.usgs.gov/fdsnws/event/1/query")
        self.assertEqual(plan["official_documentation"], "https://earthquake.usgs.gov/fdsnws/event/1/")
        self.assertEqual(plan["maximum_requests"], 4)
        self.assertEqual(plan["plan_mode_network_requests"], 0)
        self.assertEqual(plan["limits"]["retries"], 0)
        self.assertFalse(plan["limits"]["pagination"])

    def test_url_allowlist_rejects_non_usgs_or_non_https_urls(self):
        self.assertTrue(allowed_usgs_url("https://earthquake.usgs.gov/fdsnws/event/1/query"))
        self.assertTrue(allowed_usgs_url("https://data.usgs.gov/example"))
        self.assertFalse(allowed_usgs_url("http://earthquake.usgs.gov/fdsnws/event/1/query"))
        self.assertFalse(allowed_usgs_url("https://usgs.gov.attacker.example/path"))
        self.assertFalse(allowed_usgs_url("https://example.com/fake-usgs"))
        self.assertFalse(allowed_usgs_url("javascript:alert(1)"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
