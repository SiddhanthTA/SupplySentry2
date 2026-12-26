# Stage C Source Report — Open-Meteo Marine

**Source:** Open-Meteo Marine API  
**Research date:** 2026-12-26  
**Branch:** `phase-2/source-feasibility`  
**B2 disposition:** ADVANCE — CORE STAGE C  
**Stage C status:** DOCUMENTATION VERIFIED; v1.0 and expanded v1.1.0 bounded local tests reviewed; two expanded v1.1.0 user-run batches completed (2026-12-24 and 2026-12-26); technical retrieval, completeness and immediate-repeat checks passed; cross-run forecast-value comparison and intended-use confirmation remain open  
**Current integration decision:** NOT APPROVED

## 1. Purpose in SupplySentry2

Open-Meteo Marine supplies numerical marine-model forecast information, including wave, swell, sea-level and ocean-current variables. Its proposed role is to provide quantitative marine-condition context at selected route or port-adjacent points.

It complements, rather than replaces:
- IMD marine warnings and bulletins, which provide official warning/advisory products;
- PortWatch, which provides aggregate port-activity context;
- UKMTO, which is a maritime-security advisory source and remains access-gated.

An Open-Meteo forecast is not a direct sensor observation, official warning, port closure, navigation restriction, vessel delay or confirmed supply-chain disruption.

## 2. Prior project evidence

The Stage B2 reassessment records historical project experiments:
- API investigation and variable checks;
- geographical and forecast-horizon checks;
- missing-data investigation;
- route-coverage checks;
- temporal-consistency checks;
- approximately **2,112 marine measurements fetched** in one earlier collection run.

This is meaningful historical evidence that the API was previously reachable and could return a substantial sample. It is not a new Stage C result. The original scripts and test environment must be inspected before claiming that those tests are directly reproducible today.

The current Stage C probe deliberately does not repeat the full historical experiment sequence. It checks a small current slice at the two distinct pilot-port reference locations.

## 3. Current official product findings

Official documentation checked on 2026-12-24:

- API endpoint: `https://marine-api.open-meteo.com/v1/marine`
- Hourly variables include wave height/direction/period, swell wave height/direction/period, ocean-current velocity and direction, sea-surface temperature and sea-level height.
- Ocean-current velocity is documented in km/h by default (other units may be requested); ocean-current direction is expressed as the direction the current flows toward.
- The current official page is internally inconsistent: its overview text says forecasts can extend up to **16 days**, while the `forecast_days` parameter definition lists a valid range of **0–8 days** and says up to 8 days are possible. The effective maximum is unresolved from the page alone.
- The current/tide products are modelled at approximately **0.08° (~8 km)** resolution. Coastal accuracy is limited; the provider explicitly says the data are not suitable for coastal navigation.
- The returned latitude/longitude represent the centre of the model grid cell used and may differ by several kilometres from the requested coordinates.
- The API supports a sea-grid selection option, which is used in the initial probe to avoid a land-grid selection for a coastal port reference.
- Model products have different resolutions, time steps, forecast lengths and update schedules. Do not assume all variables share a single model or refresh cycle.

### Documentation discrepancy

The earlier B2 report stated that the Marine API offered up to 16 forecast days. The current official page still contains overview text saying up to 16 days, but its `forecast_days` parameter reference lists 0–8 days. These statements conflict. This report does not declare either number to be the settled operational maximum. The Stage C probe requests three days, within both statements. The effective maximum should be confirmed through the live API's parameter validation or provider clarification before any longer horizon is used.

## 4. Access, cost and usage terms

The free API:
- does not require an API key for eligible non-commercial use;
- is limited to fewer than 10,000 calls/day, 5,000/hour and 600/minute;
- is restricted to non-commercial purposes;
- may be blocked if the service is misused;
- does not provide the same service entitlement as a paid API subscription.

The API data are offered under CC BY 4.0. Attribution must include appropriate credit, a link to the licence and an indication of changes. The current Marine documentation also asks users to attribute the model-data providers used, as well as Open-Meteo.

For this academic prototype, the free service appears potentially suitable only if the actual use remains within the provider's non-commercial definition. A public hosted demo, later commercial use or a change in project circumstances must be rechecked before relying on the free service. The data licence and the right to use the hosted free API are separate conditions.

No account, key, paid plan or billing action is required for the proposed bounded test. No paid usage is authorised.

## 5. Pilot coordinates used for the first bounded test

The test uses port reference coordinates, not berth-level or navigational positions:

| Location | Latitude | Longitude | Coordinate provenance |
|---|---:|---:|---|
| Chennai Port | 13.101205578857394 | 80.29677825324764 | Indian Ports Association port details |
| Kamarajar Port | 13.258333333333333 | 80.350000000000000 | Kamarajar Port Limited official document, converting 13°15′30″ N, 80°21′00″ E |

Chennai Port and Kamarajar Port are separate major ports. The probe does not create a third major-port entry for Ennore. The returned model-grid coordinate will be measured against each requested reference coordinate. If the API maps both locations to the same grid cell, that limitation will be reported instead of claiming two independently resolved marine locations.

## 6. Stage C bounded experiment

### Objective

Reproduce a small, current, local sample and check whether the API returns useful wave/current time series for the Chennai and Kamarajar port reference points.

### Request design

- Expanded validation probe: two requests per location (four requests total), with one immediate repeat for short-term consistency.
- A 72-hour forecast window using `forecast_hours` so the requested horizon is anchored to the current hour rather than midnight-based daily boundaries.
- Eight variables:
  - wave_height
  - wave_direction
  - wave_period
  - swell_wave_height
  - swell_wave_direction
  - swell_wave_period
  - ocean_current_velocity
  - ocean_current_direction
- timezone: UTC.
- timestamp format: ISO 8601.
- cell selection: sea.
- timeout: 35 seconds.
- automatic retries: none.
- Stop remaining requests after HTTP 401, 403 or 429.

The expanded probe uses Python's standard library only, makes at most two GET requests per location, stops on HTTP 401/403/429, and does not connect to the application's PostgreSQL database.

### Fields and checks

- HTTP status, content type, response bytes and request duration.
- UTC request-start and retrieval timestamps.
- JSON root keys and hourly object.
- Requested coordinates and returned grid-centre coordinates.
- Great-circle requested-to-grid offset.
- Timestamp count, parse validity, ordering, duplicates and observed time steps.
- Array lengths and null counts/percentages for every requested variable.
- Units and timezone metadata.
- Generation-time field and any model/run fields actually exposed in the response.
- Whether the two requested locations resolve to the same returned grid cell.

### Provisional screening rule

A location receives the script's `MEETS_INITIAL_SCREEN` flag only when:
- the JSON and hourly object parse;
- all selected variable arrays match the time-array length;
- timestamps parse, are ordered and are unique;
- returned grid coordinates are present;
- both wave_height and ocean_current_velocity have at least 80% non-null values.

The 80% threshold is a project screening target, not a provider guarantee or general scientific standard. A result below the threshold is flagged for review. It is not silently discarded, and a script flag does not equal integration approval.

## 7. Reproducibility

Script:
`experiments/source-probes/stage-c/probe_open_meteo_marine.py`

Run from repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_open_meteo_marine.py
~~~

The v1.1 script saves:
- the exact UTF-8 JSON response body for each successful request;
- a SHA-256 hash for each retained response;
- one combined hourly CSV, with a future-at-retrieval flag;
- one summary JSON containing inputs, timestamps, response metadata, data-quality metrics and per-location repeat comparisons.

Local output directory:
`data/source-experiments/stage-c/open-meteo-marine/`

The output directory is excluded by .gitignore. Raw response files should not be committed. The terminal summary and summary.json are sufficient for the first review.

## 8. Results

**First Stage C run (2026-12-24 12:09:54Z):**

- Chennai Port: HTTP 200; JSON and hourly object parsed; 19.91 seconds; requested-to-grid offset 8.876 km; initial screen passed.
- Kamarajar Port: HTTP 200; JSON and hourly object parsed; 26.295 seconds; requested-to-grid offset 4.590 km; initial screen passed.
- Both locations returned 72 hourly timestamps and eight selected variables. The shared hourly CSV contained 144 rows and 14 columns.
- No missing values were observed in the tested arrays; no duplicate `(location, valid_time)` pairs; timestamps were ordered.
- The returned grid points were distinct, approximately 18.532 km apart.
- The request included timestamps at or before retrieval time because the original script used a day-based horizon beginning at 00:00 UTC. At the recorded retrieval time, 59 of the 72 timestamps were strictly future; the rest must not be described as forecasts available after retrieval.
- No model-run timestamp was exposed. `generationtime_ms` is API response processing time, not forecast initialization time.

**First-run conclusion:** successful bounded retrieval, parsing and initial quality screen. It does not establish forecast accuracy, long-term freshness or model update reliability.

**Expanded v1.1.0 test (user-run 2026-12-24 12:26:12–12:26:15Z):**

- All four requests returned HTTP 200 and parsed as JSON with a valid hourly object. Response sizes were 4,412–4,414 bytes; request durations were 0.771–1.167 seconds.
- Each location returned 72 hourly timestamps, from 2026-12-24 12:00 UTC through 2026-12-27 11:00 UTC. All timestamps parsed, were chronological and unique; all eight variable arrays matched the 72-entry time array.
- Retrieval occurred during the 12:00 UTC hour. Therefore, only **71 of 72** timestamps per response were at or after the next UTC hour boundary (13:00 UTC). The 12:00 value is not counted as a future hour.
- Every selected variable had 72/72 numeric values (100% completeness) at both locations, with no null or non-numeric entries.
- Chennai returned grid centre 13.125, 80.375015, offset 8.876 km from the requested reference coordinate. Kamarajar returned 13.291664, 80.375015, offset 4.590 km. The two ports resolve to distinct grid cells.
- The immediate repeat for each port had the same 72 timestamps, unchanged grid centre and **zero changed values across all eight variables at all 72 common timestamps**.
- The raw JSON SHA-256 hashes differed between each pair of immediate responses, although the response byte counts within each pair were equal. The current comparison checks hourly timestamps, returned grid coordinates and selected hourly values; it does not compare every JSON field. The specific source of the raw hash differences is therefore **unknown**, and the full response bodies must not be described as identical.
- No model-run/initialization timestamp was exposed. The API's response-generation time must not be treated as the model-run time.

**Expanded-test conclusion:** technical retrieval, parsing, selected-field completeness, grid differentiation and immediate repeat consistency passed for this bounded sample. The test does not establish forecast accuracy, later model updates or long-term reliability.

**Remaining source-level checks:**
1. Compare the 2026-12-24 and 2026-12-26 local CSV/JSON outputs by location, variable and overlapping UTC valid timestamp. The second run's immediate repeats do not answer the cross-day refresh question.
2. Inspect the 2026-12-24 raw JSON bodies if the exact cause of their different SHA-256 hashes matters; preserve the distinction between selected hourly-field equality and full-payload equality.
3. Confirm the intended academic/demo use is within the provider's non-commercial free-service terms and implement required attribution before any public display.

**Project-specific usage decision:** PENDING confirmation that the actual academic/demo use remains within the provider's non-commercial free-service terms.


## 8A. Later user-run refresh attempt — 2026-12-26

The user ran the same v1.1.0 bounded probe again on 2026-12-26. Run directory:
`data/source-experiments/stage-c/open-meteo-marine/run_20261226T104431Z`

The supplied terminal output records:

- All four requests (two per port) returned HTTP 200 and parsed successfully as JSON with hourly data.
- Each response contained 72 timestamps, with 71 timestamps classified as future by the probe.
- Both ports retained the same returned grid coordinates across their immediate repeats:
  - Chennai: 13.125, 80.375015.
  - Kamarajar: 13.291664, 80.375015.
- For each port, all 72 timestamps were common between the two immediate responses. All eight selected variables had zero value changes across those 72 common timestamps.
- The script again explicitly labels this as immediate-repeat consistency only, not forecast accuracy or model-update reliability.

**Important distinction:** this second run confirms that the endpoint remained reachable and internally consistent across immediate repeats on 2026-12-26. It does **not** by itself establish that the forecast was refreshed since 2026-12-24. The user supplied the 2026-12-24 summary and the 2026-12-26 terminal output, but the 2026-12-26 `summary.json` / `hourly_samples.csv` and the two runs' aligned hourly values were not available for a cross-run value comparison in this report update. The cross-run comparison therefore remains pending.

### Cross-run comparison required to close the refresh question

Use the local files from both run directories, align records by location, variable and identical UTC valid timestamp, and compare values. The overlapping forecast window is the only fair comparison set. Report:
- number of overlapping timestamps per location;
- changed and unchanged values per variable;
- whether changes are concentrated in newly forecast periods or also affect previously overlapping valid times;
- any differences in returned grid coordinates or response metadata.

Do not interpret unchanged overlapping values as proof that the API failed to refresh: model update schedules vary, and the response does not expose a model initialization timestamp. Conversely, changed values demonstrate forecast revision, not forecast accuracy.

No raw JSON, CSV or other local experiment output was committed. This report records the user-provided terminal evidence only.


## 9. Preliminary assessment

**Recommendation:** retain Open-Meteo Marine in the Stage C core validation portfolio.

Reasons:
- distinct numeric marine forecast information;
- historical project evidence of a previous substantial retrieval;
- no-key bounded test path for eligible non-commercial use;
- meaningful complementarity with official warnings and aggregate port activity.

Important reasons not to overstate its role:
- model outputs are forecasts, not observations;
- current/tide resolution is approximately 8 km;
- coastal accuracy is limited;
- returned grid points can differ from requested locations;
- a grid cell does not represent a port berth, vessel or navigation channel;
- free service use is non-commercial and has rate limits;
- model issue/update metadata may not be exposed in every API response.

**Integration approval:** NOT APPROVED. Stage C must inspect actual local output, usage terms and source complementarity before Stage D/E.

## 10. Official references

- Open-Meteo Marine API documentation: https://open-meteo.com/en/docs/marine-weather-api
- Open-Meteo Terms of Use: https://open-meteo.com/en/terms
- Open-Meteo data licence: https://open-meteo.com/en/license
- Open-Meteo pricing and call-count details: https://open-meteo.com/en/pricing
- Indian Ports Association — Chennai Port details: https://ipa.org.in/port/9
- Kamarajar Port Limited official location document: https://kamarajarport.in/public/assets/docs/uploads/tender_file/1690355109_8cbda16a6c39565311dd.pdf
- Stage B2 reassessment: ../stage-b2/candidate-reports/21-open-meteo-marine.md
