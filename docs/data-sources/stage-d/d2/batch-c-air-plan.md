# D2-C — Air Source Batch Plan and Runbook

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Batch:** D2-C — Air  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Status:** **COMPLETE — USER-RUN VALIDATION REVIEWED; INDIVIDUAL EVALUATIONS DOCUMENTED**

## 1. Objective and boundary

D2-C individually evaluates two different kinds of air-source information:

1. **AviationWeather.gov:** airport/station-level METAR observations and TAF forecasts.
2. **OurAirports:** static airport identity, coordinate, country/region and landing-surface reference data.

This is not an air-operations integration exercise. METAR/TAF do not establish flight delays, cancellations, aircraft movements, airport closures, NOTAMs, cargo status or runway availability. OurAirports does not supply live operational status. D2-C outcomes remain individual and provisional until D3 and D4. No source is approved for production integration by this batch.

## 2. Confirmed Stage C evidence reused

### 2.1 AviationWeather.gov

The Stage C report records user-run run `20261224T123358Z` for VOMM:

- The METAR and TAF requests each returned HTTP 200 and one parsed JSON record.
- The METAR included VOMM identity, station coordinates and an observation/report timestamp.
- The TAF included issue time, validity start/end and multiple forecast segments.
- The report explicitly distinguishes observation time, TAF issue time, TAF validity and retrieval time.
- The first screen was a single VOMM snapshot. It did not establish repeatability, other-airport coverage, forecast accuracy, service reliability or use/retention permissions.

D2-C closes only the additional practical questions that could change the individual evaluation: coverage across a small set of already cross-checked Indian airports, current METAR/TAF record availability, schema-field presence, coarse freshness and whether VOMM's report/issue timestamps have progressed since Stage C.

### 2.2 OurAirports

The Stage C report records user-run batch `20261225T100403Z`. Four CSV snapshots were downloaded, hashed and parsed:

| Dataset | Stage C rows | Use in D2-C |
|---|---:|---|
| `airports.csv` | 86,601 | Airport identity, ICAO/IATA/GPS/local identifiers and coordinates |
| `runways.csv` | 49,959 | Airport-linked landing-surface reference attributes |
| `countries.csv` | 249 | Country-code lookup |
| `regions.csv` | 3,989 | Administrative-region lookup |

Stage C reported 661 India airport/facility rows and 300 India landing-surface rows. Those figures include different facility types and must not be described as 661 commercial airports or 300 conventional runways. The four existing CSV files and their Stage C SHA-256 manifest are reused. **Do not run the Stage C OurAirports download again for D2-C.**

The existing report already resolved the pilot, fallback and comparator identifiers. It also established that the legacy Visakhapatnam facility (VOVZ / INS Dega) and Bhogapuram (VOVI / IATA VTZ) are separate airport records. They must remain separate throughout the tests and final evaluation.

## 3. AviationWeather.gov — bounded live test

### 3.1 Confirmed production endpoint family

The current official [AviationWeather.gov Data API guide](https://aviationweather.gov/data/api/) documents production REST routes under:

`https://aviationweather.gov/api/site`

The documented example uses the route form:

`GET https://aviationweather.gov/api/site/metar?ids=KMCI&format=json`

D2-C uses the same documented route structure for METAR and TAF, replacing the station identifier with each target's ICAO code. It does not switch to the separate testbed route family (`/api/data`) or use undocumented parameters. Each request contains **one station identifier**. This deliberately avoids relying on unverified multi-station query behaviour.

The official guide states that METAR and TAF products have worldwide coverage and support JSON; requests should use a custom User-Agent and be limited in scope/frequency; consecutive requests should be spaced; the documented limit is 100 requests per minute; and HTTP 204 is a valid response when no data is available. The guide also describes up to 30 days of historical database access, but the D2-C probe does not retrieve a historical series.

### 3.2 Airport sample

The six ICAO identifiers below come from the Stage C OurAirports crosswalk and are deliberately treated as separate facilities:

| ICAO | Airport/facility | Role in the test |
|---|---|---|
| `VOMM` | Chennai International Airport | Primary pilot; compare current METAR/TAF timestamp progression with the Stage C VOMM sample |
| `VABB` | Chhatrapati Shivaji Maharaj International Airport, Mumbai | Fallback-region comparator |
| `VOVZ` | Visakhapatnam Airport / INS Dega | Separate non-scheduled facility comparator |
| `VOVI` | Bhogapuram / Alluri Sitarama Raju International Airport | Separate scheduled-commercial airport serving the Visakhapatnam region |
| `VECC` | Netaji Subhas Chandra Bose International Airport, Kolkata | India coverage comparator |
| `VOCI` | Cochin International Airport | India coverage comparator |

This is a bounded, purposeful sample, not a census of Indian airports. A valid HTTP 204 for an airport/product means no data were available for that query at that time. It does not mean there are no flights, the airport is closed, or the station is permanently unsupported.

### 3.3 Request plan and safeguards

The script is `experiments/source-probes/stage-d/probe_aviationweather_d2c.py`.

| Parameter | Plan |
|---|---|
| Products | METAR and TAF, kept as separate data products |
| Stations | Six ICAO identifiers listed above |
| Maximum requests | 12 total (one request per station/product pair) |
| Method | Sequential HTTPS GET requests |
| Query | `ids=<one ICAO>` and `format=json` |
| Delay | 1 second between consecutive requests |
| Timeout | 30 seconds per request |
| Response cap | 2 MiB per response |
| User-Agent | Identifies SupplySentry2 academic feasibility testing |
| Retries | None |
| Stop conditions | Stop remaining requests on HTTP 401, 403 or 429 |
| Plan mode | `--show-plan`; zero network requests |
| Live gate | `--confirm-bounded-test` must be supplied explicitly |

The 12-request bound is far below the provider's published 100-requests/minute limit, with a one-second pause between requests. The script does not retry failed requests, bypass authentication, call undocumented routes, or request unrelated aviation products.

### 3.4 What is captured, and why

The API documentation establishes machine-to-machine access and technical request guidance, but the reviewed provider documentation does **not** settle long-term persistence, redistribution or public-display rights. The project handoff requires those questions to remain separate from endpoint accessibility. Therefore the D2-C probe is deliberately conservative:

- It does not save raw response bodies.
- It does not save actual weather values (temperature, wind, visibility, flight category, cloud values, etc.).
- It does not save exact provider observation, issue or forecast-validity timestamps.
- It does not save provider station coordinates or station names.
- It retains request diagnostics, HTTP outcome, byte count/hash, record count, station-ID match, field-name/presence metadata, forecast-segment counts, coarse freshness buckets, and a qualitative VOMM timestamp-progression result.
- Exact VOMM timestamps are compared in memory with the existing Stage C VOMM summary and are not copied into the D2 output.

The `--confirm-bounded-test` switch is an explicit local operator gate before the script sends the bounded requests; it does not grant provider permission or establish legal approval. It is **not** a statement that storage, derived analytics, dashboard display or redistribution have been approved. Those rights remain an explicit D2 evaluation gate.

### 3.5 Interpretation safeguards

- METAR is an observation. Its observation/report timestamp is not the request-retrieval timestamp.
- TAF is a forecast. Its issue timestamp and forecast-validity period are not interchangeable with a METAR observation timestamp.
- A TAF segment count or a field-presence check is not forecast-accuracy validation.
- A weather observation or forecast is not proof of flight delay, cancellation, closure, runway restriction or cargo disruption.
- A station-ID mismatch is flagged and not attributed to the requested airport.
- HTTP 204, unexpected HTTP statuses, an empty HTTP-200 body, malformed JSON, valid JSON with zero records, API error objects and unexpected response shapes remain separate outcomes.
- One D2 snapshot across six stations does not establish repeatability at the five non-VOMM airports. Only VOMM has a prior Stage C sample for a qualitative progression comparison.

## 4. OurAirports — offline reuse and integrity checks

The analyzer is `experiments/source-probes/stage-d/analyze_d2c_air.py`. It reuses the four local Stage C CSVs and the Stage C summary. It makes **zero network requests** and opens **zero database connections**.

The analyzer will:

1. Locate the Stage C `summary.json` and its sibling four CSV files, or use explicit paths supplied on the command line.
2. Re-parse each CSV with required-header and row-shape checks.
3. Recompute SHA-256 hashes and compare them with the original Stage C manifest.
4. Compare current row counts with the counts recorded in the Stage C summary.
5. Recheck global/India airport-facility counts, airport ID/identifier duplicates and country/region crosswalks.
6. Rebuild separate India matches for VOMM, VABB, VOVZ, VOVI, VECC and VOCI using the documented airport code fields.
7. Reconcile `runways.csv` links using both `airport_ref` and `airport_ident`, including selected-airport landing-surface counts and mismatches.
8. Preserve the publisher's semantics: each `runways.csv` row is a landing surface (which may be a runway, helipad or waterway); surface labels are not a controlled vocabulary; a `closed` field is a reference attribute, not live runway status.
9. Preserve the known `closed` (CSV) versus `closed_airport` (dictionary) source discrepancy as documentation drift rather than treating the CSV values as corruption.
10. Keep VOVZ / INS Dega and VOVI / Bhogapuram as two separate target groups and report any overlapping internal record IDs rather than merging them.

OurAirports' [open-data page](https://ourairports.com/data/) says its CSV datasets are updated nightly and released to the public domain, with no guarantee of accuracy or fitness for use. The [data dictionary](https://ourairports.com/help/data-dictionary.html) explains that `airports.csv` uses internal `id` and interoperability `ident` fields, and that each `runways.csv` row is a landing surface. A Last-Modified date applies to a file snapshot; it does not prove that each underlying airport or landing-surface record was freshly surveyed. Preserve the original Stage C run ID and hashes.

No new OurAirports download, refresh, polling loop or production database import is part of D2-C.

## 5. Offline analyzer inputs and outputs

Default inputs are discovered under:

- `data/source-experiments/stage-c/ourairports/run_*/summary.json`
- `data/source-experiments/stage-c/aviationweather/run_*/summary.json`
- `data/source-experiments/stage-d/aviationweather/run_*/summary.json`

The latest UTC-named run is selected by default. If Stage C data are stored elsewhere, use `--ourairports-summary`, `--aviationweather-stage-c-summary` and/or `--aviationweather-d2-summary` to pass exact summary paths. Each OurAirports CSV is expected beside its Stage C summary.

The analyzer writes a timestamped directory under:

`data/source-experiments/stage-d/d2-c-air/`

Expected files:

- `summary.json` — source-level evidence, input integrity, D2 coverage results and decision boundaries.
- `source_evidence.csv` — concise status and intended role per source.
- `airport_reference_crosswalk.csv` — selected airport identity/identifier matches.
- `landing_surface_summary.csv` — selected airport landing-surface attributes and linkage.
- `weather_station_coverage.csv` — one row per airport/product pair (six airports × two products).
- `weather_schema_diagnostics.csv` — field-presence, coarse freshness and forecast-structure diagnostics only.
- `vomm_cross_run_comparison.csv` — qualitative METAR observation-time and TAF issue-time progression versus Stage C.

The output directory is covered by the existing `.gitignore` rule for `data/source-experiments/stage-d/`. Do not commit local D2 run outputs or provider payloads.

## 6. Offline regression tests

Two standard-library `unittest` suites accompany the scripts:

- `test_probe_aviationweather_d2c.py` — request construction, six-station/two-product matrix, `/api/site` endpoint paths, VOVZ/VOVI separation, JSON shape, METAR/TAF field semantics, privacy-minimised summaries, HTTP 204 handling, malformed/mixed-station responses, 401/403/429 stop behaviour, pacing, no-retry behaviour, plan-only mode and explicit live-test gate.
- `test_analyze_d2c_air.py` — CSV/hash/row-count validation, six-airport crosswalk, dual runway foreign keys, landing-surface semantics, code-transition separation, HTTP 204 interpretation, station-ID mismatch handling, VOMM progression and full offline output generation.

The user should run the tests before any live requests. Offline test success verifies local script behaviour only; it does not prove provider availability, source quality or reuse permission.

## 7. Windows PowerShell runbook

Run from the repository root:

```powershell
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility

# Offline D2-C regression tests
py -3.12 -m unittest discover -s .\experiments\source-probes\stage-d -p "test_*d2c*.py" -v

# Review the exact request plan; this makes zero network calls
py -3.12 .\experiments\source-probes\stage-d\probe_aviationweather_d2c.py --show-plan

# Execute the bounded 12-request technical test after reviewing this runbook
py -3.12 .\experiments\source-probes\stage-d\probe_aviationweather_d2c.py --confirm-bounded-test

# After the probe completes, review analyzer inputs and then run the offline analysis
py -3.12 .\experiments\source-probes\stage-d\analyze_d2c_air.py --show-plan
py -3.12 .\experiments\source-probes\stage-d\analyze_d2c_air.py
```

If the previous Stage C VOMM summary was moved out of the default location, pass it to the probe explicitly:

```powershell
py -3.12 .\experiments\source-probes\stage-d\probe_aviationweather_d2c.py --stage-c-summary "<full-path-to-Stage-C-AviationWeather-summary.json>" --confirm-bounded-test
```

If the four OurAirports CSVs or Stage C summaries are stored outside their default locations, pass the appropriate exact summary paths to the analyzer. Do not re-download the source as a workaround. For example:

```powershell
py -3.12 .\experiments\source-probes\stage-d\analyze_d2c_air.py `
  --ourairports-summary "<full-path-to-Stage-C-OurAirports-summary.json>" `
  --aviationweather-stage-c-summary "<full-path-to-Stage-C-AviationWeather-summary.json>" `
  --aviationweather-d2-summary "<full-path-to-D2-C-AviationWeather-summary.json>"
```

The analyzer's `--show-plan` is intended to be run after the live probe output exists (unless exact input paths are supplied). A missing input is reported rather than downloaded or guessed.

## 8. What to send back for evaluation

After running the commands, provide:

1. The full terminal output from the D2-C test suite.
2. The full AviationWeather probe terminal output and its generated `summary.json`.
3. The analyzer terminal output and generated D2-C `summary.json`.
4. Any warning/error output, including missing-input messages.

Do not upload the four large OurAirports CSVs again unless a specific file anomaly requires inspection. The analyzer reports whether their hashes and row counts still match the original Stage C manifest.

## 9. Completed validation and source evaluation

User-run evidence reviewed for this batch:

- Offline regression suites: **36 passed** in Python 3.12.
- AviationWeather probe run `20261227T131032Z`: 12/12 planned sequential requests made; all 12 returned HTTP 200 with valid JSON, one record and matching station identity. No 204 no-data results, missing results, mismatches or errors; no early stop.
- Offline analyzer run `20261227T131227Z`: both source inputs found; no missing inputs/errors; zero network requests and zero database connections.
- OurAirports: all four Stage C CSVs parsed; all recorded row counts and SHA-256 hashes matched. No duplicate airport IDs/idents or landing-surface IDs, unresolved country/region codes, blank/unresolved landing-surface keys or dual-key disagreements. All six selected airport crosswalks and their landing-surface links reconciled.
- AviationWeather: METAR/TAF data present for all six sampled airports. VOMM METAR observation and TAF issue timestamps advanced qualitatively versus the Stage C baseline.

See [D2-C Air Individual Source Evaluations](air-individual-source-evaluations.md) for the complete source-specific evaluation and disposition.

D2-C outcomes:
- OurAirports: **Strong candidate for static air-reference data**; not live operational truth.
- AviationWeather.gov: **Conditional supporting candidate for airport weather context**; storage, derived-use, display and redistribution rights remain unresolved.

D2-C is complete as an individual evaluation batch. The local probe/analyzer outputs remain local and are not committed. This does not close Stage C, approve production integration, select the final air portfolio or pre-empt D3/D4. D2-D is the next individual-evaluation batch.

## 10. Official references

1. [AviationWeather.gov Data API](https://aviationweather.gov/data/api/)
2. [Aviation Weather Center product information](https://www.connect.aviationweather.gov/help/data/)
3. [OurAirports open-data downloads and terms](https://ourairports.com/data/)
4. [OurAirports dataset data dictionary](https://ourairports.com/help/data-dictionary.html)
5. [Stage C AviationWeather.gov evidence](../../stage-c/reports/aviationweather.md)
6. [Stage C OurAirports evidence](../../stage-c/reports/ourairports.md)
7. [D1 evidence consolidation](../d1-evidence-consolidation.md)
