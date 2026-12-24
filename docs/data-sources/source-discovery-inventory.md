# SupplySentry2 — Stage A Source Discovery Inventory

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** A — broad source discovery  
**Status:** discovery inventory only; no source is approved for integration.

## Purpose and scope

This inventory maps candidate sources that may help detect, locate, describe, corroborate or evaluate supply-chain disruptions. It deliberately covers more than live transport feeds: static network data, weather and hazard observations, official restrictions, conflict and sanctions datasets, trade and commodity context, industry reporting, and historical evaluation datasets are also included.

The project scope remains multi-modal. Maritime, road, rail and air are all in scope for discovery. Inland waterways and multimodal trade links are included where useful. Stage A is not the stage for choosing connectors or designing agents.

## How to interpret the inventory

A candidate can serve one or more different roles:

- **Operational event:** a reported incident, restriction, closure, warning or service disruption.
- **Activity/position:** an estimate or observation of vessel, aircraft, train, port or network activity.
- **Environmental condition:** measured or forecast weather, ocean, flood, fire or other hazard data.
- **Reference/network:** locations, boundaries, roads, railways, ports, airports or route geometry.
- **Context/early signal:** conflict, sanctions, trade restrictions, strikes, supplier announcements, commodity or news information.
- **Historical/evaluation:** records for retrospective experiments, baselines or scenario calibration.

A source's presence in this inventory does not mean it is reliable, free, accessible without credentials, legally reusable, current, or suitable for operational decisions. Those questions belong to Stages B–D.

## Candidate inventory

### 1. Maritime transport

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [VesselFinder AIS API](https://api.vesselfinder.com/docs/) | Live vessel positions, voyage data, vessel particulars and port-call arrivals/departures | Official API docs describe JSON by default and optional XML; API key; credit-based and subscription methods. Commercial pricing needs separate review. | Documentation found; paid/access terms to evaluate |
| [MarineTraffic AIS API](https://servicedocs.marinetraffic.com/) | Vessel positions, vessel events, port calls and vessel reference data | API key and contract-specific call frequency; docs state a technical ceiling of 100 requests/minute per key for a documented event API. Product access and pricing are contract-dependent. | Documentation found; gated |
| [Kpler AIS API](https://developers.kpler.com/spec/ais) | Latest and historical AIS position information, vessel tracking and maritime traffic analysis | Official docs describe JSON/CSV output and a documented rate limit of 300 requests/minute for the referenced AIS API. Account and entitlement details still need checking. | Documentation found; access to evaluate |
| [Oceanbolt Data API](https://openapi.oceanbolt.com/) | Vessel/port activity, congestion, tonnage, speed, trade flows and dry-bulk shipping analytics | Commercial maritime data platform with REST/OpenAPI documentation. Pricing and sample entitlement are not established here. | Documentation found; commercial candidate |
| [IMF PortWatch](https://portwatch.imf.org/) | Daily port-level activity and shipping/trade-flow indicators | ArcGIS REST layer metadata was retrieved in the earlier research pass. Layer 0 is a table, not a spatial layer; actual row query, latest date, completeness and port-ID joins remain to be tested. Activity estimates are not manifests or named shipment tracking. | Metadata retrieved; row-level testing pending |
| [UKMTO](https://www.ukmto.org/) | Maritime security incidents, warnings and advisories | Official public reporting and advisory pages exist. The legacy endpoint previously observed by the project is not yet confirmed as a supported public API. | Candidate; endpoint ownership/stability unresolved |
| [NGA Maritime Safety Information](https://www.nga.mil/resources/Maritime_Safety_Products_and_Services.html) | Navigational warnings and maritime safety notices | Official regional safety products and publications; a stable global public machine-readable warning API was not established in the initial review. | Candidate; machine-readable access unresolved |
| [NGA World Port Index](https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer) | Static port locations, identifiers and port attributes | Public ArcGIS FeatureServer candidate; useful as reference data and potential join target for port-level activity. | Documentation/metadata found; query and joins pending |
| [UN/LOCODE](https://unece.org/trade/uncefact/unlocode) | Standardized trade and transport location codes, including ports and inland locations | UNECE publishes country/location code releases and downloadable CSV/text/database formats. Release cadence is periodic, not real-time. | Official reference dataset identified |
| [Eurostat SeaRoute](https://eurostat.github.io/searoute/) | Compute route geometry through a predefined maritime network | Open-source route-calculation library; this is a routing component, not a disruption/event source or live vessel-routing service. | Documentation found; evaluate separately |
| [World Bank Container Port Performance Index](https://www.worldbank.org/en/topic/transport/publication/cppi) | Historical port performance and time-in-port benchmarking | Useful for retrospective comparisons, not live congestion or named shipment tracking. | Historical benchmark candidate |
| [UNCTAD maritime transport statistics](https://unctad.org/topic/transport-and-trade-logistics/review-of-maritime-transport) | Fleet, trade, connectivity and maritime-sector indicators | Reports/statistical material provide structural context, generally not a live operations feed. Exact machine-readable series and download options need cataloguing in Stage B. | Context/benchmark candidate |

### 2. Road transport and land logistics

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [HERE Traffic API v7](https://docs.here.com/traffic-api/reference/traffic-api-v7-getincidents) | Traffic flow and geospatial road incidents | JSON API with spatial filters; account/API access and product coverage/quotas must be checked for the actual target roads. India coverage is listed in HERE documentation. | Documentation found; access/quotas to evaluate |
| [TomTom Orbis Maps Traffic API](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/introduction) | Traffic incidents, traffic flow and segment conditions | Product-specific freemium allowances and API-key access; India is listed for incidents and flow in the coverage docs. Exact product and quota must be matched carefully. | Documentation found; potential low-cost candidate |
| [INRIX Traffic APIs](https://docs.inrix.com/) | Road incidents, traffic flow and safety alerts | Commercial traffic-data platform; documented incident requests use bearer-token authentication and geographic filters. Price and trial access require evaluation. | Documentation found; commercial candidate |
| [Uber Traffic & Incidents APIs](https://developer.uber.com/docs/maps/traffic-incidents/introduction) | Road-segment speeds, closures, accidents, roadworks and incidents | JSON over HTTPS; documentation describes private APIs requiring granted scopes and OAuth 2.0 client credentials. | Documentation found; access-gated |
| [OpenStreetMap](https://www.openstreetmap.org/) | Road network geometry, road classes, access restrictions and connectivity | Open geographic database; not live traffic or a guaranteed current closure feed. ODbL attribution/share-alike obligations must be reviewed. | High-value reference candidate |
| [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API) | Query selected OSM road/transport features by region | Shared query service; public instances have usage limits. Better for small exploratory queries than repeated production polling. | Candidate; endpoint policy to evaluate |
| [Geofabrik extracts](https://download.geofabrik.de/) | Regional OSM road and transport network files | Free country/region extracts in formats such as OSM PBF and GeoPackage; typically refreshed daily. ODbL applies. | High-value download candidate |
| [India Open Government Data Platform](https://data.gov.in/) | Government datasets and APIs, potentially roads, highways, accidents and transport statistics | Dataset/API availability varies by department; registered access and API keys may be needed. The actual relevant dataset list still needs systematic search. | Discovery portal; dataset-by-dataset review needed |
| [IMD API catalogue](https://api.imd.gov.in/public/api_reference.html) | Weather warnings and highway-related nowcasts/warnings | API catalogue lists NHAI highway nowcast and five-day warning products, as well as rain and severe-weather warnings. The exact highway endpoint/schema and access model need testing. | Documentation found; exact road products unresolved |

### 3. Rail transport

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [Indian Railways NTES web services](https://rb.indianrailways.gov.in/uploads/directorate/tele_comm/ImpLetters/API_based_NTES-IPIS_Integration.pdf) | Live station boards and train arrival/departure information | Published integration document describes POST/JSON-style requests and customer credentials supplied separately. The documented service is intended for authorized station display integrations, not an anonymous public API. | Documentation found; access-gated |
| [GTFS Realtime](https://gtfs.org/documentation/realtime/) | Transit trip updates, vehicle positions and service alerts | Open specification, not a data provider by itself. Individual agencies publish their own feeds, commonly using Protocol Buffers. Feed availability and terms are agency-specific. | Standard identified; provider search required |
| [Entur real-time feeds](https://developer.entur.org/pages-real-time-intro/) | Public transport trip updates, vehicle positions and service alerts | Example of a national/regional GTFS-RT implementation; documented update frequency is 15 seconds for its described feed. Coverage is Norway, not global. | Example provider; not a global rail source |
| [UK Rail Data Marketplace](https://raildata.org.uk/) | UK train service disruptions, bulletins and rail operations data | Marketplace access and product onboarding are required. Its disruption documentation describes station/service incident and bulletin data. | Candidate; access and licensing to evaluate |
| [OpenRailwayMap / OSM rail features](https://www.openrailwaymap.org/) | Static railway network and infrastructure geography | Derived from OSM; useful for network context, not live train operations. ODbL considerations apply. | Reference candidate |

### 4. Aviation and airports

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [AviationWeather.gov Data API](https://aviationweather.gov/data/api/) | Global METAR/TAF, SIGMET and aviation weather reports | Official docs describe JSON, GeoJSON, CSV, XML, IWXXM and raw text depending on product; queryable history up to 30 days with rate and result limits. It is weather, not flight-status data. | Documentation found; endpoint probe pending |
| [ICAO API Data Service](https://www.icao.int/api-data-service) | Aviation reference and performance data, authority-sourced datasets | Official portal describes multiple APIs and sample access. Trial/sample access is not proof of free production use. | Candidate; entitlement and formats to evaluate |
| [Cirium Sky API](https://developer.studios.cirium.io/) | Flight status, schedules, aircraft positions, NOTAMs and aviation data | Commercial API family. NOTAM docs describe contract-based access and caching. | Documentation found; gated/commercial |
| [FlightAware AeroAPI / Firehose](https://www.flightaware.com/commercial/aeroapi/) | Flight status, positions, historical and streamed flight information | Pull API and push/streaming options; pricing and usage depend on product/plan. No shipment manifest should be inferred from flight status. | Documentation found; commercial candidate |
| [OurAirports data](https://ourairports.com/data/) | Airport, runway, frequency, navigation-aid and country reference data | Open CSV downloads; repository says files are generated daily, with individual files changing at different rates. Community-maintained reference data; validate completeness for the target region. | Download candidate |
| [US BTS Airline On-Time data](https://transtats.bts.gov/) | Historical flight delays, cancellations, diversions and schedule performance | Historical US domestic benchmark, with release lag. Not a live global operational feed and not a cargo manifest. | Historical evaluation candidate |
| [Eurostat air transport statistics](https://ec.europa.eu/eurostat/web/transport/information-data/air-transport) | European air passenger/freight/flight indicators | Statistical releases and historical series; useful for context and evaluation rather than real-time monitoring. | Historical/context candidate |
| [ICAO API Data Samples](https://www.icao.int/api-data-samples) | Sample aeronautical data, including NOTAM examples | Useful for understanding possible structures; samples do not establish production API entitlement. | Sample/reference candidate |

### 5. Inland waterways, marine environment and weather

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [Open-Meteo Marine API](https://open-meteo.com/en/docs/marine-weather-api) | Marine forecasts and historical ocean reanalysis | JSON API; free tier is described for non-commercial use, with paid commercial options. Forecast and reanalysis products must be labelled separately from in-situ observations. | Documentation found; payload probe pending |
| [Copernicus Marine Service](https://marine.copernicus.eu/) | Global ocean model, satellite and in-situ observations | Free account registration; official Toolbox/API and services support programmatic data access. Formats include NetCDF and cloud-optimised Zarr, depending on product. | High-value candidate; data-product selection needed |
| [NOAA National Data Buoy Center](https://www.ndbc.noaa.gov/) | Coastal and offshore station observations, wind, wave and ocean conditions | Multiple data access methods and station files; geographic coverage is strongest in NOAA-supported regions, not uniform globally. | Observation candidate; formats/freshness to inspect |
| [NOAA ICOADS](https://www.ncei.noaa.gov/products/international-comprehensive-ocean-atmosphere-data-set) | Historical and near-real-time surface marine observations from ships, buoys and platforms | Freely distributed worldwide; products include IMMA and NetCDF, with gridded summaries and long historical coverage. | Historical/NRT research candidate |
| [India Meteorological Department (IMD)](https://api.imd.gov.in/public/api_reference.html) | Port warnings, sea-area bulletins, coastal bulletins, fishermen warnings, cyclone tracks and wider weather products | Official API catalogue identifies marine endpoints and JSON-like sample structures. Some older documented interfaces may require IP whitelisting; current access process must be confirmed. | High-value India-specific candidate; access test pending |
| [WMO WIS 2.0](https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/wmo-information-system-wis/wis2-overview) | Discovery and distribution of meteorological data from national providers | Global discovery catalogue, MQTT notifications and HTTP caches. WMO core data are available without access restrictions through Global Cache; recommended data may have provider-level controls. | Discovery infrastructure candidate |
| [US National Weather Service API](https://www.weather.gov/documentation/services-web-api) | Forecasts, alerts and observations | JSON-LD API for US geography; documentation says the public data are free, with rate limits. Regional US coverage only. | Regional weather candidate |
| [WMO/NOAA cyclone archives, including HURDAT2](https://www.nhc.noaa.gov/data/) | Historical cyclone tracks, intensity and storm records | Useful for retrospective hazard experiments; basin/time coverage is specific and the archive is not a live warning service. | Historical benchmark candidate |

### 6. Natural hazards and emergency mapping

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [GDACS](https://www.gdacs.org/) | Global earthquake, tropical cyclone and flood alerts | Free API documentation; supports event searches and geospatial outputs, including GeoJSON, with XML feeds also available. Attribution and disclaimer terms apply. | High-priority cross-modal candidate; probe pending |
| [USGS Earthquake Feeds](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php) | Recent and historical earthquake event feeds | Public GeoJSON/GeoJSONP feeds with event IDs, times, magnitudes, locations and update metadata. A past-day feed was retrieved and parsed in the earlier research pass. | Hosted response parsed; local retest pending |
| [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/) | Satellite-derived active-fire detections | Free MAP_KEY required; official usage guide describes a transaction limit of 5,000 per 10-minute window for the documented key status endpoint. Formats and product-specific limits need checking. | Documentation found; key required |
| [Copernicus CEMS Rapid Mapping](https://mapping.emergency.copernicus.eu/) | Event-specific mapped flood, fire, earthquake, industrial accident and other impacts | Public API lists activations and product metadata; downloadable products can include vector/raster files and geospatial layers. Activation itself is restricted to designated authorities, but published products are publicly viewable/downloadable except sensitive activations. | Public data candidate; product latency/coverage to assess |
| [Copernicus GloFAS](https://global-flood.emergency.copernicus.eu/) | Global river-flood forecasts and hydrological outlooks | Forecast context, not observed road/rail/port closure. Access and product-specific data formats need Stage B review. | Forecast candidate |
| [Copernicus Global Flood Monitoring](https://global-flood.emergency.copernicus.eu/) | Satellite-derived flood extent/water observations | Observed flood-footprint product; distinct from flood forecast and event mapping. Product availability and latency vary. | Observation candidate |
| [NOAA/NHC data archive](https://www.nhc.noaa.gov/data/) | Historical tropical cyclone track and intensity data | HURDAT2 historical text files; basin coverage limited. | Historical benchmark candidate |

### 7. Geopolitical, conflict, sanctions and trade-policy context

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [ACLED API](https://acleddata.com/api-documentation/getting-started) | Political violence, demonstrations and strategic developments | Requires myACLED account and authentication; JSON and CSV formats documented. Access eligibility, use limits and redistribution terms need review. | Documentation found; account required |
| [UCDP API and datasets](https://ucdp.uu.se/apidocs/) | Georeferenced conflict events and organised violence datasets | REST API returns JSON; dataset downloads are free under CC BY 4.0 with citation requirements. API docs state a 5,000-request/day quota and token request process. Dataset definitions and release lag need review. | Strong historical/context candidate |
| [GDELT Project](https://www.gdeltproject.org/) | Global news/event discovery and media monitoring | DOC API supports query-based article discovery and JSON/JSONFeed-style outputs; GDELT event data and update products differ. Query limits and data semantics must be investigated before use. | Candidate; prior project tests showed collection/deduplication challenges |
| [OFAC Sanctions List Service](https://sanctionslist.ofac.treas.gov/) | Official US sanctions designations, including listed entities, vessels and aircraft | Downloadable XML/CSV data files; list updates and delta archives. Not an incident feed; relevance depends on entity matching and applicable jurisdiction. | Official reference candidate |
| [UN Security Council Consolidated List](https://main.un.org/securitycouncil/en/sanctions/un-sc-consolidated-list) | UN sanctions-listed individuals and entities | Official XML, HTML and PDF formats. Regulatory reference dataset, not a live transport event feed. | Official reference candidate |
| [WTO Trade Monitoring Database](https://data.wto.org/dataset/wto_tmdb) | Trade-policy measures affecting goods and services | Measures include tariffs, non-tariff barriers, quantitative restrictions and trade-facilitating actions; member-submitted data may be subject to verification. | Official policy-context candidate |
| [WTO Quantitative Restrictions Database](https://data.wto.org/dataset/ext_qr) | Import/export prohibitions and other quantitative restrictions, by product/HS code | Useful for product-specific trade restrictions; notification completeness/timing and download/API access need evaluation. | Official policy-context candidate |
| [India DGFT notifications](https://www.dgft.gov.in/) | Indian import/export policy changes, licensing and restrictions | Official notices and policy documents; structured API access not established. May need document/RSS monitoring and careful manual validation. | Candidate; machine-readable access unresolved |

### 8. Trade flows, commodity and energy context

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [UN Comtrade API](https://comtrade.un.org/en/api-docs) | Bilateral merchandise/services trade by reporter, partner, product classification and period | Anonymous public preview has limited endpoints and up to 500 rows; registered free API tier and premium tiers have distinct limits. Supports JSON API and bulk downloads in paid plans; do not conflate preview and subscription quotas. | Documentation found; strong context/evaluation candidate |
| [World Bank Commodity Markets / Pink Sheet](https://www.worldbank.org/en/research/commodity-markets) | Monthly and annual commodity price series and price forecasts/reports | Public Excel downloads and PDF reports; monthly/annual frequencies, not real-time market feeds. | Download candidate |
| [US Energy Information Administration API](https://www.eia.gov/opendata/documentation.php) | Energy supply, prices, production, imports/exports and related statistics | Free API key required; API v2 uses hierarchical routes. Bulk download may be available without a key for some products. Coverage and series differ by dataset. | Documentation found; energy context candidate |
| [London Metal Exchange](https://www.lme.com/Market-data/Reports-and-data/LME-Official-Prices) | Reference prices for industrial metals including copper, nickel and cobalt | Public website offers limited delayed data after registration; detailed real-time and historical products/licensing can be paid. Do not assume website display grants bulk reuse rights. | Candidate; licensing-sensitive |
| [USGS Mineral Commodity Summaries](https://www.usgs.gov/centers/national-minerals-information-center) | Annual mineral production, reserves, trade and supply-chain context for lithium, cobalt, nickel, graphite, rare earths and other materials | Government reports and tables, usually PDF/Excel/download formats; annual structural context, not immediate shortage alerts. | Historical/reference candidate |
| [Eurostat trade and industrial statistics](https://ec.europa.eu/eurostat) | International trade, production, transport and sectoral statistics | Download/API catalogue spans datasets with varying release schedules and formats. Need identify specific series for chosen materials and regions. | Statistical discovery portal |
| [WTO trade datasets](https://data.wto.org/) | Tariffs, trade flows, trade measures and policy data | Dataset-level downloads and metadata; specific API and reuse conditions must be recorded per series. | Context candidate |

### 9. News, humanitarian reporting, official notices and supplier signals

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [ReliefWeb API](https://apidoc.reliefweb.int/) | Humanitarian situation reports, disaster reports, maps and updates | JSON over HTTPS; each request requires an approved `appname`. Content reuse is governed by API terms and underlying publisher rights. | Documentation found; appname approval required |
| [GDELT DOC API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | Search news articles by topic, geography and time | JSON/JSONFeed output documented; article metadata/URLs are not equivalent to full-text redistribution rights or verified facts. | Discovery candidate |
| Google News RSS search feeds | Search-result headlines, publication metadata and publisher URLs | The project previously collected RSS items for material-related queries. Treat as secondary discovery; RSS access, field stability and reuse terms must be reviewed. | Existing project candidate; practical tests already performed in prior work |
| Official port/airport/rail/highway authority notices | Operational advisories, closure bulletins, service restrictions and emergency updates | Often strongest evidence for a specific operator's own service/asset; publication channels and structured access vary by authority and country. | Source family; build region-specific list in Stage B |
| Supplier/manufacturer public notices | Plant shutdowns, production pauses, force majeure, strikes, allocation, recalls and delivery advisories | Company press releases, investor relations pages and regulator filings can be primary evidence, but access is fragmented and not normally one universal API. | Source family; target-material/company search required |
| Industry associations and specialist publications | Sector-wide disruption, capacity, labour and commodity reporting | Can help discovery and corroboration; source provenance, editorial standards, paywalls and republication rules vary. | Secondary source family |

### 10. Geographic and infrastructure reference datasets

| Candidate | Potential role and data | Discovery notes | Stage A status |
|---|---|---|---|
| [UN/LOCODE](https://unece.org/trade/uncefact/unlocode) | Standard codes for ports and other trade/transport locations | Periodic downloads in CSV/text/database formats; useful for consistent location identifiers. | Reference candidate |
| [NGA World Port Index](https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer) | Port positions and port attributes | ArcGIS service; useful for port geometry/attributes, not status. | Reference candidate |
| [OurAirports](https://ourairports.com/data/) | Airports, runways, frequencies, navaids and country reference CSVs | Free downloadable files, generated daily; community-maintained and should be validated against authoritative local sources. | Reference candidate |
| [OpenStreetMap / Geofabrik](https://download.geofabrik.de/) | Roads, railways, waterways, bridges, tunnels, access tags, facilities and points of interest | Regional extracts in PBF/GeoPackage and other formats. ODbL and attribution/share-alike considerations apply. | Reference candidate |
| [Natural Earth](https://www.naturalearthdata.com/) | Country boundaries, coastlines, populated places and other small-scale geographic context | Downloadable GIS datasets; suitable for map context, not operational precision. | Reference candidate |
| [World Bank / international statistical geographies](https://data.worldbank.org/) | Country and economic context, country/region codes and indicators | Mainly statistical context; not a substitute for operational infrastructure reference. | Supporting reference candidate |

## Discovery conclusions

1. The candidate universe is much wider than transport-position APIs. It includes operational notices, environmental hazards, network maps, sanctions and trade restrictions, commodity indicators, humanitarian reporting and historical datasets.
2. A relatively small number of providers offer direct operational observations. Many others provide context or reference information that can help assess potential exposure but cannot confirm operational disruption.
3. Some apparently public APIs are account-gated, contract-only or intended for partner integrations. An accessible documentation page is not proof of an accessible endpoint.
4. Several valuable sources are downloadable datasets rather than APIs. They may be simpler and more stable for Phase 3 than continuously polled APIs.
5. India-specific discovery deserves its own focused pass, especially for IMD marine/highway warnings, Indian Railways, DGFT, port authorities, airport/NOTAM information and road/highway authorities.
6. This inventory does not settle pricing, rate limits, retention or redistribution for every candidate. Stage B will record those details one provider at a time.

## Stage A boundaries and handoff to Stage B

- No provider has been approved for integration by this inventory.
- Do not create API accounts, request credentials, start trials or incur billable usage without explicit approval.
- Do not treat a weather forecast, disaster alert, news result, price change, traffic estimate or statistical report as proof of a closure or shipment impact.
- Stage B should turn this inventory into a provider-by-provider matrix containing: official endpoint/product, access route, authentication, formats, free/paid terms, precise quotas, geographic coverage, history, update frequency, fields, pagination, licence, retention, redistribution and project fit.
- Stage C will use small read-only probes. If hosted retrieval is blocked, use local PowerShell or Python `requests` and share sanitized status codes, headers and response samples. Never share API secrets.
- Stages D and E will compare tested evidence and select the smallest effective source set. No connectors, agents or production schemas are part of Stage A.


## India-specific source leads surfaced during the Stage A pass

These candidates are especially relevant because a global provider's coverage claim does not guarantee useful operational detail in India.

| Candidate | Potential role and data | What the public material establishes | Stage A status |
|---|---|---|---|
| [Ministry of Ports, Shipping and Waterways — Cargo Traffic at Major Ports](https://shipmin.gov.in/en/content/cargo-traffic-major-ports) | Major-port cargo traffic statistics | The Ministry page publishes an Excel dataset. Frequency, historical depth, column definitions and update discipline need inspection. This is statistical port activity, not live vessel tracking or closure status. | Dataset found; file/schema inspection pending |
| [Indian Ports Association](https://www.ipa.nic.in/) | Port statistics, vessel waiting position, port traffic, projects and port-related information | Government portal directory describes information on traffic handled, vessel arrivals and waiting vessel position. Exact downloadable datasets, update cadence and any machine-readable feed must be located. | Source family found; specific access route pending |
| [Department of Commerce — TRADESTAT](https://www.tradestat.commerce.gov.in/meidb/commoditywise_import) | India's monthly commodity-wise and country-wise import/export data | Official portal displays HS-classified commodity trade data, with values and periods; the inspected page reported data through October 2026 and a last update of 18 December 2026. This is delayed statistical trade data, not supplier-level or shipment-level visibility. | Strong India trade-context candidate; export/download automation to inspect |
| [Trade Intelligence and Analytics Portal](https://trade-analytics.commerce.gov.in/public/indiaTrade) | India merchandise-trade indicators by commodity/country and state/district export context | Public portal material says source is DGCIS, with historical coverage from 2016 and CSV/Excel extraction; FAQ describes data updates after a lag of about 45 days after month-end and some extraction routes require CAPTCHA. | Strong context candidate; automation/access constraints to evaluate |
| [Open Government Data Platform — Flight Schedule](https://data.gov.in/resource/flight-schedule) | Scheduled flight routes and flight numbers | The dataset page lists airline, days of week, destination, flight number and origin; granularity is half-yearly and the page shows an update date of 23 October 2026. This is schedule/reference data, not live flight status. | Dataset identified; API key/download path to inspect |
| [Indian Railways — FOIS](https://er.indianrailways.gov.in/cris/uploads/files/1615367222293-22.%20Freight%20Operations%20Information%20System%20%28FOIS%29.pdf) | Freight load/train operational information | The FOIS material describes load-wise train details, train routes/stations, and status updates from train-ordering and arrival/departure tasks. This establishes system capability, not public API availability or public reuse permission. | Important freight candidate; access is unresolved |
| [Indian Railways — NTES/IPIS integration material](https://rb.indianrailways.gov.in/uploads/directorate/tele_comm/ImpLetters/API_based_NTES-IPIS_Integration.pdf) | Passenger train station-arrival/departure board data | The integration document describes a POST service, JSON request examples and customer credentials supplied separately. It appears intended for authorized station display integration, not anonymous public access. | Controlled integration candidate |

### India-specific discovery gaps

- No public, stable, nationwide real-time road-closure API has yet been established from the reviewed official material.
- No public, stable, nationwide freight-train position/status API has yet been established. FOIS is promising as a system, but access is unresolved.
- Port traffic and trade statistics are discoverable, but they are not interchangeable with current port restrictions, named vessel calls or the movement of a company's shipment.
- The India trade portals are potentially valuable for material/country exposure context, but publication lag means they should not be treated as early-warning feeds.
- The flight-schedule dataset is a baseline reference. Live delay/cancellation information requires a separate operational source.

