# Stage B1 Consolidated Source Screening Matrix

**Research date:** 2026-12-24  
**Repository branch:** phase-2/source-feasibility  
**Scope:** all 79 candidate entries in the Stage A discovery inventory  
**Purpose:** decide which entries deserve deeper Stage B2 work, while reusing the 52 existing Stage B assessments and avoiding duplicate research.

## How to read this matrix

The 79 rows are **inventory entries**, not 79 distinct APIs. Some entries bundle multiple providers, repeat the same dataset, describe a protocol/standard, point to a portal rather than a specific dataset, or describe a routing/reference component rather than an operational data source.

B1 disposition meanings:

- **KEEP:** passes the quick relevance/access/coverage/complementarity screen and may advance to B2.
- **KEEP (BENCHMARK):** retain as a possible historical or aggregate evaluation dataset, not a live connector.
- **CONDITIONAL:** potentially useful, but only if the stated geography, product, access, licence or data-quality condition is satisfied.
- **DEFER:** not worth deeper work in the first pass; retain as a fallback or later option.
- **NOT A SOURCE:** a protocol, portal or distribution infrastructure, not a data provider in its own right.
- **DUPLICATE:** repeated or bundled entry that must map to an already assessed source.
- **REJECT:** does not justify a distinct operational source in the project's current design.

A KEEP result is not endpoint-tested, data-quality-checked, legally approved or approved for integration. The formal readiness lifecycle still applies.

## Consolidated decision matrix

| # | Stage A candidate | B1 disposition | Reason / decision | Existing assessment |
|---:|---|---|---|---|
| 1 | VesselFinder AIS API | **DEFER** | Commercial AIS with API key/credit plans; no suitable student entitlement or reuse terms established. | [Existing report](stage-b/vesselfinder-ais-api.md) |
| 2 | MarineTraffic AIS API | **DEFER** | Gated/commercial AIS; overlaps Kpler and VesselFinder and no academic low-cost route established. | [Grouped report](stage-b/marinetraffic-kpler-maritime-apis.md) |
| 3 | Kpler AIS API | **DEFER** | Gated/commercial AIS; overlaps MarineTraffic and VesselFinder; defer unless a permitted academic tier appears. | [Grouped report](stage-b/marinetraffic-kpler-maritime-apis.md) |
| 4 | Oceanbolt Data API | **DEFER** | Commercial maritime intelligence; pricing/entitlement and raw-data rights are not suitable for first-wave student use. | [Existing report](stage-b/oceanbolt-enterprise-api-and-maritime-intelligence.md) |
| 5 | IMF PortWatch | **KEEP** | Publicly queryable daily port activity table; distinct aggregate activity signal, but freshness, joins and reuse still require validation. | [Existing report](stage-b/imf-portwatch-api-and-datasets.md) |
| 6 | UKMTO | **CONDITIONAL** | Potential authoritative security warnings, but no supported public API established; legacy JSON URL remains unverified. | [Supplement](stage-b1/additional-screening-maritime-safety-hazards-and-routing.md) |
| 7 | NGA Maritime Safety Information | **CONDITIONAL** | Authoritative navigational-warning ecosystem; identify a regional coordinator and machine-readable delivery method first. | [Supplement](stage-b1/additional-screening-maritime-safety-hazards-and-routing.md) |
| 8 | NGA World Port Index | **KEEP** | Useful global port geometry and attributes to complement port activity data; verify IDs, CRS and terms. | [Existing report](stage-b/nga-world-port-index-reference-and-port-characteristics.md) |
| 9 | UN/LOCODE | **KEEP** | Multimodal port/inland location codes provide a useful stable reference layer; verify release edition and field coverage. | [Existing report](stage-b/un-locode-multimodal-location-reference.md) |
| 10 | Eurostat SeaRoute | **KEEP** | Keep as a route-calculation component if maritime routing is in scope; it is not an event/data feed. | [Supplement](stage-b1/additional-screening-maritime-safety-hazards-and-routing.md) |
| 11 | World Bank Container Port Performance Index | **KEEP (BENCHMARK)** | Annual global container-port efficiency benchmark; complementary to daily PortWatch but not live congestion. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 12 | UNCTAD maritime transport statistics | **KEEP (BENCHMARK)** | Global port-call, port-time, throughput and connectivity series for historical context, not live operations. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 13 | HERE Traffic API v7 | **CONDITIONAL** | Strong alternative road-flow/incident provider; compare only against TomTom on target roads, quota and terms. | [Existing report](stage-b/here-traffic-api-v7.md) |
| 14 | TomTom Orbis Maps Traffic API | **KEEP (CONDITIONAL ACCESS)** | Promising India traffic candidate with documented freemium product allowances; verify exact API product, target-road response and terms. | [Existing report](stage-b/tomtom-orbis-traffic-api-v2.md) |
| 15 | INRIX Traffic APIs | **DEFER** | Commercial authenticated alternative with no clear student quota; overlaps HERE and TomTom. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 16 | Uber Traffic & Incidents APIs | **DEFER** | Private APIs require explicit OAuth scopes; no self-service access or academic entitlement established. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 17 | OpenStreetMap | **KEEP** | Open global road/rail network reference; not live traffic or closure status; ODbL obligations apply. | [Existing report](stage-b/openstreetmap-transport-network-and-geofabrik-extracts.md) |
| 18 | Overpass API | **DEFER (METHOD)** | Shared query infrastructure for OSM, not an independent dataset; avoid relying on public instances for repeated ingestion. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 19 | Geofabrik extracts | **KEEP (DISTRIBUTION)** | Practical regional OSM extract distribution for reproducible network snapshots; it is not a distinct underlying data provider. | [Existing report](stage-b/openstreetmap-transport-network-and-geofabrik-extracts.md) |
| 20 | India Open Government Data Platform | **NOT A SOURCE** | Dataset catalogue/platform only; evaluate individual resources and their own API, update and licence terms. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 21 | IMD API catalogue | **CONDITIONAL** | Official catalogue contains marine and NHAI highway warning products; exact endpoints, schema, access and reuse need verification. | [Existing marine report](stage-b/imd-india-marine-weather-and-port-warning-apis.md); [road screen](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 22 | Indian Railways NTES web services | **DEFER (ACCESS-GATED)** | Passenger station-board integration material is credential-controlled; not a public freight feed. | [Existing report](stage-b/indian-railways-ntes-live-station-api.md) |
| 23 | GTFS Realtime | **NOT A PROVIDER** | Open specification/protocol; must select a real agency feed with its own coverage and terms. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 24 | Entur real-time feeds | **DEFER** | Technically strong Norway public-transport feeds, but geographically narrow and passenger-oriented, not India/global freight. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 25 | UK Rail Data Marketplace | **CONDITIONAL** | Potential UK rail disruption products; only relevant if Great Britain is in the chosen network and a product is licensed for use. | [Existing reports](stage-b/nationalrail-disruptions-api-rdm.md), [Network Rail](stage-b/network-rail-open-data-train-movements.md), [Darwin](stage-b/darwin-real-time-train-information-rdm.md) |
| 26 | OpenRailwayMap / OSM rail features | **DUPLICATE** | Treat rail features as part of the OSM network layer, not a separate live provider. | [OSM report](stage-b/openstreetmap-transport-network-and-geofabrik-extracts.md); [supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 27 | AviationWeather.gov Data API | **KEEP** | Well-documented global METAR/TAF/SIGMET data; useful for aviation weather context but not flight status/closure confirmation. | [Existing report](stage-b/aviationweather-gov-data-api.md) |
| 28 | ICAO API Data Service | **CONDITIONAL** | Official aviation datasets, but trial/sample access does not establish a free continuing entitlement or broad reuse rights. | [Existing report](stage-b/icao-api-data-service.md) |
| 29 | Cirium Sky API | **DEFER** | Commercial/contract-based flight status and NOTAM products; overlapping alternatives and no suitable free research entitlement established. | [Existing reports](stage-b/cirium-sky-flight-status-and-stream.md), [NOTAM](stage-b/cirium-sky-notams-api.md) |
| 30 | FlightAware AeroAPI / Firehose | **CONDITIONAL** | Potential bounded academic flight-status source; eligibility, Personal plan limits and derivative-data restrictions must be confirmed before use. | [Existing report](stage-b/flightaware-aeroapi.md) |
| 31 | OurAirports data | **KEEP** | Low-cost global airport/runway/reference CSVs; community-maintained, so validate target-region completeness and provenance. | [Existing report](stage-b/ourairports-global-airport-runway-reference-data.md) |
| 32 | US BTS Airline On-Time data | **KEEP (BENCHMARK)** | Large historical US domestic flight delay/cancellation dataset; useful only for a US evaluation, not global cargo tracking. | [Supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 33 | Eurostat air transport statistics | **KEEP (BENCHMARK)** | European freight/mail and flight aggregates; useful if Europe is in scope, with release lag and no shipment identities. | [Supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 34 | ICAO API Data Samples | **DUPLICATE / REFERENCE** | Sample catalogue illustrates fields but is not a separate production data service or access entitlement. | [ICAO report](stage-b/icao-api-data-service.md) |
| 35 | Open-Meteo Marine API | **KEEP (CONDITIONAL LICENCE)** | Accessible marine forecast/reanalysis data; confirm free non-commercial API terms, attribution, grid semantics and storage use. | [Existing report](stage-b/open-meteo-weather-and-marine-apis.md) |
| 36 | Copernicus Marine Service | **CONDITIONAL** | Valuable global marine model/satellite/in-situ products, but product selection, account access and NetCDF/Zarr processing add complexity. | [Existing report](stage-b/copernicus-marine-data-store-ocean-physics-and-wave-products.md) |
| 37 | NOAA National Data Buoy Center | **CONDITIONAL (US REGION)** | Direct observations add value near US stations, but geographic coverage is not global or uniform. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 38 | NOAA ICOADS | **CONDITIONAL** | Global historical and preliminary near-real-time ship/buoy observations; complex formats/QC and heterogeneous coverage require a clear use case. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 39 | India Meteorological Department (IMD) | **CONDITIONAL** | High-value India-specific marine warnings; exact current API access/auth, payload quality and terms are unverified. | [Existing report](stage-b/imd-india-marine-weather-and-port-warning-apis.md) |
| 40 | WMO WIS 2.0 | **NOT A SOURCE / DEFER** | Data discovery and distribution infrastructure; each underlying publisher dataset must be selected and assessed separately. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 41 | US National Weather Service API | **DEFER (US REGION)** | Useful US weather alert/forecast service but regional and overlapping with the current weather layer for an India-first project. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 42 | WMO/NOAA cyclone archives, including HURDAT2 | **CONDITIONAL (BENCHMARK)** | Long historical track records for Atlantic and Northeast/North Central Pacific; not global or live and not Indian Ocean coverage. | [Supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 43 | GDACS | **KEEP** | Global structured disaster discovery with multiple hazard types; validate geometry, alert semantics, update fields and licence. | [Existing report](stage-b/gdacs-multi-hazard-api.md) |
| 44 | USGS Earthquake Feeds | **KEEP** | Public GeoJSON earthquake feed already parsed once through hosted retrieval; local retest, full quality and terms remain pending. | [Existing report](stage-b/usgs-earthquake-catalog-and-feeds.md) |
| 45 | NASA FIRMS | **CONDITIONAL** | Potential global satellite fire detections; free key required and product-specific latency/quality/terms need checking. | [Existing report](stage-b/nasa-firms-active-fire-api.md) |
| 46 | Copernicus CEMS Rapid Mapping | **CONDITIONAL** | Public activations and event-specific mapped products can add impact geometry, but publication latency/product availability vary. | [Existing report](stage-b/copernicus-ems-rapid-mapping-api.md) |
| 47 | Copernicus GloFAS | **CONDITIONAL** | Useful river-flood forecasts for river corridors; not observed flood extent or transport closure. | [Existing report](stage-b/glofas-global-flood-forecast-and-reanalysis.md) |
| 48 | Copernicus Global Flood Monitoring | **CONDITIONAL** | Satellite-observed flood extent is complementary to GloFAS forecast; verify product geometry, time lag, QC and access before deeper work. | [Supplement](stage-b1/additional-screening-maritime-safety-hazards-and-routing.md) |
| 49 | NOAA/NHC data archive | **DUPLICATE** | HURDAT2 archive entry duplicates the cyclone archive in row 42; no separate connector needed. | [Benchmark supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 50 | ACLED API | **CONDITIONAL** | Potential georeferenced conflict/unrest context, but account access, eligibility, quota, geography and redistribution conditions need review. | [Existing report](stage-b/acled-conflict-and-disorder-events-api.md) |
| 51 | UCDP API and datasets | **CONDITIONAL (BENCHMARK)** | Useful georeferenced conflict-event history under documented dataset licence; release lag and operational relevance differ from live incident reporting. | [Existing report](stage-b/ucdp-georeferenced-conflict-events-api-and-datasets.md) |
| 52 | GDELT Project | **DEFER (SECONDARY)** | Broad news/event discovery is noisy and previously encountered rate/duplication challenges; never use as verified evidence. | [Existing report](stage-b/gdelt-global-news-and-event-datasets.md) |
| 53 | OFAC Sanctions List Service | **CONDITIONAL (REFERENCE)** | Official US sanctions reference can support entity screening, but jurisdiction, matching accuracy and use case must be defined. | [Existing report](stage-b/ofac-sanctions-list-service-sdn-and-non-sdn-data.md) |
| 54 | UN Security Council Consolidated List | **CONDITIONAL (REFERENCE)** | Official UN sanctions reference, useful only for a defined entity-compliance use case; not a transport disruption feed. | [Existing report](stage-b/un-security-council-consolidated-sanctions-list.md) |
| 55 | WTO Trade Monitoring Database | **CONDITIONAL (POLICY CONTEXT)** | Potential trade-policy measures affecting supply chains, but notifications/verification lag and product classification need examination. | [Existing report](stage-b/wto-trade-monitoring-database-tmdb.md) |
| 56 | WTO Quantitative Restrictions Database | **CONDITIONAL (POLICY CONTEXT)** | Potentially relevant product-level import/export restrictions; check notification completeness, HS mapping and update lag. | [Existing report](stage-b/wto-quantitative-restrictions-database-and-api.md) |
| 57 | India DGFT notifications | **CONDITIONAL (POLICY CONTEXT)** | High relevance to India import/export restrictions, but machine-readable delivery and reliable update monitoring are unresolved. | [Existing report](stage-b/india-dgft-regulatory-updates-and-itc-hs-policy-notifications.md) |
| 58 | UN Comtrade API | **KEEP (BENCHMARK)** | Global country/partner/product trade context; useful for material dependency baselines but not supplier- or shipment-level visibility. | [Existing report](stage-b/un-comtrade-international-trade-statistics-api.md) |
| 59 | World Bank Commodity Markets / Pink Sheet | **CONDITIONAL (BENCHMARK)** | Monthly/annual commodity-price context could support material-risk scenarios, but no live supply shortage or shipment evidence. | [Existing report](stage-b/world-bank-pink-sheet-commodity-price-data.md) |
| 60 | US Energy Information Administration API | **DEFER / CONDITIONAL** | Useful only if a defined energy dependency and US energy series matter; free key and dataset-specific coverage/schema required. | [Existing report](stage-b/us-energy-information-administration-eia-open-data-api.md) |
| 61 | London Metal Exchange | **DEFER** | Commercial/licensing-sensitive market data; avoid detailed market-data integration absent academic rights and a clearly justified need. | [Existing report](stage-b/london-metal-exchange-lme-market-data-and-ev-metals-prices.md) |
| 62 | USGS Mineral Commodity Summaries | **KEEP (BENCHMARK)** | Authoritative annual mineral supply/reserve/production context for battery materials; not a live shortage monitor. | [Existing report](stage-b/usgs-mineral-commodity-summaries-and-2026-data-release.md) |
| 63 | Eurostat trade and industrial statistics | **DEFER** | Portal is too broad; pick a named series only if a European country/material question is defined. | [Supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 64 | WTO trade datasets | **DUPLICATE / UMBRELLA** | Umbrella catalogue overlaps the separately assessed WTO TMDB and QR datasets; do not count as a separate connector. | [WTO TMDB](stage-b/wto-trade-monitoring-database-tmdb.md); [WTO QR](stage-b/wto-quantitative-restrictions-database-and-api.md) |
| 65 | ReliefWeb API | **DEFER / RIGHTS REVIEW** | Humanitarian reports could aid discovery, but appname approval and publisher-level content rights make automated persistence uncertain; overlaps disaster/news sources. | [Existing report](stage-b/reliefweb-humanitarian-reports-and-disasters-api.md) |
| 66 | GDELT DOC API | **DUPLICATE** | DOC is a GDELT news-search interface, not an independent provider alongside the GDELT Project entry. | [GDELT report](stage-b/gdelt-global-news-and-event-datasets.md) |
| 67 | UN/LOCODE | **DUPLICATE** | Repeated location-reference entry from row 9. | [Existing report](stage-b/un-locode-multimodal-location-reference.md) |
| 68 | NGA World Port Index | **DUPLICATE** | Repeated port-reference entry from row 8. | [Existing report](stage-b/nga-world-port-index-reference-and-port-characteristics.md) |
| 69 | OurAirports | **DUPLICATE** | Repeated airport-reference entry from row 31. | [Existing report](stage-b/ourairports-global-airport-runway-reference-data.md) |
| 70 | OpenStreetMap / Geofabrik | **DUPLICATE / BUNDLED** | Repeated OSM/Geofabrik network-reference entry from rows 17 and 19. | [OSM report](stage-b/openstreetmap-transport-network-and-geofabrik-extracts.md) |
| 71 | Natural Earth | **DEFER / OPTIONAL MAP** | Public-domain small-scale base geography; too coarse for transport network or facility exposure matching. | [Supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 72 | World Bank / international statistical geographies | **REJECT AS DISTINCT SOURCE** | Broad macro/reference umbrella, not a transport or disruption product; use a named country indicator only if a specific analytical need arises. | [Supplement](stage-b1/additional-screening-benchmarks-and-context.md) |
| 73 | Ministry of Ports, Shipping and Waterways: Cargo Traffic at Major Ports | **KEEP (BENCHMARK)** | Official India port cargo statistics; potentially useful as an aggregate historical baseline, not live vessel/closure evidence. | [Existing report](stage-b/india-ministry-ports-monthly-cargo-traffic-statistics.md) |
| 74 | Indian Ports Association | **CONDITIONAL** | Daily vessel position sample is a stale aggregate PDF; retain only if current dated reports are published consistently and terms allow use. | [Supplement](stage-b1/additional-screening-maritime-and-marine-observations.md) |
| 75 | Department of Commerce: TRADESTAT | **KEEP (BENCHMARK)** | India monthly product/country trade statistics add domestic context, with reporting lag and no shipment-level tracking. | [Existing report](stage-b/india-tradestat-dgcis-monthly-merchandise-trade-database.md) |
| 76 | Trade Intelligence and Analytics Portal | **DEFER / DUPLICATE** | Overlaps DGCIS/TRADESTAT data; CAPTCHA and export constraints reduce value of a second ingestion path. | [Existing report](stage-b/india-trade-intelligence-and-analytics-tia-portal.md) |
| 77 | Open Government Data Platform: Flight Schedule | **DEFER / REFERENCE** | Half-yearly schedule data are not current flight tracking; only use if a tested resource is needed for synthetic schedule context. | [Supplement](stage-b1/additional-screening-road-rail-and-catalogues.md) |
| 78 | Indian Railways: FOIS | **CONDITIONAL / HIGH RELEVANCE** | Freight operations data would fill an important rail gap, but the reviewed material does not prove public API access or reuse rights; pursue official access clarification only. | [Existing report](stage-b/indian-railways-fois.md) |
| 79 | Indian Railways NTES/IPIS integration material | **DUPLICATE** | Same passenger station-board integration family already assessed in row 22; not a public freight API. | [NTES report](stage-b/indian-railways-ntes-live-station-api.md) |

## What the screen says

1. **Do not integrate every provider.** In particular, choose no more than one road traffic provider after the B2 comparison of TomTom and HERE. INRIX and Uber do not justify parallel research now.
2. **Separate freight operations from passenger transit.** FOIS is the important India rail freight candidate, but public programmatic access and reuse rights are unresolved. NTES is passenger/station-board oriented and access-controlled. GTFS-RT is a standard, not a feed.
3. **Keep network data separate from operational status.** OSM/Geofabrik, NGA WPI, UN/LOCODE and OurAirports are references. SeaRoute is route calculation. None proves a route is currently open.
4. **Keep environmental data separate from closures.** IMD, Open-Meteo, AviationWeather, NDBC, ICOADS, GloFAS and GFM describe different observations, forecasts or hazards. A weather/hazard record must not become a transport closure without independent evidence.
5. **Use benchmarks only for defined evaluation questions.** UNCTAD, CPPI, BTS, Eurostat, UN Comtrade, USGS mineral summaries, TRADESTAT and Pink Sheet may help historical context, but they are not live supplier/shipment monitoring.
6. **Avoid unnecessary commercial dependencies.** VesselFinder, MarineTraffic, Kpler, Oceanbolt, Cirium, LME and other commercial products remain deferred or conditional unless a clearly permitted educational entitlement and reasonable cost are established.
7. **Protect source provenance and licence boundaries.** Permission to view/analyse a dataset does not automatically permit automation, persistent storage, display or redistribution. Check each permission separately.

## Suggested B2 work queue

B2 should now focus on the strongest survivors and the unresolved conditions that could change the architecture. A reasonable starting queue is:

### Operational and observation candidates
- IMF PortWatch: record freshness, fields, pagination, port identifiers and terms.
- GDACS and USGS: event ID stability, update/revision behaviour, geometry and history.
- IMD: exact India marine and highway product access, response schemas, issue/validity fields and permitted use.
- Open-Meteo Marine: returned model grid coordinates, forecast/reanalysis semantics, units and non-commercial terms.
- OSM/Geofabrik, NGA WPI and UN/LOCODE: select only the reference layers actually needed and test identifier compatibility.
- TomTom Orbis v2, with HERE as an alternative comparator: one target-road sample and exact product quota/terms.
- AviationWeather.gov: target-airport sample, station and validity semantics, missing-data behaviour.
- FOIS: official access clarification for freight data. Stop deeper integration planning if no permitted external access exists.
- AAI NOTAM/AIM: official access eligibility and data format, especially for Indian airspace.

### Conditional specialist candidates
- Copernicus Marine, CEMS Rapid Mapping, GloFAS and Global Flood Monitoring: select only the product that adds a distinct observation/forecast/impact layer for the chosen geography.
- FlightAware Personal: only after confirming academic eligibility and that the derivative/display/storage limitations match the project.
- UK Rail Data Marketplace: only if Great Britain is deliberately selected as a rail region.
- UKMTO/NGA navigational warnings: only after establishing an official supported machine-readable source or a permitted manual evidence workflow.
- NOAA ICOADS/NDBC: only if US or ship/buoy observation coverage fills a demonstrated marine-data gap.

### Historical and contextual datasets
Choose at most a small number based on the evaluation design: CPPI/UNCTAD for maritime baselines; BTS or Eurostat air statistics for a specific regional flight baseline; UN Comtrade/TRADESTAT/USGS Minerals for material-trade context. Do not ingest all statistical datasets into the live monitoring pipeline.

This queue is a prioritisation proposal, not a source approval list. B2 must verify current documentation, exact product/version, access, quota, terms, field definitions and data semantics before any Stage C endpoint testing.

## Research files

- [Road, rail and government catalogue screen](stage-b1/additional-screening-road-rail-and-catalogues.md)
- [Maritime and marine observation screen](stage-b1/additional-screening-maritime-and-marine-observations.md)
- [Maritime safety, hazards and routing screen](stage-b1/additional-screening-maritime-safety-hazards-and-routing.md)
- [Historical benchmarks and context screen](stage-b1/additional-screening-benchmarks-and-context.md)
- [Stage A discovery inventory](source-discovery-inventory.md)
- [Existing Stage B source reports](stage-b/)

## B1 completion status

**The 79-entry inventory has been screened at the candidate level.** Existing Stage B reports were reused rather than rewritten; the new supplemental reports document previously uncovered candidate families. This completes the B1 triage pass only. It does not mean all entries have passed detailed technical verification, and it does not approve any source for integration.

**Next stage:** Stage B2 deep evaluation of the KEEP and selected CONDITIONAL candidates. Stage C endpoint probes should follow only after the B2 shortlist and test plan are agreed.
