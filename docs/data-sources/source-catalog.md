# Source Catalog — Initial Research Pass

**Checked:** 2026-12-23  
**Branch:** `phase-2/source-feasibility`  
**Important:** `DOCUMENTATION_VERIFIED` does not mean an endpoint has been tested. All endpoint probes in this report remain pending local PowerShell execution unless a later dated test entry says otherwise.

## 1. How to read this catalog

- **Event/disruption feed:** describes a reported hazard, incident or restriction.
- **Weather/environment:** measurements or forecasts. These are not closures.
- **Network/reference data:** describes where infrastructure is, not whether it is operating.
- **Transport activity:** an indicator of movement or activity. It is not a shipment manifest.
- **Historical benchmark:** supports retrospective experiments, not live monitoring.
- **News:** secondary discovery and corroboration only.
- **Route engine:** calculates a route on a network; it is not an operational event feed.

## 2. Maritime

### GDACS — Global Disaster Alert and Coordination System

- **Maintainer:** European Commission Joint Research Centre with participating international organisations.
- **Role:** global disaster discovery for tropical cyclones, floods and earthquakes.
- **Documented access:** public API and Swagger documentation. The API supports event search and GeoJSON-style event retrieval; the documented search API is paginated and returns up to 100 records per response.
- **Probe candidate:** the documented SEARCH endpoint, with a rolling seven-day UTC date range: `https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=EQ%3BTC%3BFL&fromdate={fromdate}&todate={todate}&alertlevel=red%3Borange%3Bgreen`. The PowerShell probe computes the date range at runtime.
- **Expected structure:** GeoJSON/event feed. Inspect returned event identifier, event type, alert level, event dates, coordinates/geometry, source metadata and update fields.
- **History/update:** recent-event feed plus custom historical searches. The quickstart documents 100 records per page by default and pagination with page number/page size parameters.
- **Cost/auth:** GDACS states data are free through its APIs and asks users to acknowledge “Global Disaster Awareness and Coordination System, GDACS”; its disclaimer/terms must still be reviewed before storing and redistributing records.
- **Strength:** global, structured, geospatial disaster alerts.
- **Limitation:** a cyclone/flood alert near a port or road does not establish a port closure, road closure or shipment impact.
- **Initial disposition:** high-priority cross-modal event-discovery candidate; endpoint and payload tests pending.
- **Official links:** [GDACS](https://www.gdacs.org/), [API Swagger](https://www.gdacs.org/gdacsapi/swagger/index.html).

### Open-Meteo Marine API

- **Maintainer:** Open-Meteo.
- **Role:** marine environmental forecasts and historical marine reanalysis.
- **Documented access:** HTTP GET, JSON response, no API key for the free non-commercial service.
- **Probe candidate:** `https://marine-api.open-meteo.com/v1/marine?latitude=13.0827&longitude=80.2707&hourly=wave_height,wave_direction,wave_period&forecast_days=1`
- **Expected fields:** returned grid latitude/longitude, timezone, hourly time, wave height/direction/period and whichever supported variables are requested.
- **History/update:** marine forecast horizon depends on the model; the documented API supports up to 16 forecast days. ERA5-Ocean historical reanalysis is global and extends to 1940, with a multi-day availability delay; it is not an observed real-time sensor feed.
- **Cost/licence:** free API access is for non-commercial use within published request limits; the data licence is CC BY 4.0 with attribution. Commercial service usage needs the appropriate Open-Meteo plan/permission. Check current pricing and terms before any commercial use.
- **Strength:** easy structured ocean-condition observations/forecasts over many sea areas.
- **Limitation:** forecasts and reanalysis do not say whether a port, vessel or shipping lane is closed. Grid resolution and coastal interpolation must be checked around each route point.
- **Initial disposition:** high-priority marine weather candidate; endpoint and returned-coordinate tests pending.
- **Official links:** [Marine API docs](https://open-meteo.com/en/docs/marine-weather-api), [pricing](https://open-meteo.com/en/pricing), [licence](https://open-meteo.com/en/terms).

### IMF PortWatch

- **Maintainer:** International Monetary Fund PortWatch; underlying maritime activity indicators are derived from AIS-based vessel observations and modelling.
- **Role:** port activity and maritime trade-flow indicators.
- **Documented access:** public PortWatch platform and an ArcGIS REST FeatureServer table for daily port data. The layer metadata was retrievable during documentation review; actual data-query testing is still pending.
- **Probe candidate:** `https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=3&f=json`
- **Observed metadata fields:** `date`, `year`, `month`, `day`, `portid`, `portname`, `country`, `ISO3`; vessel-call fields include container, dry bulk, general cargo, RoRo, tanker, cargo and total port calls; the table also has import/export indicator fields.
- **Important geometry finding:** the inspected `Daily_Ports_Data` layer is an ArcGIS **Table**, not a spatial layer. It does not itself provide per-record port geometry. Join its `portid` carefully to a port reference dataset such as NGA WPI if the identifiers are compatible.
- **History/update:** the portal describes daily indicators and historical coverage from 2019. Confirm data completeness, latest date and update cadence from actual queried records.
- **Cost/auth/licence:** the REST metadata is publicly readable in the documentation review. Confirm the dataset's own attribution, reuse and redistribution terms before bulk storage or republication.
- **Strength:** one of the few candidates offering daily port-level activity indicators rather than only weather or news.
- **Limitation:** AIS-based activity estimates are not cargo manifests, shipment identities, commodity details or proof that a specific shipment is delayed. AIS reception gaps and model estimation can affect values.
- **Initial disposition:** high-priority maritime activity candidate; query, field completeness and temporal-lag tests pending.
- **Official links:** [PortWatch](https://portwatch.imf.org/), [ArcGIS layer metadata](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0?f=pjson), [IMF methodology](https://www.imf.org/en/Publications/WP/Issues/2024/03/15/PortWatch-Using-AIS-Data-to-Monitor-Maritime-Trade-Activity-545925).

### NGA Maritime Safety Information (MSI)

- **Maintainer:** US National Geospatial-Intelligence Agency (NGA), Maritime Safety Office.
- **Role:** navigational warnings and maritime safety publications; NGA coordinates NAVAREA IV and XII.
- **Documented access:** public MSI portal and navigational publications are discoverable. The official overview describes web publications and PDF products. A stable public machine-readable global warning API was not established in this initial review.
- **Probe status:** no NGA MSI warning-feed URL is placed in the public probe script until a supported machine-readable endpoint and usage terms are verified.
- **Strength:** authoritative navigation-safety information for the relevant NAVAREA regions.
- **Limitations:** warning availability and format vary by regional coordinator. The IHO warns that not all NAVAREA coordinators publish warnings on websites and web pages should not replace approved navigation-warning reception. Do not treat an ordinary PDF/web page as a continuously updated operational API.
- **Initial disposition:** investigate region-specific machine-readable access; do not yet make a central Agent 1 dependency.
- **Official links:** [NGA maritime safety products](https://www.nga.mil/resources/Maritime_Safety_Products_and_Services.html), [IHO navigational warnings on the web](https://iho.int/en/navigation-warnings-on-the-web).

### NGA World Port Index (WPI)

- **Maintainer:** NGA Maritime Safety Office.
- **Role:** static global port-location and port-attribute reference.
- **Documented access:** official ArcGIS FeatureServer; JSON query support is documented and the service says it contains locations and attributes of ports worldwide. The search-visible service metadata reports a maximum record count of 3,000.
- **Probe candidate:** `https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=true&resultRecordCount=3&f=pjson`
- **Expected data:** port identifiers/names, region/country attributes and point geometry. Confirm actual field names, coordinate reference system, update date and any download conditions in the response.
- **Cost/auth/licence:** service is publicly queryable in its published ArcGIS metadata; redistribution/licensing still requires review.
- **Strength:** useful static reference for geolocating ports and joining port-level observations.
- **Limitation:** not a live port-activity feed and does not say whether a port is open or congested.
- **Initial disposition:** high-priority reference-data candidate; endpoint and identifier-join test pending.
- **Official link:** [NGA WPI FeatureServer](https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer).

### UKMTO

- **Maintainer:** United Kingdom Maritime Trade Operations.
- **Role:** maritime security incident reporting and warnings/advisories in its Voluntary Reporting Area.
- **Documented access:** official web incident-reporting and warning/advisory pages were found. No supported public API specification was identified during this initial review.
- **Unverified candidate from the project brief:** `https://sccd.royalnavy.mod.uk/api/ukmto/all`. This is included in the local probe only because the project previously observed JSON from it. A previous HTTP response does not establish official support or production stability.
- **Expected data to inspect:** source ID, incident/warning title, report/issue time, coordinates/location, warning type, validity, narrative, source URL and update/delete behaviour.
- **Initial disposition:** `CANDIDATE_ONLY` for the legacy endpoint until its ownership, stability, terms and live response are independently verified.
- **Official links:** [UKMTO](https://www.ukmto.org/), [about UKMTO](https://www.ukmto.org/about-ukmto), [incident reporting](https://www.ukmto.org/reporting/incident-report).

### SeaRoute — route calculation, not an event source

- **Maintainer:** Eurostat open-source project.
- **Role:** calculate shortest maritime paths over a predefined shipping network and return route geometry.
- **Documented approach:** Dijkstra's shortest-path algorithm over a network built from a global maritime transport network, enriched in places with AIS-derived lines. The library supports avoiding or using a number of configured passages, including Suez and Panama.
- **Strength:** a useful reproducible baseline for route geometry and alternative-route experiments.
- **Limitations:** static network routing is not live vessel routing, weather routing, capacity estimation, port call prediction or proof that a lane is navigable at a given time. Its underlying network vintage and route realism must be disclosed.
- **Initial disposition:** evaluate separately as a route-calculation component; not a Monitoring Agent data source.
- **Official link:** [Eurostat SeaRoute documentation](https://eurostat.github.io/searoute/).

## 3. Road transport

### OpenStreetMap (OSM) and Overpass

- **Maintainer:** OpenStreetMap community; Overpass API is a read-only query service in the OSM ecosystem.
- **Role:** road and transport network reference: road geometry, classes, intersections, access attributes and mapped restrictions.
- **Documented access:** Overpass QL queries via public instances; regional extracts are available through providers such as Geofabrik.
- **Probe:** the initial round does not include a broad Overpass download. Use a small bbox query only after the public service's current load and policy are checked.
- **Update/licence:** OSM is continuously updated and minutely diffs exist for replication. Data is under ODbL; attribution is required and share-alike obligations can apply to a produced database. Public Overpass instances are shared and have usage limits; the main FOSSGIS instance documents limits of 10,000 queries/day, 1 GB/day and total processing time caps, while advising regular application users to operate at far lower volumes.
- **Strength:** global open road-network base.
- **Limitation:** OSM is not a real-time traffic, road-closure or incident feed. Mapped access tags can be incomplete or stale.
- **Initial disposition:** high-priority road-network reference; use extracts/self-hosting for repeatable larger research workloads.
- **Official links:** [OSM](https://www.openstreetmap.org/), [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API), [usage policies](https://operations.osmfoundation.org/policies/api/), [ODbL](https://www.openstreetmap.org/copyright).

### HERE Traffic API

- **Maintainer:** HERE Technologies.
- **Role:** traffic flow and traffic incidents for a requested geographic area.
- **Documented access:** HERE Traffic API v7 REST endpoints. The documented incident service uses `GET https://data.traffic.hereapi.com/v7/incidents` with a required spatial `in` filter and location-reference options.
- **Update/coverage:** official coverage table explicitly lists India Central, India North and India South for both flow and incidents. Provider documentation describes flow updates about every minute and incident updates about every two minutes. Verify the precise roads/road classes available in a sample area rather than assuming nationwide uniform density.
- **Authentication/cost:** developer account and API key are required. The docs offer free account onboarding, but the current traffic-product request quota, paid price and academic/commercial data rights remain unconfirmed in this pass.
- **Strength:** direct traffic incident and flow product with verified India regional coverage; more appropriate for road operations than OSM.
- **Limitation:** traffic incidents are not necessarily official closure orders; incident categories/status and road geometry need response-level validation.
- **Initial disposition:** compare against TomTom after pricing, coverage and response tests; no key has been created or used.
- **Official links:** [HERE Traffic API](https://docs.here.com/traffic-api/), [incidents endpoint](https://docs.here.com/traffic-api/reference/traffic-api-v7-getincidents).

### TomTom Traffic API

- **Maintainer:** TomTom.
- **Role:** real-time traffic incidents and flow.
- **Documented access:** REST API; the current documentation recommends the newer Orbis Maps-based API for new integrations, so version selection must be fixed before implementation.
- **Geographic coverage:** current Traffic API market-coverage documentation explicitly lists India for both Traffic Incidents and Traffic Flow. The current Orbis v2 market-coverage page also lists India for both products.
- **Free tier:** the current published freemium page lists 2,500 monthly Traffic Incidents API requests and 20,000 monthly Traffic Flow segment requests. The page also lists larger map-tile quotas separately. Treat each product's quota independently; requests are blocked after the free allowance is exhausted.
- **Authentication:** API key required. Current docs recommend the Orbis Maps-based API for new integrations; use the Orbis v2 documentation and pricing alignment when evaluating a new implementation.
- **Strength:** a measurable trial quota and explicit India incident/flow coverage make this a strong controlled evaluation candidate.
- **Limitation:** coverage checkmarks do not prove equal road-level density or incident completeness; inspect response fields and sample target roads.
- **Initial disposition:** high-priority commercial candidate to compare with HERE; no key or paid service has been started.
- **Official links:** [TomTom developer portal](https://developer.tomtom.com/), [Traffic Incidents docs](https://docs.tomtom.com/traffic-api/documentation/tomtom-maps/v1/traffic-incidents/traffic-incidents-service), [pricing](https://docs.tomtom.com/pricing).

### India-specific road information — IMD/NHAI and government statistics

- **Maintainers:** India Meteorological Department (IMD) and relevant Indian road authorities.
- **Role:** India-focused meteorological observations, forecasts and warnings. The current official API reference documents:
  - Port Warning: `https://api.imd.gov.in/api/v1/portwarning`; fields include Port Id, Port Name, Issued By, Date of Issue and Warning.
  - Sea Area Bulletin: `https://api.imd.gov.in/api/v1/seabulletin`; fields include date of observation, area/layer, issued by, valid-from time, validity duration, wind, synoptic situation, weather, visibility, sea condition and update time.
  - Coastal Bulletin: `https://api.imd.gov.in/api/v1/coastalbulletin`; fields include coastal area/layer, issuing office, date of observation, valid-from time, validity, wind, weather, visibility, sea condition, **Port Signal** and update time. This is especially worth testing because it explicitly reports port-signal text (for example the documentation sample says “NIL at all Ports”), but it still must be interpreted within its bulletin's validity and issuing-office scope.
  - River Basin QPF: `https://api.imd.gov.in/api/v1/basinqpf`; fields include basin/sub-basin, issue date and Day1–Day5 quantitative precipitation forecast values. This is basin rainfall forecasting, not a river-stage or confirmed flood product.
  - Cyclone Track: `https://api.imd.gov.in/api/v1/cyclonetrack`; documentation describes observed and forecast track points with coordinates, dates and wind values.
  - Cyclone Wind Warning / uncertainty geometry: current reference includes cyclone wind polygon and cyclone cone geometry endpoints. Inspect their actual GeoJSON/geometry type and field semantics before use.
  - The API catalogue also lists an NHAI category with “Highway Nowcast Warning” and “Highway Warning - 5 Days”; exact highway request URLs and schemas remain unresolved in the reviewed page.
- **Documented access:** current v1 endpoint paths are documented, but anonymous access, token requirements, IP restrictions and data reuse terms still need an actual test. An older 2023 IMD API guide describes IP whitelisting for its older API family; do not assume that legacy rule applies unchanged to the current v1 endpoints.
- **Additional historical data:** Ministry of Road Transport and Highways (MoRTH) / data.gov.in accident datasets provide historical aggregated accident information, not a live road-closure feed.
- **Limitation:** IMD weather warnings and precipitation forecasts are not confirmed road closures or port closures. Do not label a highway weather warning as a verified road restriction. IMD is India-focused and does not supply global coverage.
- **Initial disposition:** high-priority India weather/marine candidate, with basin rainfall potentially useful for cross-modal flood exposure; highway API still needs endpoint/schema discovery.
- **Official links:** [IMD API reference](https://api.imd.gov.in/public/api_reference.html), [data.gov.in](https://www.data.gov.in/).

### UK National Highways — country-specific structured road events

- **Maintainer:** National Highways (England).
- **Role:** roadworks, lane/road closures, restrictions, incidents and traffic-management information on the English strategic road network.
- **Documented access:** developer portal services require registration and an API subscription key. A newer closures service documents planned and unplanned closure events; the older v1 service is planned-closure focused and should not be chosen for new development without verifying retirement/current status.
- **Strength:** a concrete example of a structured official road-disruption feed.
- **Limitations:** country-specific and not an India/global feed. Current key quota and precise service terms need verification.
- **Initial disposition:** useful optional source for a country-specific road case study, not a global source.
- **Official link:** [National Highways developer portal](https://developer.data.nationalhighways.co.uk/).

## 4. Air transport

### AviationWeather.gov

- **Maintainer:** US National Weather Service / aviation weather service.
- **Role:** aviation weather observations, forecasts and warning products.
- **Documented access:** public machine-to-machine REST API under `/api/site`; METAR, TAF and SIGMET coverage is worldwide. Products include JSON, GeoJSON, XML, CSV and raw text depending on endpoint.
- **Probe candidate:** `https://aviationweather.gov/api/site/metar?ids=VOMM&format=json`
- **History/update:** query access to up to the previous 30 days; cache files for current METAR/TAF/SIGMET data are updated once per minute. The actual products update at their own issue cycles (for example, METARs often hourly); cache refresh is not the same as a new observation.
- **Limits:** 100 requests/minute and most endpoints return up to 400 entries. The service asks clients to use a custom User-Agent and to use cache files for broad queries.
- **Strength:** authoritative, global aviation weather. METAR/TAF/SIGMET can reveal weather constraints.
- **Limitation:** weather products do not establish that a particular cargo flight was cancelled, rerouted or delayed.
- **Initial disposition:** high-priority air-weather candidate; endpoint test pending.
- **Official links:** [API docs](https://aviationweather.gov/data/api/), [OpenAPI schema](https://aviationweather.gov/data/api/).

### Airports Authority of India (AAI) Central Aeronautical Data Access Portal

- **Maintainer:** Airports Authority of India (AAI).
- **Role:** India-specific flight-planning and aeronautical operations portal. The official portal advertises pre-flight briefing, flight-plan (FPL) filing/retrieval, ATS messages, NOTAM and meteorological message retrieval, route/airport-related information and real-time status of allocated FIC/ADC numbers.
- **Access:** registration and administrator approval are required before credentials are activated. The portal describes access for Casual, General Aviation, Scheduled Indian operators and Indian Military agencies. Student/research access eligibility is not established.
- **Formats / interface:** the public portal description does not establish a general-purpose public REST API, response schema, bulk export endpoint or research redistribution permission. Do not scrape the authenticated portal.
- **Geographic scope:** Indian airspace and associated AAI aviation services. India's official eAIP says AAI provides AIS for Indian territory and designated oceanic airspace; NOTAM offices at Chennai, Delhi, Kolkata and Mumbai handle publication/distribution.
- **Strength:** potentially the most authoritative India-specific route to aeronautical notices and pre-flight information if the project obtains an approved account and the terms permit research use.
- **Limitations:** access controlled, intended user group is aviation stakeholders, and no public machine-readable API contract has yet been verified. AAI NOTAM and weather messages must be accessed and interpreted according to their operational validity and distribution rules.
- **Initial disposition:** high-value access-gated India source. Investigate account eligibility and whether a documented machine interface is offered; do not treat portal login as permission for automated extraction.
- **Official links:** [AAI Central Aeronautical Data Access Portal](https://amhs.aai.aero/cadas-ats/webportal.html), [eAIP India AIS responsibility](https://aim-india.aai.aero.in/eaip/eaip-v2-01-2026/eAIP/IN-GEN%203.1-en-GB.html).

### FAA SWIM Flight Data Publication Service (SFDPS)

- **Maintainer:** US Federal Aviation Administration.
- **Role:** real-time en-route flight and airspace operational data for National Airspace System (NAS) consumers, with request/response archive queries for authorised consumers.
- **Native format:** SWIM-compliant XML messages, with transformation support into FIXM and AIXM. Services include en-route flight, airspace, general-message and operational-data publication/query.
- **Access:** authorized consumers connect through the NAS Enterprise Security Gateway and FAA SWIM/NEMS distribution mechanisms. This is not an anonymous public REST endpoint; account, security onboarding and technical agreements are required.
- **Geographic scope:** US NAS; source architecture references the 20 contiguous-US Air Route Traffic Control Centers.
- **Strength:** official flight/airspace operations data that is closer to real operations than crowdsourced aircraft positions.
- **Limitations:** US-only and access-gated; it is not a global cargo manifest or shipment-level service. Requires more complex XML/message-based integration.
- **Initial disposition:** strong official US research candidate only if the team can qualify as an authorised consumer; defer implementation pending access and documentation.
- **Official link:** [FAA SFDPS overview](https://www.faa.gov/air_traffic/technology/swim/sfdps).

### FlightAware AeroAPI

- **Maintainer:** FlightAware.
- **Role:** current and historical commercial flight status/tracking. The provider describes current flight status, tracks, ETAs, actual flight times, positions, speed, altitude, departure/arrival, cancellations, diversions and flight alerts.
- **Access:** API key/account required; REST API with 60+ documented endpoints.
- **History/coverage:** provider advertises global flight coverage and historical data from 2011. The Personal tier includes current flight status/tracks, but not the historical-data or alerting products available in higher tiers.
- **Pricing:** Personal tier has no monthly minimum and uses per-query pricing; the published tier table currently states up to US$5 free usage credit per month and a 10 result-set/minute limit. A result set is up to 15 records. Standard has a US$100/month minimum; Premium has a US$1,000/month minimum. Prices and limits can change.
- **Licence:** Personal tier permits storage/distribution of derivative works for personal or academic purposes only; no business/B2B commercialization. Standard permits business/B2C use but not B2B commercialization; Premium includes B2B rights.
- **Strength:** an unusually practical academic evaluation candidate for checking whether an identified flight is scheduled, airborne, delayed, diverted or landed.
- **Limitations:** flight-level data is not a cargo manifest, airway bill, commodity record or shipment-to-flight linkage. The free allowance is small, and Personal has no uptime guarantee. It only helps once the fictional company model associates a shipment with a known flight/flight identifier.
- **Initial disposition:** best first commercial flight-status candidate for a tightly bounded academic test, but create an account/key only after explicit approval and confirmation the use case qualifies as academic.
- **Official links:** [AeroAPI product and pricing tiers](https://www.flightaware.com/commercial/aeroapi/), [developer documentation](https://www.flightaware.com/commercial/aeroapi/).

### Cirium Sky API — Flight Status and Flight Status Feed

- **Maintainer:** Cirium.
- **Role:** current scheduled/estimated/actual flight departure and arrival times, flight status, delays, cancellations/diversions, equipment, gate and terminal changes. Its Flight Status Feed provides updates to commercial scheduled flight records.
- **Current API family:** Cirium's developer portal says the legacy FlightStats platform is being replaced by the Cirium Sky API. New research should evaluate the current Sky API documentation, not build against legacy FlightStats paths without a migration decision.
- **Access:** account/API authorization required. Current Sky API uses authenticated REST operations. The legacy developer portal advertises a 30-day evaluation account with 20,000 lifetime transactions, but the same page explicitly labels itself legacy and points users to Cirium Developer Studio. Do not assume that legacy trial quota or plan limits apply to the current Sky API; confirm current evaluation terms before account creation.
- **Formats and update behaviour:** REST API with JSON and XML options. The current Sky Flight Status Feed docs describe an update stream for worldwide scheduled commercial flight records, with changes published on average about every six seconds; the feed is a stream of update batches, not a simple lookup endpoint. The provider's current-status page describes status by flight/airport/route, but exact endpoint entitlements are plan-dependent.
- **History:** Cirium's current Sky Historical Flight Status API documentation says records are available from 7 February 2006 to present, subject to plan and endpoint access.
- **Strength:** strong commercial candidate for scheduled/estimated/actual times, cancellations, diversions, delay updates and retrospective flight-status labels.
- **Limitations:** account/plan required; ongoing commercial access may be costly; some APIs are premium/contract-only; provider data can be incomplete or conflicting; flight records do not contain cargo manifests or shipment contents.
- **Initial disposition:** alternative to FlightAware for a bounded evaluation only after confirming current Sky API trial quotas and terms. No account or paid plan has been created.
- **Official links:** [Cirium Sky Historical Flight Status API](https://developer.cirium.com/apis/cirium-sky-api/historical-flight-status), [Cirium Sky Flight Status Feed](https://developer.cirium.com/apis/cirium-sky-api/flight-status-feed), [Cirium developer onboarding notice](https://developer.flightstats.com/getting-started).

### FAA NOTAM Distribution Service

- **Maintainer:** US Federal Aviation Administration.
- **Role:** Notices to Air Missions affecting components of or hazards in the US National Airspace System.
- **Documented access:** FNS-NDS web service distributes digital (AIXM) and non-digital NOTAM messages. The FAA Agreement Portal says users must register before signing up for the dataset.
- **Strength:** official operational restrictions and hazards.
- **Limitations:** US NAS scope; machine-to-machine access is not an anonymous public query. AIXM parsing is more involved than simple JSON.
- **Initial disposition:** high-value but access-gated US candidate; registration and terms review required before any authenticated test.
- **Official link:** [FAA NOTAM Web Service agreement portal](https://aa.data.faa.gov/data/service.jsf?uuid=56910255-54c7-49d9-8577-cf93291bf698).

### EUROCONTROL European AIS Database (EAD)

- **Maintainer:** EUROCONTROL.
- **Role:** worldwide international NOTAM messages and aeronautical reference information; ECAC area AIP, airspace and route data.
- **Documented access:** EAD Basic is a limited public-information viewer and is explicitly not for operational use. EAD Pro / MyEAD supports professional users and system-to-system XML/API access under a data-user agreement; service or royalty charges may apply depending on use.
- **Strength:** potentially valuable international NOTAM and static airspace reference coverage.
- **Limitations:** not a freely queryable anonymous API. Technical onboarding and commercial/licence terms are required. EAD Basic should not be treated as a live operational feed.
- **Initial disposition:** investigate terms and eligibility only if airspace restriction data becomes a priority.
- **Official links:** [EAD](https://www.eurocontrol.int/service/european-ais-database), [MyEAD](https://www.ead.eurocontrol.int/cms-eadbasic/opencms/en/ead-solutions/my-ead/), [EAD Basic limitations](https://www.ead.eurocontrol.int/cms-eadbasic/opencms/en/ead-solutions/ead-basic/).

### OpenSky Network

- **Maintainer:** OpenSky Network research community.
- **Role:** aircraft state vectors/positions and historical air-traffic observations.
- **Documented access:** REST API and research datasets. API access now recommends OAuth2 client credentials; account permissions and quotas depend on the account. Research and commercial-use conditions differ.
- **Useful fields:** ICAO24 identifier, callsign when present, position, altitude, velocity, heading, vertical rate and observation time.
- **Limitations:** no cargo identity, shipment manifest, scheduled service, confirmed delay, cancellation reason or full flight schedule. Coverage is stronger in Europe and the US than many other regions. Commercial use requires permission/licence.
- **Initial disposition:** secondary transport-activity candidate, not primary disruption evidence. Defer authenticated tests until a defined research case needs it.
- **Official links:** [OpenSky](https://opensky-network.org/), [API documentation](https://openskynetwork.github.io/opensky-api/).

## 5. Cross-modal hazards and secondary information

### USGS Earthquake Feeds

- **Maintainer:** United States Geological Survey.
- **Role:** global earthquake event discovery.
- **Documented access:** public GeoJSON feed, no API key shown for summary feeds.
- **Probe candidate:** `https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson`
- **Fields:** feature ID, magnitude, place, event time, update time, alert/status, tsunami indicator, source/network identifiers and Point geometry (longitude, latitude, depth).
- **Update:** past-hour/day/7-day/30-day summary feeds update every minute.
- **Limitation:** earthquake location/magnitude does not itself show infrastructure damage or transport closures.
- **Observed endpoint response (2026-12-23):** the `all_day.geojson` feed was retrieved successfully. Its GeoJSON metadata reported `status: 200`, `count: 225` and `generated: 2026-12-23T12:14:59Z`. The retrieved response contained GeoJSON Feature records with `properties.mag`, `place`, `time`, `updated`, `id` and Point geometry. Some optional properties were null in the inspected examples. The fetch time itself was not instrumented by the hosted browser, so only the feed's own generation time is recorded here. The local PowerShell probe has not yet been run.
- **Readiness:** `ENDPOINT_TESTED` and `RESPONSE_PARSED`; complete-feed quality checks and usage-term review remain pending.
- **Initial disposition:** high-priority cross-modal event discovery and evaluation source.
- **Official link:** [GeoJSON feed specification](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php).

### NASA FIRMS

- **Maintainer:** NASA LANCE / Earthdata.
- **Role:** satellite fire and thermal-anomaly detections from MODIS/VIIRS and related sensors.
- **Documented access:** area API requires a free MAP_KEY; request one by email. Limit is 5,000 transactions per 10-minute interval; multi-day requests can consume more than one transaction.
- **Timeliness:** Near Real-Time data can be available within 60 minutes of satellite overpass; Ultra Real-Time availability under 60 seconds is described for much of the US/Canada. Global product latency varies by sensor/product.
- **Limitations:** a hotspot is a satellite detection, not proof of a warehouse/road/port fire. Detection confidence, satellite pass time, cloud cover, product type and coordinates must be examined. Key is needed.
- **Initial disposition:** strong optional hazard source for industrial/transport asset exposure; defer key creation until it passes the value test.
- **Official links:** [FIRMS API docs](https://firms.modaps.eosdis.nasa.gov/api/), [MAP_KEY request and limit](https://firms.modaps.eosdis.nasa.gov/api/map_key).

### NOAA HURDAT2 and Storm Events Database

- **Maintainer:** NOAA National Hurricane Center and National Centers for Environmental Information.
- **Role:** historical cyclone tracks and historical US severe-weather/storm events.
- **HURDAT2 coverage:** Atlantic records from 1851 and Northeast/North Central Pacific records from 1949, currently through 2025 in the reviewed archive. Track entries are at six-hour intervals and include position, maximum sustained wind and central pressure; format is text/CSV-like.
- **Storm Events coverage:** US and adjacent waters, from 1950 onward, updated monthly with a possible delay of up to 120 days. Annual CSV bulk files are available.
- **Strength:** reproducible historical hazard cases and test labels.
- **Limitations:** historical data only; US coverage for Storm Events; location precision and event descriptions vary by record.
- **Initial disposition:** high-priority historical benchmark set, not a real-time monitoring source.
- **Official links:** [NHC data](https://www.nhc.noaa.gov/data/), [Storm Events bulk CSV directory](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/), [Storm Events metadata](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc:C00510).

### EM-DAT

- **Maintainer:** Centre for Research on the Epidemiology of Disasters (CRED), Université catholique de Louvain.
- **Role:** global disaster-impact records at event/country level.
- **Documented access:** public data portal; non-commercial access is free after registration, commercial access requires an annual paid subscription. Public data updates weekly. Archive datasets are available through Dataverse under CC BY-NC-ND 4.0.
- **Strength:** benchmark for event and impact labels across countries and disaster types.
- **Limitations:** not a live feed and generally not precise enough to establish exact route/asset exposure. Licence prohibits unrestricted redistribution/derivative republishing; prefer archived records for reproducible research with proper citation.
- **Initial disposition:** research-only evaluation candidate after access/terms review; do not ingest bulk records into public repository.
- **Official links:** [Data access and licensing](https://doc.emdat.be/docs/data-accessibility/), [EM-DAT](https://www.emdat.be/).

### GDELT DOC 2.0

- **Maintainer:** The GDELT Project.
- **Role:** broad news discovery over monitored online reporting.
- **Documented access:** DOC 2.0 API supports query, ArticleList and timeline modes, JSON/CSV/RSS outputs depending on mode, and relative time windows. A simple query can return article titles/URLs/source metadata.
- **Probe candidate:** a small 7-day, five-record ArticleList query is included in the PowerShell probe.
- **Strength:** wide discovery and cross-publisher clustering.
- **Limitations:** news coverage is not an authoritative operational event feed. Search relevance, publisher duplication, stale articles, missing coordinates and rate limiting must be evaluated. Earlier project experiments encountered 429 responses and relevance/duplicate issues; that history argues against depending on GDELT as the only feed.
- **Initial disposition:** secondary discovery source only; keep the probe small.
- **Official link:** [GDELT DOC 2.0 announcement and API guide](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/).

### Google News RSS

- **Maintainer:** Google News.
- **Role:** secondary discovery of publisher articles via RSS search feeds.
- **Access:** RSS search URL pattern is widely used, but Google does not publish a formal supported News RSS API specification in the reviewed developer documentation.
- **Probe candidate:** one small English/India-edition feed is included in the PowerShell probe.
- **Expected format:** RSS 2.0/XML entries, typically title, link, publication date and publisher/source metadata. Test actual output and redirect behaviour.
- **Limitations:** not a stable documented API contract; returned items can be duplicate, syndicated, irrelevant or paywalled. A headline is not verification. Store publisher/title/link/date and minimal snippets only; do not archive entire articles without rights.
- **Initial disposition:** useful secondary discovery if endpoint remains accessible and terms/usage remain acceptable; not primary confirmation.

## 6. Research and evaluation datasets

### Eurostat maritime transport statistics

- **Role:** port-level historical cargo weight, vessel counts/gross tonnage, passenger movements, container units/TEU.
- **Frequency/lag:** quarterly and annual; quarterly releases can be up to 10 months after quarter end, annual up to 16 months after year end.
- **Use:** historical port throughput/activity benchmark, primarily European coverage.
- **Limitation:** not a live feed and not shipment-specific.
- **Official link:** [Eurostat maritime transport](https://ec.europa.eu/eurostat/web/transport/information-data/maritime-transport).

### UN Comtrade

- **Role:** bilateral trade statistics by reporter, partner, commodity (HS classification), period and trade flow.
- **Access:** a public no-key preview is limited to 500 rows. Free registered accounts can obtain a key; the official subscription page lists 500 API calls/day at one call/second and up to 100,000 rows per call for the free tier. Premium unlocks bulk and larger query capacity.
- **Use:** commodity/country trade exposure context and scenario calibration at aggregated levels.
- **Limitations:** not shipment tracking, supplier identity, inventory or route-level flow; reporting lag and classification changes apply.
- **Official links:** [API docs](https://comtrade.un.org/en/api-docs), [subscription limits](https://comtrade.un.org/en/subscriptions).

### World Bank Logistics Performance Index (LPI)

- **Role:** national-level benchmark of customs, logistics infrastructure, shipment arrangement, service quality, tracking and timeliness perceptions.
- **Format:** downloadable CSV/Excel from World Bank DataBank.
- **Use:** background priors for country-level scenario context.
- **Limitations:** national aggregate and periodic survey index, not route-specific or live; it must not be used as an individual shipment delay predictor.
- **Official links:** [DataBank](https://databank.worldbank.org/id/1aecc4e9), [data catalog](https://datacatalog.worldbank.org/infrastructure-data/search/dataset/0038649/logistics-performance-index).

## 7. Initial role-based shortlist (not final approval)

| Need | First candidates | Important caveat |
|---|---|---|
| Cross-modal official hazard discovery | GDACS, USGS; NASA FIRMS after key/terms | Hazard near asset ≠ confirmed asset/route impact |
| Maritime forecast/environment | Open-Meteo Marine; IMD marine products for India | Forecast/briefing ≠ navigation closure |
| Maritime port activity | IMF PortWatch | Estimated AIS-derived activity, not shipment manifests |
| Port reference geometry | NGA World Port Index | Static; check identifier compatibility with PortWatch |
| Maritime security/navigation warning | UKMTO and region-specific NGA/NAVAREA sources | Programmatic access not yet proven |
| Road network | OpenStreetMap | Network only, not live closure/traffic |
| Road incidents/flow | Compare TomTom vs HERE; UK National Highways for a regional example | Key, quota, region and licence checks |
| India road-weather context | IMD NHAI highway-warning category | API details and closure semantics unresolved |
| Air weather | AviationWeather.gov | Weather hazard, not flight cancellation evidence |
| Airspace restrictions | FAA NOTAM (US) and EUROCONTROL EAD (contractual) | Registration/agreement and geographic scope |
| Aircraft movement | OpenSky Network | No cargo identity or operational delay reasons |
| News discovery | Google News RSS, GDELT | Secondary, duplication/relevance; not ground truth |
| Historical benchmarks | NOAA HURDAT2/Storm Events, EM-DAT, CPPI, Eurostat, UN Comtrade | Each has distinct scope, lag, licence and granularity |

## 8. Open questions before integration

1. Do the public GDACS, PortWatch, WPI, IMD and AviationWeather sample queries return valid and sufficiently current payloads from the user's Windows network?
2. Does IMD's newer `api.imd.gov.in/api/v1` access require IP whitelisting, authentication, or a registration process, given that its older API guide explicitly required a whitelisted public IP?
3. Which IMD NHAI highway-warning endpoint URL and sample schema are currently supported?
4. Can the UKMTO legacy endpoint be shown to be officially supported, stable and legally reusable?
5. Are PortWatch daily rows sufficiently complete and recent for the ports in our network, and can their `portid` values be joined to NGA WPI?
6. Which single road traffic provider (if any) provides sufficient target-region coverage within an acceptable free quota and licence?
7. What access agreement, pricing and use rights would be required for FAA, EUROCONTROL or OpenSky data in an academic prototype?
8. Can we construct reproducible historical event cases with enough source detail to create defensible event/verification labels?

## 9. Source classification caution

The candidate sources in this catalogue do not all report the same thing. Do not fuse them into one generic “disruption event” without retaining source type and semantics. In particular:
- METAR/TAF/wave/cyclone forecasts are weather/environment data.
- GDACS/USGS/FIRMS are hazard detections or alerts.
- NOTAM/NAVAREA/road closure bulletins may represent formal operational restrictions, subject to exact source semantics and validity.
- PortWatch and OpenSky are transport-activity indicators.
- OSM and WPI are network/reference data.
- RSS/GDELT are secondary reports.
- Synthetic supplier/shipment/inventory records are test fixtures, never real-world observations.


## 8. Additional cross-modal disaster mapping and flood sources

### Copernicus Emergency Management Service (CEMS) Rapid Mapping

- **Maintainer:** European Commission Joint Research Centre / Copernicus Emergency Management Service.
- **Role:** mapping activations for floods, wildfires, earthquakes, storms, industrial accidents and other emergencies. It can expose affected-area boundaries and derived mapping products.
- **Documented API:** public activation API:
  https://mapping.emergency.copernicus.eu/activations/api/activations/
- **Documented fields:** activation code, countries, event category/name, centroid, activation time, last update, response phase, closed flag, number of areas of interest and number of products.
- **Products:** activation-specific metadata links to vector/raster mapping products and GIS services; products may include flood extent, fire scar or other event delineation.
- **Access/cost:** public information and non-sensitive mapping products are generally made available free and open. Exceptional restrictions may apply for security or third-party rights. CEMS service activation itself is restricted to authorised users; SupplySentry should consume already published activations/products.
- **Strength:** spatially explicit, satellite-supported evidence about an affected area. This may be more useful for exposure analysis than a generic article.
- **Limitations:** coverage depends on activation decisions; mapping products may arrive hours or days after an event; the product may describe damage/extent rather than a live transport restriction. Store product version and acquisition/processing dates.
- **Initial disposition:** high-priority cross-modal mapping/evidence source; add an endpoint probe after checking current API schema and sample product access.
- **Official links:** [CEMS API guide](https://mapping.emergency.copernicus.eu/about/how-to-harvest-cems-mapping-data/), [citation guidelines](https://mapping.emergency.copernicus.eu/about/citation-guidelines/), [Copernicus data access](https://emergency.copernicus.eu/data/).

### Copernicus Global Flood Awareness System (GloFAS) — forecast

- **Maintainer:** Copernicus Emergency Management Service with ECMWF.
- **Role:** global river-flood forecasting. It estimates river discharge and flood probabilities at river-network/grid locations. This is a forecast product, not a satellite map of currently inundated roads.
- **History and horizon:** operational since 2018; daily medium-range forecasts, up to 15 days, with historical hindcast/forecast archives described by the provider. Seasonal outlooks extend to seven months and are monthly. Forecast product versions and exact archive access must be checked per dataset.
- **Access:** forecast datasets are downloadable through the Copernicus Early Warning Data Store (registration may be required). MARS is described for operational users; FTP access may be arranged on request. GloFAS also publishes WMS-T services for visual/temporal access. A simple anonymous public JSON API should not be assumed.
- **Cost and attribution:** Copernicus early warning data are generally free/open, with some registration-gated products and restrictions. Reuse/communication must follow product terms and source acknowledgement, such as “Generated using Copernicus Emergency Management Service information [Year]”.
- **Strength:** forward-looking river-flood risk for road and inland supply-chain corridors, before a flood extent is mapped.
- **Limitations:** river-focused; the service does not provide real-time flash-flood forecasts, coastal flood forecasts or a direct inundated-area map. A forecast is not a road closure or proven asset impact.
- **Initial disposition:** high-value forecast candidate, but access/data-product test is pending. Do not add it to the first integration set until the relevant dataset can be downloaded and its time/geometry/uncertainty fields understood.
- **Official links:** [GloFAS data and services](https://global-flood.emergency.copernicus.eu/general-information/data-and-services/), [GloFAS about and limitations](https://global-flood.emergency.copernicus.eu/), [Copernicus access portal](https://emergency.copernicus.eu/data/).

### Global Flood Monitoring (GFM) — satellite-observed flood extent

- **Maintainer:** Copernicus Emergency Management Service / European Commission Joint Research Centre.
- **Role:** near-real-time satellite-based flood monitoring using Sentinel-1 Synthetic Aperture Radar (SAR). It produces flood/water extent layers and related quality/impact information. This is a remotely sensed observation/product, not a forecast.
- **Timeliness/history:** service information describes monitoring with an approximate eight-hour lag from Sentinel-1 image acquisition, subject to satellite acquisition and product processing. Historical product availability is described from 2015 onward; verify product archive coverage for a selected event.
- **Spatial detail:** provider product documentation describes 20 m pixel sampling for global flood extent products (product resolution, not guaranteed 20 m positional accuracy). Product-specific quality flags, acquisition metadata and reference-water layers must be inspected.
- **Access:** the service offers temporal WMS, notifications and product-specific REST APIs. The exact data product and API path should be chosen from current service documentation; do not infer a permanent endpoint from a map viewer URL.
- **Cost and attribution:** Copernicus data are generally free/open, but individual product restrictions can apply. Follow the specific product licence/terms and required Copernicus acknowledgement.
- **Strength:** geospatial flood extent that may support post-event road/facility exposure checks. It provides evidence of detected surface water/flooding, stronger for spatial exposure than a generic forecast polygon.
- **Limitations:** coverage depends on Sentinel-1 acquisition and processing; water classification and flood extent have uncertainty, and urban/vegetated terrain can be difficult. It does not identify road closures, building access, transport status or shipment impact.
- **Initial disposition:** high-value cross-modal geospatial evidence candidate. Test one known historic flood activation/product and verify geometry, timestamp, quality flags, retrieval mechanism and reuse rights before recommending Phase 3.
- **Official links:** [GFM data and services](https://global-flood.emergency.copernicus.eu/general-information/data-and-services/), [Copernicus flood monitoring](https://global-flood.emergency.copernicus.eu/), [Copernicus terms](https://global-flood.emergency.copernicus.eu/terms-of-service/).

## 9. Road routing engines (not disruption sources)

### OSRM — Open Source Routing Machine

- **Maintainer:** OSRM open-source community.
- **Role:** route calculation, distance/duration, map matching and network-based routing using OpenStreetMap extracts.
- **Access:** self-hosted server can be run against selected OSM data. Public demo servers are for limited testing and should not become a production dependency.
- **Strength:** reproducible, self-hosted route calculations without a commercial routing API quota.
- **Limitations:** routing profile and map snapshot affect results; standard OSM routing does not know live traffic or current road closures unless such information is separately incorporated. It does not prove route capacity or a real shipment ETA.
- **Licence:** OSRM software is open-source; review its project licence and the OSM ODbL obligations for the map data used.
- **Initial disposition:** candidate for local road route baseline after OSM extract/licence and profile tests.
- **Official links:** [OSRM project](https://github.com/Project-OSRM/osrm-backend), [OSM routing description](https://wiki.openstreetmap.org/wiki/OSRM).

### GraphHopper

- **Maintainer:** GraphHopper open-source project and commercial services.
- **Role:** route calculation, travel distance/time, profiles, restrictions, map matching and alternative routes over OSM by default.
- **Access:** can be run as a Java library or standalone server. Hosted GraphHopper APIs have separate account/pricing conditions and must not be confused with the self-hosted engine.
- **Licence:** GraphHopper open-source engine is released under Apache License 2.0; underlying map data is typically OSM and remains subject to ODbL attribution/share-alike considerations.
- **Strength:** configurable truck/car/bike and other profiles, road attributes/restrictions, alternatives and self-hosting.
- **Limitations:** calculated route/time is a model output over a map snapshot, not a traffic observation or guaranteed operational route. Live traffic and closure restrictions must come from separate feeds.
- **Initial disposition:** compare with OSRM for route feasibility and implementation complexity; do not adopt both without a clear reason.
- **Official links:** [GraphHopper project](https://github.com/graphhopper/graphhopper), [routing profiles and map data](https://docs.graphhopper.com/guides/map-data-and-routing-profiles).

## 10. Additional-source conclusion

CEMS and GloFAS improve the cross-modal hazard/geospatial layer. OSRM and GraphHopper improve road-route calculation. None should be mistaken for a live transport closure source. Each candidate remains subject to endpoint/format tests and source-specific terms review.


## 11. Additional maritime vessel-activity datasets

### NOAA Marine Cadastre / AccessAIS — Nationwide AIS vessel data

- **Maintainers:** NOAA Office for Coastal Management and Bureau of Ocean Energy Management, using U.S. Coast Guard Nationwide AIS receiver data.
- **Role:** historical vessel-position and vessel-characteristic observations for maritime traffic analysis.
- **Coverage/history:** U.S. coastal waters, territorial/EEZ and associated ocean-planning coverage. Annual historical vessel-traffic data are listed from 2009 through 2026; the reviewed 2026 InPort metadata has a current time extent of 2026-01-01 to 2026-09-30. Do not call this a global AIS feed.
- **Formats/access:** AccessAIS offers area/time-filtered downloads in CSV and GeoParquet. Bulk annual products are available through Marine Cadastre; additional vessel track GeoParquet products are described for 2024–2026. Broader catalog pages also list GeoPackage, GeoTIFF and Esri services for vessel-traffic products.
- **Fields:** MMSI, base date/time, longitude, latitude, SOG, COG, heading, vessel name, IMO, call sign, vessel type, navigation status, vessel length/width/draft, cargo classification and transceiver, according to the 2026 metadata.
- **Sampling:** original records are filtered to one-minute intervals. AccessAIS says new records are added quarterly. The 2026 metadata indicates a Jan–Sep 2026 extent at the time reviewed.
- **Strength:** useful actual vessel broadcast positions for route-density, port-approach and historical vessel-movement studies. This is a stronger historical activity benchmark than aggregate port calls alone.
- **Limitations:** geographic scope is U.S.-centred, not global. AIS receiver coverage and vessel equipment/behavior cause gaps. Vessel classification does not identify actual shipment cargo contents or supplier. USCG says nationwide AIS feeds are not generally available to the public as an unrestricted real-time feed; some historical data are publicly available through Marine Cadastre.
- **Licence/terms caution:** AccessAIS currently describes content as CC0 1.0, while the 2026 InPort metadata includes “For coastal and ocean planning” as a use constraint. Resolve the applicable product/distribution terms before redistribution or broader commercial use.
- **Initial disposition:** high-value historical maritime activity benchmark for U.S. coastal scenarios; not a live/global Monitoring Agent dependency. Use a small geographic/time window first.
- **Official links:** [AccessAIS](https://coast.noaa.gov/accessais/), [Vessel Traffic data](https://coast.noaa.gov/digitalcoast/data/vesseltraffic.html), [2026 InPort metadata](https://www.fisheries.noaa.gov/inport/item/80362), [NOAA OCM data repository](https://github.com/NOAA-OCM/ocm-marinecadastre-ais-vessel-traffic).

### Global Fishing Watch — fishing-vessel activity only

- **Maintainer:** Global Fishing Watch.
- **Role:** API and datasets for apparent fishing activity, vessel identity, encounters/transshipment indicators and potential dark-vessel activity.
- **Access:** requires account registration, API token and agreement to usage terms. The API documentation states that its APIs are available only for non-commercial purposes.
- **Strength:** global ocean activity context and research on fishing vessels, encounters and potential AIS-dark activity.
- **Limitations:** fishing-focused activity is not a representative feed of container ships, bulk carriers or the overall commercial freight fleet. Some underlying information combines AIS with government vessel-monitoring data available through partnerships. It does not replace general commercial-vessel AIS tracking.
- **Initial disposition:** do not integrate as a general maritime freight activity source. Revisit only if a clearly scoped fishing-vessel or illegal-fishing risk use case emerges and non-commercial terms fit.
- **Official links:** [Global Fishing Watch API documentation](https://api-doc.globalfishingwatch.org/), [API overview and access requirements](https://globalfishingwatch.org/our-apis/).

