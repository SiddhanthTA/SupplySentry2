# Stage B2 candidate 16 — ICAO API Data Service

**B1 inventory row:** 28  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; trial allowance exists, ongoing cost and licence terms unresolved.

## 1. What this is

ICAO's API Data Service offers official aviation reference and statistical/safety datasets collected from aviation authorities, Member States and other organisations. The catalogue includes airport, airline and aircraft reference codes as well as safety and performance data. It is not itself a real-time flight tracking service.

## 2. Evidence reviewed

- ICAO's [API Data Service 2.0](https://dataservices.icao.int/) lists endpoints including DOC7910 airport location indicators, DOC8585 operator codes, DOC8643 aircraft type designators, accident and incident datasets, State information and other metrics.
- The official page states that an API key is required for API queries and dataset downloads. It offers a free trial call allowance; the displayed allowance should be confirmed at registration because ICAO pages have shown different trial-call figures across versions.
- ICAO says additional call packs, full dataset downloads or unlimited access require contacting its API team; some purchases may require a licensing agreement: [ICAO API Data Service](https://www.icao.int/api-data-service).
- ICAO publishes [sample datasets](https://www.icao.int/api-data-samples), including location indicators, codes, NOTAM-related samples, accidents, incidents and weather-condition samples. Samples do not establish production entitlement.

## 3. Project fit and coverage

**Primary role:** aviation reference data and selected aviation safety/statistical context.  
**Mode:** air.  
**Geography:** international, depending on the dataset.  
**Time behaviour:** mixed; reference datasets, historical statistics and any operational products have different update characteristics.

For SupplySentry2, DOC7910 may help airport identity normalization and aircraft/operator codes may be useful only if flight-status or carrier data is later selected. Most ICAO safety/statistical products are not a substitute for live airport operations or flight tracking.

## 4. Access, cost and rights

A free trial is available, but it is a limited test allowance, not proof of free ongoing access. Ongoing usage may require paid call packs, full-data-set access or a licensing agreement. Terms must be reviewed for each product before storing, displaying or redistributing results. No booster pack or paid subscription should be purchased.

## 5. Limitations and risks

- A trial call allowance may be too small for repeated development.
- The API catalogue covers diverse datasets; each has different semantics and update schedules.
- Sample CSVs are not proof of current complete production data.
- Airport codes are a reference layer, not a disruption indicator.
- Licensing may limit downstream storage and distribution.

## 6. B2 disposition

**Retain conditionally as an aviation reference/safety-data option**, but do not make it a primary live operational feed. OurAirports is likely simpler for basic airport geometry; ICAO may be justified if an official ICAO code or dataset is specifically needed and terms are acceptable.

## 7. Unresolved questions

1. What exact free-trial allowance and endpoints are available on the current service version?
2. Are airport code and relevant safety datasets accessible with that allowance?
3. What are the cost and licence terms for continued requests and local storage?
4. Does ICAO add a field or authority not already provided by OurAirports and AviationWeather?

## Sources

- [ICAO API Data Service 2.0](https://dataservices.icao.int/)
- [ICAO API Data Service overview](https://www.icao.int/api-data-service)
- [ICAO API samples](https://www.icao.int/api-data-samples)
- [ICAO API data products](https://www.icao.int/cdi/icao-data-products)
- [B1 consolidated matrix, row 28](../../source-screening-stage-b1.md)
