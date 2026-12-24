# Stage B source assessment — Oceanbolt Enterprise API and maritime intelligence

**Research date:** 2026-12-24  
**Project branch:** \`phase-2/source-feasibility\`  
**Stage:** B — detailed source feasibility  
**Assessment status:** \`DOCUMENTATION_VERIFIED\`; authenticated data access, current quote, sample response quality and exact contractual permissions remain pending.  
**Source role:** Maritime transport — bulk commodity trade flows, vessel activity, port calls, congestion, tonnage and vessel turnaround.

## 1. What Oceanbolt is

Oceanbolt is a maritime market-intelligence product owned by Veson Nautical (Veson announced its acquisition in September 2021). It is specifically designed around bulk commodity shipping, trade flows, vessel movements, port congestion and turnaround analytics.

Veson's current product page advertises:
- real-time positions for 23,000+ vessels;
- 9 billion+ tons of cargo tracked annually;
- 170 commodities;
- live and historical commodity trade-flow, freight-tonnage, vessel-position, congestion and turnaround information.

These are provider claims about its commercial platform, not independent coverage measurements. Oceanbolt is not a general all-mode transport feed.

The API documentation groups data into:
- Congestion;
- Tonnage and fleet speed;
- Trade Flows;
- Dry dock;
- Port Calls;
- Entities/reference data;
- Fleet and custom polygon management;
- Vessel data and vessel states;
- Canal throughput and sustainability services.

**Important scope:** the default Oceanbolt data platform is dry bulk. The API docs also describe tanker, LNG and LPG data platforms, selected through the \`x-ob-platform\` header. The reviewed material does not establish that the API covers container liner cargoes or every commodity/material in our project. A specific commodity catalogue and exact inclusion of lithium, nickel, cobalt, graphite, copper and rare-earth-related cargoes must be checked in an entitled sample or provider confirmation.

## 2. Official access and API documentation

- Current OpenAPI documentation: https://openapi.oceanbolt.com/
- API getting started: https://help.veson.com/oceanbolt/getting-started-with-our-api
- API guide in Veson Help Center: https://help.veson.com/oceanbolt/oceanbolt-data-api
- Python SDK documentation: https://python-sdk.oceanbolt.com/
- API product page: https://veson.com/products/oceanbolt/api/
- Oceanbolt product overview: https://veson.com/products/oceanbolt/
- AIS methodology: https://help.veson.com/oceanbolt/ais-data-methodology
- Trade Flow service: https://help.veson.com/oceanbolt/trade-flow-service
- Trade Flow Identification and Tracking methodology: https://help.veson.com/oceanbolt/trade-flow-identification-and-tracking
- Congestion service: https://help.veson.com/oceanbolt/congestion-service
- Port Call service: https://help.veson.com/oceanbolt/port-call-service
- Veson End User Terms of Use (last modified 2026-06-23): https://veson.com/terms/

### API versioning note

The current landing page identifies the documented OpenAPI service as version 3.0.0 with base URL \`https://api.oceanbolt.com/v3\`. The current API documentation also includes selected \`/v4\` routes (for example some LiveState, Vessel and Trade Flow methods). This is not necessarily a conflict: individual service paths may have moved to v4 while other services remain at v3. Use each endpoint's current documented path; do not assume all resources use one API path version.

## 3. Authentication and account access

- API authentication uses an **OAuth-style bearer token** in the HTTP \`Authorization: Bearer <TOKEN>\` header.
- Tokens can be generated from an Oceanbolt Data Platform account/profile.
- However, Veson's Getting Started with our API page explicitly says that REST API and SDK access are only available to clients who subscribe to an **API plan**.
- Veson advertises a free trial/demo for the product, but the public site does not establish that a free trial automatically includes an API token or every API module.
- The official Python SDK is available to API clients and also requires an API authentication token.

Therefore, creating an ordinary website account is not evidence that the API can be used for free. An API plan or provider-approved trial with API entitlement is required.

No account was created, no token was requested, and no trial/demo was initiated in this research pass.

## 4. API style, formats and SDK

- **Transport:** HTTPS REST.
- **Request format:** most documented query methods use POST with an \`application/json\` body.
- **Response format:** JSON by default.
- **Alternative output formats:** endpoint-dependent; documentation for many data methods supports CSV and XLSX in addition to JSON.
- **Pagination:** several list endpoints support \`nextToken\` and \`maxResults\`; the client can request subsequent result pages.
- **Python SDK:** wraps the REST API and returns results as pandas DataFrames. The SDK documentation currently labels version 0.7.0 as under development; features may change before 1.0.0.

Do not assume every endpoint supports CSV/XLSX. The specific endpoint schema must be checked. For a FastAPI/PostgreSQL collector, direct REST/JSON is the simplest integration path; the SDK may be useful for research notebooks and analysis, but it adds a pandas dependency and is explicitly still pre-1.0.

## 5. Main useful data and fields

### A. Congestion

The Congestion service can retrieve current/historical congested vessels and congestion time series. Filters include port ID, port UN/LOCODE, country, region, cargo operation, commodity, commodity group, laden/ballast status, last-load country/port and vessel segment.

Example response fields include:
- current vessel count and deadweight;
- current/top ports and top commodity groups;
- vessel IMO and name;
- current port ID/name and country;
- latitude/longitude, speed and course;
- waiting time in days and arrival time;
- vessel segment/sub-segment;
- laden status;
- previous load port/country;
- commodity and commodity group;
- volume and deadweight;
- daily time-series vessel count, deadweight, median waiting days and average waiting days.

This is a strong analytical fit for port-congestion risk, but confirm the metric definitions, currentness and historical series availability with a real product sample.

### B. Port Calls

The Port Calls service returns historical port visits for vessels/ports. Documented fields include:
- port and berth identifiers/names;
- port country and UN/LOCODE;
- anchorage identifier/name;
- vessel name and IMO;
- voyage and port-call IDs;
- arrival, berth, unberth and departure timestamps;
- days waiting, days at berth and total days in port;
- operation type;
- commodity and commodity group;
- volume and commodity value (where entitled/available);
- vessel segment/sub-segment.

The \`listportcalls\` endpoint is paginated, with a documented default page size of 50 and maximum of 2,000 port calls per query.

### C. Trade Flows / voyages

The Trade Flow service includes individual voyages and aggregated trade-flow series. The documented examples expose:
- voyage/flow IDs;
- vessel IMO/name and segment/sub-segment;
- commodity and commodity group;
- load/discharge ports, berths, UN/LOCODEs and countries;
- port arrival, berthing, unberthing and departure times;
- port waiting and berth durations;
- estimated volume, deadweight and commodity value;
- voyage duration, days steaming, distance and average speed;
- ballast origin information and voyage status.

The list-flows API is paginated. Trade-flow aggregation, histogram and time-series methods support grouping and selected time frequencies (daily, weekly, monthly, quarterly and yearly, depending on the method).

### D. Tonnage / vessel states / custom areas

Other documented endpoints provide:
- vessel counts or deadweight in a port/zone/region;
- number of vessels crossing configured zone boundaries;
- fleet speed, fleet status and growth time series;
- positions/states filtered by area or port;
- vessel-specific AIS summary;
- dark-period events (AIS transmission gap longer than six hours);
- custom polygon vessel counts;
- distance calculation and canal throughput.

These can be powerful, but they may be unnecessary for our minimum source set. Do not add them just because they exist: first prove that one of these metrics answers a project requirement not already served by a simpler source.

## 6. Critical interpretation: commodity and cargo volume are inferred

Oceanbolt's own Trade Flow Identification methodology says:
- commodity group and grade are inferred from a polygon layer that captures which commodities are imported/exported at the terminal level;
- volume is inferred using vessel capacity, tons-per-centimeter calculations from draught changes, and prior observations at terminal and vessel level.

This is a major caveat for SupplySentry2:
- the \`commodity\`, \`commodityGroup\` and \`volume\` fields are analytical estimates, not a bill of lading, customs declaration, container manifest, verified seller/buyer record or proof of exact cargo contents;
- commodity attribution may depend on the terminal and historical observation model;
- a commodity label can be wrong or too broad where multiple cargoes or mixed loads are possible;
- the exact commodity hierarchy and supported grades must be checked before concluding that a target battery material is represented;
- estimated cargo volume should retain provenance and uncertainty and should not be presented as confirmed shipment facts.

This source may provide useful commodity-level context that generic AIS trackers do not, but the inferred nature of these fields must be disclosed.

## 7. Geographic and vessel coverage

### Geographic coverage

The product and methodology pages describe global maritime data, world ports and global AIS coverage. However, a coverage map or global claim does not mean equal density and accuracy in every region. Verify the specific ports, berths, routes and commodities important to the project.

### Vessel / AIS coverage

Oceanbolt's AIS Methodology says it uses raw AIS from:
- satellite networks;
- terrestrial networks;
- vessel-mounted AIS receivers.

It says AIS messages are processed in a streaming fashion. It also claims coverage of approximately **98% of all IMO numbers on a daily basis**. This is a provider-reported daily IMO coverage claim. It does not mean 98% of all possible positions/messages are received, that every vessel is continuously tracked, or that all small vessels are included.

The provider says that the most commonly missing fraction is far offshore and that the latest observed position is retained until a new position arrives. This may leave a vessel with a stale last-known position, so consumers must inspect each record's timestamp rather than assuming every position is current.

## 8. Historical depth and freshness

- The API supports explicit \`startDate\`/\`endDate\` or date-range filters for several services and weekly/monthly/quarterly/yearly aggregation.
- The Python SDK documentation includes a worked example querying trade-flow timeseries from 1 January to 31 December 2020. This confirms that at least one documented example can query that period, but it is not a guarantee that every endpoint, commodity, or account has the same lookback.
- The API docs do not publish one universal oldest date or standard history-retention depth for all datasets.
- The AIS methodology says records are processed as each AIS message arrives (streaming, not batch). This is a processing model, not a precise end-to-end latency SLA.
- Port call and trade-flow products may be historical, but their update delay and revision policy need product-specific confirmation.

Therefore exact historical depth and update frequency must be treated as **endpoint-, dataset- and plan-dependent**, pending a sample and provider confirmation.

## 9. Usage limits, pagination and rate quotas

Documented controls include:
- \`nextToken\` for pagination;
- \`maxResults\` for records returned per call;
- maximum of 2,000 records/query for the documented \`/v3/portcalls/listportcalls\` endpoint (default 50);
- date, region, port, commodity, segment and vessel filters to limit scope.

The reviewed public API and SDK documentation does **not** publish a universal requests-per-minute limit, monthly API request allowance, or per-endpoint throughput quota. It would be unsafe to infer that the API has no rate limit. Treat all numerical request quotas and concurrency rules as **unknown / contract-dependent** until the API sales/support team confirms them.

## 10. Pricing and free access

- Veson's official API onboarding page says API access is available only to clients who subscribe to an API plan.
- Veson advertises a free trial for the Oceanbolt product, but the public page does not establish that the trial grants full REST API/SDK access or specify duration, request limit, modules or geographic coverage.
- No public price list or numeric free API allowance was found.
- The platform is sold as a commercial subscription/enterprise API; a quote is required.

The current Veson End User Terms say a trial/evaluation subscription is for internal business evaluation only and cannot be used for any commercial or external purpose unless Veson agrees otherwise in writing. This is important for the planned public-facing student project demonstration: do not assume trial data can be used in the app or public portfolio.

**Cost classification:** commercial / API plan required; exact price and free trial/API entitlements unknown. No free production API tier established.

## 11. Licensing, storage and public display

Veson's End User Terms (last modified 2026-06-23) cover access to Veson products, platform, data, APIs and integrations.

The default terms say:
- access and use are solely for the user's own internal business use, subject to separate written agreements;
- material may not be reproduced, distributed, modified, made into derivative works, publicly displayed, republished, downloaded, stored or transmitted except as expressly authorised by Veson or a separate written agreement;
- use of automated/manual robots or processes to access, search, monitor, copy, mine, extract or scrape material requires prior written consent;
- trial/evaluation access is internal-business evaluation only and cannot be used for external purposes unless otherwise agreed in writing.

This creates a significant issue for SupplySentry2. The project intends to automatically collect and store external data, analyse it, and may display results in a public frontend/demo. The general published terms do not grant those rights by default.

Before considering Oceanbolt, ask Veson for written confirmation of:
1. academic/student project use;
2. automated recurring API collection;
3. storage in the project's PostgreSQL database and retention duration;
4. public demo/dashboard use;
5. whether derived congestion/risk scores can be displayed without raw data;
6. whether AI/LLM processing of API data is permitted;
7. API call quotas and overage handling;
8. which products/modules and vessel segments are included in the quote/trial;
9. the commodity/grade catalogue and exact coverage for target materials.

Do not put Oceanbolt content into the public application until these rights are clear.

## 12. Complementarity and overlap with other researched sources

Potentially unique contributions:
- **Commodity-linked maritime estimates:** trade-flow and cargo-classification context that PortWatch does not provide at the same vessel/voyage/commodity detail.
- **Waiting and turnaround:** port-call waiting days, berth days and congestion time series.
- **Bulk trade route context:** load/discharge ports, estimated commodity and volume, and voyage duration.
- **Vessel/port operations:** vessel state, segment and port/berth history.

How it compares:
- **IMF PortWatch:** global daily port/chokepoint aggregate indicators and a historical baseline; Oceanbolt provides finer commodity/voyage/berth-level analytical estimates but is commercial.
- **VesselFinder:** vessel-level positions/port calls; Oceanbolt adds more bulk-trade, commodity and congestion analytics, but both overlap in vessel/port activity.
- **MarineTraffic/Kpler Maritime:** major overlap in AIS/port/congestion. Oceanbolt is a Veson product, not a separate independent AIS network source from those other vendors. We should not select Oceanbolt and MarineTraffic as two independent corroborating sources without verifying their upstream data independence.
- **Weather/disaster/security feeds:** identify potential causes or reported events; Oceanbolt could provide observed maritime activity/port waiting changes to help evaluate transport impact.

Important limitation: Oceanbolt does not provide road, rail or air operations, named purchase-order/consignment manifests, company-specific inventory, or proof of the exact cargo aboard each vessel.

## 13. Practical test status

**Completed in this research pass:**
- reviewed official OpenAPI specification / Veson Help Center API guide;
- checked bearer authentication and API-plan requirement;
- checked product page and API trial marketing;
- checked Oceanbolt's dry-bulk default and tanker/LNG/LPG platform selection;
- reviewed Congestion, Port Calls and Trade Flow endpoint schemas and representative output fields;
- checked list-port-call pagination (default 50, maximum 2,000);
- checked JSON / CSV / XLSX formats and Python SDK DataFrame behaviour;
- reviewed commodity/volume inference methodology;
- reviewed AIS collection sources and provider's circa-98%-of-IMO daily coverage claim;
- reviewed current Veson End User Terms (2026-06-23).

**Not completed:**
- no API account/token created;
- no trial or API plan requested;
- no authenticated live endpoint call or sample payload;
- no test of Indian port / route coverage or targeted battery-material commodity catalogue;
- no measured API latency, actual data freshness, history limit, QPS, monthly quota or billable unit;
- no confirmation of storage, public display, external research and automated AI-processing rights.

## 14. Provisional assessment

**Provisional fit: high analytical value for bulk maritime trade, but commercial and licensing constrained; not approved for integration.**

Why it is interesting:
- unusually rich port congestion and trade-flow API;
- commodity/commodity-group estimates, load/discharge port and berth information, waiting time and turnaround;
- historical and real-time data claims;
- multiple segments (dry bulk, tanker, LNG, LPG);
- structured JSON/CSV/XLSX and Python SDK;
- global AIS and commodity-market coverage claims.

Reasons to withhold selection:
- API plan is required; free trial API entitlement is not established;
- price and request quotas are not publicly published;
- automated collection, storage and public display rights are not granted by default;
- 170 commodity coverage is a provider claim and target-material availability must be verified;
- commodity and cargo volumes are inferred estimates, not confirmed shipment records;
- dry-bulk focus means it may not cover containerised supply chains;
- significant overlap with other commercial AIS providers and with PortWatch at the aggregate activity level.

**Stage B disposition:** retain as a high-value maritime/bulk-commodity benchmark, especially if target materials move as dry bulk. Mark \`COMMERCIAL_AND_LICENSING_BLOCKER_PENDING_VESON_WRITTEN_QUOTE\`. Only reconsider after Veson confirms an affordable academic API package, precise target commodity availability, automated ingestion, database retention and external demo/derived-data rights. Do not treat this as an independent corroborating AIS network to Kpler/MarineTraffic without provenance confirmation.
