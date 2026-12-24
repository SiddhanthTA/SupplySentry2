# Stage C — Progress Matrix

**Last updated:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage status:** Approved to proceed; first local experiment prepared; no current Stage C user-run results received.

## Status interpretation

The maximum evidence state at Stage C entry is `DOCUMENTATION_VERIFIED` based on the Stage B2 reports. Open-Meteo has separate historical project experiment evidence (2,112 measurements); that evidence is not relabelled as a new Stage C run. The result column remains `NOT RUN` until reproducible current output is reviewed.

| # | Source | Role | Transport mode | Access / dependency | Current evidence state | Retrieval / parsing / quality | Freshness / coverage focus | Rights gate | Stage C result / next action |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | IMF PortWatch | Operational context | Maritime | Public ArcGIS-style service documented | DOCUMENTATION_VERIFIED | NOT RUN | Chennai and Kamarajar separate port IDs; latest daily rows; date lag | Systematic retrieval, storage, derived use and display need confirmation | NOT RUN — test port reference and small daily sample after Batch 1 |
| 2 | Open-Meteo Marine | Model forecast context | Maritime | Public free API; no key for eligible use | DOCUMENTATION_VERIFIED; historical pre-Stage C tests recorded separately | Stage C retrieval/parsing/quality NOT RUN | Chennai/Kamarajar grid offsets, nulls, forecast valid times, model metadata | Free service is non-commercial; CC BY 4.0 attribution; intended demo/use must fit terms | PREPARED — run Batch 1A script and inspect actual output |
| 3 | IMD Marine Products | Official warning context | Maritime | Access/approval or IP allow-list may be required | DOCUMENTATION_VERIFIED | NOT RUN | Port/sea-area coverage, issue/validity times, bulletin format | Automated use and reuse need confirmation; do not bypass access | BLOCKED PENDING ACCESS PREFLIGHT |
| 4 | TomTom Orbis Traffic v2 | Road flow/incidents | Road | User-owned API key; free tier only | DOCUMENTATION_VERIFIED | NOT RUN | Chennai approach roads, segment geometry, incident/flow timestamps | No billing, paid credits or upgrade; key stays local | NOT RUN — proceed only if free-tier key is available |
| 5 | AviationWeather.gov | Aviation weather context | Air | Public machine-to-machine API documented | DOCUMENTATION_VERIFIED | NOT RUN | VOMM METAR/TAF coverage, observation/issue/validity times | Use limited requests and custom User-Agent; weather is not flight status | NOT RUN — Batch 1B |
| 6 | GDACS | Multi-hazard discovery | Cross-mode | Documented public API | DOCUMENTATION_VERIFIED | NOT RUN | Event geography, dates, updates and alert levels | Preserve source attribution/disclaimer; alert is not damage proof | NOT RUN — Batch 1B |
| 7 | IPA vessel-position reports | Aggregate port snapshot | Maritime | Public dated PDF reports; no API confirmed | DOCUMENTATION_VERIFIED | NOT RUN | Report continuity; separate Chennai/Kamarajar rows; counts at berth/anchorage | Automated download/storage/reuse still to be checked | NOT RUN — Batch 2 |
| 8 | OSM via Geofabrik | Road/facility reference | Road / multimodal infrastructure | Regional file download | DOCUMENTATION_VERIFIED | NOT RUN | Pilot-area roads, access tags, topology and geometry | ODbL attribution/share-alike implications | NOT RUN — Batch 1C |
| 9 | UN/LOCODE | Multimodal location identifiers | Maritime / road / air | Release download | DOCUMENTATION_VERIFIED | NOT RUN | Chennai, Kamarajar/Ennore and selected transport-place IDs/coordinates | Confirm edition and current distribution terms | NOT RUN — Batch 1C |
| 10 | NGA World Port Index | Port reference attributes | Maritime | Dataset download route documented | DOCUMENTATION_VERIFIED | NOT RUN | Port IDs, coordinates, attributes and overlap with UN/LOCODE | Confirm current terms and edition | NOT RUN — Batch 1C / Batch 2 dependency |
| 11 | OurAirports | Airport reference | Air | Public CSV download route | DOCUMENTATION_VERIFIED | NOT RUN | VOMM/MAA identifiers, coordinates, runway/reference completeness | Verify licence and field provenance | NOT RUN — Batch 1C |
| 12 | Ministry of Ports monthly cargo statistics | Aggregate benchmark | Maritime | Public reports / possible data export | DOCUMENTATION_VERIFIED | NOT RUN | Chennai and Kamarajar separately; periods, categories, units and lag | Check report reuse and automated extraction terms | NOT RUN — Batch 4 |
| 13 | UN Comtrade | International trade benchmark | Cross-mode supply context | Public/free API; bounded query | DOCUMENTATION_VERIFIED | NOT RUN | Partner/product/year coverage, HS versions, units, latest period | Free-tier limits; no Premium purchase | NOT RUN — Batch 4 |
| 14 | USGS Mineral Commodity Summaries 2026 | Mineral benchmark | Cross-mode supply context | Official publication/download | DOCUMENTATION_VERIFIED | NOT RUN | Selected minerals, country coverage, reporting years and units | Confirm 2026 release and third-party material notes | NOT RUN — Batch 4 |
| 15 | USGS Earthquake Feeds | Conditional comparator to GDACS | Cross-mode hazard | Public GeoJSON feed documented | DOCUMENTATION_VERIFIED | NOT RUN | Matched event window, IDs, coordinates, magnitude/depth, duplicates and unique events | Preserve source attribution and semantics | CONDITIONAL — Batch 5 only if GDACS comparison gap exists |

## Initial batch plan

| Batch | Sources | State |
|---|---|---|
| 1A | Open-Meteo Marine | Script prepared; local run pending |
| 1B | AviationWeather.gov, GDACS | Not started |
| 1C | OSM/Geofabrik, UN/LOCODE, NGA WPI, OurAirports | Not started |
| 2 | IMF PortWatch, IMD Marine Products, IPA reports | Not started; access/rights gates apply |
| 3 | TomTom Orbis Traffic v2 | Not started; free-key gate |
| 4 | Ministry of Ports, UN Comtrade, USGS MCS 2026 | Not started |
| 5 | USGS Earthquake Feeds versus GDACS | Conditional; not started |

## Decisions and update log

- **2026-12-24:** Stage C approved by the user in the continuation handoff. This supersedes the historical Stage B2 "awaiting approval" status; it does not alter the historical Stage B records.
- **2026-12-24:** Confirmed 14 validation sources plus one conditional earthquake comparator. Google News RSS remains on hold and UKMTO remains access-gated.
- **2026-12-24:** Open-Meteo Marine selected for Batch 1A because historical project experiments recorded 2,112 measurements and current documentation supports a bounded, no-key test. Its earlier test results are historical evidence, not a new Stage C outcome.
- **2026-12-24:** Current Open-Meteo Marine documentation is internally inconsistent: overview text says up to 16 days, while the `forecast_days` parameter definition lists 0–8 days. The effective maximum remains unresolved; the first experiment requests three days, within both statements.
- **Pending:** Update individual source rows only from actual user-run outputs, dated endpoint observations and terms evidence. No source is approved for integration.
