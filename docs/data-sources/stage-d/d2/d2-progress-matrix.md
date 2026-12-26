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
| D2-B | OSM / Geofabrik | Stage C network extract and data checks completed | Assess topology, coverage, road classes, sparse HGV tags and ODbL | Not started |
| D2-B | Reclaim.city | Bounded live retrieval and 36 offline tests completed | Assess MTC bus-speed proxy limits, pilot coverage and synthetic freight augmentation | Not started |
| D2-B | Mappls World Traffic | Five requests; estimated flow; no measured traffic; incident feed unavailable | Assess estimated-data gaps, time/segment identity and retention/rights | Not started |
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

## D2-A completion rule

All five sources now have individually reviewed evidence and written evaluations. A passing offline test or shared analyzer run does not automatically pass a source. Rights/access gates remain explicit. D2-A does not select the final maritime portfolio; D3 and D4 do that.
