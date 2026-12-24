# Stage B source assessment — TomTom Orbis Maps Traffic API v2

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; endpoint response testing and licence review remain pending.  
**Source role:** Road transport — live traffic incidents and traffic-flow context.

## 1. What this source provides

TomTom Orbis Maps Traffic API v2 provides real-time road-traffic information through REST services. The most relevant structured endpoint for SupplySentry2 is **Incident Details**. It returns incidents in or intersecting a requested geographic bounding box. The documented incident payload uses JSON with GeoJSON feature geometry.

Incident categories documented for the API include accident, fog, dangerous conditions, rain, ice, jam, lane closed, road closed, road works, wind, flooding and broken-down vehicle. Useful properties include:

- incident ID and category;
- GeoJSON geometry and coordinates;
- delay magnitude (unknown, minor, moderate, major, or undefined);
- event descriptions/codes;
- start and end time, when available;
- affected road names/locations (`from`, `to`) and road numbers;
- affected length in metres and estimated delay in seconds;
- present/future time validity;
- probability of occurrence (certain, probable, risk_of, improbable);
- number of user reports and last report time, when available.

This is valuable because it can provide an operational road-impact signal that complements weather or disaster sources. For example, a weather source may report heavy rain while TomTom may report flooding, a road closure or a delay on a mapped road. TomTom's traffic report does not, by itself, establish the official legal status of a closure or prove that a particular shipment is affected.

## 2. Official access and endpoint

- Product documentation: https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/introduction
- Incident Details documentation: https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-incidents/incident-details
- Market coverage: https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/market-coverage
- Pricing: https://docs.tomtom.com/pricing
- Plan behaviour: https://docs.tomtom.com/platform/documentation/my-tomtom/plans-balance-and-top-ups
- QPS limits: https://docs.tomtom.com/platform/documentation/api-best-practices/qps-limits
- API key instructions: https://docs.tomtom.com/platform/documentation/my-tomtom/how-to-get-a-tomtom-api-key

Documented Incident Details GET endpoint:

`https://api.tomtom.com/maps/orbis/traffic/incidents/details?apiVersion=2&bbox={minLon},{minLat},{maxLon},{maxLat}&timeValidity=present`

Authentication is required. TomTom recommends sending the key in the `TomTom-Api-Key` HTTP header rather than as a query-string parameter. The `TomTom-Api-Version: 2` header is preferred over the `apiVersion` query parameter. The response fields are selected using the `Attributes` header. A documented example requests the incident category, GeoJSON geometry and selected properties.

Request constraints stated in the endpoint documentation:
- Bounding-box coordinates use EPSG:4326 and are ordered minimum longitude, minimum latitude, maximum longitude, maximum latitude.
- A GET bounding box may cover at most 10,000 km².
- GET can request at most 5 incident IDs; POST can include at most 100 incident IDs.
- Bounding-box and ID selection are mutually exclusive.
- Present and future incidents can be selected through the time-validity filter.

## 3. Formats and technical shape

- **Transport:** HTTPS REST.
- **Incident Details response:** JSON containing GeoJSON Feature-like incident objects and geometry.
- **Other products:** vector tiles (structured vector tile data) and raster tiles (images). Raster tiles are not the right choice for extracting structured observations. Vector tiles can carry data but require tile decoding and are more complex than the Incident Details JSON endpoint.
- **Coordinate reference:** EPSG:4326 for the documented bounding box; confirm geometry coordinate order and spatial validity from an actual sample response.
- **Pagination / full-result behaviour:** not established from the reviewed Incident Details page. Do not assume a bounding-box query returns an unlimited complete list.

## 4. Geographic coverage

The official Orbis v2 market-coverage page lists India for both Traffic Incidents and Traffic Flow. It also lists many countries across Asia, Europe, the Americas, Africa and Oceania, including Singapore, Malaysia, Thailand, Vietnam, Japan, the United Kingdom, Germany, France, the United States, Brazil, South Africa, Australia and New Zealand.

Important limitation: a country-level coverage checkmark is not evidence that every road, rural area, road class or route segment has equal data density. Actual coverage must be sampled on the specific corridors and regions relevant to the project. Coverage is market-based, not a guarantee of global/universal road coverage.

## 5. Pricing and usage limits

The official pricing page currently advertises these monthly freemium allowances for products that list both TomTom Maps and TomTom Orbis Maps:

| Product | Published free monthly allowance | Relevance |
|---|---:|---|
| Traffic Incidents API Details | 2,500 requests/month | Directly relevant; Orbis is listed |
| Traffic Flow & Incidents API Vector Tiles | 200,000 requests/month | Orbis is listed; tile-based and must be counted per product's request definition |
| Traffic Flow & Incidents API Raster Tiles | 200,000 requests/month | Orbis is listed, but raster images are not suitable as the main structured-data source |

The pricing page also lists **Traffic Flow API Segment Data — 20,000/month**, but this entry appears under TomTom Maps rather than the Orbis Maps product selector. It must **not** be treated as an Orbis v2 entitlement without confirmation from TomTom.

Plan behaviour:
- Freemium: no payment or credit card is stated as required; when an API's monthly allowance is exhausted, further requests to that API are blocked until the allowance renews.
- Pay as you grow: keeps the free monthly allowance and uses a prepaid balance for usage above it.
- Enterprise: contract pricing.
- The reviewed pricing pages do not establish a final INR cost for usage above the free allowance; the pricing calculator/account product selection must be checked before any paid use.

Default QPS:
- TomTom's current general QPS page gives **10 queries per second for Traffic**.
- It explicitly warns that some endpoints, including tile and non-tile endpoints, can have different QPS values. Treat 10 QPS as a published default, not a guaranteed Incident Details endpoint quota. Verify the effective limit for the selected API key/product.
- QPS is separate from the monthly freemium request allowance.

## 6. Freshness and historical depth

- The product is described as using TomTom real-time traffic data.
- Incident records can contain start/end times and a last-report time.
- The reviewed Orbis v2 documentation does not state a precise refresh interval for Incident Details, nor a historical archive period for this endpoint.
- Do not treat its present/future incident query as a historical incident dataset. Historical traffic analysis is offered through separate TomTom products, but those are not the same endpoint and would need their own Stage B assessment.

Therefore: current operational monitoring is the advertised use; historical depth and exact update cadence remain unknown pending product documentation or provider confirmation.

## 7. Reliability, data quality and interpretation risks

Potential strengths:
- structured records rather than news-only narratives;
- geometry and road identifiers/names for spatial matching;
- event categories and severity/delay fields;
- time validity and probability fields;
- explicit country-level market coverage and published freemium quotas.

Risks to test:
- missing coordinates, road numbers, start/end times or delay values;
- whether event IDs remain stable across updates;
- duplicate or overlapping incidents;
- meaning of probability and report-count fields;
- incident update/disappearance behaviour;
- geographic density across motorways, national highways, state roads and rural routes;
- API response limits, latency and consistency between repeated calls;
- whether closures are provider-reported traffic conditions rather than authoritative government closure orders.

## 8. Licensing, storage and redistribution

TomTom requires an API key and account. Its public copyright guidance says use of copyright-protected TomTom material is reserved unless permitted by law or under a corresponding agreement, and it refers users to applicable agreement terms and attribution requirements.

The documentation reviewed here does **not** conclusively establish the exact rights for this project to:
- retain raw Incident Details responses indefinitely in PostgreSQL;
- use the data in a student/research demonstration;
- republish or redistribute raw or derived incident records;
- expose the data to other users through a public dashboard or API.

These rights must be checked against the current developer/API terms attached to the account and the specific product before persistent collection or public display. A free request allowance does not automatically grant unrestricted storage or redistribution rights.

## 9. Complementarity within SupplySentry2

Potential contribution:
- **Road impact layer:** reports a traffic incident, delay or closure and its geometry.
- **Weather source complement:** weather feeds can provide the environmental condition; TomTom can provide an observed traffic-impact signal.
- **Disaster source complement:** a flood/fire/disaster alert can be compared spatially and temporally with traffic incidents.
- **Geographic reference complement:** road-network data can help associate an incident with corridors and nearby infrastructure.

It does not provide rail or aviation operations, shipment identities, supplier inventory, commodity-level cargo details or authoritative confirmation that a particular consignment is delayed.

## 10. Practical testing status and next test

**Completed in this assessment:** reviewed the current official Orbis v2 product, Incident Details, market coverage, pricing, plan and QPS documentation. This is documentation research, not a successful authenticated API call.

**Not completed:** no API key was created or used; no live Incident Details payload was retrieved; no latency, completeness, stability, history or storage-rights test was performed.

When the user is ready to test locally, use a small request over one known road corridor with an API key stored in an environment variable, never pasted into chat or committed. Inspect HTTP status, response size, JSON validity, incident count, geometry, fields, timestamps and response headers. A small one-off test should be followed by a second request after a modest interval to check whether identifiers and updates behave consistently. Do not run high-frequency polling during feasibility research.

## 11. Provisional assessment

**Provisional fit: promising road-incident candidate; not approved for integration.**

Why it merits further comparison:
- India and a broad set of other markets are explicitly listed;
- Incident Details is a structured JSON/GeoJSON endpoint;
- the free monthly allowance is published and the Traffic default QPS is documented;
- its reported traffic-impact data can complement weather, disaster and location sources.

Reasons not to select it yet:
- the 2,500 monthly incident allowance may be tight for broad multi-corridor polling;
- precise incident update cadence and historical depth are not established;
- Orbis-specific flow-segment access should not be confused with the older TomTom Maps segment-data product;
- actual Indian corridor coverage and data quality need a local sample;
- storage, retention and redistribution permissions need review.

**Stage B disposition:** keep in the road-source comparison set alongside HERE Traffic. Reassess after practical tests and licensing review in Stage C/D.
