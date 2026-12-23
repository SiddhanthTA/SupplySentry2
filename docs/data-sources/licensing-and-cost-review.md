# Licensing, Authentication and Cost Review — Initial Pass

**Checked:** 2026-12-23  
**Important:** this is an engineering research summary, not legal advice. A publicly reachable URL is not a licence to bulk copy, store, redistribute or commercially use data.

## 1. Decision principles

Before integration, establish separately:
1. Whether an endpoint can be accessed without credentials.
2. Whether a free tier allows the intended request volume.
3. Whether the underlying data may be stored, transformed, displayed, redistributed or used in commercial contexts.
4. Whether the API provider's service terms differ from the underlying data licence.
5. Whether third-party data embedded in a provider response has its own restrictions.

Do not treat “free to query” as “free to republish”. Record source attribution and licence metadata for every source observation.

## 2. Initial access and rights matrix

| Source | Authentication / free access | Published quota or cost information | Licence / use concerns | Current action |
|---|---|---|---|---|
| GDACS | Public API documentation and event feeds; anonymous access pending local test | GDACS says API data are free; no numeric quota found in the reviewed quickstart | Quickstart requests acknowledgement as “Global Disaster Awareness and Coordination System, GDACS”; follow the linked disclaimer/terms before bulk storage or redistribution | Test small public query; no bulk download |
| Open-Meteo Marine | Free API requires no key for non-commercial use | Free tier: up to 10,000 calls/day, 5,000/hour, 600/minute; paid plans support commercial usage and higher quotas | API data is CC BY 4.0 with attribution; free API service terms restrict free endpoint use to non-commercial purposes. Data licence and API service terms are distinct | Suitable for non-commercial research prototype if terms and attribution are observed; commercial deployment requires plan |
| IMF PortWatch | ArcGIS layer metadata is public; daily table query test pending | Public query access observed in documentation research; no fee/quota commitment established | Dataset licence, redistribution rights, retention and third-party/AIS-derived data conditions still need explicit review | Small sample query only; do not bulk mirror until rights reviewed |
| IMD | Official API catalogue visible; new API auth behaviour unverified | Older API guidance refers to IP whitelisting; current v1 access requirements not established | Official API terms and reuse/redistribution conditions not yet confirmed | Test unauthenticated current v1 endpoint once; do not send passwords/secrets |
| NGA WPI / MSI | Public ArcGIS service metadata and MSI products visible | No subscription price established in this review | Confirm dataset-specific reuse and redistribution terms; U.S. government source does not automatically settle all embedded third-party rights or all foreign-jurisdiction issues | Use reference data only after terms check |
| UKMTO | Official website/public notices available; legacy API endpoint not officially documented in this review | No API quota or price established | Need obtain confirmation for machine access, data reuse and public redistribution | Do not make legacy endpoint a production dependency yet |
| SeaRoute | Open-source project/code available | Self-hosted library route calculation; no service quota when run locally | Audit project code and upstream network-data licence before redistributing generated results or derived datasets | Prefer local reproducible use after licence review |
| OpenStreetMap | Public map data and query ecosystem | Public Overpass instances have fair-use/technical limits; regional extracts or self-hosting avoid dependence on shared instance | ODbL attribution required; share-alike obligations can apply to a derived database. Tile/API service policies are separate from data licence | Use with attribution; assess whether project database is a produced/derivative database before distribution |
| HERE Traffic | Developer account and API key required | Public docs say create free account/API key; precise traffic-product free quota and current pricing not established in this pass | Review HERE platform agreement, permitted storage/cache, derived data, display attribution, and commercial-use terms | Do not create key until source comparison justifies it |
| TomTom Traffic | Developer account/API key required | Current published freemium quota: 2,500 Traffic Incidents calls/month and 20,000 Traffic Flow segment calls/month. Requests are blocked after quota exhaustion on freemium tier | Review product-specific terms, display attribution, cache/storage duration and derived-data use before use | Attractive low-volume trial candidate; no key/subscription created |
| UK National Highways | Developer registration and subscription key | Quota/service tier depends on portal subscription; exact current cost/limit not confirmed | Terms tied to National Highways developer portal and data product | Optional country-specific test only |
| AviationWeather.gov | Public documented API; no API key listed for standard data requests | 100 requests/minute; most endpoints cap a request at 400 items; 30-day query history | U.S. government/NWS open-data positioning applies to NWS products; check product-specific third-party material. Respect rate limit and custom User-Agent guidance | Strong no-key air-weather test candidate |
| AAI Central Aeronautical Data Access Portal | Register and obtain administrator approval; no anonymous API access described | No public API price or rate quota published | Portal is intended for aviation stakeholders; research/automated extraction and redistribution rights are not established by the public page. Ask AAI for eligibility, terms and any machine interface | Do not automate or scrape the login portal; request written access clarification |
| FAA SWIM SFDPS | Authorized-consumer access through FAA SWIM/NEMS/NESG onboarding | No public self-service/free quota or price established | Access controlled by FAA agreements/security process; US NAS scope. Review participant and data-use terms | Defer unless academic eligibility is confirmed |
| FlightAware AeroAPI | API key/account; Personal tier has no monthly minimum | Per-query result-set pricing; Personal tier currently states up to US$5 free usage credit/month, 10 result sets/min; Standard monthly minimum US$100, Premium US$1,000 | Personal tier permits personal/academic derivative storage and distribution only; excludes business use and B2B/B2C commercialization. Standard covers business/B2C but not B2B; Premium includes B2B. Personal has no uptime guarantee | Best bounded academic flight-status trial candidate, subject to account approval and academic-use fit |
| Cirium Sky API Flight Status | Developer account/API authorization | Current Sky API evaluation quota and pricing not verified; commercial terms need confirmation. The 30-day/20,000-lifetime offer is shown on a legacy FlightStats portal page that says it is being replaced | Current Sky terms and endpoint entitlements must be checked in Developer Studio; some flight-status feed/airport/alert features may have plan restrictions | Optional trial alternative only after current terms are confirmed; no account or paid plan created |
| FAA NOTAM FNS-NDS | FAA Agreement Portal registration and dataset/service signup required | No public free operational API tier or price established | Service/data agreement required; scope is U.S. National Airspace System | Defer pending eligibility and agreement review |
| EUROCONTROL EAD | EAD Basic public viewer; EAD Pro/MyEAD system-to-system access requires data-user agreement | Fees/royalties may apply according to service and use | EAD Basic is limited and explicitly not for operational use; Pro access and redistribution governed by agreement | Defer until project needs global NOTAM and terms are clear |
| OpenSky Network | Account/OAuth2 for API use | Account-dependent quotas; no guaranteed anonymous service | Current terms restrict data to non-profit research/education under approved access. Commercial use needs written licence. Operational REST API use, including a live automated system, requires prior written agreement even for a non-profit | Do not integrate into live system without written approval; research-only evaluation only if permission is granted |
| USGS Earthquake Feeds | Public GeoJSON summaries; no key for standard summary feed | Frequent public feed; no fee/paid tier published for summary products | Most USGS-authored data is U.S. public domain; credit USGS. Check third-party graphics/material separately and consider cross-border legal context | Strong initial event-feed candidate; cite source |
| NOAA Marine Cadastre / AccessAIS | Public portal and historic vessel traffic downloads; no user authentication described for public data page | Download/order workflow; no per-record API charge found in reviewed page | AccessAIS says CC0 1.0; 2026 InPort metadata separately states use constraint “For coastal and ocean planning”. Resolve applicable product terms before redistribution or broad commercial use | Historical U.S.-area AIS benchmark only; retain metadata and credit USCG/NOAA |
| Global Fishing Watch | Account registration and API token required | No commercial API access; free/non-commercial research use subject to terms | API documentation says APIs are available only for non-commercial purposes; read the licence and attribution requirements before any use | Defer; not representative of commercial freight fleet |
| NASA FIRMS | Free MAP_KEY requested by email | 5,000 transactions per 10-minute interval; longer windows may consume multiple transactions | NASA/USGS product-specific data citations and product caveats must be followed; do not infer licence from the key being free | Defer key request until first-stage candidates pass |
| NOAA HURDAT2 / Storm Events | Public downloads | Public historical datasets; no API fee identified | U.S. federal data generally public domain; give NOAA/NHC/NCEI credit and check third-party elements or specific product notices | Strong historical benchmark candidates |
| Copernicus EMS / GloFAS / GFM | Public activation metadata and many products; GloFAS downloads may require registered Early Warning Data Store access; selected products are restricted | Generally free/open service data; no per-call price established here | CEMS can restrict products for security or third-party rights. Follow exact product terms and source acknowledgement, such as “Generated using Copernicus Emergency Management Service information [Year]”; verify registration and redistribution rights per product | Retain activation/product IDs, acquisition/processing time and quality metadata; review exact product terms before redistribution |
| EM-DAT | Registration required | Non-commercial access is free; commercial access requires annual paid subscription; updates weekly | Archive datasets use CC BY-NC-ND 4.0; do not redistribute or publish derivatives without checking terms | Research reference only after registration and terms review |
| Google News RSS | No API key seen in common RSS URL pattern; not a formally documented Google developer API in this review | No published quota/uptime commitment established | Google News RSS interface terms and underlying article copyright are not a clear grant to store/redistribute full article content | Secondary discovery only; retain minimal metadata/link, avoid article scraping |
| GDELT DOC 2.0 | Public documented API | Current operational quota/limit was not verified in this pass; past project experiments saw 429 responses | Review current GDELT data terms and publisher article rights separately. Search-result metadata is not a licence to republish full text | Secondary discovery; rate-controlled small tests only |
| World Bank CPPI / LPI | Public report/data portal | Free public downloads are presented; no per-query charge identified | Check report/data reuse and attribution requirements on the specific release | Historical benchmark, not live feed |
| Eurostat maritime transport | Public statistics and download/API ecosystem | Public statistical data access | Use Eurostat citation and release metadata; check dataset reuse notice | Historical benchmark |
| UN Comtrade | Public preview without key; registered free API key for higher access | Public no-key preview up to 500 rows; free account up to 100,000 rows/request, 500 calls/day and 1 request/second according to current subscription page | Check Comtrade terms, attribution and limitations for data redistribution and derived outputs | Useful aggregated trade context, not shipment-level data |

## 3. Particularly important distinctions

### Open-Meteo

Two separate rules apply:
- The data licence is CC BY 4.0, which permits sharing and adaptation with attribution.
- The free API service terms restrict use of the free API to non-commercial purposes and state request limits.

Therefore, CC BY 4.0 on the data does not by itself authorise commercial use of the free API service. For a commercial deployment, select an appropriate paid plan or self-hosting approach and re-check terms.

### OpenStreetMap

The ODbL applies to the database. Attribution is required, and share-alike obligations can apply if a database is produced from or derived from OSM. Whether our own company network database is legally a derivative database depends on what OSM data is extracted and how it is combined. Keep OSM-derived network extracts separate and seek legal review before distributing a combined database.

The public Overpass API is a shared infrastructure service; its usage limits are operational policy, not the ODbL data licence.

### OpenSky

The current OpenSky agreement is unusually restrictive for our intended product:
- Access is licensed for approved non-profit research and education.
- Commercial/for-profit use requires written permission.
- Use of the REST API in an operational live product or automated system requires a prior written agreement, even for non-profit organisations.

Therefore, do not assume a student academic prototype can automatically integrate OpenSky into a live demo just because an account can query it.

### Google News and GDELT

The ability to read a public feed or search API does not permit republishing the underlying publisher's article. Store only the minimum lawful metadata needed for discovery and provenance (for example title, publisher, URL and publication timestamp) unless a separate licence grants more.

## 4. Secrets and account-handling rules

- Never commit API keys, passwords, OAuth tokens or session cookies.
- Keep local keys in an ignored .env file or a proper secret manager after approval.
- Use environment variable names and placeholder examples in documentation, not real values.
- Never paste a secret into chat, GitHub issues, commits, screenshots or test output.
- Do not create a subscription, provide payment details, or trigger a billable API plan without explicit approval.
- Do not exceed a free quota to test the limit; stop on HTTP 429 and respect Retry-After guidance.
- For this Phase 2 research, prefer public anonymous endpoints and a few one-off requests.

## 5. Pending legal/access decisions

Before APPROVED_FOR_INTEGRATION:
1. Confirm source-specific licence/version and whether academic/commercial use is permitted.
2. Confirm storage, caching, historical retention and public display rights.
3. Confirm whether raw payloads may be retained, or only normalized fields and links.
4. Confirm attribution format and placement.
5. Confirm geographic restrictions and whether the provider has third-party supplied data.
6. Confirm API quotas, fair-use policy and rate-limit response behaviour.
7. Record evidence date and a link to the exact terms version.
8. Obtain written permission where required.

No legal/usage review is complete for the whole shortlist. Unknown terms remain unknown and must not be treated as permission.
