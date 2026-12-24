# Stage B source assessment — ICAO API Data Service 2.0

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; individual API catalogue, quota details and sample payload need account-level inspection.  
**Source role:** Aviation reference, safety and performance datasets — not a confirmed real-time flight-tracking feed.

## 1. What the service provides

ICAO's API Data Service contains raw data collected and processed from national aviation authorities, ICAO Member States, international organisations and NGOs. The current ICAO API Data Service 2.0 page advertises more than 50 APIs and reference datasets.

Officially highlighted reference datasets include:
- ICAO airport codes (DOC 7910 Location Indicators);
- airline/operator codes (DOC 8585);
- aircraft type designators (DOC 8643).

ICAO also says the service contains aviation performance metrics and aviation safety data. The service is described as covering six aviation data areas, but the public page does not expose a complete text list of the six categories in the extracted page content.

The platform offers API queries and downloadable datasets. It is not demonstrated by the public overview to be a universal current flight-position or airline flight-status service. Each individual API must be inspected before claiming it provides a disruption event, NOTAM, flight movement or delay feed.

## 2. Official access and service URLs

- Current ICAO API Data Service 2.0: https://dataservices.icao.int/
- Current ICAO service overview: https://www.icao.int/api-data-service-2
- ICAO Data Products overview: https://www.icao.int/cdi/icao-data-products
- API samples: https://www.icao.int/api-data-samples
- Terms and Conditions for API Data Service: https://www.icao.int/sites/default/files/Aviation-API-Data-Service/Documents/User-Terms-and-Condtions-for-ICAO-API-Data-Service-APIs-LEB_FINAL_13.04.21.pdf
- Contact for full datasets/unlimited access/licensing: ICAO Business Development, `ICAOAPI@icao.int`.

The API Data Service 2.0 portal provides a place to enter an API key, make trial calls and activate purchased booster-pack calls. The service also offers downloadable datasets through the portal.

## 3. Authentication and account access

- An ICAO API key is required for every API query or dataset download.
- Registration currently includes **100 free trial calls** according to the current API Data Service 2.0 page.
- After trial calls are used, a user must purchase/activate a booster pack or arrange another subscription type.
- The older ICAO API Data Service page still displays 25 trial calls and more than 20 APIs. The current v2 page says 100 trial calls and more than 50 APIs. Use the current API Data Service 2.0 figures for new evaluation, and treat the older page as stale/legacy.
- A paid subscription may require a separate licensing agreement depending on the API purchase.

No account or API key was created for this assessment.

## 4. Formats and API mechanics

The official overview states:
- API queries are supported;
- downloadable dataset packages are supported;
- output formats include **CSV and JSON**;
- current reference-document datasets can be downloaded as Excel or JSON for some full-data-set packages.

The public overview does not publish a common REST endpoint, authentication header format, pagination schema, response envelope, query parameter model or per-API request size for every API. Those details must be obtained from the API catalogue/interactive service after registration.

Do not assume all 50+ APIs share a uniform schema or update schedule. Each API needs its own field and usage assessment.

## 5. Geographic coverage

The source material is assembled from aviation authorities and ICAO Member States, as well as international organisations and NGOs. Several highlighted reference code datasets are designed for international aviation use.

However, the public overview does not publish a complete geography/market coverage matrix for every one of the 50+ APIs. Some datasets may be global, while others may be restricted to particular countries, regions, years or participating authorities. Check the metadata/sample for each dataset.

## 6. Update frequency and historical depth

ICAO describes more than 50 APIs as continuously updated. The same page says unlimited-call plans are intended for users who need the latest data as it is refreshed in the system.

This is a service-level marketing description, not a per-API refresh SLA. The reviewed public page does not specify:
- update interval for each API;
- historical start date and coverage per dataset;
- whether an API returns only current/latest data or full records;
- whether snapshots or versioned history are retained.

The reference documents DOC 7910/8585/8643 have editions/updates of their own. Their version history must be assessed separately.

## 7. Pricing and usage limits

Current public information:
- 100 free calls on registration;
- four booster-pack sizes, offering up to 40,000 calls, can be used across the 50+ APIs;
- full data-set packages let a purchaser choose one API and obtain all its data, with Excel or JSON options for the datasets described;
- an unlimited-call plan is available for organic integration, with inquiries directed to ICAO Business Development.

What remains unknown:
- current price of each booster-pack size;
- exact package sizes below/at the advertised 40k maximum;
- per-endpoint/page/record definition of one call;
- any hidden concurrency or technical rate limits;
- full-data-set download and unlimited-integration prices;
- whether a particular selected API has special licence pricing.

The public current product page does not expose a complete price table. An old 2025/2026 catalogue PDF contains historical booster-pack figures, but it is not safe to use those as current prices. Obtain current checkout pricing or an ICAO quote before considering paid use.

## 8. Licence, storage and redistribution

The accessible ICAO API Data Service Terms and Conditions PDF (published 2021) contains important restrictions:
- permitted use is stated as **non-commercial and within the subscriber's organisation**;
- subscribers may not sell, sublicense or make the APIs/service available to unauthorised persons;
- copying or distribution to unauthorised persons is restricted;
- publishing any part of the service/APIs requires ICAO's prior written authorisation;
- ICAO or third-party licensors retain intellectual-property rights;
- ICAO may modify, limit, suspend or discontinue service/API access;
- the service is supplied "as is" without warranty that the data are complete, accurate or fit for a particular purpose.

The current service page also warns that some API purchases may require a separate licensing agreement. A student project must therefore not assume that free trial calls permit placing ICAO raw data or API output on a public GitHub repository, open dashboard or public demo. Confirm explicitly whether the intended academic group/team access and persistent storage are permitted; get written permission for public display or distribution.

This is a significant feasibility issue, even if the technical API works.

## 9. Reliability and data quality

Strengths:
- official intergovernmental aviation body;
- authoritative airport, airline and aircraft code datasets;
- API and downloadable dataset access;
- CSV and JSON formats;
- current service claims more than 50 continuously updated APIs;
- free 100-call evaluation allowance.

Risks:
- the public service page does not give field-level completeness/accuracy metrics or a product SLA;
- 2021 terms say no warranties on currency, accuracy or quality;
- data are compiled from different authorities and providers, so update cadence and completeness may vary;
- the catalogue must be searched API by API to find a dataset that contributes actual disruption or flight-operation evidence;
- restrictive non-commercial/within-organisation terms may constrain storage and public demo;
- current paid plan pricing and exact rate limits are not published on the overview page.

## 10. Complementarity within SupplySentry2

Potential use:
- standardise airport, airline and aircraft identifiers;
- enrich flight or airport records from another operational source;
- provide historical/statistical context for aviation safety/performance;
- provide selected data metrics if one of the 50+ APIs directly addresses an identified project need.

Limitations:
- not yet proven to provide current flight status, delay/cancellation events, or NOTAM data in a way suitable for the project;
- static reference codes are not transport disruption events;
- performance/statistical indicators are different from near-real-time operations;
- licensing may prevent redistribution to public demo viewers.

The project should not add ICAO merely because it is authoritative. It needs a clearly identified API whose fields complement flight-status/NOTAM/weather data, and a permissible data-use arrangement.

## 11. Practical testing status and next step

**Completed:** reviewed the current ICAO API Data Service 2.0 page, the public overview, the API portal entry point, current trial/plan descriptions, file formats, and the published API service terms.

**Not completed:** no ICAO account was registered; no API key was issued; no endpoint catalogue was browsed inside an authenticated session; no request or data download was tested; no selected API, update frequency or payload schema was validated.

A later evaluation would need to:
1. inspect the six data-area catalogue and list concrete API names;
2. shortlist only APIs that fill a real missing field in the project;
3. register for the 100-call trial only when there is a specific dataset to test;
4. inspect current booster pricing and the call-count definition;
5. make a low-volume sample query and preserve a sanitised schema;
6. confirm whether academic use, team access, PostgreSQL storage and public dashboard display are allowed under the current terms.

## Additional NOTAM-specific caveat discovered during Stage B

The ICAO API Data Service sample catalogue includes entries labelled Realtime NOTAMs and Stored NOTAMs. However, an ICAO Asia/Pacific regional working paper (AAITF/21-WP/07, presented 19–22 May 2026) explicitly states that, although the ICAO API Data Service remained operational, its NOTAM database had **not been updated since late 2025**. The paper says the 2026 APAC NOTAM analysis therefore relied on NOTAM checklists issued by States/Administrations rather than that database.

This finding applies specifically to the ICAO NOTAM database and must not be generalised to every ICAO API. It does, however, mean that the existence of a "Realtime NOTAMs" sample entry is not proof of a functioning current feed. Do not select ICAO as a live NOTAM source unless a fresh authenticated query demonstrates current data and the update stream has resumed. The licensing restrictions described above remain a separate blocker.

**Official evidence:** [ICAO AAITF/21-WP/07, 19–22 May 2026](https://www.icao.int/sites/default/files/APAC/Meetings/2026/2026%20AAITF21/03-Working%20Papers/WP07%20NOTAM%20Proliferation%20Analysis.pdf) (section 2.2, page 2).

## 13. Provisional assessment

**Provisional fit: useful aviation reference/statistics catalogue, but not yet a proven core operational-disruption source.**

Strengths:
- official international aviation source;
- global aviation reference-code potential;
- CSV/JSON and downloadable package options;
- 100 free test calls in current service;
- broad service catalog and continuously updated APIs.

Limitations:
- API key and subscription required;
- no complete current public pricing/rate-limit details;
- individual APIs vary and no chosen disruption feed has been verified;
- restrictive non-commercial/within-organisation licence language;
- public reuse and dashboard display need prior written permission;
- not established as a live flight-tracking/status service.

**Stage B disposition:** do not select as a core live flight-disruption source yet. Keep only as a conditional reference/statistics candidate. An individual ICAO API should be assessed only if the later flight-source comparison identifies a specific gap it can fill and ICAO confirms the intended academic/data-display use.
