# Stage B2 candidate 15 — AviationWeather.gov Data API

**B1 inventory row:** 27  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; local airport response and product-specific limits not tested.

## 1. What this is

AviationWeather.gov provides machine-readable aviation weather observations and forecasts, including METAR and TAF. Other products include pilot reports and SIGMETs. It is weather context, not live flight status or an airport-closure feed.

## 2. Evidence reviewed

- The official [Aviation Weather Center Data API](https://aviationweather.gov/data/api/) describes machine-to-machine access and provides OpenAPI specifications.
- The service lists METAR and TAF with worldwide coverage and multiple formats, including JSON, GeoJSON, CSV, XML and IWXXM. PIREPs/AIREPs are described as primarily US and North Atlantic.
- The documentation says the database currently permits access to up to the previous 30 days. It requests limited scope/frequency and warns that maximum results per query and rate limits apply. It also recommends cache files for larger queries.

## 3. Project fit and coverage

**Primary role:** aviation weather context at airports and nearby airspace.  
**Mode:** air.  
**Geography:** worldwide METAR/TAF; some other products have narrower coverage.  
**Time behaviour:** observations and forecasts have different issue/valid times; API history is limited to the preceding 30 days.

This is a practical weather source for the pilot airport (Chennai International, VOMM). It can provide weather conditions that may affect aviation operations, but it cannot confirm a cargo flight delay, cancellation, runway closure or airport operating restriction.

## 4. Access, cost and rights

The public API documentation does not indicate a paid API subscription requirement for ordinary data access. It does impose request/result constraints and asks users to avoid excessive polling. Terms for long-term storage, redistribution and display should still be checked before building a public-facing system. No commercial or paid entitlement is assumed.

## 5. Limitations and risks

- The historical query horizon is limited to 30 days.
- METAR is an observation; TAF is a forecast. Do not conflate them.
- SIGMET coverage and airport-specific usefulness must be checked independently.
- Weather is a possible contributing factor, not proof of operational disruption.
- A global product list does not guarantee that every station reports at every interval.

## 6. B2 disposition

**Retain as a primary aviation-weather candidate.** It is well documented and has worldwide METAR/TAF coverage. It should be paired with an airport reference dataset such as OurAirports and, if the project later needs operational flight status, a separately licensed flight-status source.

## 7. Unresolved questions

1. Does VOMM produce recent METAR/TAF records with consistent station identifiers and timestamps?
2. What are exact result caps and rate limits for each endpoint used?
3. Are SIGMET products relevant to the pilot's airspace and available in a useful machine-readable form?
4. What are the terms for persistent historical storage and public display?

## Sources

- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/)
- [B1 consolidated matrix, row 27](../../source-screening-stage-b1.md)
