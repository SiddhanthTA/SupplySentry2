# Stage B2 candidate 25 — India Meteorological Department marine products

**B1 inventory row:** 39  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for product definitions and published endpoints; IP/account access and live payloads not tested.

## 1. What this is

This entry covers the actual IMD marine-warning and bulletin products, rather than the API catalogue itself. Products include Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning.

## 2. Evidence reviewed

- IMD's [current API reference](https://api.imd.gov.in/public/api_reference.html) lists the marine endpoints and sample fields.
- The Port Warning endpoint is documented as `/api/v1/portwarning`, with an optional port ID. Its documented fields include port ID/name, issuing centre, issue date and warning text.
- Sea Area Bulletin includes observation date, named sea layer, issuing centre, valid-from time, validity hours, weather, visibility, wind, sea condition and update time.
- Coastal Bulletin includes named coastal layer and similar issue/validity/weather fields. The examples include a South Tamil Nadu coast layer issued by ACWC Chennai.
- IMD's earlier [API documentation PDF](https://mausam.imd.gov.in/imd_latest/contents/api.pdf) describes an IP-whitelisting process. The newer API Management Platform shows registration/login; the actual current authentication and whitelist rules must be confirmed before automation.

## 3. Project fit and coverage

**Primary role:** official Indian marine warnings and coastal/sea-area weather bulletins.  
**Mode:** maritime, with some weather context relevant to coastal road exposure.  
**Geography:** India, with named ports, sea areas and coastal regions.  
**Time behaviour:** short-validity bulletins and event/warning updates; issue time, valid-from, validity duration and update time are distinct and must all be retained.

This is one of the strongest India-relevant candidates because it includes marine products and Chennai-area issuing offices/layers in the documented examples. It can complement PortWatch's aggregate port activity and provide an official warning signal.

## 4. Access, cost and rights

The official API reference documents endpoints, but public documentation does not prove that every user can query them anonymously. Earlier documentation calls for IP whitelisting; the current portal offers account registration. Proper attribution and caching are mentioned in IMD API guidance. Terms for persistence, dashboard display and redistribution need to be confirmed with IMD for the selected products.

No API credentials have been created and no IP-whitelisting request has been made.

## 5. Limitations and risks

- Warning text may be semi-structured and require careful parsing without losing original wording.
- Port ID mapping must be authoritative; names alone are not enough.
- A sea-area bulletin or forecast is not a confirmed port/route closure.
- Validity periods can be short; stale data must expire without being interpreted as a current warning.
- Missing or empty response is not proof that no hazard exists.

## 6. B2 disposition

**Retain as a high-priority India-specific maritime candidate.** It is more directly aligned with the Chennai pilot than global marine products. Actual programmatic access and permitted use remain hard gates before integration.

## 7. Unresolved questions

1. Can a new individual developer account obtain the marine endpoints without institutional IP whitelisting?
2. What exact port IDs map to Chennai and Kamarajar?
3. Do the live payloads include stable IDs, issue/validity times and update/cancellation behaviour?
4. What storage, display, caching and redistribution rights are granted?

## Sources

- [IMD API reference](https://api.imd.gov.in/public/api_reference.html)
- [IMD API Management Platform](https://api.imd.gov.in/public/)
- [IMD API guidance](https://mausam.imd.gov.in/responsive/apis.php)
- [IMD API documentation PDF](https://mausam.imd.gov.in/imd_latest/contents/api.pdf)
- [B1 consolidated matrix, row 39](../../source-screening-stage-b1.md)
