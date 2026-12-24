# Stage B source assessment — FlightAware AeroAPI

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; account credentials and live response tests pending.  
**Source role:** Aviation operations — flight status, positions, tracks, airport delays, cancellations/alerts and historical flight records (tier-dependent).

## 1. What AeroAPI provides

FlightAware AeroAPI is an on-demand REST API for flight tracking/status data. FlightAware states that its coverage includes global flights and that the API has more than 60 endpoints.

Relevant capabilities documented in the product materials include:
- flight searches by identifier and other parameters;
- flight status information (scheduled, estimated and actual timing fields);
- current flight positions, including speed and altitude;
- flight track and filed route;
- airport information and airport delay information;
- operational alerts;
- historical flight data (not included in the Personal tier);
- predictive ETA/arrival insights through separately enabled Foresight features.

FlightAware's examples expose fields such as flight identifier, FlightAware flight ID and scheduled departure time. Exact response field lists depend on the endpoint and API version; the full endpoint schema must be read from the developer portal after sign-in or via the linked developer documentation.

AeroAPI is flight-level operational information, not a cargo manifest. It does not inherently say whether a flight carries a particular shipment, material or supplier's cargo. To infer supply-chain relevance, flight movements would need a reliable airport/operator/route/cargo relationship from another permitted source.

## 2. Official access and documentation

- AeroAPI product and tier comparison: https://www.flightaware.com/commercial/aeroapi/
- Developer portal documentation: https://www.flightaware.com/aeroapi/portal/documentation
- AeroAPI fee table: https://www.flightaware.com/commercial/aeroapi/
- Usage/pricing support: https://support.flightaware.com/hc/en-us/articles/33213921155351-Where-Can-I-Request-A-Quote-For-AeroAPI
- Firehose (separate streaming product): https://www.flightaware.com/commercial/firehose
- Firehose docs: https://www.flightaware.com/commercial/firehose/documentation

AeroAPI is HTTPS REST and returns JSON. The base URL is documented in the developer portal materials as `https://aeroapi.flightaware.com/aeroapi/`. API-key authentication is required; FlightAware examples use the `x-apikey` header.

No account or API key was created for this assessment. The full interactive developer portal requires login for some documentation and test functionality.

## 3. Authentication and access

- A FlightAware account is required.
- An API key is issued to the account and sent in the `x-apikey` header.
- API use is metered; the user is responsible for monitoring the accrued usage and any charges.
- A query may return one or more result pages. FlightAware defines a **result set as 15 records** for pricing and bills per result set returned.
- A `max_pages` parameter can constrain query result pages and therefore limit cost.

The personal tier offers a free registration path; this is not a completely unlimited free API.

## 4. Formats and endpoint structure

- **Transport:** HTTPS REST.
- **Primary structured response format:** JSON.
- **Authentication:** API key in `x-apikey` header.
- **Base path:** `https://aeroapi.flightaware.com/aeroapi/`.
- **Endpoint family:** flights, flight positions, tracks, routes, airports, airport delays, alerts and historical endpoints; more than 60 distinct endpoints are advertised.
- **Pagination:** query results are returned in result sets/pages, each comprising up to 15 records for billing purposes. Use `max_pages` to constrain billed result volume.

Examples of published query fee items:
- `GET /flights/search`: US$0.050 per result set;
- `GET /flights/{ident}`: US$0.005 per result set;
- `GET /flights/{id}/position`: US$0.010 per result set;
- `GET /flights/{id}/track`: US$0.012 per result set;
- `GET /airports/delays`: US$0.050 per result set.

These prices are displayed on FlightAware's current product pricing page and may change. They are not a complete fee list for every endpoint.

## 5. Geographic coverage

FlightAware says AeroAPI provides global flight data and that all flights it tracks globally are available through AeroAPI.

This is a broad provider claim, not proof of uniform global position coverage or identical data completeness for every airline, route, aircraft type or region. FlightAware's network combines many data sources; availability and accuracy can vary by location and aircraft.

For SupplySentry2, sample Indian international cargo routes and airports as well as other major logistics hubs before relying on the global claim.

## 6. Historical depth and update behaviour

- FlightAware says AeroAPI data stretches back to **2011**.
- The Personal tier does **not** include Historical Flight Data.
- Standard and Premium list Historical Flight Data as included.
- Current and live flight information is available through on-demand queries. Real-time alerts are a separate feature/tier inclusion.
- A query API's ability to retrieve live/current data does not mean it pushes continuous updates automatically; clients must call the endpoints as needed unless using an alerts product.

The exact historical depth per endpoint, available fields by date, archive completeness and update latency require endpoint-specific documentation and a sample account test.

## 7. Pricing, quotas and request limits

FlightAware publishes three AeroAPI tiers.

| Plan | Monthly minimum | Free allowance / usage | Result-set rate | History |
|---|---:|---|---|---|
| Personal | No minimum | Per-query fees, up to US$5 free/month (US$10/month for ADS-B feeders) | 10 result sets/minute | Not included |
| Standard | US$100/month | Per-query fees, subject to monthly minimum | 5 result sets/second | Included; 500,000 history result sets/month |
| Premium | US$1,000/month | Per-query fees, subject to monthly minimum | 100 result sets/second | Included; 500,000 history result sets/month |

Additional notes:
- Result sets are 15 records; per-query fees depend on endpoint and total result sets returned.
- Personal tier has no usage minimum, but once its free monthly value is exhausted, paid per-query charges can accrue.
- Standard and Premium have monthly minimum commitments in addition to per-query fees.
- The Personal plan does not include Alerts, Foresight, space-based ADS-B or historical data.
- The Standard plan includes Alerts and historical data; Foresight and space-based ADS-B may require separate enablement.
- Premium advertises a 99.5% uptime guarantee; Personal and Standard list no uptime guarantee.

The free allowance is US$5 in query-fee value, **not a fixed number of requests**. The number of calls that fit inside it depends on endpoint and result volume. A tightly scoped one-flight lookup costs much less than a broad flight search.

## 8. Licensing and data reuse

FlightAware's plan comparison specifies permitted use:
- **Personal:** storage/distribution of derivative works for personal or academic purposes only. Academic use is included; internal business use, B2C commercialization and B2B commercialization are not.
- **Standard:** derivative works for business and B2C; B2B commercialization is not included.
- **Premium:** derivative works for business, B2C and B2B.

This is materially relevant to SupplySentry2. The Personal plan may support a university academic project with derived outputs, but it does not grant unrestricted redistribution of raw FlightAware data. The public tier summary uses the term "derivative works"; confirm exact storage, field display, retention, academic group and public-dashboard permissions in the contractual terms for the account.

The plan page states no uptime guarantee in Personal or Standard; Premium lists 99.5%.

## 9. Separate FlightAware product: Firehose

FlightAware also sells Firehose, which should not be confused with AeroAPI:
- Firehose is a TCP-based SSL-secured streaming service.
- Data is delivered as UTF-8 JSON Lines messages.
- It supports real-time global positions, flight status and predictive data, plus Point-in-Time Recovery/replay.
- Data layers can include worldwide FLIFO (departure, arrival, cancellation, holding and go-around events), extended flight information, surface positions, weather/telemetry and predictive events.
- Coverage of surface positions varies; most major US airports have ASDE-X/ADS-B, while worldwide surface positions are ADS-B only.
- Pricing is a fixed monthly rate, set per customer based on geographic scope, operators and data layers. A limited historical-data trial is advertised; a full real-time trial requires sales contact.

Firehose's enterprise custom pricing is not suitable to assume as affordable for this project. This report's main source assessment is AeroAPI; Firehose is a separate, more complex and more expensive alternative.

## 10. Data quality and interpretation risks

Strengths:
- flight identifiers, schedules and actual/estimated event timings;
- positions, speeds, altitudes and tracks;
- airport delay information and alerts;
- historic data available on higher tiers;
- global flight tracking claim;
- explicit per-result-set fees and a small personal free allowance.

Risks:
- commercial usage-based pricing can grow unexpectedly when broad searches return many pages;
- the free Personal plan lacks historical endpoints and Alerts;
- data is not cargo manifests or consignment identity;
- route/aircraft tracking completeness is not uniform globally;
- raw data reuse/retention/public display is constrained by tier and terms;
- no uptime guarantee for Personal/Standard;
- endpoint-level update latency and data quality not tested.

## 11. Complementarity within SupplySentry2

AeroAPI can contribute actual flight movement and delay/arrival/departure status. It can complement:
- AviationWeather.gov METAR/TAF/SIGMET for the weather condition around an airport/route;
- NOTAM data for official aeronautical restrictions;
- airport reference data for location and identity matching;
- disaster/weather reports to help explain possible external risk factors.

This gives a coherent aviation information chain: atmospheric hazard, operational restriction and observed flight-status impact. However, cargo/shipment linkage remains a distinct data problem.

## 12. Practical testing status and next test

**Completed:** reviewed AeroAPI product description, developer portal link, tier comparison, current per-query fees, result-set definition, history availability, usage limits and data reuse summary. Also reviewed Firehose as a separate option.

**Not completed:** no account or API key was created, no authenticated request was sent, no response fields were inspected live and no latency/coverage sample was collected.

When testing is authorised:
1. create/use a Personal account only if the free academic allowance is sufficient;
2. confirm account terms permit the intended academic data handling;
3. store API key in an environment variable and send it in `x-apikey`;
4. call one precise flight identifier or one small airport-delay query;
5. set `max_pages` low to prevent unexpected cost;
6. log request endpoint, returned record count, page count, query fees, timestamps and any missing fields;
7. do not test bulk history under Personal because it is not included;
8. never place API keys or raw restricted responses in GitHub.

No paid Standard/Premium plan should be started for this project without a separate budget decision.

## 13. Provisional assessment

**Provisional fit: strong flight operations capability but commercially constrained.**

Strengths:
- current flight status, positions, tracks, airport delays and alerts;
- broad global coverage claim;
- REST/JSON and API-key access;
- Personal tier includes up to US$5/month free query-fee value for academic derivative use;
- explicit result-set rate and unit pricing;
- historical data since 2011 is available on Standard/Premium.

Limitations:
- Personal has no historical data or Alerts;
- broad search queries may incur fees based on 15-record result sets;
- Standard begins at US$100/month and Premium at US$1,000/month;
- Personal tier permits derivative academic use only, not unrestricted raw-data redistribution;
- not cargo/consignment-specific;
- actual geographic completeness and live response quality still require testing.

**Stage B disposition:** keep as a leading aviation operations candidate for a carefully scoped trial. The Personal tier may be enough to verify the usefulness of a few targeted queries, but it is unlikely to support broad continuous monitoring without careful budgeting. Compare it with OpenSky and any official airport/NOTAM sources before choosing one.
