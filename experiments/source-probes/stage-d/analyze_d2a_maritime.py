"""Offline-only D2-A analysis of retained Stage C maritime evidence."""
from __future__ import annotations
import argparse, csv, json, math
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.2.4"
BASE = Path("data/source-experiments/stage-c")
OUT = Path("data/source-experiments/stage-d/d2-a-maritime")
REQUIRED = {
    "imf": (BASE / "imf-portwatch", 1),
    "open_meteo": (BASE / "open-meteo-marine", 2),
    "ipa": (BASE / "ipa-vessel-position", 1),
    "ministry": (BASE / "ministry-ports-monthly-cargo", 1),
}
PORTS = ("Chennai Port", "Kamarajar Port")
VARS = ("wave_height", "wave_direction", "wave_period", "swell_wave_height", "swell_wave_direction", "swell_wave_period", "ocean_current_velocity", "ocean_current_direction")
UNITS = {"wave_height":"m","wave_direction":"degrees_from","wave_period":"s","swell_wave_height":"m","swell_wave_direction":"degrees_from","swell_wave_period":"s","ocean_current_velocity":"km/h_default","ocean_current_direction":"degrees_towards"}

def latest(folder: Path, count: int = 1) -> list[Path]:
    return sorted(folder.glob("run_*/summary.json"), key=lambda p: p.parent.name)[-count:]

def load(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value

def number(value):
    if value is None or isinstance(value, bool) or value == "":
        return None
    try:
        n = float(value)
        return n if math.isfinite(n) else None
    except (TypeError, ValueError, OverflowError):
        return None

def truth(value):
    return value is True or str(value).strip().lower() in {"true", "1", "yes"}

def read_hourly(path: Path) -> dict:
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if str(row.get("repeat", "")).strip() != "2" or not truth(row.get("is_future_at_retrieval")):
                continue
            location = (row.get("location") or "").strip()
            valid_time = (row.get("valid_time") or "").strip()
            if location and valid_time:
                rows[(location, valid_time)] = row
    return rows

def compare_open_meteo(older_summary: Path, newer_summary: Path) -> list[dict]:
    older, newer = load(older_summary), load(newer_summary)
    def repeat_two_valid(summary, port):
        matches = [x for x in summary.get("results", []) if x.get("location") == port and str(x.get("repeat")) == "2"]
        return bool(matches and matches[-1].get("http_status") == 200 and matches[-1].get("parse_status") == "JSON_AND_HOURLY_PARSED")
    older_csv = older_summary.parent / "hourly_samples.csv"
    newer_csv = newer_summary.parent / "hourly_samples.csv"
    if not older_csv.is_file() or not newer_csv.is_file():
        return [{"location": p, "comparison_status": "MISSING_HOURLY_CSV"} for p in PORTS]
    a, b = read_hourly(older_csv), read_hourly(newer_csv)
    common = set(a) & set(b)
    output = []
    for port in PORTS:
        keys = sorted(k for k in common if k[0] == port)
        response_valid = repeat_two_valid(older, port) and repeat_two_valid(newer, port)
        for variable in VARS:
            deltas, missing = [], 0
            for key in keys:
                x, y = number(a[key].get(variable)), number(b[key].get(variable))
                if x is None or y is None:
                    missing += 1
                else:
                    deltas.append(y - x)
            status = "REPEAT_2_RESPONSE_NOT_VALIDATED" if not response_valid else ("READY" if keys else "NO_COMMON_FUTURE_TIMESTAMPS")
            output.append({
                "location": port, "variable": variable, "unit": UNITS[variable], "comparison_status": status,
                "common_future_timestamps": len(keys), "comparable_numeric_pairs": len(deltas),
                "missing_or_non_numeric_pairs": missing, "changed_value_pairs": sum(d != 0 for d in deltas),
                "mean_absolute_change": round(sum(abs(d) for d in deltas) / len(deltas), 6) if deltas else None,
                "maximum_absolute_change": round(max(map(abs, deltas)), 6) if deltas else None,
                "older_run_id": older.get("run_id_utc"), "newer_run_id": newer.get("run_id_utc"),
                "interpretation": "Forecast snapshot difference only; not forecast accuracy, observed change or model initialization time."
            })
    return output

def summarize_imf(data: dict) -> dict:
    summaries = []
    expected_numeric = (
        "portcalls_container", "portcalls_dry_bulk", "portcalls_general_cargo", "portcalls_roro", "portcalls_tanker", "portcalls_cargo", "portcalls",
        "import_container", "import_dry_bulk", "import_general_cargo", "import_roro", "import_tanker", "import_cargo", "import",
        "export_container", "export_dry_bulk", "export_general_cargo", "export_roro", "export_tanker", "export_cargo", "export"
    )
    for entry in data.get("daily_activity_by_candidate", []):
        if not isinstance(entry, dict):
            continue
        candidate = entry.get("port_candidate") or {}
        sample = entry.get("latest_sample") or {}
        rows = sample.get("sample_rows") or []
        # The Stage C PortWatch summary's authoritative port identity is repeated
        # in its sample rows, not stored under "port_candidate". Use the first
        # sample row as a fallback, while leaving unavailable coordinates/LOCODE null.
        row_identity = next((row for row in rows if isinstance(row, dict)), {})
        candidate = {**row_identity, **candidate}
        quality = {}
        for field in expected_numeric:
            values = [number(row.get(field)) if isinstance(row, dict) else None for row in rows]
            quality[field] = {"rows_expected": len(rows), "values_seen": sum(v is not None for v in values),
                              "missing": sum(v is None for v in values), "zero": sum(v == 0 for v in values if v is not None),
                              "negative": sum(v < 0 for v in values if v is not None)}
        summaries.append({
            "portid": candidate.get("portid"), "portname": candidate.get("portname"), "country": candidate.get("country"),
            "iso3": candidate.get("ISO3"), "locode": candidate.get("LOCODE"), "latitude": candidate.get("lat"),
            "longitude": candidate.get("lon"), "candidate_labels": candidate.get("candidate_labels", []),
            "daily_rows_reported": entry.get("total_daily_rows_for_port"), "oldest_record_date": entry.get("oldest_record_date"),
            "sample_direction": sample.get("sample_direction"), "sample_rows_returned": sample.get("sample_rows_returned"),
            "sample_dates": sample.get("sample_dates", []), "sample_gaps": sample.get("sample_gaps", []),
            "sample_earliest_date": sample.get("sample_earliest_date"), "sample_latest_date": sample.get("sample_latest_date"),
            "sample_duplicate_dates": sample.get("sample_duplicate_dates"), "date_parts_mismatches": sample.get("date_parts_mismatches"),
            "row_identity_mismatches": sample.get("row_identity_mismatches"),
            "latest_sample_age_days_at_retrieval": sample.get("latest_sample_age_days_at_retrieval"),
            "additive_reconciliation_nonzero_count": sample.get("additive_reconciliation_nonzero_count"),
            "additive_reconciliation_over_one_unit_count": sample.get("additive_reconciliation_over_one_unit_count"),
            "provider_field_quality": sample.get("sample_metric_field_quality"), "sample_field_quality_recalculated": quality,
            "sample_rows": rows
        })
    return {"run_id": data.get("run_id"), "request_count": (data.get("completion") or {}).get("requests_made"),
            "candidate_summaries": summaries,
            "semantics": "Aggregate AIS-derived estimates, not vessel positions, manifests or confirmed cargo totals.",
            "identity_caution": "Do not automatically map an Ennore-only candidate to Kamarajar Port."}

def summarize_ipa(data: dict) -> list[dict]:
    lags = {x.get("as_on_date"): x.get("calendar_days_lag")
            for x in (data.get("continuity_and_freshness") or {}).get("publication_lags_from_index_date", [])}
    output = []
    for report in data.get("report_results", []):
        if not isinstance(report, dict) or not isinstance(report.get("pilot_ports"), dict):
            continue
        entry, quality = report.get("index_entry") or {}, report.get("data_quality") or {}
        ports = {}
        for port in PORTS:
            key = "Chennai" if port == "Chennai Port" else "Kamarajar"
            values = report["pilot_ports"].get(key) or {}
            ports[port] = {"at_berth": values.get("at_berth"), "at_anchorage": values.get("at_anchorage"),
                           "count_parse_status": values.get("count_parse_status"), "remark": values.get("remark")}
        output.append({
            "as_on_date": entry.get("as_on_date"), "listing_date": entry.get("listing_date"),
            "calendar_days_lag": lags.get(entry.get("as_on_date")),
            "title_and_embedded_dates_match": quality.get("title_and_embedded_dates_match"),
            "port_rows_parsed": quality.get("port_rows_parsed"), "expected_port_rows": quality.get("expected_port_rows"),
            "missing_expected_port_labels": quality.get("missing_expected_port_labels"),
            "duplicate_port_labels": quality.get("duplicate_port_labels"),
            "total_reconciliation": quality.get("total_reconciliation"),
            "extraction_mode_selected": (report.get("extraction") or {}).get("mode_selected"),
            "alternate_extraction_diagnostics": report.get("alternate_extraction_diagnostics"), "ports": ports
        })
    return output

def summarize_ministry(data: dict) -> list[dict]:
    output = []
    for document in data.get("documents", []):
        entry = document.get("index_entry") or {}
        inspection = document.get("inspection") or {}
        dq = inspection.get("data_quality") or {}
        port_table, commodity_table = dq.get("port_table") or {}, dq.get("commodity_table") or {}
        pilot = port_table.get("pilot_ports") or {}
        output.append({
            "report_period": entry.get("month_year"), "title": entry.get("description"),
            "page_count": inspection.get("page_count"), "quality_gate": (dq.get("quality_gate") or {}).get("status"),
            "port_detail_rows": port_table.get("parsed_detail_rows"),
            "chennai_total": (pilot.get("Chennai") or {}).get("Total"),
            "kamarajar_total": (pilot.get("Kamarajar") or {}).get("Total"),
            "commodity_rows": commodity_table.get("parsed_commodity_rows_excluding_total"),
            "commodity_scope": commodity_table.get("scope_note"),
            "port_table_quality": port_table, "commodity_table_quality": commodity_table,
            "quality_gate_details": dq.get("quality_gate"), "extraction_diagnostics": inspection.get("extraction"),
            "alternate_extraction_diagnostics": inspection.get("alternate_extraction_diagnostics")
        })
    return output

def write_csv(path: Path, rows: list[dict]):
    fields = sorted({k for row in rows for k in row}) if rows else ["status"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()})

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Offline-only D2-A maritime evidence analysis")
    parser.add_argument("--show-plan", action="store_true")
    parser.add_argument("--imf-summary", type=Path)
    parser.add_argument("--open-meteo-older-summary", type=Path)
    parser.add_argument("--open-meteo-newer-summary", type=Path)
    parser.add_argument("--ipa-summary", type=Path)
    parser.add_argument("--ministry-summary", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(argv)
    base = Path.cwd() / BASE
    found = {
        "imf": [args.imf_summary] if args.imf_summary else latest(base / "imf-portwatch"),
        "open_meteo": [args.open_meteo_older_summary, args.open_meteo_newer_summary] if args.open_meteo_older_summary and args.open_meteo_newer_summary else latest(base / "open-meteo-marine", 2),
        "ipa": [args.ipa_summary] if args.ipa_summary else latest(base / "ipa-vessel-position"),
        "ministry": [args.ministry_summary] if args.ministry_summary else latest(base / "ministry-ports-monthly-cargo")
    }
    required = {"imf": 1, "open_meteo": 2, "ipa": 1, "ministry": 1}
    missing = []
    for key, paths in found.items():
        valid_count = len(paths) == required[key] and all(path is not None and path.is_file() for path in paths)
        if not valid_count:
            missing.append(f"{key}: expected {required[key]} existing summary file(s), found {sum(1 for path in paths if path and path.is_file())}")
    plan = {"script_version": VERSION, "mode": "OFFLINE_ONLY", "network_requests": 0, "database_connections": 0,
            "inputs": {k: [str(x) if x else None for x in v] for k, v in found.items()}, "missing_inputs": missing,
            "outputs": ["summary.json", "source_evidence.csv", "open_meteo_cross_run_comparison.csv", "ipa_port_snapshots.csv", "ministry_port_months.csv"],
            "imd": "Documentation only; authorization blocked; no live requests."}
    if args.show_plan:
        print(json.dumps(plan, indent=2))
        return 1 if missing else 0
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output_dir or OUT / f"run_{run_id}"
    output_dir.mkdir(parents=True, exist_ok=True)
    report, evidence, errors, comparisons, ipa, ministry = {}, [], [], [], [], []
    missing_keys = {item.split(":")[0] for item in missing}
    for key, label, fn in (("imf", "IMF PortWatch", summarize_imf), ("ipa", "IPA vessel-position", summarize_ipa), ("ministry", "Ministry monthly cargo", summarize_ministry)):
        if key in missing_keys:
            report[key] = {"status": "MISSING_INPUT"}
            continue
        data = load(found[key][0])
        value = fn(data)
        report[key] = value
        count = len(value) if isinstance(value, list) else len(value.get("candidate_summaries", []))
        evidence.append({"source": label, "status": "EXISTING_STAGE_C_EVIDENCE_ANALYZED", "new_live_requests": 0, "records_summarized": count})
        if key == "ipa": ipa = value
        if key == "ministry": ministry = value
    if "open_meteo" in missing_keys:
        report["open_meteo"] = {"status": "MISSING_INPUT"}
    else:
        comparisons = compare_open_meteo(*found["open_meteo"])
        report["open_meteo"] = {"status": "EXISTING_RUNS_COMPARED", "older_run": str(found["open_meteo"][0]),
                                "newer_run": str(found["open_meteo"][1]), "comparison_rows": len(comparisons)}
        evidence.append({"source": "Open-Meteo Marine", "status": "EXISTING_RUNS_COMPARED", "new_live_requests": 0, "comparison_rows": len(comparisons)})
    report["imd"] = {"status": "BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED", "requests_made": 0, "mode": "DOCUMENTATION_ONLY"}
    # Missing-input state is determined from the validated input paths above.
    # Successful source analyzers intentionally return different shapes:
    # IMF returns a dict, while IPA and Ministry return lists of records.
    # Do not inspect a shared "status" key on those heterogeneous results.
    for key in ("imf", "ipa", "ministry"):
        if key in missing_keys:
            errors.append(f"Missing local {key} Stage C summary")
    if "open_meteo" in missing_keys:
        errors.append("Missing two local Open-Meteo Stage C summaries")
    result = {"experiment": "supply_sentry_stage_d2a_maritime_offline_analysis", "script_version": VERSION,
              "run_id_utc": run_id, "output_directory": str(output_dir), "network_requests": 0,
              "database_connections": 0, "inputs": plan["inputs"], "missing_inputs": missing,
              "errors": errors, "sources": report, "source_evidence": evidence,
              "decision_boundary": "Evidence analysis only. No source is approved or selected; D3/D4 remain separate.",
              "raw_provider_data_copied": False}
    (output_dir / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_csv(output_dir / "source_evidence.csv", evidence)
    write_csv(output_dir / "open_meteo_cross_run_comparison.csv", comparisons)
    write_csv(output_dir / "ipa_port_snapshots.csv", ipa)
    write_csv(output_dir / "ministry_port_months.csv", ministry)
    print("D2-A offline analysis complete; network requests=0; database connections=0")
    print(f"Output: {output_dir}")
    print(f"Missing inputs: {len(missing)} / 4 input groups")
    for warning in missing:
        print(f"WARNING: {warning}")
    return 1 if missing else 0

if __name__ == "__main__":
    raise SystemExit(main())
