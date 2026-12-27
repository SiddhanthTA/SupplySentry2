# D3 — Gap and Dependency Register

**Project:** SupplySentry2  
**Branch:** phase-2/source-feasibility  
**Evidence cut-off:** 2026-12-27  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Purpose:** Record the gaps that remain after evaluating D2 sources as combinations. This is a research decision register, not a production backlog or final D4 selection.

## 1. Priority scale

- **Critical:** A material limitation that prevents a defensible claim about a required mode or the project's core supply-chain exposure.
- **High:** A major gap that limits the breadth, timeliness, accuracy or operational interpretation of risk signals.
- **Medium:** A useful enhancement or quality dependency that can be carried into D4 if it does not invalidate the chosen narrow scope.

Priority describes impact on the project's claims and evidence, not the urgency of coding a feature.

## 2. Gap register

| ID | Priority | Gap | What the current evidence lacks | Existing partial coverage | Potential next evidence / decision path | D4 impact |
|---|---|---|---|---|---|---|
| G-01 | Critical | Freight-specific road movement and disruption | Verified truck/HGV speeds, travel times, trajectories, incidents and freight-legal access | OSM static roads; Reclaim MTC bus speeds and police-alert documentation; Mappls estimated samples | Identify a legally usable freight/HGV data source or narrow the road claim to static/contextual analysis; any Reclaim police-alert use needs source-owner rights | Prevents claims of measured truck congestion or road-freight delay |
| G-02 | Critical | Port gate, terminal, berth and approach-road geometry | Authoritative facility polygons/points, entrances, terminal-level identities and verified road connectivity | PortWatch port IDs; IPA port names; UN/LOCODE area references; OSM road geometry; NGA WPI deferred | Obtain port-authority/official facility references; evaluate NGA WPI only if a defined attribute gap warrants a targeted test; validate gate-to-road graph | Prevents false port/terminal matching and unsupported port-access claims |
| G-03 | Critical | India-specific critical-material dependency | Import volumes/partners by target material, supplier concentration, and traceability to ports/suppliers | USGS MCS global production/reserves and US statistics; Ministry all-port broad commodity table; PortWatch aggregate port activity | Find a legally usable India trade-flow dataset; UN Comtrade requires prior written permission under its reviewed licence; validate HS-to-material mappings and units | Prevents claims about India's import exposure or specific supplier risk |
| G-04 | Critical | Provider rights for recurring end-to-end use | Clear permission across automated retrieval, persistence, derived analytics, agent processing, display, redistribution and commercial deployment | Some favourable terms (USGS CC0, OurAirports public domain, Reclaim bus-speed CC BY, Ministry accurate attributed reproduction, GDACS free API/attribution) | Obtain written clarification or document applicable specific licence for every source and operation; keep per-source/use-case matrix | Can exclude an otherwise technically useful source from the final portfolio |
| G-05 | High | Airport operations and air-cargo status | Flight arrivals/departures, delays, cancellations, diversions, runway closure, NOTAM and cargo handling status | OurAirports static facilities; AviationWeather METAR/TAF weather context | Identify a lawful operational aviation source only if the final scope requires air-disruption claims; current AviationWeather SIGMET documentation was not part of the D2 test | Prevents weather from being misreported as flight/cargo disruption |
| G-06 | High | Hazard impact footprints and local corroboration | Validated flood extent, cyclone wind/rain footprint, earthquake impact zone and relation to assets/routes | GDACS candidate event points; no pilot-proximate match in bounded capped sample; local ComCat comparison was empty in tested window | Use source-specific hazard geometry and official IMD/NDMA/port/road authority confirmation; targeted Stage C tests only for a concrete D4 question | Prevents point proximity or model alert from being treated as actual exposure |
| G-07 | High | Location identity and coordinate quality | Stable, precise, permission-cleared terminal/airport/road-gate crosswalks | OurAirports selected airport crosswalk; OSM geometry; UN/LOCODE candidate rows | Build an independently verified asset register; clarify UN/LOCODE raw-file terms; preserve aliases, statuses, editions and uncertainty | Affects every spatial join and cross-source risk attribution |
| G-08 | High | Freshness and temporal alignment | Consistent event/observation/forecast/publication timestamps and operational freshness thresholds | Source-specific clocks recorded in D2; PortWatch weekly update; IPA snapshot/listing lag; Ministry monthly; USGS annual; weather observations/forecasts | Define acceptable age by signal class; preserve all native timestamps and UTC offsets; validate timezone semantics before temporal joins | Prevents stale or future-dated data from being presented as current |
| G-09 | High | Material-level cargo identity at Indian ports | Shipment-level or port-by-material values for lithium, nickel, cobalt, graphite, copper and rare earths | Ministry broad all-port commodity groups; PortWatch broad cargo estimates; USGS annual production/reserves | Obtain authorized customs/trade or port-level commodity data; maintain separate product/material classification and uncertainty | Prevents unsupported port/material exposure scores |
| G-10 | High | Ground truth and predictive validation | Labelled disruption outcomes, observed route/asset effects, lead-time evaluation and error metrics | Feasibility tests and data-quality checks only; no outcome-labelled predictive dataset established | Define an evaluation design after scope and source set are stable; collect independent outcome labels; compare simple baselines before claiming predictive value | No predictive-accuracy claim can be made from current feasibility evidence |
| G-11 | Medium | Historical road movement and baseline depth | Freight-road history and stable baselines beyond limited bus typical profiles | Reclaim seven-day typical bus profile; OSM snapshots | Only pursue an authorized historical traffic source if temporal road analytics are essential | Limits trend and seasonality analysis |
| G-12 | Medium | Wider geographic parity | Comparable coverage and quality beyond Chennai/Kamarajar and selected fallback airports/ports | PortWatch broad global port set; OSM Southern Zone extract; Reclaim Chennai/MTC coverage; six-airport weather sample; OurAirports global files | Evaluate geographic scope based on the final use case; do not infer global coverage from a single regional extract or station sample | Limits claims about a globally comprehensive portfolio |
| G-13 | Medium | Official source-report synchronization | Fully synchronized reports, matrices and unresolved diagnostic details across Stage C and D1 | D1 reconciliation found DOC-1 Ministry alternative-layout diagnostic still open; DOC-5 Stage C formal closure not recorded | Keep those issues as separate Stage C close-out actions; do not silently resolve them through D3 | Prevents evidence drift and premature Stage C closure |
| G-14 | Medium | Cross-source spatial join validation | Measured geometry match confidence, segment correspondence, event footprint intersection and port/airport boundary quality | OSM way-node references, Reclaim LineStrings, OurAirports coordinates, UN/LOCODE area coordinates, GDACS Point geometries | Add only targeted offline geometry experiments where a chosen D4 bundle needs them; preserve ambiguity rather than forced matching | Limits confidence in multi-source risk attribution |

## 3. Access, licensing and operational dependency register

The state below is about the reviewed evidence and intended usage, not legal advice. A source may be publicly reachable while a particular use remains restricted.

| Source | Current D3 state | What is established | Remaining dependency |
|---|---|---|---|
| OSM / Geofabrik | Conditional use obligations | Open data under ODbL 1.0; attribution and share-alike obligations may apply to adapted databases | Review whether the actual database/product distribution triggers share-alike and how attribution is presented |
| OurAirports | Favourable reference-data terms | Publisher releases data to public domain | Maintain provenance and quality caveat; validate critical facility records |
| Reclaim.city own bus-speed measurements | Favourable for the measured bus-speed product | Provider says its measurements are CC BY 4.0 and may be saved/re-published with credit; traffic API has published limits/cache | Respect attribution, fair use and provider limits; do not extend licence to raw positions or police alerts |
| Reclaim.city police alerts | Not cleared by bus-speed licence | Alerts are derived from traffic police source material | Obtain source-owner permission before storing, republishing or selling underlying alert material |
| Open-Meteo Marine | Conditional on intended use | Free API has public request limits, non-commercial restriction and CC BY 4.0 attribution; education is listed as an example of non-commercial use | Confirm project status/deployment model and obtain commercial arrangement if required |
| IMF PortWatch | Permission gate open | Methodology says daily estimates for 2,071 ports; updated weekly; IMF terms require written permission for systematic downloading/reuse beyond stated exceptions | Written clarification for recurring extraction, storage, derived use, display and distribution |
| IPA reports | Permission gate open | Public index and tested PDFs were reachable and parsed | Clarify automated recurring retrieval, retention, derived summaries and display/republication |
| Ministry of Ports | More favourable, but source-content-specific | Current policy permits accurate attributed reproduction of site material; excludes third-party copyrighted content | Confirm the specific report contains no third-party material in reused sections; use restrained retrieval and preserve attribution/provenance |
| IMD Marine Products | Access blocked / untested | Current v1 routes and products documented | Obtain provider authorization and confirm account/token/IP requirements, request volume, live product fields, timestamp mapping and reuse permissions before any request |
| AviationWeather.gov | Rights unresolved | API documents worldwide METAR/TAF, 30-day data window and 100 requests/minute | Clarify persistence, derived use, display and redistribution rights for the intended application |
| GDACS | API availability documented | Free API and requested attribution; disclaimer warns of model uncertainty, validation need and no completeness/timeliness guarantee | Preserve attribution; corroborate with authoritative alerts; do not overstate the bounded query |
| USGS MCS 2026 CSV | Favourable data-release terms | Dedicated data release marked CC0 1.0, DOI 10.5066/P1WKQ63T | Preserve citation and metadata; keep companion report's third-party content separate |
| UN/LOCODE | Dataset-specific terms unresolved | General site terms are restrictive; footer says UN/CEFACT standards are CC BY 4.0 | Obtain written clarification that covers the actual raw archive, derived matching, retention and display; do not infer from footer alone |
| Mappls World Traffic | Deferred / not persistable on tested evidence | Tested flow samples were estimated, unidentified by segment/time and responses lacked Cache-Control | Revisit only with useful segment/time identity and a written or response-level retention basis |
| ArcGIS Traffic Map Service | Permission gated / not live tested | Documentation describes layers; no pilot-area live result | Esri benchmark permission, Resultant Output analytical-use rights and billing review |
| UN Comtrade | Live use blocked pending permission | Licence requires prior written permission for automated browsing/downloading/reuse | Obtain written permission before any live API or automated download experiment |
| NGA World Port Index | Deferred / access not validated in Stage C | Potential port physical/facility attributes are documented in secondary/official references; Stage C attempts did not retrieve usable records | Revisit only if a specific port-attribute gap remains after D4 scoping; validate official source/access and schema before use |

## 4. Known spatial and identity dependencies

| Area / entity | Current evidence | Unsafe assumption to avoid |
|---|---|---|
| Chennai Port | PortWatch port235; IPA named row; Ministry separate port totals; UN/LOCODE INMAA is area-level | Treating Chennai city code as terminal/gate identity |
| Kamarajar Port | PortWatch port534; IPA named row; Ministry separate port totals; UN/LOCODE INENR is a separate Ennore row with no tested coordinate | Treating Ennore code or area geometry as Kamarajar terminal geometry |
| Kattupalli | UN/LOCODE INKAT and INKTP are distinct RL rows | Substituting Kattupalli for Kamarajar |
| Chennai road approach | OSM geometry near reference; Reclaim bus LineStrings | Treating nearest road vertex or bus road as a truck-permitted port-gate route |
| Kamarajar road approach | OSM mapped ways; Reclaim only 14 lines, nearest about 4.25 km | Treating the bus feature count as full local road coverage |
| Chennai airport | OurAirports VOMM/MAA; weather station VOMM | Treating weather records as flight or cargo status |
| INS Dega / Visakhapatnam | OurAirports ident VEVZ; ICAO/GPS VOVZ | Matching only on the ident field |
| Bhogapuram | Separate OurAirports VOVI / VTZ record | Merging with INS Dega because both relate to the Visakhapatnam region |
| GDACS hazard events | Point geometries and timezone-naive timestamps in saved sample | Treating point proximity as affected asset or assigning UTC without evidence |

## 5. Candidate targeted follow-ups (not new D3 tests)

D3 required no new live requests. The following actions are only justified if a specific D4 decision depends on them, and any new live request must remain within the approved Stage C process:

1. **IMD:** pursue provider authorization first. A live port-warning/sea-area test is justified only if official warning coverage would materially change the maritime candidate set.
2. **Ministry:** inspect the unresolved 13-duplicate-label alternate-layout diagnostic if D4 intends to rely on the commodity table or an automated extractor; keep the current favourable copyright-policy clarification separate from parser integrity.
3. **PortWatch/IPA permissions:** obtain written clarification before planning recurrent acquisition. A new live run will not solve a licence question.
4. **Road freight:** search for a provider or authoritative dataset with truck/HGV semantics and pilot coverage before spending effort on another generic traffic API.
5. **Port geometry:** obtain authoritative Chennai Port and Kamarajar facility/gate references before evaluating a spatially precise route-risk model.
6. **UN/LOCODE:** clarify raw dataset terms and validate only the pilot codes that would be used by a chosen D4 bundle.
7. **GDACS:** run a selective geographic/event-footprint experiment only if broad hazard discovery is retained in D4 and the answer could change its role.
8. **Aviation operations:** identify a separate operational source only if the project's air-mode scope requires flight/cargo disruption rather than airport weather context.

These are not authorization to run the requests. The existing Stage C scope and access gates continue to apply.

## 6. D3 dependency conclusion

The most consequential dependencies are not missing parsers. They are missing real-world operational signals, exact asset identity/geometry, a rights-cleared India-specific material trade source and a ground-truth dataset for predictive evaluation.

D4 must explicitly state which gaps the chosen portfolio accepts, which conditional sources it carries, and which project claims are out of scope. D4 must not convert the current feasibility evidence into production approval or formal Stage C closure.
