# Stage B source assessment — ACLED Conflict and Disorder Events API

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; account/API access and project-specific rights require confirmation.  
**Source role:** Shared geopolitical and civil-disorder context — conflict, demonstrations and strategic developments.

## 1. What ACLED provides

ACLED (Armed Conflict Location & Event Data) maintains a georeferenced event dataset covering political violence, demonstrations and strategic developments. The main API endpoint returns event-level observations that can be filtered by country, region, dates, event types, actors and location.

Potentially relevant records include:
- protests and demonstrations;
- riots and other disorder events;
- battles and violence against civilians;
- explosions/remote violence;
- strategic developments such as changes in control, arrests, agreements, looting/property destruction and other coded developments.

The exact categories and subcategories are controlled by ACLED's codebook. We must not assume that every strike, transport stoppage, port closure or border restriction will be represented. ACLED is a political-violence and disorder dataset, not a dedicated transport disruption database.

## 2. Why it might help SupplySentry2

ACLED could provide an early contextual signal when unrest or conflict is reported near:
- ports and maritime approaches;
- airports and air cargo hubs;
- railway terminals and freight corridors;
- highways, border crossings and industrial/supplier locations.

Its coordinates and administrative hierarchy permit spatial matching with transport infrastructure. It can complement a transport-specific feed by providing context; it cannot confirm that a road, port, airport, railway or shipment is actually blocked.

### Important maritime feature

The current ACLED event endpoint includes a `maritime_pairs` parameter. Its documentation says that events in international waters are otherwise assigned to the “International waters” region (numeric code 21); setting `maritime_pairs=true` codes those events to the nearest country. This is a useful option for analysing maritime-related events, but it does not turn ACLED into an AIS or vessel-position provider.

## 3. Official access and API

- API getting started: https://acleddata.com/api-documentation/getting-started
- API elements, formats and pagination: https://acleddata.com/api-documentation/elements-acleds-api
- Main ACLED endpoint and field schema: https://acleddata.com/api-documentation/acled-endpoint
- Codebook and methodology: https://acleddata.com/knowledge-base/codebook/
- Current EULA: https://acleddata.com/eula
- Current attribution policy: https://acleddata.com/attributionpolicy
- Terms index: https://acleddata.com/terms-use

Main event endpoint:

`GET https://acleddata.com/api/acled/read`

### Authentication

- A myACLED account is required.
- Cookie-based authentication is described for browser/manual use.
- Programmatic use uses OAuth token authentication.
- The documented OAuth flow posts credentials to `https://acleddata.com/oauth/token`, with `grant_type=password`, `client_id=acled`, and scope `authenticated`.
- The access token is valid for 24 hours; the refresh token is valid for 14 days.
- The access token is passed in the `Authorization: Bearer ...` header.
- Credentials/tokens must remain local and must never be committed or pasted into chat.

The API documentation indicates the core dataset endpoint is used for political-violence, demonstration and strategic-development events. Other endpoints include deleted records and CAST datasets.

## 4. Response formats and schema

Documented machine-readable formats:
- JSON (default);
- CSV;
- XML.

The JSON response includes metadata such as status, count and last update information in addition to returned records.

Important event fields include:
- `event_id_cnty`: stable event identifier;
- `event_date`, `year`, `time_precision`;
- `disorder_type`, `event_type`, `sub_event_type`;
- `actor1`, `actor2`, associated actors and interaction type;
- `country`, `region`, `iso`, `admin1`, `admin2`, `admin3`;
- `location`, `latitude`, `longitude`, `geo_precision`;
- `source`, `source_scale`, `notes`, `fatalities`, `tags`;
- `timestamp`: Unix timestamp indicating when the event was last uploaded to the API.

The API supports many filters, including country, date/year, event/sub-event type, actors, location, administrative division, coordinates, source, tags, fatalities and maritime-pair treatment.

The API returns a dyadic dataset by default (both actors in an event); `export_type=monadic` changes the export shape and can return more rows because events may appear more than once. The selected export type must be held constant during ingestion and deduplication.

## 5. Geographic coverage and location quality

ACLED is designed as a global conflict/event dataset and supports country/region filtering, including South Asia and international waters. Its coverage is not equivalent to a globally uniform sensor network.

Important limitations:
- reported events depend on sources and collection methodology;
- some events are assigned to an administrative area or approximate location;
- `geo_precision` must be retained and interpreted, not discarded;
- `time_precision` indicates uncertainty in the recorded event date;
- an event point does not necessarily identify the exact affected road, terminal, facility or route segment.

For SupplySentry2, a proximity match must be treated as a risk-context association, not proof that an event disrupted nearby transport infrastructure.

## 6. Update frequency and historical depth

- ACLED describes its dataset as a living dataset with updates made weekly.
- The weekly update cadence is stated in its attribution policy, updated 5 November 2026.
- Historical data are available through the API/platform, subject to the account's access terms.
- The API supports event-date and upload-timestamp filtering, enabling incremental retrieval based on records added or updated since a previous collection.
- ACLED's EULA warns that content update frequency depends on source access and other circumstances and that content may not update on a regular cadence or may change without notice.

Therefore, use weekly as the documented normal cadence, not as a guaranteed service-level update promise. It is not a minute-by-minute transport status feed.

## 7. Result limits, pagination and request rate

Documented retrieval controls:
- the default maximum response is 5,000 event rows;
- the `limit` parameter controls the number of returned rows;
- use `with_total=true` to receive total matching count metadata;
- cursor-based pagination is now the recommended method for ordinary exports: begin with `cursor=0`, then use the returned `next_cursor` until it is null;
- for CSV, the next cursor is returned in the `X-Next-Cursor` response header;
- offset pagination was deprecated on 27 October 2026 for non-monadic exports and remains for monadic exports only;
- ACLED's docs say pagination calls do not count toward API rate limits.

**Unknown:** the public current API guide reviewed here does not publish a numerical requests-per-minute/hour/day quota for this endpoint. Do not treat the 5,000-row default as a request quota. Confirm any account-specific throttle or fair-use rule during registration or with ACLED.

## 8. Cost and access eligibility

- ACLED's current EULA (last updated 1 November 2026) grants a royalty-free licence for non-commercial purposes, subject to the EULA, Content Usage Terms and Attribution Policy.
- The EULA requires additional written licensing for certain public-sector and multilateral organisations, and commercial entities require a corporate licence.
- myACLED registration is mandatory. The API guide does not publish a per-call fee or numeric free API quota.
- The royalty-free non-commercial grant should not be misread as permission for unrestricted redistribution, resale or embedding ACLED data in any public application.

For an academic capstone, non-commercial eligibility is plausible but the actual registered licensee and intended use should be stated accurately when creating the account. Student status alone is not a substitute for acceptance of the current terms.

## 9. Licensing issue for our multi-agent design — important blocker

The current EULA contains specific restrictions relevant to SupplySentry2:

- External materials incorporating ACLED data must be transformative and must not allow the underlying dataset to be reverse engineered.
- A dashboard that merely makes ACLED content available is not sufficient.
- Direct access to the licensed content must not be provided to third parties except as allowed for qualifying derivative materials.
- Scraping/crawling the site is prohibited; automated access must use the designated API and applicable rate limits.
- Section 7.1 expressly restricts using the content as training data, embeddings or knowledge-base input for any model/system without ACLED's express prior written consent.
- Section 7.3 requires an AI/LLM/ML system that incorporates or references ACLED content to attribute it and implement technical/contractual controls preventing users from extracting the content.
- The EULA also prohibits use to create a substitute or competing product/service and includes a broad competitive-use restriction.

**Project implication:** ACLED must not be wired into an LLM retrieval store, agent knowledge base, embedding pipeline or training dataset unless ACLED first gives express written consent. Whether a transient, per-request LLM prompt/tool context is permitted is not clear enough from the public wording; obtain written clarification before any such use. A deterministic rule-based spatial/time correlation process may be a different use, but still requires compliance with the current EULA and access terms. Do not assume it is automatically approved.

This is a major feasibility issue, not a minor legal footnote.

## 10. Data-quality and interpretation risks

Strengths:
- event-level records with stable IDs and upload timestamps;
- explicit event taxonomy and actor/context fields;
- coordinates and administrative hierarchy;
- date and geographic precision indicators;
- filters that support incremental, region- and event-specific retrieval;
- global context including international-waters handling.

Risks:
- reported-event coverage and source availability vary by geography;
- event date/location can have uncertainty;
- event classification is ACLED's coding, not a transport authority's closure code;
- demonstrations and violence do not automatically cause a transport disruption;
- weekly updates are too slow for immediate incident response;
- API row pagination does not establish a request-rate quota.

## 11. Complementarity within SupplySentry2

Potential combination:
- ACLED: conflict/protest event and approximate location/time.
- HERE or TomTom: observed road traffic/incident impact.
- Rail/aviation operational feeds: actual service delay or restriction.
- GDACS/USGS/weather: hazard context.

A defensible inference would be: “a reported event occurred near this route in this time window, and another source separately reports a transport disruption.” It would not be defensible to assert causation without additional evidence.

## 12. Practical testing status

**Completed:** reviewed current official API onboarding, authentication, endpoint filters, formats, returned field descriptions, result limits, cursor pagination, weekly update statement, current EULA and attribution policy.

**Not completed:** no myACLED account was created; no credentials or access token were used; no live API payload was retrieved; current numeric request-rate quota and account-specific access entitlements remain unknown.

A later test should be limited to a small, recent, India/South Asia query and a maritime-events query, checking:
- HTTP status and JSON metadata;
- returned event count and next cursor;
- IDs and upload timestamps;
- date/geographic precision;
- null coordinate and notes rates;
- update behaviour across two snapshots.

Do not place ACLED data into the LLM/agent knowledge path during this test. Keep all account credentials and tokens local.

## 13. Provisional assessment

**Provisional fit: useful geopolitical context, but licensing creates a major conditional blocker for the intended multi-agent use.**

ACLED offers meaningful global context and useful geospatial/temporal fields. However, it is not a direct transport disruption feed, it is updated weekly rather than continuously, the exact request quota is not published in the public guide, and its November 2026 EULA imposes specific constraints on AI/LLM use and exposing underlying records.

**Stage B disposition:** retain only as a conditional research candidate. Before any Stage C test that would feed it into an AI agent or knowledge store, obtain written clarification/permission from ACLED. If permission is not granted or the terms prove incompatible, exclude it from the project's operational source set.
