# D2-C — Air Individual Source Evaluations

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Batch:** D2-C — Air  
**Evidence runs:** AviationWeather.gov `20261227T131032Z`; offline analyzer `20261227T131227Z`; OurAirports Stage C snapshot `20261225T100403Z`  
**Status:** **INDIVIDUAL EVALUATION COMPLETE; outcomes provisional until D3/D4**

## 1. Executive conclusion

D2-C evaluated two complementary but non-interchangeable air-data candidates:

| Source | D2-C disposition | Intended role |
|---|---|---|
| OurAirports | **Strong candidate for static reference data** | Airport identity, airport codes, coordinates, country/region relationships and landing-surface reference |
| AviationWeather.gov | **Conditional supporting candidate** | Airport-level METAR observations and TAF forecasts as weather-risk context |

The bounded experiment and offline analysis completed without missing inputs or analyzer errors. The AviationWeather probe completed all 12 planned requests; all 12 returned HTTP 200 with one valid record and the expected station identifier. The OurAirports analyzer parsed all four existing Stage C CSV snapshots, matched their recorded row counts and SHA-256 hashes, and found no selected-airport crosswalk or landing-surface foreign-key inconsistencies.

These outcomes establish technical feasibility for the tested tasks. They do not approve production integration. AviationWeather.gov's storage, derived-use, display and redistribution terms remain unresolved from the provider documentation reviewed. OurAirports is public-domain reference data but is community-maintained and carries no accuracy or fitness guarantee.

## 2. Evidence and execution record

### 2.1 User-run validation

- D2-C offline regression suites: **36 tests passed** in the user's Python 3.12 environment.
- AviationWeather live probe: run `20261227T131032Z`; 12 planned and 12 made; sequential; no early stop; no retries.
- Analyzer: run `20261227T131227Z`; zero network requests; zero database connections; both source inputs found; no errors.
- Analysis reused existing Stage C OurAirports files and Stage C AviationWeather VOMM baseline. No source download was repeated.
- The probe retained technical diagnostics, field-presence metadata and coarse freshness only. Raw response bodies and actual weather values were not retained.

Offline test success validates the scripts' local behaviour. The live probe and analyzer results provide the source-specific evidence below; they do not prove continuous service reliability or permission to reuse provider data.

## 3. OurAirports evaluation

### 3.1 Snapshot integrity and scale

The analyzer parsed and verified all four Stage C CSVs:

| Dataset | Rows | Columns | SHA-256 | Row count |
|---|---:|---:|---|---|
| `airports.csv` | 86,601 | 19 | Match | Match |
| `runways.csv` | 49,959 | 20 | Match | Match |
| `countries.csv` | 249 | 6 | Match | Match |
| `regions.csv` | 3,989 | 8 | Match | Match |

All four actual SHA-256 digests matched the Stage C summary. All four parsed row counts matched the recorded counts. This verifies that the local D2 analysis used the same Stage C snapshots, rather than silently substituting or altering the inputs.

India's snapshot contains 661 airport/facility rows with coordinates, 183 with an ICAO code and 165 with an IATA code. These are facility-record counts, **not** counts of commercial airports. The 300 India rows in `runways.csv` are landing-surface records, not necessarily conventional runways.

Global duplicate checks found zero duplicate airport `id` values, zero duplicate `ident` values and zero duplicate landing-surface IDs. Country and region crosswalks had no unresolved codes.

### 3.2 Selected-airport crosswalk and linkage

All six selected facilities matched exactly one airport record. The landing-surface references agreed through both `airport_ref` and `airport_ident` for every selected facility.

| Facility | Matched airport identifier | IATA | Landing surfaces |
|---|---|---|---:|
| Chennai International Airport | VOMM | MAA | 2 |
| Chhatrapati Shivaji Maharaj International Airport | VABB | BOM | 2 |
| Visakhapatnam Airport / INS Dega | VEVZ record; ICAO/GPS VOVZ | — | 2 |
| Bhogapuram / Alluri Sitarama Raju International Airport | VOVI | VTZ | 1 |
| Netaji Subhas Chandra Bose International Airport | VECC | CCU | 2 |
| Cochin International Airport | VOCI | COK | 1 |

Aggregate linkage checks:
- Blank `airport_ref`: 0.
- Blank `airport_ident`: 0.
- Unresolved `airport_ref`: 0.
- Unresolved `airport_ident`: 0.
- `airport_ref` versus `airport_ident` disagreements: 0.
- Duplicate landing-surface IDs: 0.
- Selected facilities with matching landing-surface ID sets through both keys: 6/6.

**Identifier caveat:** the INS Dega record's `ident` is `VEVZ`, while its `icao_code` and `gps_code` are `VOVZ`. It was correctly matched through the ICAO/GPS fields. Airport matching must not rely on `ident` alone. Preserve the matched field and source identifier in any future crosswalk.

The analyzer also confirmed separate record groups for INS Dega (VOVZ) and Bhogapuram (VOVI / IATA VTZ), with no overlapping internal airport record IDs. Do not merge these facilities merely because they serve the wider Visakhapatnam region.

### 3.3 Semantics and limitations

OurAirports is suitable for:
- Airport identity and code crosswalks.
- Airport coordinates and administrative geography.
- Static landing-surface attributes and airport-to-surface relationships.
- Reference joins for other air-related datasets.

It is not suitable for:
- Live airport or runway operating status.
- Current runway closure or restriction confirmation.
- Flight schedules, movements, delays or cancellations.
- Cargo throughput, handling capacity or shipment status.

Each `runways.csv` row represents a landing surface and may describe a runway, helipad or waterway. Surface labels are not a controlled vocabulary. The `closed` field is a static reference attribute, not a live closure signal. The known CSV `closed` versus dictionary `closed_airport` naming difference is documentation drift and should not be treated as automatic file corruption.

The publisher describes the datasets as public domain and updated nightly, but provides no guarantee of accuracy or fitness for use. A file update timestamp does not prove that each individual facility record was recently surveyed.

### 3.4 D2 disposition

**Strong candidate for the static air-network reference layer.** The source passed the specific D2-C integrity, crosswalk and linkage checks. Retain it as a reference-data candidate, with source provenance and validation timestamps. Do not use it as operational truth.

## 4. AviationWeather.gov evaluation

### 4.1 Bounded live request results

Probe run `20261227T131032Z` made 12 sequential requests: six stations × METAR and TAF. All 12 returned HTTP 200, valid JSON, exactly one parsed record, and a returned station identifier matching the requested ICAO code.

| Airport | ICAO | METAR | TAF |
|---|---|---|---|
| Chennai International | VOMM | 200; 1 record | 200; 1 record |
| Mumbai International | VABB | 200; 1 record | 200; 1 record |
| INS Dega | VOVZ | 200; 1 record | 200; 1 record |
| Bhogapuram | VOVI | 200; 1 record | 200; 1 record |
| Kolkata International | VECC | 200; 1 record | 200; 1 record |
| Cochin International | VOCI | 200; 1 record | 200; 1 record |
| **Total** | **6 stations** | **6/6 parsed** | **6/6 parsed** |

Overall: 12/12 requests attempted; 12/12 parsed HTTP 200 results; zero HTTP 204 no-data responses; zero missing request results; zero unexpected results; zero station-ID mismatches; zero recorded errors; no early stop.

Observed request duration ranged from approximately 2.746 to 9.064 seconds. This is a single bounded sample, not a latency or availability service-level measurement.

### 4.2 Schema and temporal evidence

All six METAR records contained an observation timestamp, a coordinate pair and the expected core weather-field presence: altimeter, clouds, dew point, flight category, temperature, visibility, wind direction and wind speed. The observation freshness bucket was under one hour for the sampled records.

All six TAF records contained an issue timestamp, validity start and end, and forecast-segment time fields. The observed TAF issue-time freshness bucket was 1–3 hours. The number of forecast segments varied by station (two to six in this sample).

METAR observation time, TAF issue time, TAF validity interval and retrieval time are distinct concepts. Do not compare or store them as one generic timestamp. Field presence and segment counts establish schema availability, not forecast accuracy.

### 4.3 VOMM cross-run comparison

For VOMM, both the METAR observation timestamp and TAF issue timestamp had advanced relative to the Stage C run `20261224T123358Z`. The D2 run's freshness buckets were under one hour for METAR and 1–3 hours for TAF.

This is qualitative evidence of timestamp progression only. Exact provider timestamps and weather values were not retained. It is not evidence of forecast skill, continuous availability, or repeatability at the five non-VOMM airports.

### 4.4 Supply-chain relevance and unsupported inferences

METAR and TAF can provide useful airport-level weather context for risk monitoring. Observed and forecast visibility, wind, cloud and weather conditions may support a weather-risk indicator when interpreted with appropriate thresholds, timestamps and uncertainty.

They do **not** independently establish:
- Flight delay or cancellation.
- Aircraft movement or flight availability.
- Airport closure or runway restriction.
- NOTAM status.
- Cargo handling suspension or cargo disruption.
- Whether a particular shipment is affected.

Treat this source as a weather-context signal. Any operational disruption conclusion requires separate operational evidence and corroboration.

### 4.5 Access, retention and reuse gate

The bounded probe used documented production `/api/site` routes, one station per request, sequential pacing, a 30-second timeout, a 2 MiB response cap, no automatic retries, and stop-on-401/403/429 behaviour. The run completed without triggering a stop condition.

The reviewed API documentation describes machine-to-machine access and technical request guidance, but did not settle the project's rights to persist provider weather values, create derived analytics, display them publicly or redistribute them. The explicit local probe confirmation is not provider permission.

Accordingly, the experiment retained only technical request diagnostics, station identifiers, record counts, field-presence/schema metadata, coarse freshness buckets and qualitative VOMM timestamp progression. It did not retain raw provider response bodies, actual weather values, exact provider timestamps, station coordinates or station names.

Before any production persistence, derived use, dashboard display or redistribution, the project must review applicable provider terms and obtain any required permission. Do not interpret successful HTTP responses as a data licence.

### 4.6 D2 disposition

**Conditional supporting candidate for airport weather context.** The six-airport METAR/TAF technical coverage check passed. The source remains conditional because the evidence is one snapshot and storage/derived-use/display/redistribution rights are unresolved. Do not use it as a flight-operations or cargo-status feed.

## 5. Complementary value within the air mode

The two sources provide different building blocks:
- OurAirports answers **which facility is this, where is it, and what static landing-surface references are associated with it?**
- AviationWeather.gov answers **what weather observation or forecast is currently available for this identified station?**

OurAirports can support stable airport-code and geospatial joins for AviationWeather station identifiers. AviationWeather contributes a changing environmental context that OurAirports cannot provide. Neither source supplies flight operations or cargo movement. This complementarity is an observation for D3, not a final combined-source recommendation.

## 6. Remaining limitations and follow-up gates

D2-C's planned technical validation and individual evaluation are complete. The following are recorded limitations or later decision gates, not missing D2-C experiment deliverables:

1. AviationWeather.gov data persistence, derived-use, display and redistribution terms require review before implementation.
2. The one-run six-airport sample does not establish long-term availability, repeatability or latency.
3. Only VOMM has a prior Stage C sample for timestamp progression comparison.
4. METAR/TAF do not establish flight operations, airport closure or cargo disruption.
5. OurAirports is static community-maintained reference data, not authoritative operational truth; its records can be incomplete or stale.
6. OurAirports airport matching must support multiple code fields, particularly the VOVZ/VEVZ identifier discrepancy.
7. Landing-surface rows must not be blindly labelled conventional runways or interpreted as live status.

No additional D2-C live requests or downloads are justified by the current evidence. A repeat run should be triggered only if a material question remains for D3/D4 or a provider permission decision requires new evidence.

## 7. Final D2-C batch decision

D2-C is **complete as an individual source-evaluation batch**.

- OurAirports: **Strong static-reference candidate**.
- AviationWeather.gov: **Conditional supporting weather-context candidate**.
- D2-C technical tests, bounded probe, offline analyzer, evidence review, source-specific evaluations and progress documentation: **complete**.
- Production integration approval: **not granted**.
- D3 source-combination analysis and D4 final portfolio selection: **not started by this evaluation**.
- Stage C: **not formally closed**.
- D2-D: next remaining individual-evaluation batch.

## 8. Evidence artifacts

User-run local outputs (kept out of Git):
- AviationWeather probe run: `20261227T131032Z`.
- Offline analyzer run: `20261227T131227Z`.
- Analyzer summary and six CSV outputs: source evidence, airport reference crosswalk, landing-surface summary, weather station coverage, weather schema diagnostics and VOMM cross-run comparison.
- Regression tests: 36 passed.

Committed D2-C research artifacts:
- `experiments/source-probes/stage-d/probe_aviationweather_d2c.py`
- `experiments/source-probes/stage-d/test_probe_aviationweather_d2c.py`
- `experiments/source-probes/stage-d/analyze_d2c_air.py`
- `experiments/source-probes/stage-d/test_analyze_d2c_air.py`
- `docs/data-sources/stage-d/d2/batch-c-air-plan.md`
- `docs/data-sources/stage-d/d2/air-individual-source-evaluations.md`
- `docs/data-sources/stage-d/d2/d2-progress-matrix.md`

## 9. Official source references

1. [AviationWeather.gov Data API](https://aviationweather.gov/data/api/)
2. [Aviation Weather Center product information](https://www.connect.aviationweather.gov/help/data/)
3. [OurAirports open-data downloads and terms](https://ourairports.com/data/)
4. [OurAirports data dictionary](https://ourairports.com/help/data-dictionary.html)
5. [Stage C AviationWeather evidence](../../stage-c/reports/aviationweather.md)
6. [Stage C OurAirports evidence](../../stage-c/reports/ourairports.md)
7. [D1 evidence consolidation](../d1-evidence-consolidation.md)
