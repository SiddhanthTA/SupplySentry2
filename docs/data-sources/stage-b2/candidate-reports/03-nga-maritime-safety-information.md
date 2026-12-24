# Stage B2 candidate 03 — NGA Maritime Safety Information (MSI)

**B1 inventory row:** 7  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for warning products; automated access and pilot-region applicability unresolved.

## 1. What this is

The US National Geospatial-Intelligence Agency's Maritime Safety Information service distributes navigational safety publications and broadcast-warning information. Relevant products include NAVAREA warnings, HYDROLANTs and HYDROPACs. These are navigational warnings, not general news or vessel tracking.

## 2. Evidence reviewed

- NGA's official [Maritime Safety Information site](https://msi.nga.mil/) is the central public site for its maritime safety products.
- An official US Coast Guard light-list publication explains that broadcast warning messages, including NAVAREA warnings, HYDROLANTs, HYDROPACs and HYDROARCs, are available through the NGA MSI website: [USCG Light List](https://msi.nga.mil/api/publications/download?key=16694576%2FSFH00000%2FUSCG_Volume_V.pdf&type=view).
- UK government navigational guidance explains the broader international broadcast mechanisms, including NAVTEX and SafetyNET, and notes that in-force warnings are also available through relevant hydrographic-office websites: [GOV.UK navigational guidance](https://www.gov.uk/maritime-safety-weather-and-navigation/navigational-guidance-and-warnings).

## 3. Project fit and coverage

**Primary role:** navigational hazard and route-safety warning context.  
**Mode:** maritime.  
**Geography:** NGA distributes multiple warning areas and products, but the actual warning-area coverage must be mapped to each item. Do not assume that a US service is the authoritative or complete source for every NAVAREA, especially the Indian Ocean area relevant to the Chennai pilot.  
**Time behaviour:** warning products are event-driven and may be cancelled, amended or superseded. The issue number, warning area, issue time, validity and cancellation status are important fields.

This candidate may complement security incident discovery by detecting navigational hazards that affect a shipping route. It must not be conflated with UKMTO security advisories or weather warnings.

## 4. Access, cost and rights

Public warning products are available on the MSI website. A stable, documented API contract for automated ingestion, including machine-readable response schema and request limits, has not been established in this review. Broadcast distribution and public webpage access are not equivalent to an API entitlement. Storage, redistribution and derivative-use terms need product-specific confirmation.

## 5. Limitations and risks

- The warning-area jurisdiction and publisher must be retained; do not merge all warnings into an undifferentiated feed.
- A warning polygon or textual geographic description needs careful parsing; vague place-name matching is insufficient for exposure analysis.
- Some warning products are intended for navigational safety and may include technical shorthand.
- Current warning pages may be updated or replaced, so retrieval time and original document/version must be preserved.
- A warning does not prove that the selected route or a particular shipment was affected.

## 6. B2 disposition

**Retain as a conditional maritime warning candidate.** It is potentially valuable, but it is not yet established as a low-friction, global, machine-readable connector for the pilot. Before promotion, confirm the proper authority and distribution route for the Indian Ocean/Chennai area and obtain a stable permitted machine-readable source.

## 7. Unresolved questions

1. Which official warning area and coordinator cover the Chennai–Ennore approaches?
2. What stable machine-readable download/API route exists for the relevant warnings?
3. What fields identify warning number, area, validity, geometry, amendment and cancellation?
4. What reuse rights apply to storage, derived spatial matching and dashboard display?

## Sources

- [NGA Maritime Safety Information](https://msi.nga.mil/)
- [USCG Light List — warning distribution description](https://msi.nga.mil/api/publications/download?key=16694576%2FSFH00000%2FUSCG_Volume_V.pdf&type=view)
- [GOV.UK navigational guidance and warnings](https://www.gov.uk/maritime-safety-weather-and-navigation/navigational-guidance-and-warnings)
- [B1 consolidated matrix, row 7](../../source-screening-stage-b1.md)
