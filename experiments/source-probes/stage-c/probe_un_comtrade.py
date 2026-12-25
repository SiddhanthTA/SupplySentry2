#!/usr/bin/env python3
"""Bounded UN Comtrade Stage C probe (public preview only).

IMPORTANT: The current UN Comtrade licence agreement broadly restricts
automated browsing/downloading without prior written permission. This probe
therefore performs no network requests by default. Live retrieval requires
both --run-live and --confirm-authorized-api-use. The flag is only an explicit
user attestation; it does not grant permission or replace provider approval.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SCRIPT_VERSION = "1.0.0"
BASE_URL = "https://comtradeapi.un.org/public/v1"
RELEASES_URL = f"{BASE_URL}/getComtradeReleases"
REPORTER_CODE = 699
REPORTER_NAME = "India"
TYPE_CODE = "C"
FREQ_CODE = "A"
CLASSIFICATION_SEARCH_CODE = "HS"
FLOW_CODE = "M"
MAX_PREVIEW_ROWS = 500
REQUEST_TIMEOUT_SECONDS = 35
MAX_RESPONSE_BYTES = 8 * 1024 * 1024
MIN_REQUEST_INTERVAL_SECONDS = 1.1
USER_AGENT = "SupplySentry2-StageC-Research/1.0 (bounded academic feasibility test)"
OUTPUT_ROOT = Path("data/source-experiments/stage-c/un-comtrade")

# Candidate HS6 baskets, not a complete or one-to-one material map.
# Check the actual classificationCode/cmdDesc returned by Comtrade.
COMMODITIES: list[dict[str, str]] = [
    {"code":"283691","material":"Lithium","description":"Lithium carbonates","scope_note":"Processed lithium compound; grade is not distinguished at HS6."},
    {"code":"282520","material":"Lithium","description":"Lithium oxide and hydroxide","scope_note":"Processed lithium compounds; hydroxide and oxide are grouped."},
    {"code":"260400","material":"Nickel","description":"Nickel ores and concentrates","scope_note":"Upstream ore/concentrate only; excludes refined nickel/intermediates."},
    {"code":"260500","material":"Cobalt","description":"Cobalt ores and concentrates","scope_note":"Upstream ore/concentrate only."},
    {"code":"810520","material":"Cobalt","description":"Cobalt mattes and other intermediate products; unwrought cobalt and powders","scope_note":"Broader processed/intermediate basket; verify returned description and HS edition."},
    {"code":"250410","material":"Graphite","description":"Natural graphite in powder or flakes","scope_note":"Does not distinguish battery-grade material."},
    {"code":"380110","material":"Graphite","description":"Artificial graphite","scope_note":"Broad artificial-graphite heading; not battery-anode-grade specific."},
    {"code":"260300","material":"Copper","description":"Copper ores and concentrates","scope_note":"Upstream ore/concentrate only; excludes refined copper and foil."},
    {"code":"284690","material":"Rare earths","description":"Other rare-earth compounds","scope_note":"Broad compound basket; not a rare-earth magnet code; excludes cerium compounds."},
    {"code":"850760","material":"Battery products","description":"Lithium-ion accumulators","scope_note":"Downstream battery-product proxy, not a mineral trade measure."},
]
MAX_REQUESTS = 1 + len(COMMODITIES)
NUMERIC_FIELDS = ("primaryValue","qty","altQty","netWgt","grossWgt","cifvalue","fobvalue")
REQUIRED_FIELDS = ("reporterCode","period","flowCode","partnerCode","classificationCode","cmdCode")
DUPLICATE_KEY_FIELDS = (
    "reporterCode","period","flowCode","partnerCode","partner2Code",
    "classificationCode","cmdCode","customsCode","motCode",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")


def require_authorized_api_use(confirmed: bool) -> None:
    if not confirmed:
        raise PermissionError(
            "Live retrieval blocked. The UN Comtrade licence agreement broadly restricts "
            "automated browsing/downloading without prior written permission. Do not run "
            "live mode until you have confirmed written authorization or received explicit "
            "provider clarification that this exact automated API use is permitted."
        )


def parse_release_period(payload: dict[str,Any], reporter_code: int = REPORTER_CODE) -> dict[str,Any]:
    """Select the latest annual goods release for the requested reporter."""
    data = payload.get("data")
    if not isinstance(data,list):
        raise ValueError("Release response does not contain a data array.")
    candidates = []
    for item in data:
        if not isinstance(item,dict):
            continue
        try:
            code = int(item.get("reporterCode"))
        except (TypeError,ValueError):
            continue
        if code != reporter_code:
            continue
        desc = str(item.get("datasetDesc") or "")
        match = re.search(r"\bCA\s+(20\d{2})\b",desc,re.IGNORECASE)
        if match:
            candidates.append({
                "reporter_code":code,
                "dataset_description":desc,
                "period":match.group(1),
                "release_date":item.get("dateRelease"),
                "flag_code":item.get("flagCode"),
                "release_marker":item.get("nr"),
            })
    if not candidates:
        raise ValueError(
            f"No annual goods (CA YYYY) release found for reporterCode={reporter_code}. "
            "Do not guess a year; inspect official release or data-availability metadata."
        )
    candidates.sort(key=lambda x:(int(x["period"]),str(x.get("release_date") or "")))
    return candidates[-1]


def build_preview_url(period: str, commodity_code: str) -> str:
    if not re.fullmatch(r"20\d{2}",period):
        raise ValueError("Annual period must be a four-digit year.")
    if not re.fullmatch(r"\d{6}",commodity_code):
        raise ValueError("Exactly one six-digit candidate HS code is required per request.")
    query = urlencode({
        "reporterCode":str(REPORTER_CODE),
        "period":period,
        "cmdCode":commodity_code,
        "flowCode":FLOW_CODE,
        # partnerCode is intentionally omitted to request the available partner breakdown.
    })
    return f"{BASE_URL}/preview/{TYPE_CODE}/{FREQ_CODE}/{CLASSIFICATION_SEARCH_CODE}?{query}"


def fetch_json(url: str) -> tuple[int,dict[str,Any],dict[str,Any]]:
    request = Request(url,headers={"User-Agent":USER_AGENT,"Accept":"application/json"})
    started = time.monotonic()
    try:
        with urlopen(request,timeout=REQUEST_TIMEOUT_SECONDS) as response:
            status = int(response.status)
            content_type = response.headers.get("Content-Type")
            body = response.read(MAX_RESPONSE_BYTES+1)
    except HTTPError as exc:
        body = exc.read(MAX_RESPONSE_BYTES+1)
        status = int(exc.code)
        content_type = exc.headers.get("Content-Type") if exc.headers else None
    except (URLError,TimeoutError,OSError) as exc:
        return 0,{},{
            "status":0,"content_type":None,"response_bytes":0,
            "duration_seconds":round(time.monotonic()-started,3),
            "error":f"{type(exc).__name__}: {exc}"
        }
    elapsed = round(time.monotonic()-started,3)
    meta = {"status":status,"content_type":content_type,"response_bytes":len(body),"duration_seconds":elapsed}
    if len(body)>MAX_RESPONSE_BYTES:
        meta["error"]="Response exceeded configured byte limit."
        return status,{},meta
    try:
        payload = json.loads(body.decode("utf-8"))
        if not isinstance(payload,dict):
            raise ValueError("Top-level JSON value is not an object.")
    except (UnicodeDecodeError,json.JSONDecodeError,ValueError) as exc:
        meta["error"]=f"Invalid JSON: {exc}"
        return status,{},meta
    return status,payload,meta


def is_numeric(value: Any) -> bool:
    if value is None or isinstance(value,bool):
        return value is None
    try:
        return math.isfinite(float(value))
    except (TypeError,ValueError):
        return False


def analyse_preview(payload: dict[str,Any], *, period: str, commodity_code: str,
                    reporter_code: int = REPORTER_CODE, http_status: int = 200) -> dict[str,Any]:
    rows = payload.get("data")
    if not isinstance(rows,list):
        return {"technical_status":"FAIL","failures":["Response does not contain a data array."],"record_count":0}
    failures, warnings = [], []
    count = payload.get("count")
    if http_status != 200:
        failures.append(f"Unexpected HTTP status {http_status}.")
    if payload.get("error"):
        failures.append(f"API error: {payload['error']}")
    if count is not None:
        try:
            if int(count) != len(rows):
                warnings.append(f"API count ({count}) differs from returned data length ({len(rows)}).")
        except (TypeError,ValueError):
            warnings.append("API count is not an integer.")
    capped = len(rows)>=MAX_PREVIEW_ROWS
    if capped:
        warnings.append("Response reached the 500-row public preview cap; partner coverage may be truncated.")
    if not rows:
        warnings.append("No trade records returned for this reporter/period/flow/product.")
    missing, invalid, negative = Counter(),Counter(),Counter()
    partners,classes,descriptions,units,keys = {},Counter(),Counter(),Counter(),Counter()
    malformed = mismatched = 0
    for row in rows:
        if not isinstance(row,dict):
            malformed += 1
            continue
        for field in REQUIRED_FIELDS:
            if row.get(field) is None:
                missing[field] += 1
        try:
            reporter_ok = int(row.get("reporterCode"))==reporter_code
        except (TypeError,ValueError):
            reporter_ok = False
        if not reporter_ok or str(row.get("period"))!=period or row.get("flowCode")!=FLOW_CODE or str(row.get("cmdCode"))!=commodity_code:
            mismatched += 1
        classes[str(row.get("classificationCode") or "<missing>")] += 1
        descriptions[str(row.get("cmdDesc") or "<missing>")] += 1
        units[str(row.get("qtyUnitAbbr") or "<missing>")] += 1
        if row.get("partnerCode") is not None:
            partners[str(row["partnerCode"])] = row.get("partnerDesc")
        keys["|".join(str(row.get(f)) for f in DUPLICATE_KEY_FIELDS)] += 1
        for field in NUMERIC_FIELDS:
            value = row.get(field)
            if value is None:
                missing[field] += 1
            elif not is_numeric(value):
                invalid[field] += 1
            elif float(value)<0:
                negative[field] += 1
    duplicate_rows = sum(n-1 for n in keys.values() if n>1)
    if malformed:
        failures.append(f"{malformed} entries are not JSON objects.")
    required_missing = {k:v for k,v in missing.items() if k in REQUIRED_FIELDS}
    if required_missing:
        failures.append(f"Required identifier fields are missing: {dict(required_missing)}")
    if mismatched:
        failures.append(f"{mismatched} rows do not match the requested reporter/period/flow/product.")
    if duplicate_rows:
        failures.append(f"{duplicate_rows} duplicate composite-key rows detected.")
    if invalid:
        failures.append(f"Non-numeric measure fields: {dict(invalid)}")
    if negative:
        warnings.append(f"Negative measure values require review: {dict(negative)}")
    if missing:
        warnings.append(f"Missing values remain null, not zero: {dict(missing)}")
    if failures:
        result_status = "FAIL"
    elif not rows:
        result_status = "NO_DATA"
    else:
        result_status = "CONDITIONAL" if warnings or capped else "PASS"
    return {
        "technical_status":result_status,
        "failures":failures,
        "warnings":warnings,
        "record_count":len(rows),
        "declared_count":count,
        "possibly_truncated_at_preview_cap":capped,
        "unique_partner_count":len(partners),
        "partner_codes_and_names":partners,
        "classification_code_counts":dict(classes),
        "commodity_description_counts":dict(descriptions),
        "quantity_unit_counts":dict(units),
        "missing_field_and_measure_counts":dict(missing),
        "invalid_numeric_measure_counts":dict(invalid),
        "negative_numeric_measure_counts":dict(negative),
        "duplicate_composite_rows":duplicate_rows,
        "isQtyEstimated_counts":dict(Counter(str(r.get("isQtyEstimated")) for r in rows if isinstance(r,dict))),
        "measurement_fields_observed":{
            f:sum(1 for r in rows if isinstance(r,dict) and r.get(f) is not None)
            for f in (*NUMERIC_FIELDS,"qtyUnitAbbr","altQtyUnitAbbr")
        },
        "interpretation_notes":[
            "Preserve qtyUnitAbbr/altQtyUnitAbbr exactly; do not assume a common unit across products.",
            "Confirm reporter-period currency and import valuation metadata before comparing primaryValue/CIF/FOB.",
            "Partner-reported trade is not proof of mine origin, supplier identity, port route or shipment.",
            "A capped preview is incomplete evidence; absence from it does not prove zero trade.",
        ],
    }


def show_plan() -> dict[str,Any]:
    return {
        "source":"UN Comtrade public preview API",
        "script_version":SCRIPT_VERSION,
        "live_requests_made":0,
        "authorization_gate":"Live automated retrieval is disabled unless API use is explicitly authorized.",
        "maximum_requests":MAX_REQUESTS,
        "release_request":RELEASES_URL,
        "preview_url_examples":[build_preview_url("2025",c["code"]) for c in COMMODITIES],
        "commodity_candidates":COMMODITIES,
        "request_policy":{
            "public_preview_only":True,"no_api_key":True,"no_account_creation":True,
            "no_premium":True,"no_retries":True,"sequential":True,
            "minimum_interval_seconds":MIN_REQUEST_INTERVAL_SECONDS,
            "stop_on_http":[401,403,429],"response_bytes_cap":MAX_RESPONSE_BYTES,
            "preview_row_limit":MAX_PREVIEW_ROWS,
        },
        "period_selection":"Latest India annual-goods (CA YYYY) release; no guessed year.",
        "rights_warning":"The official licence broadly restricts automated browsing/downloading without prior written permission. The CLI flag is an attestation only; it is not permission.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Bounded UN Comtrade Stage C public-preview probe.")
    parser.add_argument("--output-dir",type=Path,default=OUTPUT_ROOT)
    parser.add_argument("--show-plan",action="store_true",help="Print the plan without network requests (default).")
    parser.add_argument("--run-live",action="store_true",help="Execute the bounded public-preview requests.")
    parser.add_argument("--confirm-authorized-api-use",action="store_true",help="Attest that written authorization or explicit applicable terms permit this exact automated API use.")
    args = parser.parse_args()
    if not args.run_live:
        print(json.dumps(show_plan(),indent=2,ensure_ascii=False))
        print("\nNo network requests made. Review the licence terms before considering live mode.")
        return 0
    try:
        require_authorized_api_use(args.confirm_authorized_api_use)
    except PermissionError as exc:
        print(f"BLOCKED: {exc}",file=sys.stderr)
        return 2

    started,run_id = utc_now(),datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = args.output_dir/f"run_{run_id}"
    run_dir.mkdir(parents=True,exist_ok=True)
    print("SupplySentry2 | UN Comtrade public-preview Stage C probe")
    print(f"Run ID: {run_id}\nStarted UTC: {started}")
    print(f"Maximum requests: {MAX_REQUESTS}; no key/account/Premium; annual Indian imports.")
    summary = {
        "source":"UN Comtrade public preview API","run_id":run_id,"script_version":SCRIPT_VERSION,
        "started_at_utc":started,"authorization_attested":True,
        "authorization_note":"User attested before execution; this field does not validate permission.",
        "query_design":{"reporter_code":REPORTER_CODE,"reporter_name":REPORTER_NAME,
            "type_code":TYPE_CODE,"frequency_code":FREQ_CODE,
            "classification_search_code":CLASSIFICATION_SEARCH_CODE,"flow_code":FLOW_CODE,
            "period":None,"commodity_codes":COMMODITIES,"partner_code_filter":None},
        "request_policy":show_plan()["request_policy"],"requests":[],
        "release_selection":None,"commodity_results":[],"overall_technical_status":"NOT_RUN",
        "rights_status":"NOT_ASSESSED_BY_PROBE; REVIEW SEPARATELY",
    }
    requests_made = 0
    status,releases,meta = fetch_json(RELEASES_URL)
    requests_made += 1
    summary["requests"].append({"purpose":"release_list","url":RELEASES_URL,**meta})
    if status in (401,403,429):
        summary["overall_technical_status"]="BLOCKED_ACCESS_OR_RATE_LIMIT"
        summary["stop_reason"]=f"Stopped on HTTP {status}; no retries or bypass."
    elif status!=200 or meta.get("error"):
        summary["overall_technical_status"]="RELEASE_DISCOVERY_FAILED"
        summary["stop_reason"]=meta.get("error") or f"Release-list HTTP status {status}."
    else:
        try:
            release = parse_release_period(releases)
            summary["release_selection"]=release
            period=release["period"]
            summary["query_design"]["period"]=period
            last_request_at=time.monotonic()
            for commodity in COMMODITIES:
                wait=MIN_REQUEST_INTERVAL_SECONDS-(time.monotonic()-last_request_at)
                if wait>0:
                    time.sleep(wait)
                url=build_preview_url(period,commodity["code"])
                status,payload,meta=fetch_json(url)
                requests_made+=1
                req={"purpose":"commodity_preview","commodity_code":commodity["code"],"url":url,**meta}
                summary["requests"].append(req)
                if status in (401,403,429):
                    summary["commodity_results"].append({"commodity":commodity,"http_status":status,"technical_status":"BLOCKED"})
                    summary["overall_technical_status"]="BLOCKED_ACCESS_OR_RATE_LIMIT"
                    summary["stop_reason"]=f"Stopped on HTTP {status}; no retries or bypass."
                    break
                analysis=analyse_preview(payload,period=period,commodity_code=commodity["code"],http_status=status)
                summary["commodity_results"].append({"commodity":commodity,"http_status":status,"request":req,**analysis})
                last_request_at=time.monotonic()
            if summary["overall_technical_status"]=="NOT_RUN":
                states=[x["technical_status"] for x in summary["commodity_results"]]
                if "FAIL" in states:
                    summary["overall_technical_status"]="FAIL"
                elif any(x in ("CONDITIONAL","NO_DATA") for x in states) or len(states)!=len(COMMODITIES):
                    summary["overall_technical_status"]="CONDITIONAL"
                else:
                    summary["overall_technical_status"]="PASS"
        except ValueError as exc:
            summary["overall_technical_status"]="RELEASE_DISCOVERY_FAILED"
            summary["stop_reason"]=str(exc)
    summary["requests_made"]=requests_made
    summary["finished_at_utc"]=utc_now()
    summary["requests_within_cap"]=requests_made<=MAX_REQUESTS
    out=run_dir/"summary.json"
    out.write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    print("\n===== FINAL SUMMARY =====")
    print(f"Requests: {requests_made}/{MAX_REQUESTS}")
    print(f"India annual period: {(summary.get('release_selection') or {}).get('period','not identified')}")
    print(f"Commodity queries: {len(summary['commodity_results'])}/{len(COMMODITIES)}")
    for item in summary["commodity_results"]:
        print(f"  {item['commodity']['code']} {item['commodity']['description']}: {item.get('record_count',0)} rows | {item['technical_status']}")
    print(f"Overall technical status: {summary['overall_technical_status']}")
    if summary.get("stop_reason"):
        print(f"Stop reason: {summary['stop_reason']}")
    print(f"Summary: {out}")
    print("Trade statistics are national aggregates, not company shipments, supplier proof or live disruption data.")
    return 0 if summary["overall_technical_status"] in ("PASS","CONDITIONAL") else 1


if __name__ == "__main__":
    raise SystemExit(main())
