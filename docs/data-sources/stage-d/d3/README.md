# Stage D3 — Source Combination, Complementarity and Gap Analysis

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** phase-2/source-feasibility  
**Evidence cut-off:** 2026-12-27  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Mandatory modes:** Maritime, Road and Air  
**Status:** **D3 analysis complete; D4 not started**

## 1. Purpose and boundary

D3 evaluates how the individually assessed D2 sources work together. It identifies distinct signals, overlap, possible combinations, geographic and operational coverage gaps, cross-source dependencies and unresolved adoption gates.

D3 is not:
- The final source portfolio selection. That is D4.
- A production architecture, connector implementation or agent workflow.
- A declaration that Stage C is closed.
- Permission to use any source beyond its applicable terms.
- Evidence that real-time freight movement, shipment impact or predictive accuracy has been validated.

The target remains the **smallest useful and complementary source portfolio**, with Maritime, Road and Air represented. Rail is optional. Sources are assessed by what they actually measure or publish, not by a generic claim that they are “supply-chain data”.

## 2. Inputs and method

D3 used the committed individual evaluations and progress records from D2-A through D2-D, the D1 evidence consolidation, Stage C source reports and the user-run Stage C/D2 evidence already recorded in the repository.

The D2 evidence base contains 13 individually evaluated sources:
- Maritime: Open-Meteo Marine, IMF PortWatch, IPA vessel-position reports, Ministry of Ports monthly cargo statistics and IMD Marine Products.
- Road: OSM/Geofabrik, Reclaim.city Traffic API and Mappls World Traffic.
- Air: OurAirports and AviationWeather.gov.
- Cross-mode/supporting: GDACS, USGS Mineral Commodity Summaries 2026 and UN/LOCODE.

A targeted official-documentation review was also performed on 2026-12-27 for current data semantics, updates, usage limits and rights statements. Notable official references include the [IMF PortWatch data methodology](https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology), [Open-Meteo terms](https://open-meteo.com/en/terms), [Ministry of Ports copyright policy](https://shipmin.gov.in/en/footer/copyrightpolicy), [Reclaim.city traffic documentation and terms](https://api.reclaim.city/docs/), [AviationWeather.gov API documentation](https://aviationweather.gov/data/api/), [GDACS terms](https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Oct_25.pdf), [USGS MCS 2026 data release](https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release), [UN/LOCODE terms](https://unlocode.unece.org/terms/) and [Recommendation 16](https://unlocode.unece.org/recommendation16/).

No new live provider requests, database connections or production changes were made for D3. Technical evidence remains exactly what was tested in Stage C and D2. A documentation check does not upgrade an untested endpoint into a validated source.

### Comparison method

The analysis separates:
1. **Signal complementarity:** whether sources describe different phenomena or different dimensions of the same phenomenon.
2. **Join feasibility:** whether identifiers, geometry, time fields and units support a defensible relationship.
3. **Coverage:** pilot-region and wider-geography evidence, including unevenness between Chennai and Kamarajar.
4. **Temporal fit:** event/observation/forecast time, reporting cadence, publication lag and historic depth.
5. **Operational relevance:** how directly a source supports a real transport or supply-chain risk question.
6. **Reuse readiness:** access, automation, storage, derived analysis, display, redistribution and commercial-use conditions.
7. **Residual gaps:** what no tested source currently provides.

No weighted numerical ranking is imposed. A high technical-complementarity result does not erase a rights blocker, and a source with many rows does not automatically have high operational value.

## 3. D3 headline findings

1. **The source set is layered, not interchangeable.** Static reference layers, operational snapshots, modelled estimates, forecasts, official warnings and annual benchmarks answer different questions. They should not be collapsed into one generic risk feed.

2. **Maritime has the richest set of distinct signals.** Open-Meteo Marine supplies forecast sea-state context; IPA supplies dated berth/anchorage counts; PortWatch supplies daily AIS-derived activity estimates with weekly publication updates; Ministry statistics supply monthly port cargo totals and all-major-port commodity aggregates. IMD could add official warning/bulletin context, but its current v1 live access has not been authorized or tested.

3. **Road has a severe freight-specific evidence gap.** OSM provides a substantial static road graph but very sparse HGV/access tagging. Reclaim.city adds observed MTC bus movement on selected roads, not truck movement; its Kamarajar sample is weak. No tested source supplies verified freight-truck speed, route travel time, truck restrictions or port-gate access.

4. **Air has a sound reference-plus-weather pairing, but no operations feed.** OurAirports provides static airport identity and landing-surface references. AviationWeather.gov provides tested METAR observations and TAF forecasts. Neither reports flight movements, delays, cancellations, cargo handling or live runway availability.

5. **Cross-mode sources provide context, not operational closure.** GDACS can discover candidate hazards but the bounded sample had no pilot-proximate points and was not exhaustive. USGS MCS 2026 provides an annual production/reserves baseline for six target material groups, not India-specific import dependency. UN/LOCODE may support code matching, but is area-level, incomplete for pilot coordinates and subject to unresolved dataset-specific reuse terms.

6. **Rights and exact-use permissions remain a first-class portfolio constraint.** The Ministry of Ports policy is more permissive than earlier D1 wording suggested for accurate, prominently attributed reproduction of non-third-party site material. This improves its position, but does not itself document every detail of automated recurring acquisition. Several other sources remain conditional or blocked.

7. **The evidence does not support a claim of end-to-end real-time freight-disruption prediction.** D3 identifies promising context combinations, but there is no validated freight-road signal, shipment-to-asset linkage, airport operations feed, India-specific critical-mineral import-dependency dataset or ground-truth prediction evaluation.

## 4. Combination candidates (not D4 selections)

| Combination | D3 relationship | Why it may add value | Main limitation |
|---|---|---|---|
| PortWatch + IPA | Complementary operational port context | Daily estimated port activity and dated berth/anchorage occupancy are distinct indicators | Both have unresolved recurring-use/reuse conditions; metrics are not directly interchangeable |
| Open-Meteo Marine + IPA and/or PortWatch | Complementary environment plus port activity | Forecast sea conditions can be compared with subsequent port activity/occupancy context | Forecast is not observation or closure; correlation does not prove causation |
| Open-Meteo Marine + IMD Marine Products | Complementary forecast plus official warning layer | Numerical model forecast and official port/sea-area bulletins can provide different warning evidence | IMD has no live pilot payload; authorization and mapping remain unverified |
| Ministry monthly cargo + PortWatch/IPA | Lower-frequency historical context | Official monthly throughput can contextualize daily estimates and periodic occupancy counts | Ministry commodity table is not port-specific; monthly tonnes cannot be equated to AIS-derived estimates or vessel counts |
| OSM + Reclaim.city | Static road graph plus dynamic bus observation | Provides a map reference alongside observed bus movement on selected road lines | Freight mismatch, weak Kamarajar sample and no validated Reclaim-to-OSM segment join |
| OurAirports + AviationWeather.gov | Strong reference-plus-weather complement | Airport identifiers/coordinates can anchor METAR/TAF station data | Airport weather is not flight or cargo operations; provider reuse terms remain unresolved |
| GDACS + verified port/road/airport asset geometries | Conditional event-to-asset context | Can identify hazards that merit spatial and authoritative follow-up | Current sample is capped and remote; point/vertex screening is not an impact model |
| USGS MCS + authorized India trade-dependency data | Conceptually complementary material baseline | Annual production/reserves context could be combined with actual India import/partner dependence | UN Comtrade live automation is rights-blocked; no tested India-specific dependency dataset is available |
| UN/LOCODE + independently verified asset references | Potential identity crosswalk | Standard codes may help normalize port/trade locations across records | Location-area codes are not terminal/gate coordinates; the tested pilot rows and reuse terms have material limitations |

These combinations are candidates for D4 comparison, not a selected production portfolio. Full pairwise treatment is in [the source-combination matrix](source-combination-matrix.md).

## 5. Coverage and gap conclusion

The most important gaps are:
- Verified truck/freight traffic, freight incidents and HGV-legal routing.
- Authoritative terminal, berth, gate and port-approach geometries and connectivity.
- India-specific material import/partner dependency and critical-material flows.
- Airport operations and air-cargo disruption status.
- Validated local hazard footprint and asset exposure, beyond point proximity.
- Provider permissions for recurring collection, persistence, derived use and display.
- Common identifiers and time semantics that support safe joins without inventing location or temporal certainty.

The detailed [gap and dependency register](gap-and-dependency-register.md) records priority, affected sources, evidence state and decision impact.

## 6. D3 dispositions for D4 consideration

D3 does not approve sources. It provides the following analytical treatments for the D4 decision:
- Keep the maritime source combinations above as competing candidate bundles; do not assume all five maritime candidates are required.
- Treat OSM and OurAirports as reference-layer candidates rather than live operational feeds.
- Treat Reclaim.city strictly as bus-speed context, not as freight traffic.
- Treat AviationWeather.gov strictly as weather context unless separate operational sources are later validated.
- Keep IMD conditional and untested at the live-data level; do not count its documented endpoints as tested coverage.
- Keep Ministry monthly statistics in a periodic/reference role; its current copyright policy materially improves reproduction rights for non-third-party material with attribution.
- Keep USGS MCS as an annual contextual reference, not a live alert source.
- Keep GDACS conditional for broad hazard discovery, not a validated local disruption feed.
- Keep UN/LOCODE conditional until file-specific reuse rights and exact pilot location mappings are resolved.
- Do not promote Mappls, ArcGIS Traffic Map Service, NGA World Port Index or UN Comtrade on the basis of documentation alone; the existing D1/D2 access and evidence limitations remain.

## 7. Boundaries carried forward

- **D4:** not started. D4 must make the smallest viable final portfolio decision using D2 individual findings and this D3 combination/gap analysis.
- **Stage C:** remains formally open. This D3 document does not close Stage C or remove its report-synchronization, permission, freshness or coverage items.
- **Production integration:** not approved. No connector, database table, agent, LLM workflow, routing engine or dashboard implementation is authorized by D3.
- **D5:** deferred.
- The comprehensive Stage A–D4 report remains due after D4.

## 8. Deliverables

- [D3 combination and complementarity analysis](d3-combination-analysis.md)
- [D3 source-combination matrix](source-combination-matrix.md)
- [D3 gap and dependency register](gap-and-dependency-register.md)
- [D3 synthetic-data augmentation plan](synthetic-data-augmentation-plan.md)

The synthetic-data addendum defines explicitly labelled sample datasets for Road, Air, Mineral and Cross-source gaps. These datasets can demonstrate missing data contracts and workflows, but do not count as real-source evidence, close feasibility gaps, or establish real-world predictive accuracy.

**D3 completion statement:** The D2 source set has been analyzed as combinations and layers; overlap, join feasibility, temporal/geographic coverage gaps and permission dependencies are documented. D3 is complete as a comparative analysis milestone. D4 remains the next stage.
