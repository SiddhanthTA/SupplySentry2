# Stage B2 candidate 37 — WTO Trade Monitoring Database (TMDB)

**B1 inventory row:** 55  
**B1 disposition:** CONDITIONAL (POLICY CONTEXT)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for database purpose; completeness, API delivery and update lag need investigation.

## 1. What this is

The WTO Trade Monitoring Database records trade-related measures introduced by WTO Members and observers. Measures can affect imports, exports, goods, services, tariffs, non-tariff barriers and other policy conditions.

## 2. Evidence reviewed

- The [WTO Data Portal TMDB description](https://data.wto.org/dataset/wto_tmdb) says the repository catalogs new trade and trade-policy measures implemented by Members and observers. Inputs come from direct submissions and other official/public sources; measures are shared with Members and Observers for verification.
- The WTO [Developer Portal](https://apiportal.wto.org/) offers free API access after sign-up/API key and describes the Timeseries API as a way to retrieve official WTO statistical indicators. This proves a developer API exists for WTO data generally, but it does not by itself prove that every TMDB record is exposed through that API.
- WTO's [Data Portal](https://data.wto.org/) provides dataset-level discovery, metadata and access routes.

## 3. Project fit and coverage

**Primary role:** trade-policy measure and regulatory-context discovery.  
**Mode:** cross-mode supply-chain context, not transport operations.  
**Geography:** WTO Members and observers; measure coverage depends on notifications and verification.  
**Time behaviour:** notification/reporting driven, not a real-time enforcement alert. There may be time between a policy decision, notification and database entry.

TMDB could identify policy measures that affect materials or trade flows, but it will not prove that a specific shipment was stopped. Product/HS-code matching and measure status/dates require careful interpretation.

## 4. Access, cost and rights

The WTO API developer portal says registration/API-key access is free. However, whether TMDB itself is available via a queryable API, bulk export or only portal interface needs to be checked. The exact API terms, rate limits, reuse, display and attribution conditions should be verified for the target dataset. No paid access has been assumed.

## 5. Limitations and risks

- Information may depend on Member notifications and subsequent verification.
- Database coverage is not guaranteed to be complete for every domestic measure.
- A measure can apply to a narrow product classification, jurisdiction or date range.
- HS code mapping and policy text interpretation can be difficult.
- It is a policy-context source, not an incident or shipment-tracking feed.

## 6. B2 disposition

**Retain as an optional policy-context source**, outside the primary live monitoring set. Reconsider only if the system explicitly includes trade-policy restrictions on selected battery materials and the exact TMDB access route is available.

## 7. Unresolved questions

1. Does TMDB provide a current public API/bulk export or only portal search for the records required?
2. What is the difference between notification date, measure start/end date and verification status?
3. Are battery-mineral HS codes and India-specific measures sufficiently detailed?
4. What terms permit persistence and display of the measure records?

## Sources

- [WTO Trade Monitoring Database](https://data.wto.org/dataset/wto_tmdb)
- [WTO API Developer Portal](https://apiportal.wto.org/)
- [WTO Data Portal](https://data.wto.org/)
- [B1 consolidated matrix, row 55](../../source-screening-stage-b1.md)
