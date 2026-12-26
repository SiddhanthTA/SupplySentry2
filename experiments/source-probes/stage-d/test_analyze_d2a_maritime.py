"""Offline tests for D2-A maritime evidence analysis."""
import csv, json, tempfile, unittest
from pathlib import Path
from analyze_d2a_maritime import compare_open_meteo, main, summarize_imf, summarize_ipa, summarize_ministry

class D2ATests(unittest.TestCase):
    def test_imf_identity_falls_back_to_actual_stage_c_sample_row_schema(self):
        data={"daily_activity_by_candidate":[{"total_daily_rows_for_port":2909,"oldest_record_date":"2019-01-01","latest_sample":{"sample_rows":[{"portid":"port235","portname":"Chennai (Madras)","country":"India","ISO3":"IND","portcalls":0},{"portid":"port235","portname":"Chennai (Madras)","country":"India","ISO3":"IND","portcalls":2}]}}]}
        result=summarize_imf(data)["candidate_summaries"][0]
        self.assertEqual(result["portid"],"port235")
        self.assertEqual(result["portname"],"Chennai (Madras)")
        self.assertEqual(result["country"],"India")
        self.assertEqual(result["iso3"],"IND")
        self.assertEqual(result["daily_rows_reported"],2909)
        self.assertEqual(result["sample_field_quality_recalculated"]["portcalls"],{"rows_expected":2,"values_seen":2,"missing":0,"zero":1,"negative":0})

    def test_imf_explicit_candidate_metadata_overrides_sample_row_fallback(self):
        data={"daily_activity_by_candidate":[{"port_candidate":{"portid":"override","portname":"Curated Port"},"latest_sample":{"sample_rows":[{"portid":"port235","portname":"Chennai (Madras)","portcalls":1}]}}]}
        result=summarize_imf(data)["candidate_summaries"][0]
        self.assertEqual(result["portid"],"override")
        self.assertEqual(result["portname"],"Curated Port")

    def test_ipa_keeps_as_on_separate_from_listing_date(self):
        data={"continuity_and_freshness":{"publication_lags_from_index_date":[{"as_on_date":"2026-12-24","calendar_days_lag":2}]},"report_results":[{"index_entry":{"as_on_date":"2026-12-24","listing_date":"2026-12-26"},"data_quality":{"title_and_embedded_dates_match":True},"pilot_ports":{"Chennai":{"at_berth":2,"at_anchorage":1},"Kamarajar":{"at_berth":3,"at_anchorage":0}}}]}
        row=summarize_ipa(data)[0]
        self.assertEqual(row["as_on_date"],"2026-12-24")
        self.assertEqual(row["listing_date"],"2026-12-26")
        self.assertEqual(row["calendar_days_lag"],2)

    def test_ministry_keeps_port_totals_and_commodity_scope_separate(self):
        data={"documents":[{"index_entry":{"month_year":"2026-11"},"inspection":{"page_count":10,"data_quality":{"port_table":{"pilot_ports":{"Chennai":{"Total":{"current_month_tonnes":12}},"Kamarajar":{"Total":{"current_month_tonnes":8}}},"parsed_detail_rows":42},"commodity_table":{"scope_note":"All major ports aggregate","parsed_commodity_rows_excluding_total":4}}}}]}
        row=summarize_ministry(data)[0]
        self.assertEqual(row["chennai_total"]["current_month_tonnes"],12)
        self.assertEqual(row["kamarajar_total"]["current_month_tonnes"],8)
        self.assertEqual(row["commodity_scope"],"All major ports aggregate")

    def test_cross_run_compares_only_common_future_times(self):
        with tempfile.TemporaryDirectory() as td:
            old,new=Path(td)/"old",Path(td)/"new"; old.mkdir(); new.mkdir()
            for folder in (old,new):
                (folder/"summary.json").write_text(json.dumps({"results":[{"location":"Chennai Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"},{"location":"Kamarajar Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"}]}))
            columns=["repeat","is_future_at_retrieval","location","valid_time","wave_height"]
            fixtures=((old,[("Chennai Port","t1","true","1"),("Chennai Port","t2","false","5"),("Kamarajar Port","t1","true","2")]),(new,[("Chennai Port","t1","true","3"),("Chennai Port","t2","true","9"),("Kamarajar Port","t1","true","2")]))
            for folder,items in fixtures:
                with (folder/"hourly_samples.csv").open("w",newline="") as handle:
                    writer=csv.DictWriter(handle,fieldnames=columns); writer.writeheader()
                    for loc,t,future,value in items: writer.writerow({"repeat":"2","is_future_at_retrieval":future,"location":loc,"valid_time":t,"wave_height":value})
            rows=compare_open_meteo(old/"summary.json",new/"summary.json")
            ch=next(x for x in rows if x["location"]=="Chennai Port" and x["variable"]=="wave_height")
            self.assertEqual(ch["comparison_status"],"READY"); self.assertEqual(ch["common_future_timestamps"],1); self.assertEqual(ch["mean_absolute_change"],2.0)

    def test_future_timestamp_must_be_future_in_both_snapshots(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=Path(td)/"a",Path(td)/"b"; a.mkdir(); b.mkdir()
            for folder in (a,b): (folder/"summary.json").write_text(json.dumps({"results":[{"location":"Chennai Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"}]}))
            for folder,flag in ((a,"false"),(b,"true")):
                with (folder/"hourly_samples.csv").open("w",newline="") as handle:
                    writer=csv.DictWriter(handle,fieldnames=["repeat","is_future_at_retrieval","location","valid_time","wave_height"]); writer.writeheader()
                    writer.writerow({"repeat":"2","is_future_at_retrieval":flag,"location":"Chennai Port","valid_time":"t1","wave_height":"1"})
            rows=compare_open_meteo(a/"summary.json",b/"summary.json")
            self.assertTrue(all(x["comparison_status"]=="NO_COMMON_FUTURE_TIMESTAMPS" for x in rows if x["location"]=="Chennai Port"))

    def test_missing_hourly_csv_is_explicit(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=Path(td)/"a.json",Path(td)/"b.json"; a.write_text("{}"); b.write_text("{}")
            self.assertTrue(all(x["comparison_status"]=="MISSING_HOURLY_CSV" for x in compare_open_meteo(a,b)))

    def test_no_common_future_timestamps_is_not_ready(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=Path(td)/"a",Path(td)/"b"; a.mkdir(); b.mkdir()
            for folder in (a,b):
                (folder/"summary.json").write_text(json.dumps({"results":[{"location":"Chennai Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"}]}))
                with (folder/"hourly_samples.csv").open("w",newline="") as handle:
                    writer=csv.DictWriter(handle,fieldnames=["repeat","is_future_at_retrieval","location","valid_time","wave_height"]); writer.writeheader()
                    writer.writerow({"repeat":"2","is_future_at_retrieval":"true","location":"Chennai Port","valid_time":folder.name,"wave_height":"1"})
            rows=compare_open_meteo(a/"summary.json",b/"summary.json")
            self.assertTrue(all(x["comparison_status"]=="NO_COMMON_FUTURE_TIMESTAMPS" for x in rows if x["location"]=="Chennai Port"))

    def test_importable_analyzer_defines_four_evidence_groups(self):
        from analyze_d2a_maritime import REQUIRED, VERSION
        self.assertEqual(set(REQUIRED),{"imf","open_meteo","ipa","ministry"})
        self.assertEqual(VERSION,"1.2.4")

    def test_complete_offline_run_accepts_heterogeneous_source_result_shapes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            stage_c = root / "data" / "source-experiments" / "stage-c"
            fixtures = {
                "imf-portwatch": [("run_20261225T102714Z", {"daily_activity_by_candidate": [], "completion": {"requests_made": 9}})],
                "ipa-vessel-position": [("run_20261225T105042Z", {"report_results": [], "continuity_and_freshness": {}})],
                "ministry-ports-monthly-cargo": [("run_20261225T115506Z", {"documents": []})],
                "open-meteo-marine": [
                    ("run_20261224T122612Z", {"results": [{"location": "Chennai Port", "repeat": 2, "http_status": 200, "parse_status": "JSON_AND_HOURLY_PARSED"}, {"location": "Kamarajar Port", "repeat": 2, "http_status": 200, "parse_status": "JSON_AND_HOURLY_PARSED"}]}),
                    ("run_20261226T104431Z", {"results": [{"location": "Chennai Port", "repeat": 2, "http_status": 200, "parse_status": "JSON_AND_HOURLY_PARSED"}, {"location": "Kamarajar Port", "repeat": 2, "http_status": 200, "parse_status": "JSON_AND_HOURLY_PARSED"}]})
                ]
            }
            for source, runs in fixtures.items():
                for run_name, summary in runs:
                    folder = stage_c / source / run_name
                    folder.mkdir(parents=True)
                    (folder / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
                    if source == "open-meteo-marine":
                        with (folder / "hourly_samples.csv").open("w", newline="", encoding="utf-8") as handle:
                            writer = csv.DictWriter(handle, fieldnames=["repeat", "is_future_at_retrieval", "location", "valid_time", "wave_height"])
                            writer.writeheader()
            previous = Path.cwd()
            try:
                import os
                os.chdir(root)
                output = root / "d2-output"
                exit_code = main(["--output-dir", str(output)])
            finally:
                os.chdir(previous)
            self.assertEqual(exit_code, 0)
            result = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(result["network_requests"], 0)
            self.assertEqual(result["missing_inputs"], [])
            self.assertEqual(result["sources"]["ipa"], [])
            self.assertEqual(result["sources"]["ministry"], [])
            self.assertEqual(result["sources"]["open_meteo"]["status"], "EXISTING_RUNS_COMPARED")
            self.assertTrue((output / "ipa_port_snapshots.csv").is_file())
            self.assertTrue((output / "ministry_port_months.csv").is_file())

if __name__ == "__main__":
    unittest.main(verbosity=2)
