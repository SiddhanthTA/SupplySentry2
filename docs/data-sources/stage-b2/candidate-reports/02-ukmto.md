# Stage B2 supplementary reassessment — UK Maritime Trade Operations (UKMTO)

**B1 inventory row:** 6  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_REVIEWED + HISTORICAL_ENDPOINT_EVIDENCE; CURRENT_MACHINE_ACCESS_UNRELIABLE  
**Project role:** maritime security incident and advisory context  
**Important classification:** UKMTO is NOT an ocean-current data source.

## 1. What UKMTO actually provides

UKMTO is a maritime-security coordination and incident-reporting organisation. Its warnings and advisories cover security events and suspicious activity relevant to mariners, especially within its Voluntary Reporting Area (VRA). It is not a provider of ocean-current measurements, wave forecasts, general weather observations, AIS vessel tracks or universal port-status data.

The official UKMTO site describes warnings as notices of attacks, boardings, hijackings and other maritime-security incidents, and advisories as security-related reports that support situational awareness. Its reporting scheme is voluntary.

## 2. Evidence from the user's earlier experiments

The earlier project experiments produced meaningful but conflicting access evidence:

- Earlier successful request to the legacy URL `https://sccd.royalnavy.mod.uk/api/ukmto/all` returned **83 structured records and 22 fields**. The historical sample included incident locations, dates and narrative-like fields. The data were useful for maritime-security context.
- A later request to the same endpoint returned **HTTP 403**, so the endpoint cannot be treated as consistently accessible.
- The earlier sample was a snapshot, not proof of a supported public API, guaranteed update frequency, complete coverage or permission for automated reuse.
- The 83 records were concentrated in security-sensitive regional areas, including the Strait of Hormuz and Gulf of Oman. They do not establish strong Chennai-coastal coverage.

This is stronger evidence than a documentation-only candidate, but it does not resolve the current access and rights questions.

## 3. Current official access route

The current official UKMTO website provides:
- public maritime-security alerts and partner products;
- incident-reporting forms and contact details;
- a voluntary reporting scheme;
- email subscriptions to warnings, advisories and partner products.

UKMTO's FAQ says subscriptions are free, but requests are reviewed and approved by UKMTO operators. A free email subscription is not the same thing as a public API or permission to automate collection, store messages indefinitely, or redistribute their contents.

No current official public developer API or supported bulk machine-readable endpoint was established in this reassessment. The legacy JSON URL remains an unverified route and has previously returned 403.

## 4. Project fit

**Useful for:** maritime-security risk discovery, such as reported attacks, suspicious activity, boarding, hijacking and relevant security advisories.

**Not useful for:** ocean currents, wave height, wind, tides, general sea-state forecasts, vessel tracking or confirmed shipment delay.

For SupplySentry2, a UKMTO alert could become evidence for a maritime risk event. It must not automatically be treated as proof that a particular vessel or synthetic shipment was affected. The system would need to compare event location and time with a route or exposure window, and preserve the alert's original status and uncertainty.

UKMTO's regional remit means it is more useful for wider maritime-route context than as a guaranteed local Chennai port feed.

## 5. Access, cost and usage rights

- Public alert pages are viewable.
- Official email subscriptions are described as free but subject to approval.
- Current API/bulk access is not established.
- Automated retrieval, persistent storage, derived analysis and dashboard display permissions remain unconfirmed.
- Do not work around HTTP 403 or use an undocumented endpoint as if it were an approved interface.

No account, subscription, permission request or paid access was created during this reassessment.

## 6. Stage B disposition

**REVISE FROM: HOLD — ACCESS / RIGHTS**  
**TO: CONDITIONAL — HIGH-VALUE MARITIME SECURITY INPUT; ACCESS GATED**

Reason: the user's earlier 83-record test demonstrates real technical and analytical value, while the later 403 and absence of a confirmed supported API prevent a reliable automated-ingestion recommendation. Keep UKMTO visible in the candidate portfolio. Before any Stage C automated test, obtain confirmation of a supported feed/API or an approved subscription-based route and permitted use.

Do not count it as an ocean-current source. Keep ocean-current variables under the marine-observation/forecast source group, such as Open-Meteo Marine or a suitable official Indian marine product.

## 7. Questions to resolve before Stage C

1. Can UKMTO confirm a supported machine-readable feed or API for academic research?
2. Can an approved email subscription be used for automated ingestion, or is it intended only for direct subscriber reading?
3. What are the permitted retention, derived-analysis, display and redistribution conditions?
4. Does the available alert geography add useful exposure coverage for the project's selected routes?

## Sources

- [UKMTO — About UKMTO](https://www.ukmto.org/about-ukmto)
- [UKMTO — Reporting and Voluntary Reporting Scheme](https://www.ukmto.org/reporting)
- [UKMTO — official FAQ and terminology](https://www.ukmto.org/about-ukmto)
- User's prior project test evidence: 83 records/22 fields on an earlier request; subsequent HTTP 403. These are historical observations, not current endpoint verification.
