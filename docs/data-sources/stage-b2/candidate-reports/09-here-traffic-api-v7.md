# Stage B2 candidate 09 — HERE Traffic API v7

**B1 inventory row:** 13  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; local road coverage, pricing and account terms remain untested.

## 1. What this is

HERE Traffic API v7 is a commercial real-time road traffic service with two distinct data products: traffic flow and traffic incidents. It is an alternative to TomTom, not an additional source that should automatically be integrated alongside it.

## 2. Evidence reviewed

- HERE's [v7 introduction](https://docs.here.com/traffic-api/docs/introduction-to-here-traffic-api-v7) describes a REST API returning real-time flow and incident information in JSON.
- HERE says flow values include speed and congestion information and are updated every minute; incident information is updated every two minutes: [real-time traffic concepts](https://docs.here.com/traffic-api/docs/real-time-traffic-here-traffic-api-v7-concepts).
- Incidents represent discrete events such as closures, road works and accidents: [incident concepts](https://docs.here.com/traffic-api/docs/incidents-here-traffic-api-v7-concepts).
- The official [coverage table](https://docs.here.com/traffic-api/docs/traffic-here-traffic-api-v7-coverage-information) explicitly lists India Central, North and South for flow and incidents. This establishes country/region-level product coverage, not completeness for every road near the pilot ports.

## 3. Project fit and coverage

**Primary role:** road flow and road incident context.  
**Mode:** road.  
**Geography:** documented India South coverage, with local port-access-road density still to be tested.  
**Time behaviour:** near-real-time product; documentation states one-minute flow and two-minute incident update intervals.

This can support road corridor monitoring if it provides relevant events on the selected Chennai–Ennore routes. It is not an official police/highway-authority closure register. The incident's type, location and status must be preserved.

## 4. Access, cost and rights

The API is developer-account based. Current transaction allowances, any free tier, pricing and rights to persist or redistribute traffic data were not established sufficiently in the reviewed documentation. Do not infer a free entitlement from developer documentation. Verify the account plan and licence terms before any Stage C calls.

## 5. Limitations and risks

- India South coverage does not prove coverage density on the exact industrial/port roads.
- Flow and incidents are different products; flow should not be interpreted as a confirmed closure.
- HERE's incident semantics and geometry must be compared fairly with TomTom on the same area and time.
- API product terms may restrict storage duration, derived products or public display.
- Calling both HERE and TomTom by default would increase complexity and duplicate coverage.

## 6. B2 disposition

**Retain as the principal road-traffic alternative/comparator to TomTom.** Do not promote both providers to the primary shortlist by default. If TomTom cannot meet local coverage, schema or usage requirements, HERE is the first alternative to investigate.

## 7. Unresolved questions

1. Do incident and flow responses contain useful records on the exact port-access corridors?
2. What is the actual free entitlement, rate limit and price for the required endpoints?
3. What storage, caching, derived-data and display rights apply?
4. Does HERE provide more useful local road detail than TomTom for the same test window?

## Sources

- [HERE Traffic API v7 introduction](https://docs.here.com/traffic-api/docs/introduction-to-here-traffic-api-v7)
- [HERE real-time traffic concepts](https://docs.here.com/traffic-api/docs/real-time-traffic-here-traffic-api-v7-concepts)
- [HERE incident concepts](https://docs.here.com/traffic-api/docs/incidents-here-traffic-api-v7-concepts)
- [HERE official traffic coverage](https://docs.here.com/traffic-api/docs/traffic-here-traffic-api-v7-coverage-information)
- [B1 consolidated matrix, row 13](../../source-screening-stage-b1.md)
