# Stage B source assessment — ReliefWeb Humanitarian Reports and Disasters API

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; a read API `appname` has not been requested and no live data query was performed.  
**Source role:** Cross-modal humanitarian context — situation reports, assessments, disaster records and updates from humanitarian organizations.

## 1. What ReliefWeb provides

ReliefWeb is a humanitarian information service provided by the United Nations Office for the Coordination of Humanitarian Affairs (UN OCHA). Its API provides programmatic access to curated humanitarian information, including:
- **Reports:** situation reports, assessments, maps, infographics, humanitarian updates and related documents;
- **Disasters:** named disaster records, status and grouped reports;
- **Countries:** country reference information and associated content;
- **Sources:** organizations that publish content on ReliefWeb;
- additional resources including jobs, training, blog, topics and taxonomies.

For SupplySentry2, the relevant endpoints are primarily `reports` and `disasters`.

A disaster record groups related humanitarian reports and provides a situational overview. A report is a publication/assessment from a source organization. The API is an aggregator of information from many organizations; it does not mean every observation was independently measured or verified by OCHA.

## 2. Why it could help SupplySentry2

Potential value:
- find situation reports describing flood, cyclone, earthquake, conflict or other crisis impacts;
- discover reports mentioning damaged roads/bridges, ports, airports, railways, warehouses, fuel, border access, logistics bottlenecks or humanitarian supply routes;
- associate reports with a country, disaster record, disaster type, theme and reporting organization;
- provide a source trail to the originating humanitarian organization and original document;
- complement structured hazard feeds such as GDACS, USGS, NASA FIRMS and Copernicus with narrative details about affected infrastructure and access.

Important limitations:
- ReliefWeb is a **humanitarian reporting aggregator**, not a transport operations API.
- A report can be an analysis, situation update, appeal, map, meeting record or other document; not every report contains an operational event.
- It does not provide live vehicle positions, train movements, port calls, flight status or shipment tracking.
- The reports may be descriptive and may be published after an event; the API's real-time availability means new records are available when added, not that the underlying crisis itself is observed in real time.
- OCHA's terms state that ReliefWeb does not guarantee accuracy or completeness of material.
- A report mentioning a road or port does not prove that the road/port is currently closed.

## 3. Official access points

- ReliefWeb: https://reliefweb.int/
- ReliefWeb API documentation: https://apidoc.reliefweb.int/
- Read/Search API: https://apidoc.reliefweb.int/read/
- API resource catalogue: https://apidoc.reliefweb.int/read/resources/
- Reports endpoint guide: https://apidoc.reliefweb.int/read/resources/reports/
- Disasters endpoint guide: https://apidoc.reliefweb.int/read/resources/disasters/
- API response, limits and errors: https://apidoc.reliefweb.int/read/response/
- API FAQ: https://apidoc.reliefweb.int/faq/
- Interactive OpenAPI: https://api.reliefweb.int/v2/swagger/api
- Appname request form is linked from the API documentation home page.
- ReliefWeb Terms & Conditions: https://reliefweb.int/terms-conditions
- ReliefWeb API read endpoint base: https://api.reliefweb.int/v2

## 4. Access method and authentication

### Read/Search API

- HTTPS REST-style API.
- Endpoints accept GET or POST; POST with JSON is recommended for nested filters, queries and facets.
- Every API URL must include a **pre-approved `appname`** query parameter.
- The appname is requested through a short form and reviewed by ReliefWeb; it should combine the organization/project purpose with a unique suffix. ReliefWeb replies by email.
- The appname is required on every request, including POST requests.
- The official docs do not require a separate API key for the Read/Search API.
- Do not use a placeholder appname such as `REPLACE-WITH-APP-NAME` for real calls; it will fail.

### Publish API is different

The Publish API is for organizations listed on ReliefWeb that submit their own reports/jobs/training. It requires separate approval, an API key, provider UUID and headers:
- `X-RW-POST-API-KEY`;
- `X-RW-POST-API-PROVIDER`.

These Publish credentials are **not** needed for ordinary read/search operations and are not a way to obtain extra read access. SupplySentry2 has no reason to use the Publish API for this research.

## 5. Formats, endpoints and response structure

### Format
- **JSON over HTTPS** for API responses.
- GET query parameters or POST with a JSON request body.
- PDF attachments and images may be linked from report records, but those source documents have their own copyright and reuse conditions.
- Report body text may be returned in Markdown (`body`) or HTML (`body-html`) fields, subject to requested profile/fields and applicable terms.

### Main endpoints
- `GET/POST https://api.reliefweb.int/v2/reports?appname=...`
- `GET/POST https://api.reliefweb.int/v2/disasters?appname=...`
- `GET/POST https://api.reliefweb.int/v2/countries?appname=...`
- `GET/POST https://api.reliefweb.int/v2/sources?appname=...`
- Single item: `GET /v2/{resource}/{id|uuid}?appname=...`

The API supports:
- `query` for full-text search;
- `filter` for constraints such as country, date, theme, source and disaster type;
- `sort` for ordering;
- `profile` and `fields.include/exclude` to select returned fields;
- `facets` for counts by country, theme, date and other indexed fields;
- `limit` and `offset` for pagination;
- `preset=analysis` to include archived/expired historical items where relevant.

The default report profile is `minimal`, which returns only the title. Use `profile=list` for fields such as title, URL, created date, status, country and source, or `profile=full` for all fields where permitted. The default response is therefore easy to misread as having very little information unless the profile is set explicitly.

### Useful report fields
- ReliefWeb record ID and UUID;
- title, canonical URL and source/origin URL;
- created, changed and original publication dates;
- primary country and other associated countries (including ISO3);
- associated disaster name/ID/GLIDE identifier and disaster type;
- source organization name, short name, homepage and disclaimer;
- theme(s), content format and language;
- report body text (Markdown/HTML), headline/summary if available;
- file attachments with file ID, filename, MIME type, size, checksum/hash and URL;
- status and metadata.

### Useful disaster fields
- ReliefWeb disaster ID and name;
- GLIDE identifier where available;
- status (alert/current/past/archived);
- event date, record creation date and last-changed date;
- country/primary country;
- disaster type and primary type;
- description and situation profile links/key content.

The exact fields used must be selected by the query. Preserve both `date.original` and `date.created` (plus `date.changed`) because the report publication date, the date ReliefWeb indexed it and a later update are different events.

## 6. Geographic and historical coverage

- Reports cover countries and humanitarian crises globally, depending on submissions and curation.
- The API supports country/ISO3 filters and associated disaster records.
- The FAQ says reports have been posted continuously since **1996**; some UN reports on major disasters from the 1980s are also available.
- The API has data for jobs/training from later start dates, but those resources are not relevant here.
- A disaster record can associate multiple reports over time.

Global coverage does not guarantee that every transport disruption, every country, every local event or every language is represented. The service is humanitarian in scope; routine commercial port delays, isolated carrier problems and normal transport operations may not be reported.

## 7. Update frequency and freshness

ReliefWeb's API FAQ says content is available in real time whenever it is added or updated on ReliefWeb.

This describes when indexed content becomes available through the API, not the frequency at which source organizations publish reports. A humanitarian assessment may be published hours or days after the event it describes; another situation report may be updated later.

For every record, store separately:
- date of the underlying event (when the report states it);
- `date.original` (original publication date);
- `date.created` (ReliefWeb record creation);
- `date.changed` (last update to the ReliefWeb record);
- collector retrieval time.

Do not treat the latest-created report as the latest event. Do not infer incident start time from a report date.

## 8. Rate limits, page size and request quotas

The official **Read/Search API** limits are:
- maximum **1,000 entries per call** (`limit` range 0–1000; default 10);
- maximum **10,000 calls per day**.

Pagination uses `offset`. The response includes:
- `totalCount`: total matches;
- `count`: number returned in the current page;
- `data`: page items;
- navigation links, often including next/previous URLs.

The Read/Search API daily request maximum is separate from the number of entries per call. Use filters, sort and pagination rather than requesting the entire database.

**Do not confuse with Publish limits:** a separate Publish API page documents typical defaults of 50 documents/day and one document/minute. Those limits concern organizations writing/submitting content, not the Read/Search API. We do not need the Publish API.

## 9. Cost and access requirements

- ReliefWeb describes the Read/Search API as available for programmatic use without a paid subscription price in the documentation reviewed.
- An approved appname is mandatory and is reviewed by ReliefWeb.
- The read API does not require the Publish API key/provider credentials.
- The official Read/Search docs publish 10,000 calls/day and 1,000 rows/call.
- No separate paid tier or per-call price was identified for the Read/Search API.

Free programmatic access does not imply free redistribution or unrestricted derivative use of the aggregated content.

## 10. Licensing and content-reuse restrictions — major feasibility issue

The API documentation expressly says API use is governed by ReliefWeb Terms & Conditions, including limits on reuse, and that materials may belong to their original sources.

The current ReliefWeb Terms & Conditions say that users may download and copy materials for **personal, non-commercial use**, but without the right to:
- resell or redistribute the materials;
- compile or create derivative works from them.

The terms also state that:
- materials are provided for informational purposes and "as is";
- ReliefWeb does not guarantee accuracy or completeness;
- ReliefWeb can change/update materials without notice;
- original sources retain rights in their own material and specific restrictions may apply.

This is a significant problem for a system like SupplySentry2 that may store collected material in PostgreSQL, aggregate it, transform it, feed it to agents, or display extracted content to other users. The public terms do not clearly grant permission for those uses. Do not assume that because the API is free and JSON-based, we may compile/derive/redistribute its content.

Before using ReliefWeb in an automated research or multi-agent pipeline, request written clarification from ReliefWeb/OCHA covering:
1. automated retrieval via the read API for a student project;
2. whether limited metadata (ID, title, URL, source, country, dates, theme, disaster ID) may be stored;
3. whether report body text or extracted facts may be processed and retained;
4. whether text may be provided to LLMs/agents for summarization or correlation;
5. whether derived risk assessments may be shown in a project dashboard or paper;
6. how original publisher copyright restrictions apply to attachments and copied content.

Until that permission is clarified, treat the source as **discovery/link-out only**, not an approved store-and-transform dataset.

## 11. Data-quality and interpretation risks

Strengths:
- UN OCHA-supported humanitarian information source;
- current API and structured JSON endpoints for reports and disaster records;
- country, theme, disaster, source, date and language metadata;
- links to original sources and attachments;
- real-time API availability once material is added;
- reports available since 1996 and selected older UN disaster reports;
- useful situation reports and assessments that may describe infrastructure and humanitarian access impacts.

Limitations:
- humanitarian-reporting focus means routine commercial disruptions are not covered;
- reporting coverage and time delay depend on source organizations and the crisis;
- report body text is narrative, variable in detail and language;
- some records are maps, infographics, appeals, job/training content or analysis rather than event reports;
- a report can be revised; original, created and changed timestamps differ;
- OCHA does not guarantee accuracy/completeness;
- original publisher rights can differ;
- terms restrict redistribution, compilation and derivative work, subject to any more specific material terms;
- no transport status, shipment ID, cargo manifest or continuous route feed.

## 12. Complementarity within SupplySentry2

Potential combination:
- GDACS / USGS / NASA / Copernicus: structured hazard or disaster observation/alert;
- ReliefWeb: humanitarian situation reports describing affected communities, infrastructure, access and response context;
- transport-specific feeds: observed traffic/rail/flight/port disruption;
- OSM/UN/LOCODE/airport/port references: infrastructure and geography.

Example: GDACS may record a flood event; ReliefWeb may later publish a situation report describing damaged bridges, affected districts or access constraints; a traffic or rail feed may independently report an operational incident. Those are complementary observations with different publication times and evidence types.

However, licensing may prevent storing or redistributing ReliefWeb content in the way the project would naturally use it. The source should only be included if the permitted-use scope is confirmed.

## 13. Practical testing status

**Completed:** reviewed official API landing page, approved appname requirement, OpenAPI link, Read/Search endpoints, request structure, GET/POST behaviour, JSON response envelope, report/disaster resources and field catalogues, pagination, 1,000-entry per-call limit, 10,000 calls/day quota, update frequency, historical depth, FAQ and current Terms & Conditions.

**Not completed:** no appname was requested; no read API request was made; no report payload/attachment was downloaded or parsed; no original publisher licence was examined for an individual report; no written permission for storage, compilation, LLM processing or redistribution was sought.

A later Stage C test should only proceed after confirming the intended content-reuse scope. For a low-risk connectivity test, request an approved appname, keep it in a local environment variable, make one small read-only request with `profile=list` and a date/country filter, then inspect response fields and headers. Avoid downloading report bodies/attachments until rights are clear.

## 14. Provisional assessment

**Provisional fit: useful humanitarian report discovery and context; licensing is a major conditional blocker for persistent automated use.**

Reasons to keep:
- globally relevant humanitarian report/disaster information;
- free Read/Search API with approved appname;
- real-time index availability, 10,000 calls/day and up to 1,000 rows/call;
- rich country, disaster, date, source, theme and document metadata;
- historical reports since 1996;
- complements structured hazard and transport feeds with narrative context.

Reasons to constrain:
- humanitarian rather than commercial transport focus;
- narrative, delayed and variable content;
- no proof of route/shipment disruption;
- ReliefWeb Terms & Conditions restrict redistribution, compilation and derivative works for personal non-commercial use;
- original publisher rights can add further restrictions;
- storage, LLM/agent processing and dashboard display need written permission.

**Stage B disposition:** retain as a conditional discovery/context candidate. It may be useful to find official/humanitarian reports and link to the original source, but do not make it a core automated source or put its text into the multi-agent pipeline until ReliefWeb confirms the intended reuse rights in writing.
