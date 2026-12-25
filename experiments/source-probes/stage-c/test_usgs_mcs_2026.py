#!/usr/bin/env python3
"""Offline regression tests for the USGS MCS 2026 Stage C probe. No network."""
import unittest

from probe_usgs_mcs_2026 import (
    TARGET_CSV_NAME,
    analyse_csv_text,
    collect_file_entries,
    decode_csv_bytes,
    parse_metadata_xml,
    select_csv_file,
    select_metadata_file,
    select_release_item,
)

HEADER = (
    "MCS chapter,Section,Commodity,Country,Statistics,Statistics_detail,"
    "Unit,Year,Value,Notes,Is critical mineral 2025,Other notes"
)

ROWS = [
    'LITHIUM,World Mine Production and Reserves,Lithium,Australia,Production,Mine production,metric tons,2025,"88,000",E,Yes,Estimated',
    "LITHIUM,World Mine Production and Reserves,Lithium,World total,Production,Mine production,metric tons,2025,120000,E,Yes,Estimated",
    "NICKEL,World Mine Production and Reserves,Nickel,Indonesia,Production,Mine production,metric tons,2025,2400000,E,Yes,Estimated",
    "COBALT,World Mine Production and Reserves,Cobalt,Congo (Kinshasa),Production,Mine production,metric tons,2025,220000,E,Yes,Estimated",
    "GRAPHITE,World Mine Production and Reserves,Graphite,China,Production,Mine production,metric tons,2024,1270000,,Yes,",
    "COPPER,World Mine Production and Reserves,Copper,Chile,Production,Mine production,thousand metric tons,2025,5.3,E,Yes,Estimated",
    "RARE EARTHS,World Mine Production and Reserves,Rare earths,China,Production,Mine production,metric tons,2025,270000,E,Yes,Estimated",
    "LITHIUM,Salient Statistics—United States,Lithium,United States,Consumption,Apparent consumption,metric tons,2025,W,Withheld,Yes,",
    "LITHIUM,World Mine Production and Reserves,Lithium,Canada,Reserves,Reserves,metric tons,2025,NA,,Yes,",
]


class UsgsMcs2026ProbeTests(unittest.TestCase):
    def search_payload(self):
        return {
            "items": [
                {"id": "wrong", "title": "Mineral Commodity Summaries 2025 Data Release"},
                {"id": "target", "title": "Mineral Commodity Summaries 2026 Data Release - Commodity Salient U.S. and World Statistics"},
            ]
        }

    def test_exact_2026_world_statistics_item_is_selected(self):
        selected = select_release_item(self.search_payload())
        self.assertEqual(selected["id"], "target")

    def test_missing_or_ambiguous_item_fails_closed(self):
        with self.assertRaises(ValueError):
            select_release_item({"items": [{"id": "x", "title": "unrelated 2026 item"}]})
        ambiguous = self.search_payload()
        ambiguous["items"].append({
            "id": "second",
            "title": "Another 2026 Commodity Salient U.S. and World Statistics item",
        })
        with self.assertRaises(ValueError):
            select_release_item(ambiguous)

    def test_sciencebase_files_and_facets_are_collected_without_downloading_unrelated_files(self):
        item = {
            "files": [{"name": TARGET_CSV_NAME, "url": "https://www.sciencebase.gov/catalog/file/get/a"}],
            "facets": [{"files": [
                {"name": "MCS2026_metadata.xml", "url": "https://www.sciencebase.gov/catalog/file/get/b"},
                {"name": TARGET_CSV_NAME, "url": "https://www.sciencebase.gov/catalog/file/get/a"},
            ]}],
        }
        files = collect_file_entries(item)
        self.assertEqual(len(files), 2)
        self.assertEqual(select_csv_file(files)["name"], TARGET_CSV_NAME)
        self.assertEqual(select_metadata_file(files)["name"], "MCS2026_metadata.xml")

    def test_missing_or_duplicate_csv_attachment_fails_closed(self):
        with self.assertRaises(ValueError):
            select_csv_file([])
        duplicate = [
            {"name": TARGET_CSV_NAME, "url": "https://www.sciencebase.gov/catalog/file/get/a"},
            {"name": TARGET_CSV_NAME, "url": "https://www.sciencebase.gov/catalog/file/get/b"},
        ]
        with self.assertRaises(ValueError):
            select_csv_file(duplicate)

    def test_csv_schema_and_six_target_material_groups_are_checked(self):
        csv_text = HEADER + "\n" + "\n".join(ROWS)
        result = analyse_csv_text(csv_text)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["row_count"], len(ROWS))
        self.assertEqual(result["selected_material_row_count"], 9)
        self.assertEqual(set(result["selected_materials"]), {
            "Lithium", "Nickel", "Cobalt", "Graphite", "Copper", "Rare earths"
        })
        for material in result["selected_materials"].values():
            self.assertGreater(material["world_production_or_reserves_section_rows"], 0)
            self.assertGreater(material["distinct_country_count_in_world_sections"], 0)

    def test_values_units_and_estimate_notes_are_preserved_not_normalized(self):
        result = analyse_csv_text(HEADER + "\n" + "\n".join(ROWS))
        lithium = result["selected_materials"]["Lithium"]
        self.assertIn("metric tons", lithium["units_as_published"])
        self.assertEqual(lithium["year_2025_rows"], 4)
        self.assertEqual(lithium["sections"]["World Mine Production and Reserves"], 3)
        self.assertEqual(lithium["sections"]["Salient Statistics—United States"], 1)
        self.assertEqual(lithium["year_2025_rows_with_estimate_marker_in_notes"], 2)
        self.assertIn("published_marker", lithium["value_kinds_as_published"])
        self.assertIn("thousand metric tons", result["selected_materials"]["Copper"]["units_as_published"])

    def test_duplicate_candidate_keys_are_reported_as_conditional_not_silently_dropped(self):
        repeated = ROWS[0]
        result = analyse_csv_text(HEADER + "\n" + "\n".join(ROWS + [repeated]))
        self.assertEqual(result["duplicate_candidate_row_keys"], 1)
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["selected_material_row_count"], 10)

    def test_missing_required_header_fails(self):
        broken_header = HEADER.replace("Statistics_detail,", "DetailMissing,")
        result = analyse_csv_text(broken_header + "\n" + "\n".join(ROWS))
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("statistics_detail", result["missing_required_columns"])

    def test_unrelated_qualitative_price_rows_do_not_fail_target_material_gate(self):
        unrelated = (
            'GEMSTONES,Salient Statistics—United States,Gemstones,United States,'
            'Price,Price,,2025,"Variable, depending on size, type, and quality",'
            'Estimated,No,'
        )
        result = analyse_csv_text(HEADER + "\n" + "\n".join(ROWS + [unrelated]))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["missing_required_dimension_counts"], {})
        self.assertEqual(result["all_rows_missing_dimension_counts"], {"unit": 1})

    def test_missing_required_unit_in_target_material_is_conditional(self):
        target_row = ROWS[0].replace(",metric tons,2025", ",,2025")
        result = analyse_csv_text(HEADER + "\n" + "\n".join([target_row] + ROWS[1:]))
        self.assertEqual(result["status"], "CONDITIONAL")
        self.assertEqual(result["missing_required_dimension_counts"], {"unit": 1})
        self.assertEqual(result["all_rows_missing_dimension_counts"], {"unit": 1})

    def test_csv_encoding_supports_utf8_bom_and_windows_1252(self):
        utf8_text, utf8_encoding = decode_csv_bytes(b"\xef\xbb\xbf" + HEADER.encode("utf-8"))
        cp_text, cp_encoding = decode_csv_bytes((HEADER + "\n" + ROWS[0].replace("Production", "Prod—uction")).encode("cp1252"))
        self.assertTrue(utf8_text.startswith("MCS chapter"))
        self.assertEqual(utf8_encoding, "utf-8-sig")
        self.assertEqual(cp_encoding, "cp1252")
        self.assertIn("—", cp_text)

    def test_xml_metadata_attributes_are_extracted(self):
        xml = (
            b"<metadata><eainfo><detailed><attr><attrlabl>Commodity</attrlabl>"
            b"<attrdef>Published mineral label</attrdef></attr></detailed></eainfo></metadata>"
        )
        result = parse_metadata_xml(xml)
        self.assertEqual(result["parse_status"], "PASS")
        self.assertEqual(result["attribute_labels"], ["Commodity"])

    def test_malformed_xml_metadata_is_reported(self):
        self.assertEqual(parse_metadata_xml(b"<metadata>")["parse_status"], "FAIL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
