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
| D2-B | OSM / Geofabrik | Stage C extract integrity-verified; 288,514 pilot highway ways; 2,388,052/2,388,052 way-node references resolved; 274,961 analyzer-defined vehicle-road-class candidates | Reused local artifacts; reviewed classes, tags, HGV/access missingness, assets and port-reference proximity | **Evaluated — Core candidate for static road reference** |
| D2-B | Reclaim.city | Stage C: 263 unique road IDs, with Chennai's local 250-feature cap reached. D2-B follow-up: 524 Chennai and 14 Kamarajar features; both HTTP 200, valid geometry and unique IDs | 19 probe tests and 12 analyzer tests passed; two bounded requests; offline analysis; bus semantics, freshness and separate port coverage evaluated | **Evaluated — Supporting candidate; contextual bus-speed signal only** |
| D2-B | Mappls World Traffic | Prior Stage C: five HTTP 200 requests; estimated flow samples only; 25 samples per port; no road IDs/item timestamps; incident feed unavailable; Cache-Control absent | Reused prior user-supplied terminal evidence; no new requests; assessed utility and retention constraints | **Evaluated — Deferred pending access/retention and better signal identity** |
| D2-C | AviationWeather.gov | Stage C VOMM METAR/TAF sample (`20261224T123358Z`); D2-C live run `20261227T131032Z`, 12/12 requests parsed across six airports; VOMM timestamps advanced | Individual evaluation completed; METAR/TAF schema, coarse freshness, bounded coverage, weather-risk relevance and unresolved retention/redistribution terms documented | **Evaluated — Conditional supporting candidate for weather context** |
| D2-C | OurAirports | Four Stage C CSVs revalidated; all row counts and SHA-256 hashes match; six airport crosswalks and landing-surface links reconciled; no duplicate IDs or unresolved links | Individual evaluation completed; static airport identity, code matching, geography and landing-surface reference value/limitations documented | **Evaluated — Strong candidate for static air reference data** |
| D2-D | GDACS | Two saved 100-record pages; 200-event schema/time/proximity audit; both pages reached configured page size | Offline reconciliation of event CSV against audit summary; no repeat API request | **Preparation committed — awaiting offline validation** |
| D2-D | USGS Mineral Commodity Summaries 2026 | Official CSV downloaded and hashed; 1.0.1 parser tests previously passed; optional XML request returned HTTP 502 | Re-verify source CSV hash and reparse with current Stage C v1.0.1 parser; no repeat download | **Preparation committed — awaiting offline validation** |
| D2-D | UN/LOCODE | Official pre-release ZIP downloaded with recorded SHA-256/CRC; global/India CSV analysis completed | Re-verify archive SHA-256/CRC and reconcile pilot candidate rows; no refresh download | **Preparation committed — awaiting offline validation** |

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

## D2-B completion record

D2-B individual evaluations are documented in [D2-B Road Source Individual Practical Evaluations](batch-b-evaluation.md), with the coordinated [D2-B Road Batch Plan and Runbook](batch-b-road-plan.md).

Accepted user-run validation (Python 3.12):
- `test_probe_reclaim_city_d2b.py`: **19 passed**
- `test_analyze_d2b_road.py`: **12 passed**
- Total: **31 passed**
- Reclaim follow-up run: `20261226T150749Z`; exactly two sequential GET requests; both HTTP 200; 524 Chennai features and 14 Kamarajar features; neither reached the configured 5,000 query limit.
- Analyzer run: `20261226T150808Z`; all required input groups found; offline analysis completed with zero network requests and zero database connections.

D2-B outcomes:
- OSM/Geofabrik: **Core candidate** for static road reference; HGV/access coverage and port-gate connectivity remain major limitations.
- Reclaim.city: **Supporting candidate** for observed MTC bus-speed context only; not freight-truck speeds; Kamarajar coverage is weak.
- Mappls World Traffic: **Deferred**; existing evidence showed estimated samples without road-segment IDs/item timestamps, unavailable incidents and no Cache-Control on tested responses.

D2-B is complete as an **individual evaluation batch**, not as a final road-source selection. D3/D4 remain separate. No Stage C closure or production integration is implied.

## D2-A completion rule

All five D2-A sources have individually reviewed evidence and written evaluations. A passing offline test or shared analyzer run does not automatically pass every source. Rights/access gates remain explicit. D2-A does not select the final maritime portfolio; D3 and D4 do that.

## D2-C completion record

D2-C individual evaluations are documented in [D2-C Air Individual Source Evaluations](air-individual-source-evaluations.md), with the completed [D2-C Air Source Batch Plan and Runbook](batch-c-air-plan.md).

Accepted user-run validation (Python 3.12):
- Offline D2-C regression suites: **36 passed**.
- AviationWeather probe run `20261227T131032Z`: **12/12** planned sequential requests made; all 12 returned HTTP 200, valid JSON, one record and the expected station ID; zero 204 no-data results, missing results, mismatches or errors; no early stop.
- Offline analyzer run `20261227T131227Z`: both source inputs found; no missing inputs or errors; zero network requests and zero database connections.
- OurAirports: all four Stage C CSV row counts and SHA-256 hashes matched; no duplicate airport IDs/idents or landing-surface IDs; no unresolved country/region codes; no blank or unresolved landing-surface foreign keys; no dual-key disagreements; all six selected airport crosswalks and landing-surface links reconciled.
- AviationWeather: METAR/TAF coverage validated at VOMM, VABB, VOVZ, VOVI, VECC and VOCI; VOMM observation/issue timestamps advanced qualitatively versus Stage C.

D2-C outcomes:
- OurAirports: **Strong candidate** for static airport identity, code crosswalk, coordinates and landing-surface reference. Not live operational truth.
- AviationWeather.gov: **Conditional supporting candidate** for airport weather context. Storage, derived-use, display and redistribution rights remain unresolved; weather is not flight/cargo operations evidence.

D2-C is complete as an **individual evaluation batch**. No production integration approval is implied. Local run outputs remain uncommitted/ignored. Stage C remains formally open; D3/D4 remain separate. D2-D is the next individual-evaluation batch.

## D2-D preparation record

The [D2-D Cross-mode Batch Plan and Runbook](batch-d-cross-mode-plan.md) and offline analyzer/test files are committed. The package reuses the three existing Stage C snapshots and makes no provider requests or database connections.

Files:
- `experiments/source-probes/stage-d/analyze_d2d_cross_mode.py`
- `experiments/source-probes/stage-d/test_analyze_d2d_cross_mode.py`

User-run validation is pending. D2-D cannot be marked evaluated until the analyzer output is reviewed and individual source evaluations are documented. Stage C remains open; D3 and D4 remain separate.
