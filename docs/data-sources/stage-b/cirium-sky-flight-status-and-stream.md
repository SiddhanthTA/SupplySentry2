# Stage B source assessment — Cirium Sky Flight Status APIs and Sky Stream

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; current plan entitlements, credentials, prices and live sample remain unverified.  
**Source role:** Aviation operations — flight status, delays, cancellations/diversions, aircraft identity and position.

## 1. What the products provide

Cirium's flight data products include request/response status APIs and a separate push-based streaming service.

### Flight Status APIs

Current flight status information can include:
- scheduled, estimated and actual departure/arrival times;
- gate and runway event times;
- calculated delay information;
- current flight status (scheduled, active, landed/arrived, cancelled, redirected, diverted or unknown);
- aircraft equipment/type;
- terminal, gate and baggage-claim information;
- irregular-operation events, where the source reports them (cancellation, diversion, continuation, return-to-gate, return-from-airborne, replacement and reinstatement);
- status update/delta history where the endpoint supports `includeDeltas`.

The API supports queries by flight, airport and route. The current-status window is described as beginning approximately three days before scheduled departure and extending to about seven days after arrival.

### Historical Flight Status API

The historical product contains scheduled, estimated and actual event times, equipment, delay calculations, terminal, gate and baggage carousel. It can answer whether a flight was delayed, cancelled or diverted and what aircraft/equipment operated. The documented history begins on **7 February 2006** and runs to the present.

Historical query options include flight, airport and route/date. The historical API is available only under a contract plan in its product documentation.

### Cirium Sky Stream

Sky Stream is a separate live push feed that fuses flight status, aircraft identifying information and positions:
- departure/arrival aerodromes and gate/runway times;
- position (latitude/longitude), altitude, speed and heading;
- aircraft type, registration, address and Cirium fleet ID;
- carrier, flight number and callsign.

It uses AMQP 0.9 and delivers GeoJSON messages. It is more like a continuous feed than an on-demand REST lookup.

## 2. Official documentation and product URLs

- Current Cirium Sky API / Developer Studio: https://developer.studios.cirium.io/
- Cirium Sky API subscriptions: https://developer.cirium.com/apis/cirium-sky-api/subscriptions
- Cirium API overview: https://developer.cirium.com/apis/overview
- Flight status data model and status definitions: https://developer.studios.cirium.io/apis/data/Cirium-flight-status
- Historical Flight Status API: https://developer.cirium.com/apis/cirium-sky-api/historical-flight-status
- Cirium Sky Stream get started: https://developer.studios.cirium.io/apis/cirium-sky-stream/get-started
- Cirium Sky Stream positional schema: https://developer.studios.cirium.io/apis/cirium-sky-stream/positional
- Flight Status Feed API: https://developer.cirium.com/apis/cirium-sky-api/flight-status-feed
- Product data overview: https://developer.cirium.com/apis/data/overview

The current REST base shown by the new Sky API documentation is `https://api.sky.cirium.com/v1`. Flight Status endpoints are REST request/response APIs; Sky Stream is a different product and protocol.

## 3. Authentication and access

- Current Sky APIs require authorization; the API reference documents an `Authorization` header.
- Current Sky Stream requires an approved account/subscription. After setup, credentials are requested from the account's Credential Management area and then used to connect to the AMQP broker.
- Cirium advertises a general **14-day free Sky API trial with limited queries**.
- General subscription choices include a monthly billed pay-as-you-go plan for a selected set of APIs and contract plans for high-volume/all-API access.
- The public subscription page does not reliably expose the per-product entitlement/price table in readable text. The exact plan that enables Flight Status by Flight, airport/route status, historical status and Stream must be confirmed in the trial/account quote.
- Do not treat old FlightStats/Laminar developer-plan restrictions as the definitive current Cirium Sky entitlement matrix.

No Cirium account, trial or credentials were created for this assessment.

## 4. Formats and protocols

| Product | Protocol | Format |
|---|---|---|
| Current Flight Status APIs | HTTPS REST | JSON or XML, depending on endpoint |
| Historical Flight Status APIs | HTTPS REST | JSON or XML |
| Flight Status Feed | REST-style feed/payload retrieval | JSON/XML documented in the legacy-compatible API family; exact current product entitlement to confirm |
| Cirium Sky Stream | AMQP 0.9 push | GeoJSON messages |

The Sky Stream positional message schema documents a GeoJSON Feature with a Point geometry and properties for:
- flight ID and callsign;
- carrier IATA/ICAO;
- flight number;
- squawk;
- aircraft type, registration, transponder address and fleet ID;
- departure/arrival airport identifiers;
- scheduled, estimated and actual gate/runway times;
- diverted aerodrome where known;
- position timestamp, altitude, flight level, heading, track, ADS-B source, ground speed, vertical rate and on-ground flag.

The REST historical endpoint documentation accepts JSON or XML. The full current OpenAPI specification should be downloaded from the authenticated developer portal before implementing the client.

## 5. Geographic coverage

Cirium's data overview states that it tracks more than 35 million flights per year and covers over **97% of global commercial flights**. It says flight status information comes from hundreds/thousands of data sources including airlines, airports, government agencies and third-party providers.

This is a vendor-reported coverage statistic and should not be treated as independently validated. It is explicitly about commercial scheduled flight coverage, not necessarily all private, military, charter or cargo flights. The global claim does not guarantee equal data quality for every airline/airport/route, including Indian cargo services.

## 6. Update frequency and historical depth

- Current flight-status records are created roughly three days before scheduled departure in the typical workflow and updated as new reports arrive until the flight is complete.
- Flight data update availability depends on source feeds and airline reporting; not every flight receives every field.
- Sky Stream makes messages available as soon as they are surfaced from Cirium's publication systems; a precise end-to-end latency guarantee was not found in the reviewed public page.
- The Flight Status Feed documentation says the complete data set is updated approximately every six seconds on average. It is a separate feed product and its rate-limit guidance must not be applied to ordinary REST Flight Status APIs.
- Historical Flight Status data runs from 7 February 2006 to present, but is contract-only.
- Current API window: about 3 days before departure to 7 days after arrival.

## 7. Usage limits and pricing

Current public subscription information:
- a 14-day free trial is offered for Cirium Sky APIs, with limited queries;
- a pay-as-you-go plan is billed monthly and includes unlimited queries to a selected set of APIs;
- contract plans cover all APIs (subject to contract) and are intended for high-volume use.

What remains unconfirmed for this exact project:
- trial query cap for each Flight Status API;
- which query endpoints/stream are enabled in the trial;
- per-query or monthly price of each flight-status endpoint;
- maximum QPS for each REST endpoint;
- AMQP stream throughput/message allowance;
- price and minimum term for Stream;
- exact cost of historical flight status (contract-only).

A separate Flight Status Feed page states a safeguard limit of 3,000 requests per minute per account and describes updates to its feed dataset about every six seconds on average. This figure belongs to that specific Feed API and must **not** be assumed as the limit for other Flight Status REST endpoints or Sky Stream.

No current price or specific quota was established for the Sky Flight Status APIs in this research pass. Request a quote and endpoint-specific rate card before any paid use.

## 8. Licensing and data rights

The current public reference does not provide a complete, accessible licence schedule for academic storage, raw display, public dashboard access or redistribution. Cirium's account/subscription terms and product-specific agreement govern use.

A free evaluation is for trial/testing and does not automatically grant indefinite persistent storage or a public redistribution right. Confirm in writing:
- whether university team use is allowed;
- whether raw flight-status records can be persisted in PostgreSQL;
- what flight identifiers, schedule and position attributes may be displayed publicly;
- whether derived risk scores/alerts can be shown in an academic demo;
- retention after the trial/subscription ends;
- whether cargo/airline/route data have separate licensing restrictions.

## 9. Data quality and interpretation risks

Strengths:
- combines airline/airport/government/third-party inputs rather than a single ADS-B receiver network;
- explicit cancellation, diversion and irregular-operation events;
- schedule, estimated and actual gate/runway times;
- optional status deltas for reconstructing changes;
- historical flight status from 2006 under contract;
- global commercial-flight coverage claim;
- Stream fuses flight status with aircraft identity and position.

Risks:
- provider itself warns that source feeds may conflict, be incomplete or incorrect;
- field availability depends on airline/source quality and may vary between flights;
- status code `C` means one or more sources reported cancellation; it is not a guarantee every airline feed agrees;
- status `R` (redirected) is a plan change, not proof the aircraft has diverted or departed;
- `U` unknown is a genuine unresolved final state, not the same as cancelled;
- gate/runway time estimates may be less reliable than actuals; actual values can be absent;
- current-status endpoint window is relatively short;
- historical and streaming capabilities are commercially gated.

## 10. Complementarity within SupplySentry2

Potential contribution:
- flight delay/cancellation/diversion and actual timing;
- aircraft identity and position (especially in Sky Stream);
- airport/route-level status;
- historical disruption outcomes for evaluation.

It can complement:
- AviationWeather.gov (weather hazard cause/context);
- NOTAM source (runway/airspace/facility restrictions);
- airport reference data (geographic matching);
- disaster data (external hazard correlation).

Cirium could potentially combine several aviation data roles in one contract, but that does not guarantee the minimum-cost choice for this project. FlightAware already covers a similar flight-status/position role, and OpenSky provides a different receiver-derived surveillance signal. We should not integrate multiple flight data providers without a demonstrated need.

None of these Cirium products is a cargo manifest: a cancelled or delayed commercial flight does not identify which shipment, material or supplier has been affected.

## 11. Practical testing status and next steps

**Completed:** reviewed current Cirium data/status semantics, current-status time window, historical endpoint and start date, JSON/XML support, Sky Stream AMQP/GeoJSON and example schema, vendor coverage statement, subscription overview and the separate Flight Status Feed's update/rate limit.

**Not completed:** no trial was requested, account was not created, no credentials were received, no live REST request or AMQP consumer was run, and exact plan quotas/pricing/licence terms were not confirmed.

If considering a trial:
1. ask Cirium for the exact Flight Status API endpoints included in the 14-day trial and whether the flight-status stream is trial-enabled;
2. request current price/quota/rate-limit schedule for only the required endpoint(s);
3. confirm academic data storage and public-demo permissions in writing;
4. make a single flight-by-ident/airport query and inspect JSON/XML;
5. compare one known Indian commercial flight with a separate data provider, including cancellation/diversion and delta updates;
6. evaluate Stream only if continuous push data is demonstrably needed; AMQP and high-volume feeds add operational complexity.

Do not subscribe to all products or activate paid historical/Stream services during initial feasibility testing without approval.

## 12. Provisional assessment

**Provisional fit: technically strong global commercial-flight status source, but commercially gated and potentially overlapping with FlightAware.**

Strengths:
- rich current flight status and irregular-operation information;
- explicit delay, cancellation, diversion and actual time data;
- global commercial-flight coverage claim (>97%);
- JSON/XML REST APIs plus GeoJSON AMQP stream;
- historical status to 7 February 2006 under contract.

Limitations:
- no transparent per-project pricing or numeric trial limits;
- trial is time-limited and query-limited;
- historical data and Stream need stronger contractual access;
- data quality varies with feed completeness and conflicts;
- no cargo/shipment identity;
- public academic storage/redistribution permissions unclear.

**Stage B disposition:** retain as a commercial benchmark alongside FlightAware, not as an additional source to integrate automatically. FlightAware's small free academic Personal allowance is easier to test economically; Cirium may offer richer integrated coverage but likely requires sales/contract negotiation. A later D-stage comparison should select one provider unless the other demonstrates a measurable coverage or data-quality advantage.
