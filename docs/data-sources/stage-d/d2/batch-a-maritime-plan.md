# D2-A — Maritime Batch Plan and Runbook

**Research branch:** `phase-2/source-feasibility`  
**Pilot:** Chennai Port and Kamarajar Port. Keep these port identities separate.  
**Sources:** Open-Meteo Marine, IMF PortWatch, IPA vessel-position reports, Ministry of Ports monthly cargo, IMD Marine Products.  
**New provider requests in D2-A:** **0 planned**. Reuse completed Stage C evidence and perform local offline analysis.

## 1. Objective and approach

Evaluate each maritime source individually. These sources represent different signals: marine forecasts, estimated port activity, dated berth/anchorage snapshots, monthly cargo throughput and official marine warning/bulletin text. They are not interchangeable.

The four Stage C live probes already have results. Repeating them adds little value and may increase usage/permission risk. D2-A analyses existing Stage C summaries and retained local CSV/PDF-derived summaries. IMD remains documentation-only because its live-access gate was blocked. This batch does not select the final maritime source combination; D3 and D4 do that.

## 2. Existing Stage C evidence

| Source | Existing evidence | D2-A action |
|---|---|---|
| Open-Meteo Marine | Two four-request batches dated 2026-12-24 and 2026-12-26; all eight requests HTTP 200; immediate repeats consistent | Compare repeat 2 from the two existing runs at common valid timestamps, separately by port and variable |
| IMF PortWatch | Nine bounded HTTP 200 requests; Chennai and Kamarajar identity/series sampled | Review the actual candidate IDs, available fields, dates, data quality and aggregate estimate semantics |
| IPA | One index plus five PDFs; 6/6 HTTP 200; 120 index rows, 65 dated PDF links, 64 distinct as-on dates; five one-page PDFs parsed | Review as-on/listing dates, gaps, lag, separate port counts and arithmetic reconciliation |
| Ministry cargo | One index plus two PDFs; 3/3 HTTP 200; 42 port detail rows and 21 Table 2 rows; corrected quality gate passed | Review title period, separate port-level data, time bases, reconciliations and alternate extraction diagnostics |
| IMD | 26/26 offline tests passed; Stage C plan/live gate made zero requests and returned BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED | Documentation-only evaluation; no live request |

## 3. Source-specific research and data plan

### 3.1 Open-Meteo Marine

**Endpoint:** https://marine-api.open-meteo.com/v1/marine

The existing request used two pilot coordinates separately, hourly output, UTC, `forecast_hours=72`, and `cell_selection=sea`. Variables:
- `wave_height` (m);
- `wave_direction` (degrees, direction waves come FROM);
- `wave_period` (s);
- `swell_wave_height` (m);
- `swell_wave_direction` (degrees, direction waves come FROM);
- `swell_wave_period` (s);
- `ocean_current_velocity` (km/h under the default unit);
- `ocean_current_direction` (degrees, direction current flows TOWARDS).

The marine API docs describe ~0.08° / 8 km current/tide grids and warn that coastal accuracy is limited and the data are not for coastal navigation. The current Marine overview says forecasts may reach 16 days, while its rendered parameter table says `forecast_days` 0–8; the public OpenAPI schema says 0–16. Record this as a documentation inconsistency. The tested 72-hour horizon is inside either range.

**Existing Stage C probe policy:** four sequential GETs per run (two locations × two immediate repeats), 35-second timeout, no retries. These are the script's local test caps, not additional D2 requests or provider quota.

**D2 offline comparison:** compare repeat 2 from the 2026-12-24 and 2026-12-26 runs. Match the same location and exact `valid_time`; include only timestamps marked future at retrieval in both runs. For each of eight variables and each port, report common timestamp count, missing/non-numeric pairs, changed-value count, mean absolute difference and maximum absolute difference. Keep per-port statuses. Confirm both selected run entries have HTTP 200 and `JSON_AND_HOURLY_PARSED`. Preserve requested and returned grid coordinates and grid offsets.

A changed value between retrieval snapshots is not forecast accuracy, measured sea-state change, a guaranteed provider model refresh, or a model initialization timestamp. `generationtime_ms` is API processing time, not model initialization time.

**Quota and terms:** Open-Meteo's official free API terms publish fewer than 10,000 calls/day, 5,000/hour and 600/minute, and also state a 300,000/month limit. These are API-call quotas, not a blanket guarantee that every GET is weighted identically. Limits may be shared by IP/application. Free API usage is non-commercial and attribution is required under CC BY 4.0, including credit to Open-Meteo and contributing models. The terms give public research at public institutions and educational content as examples of non-commercial use, and commercial products/undisclosed research at commercial entities as examples of commercial use. Project deployment/use must be checked before integration. **D2-A makes zero Open-Meteo requests.**

Official references:
- https://open-meteo.com/en/docs/marine-weather-api
- https://open-meteo.com/en/terms

### 3.2 IMF PortWatch

**ArcGIS FeatureServer endpoints already used in Stage C:**
- Port reference layer: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/PortWatch_ports_database/FeatureServer/0
- Daily activity table: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0

The existing probe inspected identity fields such as `portid`, `portname`, `country`, `ISO3`, `LOCODE`, `lat`, `lon`, and daily fields including `date`, `year`, `month`, `day`, port calls, imports and exports, split into container, dry-bulk, general-cargo, RoRo and tanker categories. The D2 analyzer must report the actual field list from local evidence and explicitly identify absent expected fields.

**Existing probe safety policy:** 12 sequential requests maximum, 35-second timeout, 2 MiB response cap, no retry/bulk download; at most 25 reference candidates, three daily candidates and five latest rows per selected candidate. These are local probe caps, not provider quotas. ArcGIS `maxRecordCount` is a per-response record cap, not a rate quota.

**D2 checks:** validate candidate identities, IDs, LOCODEs and coordinates; never assume an Ennore-named row is Kamarajar. Review sampled date range, latest sample age, field completeness, null vs zero vs negative, year/month/day consistency, row identity consistency, additive reconciliation residuals and per-metric quality for all returned port call/import/export categories. The Stage C count indicated 2,909 daily records for each pilot series, but the probe sampled only selected rows. Do not claim the small sample is the entire time series.

**Semantics and use gate:** PortWatch measures are aggregate modelled estimates derived from satellite/AIS vessel information and methodology, not individual ship tracks, manifests, customs declarations, shipment records or confirmed live cargo throughput. Daily estimates may be revised. A service edit timestamp is not an observation date. IMF general copyright terms permit non-systematic free downloads for personal/non-commercial use but require written permission for systematic downloads or substantial reuse. It is not established from reviewed public material whether the PortWatch ArcGIS layers and third-party AIS inputs qualify under the narrower special IMF statistical-data reuse provisions. Keep recurring automation, persistent storage, derived/public display and redistribution unresolved pending written clarification. **No new PortWatch request is part of D2-A.**

Official references:
- https://www.imf.org/en/About/copyright-and-terms
- https://portwatch.imf.org/

### 3.3 Indian Ports Association (IPA) daily vessel-position reports

**Index:** https://ipa.org.in/reports-statistics

The official index lists dated PDFs whose title includes an “as on” date. Store the report's as-on date separately from the index/listing date. The reports contain aggregate counts by port for vessels at berth and at anchorage.

**Existing probe bounds:** one index request plus up to five latest distinct dated PDFs (six sequential GETs maximum); 35-second timeout; 5 MiB index cap; 1.5 MB per-PDF cap; 0.6-second pause; no retries, pagination or OCR. These are local safety caps; a published provider quota was not identified.

**D2 checks:** verify the five reports' as-on date and listing date separately; calculate listing lag; report gaps in as-on dates; check title/embedded-date match; ensure Chennai and Kamarajar are separate; preserve berth and anchorage counts separately; review missing/ambiguous count parses, duplicate labels, completeness and total-row reconciliation. An absent report and a valid zero count are different.

These are point-in-time aggregate snapshots, not AIS tracks, vessel IDs, cargo manifests, dwell/wait durations or shipment status. Publicly listed PDFs do not by themselves establish permission for automated recurring retrieval, retention or republication. Keep those rights unresolved pending explicit terms/confirmation.

### 3.4 Ministry of Ports monthly cargo statistics

**Official publication index:** https://shipmin.gov.in/node/2017

The source is a public PDF publication index, not a documented JSON API. The Stage C probe selected Major Ports monthly reports only. Check the current index and published release calendar rather than infer actual publication from a target release date.

**Existing probe bounds:** one index GET plus up to two latest distinct Major Ports PDF downloads (three sequential requests maximum); 45-second timeout; 8 MiB index cap; 4 MiB per PDF cap; 0.6-second pause; no retries, pagination, OCR or non-major-port downloads. These are local limits, not a provider quota.

**D2 checks:** verify PDF signature and title period against index month; page count; extraction errors; detected table pages; layout and plain extraction diagnostics; parser duplicates; Table 1 expected rows and arithmetic reconciliation; separate Chennai and Kamarajar totals; current-month, prior-year comparable-month and year-to-date fields separately.

Table 1 contains port-specific cargo categories and totals. Table 2 is a major-port-wide commodity aggregate without a port dimension. Do not allocate Table 2 values to Chennai or Kamarajar. Generic categories such as “Other Ores” do not identify lithium, nickel or other individual materials. Monthly cargo throughput is not live congestion, vessel presence, or a shipment movement record.

The PDF's public availability does not prove permission for automated collection, retention, derivative analysis, public display or redistribution. Keep those permissions open unless specific terms/confirmation supports them.

### 3.5 IMD Marine Products

**API portal:** https://api.imd.gov.in/public/  
**Current API reference:** https://api.imd.gov.in/public/api_reference.html

Current reference routes:
- Port Warning: `https://api.imd.gov.in/api/v1/portwarning` (optional `id` query parameter).
- Sea Area Bulletin: `https://api.imd.gov.in/api/v1/seabulletin` (optional `id` query parameter).
- Coastal Bulletin: `https://api.imd.gov.in/api/v1/coastalbulletin`.

Published field examples:
- Port Warning: Port Id, Port Name, Issued By, Date of Issue, Warning.
- Sea Area Bulletin: Id, Date of Observation, Layer, Issued by, Valid From, Validity, TTT Warning, Wind, Synoptic Situation, Weather, Visibility, Sea Condition, Part 4/5/6 and Update Time.
- Coastal Bulletin: corresponding bulletin fields plus Port Signal.

**D2 action is documentation-only. Do not make a live request.** Stage C made zero live requests and ended at `BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED`. The 26 offline tests validate local safeguards/parsing, not live provider access. Confirm current v1 entitlement, account/token/IP restrictions, per-route access, any published quota/cadence, timestamp timezone, port/layer mapping and permissions for automation, temporary inspection, local summaries, persistence, display and redistribution. Do not infer current v1 access from older legacy PHP docs, guess credentials or try alternate legacy routes. Revisit live testing only after explicit provider confirmation for current v1 endpoints, test volume and use.

A warning/bulletin is not proof of port closure, vessel delay or cargo disruption. Keep issue date, observation date, valid-from, validity and update time distinct. Do not invent timezone if not defined.

Official reference:
- https://api.imd.gov.in/public/api_reference.html

## 4. Offline evidence analyzer

The D2-A analyzer reads local Stage C outputs only. It must not make network requests, use API keys, connect to PostgreSQL or modify application data. Outputs are written under the ignored path `data/source-experiments/stage-d/`.

Inputs:
- latest IMF summary under `data/source-experiments/stage-c/imf-portwatch/run_*/summary.json`;
- the two latest Open-Meteo summaries and their `hourly_samples.csv` files under `data/source-experiments/stage-c/open-meteo-marine/run_*/`;
- latest IPA summary under `data/source-experiments/stage-c/ipa-vessel-position/run_*/summary.json`;
- latest Ministry summary under `data/source-experiments/stage-c/ministry-ports-monthly-cargo/run_*/summary.json`.

Outputs in a unique timestamped folder:
- `summary.json` — inputs, provenance, per-source statuses, findings and missing-input diagnostics;
- `source_evidence.csv` — source-level evidence and status;
- `open_meteo_cross_run_comparison.csv` — per-port/per-variable snapshot comparison;
- `ipa_port_snapshots.csv` — as-on dates and separate berth/anchorage counts;
- `ministry_port_months.csv` — separate port/month/category records and time bases.

If the local ignored Stage C inputs are absent, the analyzer reports that fact. Do not re-run provider probes automatically. Send the exact missing-input diagnostic first.

## 5. Commands

Run from repository root in Windows PowerShell with Python 3.12:

```powershell
py -3.12 .\experiments\source-probes\stage-d\test_analyze_d2a_maritime.py
py -3.12 .\experiments\source-probes\stage-d\analyze_d2a_maritime.py --show-plan
py -3.12 .\experiments\source-probes\stage-d\analyze_d2a_maritime.py
```

No new pip package is required. All commands are offline. The `--show-plan` command returns a non-zero exit when expected ignored Stage C inputs are missing; this is diagnostic, not a reason to rerun live probes.

## 6. What to return

Send the complete offline test output, complete `--show-plan` output, analyzer terminal output, `summary.json` and the four CSV files. Do not send credentials or commit raw Stage C provider payloads/PDFs or D2 outputs. If inputs are missing, send the diagnostics and wait for reconciliation of the local paths before considering any new experiment.

## 7. D2-A completion criteria

Each of the five sources must have individually reviewed evidence and a written evaluation. A passing test or analyzer run alone does not complete the batch.

- Open-Meteo: both snapshots; common future valid times only; all eight variables; units; grid offset; no forecast-accuracy claim.
- IMF: correct port identity; sampled vs full series distinguished; null != zero; aggregate estimate semantics; permissions visible.
- IPA: as-on and listing dates separate; gaps/lag; separate port counts; reconciliation; aggregate-only semantics.
- Ministry: title period; quality gate; separate port-level Table 1; Table 2 aggregate scope; time bases and alternate extraction diagnostics.
- IMD: current v1 routes/fields documented; zero live requests; authorization and reuse conditions unresolved.

D2-A does not choose the final maritime portfolio.
