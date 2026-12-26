"""Offline tests for D2-A maritime evidence analysis."""
import csv, json, tempfile, unittest
from pathlib import Path
from analyze_d2a_maritime import compare_open_meteo, summarize_imf, summarize_ipa, summarize_ministry

class D2ATests(unittest.TestCase):
    def test_imf_null_is_not_zero(self):
        data={"daily_activity_by_candidate":[{"candidate":{"portid":1,"portname":"Chennai"},"latest_sample":{"sample_rows":[{"portcalls":0},{"portcalls":None},{"portcalls":2}]}}]}
        q=summarize_imf(data)["candidate_summaries"][0]["field_quality"]["portcalls"]
        self.assertEqual(q,{"rows_expected":3,"values_seen":2,"missing":1,"zero":1,"negative":0})

    def test_ipa_keeps_as_on_separate_from_listing_date(self):
        data={"continuity_and_freshness":{"publication_lags_from_index_date":[{"as_on_date":"2026-12-24","calendar_days_lag":2}]},"report_results":[{"index_entry":{"as_on_date":"2026-12-24","listing_date":"2026-12-26"},"data_quality":{"title_and_embedded_dates_match":True},"pilot_ports":{"Chennai":{"at_berth":2,"at_anchorage":1},"Kamarajar":{"at_berth":3,"at_anchorage":0}}}]}
        row=summarize_ipa(data)[0]
        self.assertEqual(row["as_on_date"],"2026-12-24")
        self.assertEqual(row["listing_date"],"2026-12-26")
        self.assertEqual(row["calendar_days_lag"],2)

    def test_ministry_keeps_port_totals_and_commodity_scope_separate(self):
        data={"documents":[{"index_entry":{"month_year":"Nov 2026"},"inspection":{"page_count":10,"data_quality":{"port_table":{"pilot_ports":{"Chennai":{"Total":{"current_month_tonnes":12}},"Kamarajar":{"Total":{"current_month_tonnes":8}}},"parsed_detail_rows":42},"commodity_table":{"scope_note":"All major ports aggregate","parsed_commodity_rows_excluding_total":4}}}}]}
        row=summarize_ministry(data)[0]
        self.assertEqual(row["chennai_total"]["current_month_tonnes"],12)
        self.assertEqual(row["kamarajar_total"]["current_month_tonnes"],8)
        self.assertEqual(row["commodity_scope"],"All major ports aggregate")

    def test_cross_run_compares_only_common_future_times_per_port(self):
        with tempfile.TemporaryDirectory() as td:
            old,new=Path(td)/"old",Path(td)/"new"
            old.mkdir(); new.mkdir()
            for folder in (old,new):
                (folder/"summary.json").write_text(json.dumps({"results":[{"location":"Chennai Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"},{"location":"Kamarajar Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"}]}))
            headers=["repeat","is_future_at_retrieval","location","valid_time","wave_height"]
            samples=((old,[("Chennai Port","t1","true","1"),("Chennai Port","t2","false","5"),("Kamarajar Port","t1","true","2")]),
                     (new,[("Chennai Port","t1","true","3"),("Chennai Port","t2","true","9"),("Kamarajar Port","t1","true","2")]))
            for folder,items in samples:
                with (folder/"hourly_samples.csv").open("w",newline="") as handle:
                    writer=csv.DictWriter(handle,fieldnames=headers); writer.writeheader()
                    for loc,t,future,value in items:
                        writer.writerow({"repeat":"2","is_future_at_retrieval":future,"location":loc,"valid_time":t,"wave_height":value})
            rows=compare_open_meteo(old/"summary.json",new/"summary.json")
            ch=next(x for x in rows if x["location"]=="Chennai Port" and x["variable"]=="wave_height")
            self.assertEqual(ch["comparison_status"],"READY")
            self.assertEqual(ch["common_future_timestamps"],1)
            self.assertEqual(ch["mean_absolute_change"],2.0)
            self.assertTrue(all(x["location"]!="Kamarajar Port" or x["common_future_timestamps"]==1 for x in rows))

    def test_cross_run_excludes_values_not_future_at_both_retrievals(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=Path(td)/"a",Path(td)/"b"; a.mkdir(); b.mkdir()
            for folder in (a,b):
                (folder/"summary.json").write_text(json.dumps({"results":[{"location":"Chennai Port","repeat":2,"http_status":200,"parse_status":"JSON_AND_HOURLY_PARSED"}]}))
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
            for folder in (a,b):
                with (folder/"hourly_samples.csv").open("w",newline="") as handle:
                    writer=csv.DictWriter(handle,fieldnames=["repeat","is_future_at_retrieval","location","valid_time","wave_height"]); writer.writeheader()
                    writer.writerow({"repeat":"2","is_future_at_retrieval":"true","location":"Chennai Port","valid_time":folder.name,"wave_height":"1"})
            rows=compare_open_meteo(a/"summary.json",b/"summary.json")
            self.assertTrue(all(x["comparison_status"]=="NO_COMMON_FUTURE_TIMESTAMPS" for x in rows if x["location"]=="Chennai Port"))

    def test_importable_offline_analyzer_has_four_expected_source_groups(self):
        from analyze_d2a_maritime import REQUIRED, VERSION
        self.assertEqual(set(REQUIRED),{"imf","open_meteo","ipa","ministry"})
        self.assertEqual(VERSION,"1.2.0")

if __name__ == "__main__":
    unittest.main(verbosity=2)
