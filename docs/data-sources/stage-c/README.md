# Stage C — Practical Source Feasibility Experiments

**Research date:** 2026-12-25  
**Branch:** `phase-2/source-feasibility`  
**Status:** **USER-APPROVED BOUNDED TESTING RECORDED; PER-SOURCE EVIDENCE MATRIX UPDATED 2026-12-26; FORMAL STAGE C CLOSE-OUT PENDING; ACCESS/RIGHTS GATES REMAIN OPEN; NO SOURCE APPROVED FOR INTEGRATION**
**Portfolio:** 14 validation items + 1 conditional comparator  
**Working pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Fallback:** Mumbai–JNPA / Navi Mumbai

## D1 evidence handoff

The consolidated source-by-source evidence baseline is now documented in [Stage D1 — Evidence Consolidation](../stage-d/d1-evidence-consolidation.md). The [current progress matrix](stage-c-progress-matrix.md) and final dated sections in individual source reports supersede older interim/pending notes retained below as an audit trail. Stage C is not declared formally closed by this handoff.

## Purpose and boundary

Stage C tests whether the sources selected at the end of Stage B can actually provide useful, correctly structured, geographically relevant, sufficiently fresh and permitted data for SupplySentry2.

The current continuation handoff explicitly records the user's approval to begin Stage C. This satisfies the review/approval gate written in the historical Stage B completion document. That historical document remains a record of the Stage B handoff; it must not be read as the current Stage C status.

Stage C is **research and isolated feasibility testing only**. It does not implement production connectors, production database tables, the four agents, LLM workflows, the dashboard or simulations. No source is approved for production integration merely because its endpoint works.

## Controlling project requirements

The authoritative MASTER PROJECT INSTRUCTIONS require maritime, road and air transport. Rail is not a mandatory mode. The project retains four specialist agents. The source portfolio must be small and complementary, and the evidence chain must keep source facts, extracted interpretations and simulated outcomes separate.

## Current Stage C portfolio

The authorised validation portfolio is:

### Operational and context sources (7)

1. IMF PortWatch — aggregate port-activity context.
2. Open-Meteo Marine — model-based wave, swell and current forecasts.
3. IMD Marine Products — official Indian marine warnings and bulletins; access-gated.
4. Road traffic alternatives — TomTom deselected; Reclaim.city bounded MTC bus-speed test complete (conditional proxy); Mappls bounded estimated-traffic test complete (conditional context only); ArcGIS test remains permission-gated. GCC/OSM, Chennai trajectories and IHMCL remain separate exploratory alternatives.
5. AviationWeather.gov — aviation weather, especially METAR/TAF; not flight status.
6. GDACS — multi-hazard event discovery.
7. Indian Ports Association vessel-position reports — dated aggregate port snapshots, not vessel tracking.

### Reference datasets (4)

8. OpenStreetMap through one suitable Geofabrik regional extract — road/facility geometry, with ODbL obligations.
9. UN/LOCODE — multimodal location identifiers.
10. NGA World Port Index — port reference attributes and crosswalk validation.
11. OurAirports — airport reference data.

### Benchmarks (3)

12. Ministry of Ports monthly cargo statistics — aggregate port/cargo context.
13. UN Comtrade — country/partner/commodity trade statistics.
14. USGS Mineral Commodity Summaries 2026 — annual mineral supply-context data.

### Conditional comparator (1)

15. USGS Earthquake Feeds — test only as a comparison against GDACS; retain only if it contributes material additional value.

Google News RSS remains on hold pending a rights/automated-use clarification. UKMTO remains access-gated. Neither has been silently added to the authorised automated Stage C portfolio.

## Research records

- [Stage C experiment plan](stage-c-experiment-plan.md)
- [USGS Earthquake / ComCat comparator report](reports/usgs-earthquake-feeds.md)
- [Road traffic alternatives comparison](reports/road-traffic-alternatives.md)
- [TomTom traffic source report (deselected)](reports/tomtom-traffic.md)
- [UN Comtrade access and rights report](reports/un-comtrade.md)
- [Stage C progress matrix](stage-c-progress-matrix.md)
- [Reclaim.city Chennai traffic Stage C probe and report](reports/reclaim-city-traffic.md)
- [Mappls World traffic Stage C probe and report](reports/mappls-traffic.md)
- [ArcGIS Traffic Map Service Stage C probe and report](reports/arcgis-traffic-service.md)
- [Open-Meteo Marine Stage C report](reports/open-meteo-marine.md)
- [AviationWeather.gov Stage C report](reports/aviationweather.md)
- [GDACS Stage C report](reports/gdacs.md)
- [Geofabrik / OpenStreetMap Stage C test plan and user-run results](reports/geofabrik-osm.md)
- [UN/LOCODE Stage C validation report](reports/unlocode.md)
- [NGA World Port Index Stage C test plan](reports/nga-world-port-index.md)
- [OurAirports Stage C validation plan](reports/ourairports.md)
- [IMF PortWatch Stage C validation plan](reports/imf-portwatch.md)
- [IPA vessel-position Stage C validation plan](reports/ipa-vessel-position.md)
- [Ministry monthly Major Ports cargo Stage C report and test plan](reports/ministry-ports-monthly-cargo.md)
- [USGS Mineral Commodity Summaries 2026 Stage C report and test plan](reports/usgs-mcs-2026.md)
- [IMD Marine Products access preflight](reports/imd-marine-products.md)
- [Stage B2 candidate reconciliation matrix](../stage-b2/candidate-reconciliation-matrix.md)
- [Stage B2 access and usage-rights register](../stage-b2/access-and-usage-rights-register.md)
- [Stage B2 candidate report index](../stage-b2/candidate-reports/README.md)

## Evidence lifecycle

Use the following states without skipping levels:

1. `CANDIDATE_ONLY`
2. `DOCUMENTATION_VERIFIED`
3. `ENDPOINT_TESTED`
4. `RESPONSE_PARSED`
5. `DATA_QUALITY_CHECKED`
6. `USAGE_TERMS_REVIEWED`
7. `APPROVED_FOR_INTEGRATION`

The initial Stage C baseline is documentation-verified from Stage B2. Historical experiments are recorded separately and do not automatically count as a reproducible Stage C result. At the start of Stage C, no source has reached `APPROVED_FOR_INTEGRATION`.

## Batch sequence

- **Batch 1A — Open-Meteo Marine:** first controlled local test, two separate pilot-port reference points, three forecast days and a small set of wave/current variables.
- **Batch 1B — AviationWeather.gov and GDACS:** VOMM METAR/TAF endpoint and structure screen passed. GDACS bounded endpoint, parsing, two-page pagination, spatial and temporal/schema audits are complete for the 200 saved records. All 200 event IDs were unique; no required fields, timestamp parse or calendar-window anomalies, or invalid coordinates were found. One optional country label was missing; all three timestamp fields were timezone-naive, so timezone semantics remain unresolved. No point was inside the pilot box or within 250 km of either port. Both pages reached the 100-record cap, so full query completeness remains unknown. Detail-geometry and snapshot requests were not warranted for this remote sample; reuse rights remain conditional. No integration approval.
- **Batch 1C — public reference files, one source at a time:** OSM via Geofabrik's Southern Zone PBF has completed its user-run bounded technical screen. The 536.27 MiB download passed MD5 verification and the full PBF parsed; the pilot contained 288,514 highway ways with all 2,388,052 way-node references resolved. Retain it as a static road-network/reference candidate, not as a live-traffic feed or a standalone HGV eligibility source. Access/HGV attributes are sparse, port way/relation geometries were not assembled in the asset CSV, and ODbL intended-use review remains open. See the [Geofabrik / OSM Stage C report](reports/geofabrik-osm.md).

UN/LOCODE's user-run batch `20261225T064619Z` is complete. The 13.26 MB UNECE pre-release ZIP passed CRC validation and its three CSV parts parsed into 116,476 global location rows. India coverage was 1,341 rows / 1,339 unique codes, 44 candidate name matches and 911 parseable coordinates. Retain it as a conditional multimodal location-reference candidate, not terminal-level geocoding. Missing coordinates, duplicate/change records, historical statuses and unresolved dataset-specific usage terms are documented in the [UN/LOCODE Stage C validation report](reports/unlocode.md). The probe's metadata/status/IATA/duplicate handling has been refined from the review; no second download is required.

NGA World Port Index is deferred, not rejected. The publication CSV endpoint returned HTTP 503 (`20261225T070837Z`); the official ArcGIS Feature Service then failed with `WinError 10054` using `urllib` (`20261225T072038Z`) and a 12-second read timeout using `requests` (`20261225T072742Z`). No WPI records were retrieved, so data quality and pilot coverage remain unassessed. Repeated retries are paused. WPI's potential incremental value is port-specific reference attributes such as depths, vessel limits, facilities, pilotage and VTS beyond UN/LOCODE/OSM, not live operations. Revisit only if a concrete gap remains after evaluating the core sources. See the [NGA WPI Stage C report](reports/nga-world-port-index.md).
- **Batch 2 — maritime and port sources, one source at a time:** IMF PortWatch's bounded user-run technical screen is complete with a conditional pass for weekly aggregate/historical port context; systematic-use rights remain open. IPA's five-report bounded user-run probe is complete with a conditional technical pass; recurring-use and third-party-content rights remain open. IMD's access preflight is complete: the current v1 Port Warning, Sea Area Bulletin and Coastal Bulletin routes are documented, but authentication/approval, quotas and reuse terms are not. No endpoint request was made. IMD is blocked pending provider clarification; see the [IMD access preflight](reports/imd-marine-products.md).
- **Batch 3 — road traffic:** TomTom is fully deselected; no Batch evaluation activation or inventory request is planned. Reclaim.city probe v1.0.0 was user-run on 2026-12-26: all 8/8 requests returned HTTP 200 and parsed. The two MTC speed queries returned 250 Chennai Port and 13 Kamarajar Port LineStrings (263 distinct road IDs); Chennai reached the 250-feature cap. Both active-alert queries returned zero; 30-day history returned one marginal Chennai Port record (4,799.9 m from the reference point) and zero Kamarajar records. The live retrieval/parser screen passed, but overall coverage/data quality remains conditional: the Kamarajar features are all near the outer query radius, Chennai completeness is unknown, source speed data were about 9m48s old, and the city-summary response was not captured by the compact parser. The 36-test suite initially had one test assertion error (wrong plan field path), now corrected in v1.0.1; rerun the offline suite only. See [Reclaim.city Stage C report](reports/reclaim-city-traffic.md) and [Road Traffic Alternatives report](reports/road-traffic-alternatives.md). GCC centerline KML versus the already-tested OSM graph, SPT/Technion trajectory research and IHMCL ATCC remain separate follow-ups.
- **Batch 4 — benchmarks:** Ministry of Ports v1.1.1 user retest `20261225T115506Z` completed with 3/3 successful GETs and the configured quality gate PASS; an alternative-layout duplicate-label diagnostic remains to interpret and rights review is open. UN Comtrade's bounded probe and nine offline tests are prepared; live automated retrieval is gated pending written permission/provider clarification. USGS MCS 2026 user-run retrieval `20261225T122542Z` completed: catalog/item/CSV requests returned HTTP 200; the 8,886-row CSV parsed and yielded 817 target rows across six mineral groups with no duplicate candidate keys. The original parser flagged 15 blank-unit rows, but inspection of the uploaded full CSV and selected subset confirmed all 817 target rows have all required dimensions; the 15 qualitative unitless price rows are unrelated Gemstones/Stone (Dimension) records. Parser v1.0.1 now scopes the required-dimension gate to target rows and preserves full-export missingness as a diagnostic. Optional XML metadata returned HTTP 502 and was not retried. The updated v1.0.1 offline regression suite passed 13/13 tests. Do not repeat the live four-request probe just for this parser correction.
- **Batch 5 — conditional USGS / GDACS comparison:** the ComCat probe v1.0.1 was user-run on 2026-12-26 after the **25/25 offline tests passed** and `--show-plan` confirmed zero requests. Run `20261226T071009Z` made two GETs: both port-specific queries returned HTTP 200 with valid empty GeoJSON FeatureCollections (0 features each), no warnings/errors and no cap reached. No event-detail requests were needed. The saved GDACS comparison contained 200 records / 182 earthquakes and zero events within 250 km of either port; USGS likewise returned zero for both ports in the matched 2026-12-10 through 2026-12-24 UTC window. This is a technical pass but no incremental local coverage for this sample. It does not prove that the area has no earthquakes in other periods. Do not promote ComCat to integration on this result.

Batch preparation may cover up to 2–3 independent sources at a time when useful. Each source keeps its own probe script, report and output folder. User execution remains sequential: run one source probe at a time, then review that source's complete terminal output and summary before running the next. Do not combine unrelated datasets into one mega-script, and do not rerun checks that have already passed. Keep access-gated sources out of a runnable batch until their prerequisites are satisfied.



## Open-Meteo second bounded batch — 2026-12-26

The user reran `probe_open_meteo_marine.py` (v1.1.0) on 2026-12-26; local run directory: `data/source-experiments/stage-c/open-meteo-marine/run_20261226T104431Z`. All four requests returned HTTP 200 and parsed. Each port returned 72 hourly timestamps (71 future timestamps); the two immediate responses per port had identical grid coordinates and zero changed values across all eight variables at 72 common timestamps. This reconfirms retrieval and immediate-repeat consistency only. It does not establish forecast refresh since the 2026-12-24 batch. Compare the two local runs' hourly CSV/JSON values at overlapping UTC valid timestamps before closing the refresh question. Keep raw outputs local and uncommitted. See the [Open-Meteo Marine Stage C report](reports/open-meteo-marine.md).

## Open-Meteo forecast-horizon documentation note

The current official Marine API page contains conflicting horizon statements: its overview text says up to 16 days, while the `forecast_days` parameter definition lists a range of 0–8 days. The effective maximum is therefore **unresolved from the page alone**. Batch 1A requests three days, which is within both statements. Record the actual endpoint behaviour and do not rely on an extended horizon until the provider documentation is clarified.

## First local experiment

The first experiment uses the standalone script:

`experiments/source-probes/stage-c/probe_open_meteo_marine.py`

Run it from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_open_meteo_marine.py
~~~

Version 1.1 uses Python's standard library only. It makes two bounded requests per location (four total) to check short-term repeatability, uses `forecast_hours=72`, classifies genuinely future hourly timestamps, stops on HTTP 401/403/429, saves exact successful response bodies with SHA-256 hashes, and does not require an API key, create an account, enable billing or modify the project database.

The script saves raw responses, a combined hourly CSV and a compact summary (including repeat comparisons) locally under:

`data/source-experiments/stage-c/open-meteo-marine/`

That output directory is excluded by .gitignore. Do not commit raw experiment outputs. Share the terminal summary and the generated summary.json with the research conversation; do not paste credentials.


## Ministry of Ports monthly Major Ports cargo experiment

The bounded probe is:

experiments/source-probes/stage-c/probe_ministry_ports_monthly_cargo.py

Install the pinned PDF text-extraction dependency for Python 3.12:

~~~powershell
py -3.12 -m pip install -r .\experiments\source-probes\stage-c\requirements-ministry-ports.txt
~~~

Run the offline parser regression tests first:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_ministry_ports_monthly_cargo.py
~~~

Then run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ministry_ports_monthly_cargo.py
~~~

The probe makes at most three sequential GET requests: one official TRW publication-index request and downloads of the two latest distinct monthly Major Ports PDFs. It selects reports dynamically from the index; it does not download Non-Major Ports reports, paginate, scrape the archive, retry, use OCR or modify the database.

Version 1.1.1 handles the actual PDF text layouts. Plain mode carries a port label across its three category rows; layout mode reads the vertically merged label from the three-row group. It parses Container TEUs independently from Container Tonnes, gives TEU counts TEU-specific field names and an explicit unit marker, and handles the split Food Grains label. It selects the extraction mode using completeness and reconciliation checks, not raw row counts alone.

The fail-closed quality gate requires all 42 port detail rows, all three aggregate rows, separate Chennai and Kamarajar rows, 24/24 Table 1 hierarchy and authority reconciliation checks, all expected Table 2 labels and a passing commodity-tonnage reconciliation. A failed gate is recorded in summary.json, appears as a warning and returns a non-zero exit code.

The first user-run test retrieved the index and both PDFs successfully, but the original parser did not extract complete tables. The corrected parser logic was replayed offline against the four extracted-text variants from that run and recovered all expected rows and reconciliations. This replay does not replace the committed-script rerun. See the [Ministry monthly cargo Stage C report](reports/ministry-ports-monthly-cargo.md) for the first-run results and correction details.

Output is saved under data/source-experiments/stage-c/ministry-ports-monthly-cargo/ (or a folder supplied using --output-dir). It contains summary.json, the two downloaded PDFs and extracted text. Keep all outputs local and do not commit them. Share the complete terminal output and summary.json for review; attach a PDF only if the corrected probe flags extraction or table-parsing problems.

## UN Comtrade Stage C experiment

The dedicated probe is experiments/source-probes/stage-c/probe_un_comtrade.py; offline regression tests are experiments/source-probes/stage-c/test_un_comtrade.py.

The probe defaults to a no-network plan display because the current UN Comtrade licence agreement broadly restricts automated browsing/downloading without prior written permission. The public no-key API preview is documented, but the terms question is not resolved by endpoint availability. Do not enable live mode until written authorization or explicit provider clarification permits this exact automated API use.

From the repository root in Windows PowerShell, run the offline suite and plan display:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_un_comtrade.py
py -3.12 .\experiments\source-probes\stage-c\probe_un_comtrade.py --show-plan
~~~

Expected: nine tests pass and the plan reports zero network requests. If, and only if, the necessary written permission/provider clarification has been obtained, the live command is:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_un_comtrade.py --run-live --confirm-authorized-api-use
~~~

The live design is at most 11 sequential GETs: one annual release lookup and one product preview for each of ten candidate HS6 headings. It uses India annual imports and the no-key public preview only. It makes no retries, pagination, account/key use, Premium calls or bulk downloads; it stops on 401/403/429. The confirmation flag is an attestation, not permission. It saves only a compact summary.json; do not commit local outputs. See the [UN Comtrade Stage C report](reports/un-comtrade.md) for codes, data-quality checks and limitations.


## USGS MCS 2026 local experiment

The bounded user-run retrieval `20261225T122542Z` completed. The official ScienceBase item and `MCS2026_Commodities_Data.csv` were retrieved successfully; the attached XML metadata request returned HTTP 502. The 8,886-row, 12-column CSV produced 817 selected rows across lithium, nickel, cobalt, graphite, copper and rare earths. All six groups have country-level world-production/reserves rows, but the rare-earth country table is aggregated; individual magnet elements such as neodymium, praseodymium, dysprosium and terbium do not have separate country-level world production tables in this file.

The uploaded CSV inspection showed that all 817 selected rows have all nine required dimensions. The 15 empty `Unit` cells in the complete export belong only to qualitative price rows in the unrelated Gemstones and Stone (Dimension) chapters. The probe's parser has therefore been corrected in v1.0.1 to gate on missing dimensions in selected target rows and retain full-export missingness as a diagnostic. Two regression tests were added.

Run the updated offline suite from the repository root:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_usgs_mcs_2026.py
~~~

The user subsequently ran the updated v1.0.1 suite: **13/13 tests passed**. **Do not rerun the live probe just to test this parser-only correction.** The existing run output is local under `data/source-experiments/stage-c/usgs-mcs-2026/run_20261225T122542Z/`; do not commit downloaded data or generated outputs. See the [USGS MCS 2026 report](reports/usgs-mcs-2026.md) for request logs, source scope, country coverage and interpretation limits.



## USGS Earthquake / ComCat local comparator experiment

The dedicated probe is `experiments/source-probes/stage-c/probe_usgs_earthquake_feeds.py`; its offline suite is `experiments/source-probes/stage-c/test_usgs_earthquake_feeds.py`.

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_usgs_earthquake_feeds.py
py -3.12 .\experiments\source-probes\stage-c\probe_usgs_earthquake_feeds.py --show-plan
~~~

The offline suite contains 25 tests and makes no network requests. The user ran it successfully: 25/25 passed. The plan display also makes no requests and was run successfully. The plan display also makes no requests. The official query route is `https://earthquake.usgs.gov/fdsnws/event/1/query`; the probe uses the documented `format=geojson`, `eventtype=earthquake`, `maxradiuskm`, UTC `starttime`/`endtime`, `orderby=time`, `limit=1000` and `nodata=204` parameters. After both are reviewed, run the bounded live probe:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_usgs_earthquake_feeds.py
~~~

The probe makes at most four sequential GETs: two custom ComCat GeoJSON queries over the same fixed GDACS comparison window, one 250 km circle around Chennai Port and one around Kamarajar Port, plus at most two event-detail documents if relevant events are returned. A 1,000-result cap or failed/invalid query marks the USGS result set incomplete instead of producing a no-event conclusion. The user-run experiment returned valid empty GeoJSON for both port queries; this run is complete and should not be repeated for the same period. See the recorded result in `reports/usgs-earthquake-feeds.md`. It uses no key/account, retries, pagination, paid access or database changes. The existing GDACS two-page files are read locally; no new GDACS request is made. The probe records epicentre distances but does not infer seismic impact or disruption.

Output is saved under `data/source-experiments/stage-c/usgs-earthquake-feeds/` and must remain local/uncommitted. Share the complete terminal output and generated `summary.json` for review. See the [USGS Earthquake / ComCat comparator report](reports/usgs-earthquake-feeds.md) for the fixed window, API field semantics, checks and decision criteria.


## Interpretation rules

- HTTP 200 is only retrieval evidence, not proof of usefulness.
- Forecast valid time, retrieval time and model-generation metadata must remain separate.
- A marine forecast is not a direct observation, warning, closure or confirmed delay.
- Keep requested coordinates and returned model-grid coordinates separately.
- Chennai Port and Kamarajar Port are separate locations. Do not merge them.
- A missing value remains missing; do not interpolate or invent it during source validation.
- Aggregate port counts and cargo statistics are not individual vessel or shipment records.
- Public availability is not, by itself, permission for automated collection, storage, derived use, display or redistribution.
- A 401/403 access response is a stop-and-document result, not a reason to bypass controls. A 429 means stop requests to that provider and respect the limit.
- No account, credentials, paid usage or source approval will be assumed.

## Change control

All Stage C research changes remain on `phase-2/source-feasibility`. Preserve Stage A and Stage B records, use incremental commits and do not create a pull request or merge into `main` unless requested.


## AviationWeather.gov local experiment

The bounded VOMM probe is:

`experiments/source-probes/stage-c/probe_aviationweather.py`

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_aviationweather.py
~~~

It makes one METAR and one TAF request for VOMM, uses the documented `/api/site` route and JSON format, sets a custom User-Agent, uses a 30-second timeout, makes no automatic retries, and stops after 401/403/429. Raw responses and a compact summary are saved under `data/source-experiments/stage-c/aviationweather/`, which is excluded from Git. Do not commit local outputs.


## GDACS local experiment

The bounded multi-hazard GeoJSON probe is:

`experiments/source-probes/stage-c/probe_gdacs.py`

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_gdacs.py
~~~

It makes one 14-day search request for earthquakes, tropical cyclones and floods at red/orange/green alert levels. The user-run test on 2026-12-24 returned HTTP 200 and a valid GeoJSON FeatureCollection with 100 Point features (90 EQ, 9 FL, 1 TC; 99 Green, 1 Orange) and zero duplicate event IDs within the page. The response reached the documented 100-record cap, so the full search may be incomplete. Zero point coordinates were inside the coarse Chennai–Ennore–Kamarajar box on this page; this is not a no-impact conclusion. The pagination follow-up returned HTTP 200 on both pages, with 100 distinct event IDs per page and zero overlap (200 distinct IDs total). Both pages reached the cap, so the full result count remains unknown. The two-page probe is `experiments/source-probes/stage-c/probe_gdacs_pagination.py`. Do not repeat the first-page or pagination probes. The remaining GDACS checks are grouped into one final batch: offline spatial + temporal/schema audit of the 200 saved events, at most three selected detail/geometry-link inspections if relevant events are found, and a single later snapshot re-request only if needed to clarify update semantics. Rights are reviewed separately. The complete checklist is in the [GDACS Stage C report](reports/gdacs.md).

The next step is offline analysis of the saved raw responses, without another API call. Run:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\analyze_gdacs_pilot_proximity.py --run-dir .\data\source-experiments\stage-c\gdacs-pagination\run_20261224T125127Z
~~~

This reports coarse bounding-box matches and straight-line proximity of event points/geometry vertices to the two pilot ports. It is not a hazard-impact or exposure calculation. The raw inputs and output summary/CSV stay local under `data/source-experiments/stage-c/` and are excluded from Git. Review the [GDACS Stage C report](reports/gdacs.md). Do not interpret model-based alerts as confirmed transport disruption.


## OurAirports local reference-data experiment

The standalone OurAirports probe is:

`experiments/source-probes/stage-c/probe_ourairports.py`

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ourairports.py
~~~

The probe downloads four official UTF-8 CSV snapshots once each (airports, runways, countries and regions), records HTTP/file metadata and SHA-256 hashes, then checks schema, India coverage, airport identifiers, coordinates, code collisions, country/region crosswalks and runway foreign-key/data completeness. It includes Chennai VOMM, Mumbai VABB, Visakhapatnam VOVZ, Kolkata VECC and Cochin VOCI as bounded reference checks. Requests are sequential, with a 45-second timeout, a per-file size cap and no automatic retries. No key, account, pip installation or database is required.

**User-run batch `20261225T100403Z` is complete.** All four CSVs returned HTTP 200 and parsed; the uploaded files' SHA-256 hashes matched the generated summary. The result is a conditional technical pass for a static airport/landing-surface reference layer. India coverage, the VOMM/MAA crosswalk, runway references and the separate INS Dega VOVZ / Bhogapuram VOVI/VTZ records are documented in the [OurAirports report](reports/ourairports.md). The probe was corrected after review to suppress its Python docstring SyntaxWarning and distinguish the two Visakhapatnam airports. No rerun is needed for the completed screen. The command remains available for a future snapshot; keep outputs local and do not commit them.


## IMF PortWatch local experiment

The user-run bounded screen `20261225T102714Z` is complete: nine successful requests; distinct Chennai and Kamarajar Port IDs; 2,909 daily rows reported for each; oldest-row date 2019-01-01; latest sampled date 2026-12-18; five consecutive latest rows per port. Retain as a conditional weekly aggregate/historical context candidate only. The latest observation was seven days old at retrieval, and the IMF systematic/bulk-use permission question remains open. See the [completed Stage C report](reports/imf-portwatch.md) for field-level caveats and reconciliation results.

The dedicated single-source probe is:

`experiments/source-probes/stage-c/probe_imf_portwatch.py`

Run it from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_imf_portwatch.py
~~~

The probe checks the current PortWatch port-reference layer and daily activity table, searches only Indian Chennai/Madras/Kamarajar/Ennore-name candidates, then retrieves a count, oldest record and up to five latest daily rows for at most three candidate Port IDs. It makes at most 12 sequential GET requests, has no automatic retries, and does not bulk-download the historical series. An Ennore-only name is explicitly kept as an identity-review candidate, not automatically treated as Kamarajar Port.

The compact output is saved under `data/source-experiments/stage-c/imf-portwatch/` (or a folder supplied with `--output-dir`). It contains `summary.json` only; do not commit the experiment output. Share the complete terminal output and summary for review. The older Stage B2 multi-source `probe_pilot_region.ps1` and generic `probe_public_sources.ps1` are not the probes to run for this Stage C task. See the [IMF PortWatch Stage C report](reports/imf-portwatch.md).


## IPA vessel-position reports local experiment

A dedicated Stage C probe is prepared:

`experiments/source-probes/stage-c/probe_ipa_vessel_position.py`

Install the pinned PDF text-extraction dependency for Python 3.12:

~~~powershell
py -3.12 -m pip install -r .\experiments\source-probes\stage-c\requirements-ipa.txt
~~~

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ipa_vessel_position.py
~~~

The probe fetches the official reports index once and downloads at most five distinct dated PDFs, for a maximum of six sequential GET requests. It records the report `as on` date separately from the index listing date; saves original PDFs locally; checks PDF signatures, hashes and page counts; and extracts the text table using `pypdf` in layout/plain modes. It compares Chennai and Kamarajar berth/anchorage counts and remarks, inspects all expected port labels and the published TOTAL row, and reports date gaps and listing delays. No OCR, retries, pagination, bulk archive download or database changes are performed.

Output is saved under `data/source-experiments/stage-c/ipa-vessel-position/` (or a folder supplied using `--output-dir`). It contains `summary.json` and a `pdfs/` folder. Keep these outputs local and do not commit the downloaded reports. Share the complete terminal output and summary for review. See the [IPA Stage C report](reports/ipa-vessel-position.md).

**User-run batch `20261225T105042Z` is complete.** Six sequential GETs succeeded (one index and five PDFs). All five one-page PDFs were parsed with no errors; Chennai and Kamarajar were separately present in every report; all 13 expected port rows parsed in both layout and plain modes; and all berth/anchorage totals matched. The report sequence was 24, 23, 22, 21 and 18 December, with two missing calendar dates between 21 and 18 December and listing delays of 0–4 days. Result: conditional technical pass for dated aggregate queue context only. Recurring automated-use and third-party-content rights remain open. Do not rerun this completed screen or commit its raw outputs; see the updated [IPA Stage C report](reports/ipa-vessel-position.md).


### IMD Marine Products — bounded probe prepared (2026-12-25)

- Three official v1 marine routes documented: Port Warning, Sea Area Bulletin and Coastal Bulletin.
- Probe and 26 offline tests committed. User-run test result: 26/26 passed on Python 3.12.10.
- User-run plan mode made zero requests. Default probe run `20261225T130035Z` correctly stopped at `BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED` with 0/3 requests and no errors. This verifies the probe's fail-closed safeguard only, not the IMD endpoints.
- Live access gate remains open. The probe requires explicit provider confirmation for the current v1 routes and this limited academic test; it makes zero requests by default and never saves raw response bodies or credential values.
- See [IMD Marine Products report](reports/imd-marine-products.md).


## Road traffic source decision — 2026-12-26

TomTom is **DESELECTED**. The Orbis v2 authentication request returned HTTP 401 in two independent clients; the exact entitlement cause remains unknown. Historical Traffic Stats/Batch products were reviewed from documentation, but no historical API result or Batch sample was retrieved and Chennai coverage was not established.

The user ran the Batch offline suite (13/13 passed) and `--show-plan` (zero network requests). This verifies only the local probe and plan. No Batch evaluation was activated, no `--inventory` request was made, and no data was downloaded or parsed. The prepared scripts/tests remain for traceability only; do not continue TomTom evaluation.

The [Road Traffic Alternatives report](reports/road-traffic-alternatives.md) evaluates:
- **Reclaim.city:** documented Chennai MTC bus-derived road speeds and Greater Chennai Traffic Police alerts. First alternative to validate; bus speeds are a proxy, not general-vehicle or truck speeds. The provider's own bus-speed aggregates are CC BY 4.0; raw AVL positions and police posts retain source-owner restrictions.
- **GCC Chennai road-centerline KML + existing OSM/Geofabrik:** static network geometry only. OSM is ODbL; compare GCC coverage and graph connectivity without repeating the completed OSM import.
- **SPT and Technion/Zenodo Chennai trajectories:** finite research captures for offline model development only; not live feeds or demonstrated port-approach coverage. Confirm exact files, metadata and rights before use.
- **IHMCL ATCC:** potential official class-based traffic counts; station-level Chennai/port coverage, sample access and reuse terms remain unconfirmed.
- **IUDX and PeMS:** catalogue/access enquiry and external benchmark options respectively, not confirmed Chennai live traffic data.

Reclaim.city's bounded live speed/alert endpoint requests were user-run in `20261226T074158Z`; all eight requests returned HTTP 200. The measured bus-speed sample is useful but not integration-ready: Chennai hit the 250-feature cap, Kamarajar returned 13 near-edge roads, active alerts were empty and history supplied one marginal Chennai record. The city summary parser captured no documented aggregate fields. The 36-test assertion was corrected in v1.0.1 and offline retest is pending. Both-port corridor relevance and police-alert reuse rights must be evaluated before any integration.

## Reclaim.city local Stage C experiment

The dedicated package is:

- Probe: `experiments/source-probes/stage-c/probe_reclaim_city_traffic.py`
- Offline suite: `experiments/source-probes/stage-c/test_reclaim_city_traffic.py`
- Methodology and rights report: [Reclaim.city Stage C report](reports/reclaim-city-traffic.md)

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_reclaim_city_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py --show-plan
py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py
~~~

The offline suite contains 36 tests and makes no network requests; the first user run had one incorrect plan-field assertion, corrected in v1.0.1. Rerun the test command only. Plan mode makes zero requests. The live v1.0.0 run is complete (8/8 HTTP 200) and need not be repeated. The probe has a maximum of eight sequential GETs, no retries, no pagination and no database changes. It does not call the traffic hotspots or camera endpoints because the current Chennai catalogue marks those datasets unavailable.

Output is saved locally under `data/source-experiments/stage-c/reclaim-city-traffic/run_<UTC timestamp>/`. Keep it uncommitted. Share the complete terminal output, `summary.json`, and `bus_speeds.csv` if generated. Raw alert content, alert IDs and source-post URLs are not written. Raw bus-speed GeoJSON is retained with CC BY 4.0 attribution.



## Mappls World traffic — documentation screen and bounded probe prepared

- Probe: `experiments/source-probes/stage-c/probe_mappls_traffic.py`
- Offline suite: `experiments/source-probes/stage-c/test_mappls_traffic.py`
- Report: [Mappls World Traffic](reports/mappls-traffic.md)
- The probe makes at most five sequential requests: one coverage check, then flow and incident checks separately for Chennai Port and Kamarajar Port.
- Flow results are classified as measured live, stale measured, estimated/modelled, scheduled or unavailable. Do not treat an estimated value as an observation.
- The probe writes no response or derived records because the documented flow and incident endpoints set no Cache-Control header. It requires `MAPPLS_WORLD_API_KEY` and an explicit transient-test terms confirmation for live mode.
- No provider request has been made. Run the offline tests and `--show-plan` first. Do not treat the test as integration approval; retention/analytics/display rights need written clarification.

## ArcGIS Traffic Map Service — documentation screen and permission-gated probe prepared

- Probe: `experiments/source-probes/stage-c/probe_arcgis_traffic.py`
- Offline suite: `experiments/source-probes/stage-c/test_arcgis_traffic.py`
- Report: [ArcGIS Traffic Map Service](reports/arcgis-traffic-service.md)
- Planned maximum: three sequential requests (MapServer metadata and one identify request for each port area), using Asia Pacific layer IDs 42, 43, 48 and 63. India duplicate layer IDs 34/35 are not used.
- The ArcGIS Location Platform Agreement has restrictions on benchmarking, extraction and use of Resultant Output. Live mode is blocked unless written Esri permission, analytical-use rights and billing review are all confirmed. A token alone is not permission.
- No provider request has been made. Run offline tests and `--show-plan` only unless the documented permissions have been obtained.


## Stage C evidence reconciliation update — 2026-12-26

This dated update supersedes earlier interim status statements in this README where they conflict with the current progress matrix and source reports:

- Reclaim.city live retrieval remains the 8/8 HTTP 200 run; its corrected v1.0.1 offline suite was subsequently rerun and passed 36/36. The bounded test package is complete, while the source remains a conditional MTC bus-speed proxy.
- Mappls World replacement-key probe subsequently completed all five bounded requests with HTTP 200. It returned estimated traffic only; it is not a measured-live feed and rights prevent retention/integration absent written clarification.
- ArcGIS offline tests passed 14/14, but no live request was made because written permission, analytical-use rights and billing review remain prerequisites.
- TomTom remains deselected. No historical Traffic Stats / Batch sample or Chennai traffic coverage result was obtained.
- Ministry monthly cargo's final user retest is recorded in the current progress matrix and appended to its source report; the alternative-layout duplicate-label diagnostic remains open.
- USGS MCS 2026's updated v1.0.1 offline regression suite passed 13/13; the optional XML metadata request remains HTTP 502.

Use the [Stage C progress matrix](stage-c-progress-matrix.md) and [Stage D1 evidence consolidation](../stage-d/d1-evidence-consolidation.md) as the reconciled navigation points. This update does not itself close Stage C or approve any source for production integration.
