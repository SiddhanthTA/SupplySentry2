# Stage B source assessment — MarineTraffic / Kpler Maritime APIs

**Research date:** 2026-12-24  
**Project branch:** \`phase-2/source-feasibility\`  
**Stage:** B — detailed source feasibility  
**Assessment status:** \`DOCUMENTATION_VERIFIED\`; authenticated access, commercial quote, sample payloads under a customer token and licence clarification remain pending.  
**Source role:** Maritime transport — AIS positions, vessel/voyage context, port events, port congestion and historical tracks.

## 1. Provider and API-version distinction

MarineTraffic's data/API services are now part of Kpler. Current documentation is split between:
- **Maritime 2.0 GraphQL API:** vessel information, positions, voyages, port events, vessel characteristics, predicted vessel-to-port ETA, routing and port congestion (beta).
- **Geospatial Web Services (GWS):** Latest Vessel Information (LVI), Historical Vessel Points/Tracks (HVP/HVT), delivered using OGC web services.
- **Legacy REST APIs:** older AIS/port-call services. Some older documentation explicitly links users to newer Kpler endpoints.
- **Legacy Messages API:** a REST API for raw/decoded AIS messages. It is listed in the documentation navigation under Legacy, so do not assume it is the default new integration route.

The old MarineTraffic REST endpoint docs remain accessible, but the Vessel Positions page points to a newer Kpler endpoint and asks customers to contact their Customer Success Manager. The historic Vessels API and Historical Positions API are explicitly marked discontinued in the current documentation navigation. A new integration should be scoped against Kpler Maritime 2.0 / GWS and the exact service listed in the customer order, not built from old REST examples by default.

## 2. What information is available

### A. Maritime 2.0 GraphQL

The API can combine related maritime data through a single GraphQL endpoint:
- vessel static identity and characteristics;
- latest vessel position and position timestamp;
- voyage destination and ETA;
- port arrival/departure events;
- port congestion indicators;
- predicted vessel route / vessel-to-port ETA products (subject to product entitlement).

Vessel position fields can include MMSI, IMO, name, callsign, ship type, latitude, longitude, course, speed, heading, rate of turn, navigational status, position timestamp and collection type/source. Vessel static and characteristics can include flag, dimensions, draught, deadweight, gross tonnage, build year and vessel subtype. Some extended vessel-characteristic fields require additional licensing.

### B. Port Events

Current Port Events queries can return live and historical arrival/departure events for ports, anchorages, terminals and canals. The documentation says the historical series goes back to **6 September 2022** and covers all vessel types.

Useful fields include:
- actual time of arrival (\`ata\`) and departure (\`atd\`);
- event duration;
- vessel draught at arrival/departure and draught change;
- event ID, creation timestamp and update timestamp;
- event state (open/closed);
- location ID, name, type, country, UN/LOCODE and center point;
- vessel ID and static details (MMSI, IMO, name, callsign, ship type).

Supported location classes include ports, anchorages, container terminals, dry-bulk terminals, gas terminals, general-cargo terminals, liquid-bulk terminals, passenger terminals, Ro-Ro terminals, shipyards and canals.

This is useful for identifying port visits and estimating time spent at an operational location. It does not identify the actual cargo, consignment or supplier.

### C. Port Congestion API (beta)

The current Maritime 2.0 documentation labels Port Congestion as **beta**. It exposes a set of more processed congestion indicators:
- composite congestion index, including an index value and level (traffic-light style);
- count of commercial vessels within a port polygon;
- count of vessels in anchorage;
- waiting time at port before entering;
- probability of waiting, based on the share of arrivals that waited in anchorage;
- port turnaround time;
- breakdowns by ship type and time interval, with latest-value and aggregate/statistical objects.

This may be more useful for supply-chain risk monitoring than collecting raw AIS points alone. It is distinct from a port's official closure status: a high congestion index or long wait is an operational signal, not proof that the port is closed.

Because this API is beta, confirm product availability, metric definitions, update cadence, historical query window and stability with Kpler before depending on it.

### D. Latest Vessel Information (LVI)

LVI returns latest vessel information using Kpler AIS data. Documentation describes:
- global or user-defined area of interest;
- WGS84 point geometry;
- latest positions and associated static/voyage information for MMSI/eEID in the last seven days;
- source types including satellite AIS, satellite+terrestrial AIS, and satellite+terrestrial+dynamic AIS, depending on the product/data package.

Fields include MMSI, IMO, vessel name, callsign, vessel type/code/subtype, flag, position timestamps, point geometry, longitude/latitude, speed/course/heading/rate-of-turn/navigation status, source, insertion timestamps, message type, length, width, destination, ETA and draught.

Delivery:
- WFS feature data: CSV, GML, GeoJSON, Shapefile.
- WMS map/image output: PNG, JPEG, KML and other image/map formats.
For structured data ingestion, WFS is the relevant interface; WMS is principally for map/image rendering.

### E. Historical Vessel Points / Tracks (HVP/HVT)

These services provide historical vessel positions and track geometries:
- global area of interest;
- point positions (HVP) and line/track segments (HVT);
- WGS84 geometry;
- satellite and/or terrestrial AIS history, with source-specific historical start dates:
  - satellite AIS or satellite+terrestrial AIS back to July 2011;
  - satellite+terrestrial+dynamic AIS back to April 2021;
  - standard Lemur satellite+terrestrial data packages back to September 2022.
- fields include vessel IDs, ship type, flag, destination/ETA/draught, coordinates/track geometry, speed/course/heading, navigation status, source and timestamps.

These are data availability start dates described for the service/data source combinations, not a guarantee that every vessel has continuous complete positions for the entire period. The customer plan, historical product entitlement and data-source vintage must be confirmed.

WFS supports CSV, GML, GeoJSON and Shapefile; WMS provides raster/map outputs such as PNG, JPEG, GIF and KML/KMZ.

### F. Legacy Messages API

The Messages API is a REST feed of AIS messages as received, in NMEA or decoded form:
- Bearer token authentication over HTTPS;
- JSON response;
- basic form returns timestamp, NMEA message and message ID;
- \`fields=decoded\` adds decoded fields and metadata;
- filters by MMSI, collection type (satellite, terrestrial, dynamic), message type, position polygon and received time;
- default rolling window is three hours;
- date-range queries can look back within the past seven days;
- response limit default 10,000, maximum 15,000, with cursor pagination;
- historic range pages document a 20,000-message maximum for one pagination mode; the service's exact limit wording varies by pagination context, so confirm against a real token;
- recommended call rate below 30 requests/minute for this legacy Messages API.

The Messages API is documented in the Legacy section. It is not the same thing as Maritime 2.0 GraphQL. For a new integration, prefer the current product that the provider offers under the quote/order; do not select the legacy Messages API merely because its documentation is easier to find.

The decoded schema intentionally separates Position AIS messages and Static AIS messages. For example, position messages have coordinates while static messages provide IMO/name/ship type. They must be joined by MMSI and time carefully rather than expecting every individual message to contain every field.

## 3. Official documentation and product links

- MarineTraffic/Kpler API service overview: https://support.marinetraffic.com/en/articles/9552659-api-services
- How to access API services: https://support.marinetraffic.com/en/articles/9552798-how-to-access-and-review-your-api-services
- Current Maritime 2.0 GraphQL documentation: https://servicedocs-sm.kpler.com/maritime-2-0/
- Kpler Messages API (Legacy): https://servicedocs-sm.kpler.com/messages-api/
- Latest Vessel Information (LVI): https://servicedocs-sm.kpler.com/latest-vessel-information-lvi/
- Historical Vessel Points/Tracks (HVP/HVT): https://servicedocs-sm.kpler.com/historical-vessel-points-and-tracks-hvp-hvt/
- Single-vessel port calls in legacy REST docs: https://servicedocs.marinetraffic.com/tag/Single-Vessel-Events/
- Vessel positions in legacy REST docs: https://servicedocs.marinetraffic.com/tag/AIS-API/
- Kpler terms of use: https://www.kpler.com/company/terms-of-use
- Kpler master agreement: https://www.kpler.com/company/master-agreement
- API onboarding/demo: https://www.kpler.com/demos

## 4. Authentication and access process

### Maritime 2.0 GraphQL
- HTTPS POST to \`https://api.sml.kpler.com/graphql\`.
- Bearer token in the \`Authorization\` header.
- API token is required. The documentation says to contact Kpler to purchase an API plan; new users can request a trial.
- GraphQL responses are JSON. The customer token determines which root queries and fields are authorised.

### LVI/HVP/HVT Geospatial Web Services
- HTTPS service at \`https://services.exactearth.com/gws\`.
- Authentication via user token or username/password (Basic authentication).
- Token is passed via the \`authKey\` query parameter for WFS/WMS.

### Legacy Messages API
- Bearer token over HTTPS.
- Customer or trial token required.

MarineTraffic help material published 2026-10-16 explicitly distinguishes ordinary Online Plans (Basic/Essential/Enterprise) from API Services. Purchasing an Online Plan does **not** automatically include API access. API Services are sales-supported and require contacting an account manager or requesting a demo.

No account, API key or trial was created/requested during this research. No paid service was activated.

## 5. Formats and integration shape

| Service | API style | Structured output |
|---|---|---|
| Maritime 2.0 | GraphQL over HTTPS POST | JSON response |
| LVI / HVP / HVT | OGC WFS/WMS | WFS: CSV, GML, GeoJSON, Shapefile; WMS: map/image outputs |
| Legacy Messages API | REST over HTTPS | JSON with NMEA or decoded fields |
| Older MarineTraffic REST services | REST over HTTPS | JSON, XML, CSV or JSON object format depending on endpoint |

The GraphQL approach allows the client to request exactly the fields needed, and multiple related root queries can be combined. However, each root query in a multi-root request counts separately against the documented rate limit. GraphQL responses use HTTP 200 even when the JSON contains errors or partial results; the client must inspect the top-level \`errors\` array and \`extensions\` fields, not only the status code.

## 6. Usage limits and rate limits

### Maritime 2.0 GraphQL
The current documentation states:
- up to **60 requests per minute per token**;
- a leaky-bucket/moving-window implementation;
- each independent root query in a multi-root GraphQL request counts separately;
- a response can include \`extensions.requestQuota.limit\` and \`remaining\`;
- exceeding quota may produce \`TOO_MANY_REQUESTS\` or a queued request may time out.

This is a request-rate limit, not a monthly free-call allowance. It does not establish how many monthly queries are included in the paid plan.

### Legacy Messages API
- The API documentation recommends staying below **30 requests per minute**.
- Default limit is 10,000 results with a maximum of 15,000 on the regular response path; pagination is required for larger result windows.
- It is a high-volume feed. Query only the area/vessels/message types/time window that matter.

### Legacy MarineTraffic REST
- The documentation has a hard technical cap of 100 total requests per minute per API key (successful and unsuccessful).
- The actual allowed successful call frequency is set per API key in the contract. The support error-code page lists default examples for subscription services: one simple response every two minutes, and one extended/full response per hour. These are defaults/examples, not a guaranteed universal rate for every endpoint or current customer.
- API Services have different call limits from ordinary MarineTraffic Online Plans.

## 7. Price, free access and trial

- No public API price schedule or monthly free API quota was found for current MarineTraffic/Kpler AIS and Maritime 2.0 data products.
- Kpler documentation directs prospective customers to contact sales to purchase an API plan.
- A trial can be requested, but the documentation does not establish an automatic free self-service allowance, a trial duration, number of calls, or the exact products included.
- MarineTraffic Online Plan pricing should not be mistaken for API pricing; Online Plans and API Services are separate.
- Extended vessel characteristics have an additional licence requirement.
- Port Congestion is marked beta; verify whether it is included in a trial/plan or quoted separately.

**Cost classification:** commercial / contact sales; free API tier not established. Do not assume trial means unrestricted free production use.

## 8. Geographic coverage and data source

- Maritime 2.0 / LVI / HVP/HVT documentation describes global coverage or global/user-defined areas of interest.
- AIS collection source can be satellite, terrestrial and (for some packages) dynamic. In the Messages API, the \`collection_type\` field distinguishes satellite, terrestrial and dynamic sources.
- LVI/HVP/HVT documentation describes different source packages and different historical start dates.
- MarineTraffic AIS feeds can report whether a message came from terrestrial, satellite or roaming antennas in the legacy REST sample.

This is stronger geographic coverage language than a purely terrestrial-only AIS service, but it is not a guarantee of identical reception density or latency everywhere. Coverage depends on vessel transmission, reception source, package entitlement and region. Obtain an actual trial sample covering the intended routes and target ports, and check the source field distribution.

## 9. Historical depth and update frequency

| Service | Documented time coverage |
|---|---|
| Maritime 2.0 vessel queries | Supports timestamp-based vessel/position query filters; full universal lookback not stated in the reviewed page |
| Port Events | Historical events back to 2022-09-06 |
| LVI | Latest vessel information within last 7 days |
| HVP/HVT | Global position/track history; source packages start July 2011, April 2021 or September 2022 as detailed above |
| Legacy Messages API | Rolling feed default 3 hours; time-range queries within past 7 days |
| Legacy single-vessel port calls | Available dates after 2015-01-16; each request's range capped at 190 days |
| Legacy berth calls | Available dates after 2017-07-03 |

No universal exact position-refresh interval was established for every Kpler product. The Messages API reflects incoming AIS message events; vessel messages do not arrive uniformly for every vessel. The latest position should be evaluated using its timestamp and ingestion timestamp. For legacy vessel-position REST the default timespan parameter is 5 minutes and can be raised to 1,440 minutes (24 hours), but this is a freshness look-back filter, not a promise that positions refresh every five minutes.

## 10. Licensing, retention and public display — major constraint

Kpler's current public Terms of Use explicitly cover MarineTraffic and other Kpler platforms. The terms say, except as expressly agreed in writing:
- users must not download, reverse engineer, modify, aggregate or create derived data from Kpler platform data;
- users must not copy, reproduce, publish, resell, sublicense or make the data available to another person;
- mirroring the data on another server is prohibited;
- the data are described as for research and internal business purposes; other internal/external dissemination is prohibited unless permitted by written agreement;
- text/data mining and automated collection, extraction, harvesting, bots, scripts or AI/ML processing are expressly reserved/prohibited unless Kpler has expressly authorised it in writing or a separate written agreement allows it.

The Master Agreement also describes strict restrictions on public map, website, app or other publicly accessible publication without prior express written consent. Contract/order-specific terms may grant additional rights, but those rights must be explicit.

This is a serious blocker for our intended architecture if it automatically collects data, stores it in PostgreSQL, processes it, and exposes results on a public web dashboard/demo. Even if the API has a trial token, this does **not** automatically authorise automated recurring ingestion, retention, LLM analysis, public display or redistribution.

Before considering Kpler as a project source, request written confirmation for:
1. automated scheduled collection and processing;
2. database storage and exact retention period;
3. use in student/research work and public portfolio demonstration;
4. public display of raw fields versus only derived indicators;
5. derived-data/AI analysis rights;
6. attribution requirements;
7. academic/trial pricing, included requests, historical access and region coverage.

## 11. Complementarity with SupplySentry2

Potential unique contributions:
- **Port congestion:** direct indicators for vessels in port/anchorage, waiting time, probability of waiting and turnaround time.
- **Port Events:** vessel arrivals/departures, terminal/anchorage/canal activity and event duration.
- **AIS position:** individual vessel position, speed, direction, navigation status and source.
- **Historical tracks:** route/position history for retrospective analysis, subject to plan.
- **Vessel characteristics:** vessel capacity/type/size to segment indicators.

Relationship with sources already researched:
- **IMF PortWatch:** aggregated daily port and chokepoint activity since 2019; PortWatch provides historical trade/activity context, whereas Kpler can provide finer-grained vessel/port observations and a direct congestion index.
- **GDACS / USGS / Copernicus / weather:** these identify environmental or disaster events; Kpler could show whether maritime activity or waiting/congestion changed nearby.
- **UKMTO / security alerts:** official/industry security reports identify an event; vessel/port observations may provide operational context.
- **Commercial AIS overlap:** VesselFinder and Kpler overlap strongly for vessel positions, port calls and vessel details. We should not assume we need both. Kpler's port congestion and history are potentially more differentiated, but the licence and price must justify them.

Limitations:
- AIS positions and port events do not identify named cargo consignments, supplier inventory, container contents or the material selected by the user.
- A port congestion score is a provider model/metric, not a confirmed closure or a direct measure of a specific company's shipment delay.
- Port Congestion is beta, so test stability and methodology before relying on it.

## 12. Practical test status

**Completed in this research pass:**
- reviewed Kpler/MarineTraffic API-service onboarding guidance;
- reviewed current Maritime 2.0 GraphQL API documentation and authentication;
- reviewed Port Events history and output schema;
- reviewed Port Congestion beta metrics and examples;
- reviewed LVI and HVP/HVT data products, formats, geographic coverage and historical source start dates;
- reviewed legacy Messages API formats, decoded fields, filters, seven-day lookback, pagination and 30-requests/minute guidance;
- verified Maritime 2.0's 60-requests/minute-per-token rate limit;
- reviewed current Kpler Terms of Use and Master Agreement for automated collection and external reuse restrictions.

**Not completed:**
- no authenticated API call, GraphQL query or WFS request;
- no trial token requested or received;
- no commercial quote or monthly quota information;
- no real Indian or global corridor sample to measure update latency/reception;
- no confirmation of database retention, public dashboard, research or automated AI processing rights;
- no validation of Port Congestion beta metric quality or time series behaviour.

## 13. Provisional assessment

**Provisional fit: technically strong maritime data suite; commercially and legally difficult until a written research/public-demo licence is obtained. Not approved for integration.**

Why it is more interesting than a simple AIS endpoint:
- current GraphQL supports vessel/position/voyage data and Port Events;
- Port Congestion beta supplies waiting time, anchorage counts, turnaround and a composite congestion index;
- GWS has global history back to 2011 for specified AIS source packages;
- multiple formats and structured identifiers/geometries are documented;
- 60 requests/minute per token is published for Maritime 2.0.

Reasons to withhold selection:
- no published public API price or free monthly quota;
- paid plans and trial access are sales-supported;
- public terms restrict automated data collection and public display absent written authorisation;
- Port Congestion is beta;
- current docs include both new and legacy products, with some older endpoints discontinued;
- significant overlap with other commercial AIS providers.

**Stage B disposition:** retain as a high-value maritime benchmark because of Port Congestion and historical AIS capabilities, but mark \`LICENSING_AND_COST_BLOCKER_PENDING_KPLER_WRITTEN_QUOTE\`. If Kpler will not grant affordable research, storage and public-demo rights, do not use it as a core source. Compare against VesselFinder only after the same permission questions are answered.
