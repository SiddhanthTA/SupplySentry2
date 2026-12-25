#!/usr/bin/env python3
"""Offline regression tests for the UN Comtrade Stage C probe. No network."""
import unittest
from probe_un_comtrade import (
    COMMODITIES, MAX_PREVIEW_ROWS, analyse_preview, build_preview_url,
    parse_release_period, require_authorized_api_use,
)


class UnComtradeProbeTests(unittest.TestCase):
    def test_latest_india_annual_goods_release_is_selected(self):
        payload={"data":[
            {"reporterCode":36,"datasetDesc":"Iran CA 2025","dateRelease":"2026-09-01"},
            {"reporterCode":699,"datasetDesc":"India CA 2024","dateRelease":"2025-11-01"},
            {"reporterCode":699,"datasetDesc":"India CA 2025","dateRelease":"2026-10-10"},
            {"reporterCode":699,"datasetDesc":"India CM 202612","dateRelease":"2026-12-10"},
        ]}
        self.assertEqual(parse_release_period(payload)["period"],"2025")

    def test_no_matching_release_does_not_guess_period(self):
        with self.assertRaises(ValueError):
            parse_release_period({"data":[{"reporterCode":36,"datasetDesc":"Iran CA 2025"}]})

    def test_preview_url_is_bounded_and_has_no_key_or_partner_filter(self):
        url=build_preview_url("2025","283691")
        for expected in ("/preview/C/A/HS?","reporterCode=699","period=2025","cmdCode=283691","flowCode=M"):
            self.assertIn(expected,url)
        self.assertNotIn("partnerCode",url)
        self.assertNotIn("subscription-key",url)

    def test_missing_values_and_units_are_preserved(self):
        payload={"count":1,"data":[{
            "reporterCode":699,"period":"2025","flowCode":"M","partnerCode":36,
            "partnerDesc":"China","classificationCode":"H6","classificationSearchCode":"HS",
            "cmdCode":"283691","cmdDesc":"Lithium carbonates","qtyUnitAbbr":"kg",
            "qty":None,"primaryValue":1000,"netWgt":0,"grossWgt":None,
            "cifvalue":1000,"fobvalue":None,"altQty":None,
        }]}
        result=analyse_preview(payload,period="2025",commodity_code="283691")
        self.assertEqual(result["technical_status"],"CONDITIONAL")
        self.assertEqual(result["quantity_unit_counts"],{"kg":1})
        self.assertEqual(result["missing_field_and_measure_counts"]["qty"],1)
        self.assertEqual(result["missing_field_and_measure_counts"]["grossWgt"],1)
        self.assertEqual(result["missing_field_and_measure_counts"]["fobvalue"],1)

    def test_duplicate_composite_rows_fail(self):
        row={"reporterCode":699,"period":"2025","flowCode":"M","partnerCode":36,
             "partnerDesc":"China","classificationCode":"H6","cmdCode":"260400",
             "cmdDesc":"Nickel ores","qtyUnitAbbr":"kg","qty":5,"primaryValue":100,"netWgt":5}
        result=analyse_preview({"count":2,"data":[row,dict(row)]},period="2025",commodity_code="260400")
        self.assertEqual(result["duplicate_composite_rows"],1)
        self.assertEqual(result["technical_status"],"FAIL")

    def test_500_row_preview_cap_is_conditional_not_complete(self):
        rows=[{"reporterCode":699,"period":"2025","flowCode":"M","partnerCode":i,
               "classificationCode":"H6","cmdCode":"260300","cmdDesc":"Copper ores"}
              for i in range(MAX_PREVIEW_ROWS)]
        result=analyse_preview({"count":MAX_PREVIEW_ROWS,"data":rows},period="2025",commodity_code="260300")
        self.assertTrue(result["possibly_truncated_at_preview_cap"])
        self.assertEqual(result["technical_status"],"CONDITIONAL")

    def test_wrong_reporter_period_flow_or_product_fails(self):
        payload={"count":1,"data":[{"reporterCode":36,"period":"2024","flowCode":"X",
                "partnerCode":0,"classificationCode":"H6","cmdCode":"TOTAL"}]}
        self.assertEqual(analyse_preview(payload,period="2025",commodity_code="260300")["technical_status"],"FAIL")

    def test_live_mode_requires_permission_attestation(self):
        with self.assertRaises(PermissionError):
            require_authorized_api_use(False)
        require_authorized_api_use(True)

    def test_rare_earth_and_battery_proxy_scope_is_not_overstated(self):
        by_code={item["code"]:item for item in COMMODITIES}
        self.assertIn("not a rare-earth magnet code",by_code["284690"]["scope_note"])
        self.assertIn("not a mineral trade measure",by_code["850760"]["scope_note"])


if __name__=="__main__":
    unittest.main(verbosity=2)
