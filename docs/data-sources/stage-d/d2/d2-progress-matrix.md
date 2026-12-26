# Stage D2 — Progress Matrix

**Branch:** `phase-2/source-feasibility`  
**D2 endpoint:** D2-D. **D2-E omitted. D5 deferred.**  
**Pilot:** Chennai Port and Kamarajar Port remain separate.

| Batch | Source | Existing evidence entering D2 | D2 action | Status |
|---|---|---|---|---|
| D2-A | Open-Meteo Marine | Two four-request Stage C batches; HTTP 200 and immediate-repeat checks | Compare existing hourly snapshots offline at common future timestamps; review forecast semantics, grid offsets, missingness and terms | Package prepared; awaiting local analysis |
| D2-A | IMF PortWatch | Nine bounded requests completed; Chennai and Kamarajar daily series sampled | Reconcile identity, IDs, field quality, sample dates, estimated-data semantics and rights; no new extraction | Package prepared; awaiting local analysis |
| D2-A | IPA vessel-position | Six requests; five dated PDFs parsed; berth/anchorage counts reconciled | Review as-on vs listing dates, gaps, port row coverage, count semantics and rights | Package prepared; awaiting local analysis |
| D2-A | Ministry monthly cargo | Three requests; two PDFs parsed; corrected quality gate passed | Review month/period, separate port totals, table reconciliation, commodity-table scope and parser diagnostics | Package prepared; awaiting local analysis |
| D2-A | IMD Marine Products | 26 offline tests passed; live probe made zero requests and failed closed on authorization gate | Documentation-only evaluation; current access, quota, timestamp and reuse questions remain | No live requests; provider clarification needed |
| D2-B | OSM / Geofabrik | Stage C network extract and data checks completed | Assess topology, coverage, road classes, sparse HGV tags and ODbL | Not started |
| D2-B | Reclaim.city | Bounded live retrieval and 36 offline tests completed | Assess MTC bus-speed proxy limits, pilot coverage and synthetic freight augmentation | Not started |
| D2-B | Mappls World Traffic | Five requests; estimated flow; no measured traffic; incident feed unavailable | Assess estimated-data gaps, time/segment identity and retention/rights | Not started |
| D2-C | AviationWeather.gov | Initial VOMM METAR/TAF screen completed | Assess observation vs forecast, station coverage, fields, cadence and terms | Not started |
| D2-C | OurAirports | Four reference CSVs validated | Assess airport/surface reference value, identifier quality, freshness and public-domain status | Not started |
| D2-D | GDACS | Bounded event sample and spatial/temporal audit completed | Assess hazard relevance, completeness cap, timestamp semantics and local value | Not started |
| D2-D | USGS Mineral Commodity Summaries 2026 | Dataset parsed; target rows and offline tests validated | Assess annual material-supply context, granularity, estimates and CC0 conditions | Not started |
| D2-D | UN/LOCODE | Global/India dataset parsed; terms/coordinate limits documented | Assess identifier and matching value, coordinate gaps and data-specific reuse terms | Not started |

## D2-A completion rule

D2-A is complete only after all five sources have individually reviewed evidence and written evaluations. A passing offline test or shared analyzer run does not automatically pass any source. Rights/access gates remain explicit. D2-A does not select the final maritime portfolio; D3 and D4 do that.
