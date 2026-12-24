# Stage B source assessment — VesselFinder AIS API

**Research date:** 2026-12-24  
**Project branch:** \`phase-2/source-feasibility\`  
**Stage:** B — detailed source feasibility  
**Assessment status:** \`DOCUMENTATION_VERIFIED\`; no authenticated API call or sample trial has been run.  
**Source role:** Maritime transport — vessel positions, voyage details, port calls, expected arrivals and vessel particulars.

## 1. What the source provides

VesselFinder's AIS API provides four data families:
- **AIS:** latest vessel identity and position/status data.
- **Voyage:** last port of call, country and departure time.
- **Master:** vessel particulars and capacity information.
- **PortCall:** port arrival/departure events.

It has two access models:
- **Credit-based (pay per returned record):** Vessels, PortCalls, ExpectedArrivals, MasterData and Distance.
- **Subscription-based (flat fee):** VesselsList for a predefined vessel list, and LiveData for a predefined geographic area.

This is more detailed than IMF PortWatch's aggregated daily port indicators. VesselFinder can answer questions such as where an identified vessel is, what destination/ETA it broadcasts, or when it called a port. PortWatch instead provides aggregated daily port activity and estimated trade. Their outputs are complementary, but cost and reuse rights need scrutiny.

## 2. Official documentation and access

- API overview: https://api.vesselfinder.com/docs/
- Implementation and error handling: https://api.vesselfinder.com/docs/implementation.html
- Vessels method: https://api.vesselfinder.com/docs/vessels.html
- PortCalls method: https://api.vesselfinder.com/docs/portcalls.html
- ExpectedArrivals method: https://api.vesselfinder.com/docs/expectedarrivals.html
- Vessel Positions API product/pricing: https://www.vesselfinder.com/vessel-positions-api
- Port Calls API product/pricing: https://www.vesselfinder.com/port-calls-api
- Official FAQ: https://api.vesselfinder.com/docs/faq.html
- Terms of Use (last updated 2026-01-15): https://www.vesselfinder.com/terms

API methods use HTTPS with a method-specific URL, for example:

\`https://api.vesselfinder.com/vessels?userkey=YOUR_API_KEY&imo=...\`

The credential parameter is \`userkey\`. The official docs include Python's \`requests\` example and show query parameters passed through the client.

**Security note:** because the documented API key is passed in the query string, do not print complete request URLs, write them to logs, commit them, or share them in screenshots. Store the key in an environment variable and redact it in diagnostics.

## 3. Formats and response structure

- **Transport:** HTTPS REST.
- **Default response:** JSON.
- **Alternative:** XML.
- **Documentation:** OpenAPI 3.1 specification is published.
- **Error handling:** an API error may still be returned with HTTP 200 and a JSON/XML body containing an \`error\` field. The response can also contain an \`X-API-ERROR\` header. Add \`errormode=409\` to receive HTTP 409 for errors. Checking only HTTP status is insufficient.

### Important AIS fields

Documented examples include:
- MMSI and IMO identifiers;
- vessel name and callsign;
- timestamp;
- latitude/longitude;
- course, speed and heading;
- navigational status;
- vessel type and dimensions;
- current draught;
- destination and destination UN/LOCODE;
- AIS-reported ETA and interpreted ETA;
- data-source marker, zone and ECA flag.

### Voyage fields
- last port name and country;
- last port UN/LOCODE;
- departure timestamp.

### Master-data fields
- name, IMO, flag, ship type;
- year built and builder;
- owner, manager and classification society;
- length, beam and maximum draught;
- gross tonnage, net tonnage and deadweight;
- TEU capacity and crude/gas capacity.

### Port-call fields
- port name and country;
- UN/LOCODE;
- event type (arrival/departure);
- event timestamp;
- vessel identifiers (MMSI/IMO) in the documented example.

## 4. API methods and credit costs

Credits are charged per returned record, not per HTTP request. Published costs:

| Method / returned dataset | Credits |
|---|---:|
| Vessels: AIS | 1 per returned vessel |
| Vessels: Voyage extra data | 1 per returned vessel |
| Vessels: Master extra data | 2 per returned vessel |
| PortCalls: PortCall event | 2 per returned event |
| PortCalls: AIS extra data | 1 per returned event |
| PortCalls: Voyage extra data | 1 per returned arrival (where available) |
| ExpectedArrivals: AIS | 5 per returned vessel |
| ExpectedArrivals: Voyage extra data | 1 per returned vessel |
| ExpectedArrivals: Master extra data | 2 per returned vessel |
| MasterData | 3 per returned vessel |
| Distance | 1 per successful response |

Adding extra datasets increases the credit cost of a response.

### Published credit package prices

The current Vessel Positions and Port Calls product pages display:
- 5,000 credits: €175;
- 10,000 credits: €330;
- 20,000 credits: €625;
- 50,000 credits: €1,470.

Prices exclude VAT. Credits are valid for 12 months. The Vessel Positions page gives an example: polling 10 vessels every six hours produces 1,200 AIS records/credits per 30-day month. A request returning no records costs nothing.

The product pages advise contacting VesselFinder for samples or a trial. There is no published recurring free API quota. A free trial can be requested through the provider; it is not an automatically available self-service allowance.

The subscription-based VesselsList and LiveData methods have fixed fees, but public documentation does not give a flat price. Fees and polling frequency depend on the subscription agreement.

## 5. Rate limits and usage controls

- For credit-based methods, the official FAQ says requests can be made as often as needed; credits are charged only for data returned.
- The Port Calls product page says there is no rate limit for that credit-based method and the credit balance is the constraint.
- Subscription methods VesselsList and LiveData are different: request frequency is set by the subscription. Too-frequent calls can return an API error.
- The Terms additionally state that plan-specific limits may apply to calls, throughput, concurrency, endpoints, fields, geographic scope and retention; the provider may throttle or suspend access.

Do **not** interpret "no rate limit" as unrestricted high-frequency use across every method and plan. For credit-based usage, there is a cost meter. For subscriptions, the actual allowed interval is contractual.

The implementation docs expose metering headers:
- \`X-API-EXPIRATION-DATE\`;
- \`X-API-BALANCE-OLD\`;
- \`X-API-CREDIT-COST\`;
- \`X-API-BALANCE-NEW\`.

The application must check the response body for an \`error\` field as well as those headers.

## 6. Geographic coverage and freshness

### Coverage

The Vessel Positions API product page says positions come from the **VesselFinder terrestrial AIS network**, covering coastal waters, ports and principal shipping lanes.

This is an important limitation:
- the public product page does not establish uniform global coverage for every ocean or remote sea lane;
- terrestrial AIS reception depends on receiver/network coverage, geography and reception conditions;
- the provider has a coverage map, but a country-by-country guarantee for our desired routes was not established here;
- the Terms explicitly warn that coverage varies by geography and reception conditions.

Do not describe this API as guaranteed global or satellite-complete AIS based only on the existence of a global-looking map. The paid Terms mention satellite coverage as a premium feature that may be restricted by plan, but the exact satellite coverage and price for the API must be confirmed separately.

### Freshness

The official FAQ says position data is refreshed every few seconds, but every vessel does not necessarily transmit a fresh position in each cycle; frequency depends on vessel movement and AIS transmission behaviour.

This is the provider's network refresh description, not a guarantee that every vessel's timestamp is only a few seconds old. Check each record's timestamp.

### Historical depth

- PortCalls supports an \`interval\` filter or explicit UTC \`fromdate\`/\`todate\`, plus a \`last_id\` incremental-event filter.
- The public page gives examples querying the previous three months and six months.
- The documentation reviewed does not give a universal oldest available date or standard history depth included with every API plan.
- Terms state that historical ranges can be plan-dependent and may be restricted after plan expiry.

Therefore historical PortCalls are supported by the method, but available depth for a particular plan remains unknown. Historical AIS position tracks are not established as part of the basic latest-position Vessels method; separate Historical AIS products/plans must be assessed if needed.

## 7. Reliability and data-quality cautions

The current Terms of Use (last updated 2026-01-15) explicitly state AIS data may be delayed, incomplete, inaccurate, spoofed or unavailable, and coverage varies. The service is informational and is not intended for navigation, safety-of-life, emergency response or compliance decisions.

For SupplySentry2, data-quality checks should include:
- whether IMO/MMSI are missing, zero, invalid or inconsistent;
- whether coordinates and timestamps are plausible;
- whether AIS destination and ETA are stale, malformed or vessel-entered text;
- whether vessel type and capacity are complete;
- how often records are older than the expected update interval;
- whether port-call records for the same vessel/port/event are duplicates or corrections;
- whether anchorage events should be included, excluded or classified separately;
- whether reported arrival/departure represents a port/anchorage event rather than berth activity;
- how many vessels in Indian and international target regions are visible through terrestrial reception.

AIS should be treated as an observation with uncertainty, not ground truth. A port closure, shipment delay and cargo identity cannot be inferred from vessel position alone.

## 8. Licensing, retention and external display — major constraint

The public Terms of Use updated 2026-01-15 are restrictive and directly relevant:

- Free web access permits limited internal excerpts and expressly prohibits systematic collection, archiving or building datasets.
- API/data-feed content is limited to the permitted purpose and the specific plan/order.
- Unless expressly authorised in writing, the user may not resell, redistribute, publish, sublicense or make API content available through a product, platform, portal, marketplace or service-bureau arrangement.
- Mirroring/caching beyond agreed retention or building a substitute dataset for ongoing use outside the plan is prohibited.
- External display in a website/app is permitted only if the plan/order allows it and its attribution rules are followed.
- Derived outputs may be generated for internal use, but public derived outputs must not disclose underlying AIS data unless the plan explicitly permits it.
- API terms say there is no SLA unless an order expressly includes one.

This is not minor paperwork. SupplySentry2 has a frontend/dashboard and may be demonstrated or hosted publicly. A standard API key or credit purchase must **not** be assumed to permit display of vessel names/positions/port calls or storage and republication of raw AIS data. The plan/order must expressly permit the intended student research, persistent storage, retention duration, public demo, derived outputs and attribution.

## 9. Complementarity with other SupplySentry2 sources

Potential contribution:
- vessel-level position, speed, course and destination;
- vessel type/capacity context;
- last-port and port-call events;
- expected port arrivals.

How it complements PortWatch:
- VesselFinder can describe specific vessels and individual port events.
- PortWatch can provide aggregated daily port and chokepoint activity with historical baselines.
- A port slowdown or hazard warning can be compared with changes in individual vessel arrivals and movement.

However, both are maritime/AIS-derived. If the system only needs to detect unusually low port activity, PortWatch may be enough. If individual vessel identification and movement are genuinely essential, a vessel-level AIS feed adds unique value.

It does not provide road, rail or air operations, named cargo manifests, supplier inventory, or proof that a vessel carries the material selected by the user. Destination and vessel type do not identify cargo contents.

## 10. Practical test status

**Completed in this research pass:**
- reviewed official API overview, Vessels, PortCalls, ExpectedArrivals and implementation documentation;
- checked credit models, per-record charges, published package prices and free-trial request process;
- checked official FAQ for refresh behaviour and request-frequency differences;
- checked product pages for terrestrial coverage and credit examples;
- reviewed Terms of Use for permitted purpose, API restrictions, retention, external display and reliability caveats.

**Not completed:**
- no API key requested or created;
- no free trial requested;
- no authenticated live request;
- no response payload or cost-header test;
- no verification of Indian coastal/port/sea-lane receiver density;
- no confirmation of historical depth for a particular plan;
- no written confirmation that student project storage and public dashboard display are permitted.

No paid subscription or trial has been initiated.

## 11. Provisional assessment

**Provisional fit: technically capable but commercially/licensing constrained; not approved for integration.**

Reasons it is technically attractive:
- structured JSON/XML and OpenAPI 3.1 documentation;
- vessel positions, port calls, expected arrivals and vessel particulars;
- per-record metering with published prices and a no-charge empty response;
- Python \`requests\` example in official documentation;
- AIS refresh can be frequent, depending on vessel reporting behaviour.

Reasons it may not earn a place in the final source set:
- no self-service free API allowance; free trial requires contacting the provider;
- 5,000 credits cost €175 excluding VAT, with credits charged per returned record;
- terrestrial network coverage is not guaranteed uniformly across global routes;
- exact historical depth and subscription frequency depend on plan;
- terms restrict archiving, caching and public display unless explicitly agreed;
- no SLA by default;
- it overlaps with other AIS products, so a clear need for vessel-specific tracking must be demonstrated.

**Stage B disposition:** retain as a maritime commercial benchmark and possible trial candidate, but mark \`LICENSING_BLOCKER_PENDING_WRITTEN_PERMISSION\`. Do not select for SupplySentry2's public-facing or persistent collection workflow unless the provider confirms the necessary rights and a viable academic price in writing.
