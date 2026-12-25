#!/usr/bin/env python3
"""Offline tests for TomTom Traffic Stats Batch inventory preflight."""
import unittest
from probe_tomtom_traffic_stats_batch import (
    MAX_REQUESTS,
    MAX_RESULTS_PER_PREFIX,
    PREFIXES,
    build_pair_candidates,
    build_plan,
    build_list_url,
    classify_blob_path,
    normalize_sas_token,
    parse_blob_listing,
    sas_expiry_status,
    validate_storage_names,
)


class TomTomBatchInventoryTests(unittest.TestCase):
    def test_plan_is_no_network_and_has_two_request_cap(self):
        plan = build_plan()
        self.assertEqual(plan["network_requests_in_plan_mode"], 0)
        self.assertEqual(plan["maximum_network_requests"], 2)
        self.assertEqual(plan["limits"]["file_downloads"], 0)
        self.assertEqual(plan["limits"]["retries"], 0)
        self.assertEqual(MAX_REQUESTS, 2)
        self.assertEqual(MAX_RESULTS_PER_PREFIX, 5000)

    def test_only_two_expected_prefixes_can_be_listed(self):
        self.assertEqual(PREFIXES, ("segmentsV6/", "all/"))
        self.assertIn("segmentsV6%2F", build_list_url("storageacct", "container", "sv=1&sig=x&sp=rl", "segmentsV6/"))
        with self.assertRaises(ValueError):
            build_list_url("storageacct", "container", "sv=1&sig=x&sp=rl", "other/")

    def test_storage_names_are_validated(self):
        validate_storage_names("storageacct", "container-01")
        with self.assertRaises(ValueError):
            validate_storage_names("StorageAcct", "container")
        with self.assertRaises(ValueError):
            validate_storage_names("storageacct", "../container")

    def test_sas_must_be_query_string_with_signature_and_list_permission(self):
        self.assertEqual(normalize_sas_token("?sv=1&sp=rl&sig=abc"), "sv=1&sp=rl&sig=abc")
        with self.assertRaises(ValueError):
            normalize_sas_token("https://example.com/container?sig=abc")
        with self.assertRaises(ValueError):
            normalize_sas_token("sv=1&sp=r&sig=abc")
        with self.assertRaises(ValueError):
            normalize_sas_token("sv=1&sp=l")

    def test_expiry_and_permissions_are_reported_without_exposing_token(self):
        result = sas_expiry_status("sv=1&sp=rl&se=2030-01-01T00%3A00%3A00Z&sig=secret")
        self.assertTrue(result["read_permission_advertised"])
        self.assertTrue(result["list_permission_advertised"])
        self.assertFalse(result["expired"])
        self.assertNotIn("sig", result)
        self.assertNotIn("secret", str(result))

    def test_classifies_road_network_path(self):
        result = classify_blob_path(
            "segmentsV6/OPEN_DSEG/2024.12.1000/46548/road-network.avro.gz"
        )
        self.assertEqual(result, {
            "kind": "road_network",
            "map_version": "2024.12.1000",
            "tile_id": "46548",
            "date": None,
        })

    def test_classifies_hourly_traffic_path_and_date(self):
        result = classify_blob_path(
            "all/OPEN_DSEG/2024.12.1000/46548/2025-09-01/traffic.avro.gz"
        )
        self.assertEqual(result, {
            "kind": "traffic_stats",
            "map_version": "2024.12.1000",
            "tile_id": "46548",
            "date": "2025-09-01",
        })

    def test_invalid_map_version_tile_or_date_is_not_classified(self):
        self.assertIsNone(classify_blob_path("segmentsV6/OPEN_DSEG/current/46548/file.avro.gz"))
        self.assertIsNone(classify_blob_path("all/OPEN_DSEG/2024.12.1000/tile-x/2025-09-01/file.avro.gz"))
        self.assertIsNone(classify_blob_path("all/OPEN_DSEG/2024.12.1000/46548/2025-99-99/file.avro.gz"))
        self.assertIsNone(classify_blob_path("all/OPEN_DSEG/2024.12.1000/46548/file.avro.gz"))

    def test_parses_azure_xml_blob_listing_and_next_marker(self):
        xml = b"""<?xml version="1.0" encoding="utf-8"?>
        <EnumerationResults>
          <Blobs>
            <Blob><Name>segmentsV6/OPEN_DSEG/2024.12.1000/46548/network.avro.gz</Name>
              <Properties><Content-Length>1234</Content-Length>
              <Last-Modified>Wed, 01 Oct 2025 10:00:00 GMT</Last-Modified>
              <Etag>abc</Etag><Content-Type>application/octet-stream</Content-Type></Properties>
            </Blob>
          </Blobs>
          <NextMarker></NextMarker>
        </EnumerationResults>"""
        result = parse_blob_listing(xml)
        self.assertEqual(len(result["blobs"]), 1)
        self.assertEqual(result["blobs"][0]["size_bytes"], 1234)
        self.assertEqual(result["blobs"][0]["etag"], "abc")
        self.assertFalse(result["has_more"])

    def test_next_marker_marks_listing_as_partial(self):
        xml = b"""<EnumerationResults><Blobs></Blobs><NextMarker>next-token</NextMarker></EnumerationResults>"""
        result = parse_blob_listing(xml)
        self.assertTrue(result["has_more"])

    def test_matches_only_same_map_version_and_tile(self):
        blobs = [
            {"name": "segmentsV6/OPEN_DSEG/2024.12.1000/46548/network.avro.gz", "size_bytes": 100},
            {"name": "all/OPEN_DSEG/2024.12.1000/46548/2025-09-01/traffic.avro.gz", "size_bytes": 200},
            {"name": "all/OPEN_DSEG/2024.12.1000/46548/2025-09-02/traffic.avro.gz", "size_bytes": 300},
            {"name": "all/OPEN_DSEG/2024.12.1000/57472/2025-09-01/other.avro.gz", "size_bytes": 400},
            {"name": "segmentsV6/OPEN_DSEG/2024.11.9000/46548/old-network.avro.gz", "size_bytes": 50},
        ]
        pairs = build_pair_candidates(blobs)
        self.assertEqual(len(pairs), 2)
        self.assertEqual(pairs[0]["map_version"], "2024.12.1000")
        self.assertEqual(pairs[0]["tile_id"], "46548")
        self.assertEqual(pairs[0]["date"], "2025-09-01")
        self.assertEqual(pairs[0]["combined_bytes"], 300)

    def test_candidate_keeps_all_network_shards_for_a_tile(self):
        blobs = [
            {"name": "segmentsV6/OPEN_DSEG/2024.12.1000/46548/part-1.avro.gz", "size_bytes": 50},
            {"name": "segmentsV6/OPEN_DSEG/2024.12.1000/46548/part-2.avro.gz", "size_bytes": 70},
            {"name": "all/OPEN_DSEG/2024.12.1000/46548/2025-09-01/part-1.avro.gz", "size_bytes": 100},
        ]
        pair = build_pair_candidates(blobs)[0]
        self.assertEqual(pair["network_file_count"], 2)
        self.assertEqual(pair["network_bytes_total"], 120)
        self.assertEqual(pair["traffic_file_count"], 1)

    def test_unmatched_tile_is_not_recommended(self):
        blobs = [
            {"name": "segmentsV6/OPEN_DSEG/2024.12.1000/46548/network.avro.gz", "size_bytes": 100},
            {"name": "all/OPEN_DSEG/2024.12.1000/57472/2025-09-01/traffic.avro.gz", "size_bytes": 200},
        ]
        self.assertEqual(build_pair_candidates(blobs), [])


if __[REDACTED]__ == "__main__":
    unittest.main(verbosity=2)
