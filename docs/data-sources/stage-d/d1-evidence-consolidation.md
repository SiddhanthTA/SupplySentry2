# Stage D1 — Stage C Evidence Consolidation

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Evidence cut-off:** 2026-12-26  
**Pilot region:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback region:** Mumbai–JNPA / Navi Mumbai  
**Mandatory transport modes:** Maritime, Road and Air  
**D1 state:** Evidence register consolidated from the current branch; source-report synchronization items remain open.

---

## 1. Purpose and boundary

D1 reconciles what Stage C actually established. It places the current source reports, progress matrix, experiment plan and official provider material into one traceable evidence register.

D1 is **not**:
- a numerical source score or ranking;
- a final selection of source combinations;
- a production integration approval;
- a declaration that all Stage C permission and freshness gates are resolved.

Those decisions belong to D2–D5. The current project brief requires Maritime, Road and Air. Rail is not a mandatory mode. The goal remains the smallest useful and complementary source portfolio, not the largest number of connectors.

## 2. Evidence inspected and authority order

Repository material inspected on `phase-2/source-feasibility`:

- Stage C progress matrix and experiment plan;
- Stage C workspace overview;
- all 19 Markdown files in `docs/data-sources/stage-c/reports/`;
- Stage B2 candidate reconciliation, access/usage-rights register and completion handoff;
- top-level Phase 2 data-source index.

External checks were limited to official provider documentation, licence/terms pages and current publication indexes where they could resolve source semantics or a dated observation. The live test outputs described below were user-run results already recorded in the repository or supplied during the project work. No new live provider probe was run for this D1 pass.

### Evidence hierarchy

| Evidence class | What it can establish | What it cannot establish alone |
|---|---|---|
| User-run live retrieval with run ID / recorded output | That the selected request worked at that time and returned the recorded response | Long-term availability, completeness outside the query, or downstream permission |
| Parsed sample and quality audit | Structure, field completeness, duplicates, timestamps and geography within the returned sample | All-time/provider-wide quality or operational impact |
| Offline regression tests | The local probe's parsing, validation, guards and expected semantics | Whether the live provider endpoint works or returns useful data |
| Official documentation / source terms | Product meaning, documented limits, stated licensing and intended use | The result of a request not actually made |
| Matrix-only or report-inconsistent record | A project-tracked result requiring traceability reconciliation | A fully self-contained source report where its evidence is absent or contradictory |

An HTTP 200 is only a transport-level response. An empty result can be a technically valid result. An unavailable feed is not an empty feed. These distinctions are preserved below.

## 3. Portfolio reconciliation

The initial Stage C plan authorised 14 validation items plus one conditional comparator. The road slot was later explored through multiple alternatives after TomTom was deselected. To make those differences visible, the register below separates the road providers while retaining the original portfolio accounting: road alternatives are one functional evaluation slot, not a commitment to build every provider.

| ID | Source / tested path | Evidence state at D1 | What the evidence supports | Main limitation / unresolved gate | D1 evidence disposition |
|---|---|---|---|---|---|
| M1 | **IMF PortWatch** | User-run bounded retrieval and parsing completed; 9/9 requests returned HTTP 200; 2,909 daily rows reported for each of Chennai (`port235`) and Kamarajar (`port534`) | Distinct port records and useful long-run daily aggregate activity/trade context; inspected sample had 200/200 numeric metric values and no negative values | Latest sampled observation was 2026-12-18, seven days before retrieval; weekly Tuesday publication cadence. AIS-derived estimates, not vessel-level positions, manifests or live port status. Systematic automated extraction and persistent use need written permission; port identity/LOCODE caveats remain | **Conditional candidate** for weekly/historical port context |
| M1a | **Open-Meteo Marine** | Two four-request v1.1.0 batches completed (2026-12-24 and 2026-12-26); all eight responses HTTP 200; eight selected hourly variables structurally complete; immediate repeats unchanged across 72 common timestamps in both batches | Distinct marine forecast cells for the two ports; useful numeric wave/current/sea-state forecast context; second-day retrieval reconfirmed endpoint availability and immediate-repeat consistency | Forecast, not observation; grid offsets 8.876 km (Chennai) and 4.590 km (Kamarajar); no model-run timestamp; 2026-12-24 vs 2026-12-26 overlapping forecast values have not yet been compared, so refresh behaviour remains unverified. Free API restricted to non-commercial use; CC BY 4.0 attribution required | **Conditional technical candidate**; cross-run value comparison and intended-use confirmation remain |
| M1b | **IMD Marine Products** | 26/26 offline tests passed; plan mode and default fail-closed run made zero requests; live gate stopped at 0/3 | Current v1 documentation identifies Port Warning, Sea Area Bulletin and Coastal Bulletin products and an API gateway | No live endpoint was called. Current v1 access/authentication, quotas, pilot-area payloads, freshness and test-use permission remain unverified | **Access / test-use blocked**; documentation and probe safety only |
| R1 | **TomTom Orbis Traffic** | Orbis v2 incident request returned HTTP 401 in two independent clients; offline tests passed; historical Traffic Stats / Batch were documentation-reviewed only | Confirms the tested Orbis v2 path was not usable under the tested entitlement; user chose to stop pursuing TomTom | Cause of 401 not established. No Traffic Stats API response, Batch inventory/download or Chennai segment coverage test. Do not generalise this into “all TomTom products are paid-only” | **DESELECTED by project decision**; no further Stage C activation |
| R2 | **Reclaim.city Traffic API** | User-run v1.0.0 live retrieval 8/8 HTTP 200; corrected v1.0.1 offline suite 36/36 passed | 263 distinct MTC bus-speed road IDs parsed: 250 Chennai and 13 Kamarajar; valid LineStrings. The service documents its own bus-speed measurements as CC BY 4.0 with attribution | Chennai reached the 250-feature cap; Kamarajar features were near the outer query radius and the catalogue boundary. These are bus-derived speeds, include stops/signals and are not truck/private-car speeds. City summary response was not parsed. Police-alert data retain separate source-owner rights; active-alert empties and one marginal historical match do not prove port disruption | **Conditional road-context candidate** for bus-speed proxy only; not freight traffic |
| R3 | **Mappls World Traffic** | 18/18 offline tests passed; replacement-key live probe completed 5/5 HTTP 200 | Coverage and both port-area flow calls returned structured estimated traffic samples; 25 valid coordinate/speed samples per port, within the query boxes | Provider status was `estimated`, not measured-live. No road-segment IDs or item timestamps. Both incident queries returned `unavailable`, not zero incidents. Flow/incident responses lacked Cache-Control; do not retain them. Written rights clarification needed for transient analysis, derived output, storage, dashboard and agent use | **Conditional estimated-traffic context only**; rights gate open |
| R4 | **ArcGIS Traffic Map Service** | 14/14 offline tests passed; no live MapServer identify request made | Documentation identifies relevant Asia-Pacific traffic/incident layers and an India-level coverage signal | India-wide routing coverage does not prove Chennai/Kamarajar map-layer coverage. Written Esri benchmarking permission, Resultant Output analytical-use rights and billing review are prerequisites | **Permission-gated / not live-tested** |
| A1 | **AviationWeather.gov METAR / TAF** | Two user-run requests for VOMM; both HTTP 200 and one JSON record parsed from each | Actual Chennai airport weather observation and terminal forecast returned with usable station and time fields | One-time sample only. No repeat, multi-airport coverage or forecast-accuracy study. Weather is not flight status, delay, cancellation or airport closure. Storage/display/redistribution terms remain to be reviewed | **Initial VOMM technical screen passed; rights and broader coverage conditional** |
| H1 | **GDACS** | Two-page bounded query and full audit of 200 returned records completed | 200 unique records; required fields and point geometries valid; parsed timestamp fields and calendar-window checks passed for the returned sample | Both pages hit the 100-record cap, so full query completeness is unknown. Timestamp fields are timezone-naive. No event was within 250 km of either pilot port in this sample; nearest was 1,692.368 km from Kamarajar. GDACS warns that automated/modelled alerts need validation and do not replace official warnings | **Conditional comparative hazard candidate**; low demonstrated local value in this sample |
| M2 | **IPA daily vessel-position reports** | User-run index + five-PDF test: 6/6 HTTP 200; 120 index rows, 65 dated PDF links, five PDFs parsed and reconciled | Chennai and Kamarajar appear separately in all five sampled reports; 13 expected port rows parsed; berth/anchorage totals reconcile. Reports provide dated aggregate queue context | Not AIS positions or vessel-level tracking. Sample dates 24, 23, 22, 21 and 18 Dec 2026; two-day sequence gap and listing lag 0–4 days. Ongoing automation and third-party material rights remain open. Official current report index lists the same 24/23/22/21/18 Dec sequence | **Conditional dated port snapshot candidate**; preserve “as on” date and publication date separately |
| REF1 | **OpenStreetMap via Geofabrik Southern Zone PBF** | User-run 536.27 MiB PBF download; MD5 verified; full PBF parsed | Pilot contained 288,514 highway ways; all 2,388,052 way-node references resolved; substantial static road geometry | HGV/access fields sparse (only two HGV-tagged ways; most access attributes absent); absent values are unknown, not unrestricted. Nearest road vertices do not establish gate connectivity. Asset CSV lacks assembled way/relation geometry. ODbL attribution/share-alike implications need project-specific review | **Conditional static road-network reference**; not traffic or truck compliance |
| REF2 | **UN/LOCODE** | User-run 13.26 MB pre-release archive; CRC verified; 116,476 global rows, 1,341 India rows / 1,339 unique codes parsed | Standardised multimodal location identifiers and some cross-source matching value | 911 India coordinates parsed; many missing; one-minute resolution. Chennai `INMAA` is broad city/trade reference, Ennore `INENR` has no coordinate, not a terminal ID. Change/deletion records require preserving. General UN/LOCODE site terms allow personal non-commercial use only and restrict redistribution/derivatives unless a more specific permission applies; CC BY 4.0 statement refers to UN/CEFACT standards, not clearly the raw location file | **Conditional reference candidate**; data-specific reuse permission is a material blocker |
| REF3 | **NGA World Port Index** | Three access attempts failed before any records were retrieved | Documentation indicates potential incremental port attributes (depths, facilities, vessel limits, pilotage/VTS) beyond broad location references | No schema/data-quality, India coverage or Chennai/Kamarajar result can be claimed. Failures were access/network failures, not evidence of poor source quality | **Deferred, not rejected**; revisit only if a defined port-attribute gap remains |
| REF4 | **OurAirports** | Four CSVs user-downloaded, HTTP 200, hashes verified and parsed | 86,601 airport rows, 49,959 landing-surface rows; 661 India airport/facility rows with coordinate pairs; 300 India landing surfaces with foreign keys resolved; pilot/fallback airports cross-checked | Community-maintained reference data, not operational truth. Surface terminology varies; many India facility codes absent. Snapshot availability is not a live runway/airport status service. Public-domain release terms are favourable for a local reference role | **Conditional static airport reference**; preserve provenance and the VOVZ/VOVI distinction |
| B1 | **Ministry of Ports monthly cargo statistics** | Progress matrix records user retest `20261225T115506Z`: 3/3 GETs HTTP 200, two 10-page PDFs intact, 42 port-detail rows and 21 Table 2 rows; configured quality gate passed | Monthly separate port totals (including Chennai and Kamarajar) and all-major-port commodity totals; useful historical/monthly benchmark | Table 2 is not a port-by-commodity matrix. The detailed source report still carries a stale “user retest pending” banner and does not contain the full final retest detail. A 13-duplicate-label alternative-layout diagnostic remains, with selected-mode impact unresolved. Rights/third-party material and recurring use remain to review | **Conditional technical pass; retest summary now recorded in the detailed report; alternate-layout diagnostic and rights review remain open** |
| B2 | **UN Comtrade** | Documentation and bounded probe plan; 9 offline tests; zero live requests | Potential annual trade-dependency/partner/commodity context if access is authorised | Licence broadly restricts automated browsing/downloading and copying/redistribution without prior written permission. No live response, actual current reporter-period coverage, units or partner completeness was tested | **Live test rights-blocked; no observed dataset result** |
| B3 | **USGS Mineral Commodity Summaries 2026** | User-run catalogue/item/CSV requests returned HTTP 200; 8,886-row CSV parsed; 817 target rows across six material groups; 13/13 updated offline tests passed | Useful annual production/reserve benchmark for lithium, nickel, cobalt, graphite, copper and rare earths; zero duplicate candidate keys and required fields present in selected target rows | Annual benchmark, not Indian imports or current supply disruption. Rare-earth world production is aggregated, not country-level Nd/Pr/Dy/Tb. Optional XML metadata returned HTTP 502. 2025 values may be estimates. Dedicated data release is CC0 1.0; companion report may contain third-party content | **Conditional annual benchmark candidate**; core CSV pass, optional XML incomplete |
| H2 | **USGS ComCat earthquake comparator** | 25/25 offline tests passed; two user-run GETs HTTP 200; both returned valid empty GeoJSON FeatureCollections | Confirms two complete empty results for Chennai and Kamarajar 250 km circles in the matched 2026-12-10 through 2026-12-24 UTC window | No incremental local earthquake coverage over the retrieved GDACS sample in that short period. This does not prove no events in other dates or regions. ComCat includes contributed data with differing source/licence conditions | **Not promoted**; retain only if a longer independent seismic-catalogue use case is justified |

### Portfolio accounting note

The initial plan's 14 validation items remain the controlling experiment portfolio categories. The road slot was evaluated through TomTom and subsequent alternatives (Reclaim.city, Mappls and ArcGIS). The expanded evidence register therefore contains 18 rows when those road paths are split for clarity, plus no additional mandatory mode. GCC road-centreline KML, Chennai research trajectories, IHMCL ATCC, IUDX and PeMS were exploratory alternatives only; they are not passed Stage C sources.

## 4. Current evidence state by source type

### Operational / environmental context
- **Observed or reported operational aggregates:** PortWatch (weekly aggregate estimates), IPA (dated berth/anchorage PDFs), Reclaim.city bus speeds (MTC transit proxy).
- **Forecasts:** Open-Meteo Marine; AviationWeather.gov TAF. These must retain forecast issue/validity semantics.
- **Official warnings:** IMD would be a high-value India-specific product if access is granted, but no live payload has been tested.
- **Hazard discovery:** GDACS and ComCat. The tested local ComCat sample was empty; GDACS had no near-pilot points in the returned capped sample.
- **Estimated traffic:** Mappls. It did not return measured-live traffic in the two port areas tested.
- **Road incidents/closures:** no reliable, rights-cleared, port-approach freight incident feed has been validated.

### Static reference layers
- **Road graph:** OSM / Geofabrik has substantial pilot geometry but weak HGV/access attributes.
- **Location identity:** UN/LOCODE helps standardise locations but cannot identify exact terminals on its own and is rights-constrained.
- **Airport identity and landing surfaces:** OurAirports offers useful static cross-reference coverage, not operational availability.
- **Port characteristics:** NGA WPI remains untested and deferred.

### Historical / aggregate benchmarks
- Ministry monthly cargo statistics provide port totals and all-port commodity aggregates, but not port-specific commodity flow.
- USGS MCS provides annual mineral production/reserve context, not India's trade dependence.
- UN Comtrade remains inaccessible for automated testing pending written permission.

## 5. Cross-cutting interpretation rules

These rules apply to every later comparison and source-to-agent mapping:

1. **No inferred signal upgrades.** A forecast is not an observation; an estimate is not measured traffic; a bus-speed proxy is not HGV speed; an aggregate is not a shipment; a nearby event is not confirmed exposure.
2. **Keep missing states distinct.** `unavailable`, valid empty result, missing field, null coordinate, no event in a sample, HTTP failure and access denial are different states.
3. **Separate the clocks.** Store retrieval time, source publication/update time, observation or event time, forecast issue time and valid-time interval separately where applicable.
4. **Preserve spatial uncertainty.** Query radius, bounding box, snapped forecast grid, nearest road vertex or name match does not prove a route, gate, berth or facility connection.
5. **Do not promote on test count.** Passing offline tests validates the local package; it does not validate an uncalled provider endpoint.
6. **Rights are operation-specific.** Permission to view or retrieve does not automatically permit scheduled collection, local retention, derived analytics, agent processing, public dashboard display, redistribution or commercial use.
7. **Preserve source data and interpretations separately.** Any later risk score must identify the underlying evidence and uncertainty; it must not overwrite or relabel the source record.

## 6. Reconciliation and documentation issues

The following issues were found while comparing the progress matrix, source reports and workspace README. They are tracked rather than hidden.

| ID | Issue | Evidence | Required reconciliation |
|---|---|---|---|
| DOC-1 | Ministry report and retest evidence are only partly self-contained | The report now has a dated addendum using the Stage C matrix's run `20261225T115506Z` summary: 3/3 HTTP 200, two intact PDFs, 42 port-detail rows, 21 Table 2 rows and configured quality-gate PASS. The original raw local run artifacts are not committed; a 13-label alternative-layout diagnostic remains | **Partly reconciled.** The report now matches the tracker, but keep the 13-label diagnostic unresolved; inspect the user's local extracted-text/summary artifacts before relying on the affected alternate layout |
| DOC-2 | AviationWeather report contained a stale execution sentence | Section 3 previously said the probe had not been run despite the Section 4 user-run result | **Resolved in D1.** Section 3 now points to the recorded VOMM result in Section 4 |
| DOC-3 | USGS MCS header was stale | Header previously said updated offline regression run pending while the body recorded 13/13 passed | **Resolved in D1.** Header now records 13/13; optional XML HTTP 502 remains a separate incomplete item |
| DOC-4 | Stage C workspace README retained interim road status in historical notes | Older dated notes still contain Reclaim.city retest-pending and Mappls-not-yet-run wording | **Resolved in D1.** Workspace status/banner and a dated reconciliation note now make the later matrix and source reports authoritative; older dated notes remain as audit history |
| DOC-5 | Stage C formal closure decision is not recorded | The matrix gives per-source evidence states, but formal Stage C close-out has not been documented; access/rights and selected coverage/freshness questions remain | **Open and intentionally carried forward.** Complete a separate Stage C close-out decision before treating Stage C as formally closed; closure must not be confused with integration approval |

The IPA index check is consistent with the user-run five-report sample: the current official Reports & Statistics list places the 24-Dec report first, followed by 23, 22, 21 and 18 Dec reports. This corroborates the sampled publication sequence; it does not guarantee daily publication. See the [official IPA reports index](https://ipa.org.in/reports-statistics).

The older first-attempt Mappls 401 and earlier Reclaim.city test assertion failure are historical events retained in their reports. They are superseded by the later replacement-key Mappls 5/5 HTTP 200 run and Reclaim.city 36/36 offline retest. They should not be mistaken for the final outcome.

## 7. Material unresolved gates carried into D2

### Access and permission
- IMD current v1 authentication, eligibility, limited test and reuse permission.
- IMF PortWatch systematic automated use and persistent storage/derived use.
- UN Comtrade written permission before any live automated request.
- UN/LOCODE data-specific permission for derived matching, retention, dashboard display or redistribution; the general site terms are restrictive.
- Mappls written clarification for transient analysis and any derived, stored, displayed or agent-used output. Its flow/incident responses lacked Cache-Control.
- ArcGIS written benchmark permission, analytical-use rights and billing confirmation before a live probe.
- IPA recurring automation and third-party material usage.
- Reclaim.city police-alert source-owner permissions, separate from its own CC BY 4.0 bus-speed measurements.
- OSM ODbL obligations for the eventual database and product distribution model.
- Ministry and AviationWeather intended-use, persistent storage and display terms; USGS/ComCat contributor-level terms where relevant.

### Freshness and temporal semantics
- Open-Meteo cross-run comparison of overlapping forecast valid times (2026-12-24 vs 2026-12-26); model-run timestamp remains unavailable.
- AviationWeather repeated observation/forecast refresh and more than one airport if broader air geography is needed.
- GDACS timezone convention and search completeness beyond the two capped pages.
- IPA publication continuity; retain report “as on” and listing/publication dates separately.
- PortWatch seven-day sample lag at retrieval and weekly updates; no daily operational freshness claim.
- Reclaim.city refresh metadata is sample-specific; no service-level guarantee.
- Mappls estimated output has no per-item timestamp in the inspected responses.

### Geographic / operational relevance
- Reclaim.city's Chennai feature cap and sparse Kamarajar edge-of-radius sample; no truck-specific feed validated.
- OSM access/HGV attributes and port-gate connectivity are incomplete.
- PortWatch Kamarajar identity remains an Ennore-area reference, not terminal identity.
- UN/LOCODE lacks exact terminal coordinate identity.
- OurAirports is a static facility reference, not live airport operating status.
- IMD has no live pilot-area sample.
- GDACS local sample is remote and capped.
- ArcGIS local coverage not tested.
- NGA WPI's incremental port-attribute value remains unknown.

## 8. What D1 can now hand to D2

D2 can start source-by-source comparative evaluation using the 18-row evidence register, provided it does not treat unresolved candidates as cleared. It should assess each source only on dimensions supported by evidence:

- source signal and its directness to a transport/supply-chain risk;
- tested geographic coverage and granularity;
- temporal resolution, freshness and update reliability;
- schema completeness, identity, duplicate handling and provenance;
- access, quota, cost and reproducibility;
- permission for the exact intended processing and presentation;
- complementarity and overlap with the already-tested candidate set.

Do not score an untested dimension as a pass. Mark it **unknown / not tested / blocked**. Do not collapse technical completeness and rights readiness into one undifferentiated grade.

## 9. Official source references rechecked for D1

The repository source reports contain the complete endpoint-specific links. The following official pages were rechecked because they clarify high-impact source semantics or access conditions:

- [IMF PortWatch — Data & Methodology](https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology) — daily activity/trade-estimate products and weekly Tuesday updates.
- [IMF Copyright and Usage](https://www.imf.org/external/terms.htm) — restrictions on systematic copying/downloading and special statistical-data terms.
- [Open-Meteo Marine API](https://open-meteo.com/en/docs/marine-weather-api), [Terms](https://open-meteo.com/en/terms), [Data licence](https://open-meteo.com/en/license) — forecast semantics, free non-commercial limits and attribution.
- [IMD API reference](https://api.imd.gov.in/public/api_reference.html) — current documented v1 marine routes; public examples do not prove live access or current pilot coverage.
- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/) — worldwide METAR/TAF, rate limits and 30-day data access.
- [GDACS API quick start](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf) and [Terms of Use](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf) — model-based alert and completeness/timeliness caveats.
- [IPA Reports & Statistics](https://ipa.org.in/reports-statistics) and [IPA copyright policy](https://ipa.org.in/copyright-policy) — dated report publication and reproduction conditions.
- [OpenStreetMap copyright/licence](https://www.openstreetmap.org/copyright) — ODbL obligations.
- [UN/LOCODE Terms](https://unlocode.unece.org/terms/) and [Data Attributes](https://unlocode.unece.org/docs/data-attributes/) — restrictive general site terms and published data structure.
- [Mappls World Traffic Flow API](https://developers.mappls.world/reference/op/get-live-traffic-flow), [Traffic Incidents API](https://developers.mappls.world/reference/op/get-live-incidents), [Data availability semantics](https://developers.mappls.world/docs/concepts/data-availability) and [Provisioned APIs](https://developers.mappls.world/docs/reference/provisioned-apis) — status/estimated semantics and cache behaviour.
- [ArcGIS Location Platform Agreement](https://www.esri.com/content/dam/esrisites/en-us/media/legal/platform/platform-legal.pdf) — usage and Resultant Output restrictions; account-specific terms still govern.
- [Ministry of Ports copyright policy](https://www.shipmin.gov.in/en/footer/copyrightpolicy) — attribution and third-party-content exception.
- [UN Comtrade licence agreement](https://comtrade.un.org/en/license-agreement) — prior written permission gate for restricted automated use.
- [USGS MCS 2026 Data Release](https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release) — machine-readable CSV release marked CC0 1.0.

## 10. D1 completion statement

**D1 evidence reconciliation is complete as a working evidence register.** The current Stage C matrix and 19 individual reports have been consolidated into a traceable comparison baseline, key provider semantics have been externally checked, and contradictory or stale documentation has been explicitly identified.

The following are **not** declared complete by this statement:
- formal Stage C close-out;
- all provider access or legal/contractual gates;
- all freshness and extended-coverage tests;
- D2 scoring, D3 combination comparison, D4 portfolio selection or D5 architecture approval.

**No source is approved for production integration.** The next research activity is D2, after the documentation synchronization items and Stage C close-out decision are handled or explicitly carried as open caveats.
