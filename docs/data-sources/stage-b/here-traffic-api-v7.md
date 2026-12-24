# Stage B source assessment — HERE Traffic API v7

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; endpoint response testing, service-specific quota confirmation and licence review remain pending.  
**Source role:** Road transport — real-time traffic flow, incidents, road closures and temporary vehicle restrictions.

## 1. What this source provides

HERE Traffic API v7 exposes two complementary live road-data products:

1. **Traffic Flow:** how traffic is moving on covered road segments.
2. **Traffic Incidents:** discrete events affecting road sections, such as accidents, construction, congestion, road hazards, road closures, weather events and lane restrictions.

This makes it a potentially useful source for detecting both an event and its observed transport impact.

### Incident fields of particular value

The documented response includes:
- source-level update timestamp (`sourceUpdated`);
- incident ID (`id`) and stable original ID (`originalId`) for following an incident through updates;
- parent ID (`parentId`) for linking a secondary incident (for example congestion) to a related primary event (for example an accident);
- type and detailed Alert-C codes;
- criticality (`low`, `minor`, `major`, `critical`);
- `startTime`, `endTime` and `entryTime` in UTC;
- an explicit `roadClosed` boolean;
- location references and affected roadway shape/length, depending on requested `locationReferencing`;
- summary, description and type description;
- temporary vehicle and road restrictions.

The vehicle restriction model includes types such as bus, car, heavy goods vehicle, lorry, motorcycle, motor vehicle, taxi, train, abnormal-size loads and vehicles transporting hazardous goods. The specific restriction types include examples such as no-through traffic, residents-only traffic, vehicle/equipment requirements and fuel/plate restrictions. These fields make the feed particularly relevant to freight movement, although the exact restrictions returned in Indian samples must be tested.

### Traffic flow fields

The flow response model includes roadway geometry/location references and current-flow values such as speed, free-flow speed, jam factor, confidence, traversability and sub-segments. This can help distinguish an actual closure from a road that remains open but is heavily congested. HERE's documentation specifically advises using the Incidents service when closure detail is important rather than relying only on the flow jam-factor signal.

## 2. Official access and endpoint

- Product introduction: https://docs.here.com/traffic-api/docs/introduction-to-here-traffic-api-v7
- Incident concepts and response model: https://docs.here.com/traffic-api/docs/incidents-here-traffic-api-v7-concepts
- Incident API reference: https://docs.here.com/traffic-api/reference/traffic-api-v7-getincidents
- Flow concepts: https://docs.here.com/traffic-api/docs/flow
- Coverage table: https://docs.here.com/traffic-api/docs/traffic-here-traffic-api-v7-coverage-information
- Get started: https://docs.here.com/traffic-api/docs/send-request-readme
- API key authentication: https://docs.here.com/identity-and-access-management/docs/plat-using-apikeys
- Pricing: https://www.here.com/get-started/pricing
- Limits and quotas: https://docs.here.com/policies/docs/limits-and-quotas
- Service availability/SLA: https://docs.here.com/policies/docs/service-availability
- Legal terms index: https://www.here.com/en-us/terms

Incident endpoint:

`GET https://data.traffic.hereapi.com/v7/incidents`

Flow endpoint:

`GET https://data.traffic.hereapi.com/v7/flow`

Both use required geospatial and location-reference parameters. The documented API supports GET parameters and POST JSON request bodies.

## 3. Authentication and access

- A HERE Platform account and registered app are required to create an API key.
- The official instructions allow API-key authentication (the key is passed as `apiKey`) or OAuth bearer-token authentication.
- The platform allows a maximum of two API keys per application.
- The official onboarding page says a new user can get started for free on the HERE platform. This establishes free account onboarding, **not** a verified free quota for this particular Traffic API.
- No credentials were created or used during this documentation assessment.

## 4. Formats and query structure

- **Transport:** HTTPS REST.
- **Response format:** JSON.
- **Request form:** GET with URL query parameters or POST with a JSON body.
- **Incident response:** a response object with `sourceUpdated` and a `results` array. Each incident has `location` and `incidentDetails` elements.
- **Flow response:** JSON with `sourceUpdated`, roadway location/shape and `currentFlow` values.
- **Location references:** `shape`, `olr` (OpenLR), `tmc`, or combinations supported by the endpoint. Only request encodings the project can interpret.
- **Geospatial query forms:** circle, bounding box, corridor (Flexible Polyline) or a list of topology-segment references.
- **Documented query constraints:** a corridor can contain up to 300 points; a segment-reference request can contain up to 100 segment references.

The JSON endpoint is preferable for structured observation collection. It is not necessary to consume map-rendering tiles if the goal is to build a database of incident and flow observations.

## 5. Geographic coverage

The official Traffic API v7 coverage page reports more than 70 countries globally and lists coverage by region/market, separately for Flow and Incidents.

India is explicitly divided into:
- India Central — Flow and Incidents;
- India North — Flow and Incidents;
- India South — Flow and Incidents.

The table marks the three Indian flow regions as supporting Deep Coverage 2.0. Other listed markets include Singapore, Malaysia (Kuala Lumpur and Johor Bahru), Thailand, Vietnam, Japan, the UK, Germany, France, the United States and Australia, among many others.

Important limitation: regional market coverage does not prove uniform availability on every local, rural or lower-class road. The corridor/sample tests must check the roads that matter to the project. The published coverage table is more precise than a generic claim of worldwide coverage, but it still does not provide a percentage of road-network coverage.

## 6. Timeliness and historical depth

- HERE documents Flow updates approximately **every 1 minute**.
- HERE documents Incidents updates approximately **every 2 minutes**.
- Incident responses expose `sourceUpdated`, enabling a collector to record the provider's data-update time separately from retrieval time.
- The API supports filters such as `earliestStartTime` and `latestEndTime`, but the reviewed documentation does not establish a long-term historical archive or a retention depth for expired incidents.

Therefore, this should be treated as a real-time/current-conditions source until a separate historical product or archive is assessed. The existence of time filters is not evidence of months/years of retained history.

## 7. Pricing, quotas and rate limits

HERE now describes the standard entry tier as the **Base Plan**, with a pay-as-you-grow model and limited free monthly service transaction thresholds. The Limited Plan was retired for new customers in 2025 and should not be used as the assumed current plan.

What could be verified:
- a free-to-start HERE account/Base Plan exists;
- the Base Plan has service-specific free monthly thresholds and then pay-as-you-grow pricing;
- usage and billing are monitored in the HERE Platform account;
- usage units can differ by service, and one request does not necessarily equal one billable transaction;
- when quotas are exceeded, APIs commonly return HTTP 429 or 503; temporary throttling may also occur during unusual traffic surges.

What could **not** be verified from the accessible public documentation:
- the exact included free monthly transaction allowance for Traffic API v7 Incidents;
- the exact included free monthly allowance for Traffic API v7 Flow;
- the precise price per 1,000 transactions for these two products in the user's account/region;
- a numerical universal QPS/RPS limit for these specific endpoints.

Do not reuse the old Limited Plan limits as current limits. The pricing page is dynamically presented and directs users to account-level pricing/usage; the static public page does not expose a reliable Traffic v7 allowance figure. Before selecting HERE as a core source, its account pricing panel or HERE support must confirm the applicable traffic product, transaction definition, free threshold, overage price and throttle.

## 8. Service reliability

HERE's published Service Level Agreement page lists 99.9% monthly availability for HERE Real-Time Traffic services, including Traffic API v7. Treat this as the provider's published service-availability target under its applicable SLA, not a guarantee that every response will contain complete data or that every customer tier has identical contractual remedies.

## 9. Data quality and interpretation risks

Potential strengths:
- separate flow and incident products;
- explicit road-closure boolean;
- temporary restrictions that can identify heavy-goods and hazardous-goods vehicle restrictions;
- stable `originalId` across incident updates, plus `parentId` relationships;
- UTC timestamps and a source-update timestamp;
- structured JSON and machine-readable geometry/location references.

Risks to test:
- actual incident density and completeness for Indian highways and target corridors;
- whether the response includes all desired restriction fields in India;
- null/missing `startTime`, `endTime`, descriptions, codes or location references;
- stability of `originalId` and update chains in successive samples;
- consistency of `roadClosed` and junction-traversability fields;
- how incident records disappear or expire;
- how flow confidence, jam factor and traversability behave in low-traffic/rural conditions;
- response size and usage billing for each geographic query;
- whether current location references can be matched to the road-network dataset selected by the project.

A high criticality value should be treated as HERE's classification, not a complete estimate of supply-chain impact. A road closure near a supplier or logistics corridor matters more than one far away from any relevant route.

## 10. Licensing, retention and redistribution

The HERE legal page identifies a separate **HERE Platform Terms** section for access to and use of platform products and services, alongside Acceptable Use Policy and service-specific terms. The ordinary HERE WeGo/end-user terms are not the correct legal basis for this API assessment.

The reviewed material does not conclusively establish whether this project may retain raw Traffic API payloads indefinitely, republish incident records, or expose HERE-derived data through a public dashboard/API. These permissions must be checked in the current HERE Platform Terms and applicable product/service terms for the account and use case before persistent collection or redistribution. Free account onboarding does not mean unrestricted data reuse.

## 11. Complementarity within SupplySentry2

HERE could contribute:
- road incident and closure observations;
- congestion and speed context from flow data;
- HGV/lorry/hazardous-goods restrictions;
- UTC timing and geospatial references.

These can complement:
- weather feeds (environmental cause or hazard conditions);
- disaster feeds (flood/fire/earthquake context);
- road network data (matching incident geometry to corridors);
- supplier/warehouse/port/airport references (estimating whether an incident is relevant to a logistics path).

The API does not provide shipment manifests, company-specific truck tracking, supplier inventory, or rail/air operations.

## 12. Practical test status and next test

**Completed:** reviewed official API references, response models, coverage, update cadence, account/API-key setup, quota policy, pricing entry-plan description and the published service-availability page.

**Not completed:** no authenticated request was run; no API key was created; response completeness, latency, Indian corridor density, billing calculations and data reuse terms have not been tested.

A later local test should:
1. request Incidents for a small Indian road corridor with `locationReferencing=shape`;
2. request Flow for the same corridor;
3. record HTTP status, request ID/correlation ID, `sourceUpdated`, result count and response size;
4. inspect `roadClosed`, vehicle restrictions, IDs, timestamps and geometry;
5. repeat after a modest interval to understand incident update behaviour;
6. inspect the account's recorded transaction usage after the test.

Keep the API key in a local environment variable. Do not paste it into chat or commit it. Do not run aggressive polling during feasibility research.

## 13. Provisional assessment

**Provisional fit: strong road-disruption candidate; not approved for integration.**

Why it deserves priority:
- explicit India Central/North/South coverage for both Flow and Incidents;
- documented minute-level flow and two-minute incident update cadence;
- useful fields for freight relevance, especially `roadClosed` and heavy-goods/hazardous-goods restrictions;
- source update times and stable incident original IDs;
- structured JSON and multiple geographic query options.

Reasons to withhold final selection:
- exact traffic-specific free quota and overage cost are not verified;
- endpoint rate limits are account/product dependent or not publicly specified;
- data retention and redistribution permissions remain unresolved;
- Indian corridor completeness and actual response quality need local testing;
- it substantially overlaps TomTom's road incidents/flow role, so keeping both would need to be justified by measured coverage or quality differences.

**Stage B disposition:** keep as a high-priority road-source candidate and compare directly with TomTom. Do not select both merely because both are available.
