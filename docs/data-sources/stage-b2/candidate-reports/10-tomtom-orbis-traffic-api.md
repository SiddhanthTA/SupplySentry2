# Stage B2 candidate 10 — TomTom Orbis Maps Traffic API v2

**B1 inventory row:** 14  
**B1 disposition:** KEEP (CONDITIONAL ACCESS)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; key required; local pilot response and data-use terms not tested.

## 1. What this is

TomTom Orbis Traffic API v2 is a developer REST API for road traffic flow and incident information. It is a candidate for monitoring road conditions around transport corridors, not a source of confirmed freight delays.

## 2. Evidence reviewed

- TomTom's [Orbis v2 introduction](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/introduction) says the API is a REST service and that developers can start under a Freemium plan.
- The [Traffic Incidents service](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-incidents/traffic-incidents-service) describes incident details and incident tile endpoints, including location, road name, delay type, length, significance and distance.
- The [Incident Details endpoint](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-incidents/incident-details) supports a bounding-box query and requires an API key. It documents a maximum bounding-box area of 10,000 square kilometres for the request.
- The [Traffic Flow service](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-flow/traffic-flow-service) documents speed information and road closures in traffic tiles.
- TomTom's [plans and balance documentation](https://docs.tomtom.com/platform/documentation/my-tomtom/plans-balance-and-top-ups) says Freemium provides a free monthly allowance per API; when used up, requests are blocked until renewal. Pay-as-you-grow adds a prepaid balance. This does not establish the exact allowance for each endpoint.

## 3. Project fit and coverage

**Primary role:** road incidents and traffic flow.  
**Mode:** road.  
**Geography:** the product is globally oriented, but the B1 India coverage finding and provider coverage maps must be confirmed against the current Orbis v2 product and the exact Chennai port-access corridors.  
**Time behaviour:** near-real-time traffic product; exact update cadence and incident freshness must be read from the selected endpoint response.

TomTom is currently the working primary road candidate because its API exposes both incidents and flow and offers a no-payment Freemium plan. The free plan is bounded, so test design must be small.

## 4. Access, cost and rights

A TomTom developer account and API key are required. Official platform documentation describes a free monthly allowance with no payment card required for Freemium, and request blocking after the allowance is exhausted. Do not upgrade, add prepaid balance or enable top-ups. The exact quota, retention, storage, attribution and public display rights for the selected APIs still need a terms review.

## 5. Limitations and risks

- Traffic incidents are provider-detected road events, not necessarily official authority orders.
- Traffic flow and incidents are distinct signals and must not be merged without retaining their type.
- A successful call does not prove relevant local road coverage.
- Small-area query limits and quota constraints make a bounded pilot necessary.
- Do not infer a shipment delay from an incident until route intersection and time overlap are independently checked.

## 6. B2 disposition

**Retain as the primary Stage C road-traffic candidate**, subject to the user's own API key and confirmation that the Freemium entitlement is sufficient. HERE remains a comparator if TomTom fails a material test. No key should be shared in chat or committed.

## 7. Unresolved questions

1. Does the exact Orbis v2 product return useful incident/flow data for Chennai–Ennore port-access roads?
2. What is the precise free monthly quota for each relevant API under the user's account?
3. What are the current terms for caching, storage, derivative analysis and display?
4. Are local roads represented with enough geometry and attributes for exposure matching?

## Sources

- [TomTom Orbis v2 Traffic API introduction](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/introduction)
- [TomTom incident details endpoint](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-incidents/incident-details)
- [TomTom traffic incidents service](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-incidents/traffic-incidents-service)
- [TomTom traffic flow service](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-flow/traffic-flow-service)
- [TomTom plans and balance](https://docs.tomtom.com/platform/documentation/my-tomtom/plans-balance-and-top-ups)
- [B1 consolidated matrix, row 14](../../source-screening-stage-b1.md)
