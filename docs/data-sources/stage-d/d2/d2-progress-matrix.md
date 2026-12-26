# Stage D2 — Progress Matrix

**Branch:** `phase-2/source-feasibility`  
**D2 endpoint:** D2-D. **D2-E omitted. D5 deferred.**  
**Pilot:** Chennai Port and Kamarajar Port remain separate.

| Batch | Source | Existing evidence entering D2 | D2 action | Status |
|---|---|---|---|---|
| D2-A | Open-Meteo Marine | Two four-request Stage C batches; HTTP 200 and immediate-repeat checks; two forecast snapshots compared at common future timestamps | Individual evaluation completed; forecast semantics, variables, grid offsets, terms and accuracy limitations documented | **Evaluated — Conditional candidate** |
| D2-A | IMF PortWatch | Nine bounded requests; Chennai `port235` and Kamarajar `port534`; 2,909 reported daily records each; five latest rows per port inspected | Identity correction verified in analyzer v1.2.4; sample field quality, date coverage, estimate semantics and rights documented | **Evaluated — Conditional candidate** |
| D2-A | IPA vessel-position | Six requests; five dated PDFs parsed; 13/13 port rows per report; berth/anchorage totals reconciled | As-on/listing dates, lag, gaps, separate port counts, parser checks and reuse limits documented | **Evaluated — Supporting candidate; reuse rights conditional** |
| D2-A | Ministry monthly cargo | Three requests; two monthly PDFs; 42 port-detail rows and 21 commodity rows per report; November quality gate and reconciliation passed | Monthly port-level totals, all-major-port commodity scope, hierarchy, time bases and reuse limitations documented | **Evaluated — Supporting candidate; reuse rights conditional** |
| D2-A | IMD Marine Products | 26 offline tests passed; live probe made zero requests and failed closed on authorization gate | Documentation-only evaluation; current v1 access, quota, timestamps and reuse conditions recorded | **Evaluated — Conditional candidate; live access blocked** |
| D2-B | OSM / Geofabrik | Stage C network extract and data checks completed: 288,514 pilot highway ways; 2,388,052/2,388,052 way-node references resolved; 274,961 vehicle-road-class candidates | Reuse local summary/CSV; audit classes, tag density, HGV/access missingness, candidate assets and reference-point proximity; do not redownload PBF | **Prepared — awaiting user-run offline analysis** |
| D2-B | Reclaim.city | Eight Stage C HTTP 200 requests; 263 distinct road IDs; Chennai reached the project-side 250-feature cap; 36 Stage C offline tests passed | Reuse Stage C CSV/summary; plan two new speed-only requests at the documented 5,000 default limit; analyze bus metrics, query-circle overlap, freshness and coverage | **Prepared — awaiting 2-request follow-up and offline analysis** |
| D2-B | Mappls World Traffic | Five Stage C HTTP 200 requests; estimated flow only; 25 valid speed/location samples per port; no road IDs/item timestamps; incident feed unavailable; flow/incident Cache-Control absent | Carry forward the user-run Stage C terminal result with provenance; no new requests or response persistence | **Prepared — awaiting individual evaluation** |
| D2-C | AviationWeather.gov | Initial VOMM METAR/TAF screen completed | Assess observation vs forecast, station coverage, fields, cadence and terms | Not started |
| D2-C | OurAirports | Four reference CSVs validated | Assess airport/surface reference value, identifier quality, freshness and public-domain status | Not started |
| D2-D | GDACS | Bounded event sample and spatial/temporal audit completed | Assess hazard relevance, completeness cap, timestamp semantics and local value | Not started |
| D2-D | USGS Mineral Commodity Summaries 2026 | Dataset parsed; target rows and offline tests validated | Assess annual material-supply context, granularity, estimates and CC0 conditions | Not started |
| D2-D | UN/LOCODE | Global/India dataset parsed; terms/coordinate limits documented | Assess identifier and matching value, coordinate gaps and data-specific reuse terms | Not started |

## D2-A completion record

D2-A individual evaluations are documented in [D2-A Maritime Individual Source Evaluations](batch-a-evaluation.md).

Accepted offline analysis:
- Analyzer: `analyze_d2a_maritime.py`, version `1.2.4`
- Run ID: `20261226T143815Z`
- User-run offline tests: 10 passed
- Input groups: 4/4 found
- Missing inputs/errors: 0
- New network requests/database connections: 0/0

D2-A is complete as an **individual evaluation batch**, not as a final portfolio decision. D3/D4 remain separate. Open-Meteo and IMF remain conditional on terms; IPA and Ministry remain conditional on reuse rights; IMD remains live-access blocked. These are not production approvals.

## D2-B preparation record

The coordinated batch plan and scripts are documented in [D2-B Road Batch Plan and Runbook](batch-b-road-plan.md).

Prepared items:
- `probe_reclaim_city_d2b.py`: two sequential Reclaim.city bus-speed requests only, one per pilot port, explicit terms confirmation, no alert endpoints, no retries/pagination, no database connection.
- `analyze_d2b_road.py`: offline analysis of the existing OSM and Reclaim Stage C artifacts, optional new Reclaim result, and the prior Mappls terminal evidence note.
- Offline regression suites: `test_probe_reclaim_city_d2b.py` and `test_analyze_d2b_road.py`.

Preparation validation in the maintainer's test environment: Python compilation succeeded; 31 offline tests passed. This is not a user-run validation of the repository checkout and does not mark D2-B evaluations complete. New provider requests planned: **two Reclaim.city reads only**. OSM and Mappls are not re-probed.

D2-B remains open until the user runs the commands and supplies the terminal output plus analyzer summary for source-by-source review.

## D2-A completion rule

All five D2-A sources have individually reviewed evidence and written evaluations. A passing offline test or shared analyzer run does not automatically pass a source. Rights/access gates remain explicit. D2-A does not select the final maritime portfolio; D3 and D4 do that.