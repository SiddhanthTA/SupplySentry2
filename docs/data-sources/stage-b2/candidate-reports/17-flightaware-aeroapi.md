# Stage B2 candidate 17 — FlightAware AeroAPI / Firehose

**B1 inventory row:** 30  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; account entitlement, costs and project display rights require explicit review.

## 1. What this is

FlightAware offers aviation flight-status and tracking data through AeroAPI (on-demand requests) and Firehose (real-time streaming). This is materially different from AviationWeather.gov, which provides weather rather than flight status.

## 2. Evidence reviewed

- FlightAware's [AeroAPI product page](https://www.flightaware.com/commercial/aeroapi/) says the service offers global flight data, on-demand access and historical data, while Firehose provides real-time streaming.
- The page describes usage-based billing and charges based on the number of result pages/sets returned. A request can return multiple pages, so query count alone is not enough to estimate cost.
- FlightAware's [Personal tier description](https://www.flightaware.com/commercial/aeroapi//) permits storage and distribution of derivative works for personal or academic purposes only, and lists academic use as permitted. The license should be read carefully; it does not grant general commercial or public redistribution rights.
- FlightAware support explains that users are responsible for monitoring and managing usage to avoid charges: [AeroAPI billing](https://support.flightaware.com/hc/en-us/articles/33213921155351-Where-Can-I-Request-A-Quote-For-AeroAPI).

## 3. Project fit and coverage

**Primary role:** flight status and aircraft movement context.  
**Mode:** air.  
**Geography:** global flight tracking is advertised; coverage and identity completeness for cargo operations around Chennai must be tested.  
**Time behaviour:** on-demand current/historical data; Firehose is streaming.

This source could fill a gap that AviationWeather does not address: whether flights are airborne, delayed or completed. But it may expose flight movements without revealing cargo, supplier or shipment identity. Flight data is not automatically a freight-risk signal.

## 4. Access, cost and rights

AeroAPI requires an account/API entitlement. The Personal tier is intended for personal/academic use and has feature/usage limits; Standard/Premium tiers expand business usage and have a monthly minimum or contract requirements. Pricing is endpoint- and usage-sensitive. Do not add a payment method, upgrade or run unbounded queries. Any student/academic access must be evaluated against the exact intended publication, dashboard and storage pattern.

## 5. Limitations and risks

- Flight tracking does not establish cargo carried or shipment identity.
- General airport/airline traffic may overwhelm the limited subset of cargo-relevant flights.
- Result-set pricing can grow with pagination.
- Personal/academic terms may not allow a publicly deployed commercial-style product or redistributing raw records.
- Coverage, delay semantics and history retention need testing.

## 6. B2 disposition

**Retain as a conditional gap-filler, not a primary default source.** Test only if the project explicitly needs operational flight status and an acceptable academic license/cost can be confirmed. If permission does not fit, retain weather and airport reference context and mark flight-status coverage as a known gap.

## 7. Unresolved questions

1. Does the available plan permit the project's academic report and intended demonstration/dashboard?
2. What is the free allowance, if any, and the per-result pricing for required endpoints?
3. Can the service isolate cargo flights or useful airport movements without excessive requests?
4. What storage period, derivative-work and display/redistribution restrictions apply?

## Sources

- [FlightAware AeroAPI](https://www.flightaware.com/commercial/aeroapi/)
- [FlightAware AeroAPI Personal tier / licensing information](https://www.flightaware.com/commercial/aeroapi/)
- [FlightAware usage and billing guidance](https://support.flightaware.com/hc/en-us/articles/33213921155351-Where-Can-I-Request-A-Quote-For-AeroAPI)
- [B1 consolidated matrix, row 30](../../source-screening-stage-b1.md)
