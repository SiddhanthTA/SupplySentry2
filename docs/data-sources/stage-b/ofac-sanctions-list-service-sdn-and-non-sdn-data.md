# Stage B source assessment — OFAC Sanctions List Service (SDN and Non-SDN data)

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; automated download/API payload tests and reuse-term confirmation remain pending.  
**Source role:** Official US sanctions context for designated people, entities, vessels, aircraft and other restricted parties.

## 1. What OFAC provides

The U.S. Department of the Treasury's Office of Foreign Assets Control (OFAC) publishes the **Sanctions List Service (SLS)**. Its principal data products are:

- **Specially Designated Nationals and Blocked Persons (SDN) List**;
- **Consolidated Non-SDN Sanctions List**, which combines several separate non-SDN sanctions lists;
- customized datasets selected by sanctions list and/or sanctions program;
- archived published delta/change files.

The SDN list includes designated individuals, companies, groups and other entities. OFAC's official page explicitly says it also lists maritime vessels and aircraft blocked by OFAC. The consolidated non-SDN dataset includes, among others, the SSI, FSE, PLC, CAPTA, NS-MBS and NS-CMIC lists.

The content can contain identifying names, aliases, addresses, identifiers and program/list information. The SDN data formats use a unique numeric UID for each primary list entry, and UIDs link entries to their addresses, aliases and other identifiers. Advanced XML provides additional structured metadata, including richer alias/name-part information and the ability to represent multiple character sets.

## 2. Why this might help SupplySentry2

Potential relevance:
- identify a listed vessel appearing in a maritime movement feed;
- flag a carrier, vessel owner/operator, supplier or business name that may need sanctions-risk review;
- identify entities subject to particular OFAC sanctions programs;
- provide context for geopolitical/trade-risk analysis when a named party or vessel is associated with a logistics event.

Important limitations:
- OFAC is a **US sanctions authority**, not a global consolidated register of every country's sanctions.
- It is not a live transport-event feed and does not tell us whether a shipment, route, port or airport is delayed.
- A name resemblance is not a confirmed sanctions match.
- A listed entity is not automatically a reason to conclude that every route or shipment involving a similarly named party is prohibited.

OFAC itself explains that programs differ: some impose blocking sanctions, some impose narrower restrictions, and program-specific rules, exceptions and authorizations matter. Its own guidance warns users to distinguish valid matches from false positives and to review the applicable program.

## 3. Official access points

- OFAC Sanctions List Service landing page: https://ofac.treasury.gov/sanctions-list-service
- SLS application: https://sanctionslist.ofac.treas.gov/Home/index.html
- SDN list: https://ofac.treasury.gov/sdn-list
- Consolidated Non-SDN list: https://ofac.treasury.gov/consolidated-sanctions-list-non-sdn-lists/
- Additional sanctions lists and SLS API reference: https://ofac.treasury.gov/other-ofac-sanctions-lists/
- Official formats/download FAQs: https://ofac.treasury.gov/faqs/topic/1641
- Current SLS technical notice on redirects/User-Agent: https://ofac.treasury.gov/sdn-list-data-formats-data-schemas/ofac-technical-actions-in-reverse-chronological-order/20240516_44/
- Advanced sanctions-data standard FAQ: https://ofac.treasury.gov/sdn-list-data-formats-data-schemas/frequently-asked-questions-on-advanced-sanctions-list-standard/
- Recent actions: https://ofac.treasury.gov/recent-actions
- OFAC program/country information: https://ofac.treasury.gov/sanctions-programs-and-country-information
- OFAC general sanctions FAQ: https://ofac.treasury.gov/faqs/topic/1501

OFAC says the SLS is now its primary public application for delivering sanctions-list files and data. The public-facing page states that custom data can be retrieved through the SLS user interface or an API. The exact API operation/schema is not fully documented in the static public pages reviewed here, so do not assume that SLS is a general-purpose sanctions-screening API.

## 4. Access method and endpoint behaviour

### Machine-readable file downloads

OFAC publishes list files through the SLS service. OFAC's 16 May 2024 technical notice documents the export path pattern:

`https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/{FILE_NAME.EXTENSION}`

The notice records that legacy Treasury URLs redirect to the SLS-hosted file location. It also states that the SLS host requires a `User-Agent` HTTP request header; automated requests without that header can receive HTTP 403. This requirement matters for Python `requests`, PowerShell/.NET and other HTTP clients.

The exact current filenames should be read from the live SLS interface/current official file links rather than hardcoded on the basis of an old example. The SLS offers legacy and advanced-format files.

### SLS API

The OFAC Additional Sanctions Lists page says custom dataset retrieval is available through an API as well as the SLS interface. However, the reviewed OFAC public page does not provide a complete, stable, public endpoint schema, query parameter reference, authentication description or numeric request quota for the API.

Therefore, for this feasibility review:
- **known:** SLS supports an API for custom dataset retrieval;
- **known:** public machine-readable file exports are supported;
- **not established:** full public API route/schema, key/token requirement, query limits and endpoint-specific service guarantees.

### Not the same as the Sanctions List Search tool

OFAC explicitly says its fuzzy Sanctions List Search application is intended for individual manual searches and should **not** be used by automated systems that continuously perform searches. Automated software should use the structured XML/CSV/PIP/DEL/FF files instead.

## 5. Data formats and schema

Officially documented machine-readable formats include:
- XML;
- advanced XML based on an international sanctions-data standard;
- CSV;
- fixed-width (FF) and other delimited formats;
- additional list products such as PIP/DEL are referenced in OFAC's FAQ material.

Human-readable PDF and text versions are also published, but they are not preferred for normal ingestion.

The advanced XML format:
- contains the core sanctions-list data also present in the regular XML;
- adds richer metadata useful for international operations;
- supports multiple languages and character sets;
- can break non-Western names into separate name parts;
- can mark government-issued identification data as legitimate or fraudulent;
- is updated at the same time as OFAC's other list products.

The legacy XML and CSV files remain supported; advanced XML does not replace them.

Data design notes:
- a numeric UID is assigned to each primary entry within a given list system;
- UIDs link primary records to addresses, aliases and other identifier records;
- entry, alias, address and identifier records are intended to fit a relational data model;
- program/list tags and sanctions-type details should be preserved rather than reduced to a single generic “sanctioned” boolean.

The exact XML/XSD or CSV specification must be downloaded and inspected before parser development.

## 6. Geographic and entity coverage

- OFAC administers US economic sanctions targeting specified jurisdictions/regions and activities around the world.
- The lists include designated people and companies located throughout the world, as well as vessel and aircraft designations.
- The SDN list and Non-SDN lists contain different kinds of restrictions; some entities may appear on more than one list.
- The 50 Percent Rule and certain blocked property categories mean that absence of an entity's exact name from the SDN list is not necessarily proof that no sanctions apply.

This is not a global all-jurisdiction sanctions dataset. It does not consolidate the UN, EU, UK, Indian or every other authority's sanctions regimes.

## 7. Update cadence and historical changes

- OFAC list updates are event-driven and can be sporadic; OFAC explicitly advises that it updates lists at an increasing pace and tells institutions to decide their download schedule based on their own risk assessment.
- There is no fixed daily/weekly schedule stated for all lists.
- The advanced XML files are updated at the same time as the other list products.
- OFAC provides delta files and an archive of published changes. Its FAQ recommends that database administrators refresh from the comprehensive current list files to ensure their database is current, rather than depending only on incremental deltas.
- Recent Actions and archived delta files provide a way to inspect changes. The current search tool itself does not provide historical entries that have since been removed; archives are separate.

For SupplySentry2, a list snapshot plus a recorded retrieval timestamp/version/hash would be needed for reproducibility. A change feed can supplement, but should not replace, periodic full-file reconciliation.

## 8. Cost, authentication and usage limits

- OFAC presents the list files and SLS as public data-distribution products; the official pages reviewed do not list a subscription fee.
- No API key or account requirement is specified for the public file-download path in the official notices reviewed.
- The SLS export host requires a User-Agent header to avoid a documented 403 condition.
- No numeric public request-per-minute, requests-per-day or monthly download quota was found in the official materials reviewed.
- The public static documentation does not provide a stable numeric API rate limit or an SLA for the custom-dataset API.

Do not turn “no published numeric quota found” into “unlimited requests.” A sensible feasibility test should fetch a list file once, record its size/hash/date, and avoid repeated full downloads.

## 9. Licensing, legal interpretation and reuse

The OFAC pages reviewed establish that the data are publicly distributed for compliance use, but I did **not** find a clear blanket CC BY or equivalent open-data licence for the SLS list files in the public documentation reviewed. Public download availability should not be treated as proof of unrestricted redistribution. Confirm the current OFAC website/data terms and any relevant US Government works/publication conditions before republishing raw list data or offering a public API.

More importantly, sanctions have legal consequences and the lists are not self-interpreting:
- SDN list entries are generally blocking designations, subject to applicable regulations and authorizations;
- non-SDN lists may impose narrower non-blocking restrictions or sector-specific constraints;
- some persons/property can be blocked under rules even when an exact name is not separately present on the SDN list;
- the legal effect depends on the relevant program, nexus, ownership/control rules, exemptions and licenses.

SupplySentry2 must not present an automated string match as a legal determination, compliance clearance, or definitive instruction to block/reject a shipment.

## 10. Data quality and operational caveats

Strengths:
- official primary-source list maintained by the US Treasury;
- both SDN and non-SDN data products;
- explicit maritime vessel and aircraft entries in the SDN list;
- XML/advanced XML/CSV structured formats;
- UIDs and relational linkage across primary records, aliases, addresses and identifiers;
- current full files and archived delta/change data;
- program/list metadata can distinguish different restrictions.

Limitations:
- only US-administered sanctions; not a global regime aggregator;
- changes can occur at irregular intervals;
- matching names requires entity resolution, aliases and identifiers, not exact string comparison alone;
- a list match is not a finding that a specific consignment is affected;
- data do not describe operational disruptions, routes, delays, inventory, shipments or supplier capacity;
- full legal meaning must be interpreted from the relevant sanctions program and current regulations;
- machine-readable data parser must handle aliases, multiple addresses, Unicode and differing legacy/advanced schemas.

## 11. Complementarity within SupplySentry2

Potential combinations:
- OFAC vessel designation + AIS vessel-position source: check whether a tracked vessel identity/name/IMO number appears in the sanctions dataset. A verified identity match is stronger than name-only matching.
- OFAC entity designation + company/supplier information: flag a possible sanctions relationship for further review, preserving match evidence and uncertainty.
- OFAC designation + UN/EU/UK/India sanctions sources: create a multi-jurisdiction context view, while keeping each authority's rules and list provenance separate.
- OFAC list changes + news/official announcements: provide an explanation of why a supplier, vessel or counterparty may have become higher risk.

This source complements maritime tracking and trade/supplier context. It does not replace transport incident feeds or a dedicated global sanctions aggregator.

## 12. Practical testing status

**Completed:** reviewed current official SLS overview, SDN and Non-SDN list descriptions, available formats, advanced XML features, UID/link structure, automated-download FAQ, delta/archive availability, SLS API existence, official User-Agent requirement, and OFAC guidance on different sanctions types.

**Not completed:** no live SLS file was fetched or parsed in this hosted runtime. A local Python `requests` test attempted the documented export host with a User-Agent but DNS resolution failed in the hosted container before an HTTP request could be made. This is a local research-environment network limitation, not evidence that OFAC's host is down. No SLS API key/token test or rate-limit test was possible.

A later PowerShell/Python test should:
1. use the current official download link or confirmed current SLS export filename;
2. include a descriptive `User-Agent` header;
3. record HTTP status, content type, Last-Modified/ETag if returned, byte count and SHA-256;
4. parse XML/CSV and count primary entries, aliases, addresses and vessel/aircraft records;
5. validate schema and unique UIDs;
6. compare the downloaded file's date/hash with OFAC's current listing and delta archive;
7. never use the interactive Sanctions List Search screen as a polling API.

No access token or credentials should be placed in chat or GitHub.

## 13. Provisional assessment

**Provisional fit: useful optional sanctions-context source, especially for maritime vessel and counterparty risk; not an operational disruption source.**

Reasons to keep:
- authoritative US sanctions list distribution;
- explicit vessel and aircraft entries;
- machine-readable XML/CSV and richer advanced XML;
- stable UIDs and linked aliases/addresses;
- SLS provides current complete files and archived delta data;
- public download product with no subscription fee shown.

Reasons to constrain:
- US-specific rather than globally comprehensive;
- no publicly verified numeric API rate limit or complete custom API schema;
- User-Agent required for the export host;
- update cadence is irregular/event-driven;
- licence/redistribution conditions need explicit review;
- legal effect and true-match determination are context-specific.

**Stage B disposition:** retain as a supporting, optional sanctions reference candidate. It may earn a place if the project includes vessel/supplier/counterparty screening. Do not treat it as a core transport feed, and do not present automatic name matches as legal conclusions.
