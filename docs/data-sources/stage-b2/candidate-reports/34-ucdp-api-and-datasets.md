# Stage B2 candidate 34 — UCDP API and datasets

**B1 inventory row:** 51  
**B1 disposition:** CONDITIONAL (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for downloadable datasets and API access policy; API currently reports maintenance status.

## 1. What this is

The Uppsala Conflict Data Program (UCDP) publishes research datasets about organized violence and armed conflict. Its unit definitions and inclusion thresholds differ from broader event-monitoring systems such as ACLED.

## 2. Evidence reviewed

- UCDP's [Dataset Download Center](https://ucdp.uu.se/downloads/) provides free current datasets, codebooks and version history. The datasets are licensed CC BY 4.0, with citation of the relevant publications required.
- The [API documentation](https://ucdp.uu.se/apidocs/) describes structured JSON access and says the API is free of charge. To protect service stability, authenticated access via token is required; the page asks researchers to request a token from the maintainer and describe their intended project.
- At the time of this research, the API page displayed **“Maintenance in progress”**, last updated 14 December 2026. This is a current service notice, not proof that all downloadable datasets are unavailable.

## 3. Project fit and coverage

**Primary role:** historical conflict-event dataset and research benchmark.  
**Mode:** cross-mode geopolitical context.  
**Geography:** global datasets, with country/time coverage depending on the product.  
**Time behaviour:** historical research series with release/version cycles; API access depends on current service availability.

UCDP can be useful for an academic analysis of long-running conflict exposure and for comparison with broader ACLED event coding. It is not a live local transport incident feed. Its inclusion threshold and unit of analysis can omit unrest or disruption types that ACLED includes.

## 4. Access, cost and rights

Dataset downloads are free under CC BY 4.0, subject to citation. Programmatic API access is also free but currently requires an access token requested from the maintainer. The API status notice indicates a temporary outage/maintenance at the time of review. No paid subscription is assumed.

## 5. Limitations and risks

- Conflict datasets are not transport-specific and do not prove infrastructure impact.
- Annual/release delays make the data unsuitable as a real-time warning source.
- Definitions differ from ACLED; do not merge rows without harmonizing units of analysis.
- A conflict episode, event and battle-related fatality record are not interchangeable concepts.
- API currently displays maintenance status; the downloadable dataset route is separate.

## 6. B2 disposition

**Retain only as an optional historical benchmark**, not as a live operational candidate. Use if the paper requires a documented conflict-event baseline and can explain UCDP's definitions. The API should not be included in Stage C as a required dependency while its service status is maintenance.

## 7. Unresolved questions

1. Which UCDP dataset/version answers a specific evaluation question?
2. When will token-based API access return to normal operation?
3. Does UCDP add a meaningful distinct signal beyond ACLED or GDACS?
4. Can the benchmark be used without implying it measures current local transport disruption?

## Sources

- [UCDP Dataset Download Center](https://ucdp.uu.se/downloads/)
- [UCDP API documentation and status](https://ucdp.uu.se/apidocs/)
- [B1 consolidated matrix, row 51](../../source-screening-stage-b1.md)
