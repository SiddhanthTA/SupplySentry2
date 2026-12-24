# Stage B2 candidate 13 — India Meteorological Department API catalogue

**B1 inventory row:** 21  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for official API catalogue; individual credentials, payloads and terms require confirmation.

## 1. What this is

This inventory entry refers to the IMD API discovery and management platform, rather than one single dataset. The catalogue describes multiple weather observations, forecasts and warning APIs, including marine products.

## 2. Evidence reviewed

- IMD now exposes an [official API Management Platform](https://api.imd.gov.in/public/) describing itself as a gateway for real-time observations, forecasts, warnings and specialized bulletins.
- The [official API reference](https://api.imd.gov.in/public/api_reference.html) lists city forecasts, rainfall products, nowcasts, district warnings and marine APIs such as Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning.
- IMD's [API information page](https://mausam.imd.gov.in/responsive/apis.php) says the API initiative requires proper attribution and recommends client-side caching. It also points users to API documentation and an IP-whitelisting process.
- An earlier IMD API guide says organizations interested in using the APIs under IMD's terms should contact the designated nodal officer. This indicates that public documentation should not be confused with anonymous unrestricted access.

## 3. Project fit and coverage

**Primary role:** discovery/catalogue gateway for Indian weather and marine warning products.  
**Mode:** cross-mode weather context, including maritime and potential road exposure.  
**Geography:** India.  
**Time behaviour:** depends on the individual API: observations, nowcasts, forecasts and warnings have different valid times and update cycles.

This is an important official source family because it offers distinct marine products relevant to Chennai. However, the catalogue itself is not a single connector; each product needs a separate schema, access and semantics assessment.

## 4. Access, cost and rights

The new portal shows registration/login. The public reference documents endpoints, but API-key requirements, IP whitelisting, approval, request limits, costs and reuse conditions must be verified per product. Proper IMD attribution and caching are explicitly called out. No credentials or access requests have been created.

## 5. Limitations and risks

- Products differ in geography, issue time, valid period and severity semantics.
- A forecast is not an observation; a marine warning is not a confirmed port closure.
- The presence of an API reference does not establish that all endpoints are available to a newly registered student account.
- Do not scrape portal internals or guess unpublished API paths.
- The separate B1 row for IMD as a provider/product family must be reconciled against this catalogue entry to avoid double-counting.

## 6. B2 disposition

**Retain as a high-priority official API family**, but assess the actual marine and highway products separately. The catalogue entry should not become its own connector. The detailed IMD product report (B1 row 39) will cover the actual warning/observation products and their role.

## 7. Unresolved questions

1. What does a student account receive without institutional IP approval?
2. Which products can be queried programmatically and with which authentication method?
3. Are marine/road warning data permitted for persistent storage and dashboard display?
4. What is the exact update frequency, valid period, geometry and issue/cancellation structure for each chosen product?

## Sources

- [IMD API Management Platform](https://api.imd.gov.in/public/)
- [IMD API reference](https://api.imd.gov.in/public/api_reference.html)
- [IMD API guidance](https://mausam.imd.gov.in/responsive/apis.php)
- [IMD API documentation PDF](https://mausam.imd.gov.in/Forecast/marquee_data/API_doc.pdf)
- [B1 consolidated matrix, row 21](../../source-screening-stage-b1.md)
