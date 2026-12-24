r"""Bounded Open-Meteo Marine Stage C validation probe.

Run from repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_open_meteo_marine.py

Four requests total: two pilot locations, each requested twice. No retries,
credentials, application database writes, or production integrations.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

VERSION = "1.1.0"
API_URL = "https://marine-api.open-meteo.com/v1/marine"
TIMEOUT = 35
FORECAST_HOURS = 72
REPEATS = 2
USER_AGENT = "SupplySentry2-StageC-MarineFeasibility/1.1 (academic research)"
VARIABLES = [
    "wave_height", "wave_direction", "wave_period",
    "swell_wave_height", "swell_wave_direction", "swell_wave_period",
    "ocean_current_velocity", "ocean_current_direction",
]
CRITICAL = ["wave_height", "ocean_current_velocity"]
LOCATIONS = [
    {"slug": "chennai_port", "name": "Chennai Port",
     "latitude": 13.101205578857394, "longitude": 80.29677825324764},
    {"slug": "kamarajar_port", "name": "Kamarajar Port",
     "latitude": 13.258333333333333, "longitude": 80.35},
]

def now():
    return datetime.now(timezone.utc)

def iso(dt):
    return dt.isoformat(timespec="seconds").replace("+00:00", "Z")

def parse_time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        # Normalize offset-naive timestamps as UTC. This prevents comparisons
        # between naive API timestamps and timezone-aware retrieval times.
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None

def haversine(a_lat, a_lon, b_lat, b_lon):
    r = 6371.0088
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    dp, dl = math.radians(b_lat-a_lat), math.radians(b_lon-a_lon)
    x = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(math.sqrt(min(1, x)))

def request_url(loc):
    params = {
        "latitude": loc["latitude"], "longitude": loc["longitude"],
        "hourly": ",".join(VARIABLES), "forecast_hours": FORECAST_HOURS,
        "timezone": "UTC", "timeformat": "iso8601", "cell_selection": "sea",
    }
    return API_URL + "?" + urlencode(params)

def fetch(loc, repeat):
    url = request_url(loc)
    started_at = now()
    tick = time.perf_counter()
    req = Request(url, headers={"User-Agent": USER_AGENT,
                                "Accept": "application/json"})
    try:
        with urlopen(req, timeout=TIMEOUT) as response:
            body = response.read()
            status = response.status
            content_type = response.headers.get("Content-Type")
    except HTTPError as exc:
        body = exc.read(1000)
        return {"location": loc, "repeat": repeat, "url": url,
                "request_started_utc": iso(started_at), "retrieved_at_utc": iso(now()),
                "duration_seconds": round(time.perf_counter()-tick, 3),
                "http_status": exc.code, "error": str(exc),
                "error_preview": body.decode("utf-8", "replace")[:500]}
    except Exception as exc:
        # Record an individual request failure and continue the bounded run.
        # No implicit retry is performed.
        return {"location": loc, "repeat": repeat, "url": url,
                "request_started_utc": iso(started_at), "retrieved_at_utc": iso(now()),
                "duration_seconds": round(time.perf_counter()-tick, 3),
                "http_status": None, "error": f"{type(exc).__name__}: {exc}"}
    result = {"location": loc, "repeat": repeat, "url": url,
              "request_started_utc": iso(started_at), "retrieved_at_utc": iso(now()),
              "duration_seconds": round(time.perf_counter()-tick, 3),
              "http_status": status, "content_type": content_type,
              "response_bytes": len(body), "raw_sha256": hashlib.sha256(body).hexdigest()}
    if status != 200:
        result["error"] = f"Unexpected HTTP status {status}"
        result["error_preview"] = body[:500].decode("utf-8", "replace")
        return result
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        result["error"] = f"JSON parse error: {exc}"
        return result
    if not isinstance(payload, dict) or not isinstance(payload.get("hourly"), dict):
        result["error"] = "Expected JSON object containing hourly object"
        return result
    result["payload"] = payload
    result["raw_text"] = body.decode("utf-8")
    return result

def analyse(result, raw_path):
    p = result.get("payload")
    loc = result["location"]
    if not isinstance(p, dict):
        return {"location": loc["name"], "repeat": result["repeat"],
                "http_status": result.get("http_status"), "parse_status": "FAILED",
                "error": result.get("error"), "error_preview": result.get("error_preview")}
    h = p["hourly"]
    times = h.get("time", [])
    parsed = [parse_time(t) for t in times]
    valid = [t for t in parsed if t is not None]
    retrieved = parse_time(result["retrieved_at_utc"])
    next_hour = retrieved.replace(minute=0, second=0, microsecond=0)
    from datetime import timedelta
    next_hour += timedelta(hours=1)
    future_indexes = [i for i,t in enumerate(parsed) if t is not None and t >= next_hour]
    metrics, rows = {}, []
    for var in VARIABLES:
        vals = h.get(var)
        if not isinstance(vals, list):
            metrics[var] = {"present": False}
            continue
        nums = [float(v) for v in vals if isinstance(v, (int,float)) and math.isfinite(v)]
        missing = len(vals)-len(nums)
        metrics[var] = {"present": True, "array_length": len(vals),
                        "non_null_numeric_count": len(nums), "null_or_non_numeric_count": missing,
                        "completeness_percent": round(100*len(nums)/len(vals),2) if vals else None,
                        "minimum": min(nums) if nums else None, "maximum": max(nums) if nums else None}
    for i, t in enumerate(times):
        row = {"location": loc["name"], "repeat": result["repeat"], "valid_time": t,
               "is_future_at_retrieval": bool(parsed[i] and parsed[i] >= next_hour)}
        for var in VARIABLES:
            vals = h.get(var, [])
            row[var] = vals[i] if isinstance(vals, list) and i < len(vals) else None
        rows.append(row)
    rlat, rlon = p.get("latitude"), p.get("longitude")
    offset = haversine(loc["latitude"], loc["longitude"], rlat, rlon) if isinstance(rlat,(int,float)) and isinstance(rlon,(int,float)) else None
    return {
        "location": loc["name"], "repeat": result["repeat"], "http_status": result["http_status"],
        "content_type": result.get("content_type"), "response_bytes": result.get("response_bytes"),
        "duration_seconds": result["duration_seconds"], "request_started_utc": result["request_started_utc"],
        "retrieved_at_utc": result["retrieved_at_utc"], "raw_sha256": result["raw_sha256"],
        "parse_status": "JSON_AND_HOURLY_PARSED", "requested_coordinate": [loc["latitude"],loc["longitude"]],
        "returned_grid_coordinate": [rlat,rlon], "grid_offset_km": round(offset,3) if offset is not None else None,
        "hourly_count": len(times), "valid_timestamp_count": len(valid),
        "invalid_timestamp_count": len(times)-len(valid),
        "chronological": all(valid[i] <= valid[i+1] for i in range(len(valid)-1)),
        "duplicate_timestamp_count": len(times)-len(set(times)),
        "first_timestamp": times[0] if times else None, "last_timestamp": times[-1] if times else None,
        "future_timestamp_count": len(future_indexes),
        "first_future_timestamp": times[future_indexes[0]] if future_indexes else None,
        "all_variable_arrays_match_time_length": all(isinstance(h.get(v),list) and len(h[v])==len(times) for v in VARIABLES),
        "hourly_units": p.get("hourly_units",{}), "variable_metrics": metrics,
        "model_run_time_status": "NOT_EXPOSED_IN_RESPONSE",
        "generationtime_ms_is_model_run_time": False, "raw_file": str(raw_path),
        "rows": rows,
    }

def compare(a,b):
    if not a or not b or a.get("parse_status") != "JSON_AND_HOURLY_PARSED" or b.get("parse_status") != "JSON_AND_HOURLY_PARSED":
        return {"comparison_status":"NOT_COMPARABLE"}
    pa,pb=a["_payload"],b["_payload"]
    ha,hb=pa["hourly"],pb["hourly"]
    ta,tb=ha.get("time",[]),hb.get("time",[])
    common=sorted(set(ta)&set(tb))
    diffs={}
    for v in VARIABLES:
        va,vb=ha.get(v,[]),hb.get(v,[])
        ia={t:i for i,t in enumerate(ta)}
        ib={t:i for i,t in enumerate(tb)}
        changed=0
        for t in common:
            x,y=va[ia[t]],vb[ib[t]]
            if x != y: changed += 1
        diffs[v]={"common_timestamp_value_changes":changed,"common_timestamp_count":len(common)}
    return {"comparison_status":"COMPARED","repeat_1_timestamp_count":len(ta),
            "repeat_2_timestamp_count":len(tb),"common_timestamp_count":len(common),
            "repeat_1_grid":[pa.get("latitude"),pa.get("longitude")],
            "repeat_2_grid":[pb.get("latitude"),pb.get("longitude")],
            "grid_unchanged":pa.get("latitude")==pb.get("latitude") and pa.get("longitude")==pb.get("longitude"),
            "variable_differences":diffs,
            "interpretation":"Immediate repeat consistency only; not forecast accuracy or model-update reliability."}

def main():
    root=Path(__file__).resolve().parents[3]
    run_id=now().strftime("%Y%m%dT%H%M%SZ")
    out=root/"data"/"source-experiments"/"stage-c"/"open-meteo-marine"/f"run_{run_id}"
    out.mkdir(parents=True,exist_ok=True)
    print("SupplySentry2 Stage C | Open-Meteo Marine", VERSION)
    print(f"Forecast horizon: {FORECAST_HOURS} hours | Requests: {len(LOCATIONS)*REPEATS}")
    print(f"Output: {out}")
    summaries=[]; all_rows=[]; raw_files=[]; stop=False
    for loc in LOCATIONS:
        for repeat in range(1,REPEATS+1):
            if stop: break
            print(f"Requesting {loc['name']} (repeat {repeat}/{REPEATS}) ...")
            r=fetch(loc,repeat)
            raw=out/f"raw_{loc['slug']}_repeat_{repeat}.json"
            if r.get("payload"):
                raw.write_text(r["raw_text"],encoding="utf-8")
                raw_files.append(str(raw))
            s=analyse(r,raw)
            if r.get("payload"):
                s["_payload"]=r["payload"]
                all_rows.extend(s.pop("rows"))
            else:
                s.pop("rows",None)
            summaries.append(s)
            print(f"  HTTP {r.get('http_status')} | {s.get('parse_status')} | future timestamps {s.get('future_timestamp_count','n/a')}")
            if r.get("http_status") in (401,403,429):
                print("Access/rate-limit response. Stopping; do not retry or bypass.")
                stop=True
    comparisons={}
    for loc in LOCATIONS:
        pair=[s for s in summaries if s["location"]==loc["name"] and s.get("parse_status")=="JSON_AND_HOURLY_PARSED"]
        if len(pair)==2:
            a,b=pair
            # Re-read payloads from saved raw files for comparison.
            p1=json.loads(Path(a["raw_file"]).read_text(encoding="utf-8"))
            p2=json.loads(Path(b["raw_file"]).read_text(encoding="utf-8"))
            a["_payload"],b["_payload"]=p1,p2
            comparisons[loc["name"]]=compare(a,b)
            del a["_payload"],b["_payload"]
        else:
            comparisons[loc["name"]]={"comparison_status":"INCOMPLETE"}
    if all_rows:
        with (out/"hourly_samples.csv").open("w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=list(all_rows[0]))
            w.writeheader();w.writerows(all_rows)
    for s in summaries:
        s.pop("_payload",None)
    metadata={"experiment":"open_meteo_marine_stage_c","script_version":VERSION,
        "run_id_utc":run_id,"run_finished_utc":iso(now()),"api_url":API_URL,
        "request_configuration":{"forecast_hours":FORECAST_HOURS,"hourly_variables":VARIABLES,
        "timezone":"UTC","timeformat":"iso8601","cell_selection":"sea",
        "timeout_seconds":TIMEOUT,"automatic_retries":0,"requests_per_location":REPEATS},
        "results":summaries,"repeat_comparisons":comparisons,"raw_response_files":raw_files,
        "csv_file":str(out/"hourly_samples.csv") if all_rows else None,
        "notes":["Future timestamps are defined as >= the next UTC hour boundary after retrieval.",
        "Immediate repeat comparison does not establish forecast accuracy or later model updates.",
        "generationtime_ms is API processing time, not forecast model initialization time.",
        "No application database or production connector is touched."]}
    (out/"summary.json").write_text(json.dumps(metadata,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("\nRun summary:")
    for s in summaries:
        print(f"- {s['location']} repeat {s['repeat']}: {s.get('http_status')} / {s.get('parse_status')}")
    print("Repeat comparisons:",json.dumps(comparisons,indent=2))
    print("Summary:",out/"summary.json")
    print("Raw data and CSV remain local; do not commit.")
    return 0 if any(s.get("parse_status")=="JSON_AND_HOURLY_PARSED" for s in summaries) else 1

if __name__=="__main__":
    raise SystemExit(main())
