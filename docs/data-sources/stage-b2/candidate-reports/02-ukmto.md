# Stage B2 candidate 02 — UK Maritime Trade Operations (UKMTO)

**B1 inventory row:** 6  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_PARTIALLY_VERIFIED; machine-readable access and legacy endpoint not verified.

## 1. What this is

UKMTO is a maritime-security coordination and reporting organisation. Its public-facing material provides security alerts and regional risk information for mariners. It is an authoritative operational information source for relevant maritime-security events, but it is not a general global port, weather or vessel-position API.

## 2. Evidence reviewed

- UK government guidance identifies UKMTO as a 24-hour contact for regional maritime-security briefs and directs users to UKMTO's website for current maritime-security alerts: [GOV.UK sea and piracy safety guidance](https://www.gov.uk/guidance/sea-river-and-piracy-safety).
- The B1 screening recorded that no supported public developer API had been established. A legacy JSON URL had been mentioned in earlier experiments, but its documentation, stability, current ownership and reuse terms were not substantiated in the reviewed official material.
- Government guidance on navigational warnings separately describes broadcast mechanisms such as NAVTEX and SafetyNET. Those mechanisms should not be mistaken for a UKMTO API.

## 3. Project fit and coverage

**Primary role:** maritime security incident and advisory discovery.  
**Mode:** maritime.  
**Geography:** security alerts are regionally focused and depend on the event/security remit; do not infer uniform coverage of all shipping lanes or the Chennai coastal area.  
**Time behaviour:** alerts are event-driven; publication and update timestamps need to be preserved.

This source could supply high-value maritime security context where a relevant alert exists. It is not a continuous port-operational status feed and it cannot be used to infer that a particular shipment or vessel was affected without a verified spatial and temporal match.

## 4. Access, cost and rights

Public alerts can be viewed on the official UKMTO website. A public, documented, supported API, RSS feed or bulk-download mechanism has not been established from the official evidence reviewed here. Permission for automated scraping, storage, display and redistribution is therefore unresolved.

No account, subscription or paid access should be created for this research.

## 5. Limitations and risks

- The project must not silently treat a legacy endpoint as a supported service.
- Manual public visibility does not automatically grant automated-use or redistribution rights.
- Alert geography may be broad or security-area specific, not a precise transport corridor.
- A reported incident is not proof of direct exposure to a synthetic company or shipment.
- Event updates, cancellations and superseded alerts need clear handling to avoid stale risk records.

## 6. B2 disposition

**Retain as a conditional maritime-security candidate, but do not count it as a confirmed machine-ingestible feed.** It should remain outside the primary automated shortlist unless UKMTO documents or confirms a permitted machine-readable distribution route.

For the Chennai pilot, its regional relevance must be established before spending Stage C effort on it.

## 7. Unresolved questions

1. Does UKMTO offer an official RSS, API, email distribution or machine-readable alert feed suitable for this use?
2. Are automated retrieval, persistent storage, derived analysis and public display permitted?
3. What geographic boundaries, alert identifiers, issue times and update/supersession semantics are available?
4. Does the alert scope include the selected pilot's sea approaches, or is it useful only for wider context?

## Sources

- [GOV.UK: Travel abroad by sea — regional risks](https://www.gov.uk/guidance/sea-river-and-piracy-safety)
- [GOV.UK: Navigational guidance and warnings](https://www.gov.uk/maritime-safety-weather-and-navigation/navigational-guidance-and-warnings)
- [B1 consolidated matrix, row 6](../../source-screening-stage-b1.md)
