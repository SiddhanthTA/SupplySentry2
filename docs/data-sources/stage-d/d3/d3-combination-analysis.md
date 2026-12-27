# D3 — Source Combination, Complementarity and Gap Analysis

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Branch:** phase-2/source-feasibility  
**Evidence cut-off:** 2026-12-27  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Decision boundary:** D3 only. D4 final portfolio selection is deliberately not made.

## 1. Executive interpretation

D2 assessed sources individually. D3 asks a different question: **what does a source add when another source is already present, and can the two be joined without making unsupported claims?**

The evidence does not support treating all thirteen D2 sources as one large collection of equivalent “risk signals”. They belong to different evidence layers:

| Evidence layer | What it answers | Examples |
|---|---|---|
| Static network and facility reference | Where is a mapped road or airport facility? Which identifiers and attributes are recorded? | OSM/Geofabrik, OurAirports |
| Location identity / trade crosswalk | Which standardized code may refer to a trade/transport location? | UN/LOCODE |
| Direct or reported operational snapshot | What port-level berth/anchorage counts were published on a given date? | IPA |
| Modelled activity estimate | What daily AIS-derived port calls/trade estimates are available? | IMF PortWatch |
| Forecast environmental conditions | What marine or airport weather conditions are forecast for a valid period? | Open-Meteo Marine, AviationWeather TAF |
| Observed environmental conditions | What airport weather observation was reported? | AviationWeather METAR |
| Official warning/bulletin | What formal warning or bulletin was issued, and for what validity period? | IMD Marine Products, if authorized and validated |
| Historical throughput / structural benchmark | What monthly cargo totals or annual mineral production/reserves were published? | Ministry of Ports, USGS MCS 2026 |
| Candidate hazard discovery | Which hazard events may warrant location and authority verification? | GDACS |

This separation is the central D3 conclusion. A forecast, observation, estimate, aggregate, static map and annual benchmark are different kinds of evidence. They may complement one another, but they must not be blended into one metric without preserving their source meaning, timestamp, spatial resolution, uncertainty and provenance.

## 2. Evidence basis and confidence

D3 uses the accepted D2-A, D2-B, D2-C and D2-D reports, the D2 progress matrix, D1 evidence consolidation and official documentation reviewed on 2026-12-27. The individual source outcomes and test figures are retained in those records; this document does not re-label a passing parser test as provider validation.

No new live provider request was made. No database connection or production change was made. That is intentional: current D2 evidence is sufficient to evaluate the source relationships, while the unresolved questions are documented as gates or possible targeted Stage C follow-ups.

### 2.1 What the current evidence actually establishes

- **PortWatch:** Both pilot ports have long daily series in the tested data, but the data product is refreshed weekly (Tuesday) and represents satellite/AIS-derived estimates. The D2 sample's latest row was seven days old at retrieval. It is not a real-time port feed. The official methodology page describes daily activity data and preliminary trade-volume estimates for 2,071 ports, updated weekly.
- **IPA:** Five recent dated reports were parsed and reconciled for both Chennai and Kamarajar. They provide port-specific berth/anchorage counts. The sample has gaps and publication lags; it is not continuous vessel tracking.
- **Ministry of Ports:** November 2026 port-level cargo totals were reconciled for both ports. The commodity table is across all major ports and is not a port-by-commodity or critical-mineral flow table. The Ministry's current copyright policy permits accurate reproduction of site material with prominent acknowledgement, but excludes third-party material.
- **Open-Meteo Marine:** Two retrieval batches covered eight variables at each of the two pilot locations; D2 compared 16 port-variable pairs across common future valid times on nearby model grids. Grid offsets, coastal accuracy limitations and missing observed-accuracy validation remain.
- **IMD:** Official v1 documentation lists port-warning, sea-area and coastal products, but the project made zero live requests because the current provider-authorization gate was not cleared.
- **OSM/Geofabrik:** A broad pilot road-geometry snapshot was parsed with all way-node references resolved. HGV/access attributes are sparse; road presence does not establish port-gate access or truck eligibility.
- **Reclaim.city:** The user-run follow-up returned 524 Chennai and 14 Kamarajar bus-road LineStrings. The Kamarajar sample is near the edge of the 5 km query radius; the service observes MTC buses, not freight vehicles. Current provider documentation says the measurements are bus speeds on stop-to-stop roads, based on buses crossing during the last hour, with a seven-day typical profile. It explicitly treats the bus-speed measurements as its own CC BY 4.0 data, while police alerts and raw positions remain under separate source-owner rights.
- **OurAirports:** Four hashed CSV snapshots reconciled; six selected airport references and landing-surface links matched. This is static facility reference data, not airport operations.
- **AviationWeather.gov:** Twelve of twelve bounded METAR/TAF requests parsed correctly across six airports. METAR and TAF are environmental observation/forecast products, not flight or cargo operations.
- **GDACS:** The saved two-page sample contains 200 unique event records, both pages at the 100-record page cap, with no tested point/vertex proximity match to the pilot. It is not exhaustive and the coarse screen is not an impact-footprint model.
- **USGS MCS 2026:** The hash-verified CSV contains 817 selected rows for six material groups, including annual world-production/reserves sections. It does not reveal India's supplier-specific import dependence or a current disruption.
- **UN/LOCODE:** The tested archive is technically parseable, but the focused pilot extract includes area-level locations, missing coordinates, RL entries, duplicate/change-name rows and an X-marked entry. The data-specific reuse question remains unresolved.

## 3. Maritime combination analysis

Maritime has the strongest potential for multi-signal coverage because its sources describe several distinct layers. That does not mean all are required.

### 3.1 PortWatch + IPA: activity estimate plus operational occupancy snapshot

**Complementarity: high; thematic overlap: moderate; direct data equivalence: none.**

PortWatch supplies daily estimated port calls and trade/activity measures. IPA supplies dated counts of vessels at berth and anchorage. These both relate to port activity, but they measure different things:

- PortWatch estimates activity over a daily time unit from satellite/AIS-derived signals.
- IPA reports an occupancy snapshot at a specific “as on” date.
- PortWatch's daily series was refreshed weekly, so the daily record frequency must not be mistaken for daily publication.
- IPA's sampled reports show a 0–4 day listing lag and an observed sequence gap.

Together, they could help distinguish a change in estimated port activity from a change in the number of vessels reported at berth or anchorage. They cannot be merged into one shared “congestion” measure. No tested mapping establishes that their population, coverage window, port boundaries or definitions are identical. A rise in anchorage counts does not automatically mean congestion, and a lower PortWatch estimate does not prove a port disruption.

**D3 finding:** This is a meaningful candidate combination if both sources' recurring acquisition and reuse conditions are cleared. D4 should compare the incremental value of retaining both against a lower-connector alternative. The pair is not redundant, but the operational need for both remains a product-scope decision.

### 3.2 PortWatch + Ministry monthly cargo statistics

**Complementarity: medium; thematic overlap: moderate.**

Both describe port activity or cargo at aggregate level, but at different time scales and with different measurement definitions. PortWatch provides modelled daily activity/trade estimates with weekly refresh; the Ministry provides monthly port-specific cargo tonnes and a separate all-major-port commodity table.

The monthly Ministry totals may support longer-period context for PortWatch trends, but they are not a direct calibration truth for the modelled estimates. The Ministry commodity table cannot assign lithium, nickel, cobalt, graphite, copper or rare-earth volumes to Chennai or Kamarajar, and its broad commodity labels do not identify those critical materials.

The official Ministry policy now says site material may be reproduced free of charge in any format if reproduced accurately and prominently acknowledged, excluding third-party copyrighted material. This materially improves the policy position for the Ministry's own published material. It does not turn the PDF index into a documented API or fully specify technical automation/cadence expectations. Preserve report provenance and verify each report for third-party content before reuse.

**D3 finding:** The Ministry series is a periodic/reference supplement, not an additional operational feed. It should not be retained as a high-frequency connector merely because it contains commodity statistics.

### 3.3 IPA + Ministry monthly cargo statistics

**Complementarity: high in meaning; low in temporal alignment.**

IPA supplies dated berth/anchorage counts; the Ministry supplies monthly tonnes. The former gives an operational occupancy snapshot; the latter gives a monthly throughput benchmark. They may provide different context for the same ports, but their time bases differ and no direct causal interpretation is justified.

This is a plausible offline/periodic context pair. It does not provide vessel identity, cargo-by-vessel, dwell time or shipment exposure.

### 3.4 Open-Meteo Marine + port activity sources

**Complementarity: high; join feasibility: conditional.**

Open-Meteo supplies forecast sea-state conditions around each port on nearby grid cells. PortWatch and IPA provide activity/occupancy context. These layers can support a question such as whether adverse forecast conditions coincide with later changes in reported activity or berth/anchorage counts.

Important limits:
- Forecast valid time, retrieval time and model processing time are separate; no model-run initialization timestamp was established.
- The forecast grid is several kilometres from the port reference point.
- PortWatch is an estimate with weekly publication refresh, and IPA is a dated snapshot with publication gaps.
- Coincidence is not causation. These sources cannot independently prove a marine forecast caused a port slowdown or that a port was closed.

Open-Meteo's current free API terms permit non-commercial use, with rate limits and CC BY 4.0 attribution; the terms explicitly include educational content and public research at public institutions as examples, but commercial use requires a different arrangement. The actual project/deployment model must be assessed rather than assumed.

**D3 finding:** This is a useful multi-layer maritime risk-context combination, subject to exact-use terms and the system retaining forecast semantics and publication lag.

### 3.5 Open-Meteo Marine + IMD Marine Products

**Potential complementarity: high; current evidence readiness: insufficient.**

The documented IMD v1 marine products include port warnings, sea-area bulletins and coastal bulletins. These are not the same as a numerical forecast variable: an official warning can add a distinct authority-issued information layer. The IMD API reference confirms the current marine API product list and the port-warning fields.

However, the project did not make any live IMD request. The D2 evidence does not establish endpoint access, response shape, timestamps, coverage for Chennai/Kamarajar or request/reuse permission. The current provider authorization gate remains binding.

**D3 finding:** Treat IMD as a potentially valuable future complement, not as a currently available source and not as a substitute proven by the documentation. No guessed credentials or legacy routes are allowed.

### 3.6 Maritime bundle comparison

The D4 stage should compare at least these conceptual alternatives, without treating them as pre-selected:

- **Operational snapshot-led:** IPA, with Ministry monthly context as an offline benchmark.
- **Daily-estimate-led:** PortWatch, with Ministry monthly totals as a separate contextual layer.
- **Multi-signal operational context:** PortWatch + IPA.
- **Environment plus operations:** Open-Meteo Marine + one or both of PortWatch/IPA.
- **Official warning overlay:** add IMD only after the provider access and reuse gate is cleared.

No current source provides vessel-level identities, verified cargo manifests, continuous berth status and confirmed closure in one feed. The source combination must preserve that limitation.

## 4. Road combination analysis

### 4.1 OSM/Geofabrik + Reclaim.city

**Complementarity: strong at the concept level; actual join: unvalidated; freight relevance: limited.**

OSM supplies a static mapped road graph and road classifications. Reclaim.city supplies observed MTC bus speeds on stop-to-stop road LineStrings and a seven-day typical hourly profile. This is a genuine static-versus-dynamic combination, but the provider's road IDs are not OSM way IDs. No validated geometry-matching experiment has demonstrated an unambiguous link between a Reclaim feature and an OSM road segment.

The geographic imbalance matters:
- Chennai returned 524 features, including 34 within 1 km of the project reference point.
- Kamarajar returned 14 features, none within 1 km; the nearest feature was about 4.25 km away.
- Both are bus-road samples, not a matched sample of freight corridors.
- Reclaim's current documentation says bus speeds include stop/signal time and describe roads buses use, at the times they run.

OSM's 274,961 analyzer-defined vehicle-road-class candidates are not verified HGV routes. Only two ways in the tested 288,514-way set had an HGV tag; absent access/HGV tags mean unknown. Nearest mapped road vertices do not prove a legal port gate connection.

Reclaim.city's current documentation provides a 120 requests/minute limit and a 30-second traffic cache. It states that its own bus-speed measurements are CC BY 4.0 and may be saved/re-published with attribution. Police alerts and raw vehicle positions are separate materials owned by operators/police and are not licensed by that statement.

**D3 finding:** Keep OSM + Reclaim as a candidate road-context pairing only. Do not call the result freight traffic, truck congestion or verified port access. D4 must decide whether the bus context adds enough value despite its limitations. It cannot fill the freight-specific road gap.

### 4.2 Mappls and ArcGIS alternatives

Mappls returned estimated speed/location samples without per-item road-segment IDs or item timestamps. Its tested incident endpoint was unavailable and the tested flow/incident responses lacked Cache-Control; the D2 evaluation therefore deferred it. It does not provide a demonstrated persisted historical traffic signal.

ArcGIS Traffic Map Service was permission-gated and had no live pilot-area identify result. Its regional layer documentation cannot substitute for local coverage evidence or contractual permission.

**D3 finding:** Neither alternative currently improves the validated road bundle. Do not add Mappls or ArcGIS to a current candidate combination without materially new evidence and a cleared terms/access gate.

### 4.3 Road-mode residual gap

There is no verified truck/HGV speed, freight travel time, freight trajectory, road closure or port-gate access source in the tested set. Reclaim police-alert data may describe incidents, but those alerts are derived from traffic-police sources and the API's bus-speed licence does not grant rights to the underlying police material. This gap is material to any claim about road freight risk.

Synthetic truck movements, restrictions and disruption cases may be used to test application behaviour, but every such record must be explicitly labelled synthetic and excluded from observed-source statistics or model validation.

## 5. Air combination analysis

### 5.1 OurAirports + AviationWeather.gov

**Complementarity: high; technical station linkage: demonstrated for the selected sample; operational scope: limited.**

OurAirports answers which airport facility and static landing-surface record is associated with a given identifier. AviationWeather.gov returns station-based METAR observations and TAF forecasts. The D2-C work reconciled six selected airport references and the six-airport weather probe returned a matching station identifier for all 12 METAR/TAF requests.

The join must handle multiple identifier fields. The INS Dega entry has ident VEVZ but ICAO/GPS VOVZ; matching only on ident would fail. Use the matched source field and preserve the original identifiers. Keep the airport and landing-surface reference separate from the weather station record.

METAR observation time, TAF issue time, TAF validity window and retrieval time are separate clocks. A TAF is a forecast, not an observation. The D2-C freshness sample was under one hour for METAR observations and 1–3 hours for TAF issue time, but one bounded run does not establish a service-level guarantee.

Current AviationWeather.gov documentation lists METAR and TAF as worldwide products, provides up to the previous 30 days of weather data, asks users to limit request scope/frequency, and publishes a 100 requests/minute limit. It also documents worldwide SIGMETs, but SIGMET was not part of the D2-C test and must not be counted as a validated source product. The documentation reviewed for D3 did not resolve the project's rights to persist, derive, display or redistribute the values.

**D3 finding:** This is the clearest reference-plus-dynamic-context pairing in the air mode. It remains weather context only. There is no tested flight movement, delay, cancellation, NOTAM, runway closure, air-cargo or handling-status feed.

### 5.2 Air-mode residual gap

The source pair can identify an airport and provide weather context, but cannot answer whether a flight or cargo operation is delayed, cancelled, diverted or suspended. This is not a data-cleaning problem: the necessary operational source has not been validated in the current portfolio.

## 6. Cross-mode/supporting combination analysis

### 6.1 GDACS + verified asset geometries

GDACS can discover multi-hazard events; OSM and OurAirports can help identify road and airport reference features. A future spatial pipeline could screen whether a validated event footprint intersects a port, road corridor or airport asset.

The tested GDACS sample is not enough to support local risk:
- 200 unique event records were audited.
- Both saved pages reached the 100-record cap.
- No event point met the pilot-box or 250 km point/vertex screen.
- Timestamps were timezone-naive.
- The point/vertex screen is not a hazard footprint or impact model.

GDACS's official October 2025 terms state that some notifications are algorithmic and may contain uncertainties/errors; they do not replace local/national authority alerts, require verification and have no completeness/timeliness guarantee. The API quick-start says data are free and asks for attribution. Keep the source in the discovery/context role and verify candidate events against authoritative national or local sources before any operational conclusion.

**D3 finding:** Potential broad hazard layer, but not proven as a useful local-pilot alert feed. Do not use the zero-match sample to infer zero pilot hazard risk.

### 6.2 USGS MCS 2026 + supply-chain exposure data

USGS MCS gives annual mineral production/reserves context for lithium, nickel, cobalt, natural graphite, copper and rare earths. It can support structural context about material production and reserves. It does not establish which countries supply India, which supplier serves a project company, what enters a specific Indian port, or whether a material is currently disrupted.

The USGS data release is marked CC0 1.0 and has a persistent DOI. That makes its dedicated CSV data release favourable for reuse, with citation/provenance retained. The 2026 release's world production/reserves rows are still annual statistical data, not live mine/transport status.

UN Comtrade could conceptually add India import partner and commodity trade statistics, but Stage C did not make live requests because the licence prohibits automated browsing/downloading/reuse without prior written permission. The Stage C plan and D1 record keep it rights-blocked.

The Ministry commodity table cannot fill this gap because it is all-major-port aggregate and does not identify the selected critical minerals at Chennai or Kamarajar.

**D3 finding:** USGS is a complementary annual benchmark only. Do not claim India import dependence or supplier exposure until a legally usable India-specific trade-flow source and a defensible material classification are available.

### 6.3 UN/LOCODE + asset/location references

UN/LOCODE may help standardize trade/transport place names, but its area-level code does not identify a terminal, berth or gate. Recommendation 16 describes specific facilities such as terminals as possible child codes of a location code. That supports the D2 caution: a location code is a crosswalk, not a substitute for asset geometry.

The tested Chennai/Ennore rows do not precisely locate Chennai Port and Kamarajar Port facilities. INMAA is a Chennai area/trade-location reference, INENR is a separate Ennore candidate without coordinates in the snapshot, and neither proves the Kamarajar terminal footprint. Kattupalli codes are separate nearby locations. The INNSA duplicate/change-name rows and X-marked Kochi entry show why records cannot be collapsed by code or name alone.

The general UN/LOCODE terms allow personal, non-commercial use and restrict redistribution/derivative works unless a more specific material licence applies. The footer says UN/CEFACT standards are CC BY 4.0, but the relationship to the specific raw location archive remains unresolved.

**D3 finding:** Do not make UN/LOCODE the single source of truth for asset geometry or assume that its raw archive is approved for an automated location-matching database. D4 may keep it conditional as a normalization candidate only if the intended use is cleared and source rows are validated.

### 6.4 USGS, Ministry and PortWatch are not a material-flow chain

It may appear attractive to connect USGS production, Ministry port cargo and PortWatch activity into a single “critical mineral supply chain” picture. The tested fields do not support that join:
- USGS reports annual production/reserves and U.S. salient statistics, not India-specific import partner or shipment flow.
- Ministry port totals are port-specific, but its commodity table is aggregate across all major ports and contains broad commodity categories, not the six target material groups by port.
- PortWatch provides AIS-derived estimated port activity/trade indicators, not material-level shipment manifests or verified product classifications.

Without a common commodity classification, country/partner field, port dimension and period-aligned quantity, this would be a narrative association rather than a data-backed flow model.

## 7. Cross-source identity, geography and time requirements

A combination is useful only when its joins are defensible.

### 7.1 Identity rules

- Keep Chennai Port and Kamarajar Port separate in every dataset and output.
- Preserve PortWatch IDs port235 and port534 as the dataset's primary identifiers; do not fabricate LOCODE or coordinates where its returned fields were null.
- Treat INMAA as a broad Chennai location reference and INENR as a separate Ennore location candidate; neither is a terminal polygon or gate.
- Keep INKAT/INKTP separate from Kamarajar Port.
- Preserve both INNSA rows and their change/date semantics.
- For airport matching, support multiple code fields and preserve the VEVZ versus VOVZ identifier distinction.
- Reclaim road IDs are provider-specific; they are not OSM way IDs.
- OSM nearest-vertex proximity is not gate connectivity.
- GDACS event proximity is not route/asset exposure without an event footprint and verified asset geometry.

### 7.2 Time rules

Maintain separate fields for:
- retrieval time;
- source publication or listing time;
- observation/event time;
- forecast issue/creation time;
- valid-from/valid-to time;
- reporting period and publication/update cadence.

In particular:
- PortWatch's daily records are refreshed weekly.
- IPA has an “as on” date and a separate listing date.
- Ministry values are monthly.
- USGS MCS is annual.
- OSM and OurAirports are reference snapshots, not feature-by-feature observation streams.
- Open-Meteo provides forecast valid times and no established model-run initialization time in the tested evidence.
- AviationWeather METAR and TAF have different timestamps and meanings.
- GDACS timestamps were timezone-naive in the saved sample and must not be assigned UTC by assumption.

## 8. D3 candidate bundle comparison

The following bundles are analytically distinct. The table intentionally avoids a final ranking or selection.

| Bundle | Constituent sources | D3 complementarity | Evidence/readiness caveat | D4 question |
|---|---|---|---|---|
| M-A: port operations triangulation | PortWatch + IPA | High | Both recurring-use/reuse conditions open; different measures and temporal semantics | Does the second operational indicator add enough incremental value? |
| M-B: maritime context | Open-Meteo Marine + IPA and/or PortWatch | High | Forecast-versus-operation correlation is unvalidated; Open-Meteo use tier must fit deployment | Is environmental forecast context essential to the project scope? |
| M-C: official marine warning overlay | IMD + Open-Meteo Marine and/or port operational source | Potentially high | IMD has zero live requests and no confirmed entitlement/pilot mapping | Is provider authorization worth pursuing before final selection? |
| M-D: historical maritime baseline | Ministry monthly cargo + PortWatch and/or IPA | Medium | Ministry own-site reproduction policy is favourable with attribution; third-party material excluded; cadence low | Is a periodic benchmark worth retaining outside the runtime feed? |
| R-A: road map and contextual movement | OSM + Reclaim.city | Medium/high | No validated spatial join; bus traffic is not freight; weak Kamarajar sample; ODbL review | Does bus context add enough value without freight inference? |
| A-A: airport reference and weather | OurAirports + AviationWeather.gov | High | Sample join passed; weather API reuse terms unresolved; not flight/cargo ops | Is airport weather context the required air-mode contribution? |
| X-A: hazard discovery | GDACS + verified asset geometry/reference layers | Conditional | Capped sample, timezone ambiguity, no pilot matches and no impact model | Is broad hazard discovery needed despite weak demonstrated pilot relevance? |
| X-B: material context | USGS MCS + authorized India trade data | Conceptually high | India trade data not tested; Comtrade requires written permission | Can a legally usable import-dependency source be found? |
| X-C: location normalization | UN/LOCODE + independently verified facility/asset geometry | Conditional | Area-level precision, pilot record caveats, unresolved archive terms | Is the identity gain worth permission and mapping effort? |

## 9. Rights and usage findings that affect combinations

The following is a research-status summary, not legal advice. Conditions must be checked against the actual use, deployment and material being reused.

| Source | D3 rights/readiness interpretation |
|---|---|
| OSM/Geofabrik | ODbL 1.0. Attribution is required; distributing an adapted database can trigger share-alike obligations. Review the actual distribution model. |
| OurAirports | Its data page says data are public domain, with no accuracy/fitness guarantee. Preserve source/version provenance. |
| Reclaim.city bus speeds | Provider documentation says its own bus-speed measurements are CC BY 4.0 and may be saved/re-published with attribution. Police alerts/raw positions are separate owner material. |
| Open-Meteo Marine | Free API is non-commercial, with published request limits and CC BY 4.0 attribution. Educational content is listed as an example of non-commercial use; a later commercial deployment needs a different arrangement. |
| IMF PortWatch | IMF terms require written permission for systematic downloading/copying and substantial reuse beyond fair use. Obtain clarification for recurring collection, storage, derived output and display. |
| IPA reports | Public report reachability does not establish permission for recurring automated retrieval, retention or republication. The specific recurring-use gate remains open. |
| Ministry of Ports | Current policy permits accurate reproduction of site material with prominent source acknowledgement; third-party material is excluded. This improves reuse position for Ministry-owned tables, while automated access/cadence and third-party report content still need checking. |
| IMD | Current v1 provider authorization and intended-use conditions are not confirmed. No live test has been performed. |
| AviationWeather.gov | API documentation confirms products and technical limits, but D2/D3 have not established the project's persistence/derived-use/display/redistribution rights. Do not assume a licence from endpoint accessibility. |
| GDACS | API quick-start says data are free and requests attribution. Preserve the disclaimer and verify alerts against authoritative sources. |
| USGS MCS 2026 CSV data release | Dedicated data release is CC0 1.0; preserve DOI/citation. Do not automatically extend that statement to third-party material in the companion report. |
| UN/LOCODE | General site terms restrict use to personal/non-commercial copying and prohibit redistribution/derivatives unless a more specific material licence applies. Raw archive scope remains unresolved. |
| Mappls | Tested flow/incident responses lacked Cache-Control; the current D2 evaluation does not support persistent storage. |
| ArcGIS Traffic Map Service | Live test remains blocked pending the required permission/contract/billing review. |
| UN Comtrade | Prior written permission required for automated browsing/downloading/reuse under the reviewed licence; no live experiment performed. |

### 9.1 Ministry policy reconciliation

The D1/D2 maritime evaluation carried Ministry PDF reuse as unresolved because public accessibility alone is not a data-use licence. The official Ministry copyright policy was rechecked for D3 and states that material featured on the site may be reproduced free of charge in any format/media if reproduced accurately and prominently acknowledged, with an explicit exception for third-party copyrighted material. This is a material clarification and should replace a blanket statement that permission is necessarily required for every reuse of Ministry-owned table content.

It does not establish that every PDF element is Ministry-owned, nor does it describe a guaranteed API or an unrestricted high-frequency scraping service. Keep third-party content, access reliability and responsible recurring retrieval as separate considerations.

## 10. D3 gap summary and implications

The project has useful context data, but it still lacks several signals needed for stronger freight-risk claims:

1. Verified freight-truck movement, travel times, road restrictions and port-approach incident evidence.
2. Authoritative port terminal/gate geometry and a validated road graph connection to each port.
3. India-specific critical-mineral import dependency by material, supplier country and period.
4. Flight, airport operations and air-cargo handling status.
5. Hazard impact footprints and authoritative pilot-area event corroboration.
6. Stable, permission-cleared cross-source location identifiers for terminal/asset-level joins.
7. Cleared recurring-use rights for a subset of technically successful sources.
8. A labelled ground-truth dataset and evaluation method for any future predictive claims.

The full gap register assigns priority and records candidate resolution paths. These gaps must remain visible in D4. The selected portfolio may provide a useful risk-context platform, but it cannot claim coverage that the evidence does not contain.

## 11. D3 conclusion and handoff to D4

**D3 is complete as a source-combination and gap-analysis milestone.**

What is established:
- The maritime source candidates provide distinct environmental, operational, estimated-activity and monthly-baseline layers.
- OSM and Reclaim.city are potentially complementary but not freight-equivalent and not yet spatially joined.
- OurAirports and AviationWeather.gov form a strong static-reference/weather-context pairing.
- GDACS, USGS MCS and UN/LOCODE each add different supporting context but carry substantial limits on local relevance, material dependency or location precision/rights.
- Ministry of Ports' current copyright policy improves its reuse status for accurate, attributed, non-third-party material.
- Permission and data-quality gates must remain separate from technical feasibility.

What is not established:
- A validated real-time freight-disruption model.
- A verified truck traffic or access feed.
- India-specific critical-mineral import exposure.
- Airport operational disruption or cargo status.
- Complete local hazard coverage.
- Production integration rights for all technically successful sources.

**D4 should now select the smallest viable portfolio, explicitly recording included sources, conditional sources, excluded/deferred candidates, unresolved gates, and what the chosen system can and cannot claim.** D4 must not silently close Stage C or convert an unresolved permission into an assumed approval.

## 12. Official references checked for D3

- IMF PortWatch Data & Methodology: https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology
- IMF Copyright and Usage: https://www.imf.org/en/About/copyright-and-terms
- Open-Meteo Marine API: https://open-meteo.com/en/docs/marine-weather-api
- Open-Meteo Terms: https://open-meteo.com/en/terms
- Open-Meteo Data Licence: https://open-meteo.com/en/license
- Ministry of Ports Copyright Policy: https://shipmin.gov.in/en/footer/copyrightpolicy
- Ministry Major Ports monthly cargo index: https://shipmin.gov.in/node/2017
- IPA Reports & Statistics: https://ipa.org.in/reports-statistics
- Reclaim.city Traffic API documentation and terms: https://api.reclaim.city/docs/
- OpenStreetMap Copyright and Licence: https://www.openstreetmap.org/copyright
- OurAirports Open Data and Terms: https://ourairports.com/data/
- AviationWeather.gov Data API: https://aviationweather.gov/data/api/
- IMD API Reference: https://api.imd.gov.in/public/api_reference.html
- GDACS API Quick-start: https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf
- GDACS Terms of Use (October 2025): https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Oct_25.pdf
- USGS MCS 2026 Data Release: https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release
- USGS MCS 2026 Publication: https://pubs.usgs.gov/publication/mcs2026
- UN/LOCODE Publications: https://unlocode.unece.org/publications/
- UN/LOCODE Recommendation 16: https://unlocode.unece.org/recommendation16/
- UN/LOCODE Terms: https://unlocode.unece.org/terms/
- UN Comtrade Licence Agreement: https://comtrade.un.org/en/license-agreement
- NGA World Port Index: https://msi.nga.mil/Publications/WPI

