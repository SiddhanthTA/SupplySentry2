# Stage C — IMD Marine Products Access Preflight

**Research date:** 2026-12-25  
**Branch:** `phase-2/source-feasibility`  
**Source role:** Official Indian marine warnings and sea/coastal forecast bulletins  
**Transport mode:** Maritime  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Status:** **DOCUMENTATION PREFLIGHT COMPLETE; SAMPLE REQUEST BLOCKED PENDING PROVIDER ACCESS CLARIFICATION**

## 1. Purpose and project fit

IMD's marine products could contribute official port warnings and marine forecast context for Indian port approaches and coastal/sea areas. This is potentially complementary to Open-Meteo Marine's model-based grid forecast and IPA's dated port berth/anchorage snapshots: IMD publishes warning/bulletin products, while IPA reports port-side aggregate vessel counts. An IMD warning or bulletin is not proof that a port, route or shipment is disrupted.

## 2. Current official v1 API reference

The current IMD API reference lists the following documented marine routes:

| Product | Documented route | Fields shown in current reference |
|---|---|---|
| Port Warning | `https://api.imd.gov.in/api/v1/portwarning` (optional `?id=PortId`) | Port ID, port name, issuing office (CWC/ACWC), issue date and warning text |
| Sea Area Bulletin | `https://api.imd.gov.in/api/v1/seabulletin` (optional `?id=...`) | Observation date, sea-area layer, issuing office, valid-from time, validity, warning, wind, synoptic situation, weather, visibility, sea condition, parts and update time |
| Coastal Bulletin | `https://api.imd.gov.in/api/v1/coastalbulletin` | Observation date, coastal layer, issuing office, valid-from time, validity, warning, wind, weather, visibility, sea condition, port signal and update time |

The current Coastal Bulletin example names `South Tamilnadu coast` and `ACWC CHENNAI`, which is geographically encouraging for the pilot, but this sample in the public reference is historical documentation, not evidence of current endpoint coverage or freshness. The Port Warning reference describes a port ID but does not provide a current port-ID lookup in the material inspected.

## 3. Access preflight findings

- The current official [IMD API Management Platform](https://api.imd.gov.in/public/) describes itself as a unified gateway for real-time observations, forecasts, warnings and specialized bulletins. Its public landing page exposes Register, Login and Explore APIs navigation.
- The current [API reference](https://api.imd.gov.in/public/api_reference.html) documents the three `/api/v1/` marine routes and example fields. The inspected reference does not specify whether those routes require an account, API key, bearer token, session, IP allow-listing or other entitlement. It also does not publish a request quota or a clear storage/display/redistribution licence for these products.
- The [registration page](https://api.imd.gov.in/public/register.php) presents a user registration form with CAPTCHA and identity/contact fields. It says registrations for government organizations must use an official government-domain email. This does not establish whether an individual student or non-government academic project is eligible for the required API access; do not create an account or infer eligibility from the form alone.
- The current [contact page](https://api.imd.gov.in/public/contact.php) directs users to IMD for API access and portal support.
- An older IMD API manual dated 31 March 2023 documents legacy PHP routes such as `port_wx_api.php`, `seaarea_bulletin_api.php` and `coastal_bulletin_api.php`, and explicitly says the caller's public IP must be provided for whitelisting. These are not the current `/api/v1/` paths. Do **not** assume that the older IP-whitelist rule either applies to or has been removed from the newer v1 routes.

### Access decision

**No endpoint request was made.** The public documentation is enough to establish candidate route names and likely data fields, but it is not enough to establish an authorized access path for this project. Do not probe the v1 URLs anonymously, register an account, submit a public IP, or attempt to reuse the legacy PHP URLs until IMD clarifies the current route's access requirements and permitted use.

Questions requiring provider clarification:

1. Do the current `/api/v1/` marine routes require registration, an API key/token, session authentication, IP allow-listing or a product-specific approval?
2. Can an individual student or non-government academic project obtain access, and what registration category/eligibility applies?
3. Are Port Warning, Sea Area Bulletin and Coastal Bulletin all available under the same entitlement? Is there an official port-ID or sea-area mapping?
4. What are the request limits, expected update cadence and recommended polling interval?
5. What are the conditions for automated retrieval, local/persistent storage, derived analysis, dashboard display, attribution and redistribution?
6. What timezone convention applies to observation, issue, valid-from, validity and update-time fields?

## 4. Bounded validation plan after access is confirmed

Only after IMD confirms the access method and the project is authorized:

- Make at most one initial request to each of the three documented v1 endpoints (maximum three requests in the first sample); do not retry failures or call legacy PHP routes.
- Record the exact route, access method (without recording secrets), status, content type, response bytes, duration, retrieval timestamp and any provider request ID.
- Check whether records include Chennai, Kamarajar/Ennore and relevant Tamil Nadu coastal/sea-area layers. Do not guess port IDs; use only an official mapping or documented all-record endpoint.
- Validate field presence, data types, nulls, duplicate IDs, issue/observation times, validity windows, update times, and any provider-defined timezone. Keep retrieval time distinct from source issue and validity times.
- Preserve bulletin and warning text as source facts. Do not classify a warning as an actual port closure or shipment disruption without corroboration.
- Review terms and attribution separately. Successful HTTP responses do not clear permission for recurring polling, retention or public display.

Do not create a recurring downloader, source connector, database table or production integration as part of this Stage C test.

## 5. Stage C disposition

**`DOCUMENTATION_VERIFIED`; access preflight completed; endpoint testing not run.** The current v1 route names and sample schemas are documented, but provider clarification is required before an authorized request can be made. This is an access/terms blocker, not a technical failure and not a source rejection.

## 6. Official references

1. [IMD Official Data Access Portal](https://api.imd.gov.in/public/)
2. [Current IMD API Reference](https://api.imd.gov.in/public/api_reference.html)
3. [IMD API Registration](https://api.imd.gov.in/public/register.php)
4. [IMD API Contact / Support](https://api.imd.gov.in/public/contact.php)
5. [Legacy IMD API Documentation, 31 March 2023](https://mausam.imd.gov.in/imd_latest/contents/api.pdf) — legacy PHP routes only; its public-IP whitelisting instruction must not be generalized to current v1 routes.