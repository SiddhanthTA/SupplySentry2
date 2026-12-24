# Stage B2 candidate 01 — IMF PortWatch

**B1 inventory row:** 5  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; endpoint and local data quality not tested.

## 1. What this is

IMF PortWatch is a maritime trade activity monitoring and disruption-analysis platform. It publishes aggregate indicators derived from vessel/AIS-based observations and provides tools for exploring port calls, trade flows and chokepoints. It is not a vessel-by-vessel tracking API or a shipment manifest.

## 2. Evidence reviewed

- The [official PortWatch platform](https://portwatch.imf.org/) describes an open platform for monitoring and simulating maritime trade disruptions. It reports coverage metrics including 2,099 ports, daily trade data since 2019 and 99% of maritime trade covered. These are platform-level claims, not proof that every port or every date has complete observations.
- The platform's [Search API definition](https://portwatch.imf.org/api/search/definition/) documents an OGC API Records catalogue/search interface with catalog, collection, queryable, item and geoservice operations. This confirms a documented programmatic discovery surface; it does not, by itself, establish the exact underlying time-series query or every dataset's reuse terms.
- PortWatch's public port pages describe port connections and aggregate capacity-based activity. The port pages also identify the period behind some derived connection metrics, which is important when interpreting them as historical/aggregated indicators.

## 3. Project fit and coverage

**Primary role:** aggregate maritime activity / port-level context.  
**Mode:** maritime.  
**Geography:** global platform coverage is claimed; actual record availability for Chennai Port and Kamarajar/Ennore must be checked separately.  
**Time behaviour:** daily activity data is described as available since 2019; the platform also provides newer monthly trade nowcasts with weekly revisions. These are different products and must retain separate semantics.

PortWatch can complement direct warning feeds by showing activity changes at a port or chokepoint. It cannot prove that a named company shipment was delayed, identify a specific vessel's cargo, or independently confirm a port closure.

## 4. Access, cost and rights

The platform exposes public data access and a public API-definition page. No paid subscription has been assumed. The exact dataset endpoint, anonymous request limits, acceptable automated polling, storage rights, redistribution rights and attribution requirements still need to be recorded against the specific datasets selected.

Do not infer that every data layer on an open web platform is unrestricted for bulk republication.

## 5. Limitations and risks

- Aggregate port activity is a proxy, not shipment-level evidence.
- Daily data can have a reporting/edit lag; latest platform page date must not be assumed to equal latest observation date.
- Port identity and geospatial joins need a stable reference such as NGA WPI or UN/LOCODE.
- The 99% coverage statement is a platform-wide claim, not a local completeness guarantee.
- Trade nowcasts are model estimates and must not be stored as observed port activity.

## 6. B2 disposition

**Retain as a high-priority Stage C candidate**, subject to identifying the exact public query endpoint and the Chennai/Kamarajar records. Its role is distinct from warning feeds and useful for maritime activity context.

**Not approved for integration.** Stage C must check local rows, observation dates, identifiers, nulls, schema, update behaviour, rate limits and data-use terms.

## 7. Unresolved questions

1. Do both Chennai Port and Kamarajar Port appear as distinct, consistently identifiable entities?
2. What is the latest observation date for each, and how does it compare with the edit/update timestamp?
3. What are the exact fields, units, aggregation windows and missing-data semantics?
4. Which licence/terms govern automated retrieval, persistent storage, derived analysis and display?

## Sources

- [IMF PortWatch](https://portwatch.imf.org/)
- [PortWatch Search API](https://portwatch.imf.org/api/search/definition/)
- [PortWatch port monitor example](https://portwatch.imf.org/pages/d3918531627c4747b3fa1ddb322d63ed)
- [B1 consolidated matrix, row 5](../..//source-screening-stage-b1.md)
