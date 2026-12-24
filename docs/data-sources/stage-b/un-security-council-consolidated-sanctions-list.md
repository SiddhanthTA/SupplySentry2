# Stage B source assessment — UN Security Council Consolidated Sanctions List

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; XML download parsing and reuse-term confirmation remain pending.  
**Source role:** International sanctions context for listed individuals, entities and groups under UN Security Council measures.

## 1. What this source provides

The United Nations Security Council Consolidated List combines individuals and entities subject to measures imposed by Security Council sanctions committees. The list is intended to make the names and identifying information easier to find in one consolidated file.

It is **not one single sanctions regime**. Each listing belongs to a specific Security Council sanctions committee/regime, and the measures applicable to a listed name differ by regime. Member States are required to implement the measures specific to each listed name as described by the relevant committee.

The UN page, at the time of review, reported:
- 733 individuals;
- 274 entities and other groups;
- last updated **22 December 2026**.

Counts can change as committees list, amend or delist parties.

## 2. SupplySentry2 relevance

Potential uses:
- provide an international sanctions-context dataset for named suppliers, companies, vessel operators or counterparties;
- compare a vessel name, company or party from another source with a UN-listed entity;
- add sanctions-related context to geopolitical and trade-risk observations;
- correlate dated listings/amendments with a transport or trade event.

Limitations:
- this is not a transport operations feed;
- it does not provide route closure, vessel movement, train delay, flight cancellation or shipment status;
- it only covers measures imposed by UN Security Council committees, not every national or regional sanctions regime;
- a name similarity is not a confirmed identity match;
- the specific legal measures and exemptions must be checked against the responsible committee and applicable national implementation.

## 3. Official access points

- UN Security Council Consolidated List: https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list
- Alphabetical XML file: https://scsanctions.un.org/resources/xml/en/name/consolidated.xml
- List by permanent reference number: available through the same official list page.
- List of changes/updates: https://main.un.org/securitycouncil/en/content/list-updates-unsc-consolidated-list
- Security Council homepage (Download, List Updates, RSS and RSS instructions): https://main.un.org/securitycouncil/en
- Individual sanctions committee pages and measures: linked from the Consolidated List and Security Council sanctions area.
- UN Secretariat contact for sanctions lists: sc-sanctionslists@un.org

## 4. Access method and data formats

The official Consolidated List page provides:
- **XML** for machine processing;
- **HTML** for browser reading;
- **PDF** for offline/human reference.

The XML is a direct downloadable document. No general-purpose REST API is documented on the Consolidated List page. Treat this as a versioned XML-file source, not as a query API.

The page includes a separate UN search application and links to mailing-list subscription. The update register is a human-readable list of changes. The homepage also provides RSS and instructions for the list updates. The RSS feed can be evaluated as a lightweight notification mechanism, but the XML file should remain the authoritative current snapshot used for reconciliation.

The official page does not specify an API key, OAuth flow or account requirement for downloading the XML file. Public download links are presented directly. A subscription form exists for update notifications, but it is not a prerequisite stated for public list access.

## 5. Schema and useful fields

The UN page documents fields for individuals and entities.

### Individuals
- permanent reference number, which identifies the relevant sanctions regime;
- four separate name fields (Name 1–4);
- name in original script;
- title and official designation/position;
- date and place of birth;
- good-quality aliases and low-quality aliases (distinguished by their identification value);
- nationality;
- passport/travel-document number;
- national identification number;
- addresses;
- date listed and amendment dates;
- other identifying information.

### Entities
- permanent reference number;
- entity name and acronyms;
- original-script name;
- aliases (also known as) and former names (formerly known as);
- addresses/locations where the entity is registered, domiciled or has offices;
- date listed and amendment dates;
- other identifying information.

The UN states that missing information can be represented by `na` (not available). Preserve these as missing/unknown rather than as literal positive values.

The XML file should be inspected for exact element names, nesting, repeated alias/address fields, and how it records individual sanctions measures before designing a parser. The prose schema above is taken from the official field explanations, not a successful XML parse in this session.

## 6. Geographic and legal scope

The list covers people and entities subject to measures imposed by the UN Security Council's sanctions committees. It is international in scope, but it does not represent all sanctions adopted by individual countries, the EU, the US, the UK or other regional authorities.

The Consolidated List page explicitly cautions that the inclusion of names in one consolidated list does not imply that the same regime or listing criteria apply to every person/entity. It directs Member States to implement the measures specific to each listed name as described on the related committee's site.

For SupplySentry2, store the committee/regime identifier and the relevant measures rather than flattening every record to a single `sanctioned=true` flag.

## 7. Update frequency and historical changes

- The consolidated list is updated following changes made by the respective sanctions committees.
- The latest page version observed during this assessment was updated **22 December 2026**.
- The public update register records dates, sanctions list/regime, permanent reference numbers, update type (listing, amendment or delisting), number of entries affected and a link to the notification.
- The Security Council homepage links to RSS and RSS instructions for list updates.
- A mailing-list subscription form is also present on the Consolidated List page.
- No guaranteed fixed update interval (hourly/daily/weekly) is stated. Treat it as event-driven.

This change history is particularly useful because sanctions entries can be amended or removed. An ingestion process should preserve the list version/retrieval time and track amendments/delistings, not only append new names.

## 8. Usage limits, pricing and authentication

- The current XML/HTML/PDF files are publicly linked from the UN Security Council page.
- No paid subscription or API key is indicated as a requirement for the public XML download.
- No numerical request-per-minute, requests-per-day or monthly download quota was found in the official materials reviewed.
- No API rate limit applies to a documented API because no general-purpose REST API is documented for this list.
- The RSS and mailing-list subscription options are for update notification, not a separate priced data product in the material reviewed.

Do not infer that the XML host permits unlimited high-frequency polling. A reasonable design would read the update notice/RSS and periodically reconcile against the current complete XML snapshot.

## 9. Licensing and redistribution

The official pages reviewed explain publication, access and Member State implementation, but I did **not** find an explicit CC BY, CC0 or equivalent open-data licence for the consolidated list file in the material reviewed.

Public availability and a downloadable XML file do not by themselves establish unrestricted redistribution rights. Before mirroring the file, republishing raw records, or serving the dataset from a public SupplySentry2 API/dashboard, check the current UN website/data terms or obtain clarification from the Secretariat. Preserve source attribution, source URL, retrieval timestamp and version in any permitted use.

## 10. Separate maritime vessel list: important coverage gap

The UN's **1718 Designated Vessels List** is maintained separately and is explicitly not part of the Consolidated List. It concerns vessel-related measures under the DPRK sanctions regime, including port-entry prohibitions and asset-freeze measures in specified circumstances.

The separate document includes fields such as:
- vessel name and alternative names;
- IMO number;
- MMSI in some records;
- flag, call sign and vessel type in some records;
- date of designation;
- other information;
- columns identifying the relevant measure/resolution.

The PDF retrieved during this assessment is titled as the 1718 Designated Vessels List and its filename indicates a 4 June 2020 version. Many listed entries refer to events/designations from 2017–2018. Its currentness must therefore be verified before using it operationally. It is a separate source/product and should receive its own assessment if we decide to include UN vessel restrictions in the maritime component.

Official page: https://main.un.org/securitycouncil/en/sanctions/1718/materials/1718-Designated-Vessels-List

## 11. Complementarity within SupplySentry2

Potential combination:
- UN list: international Security Council sanctions status and identifying data;
- OFAC: US sanctions status and more extensive US list coverage, including its own vessel and aircraft entries;
- AIS/vessel data: current vessel identity/position;
- supplier/company reference data: counterparty matching;
- news and official notices: context behind a listing or amendment.

UN and OFAC overlap only partially. Neither should be described as a global all-sanctions database. Their regime identifiers and measures must remain separate. A vessel or company match should use identifiers such as IMO numbers, permanent reference numbers, aliases and other evidence wherever available, not name-only matching.

## 12. Practical testing status

**Completed:** reviewed the current UN Consolidated List page, last-updated date and reported entry count; official XML/HTML/PDF access options; documented individual/entity fields; missing-value convention; update register and its dated listing/amendment/delisting records; homepage RSS links; and the separate 1718 vessel-list page/PDF.

**Not completed:** no XML file was successfully downloaded or parsed in the hosted research environment. A Python `requests` test to the official XML URL failed at DNS resolution before any HTTP response was received. This is a research-environment network limitation, not evidence that the UN XML endpoint is unavailable. The RSS feed has not been parsed, and no formal download-rate or reuse licence was confirmed.

For a later local test:
1. use the exact official XML URL above with a normal descriptive User-Agent;
2. record HTTP status, content type, byte count, last-modified/ETag if provided and SHA-256;
3. parse XML and count individual and entity entries;
4. validate permanent reference numbers, aliases, original scripts and measure references;
5. compare the XML's version/update date with the UN page's last-updated date;
6. inspect the update register/RSS for listing, amendment and delisting events;
7. separately inspect the 1718 vessel PDF and verify its newest official version before using it.

## 13. Provisional assessment

**Provisional fit: useful international sanctions reference candidate; not a transport-disruption source.**

Reasons to keep:
- UN Security Council authority and international/member-state implementation context;
- public XML plus HTML and PDF versions;
- structured individual/entity identifiers, aliases, original-script names and addresses;
- dated update register with listing, amendment and delisting history;
- RSS and mailing-list update notifications;
- complements rather than duplicates the US-specific OFAC list.

Reasons to constrain:
- not all national/regional sanctions regimes;
- no documented general-purpose REST API or numeric request quota;
- fixed update schedule not stated;
- no explicit open-data redistribution licence identified in the reviewed pages;
- separate 1718 designated-vessels document is not included in the main consolidated list and appears old;
- a name match is not a legal decision or confirmed transport disruption.

**Stage B disposition:** retain as a supporting international sanctions reference candidate, particularly if the project will correlate listed companies or counterparties with transport/trade observations. It should not be a core operational source by itself. Assess the separate 1718 vessel list independently, and compare the UN list with OFAC before deciding whether both belong in the minimum source set.
