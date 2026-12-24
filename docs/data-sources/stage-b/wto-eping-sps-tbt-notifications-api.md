# Stage B source assessment: WTO ePing SPS & TBT Notifications API

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_VERIFIED; API key creation, authenticated API call, official OpenAPI schema/quota and export parsing remain pending.  
**Source role:** Global product-regulation and market-access context — sanitary/phytosanitary (SPS) and technical-barrier-to-trade (TBT) notifications.

## 1. What ePing provides

The WTO ePing SPS&TBT Platform records notifications submitted by WTO Members about draft or changed product requirements under the WTO SPS and TBT Agreements. It also provides related trade-concern discussions, Member profiles and contact details for national enquiry points and notification authorities.

SPS notifications can cover food safety, animal and plant health, testing, inspection, certification and approval procedures, quarantine treatments, sampling, risk assessment, packaging and labelling requirements directly related to food safety.

TBT notifications can cover technical product regulations and specifications, product performance, quality or safety requirements, labelling, packaging, conformity-assessment procedures and certification.

These measures can change whether a product can be sold, imported or exported into a market, or what testing/certification a trader needs to complete. They are different from tariffs, quotas and outright import/export bans.

The WTO Data Portal describes four ePing information components:
1. SPS notifications.
2. TBT notifications.
3. Specific trade concerns (STCs), including Members raising/supporting a concern, dates, statements, related notifications/documents and status.
4. Member profiles, enquiry-point/notification-authority contact details and HS/ICS classification.

**API scope distinction:** the official WTO API description says the ePing REST API returns SPS and TBT notifications. It does not establish that the API exposes every forum message, STC, uploaded committee document or member-profile feature on the web platform. Treat those as separate capabilities unless the API reference confirms their endpoints.

## 2. SupplySentry2 relevance

This is a product/regulatory signal, not a transport-status feed.

Potential relevance:
- identify a proposed food-safety, chemical, material, labelling, testing or certification requirement affecting a product market;
- discover regulations that may require a supplier to change a product, process, certificate or documentation;
- match notifications to HS codes and/or International Classification for Standards (ICS) codes;
- track proposed adoption date, proposed entry-into-force date and comment deadline;
- identify which Members and products are affected;
- add context to trade and supplier risk where compliance requirements may delay market access.

This may matter when monitoring batteries, chemicals, metals, electrical equipment, vehicles or other regulated goods, depending on the project's selected materials and HS/ICS mapping.

Limitations:
- does not report shipment delays, cargo holds, customs seizures, transport closures, stock shortages or supplier shutdowns;
- covers notifications of relevant measures, not every regulation enacted by every Member;
- not every notification includes HS/ICS codes;
- a notification can describe a proposed draft, an emergency measure, a revision, an addendum or a corrigendum;
- it is not safe to treat every record as a regulation already in force.

## 3. Complementarity with other SupplySentry2 sources

| Source | Main question answered |
|---|---|
| WTO QR | Is there a notified quantitative restriction, prohibition or licensing measure for a product? |
| DGFT India | What Indian import/export policy condition or notification applies to an ITC(HS) product code? |
| ePing | Is a WTO Member proposing or notifying a product standard, health/safety, labelling, testing or conformity requirement? |
| UN Comtrade / TRADESTAT | What historical trade flows, values or quantities are recorded? |
| Transport feeds | Is there an actual road, rail, air or maritime movement disruption? |

These sources should not be merged into one generic "trade restriction" label. A draft product regulation is not a quota; a notified TBT requirement is not a port closure; and neither proves a named shipment was stopped.

## 4. Official access points

- ePing platform: https://eping.wto.org/en
- Search notifications: https://eping.wto.org/en/Search
- Registration and email-alert preferences: https://eping.wto.org/en/Account/Registration
- About ePing: https://eping.wto.org/en/About
- ePing terms, disclaimer and copyright: https://eping.wto.org/en/CopyrightsAndDisclaimer
- WTO Data Portal dataset: https://data.wto.org/dataset/ext_eping
- WTO API Developer Portal: https://apiportal.wto.org/
- Official API list: https://apiportal.wto.org/apis
- WTO TBT notification obligations: https://www.wto.org/english/tratop_e/tbt_e/tbt_notifications_e.htm
- WTO TBT technical information: https://www.wto.org/english/tratop_e/tbt_e/tbt_info_e.htm
- WTO SPS transparency module: https://www.wto.org/english/tratop_e/sps_e/sps_agreement_cbt_e/c3s4p1_e.htm

## 5. Access method and API availability

### Public web platform

The ePing search page provides filters for:
- area: SPS, TBT or both;
- free-text search;
- notification document symbol;
- notifying Member;
- distribution-date range;
- notification type;
- HS codes and ICS codes;
- objectives and, for SPS, Secretariat-assigned keywords;
- comment period open;
- new information added to the international forum;
- official comments/replies, unofficial translations and other attachments;
- association with a trade concern.

The results table displays notifying Member, notification symbol/title, circulation date and (where present) comment deadline, and products covered. The platform exposes an "Export search results" function, but the public documentation reviewed does not specify the exact export file type, maximum number of rows or export limits.

Registration is required for a user account to configure personalized product/market filters and email alerts. The registration page lets a user select product text, HS codes, ICS codes and export markets; it offers daily, weekly or no email alerts. It warns that not all notifications have HS/ICS codes and product names/spellings vary. If no product or export market is selected, the platform says the user can receive all notifications.

### Official REST API

The official WTO API Developer Portal lists ePing as a REST API and describes it as returning SPS and TBT notifications available on the ePing website, allowing external systems to search programmatically.

The WTO API portal says developers can sign up for an API key and start consuming APIs, and that access is free. No numeric ePing-specific rate quota or fully rendered public operation reference was retrievable in this research pass.

### API route/schema clue: secondary evidence only

A Go client published on pkg.go.dev on 4 November 2026 describes an ePing API service with:
- GET /notifications/search;
- GET /members;
- query filters for language, domain ID (TBT/SPS), notification symbol, distribution date from/to, Member IDs, HS, ICS, free text, page and pageSize;
- page default 1, pageSize default 20, maximum pageSize 100;
- a JSON result wrapper with items, currentPage, pageSize and totalCount.

This is an independent implementation, not an official WTO API contract. It is useful corroboration of the likely interface, but the exact base URL, current parameter rules, authentication header, response schema and limits must be confirmed from the authenticated WTO API documentation before integration.

## 6. Data formats and likely response fields

### Officially identified formats
- ePing Data Portal metadata lists HTML and API.
- The interactive website is HTML.
- The REST API is described as REST. JSON-shaped fields are visible in an independent Go client, but the official API's response media type has not been confirmed in the public material retrieved here.
- Notification documents and supplements are linked as separate files; formats vary by submitting Member and notification type. Do not assume a single universal attachment format.
- The portal's export function is available, but its exact CSV/XLSX format and limits are not documented in the material reviewed.

### Fields in the notification model

The independent Go client, which says its data types follow the WTO published schema, lists fields such as:
- record ID, notification area, notification type;
- distribution date and comment-deadline date;
- document symbol and ordered symbol;
- notifying Member and Member code;
- title and description;
- free-text product description;
- HS code list and ICS code list;
- keywords and SPS keywords;
- objectives;
- affected countries/regions and trading partners;
- references to Codex Alimentarius, World Organisation for Animal Health and International Plant Protection Convention;
- trade-facilitating-measure indication and conformity-to-standard fields;
- flags for technical regulation, conformity-assessment procedure and emergency status;
- Document Online link and notified-document link;
- proposed adoption date, proposed entry-into-force date and publication date;
- explanatory text when dates are to be determined or entry into force is linked to a six-month interval.

The search UI also shows notification categories including regular notifications, revisions, addenda, corrigenda, emergency SPS notifications, translation supplements, recognition of equivalence, statements of implementation, agreements between Members and acceptance/withdrawal of the TBT Code of Good Practice.

**Schema caveat:** the field names above are derived from an independent Go client, not directly from a retrieved official OpenAPI specification. Verify the official schema and sample payload before writing a parser.

## 7. Product classification and search quality

- ePing uses both Harmonized System (HS) product codes and International Classification for Standards (ICS) codes.
- Members may submit an HS code under different HS versions (for example, HS 2022, HS 2017 or HS 2012).
- ePing says its search uses HS 2022 and maps older HS versions to help find matching notifications.
- The table's HS/ICS fields can include codes provided in the notification and codes assigned by the WTO Secretariat to improve search.
- Secretariat-assigned HS codes use HS 2022; Secretariat-assigned ICS codes use ICS Version 2.
- Not all notifications contain HS or ICS codes, and product wording/spelling varies. The registration page recommends combining product-text searches with HS and/or ICS code filters. Its criteria are cumulative/OR-like: results can match any selected product text or code.

For SupplySentry2, keep the notification's original product description and original HS/ICS references, plus the code/version assigned by the Secretariat. Do not use one HS code as the only discovery method.

## 8. Geographic and temporal coverage

- WTO Data Portal metadata states global Member coverage.
- The same metadata lists temporal coverage 1995-present.
- Languages listed by the Data Portal are English, French and Spanish.
- Records are submitted by WTO Members through the WTO notification process. The number of notifications and product coverage differ substantially between Members and sectors; global coverage does not guarantee every product regulation is notified.

**Historical-depth caveat:** the Data Portal's current metadata says 1995-present, but an older ePing user guide describes the then-current ePing search database as containing notifications circulated in the previous three years and directs users to the separate SPS IMS/TBT IMS for older notifications. The current platform may have migrated/imported historical records, but full 1995-present coverage should be checked through the current API and/or legacy IMS before relying on it for a long historical backtest.

## 9. Update frequency and notification timing

The Data Portal metadata says Last Updated: Daily and Data Update Frequency: Ad hoc. These are not contradictory if interpreted correctly: platform metadata may be refreshed daily, while notifications are added when Members submit/circulate them. There is no fixed hourly or daily schedule for every Member's notifications.

Important notification lifecycle rules:
- TBT notifications generally concern draft technical regulations/conformity-assessment procedures with significant effect on trade and not based on a relevant international standard. WTO guidance says drafts should, if possible, be notified about 60 days before formal adoption so other Members can comment.
- SPS notifications should be made when a complete draft is available and comments can still be considered. WTO guidance normally recommends at least 60 calendar days for comments, with exceptions for trade-facilitating measures or measures substantially the same as international standards.
- Urgent SPS problems may be notified using an emergency format, including cases where the measure cannot wait for the usual advance process.
- A notification may therefore describe a proposed regulation, an emergency measure, or a later revision/addendum/corrigendum. The actual national instrument and effective date must be examined before labeling a rule as currently in force.

A current indexed TBT search example showed notifications distributed on 17 December 2026, including Australia's proposed new-vehicle efficiency standard review and Japan's milk-products regulation, with comment deadlines of 15 February 2027. This demonstrates current platform content, but it does not establish a guaranteed publication SLA.

## 10. Cost, authentication and limits

- Public ePing search and email-alert service are described as free.
- ePing user registration is required for saved filters/personalized email alerts.
- The WTO Developer Portal says its API key signup and API access are free.
- The API is listed as REST.
- No numeric ePing-specific requests/second, requests/hour, daily/monthly quota or maximum data-volume limit was verified in this pass.
- The Standard product quota published for the separate QR API (10 calls/second and 10,000 calls/hour) must **not** be transferred to ePing without evidence that the same plan/limits apply.
- The independent client suggests pageSize max 100, but this too must be confirmed through the current official ePing API reference.
- The current authenticated API reference and API key should be inspected before a real Stage C test. The exact header name and key scope are not established in this report.

## 11. Licensing, terms and redistribution

The ePing terms page states:
- platform text/materials are for informative purposes and have no official or legal status in the form displayed;
- the site and its contents are copyright of the International Trade Centre, the United Nations and the WTO;
- the Parties encourage broad dissemination, particularly for educational purposes;
- unrestricted official WTO documents and legal texts are free for public use;
- other materials/publications may be reproduced for non-commercial purposes with attribution to the Parties and informing them;
- commercial use requires written permission.

The terms also say registered-user personal data is treated under the WTO Privacy Policy and may be shared with registered administrators covering the user's country/territory.

This is not an explicit blanket CC BY/CC0 licence for all ePing API responses or attached documents. Do not assume unrestricted retention or public redistribution of all notification texts/attachments. Check the actual record's source document, applicable rights and API terms before storing or republishing raw files. For academic research, use attribution and preserve official source links, but obtain clarification before publishing bulk notification contents through a public API/dashboard.

The platform's disclaimer means an ePing summary should be treated as a discovery/monitoring record, not the legal instrument itself. Obtain and review the notified national regulation or official publication before making a legal/policy claim.

## 12. Data quality and interpretation risks

Strengths:
- global Member coverage and long listed temporal period;
- direct connection to product/HS/ICS references;
- search filters by Member, date, notification symbol, type, objective and product;
- includes proposed adoption/effective dates and comment deadlines in the notification schema;
- captures revisions, addenda and corrigenda, which matter for tracking rule changes;
- can provide early notice before a proposed regulation enters into force;
- links to the notified document and WTO Document Online.

Limitations:
- notification obligations do not capture every regulation or every measure; criteria include significant trade effect and international-standard conditions;
- emergency notifications may be issued after or near the measure's adoption;
- records can be drafts/proposed and are not automatically in force;
- missing HS/ICS fields and variations in product text can cause false negatives;
- code mapping across HS editions must be preserved;
- notification summary may not contain all operative legal detail;
- ePing terms disclaim official/legal status for the site display;
- precise API rate limit and current schema are not independently verified;
- full 1995-present API history needs testing;
- bulk reuse/redistribution rights are not a straightforward open-data licence.

## 13. Practical testing status

**Completed:** reviewed current ePing search UI and filter types; registration and daily/weekly alert preferences; about page; official WTO API directory; WTO Data Portal metadata (HTML/API, global, 1995-present, daily platform update, ad hoc notification frequency); current TBT indexed records dated 17 December 2026; WTO SPS/TBT notification rules; ePing terms/copyright; and the independent Go client's described API paths, filters, record fields and pagination.

**Not completed:** no WTO API key was created; no authenticated REST call or JSON response was retrieved; no official API quota was confirmed; export file type/limits were not established; no historical completeness test was performed; no API data retention/redistribution permission was obtained. During this research pass the web rendering of the search UI displayed a temporary "Search is temporarily unavailable" message, but the search index returned current recent notification results. This is not evidence that the ePing service itself is down.

A later Stage C test should:
1. create a free WTO Developer Portal API key and inspect the current ePing API product/subscription reference;
2. confirm the actual base URL, API-key header, request parameters, page/pageSize limits and rate/quota policy;
3. make one small search for an India notification and one HS/ICS product query;
4. inspect JSON content type, total count, currentPage, pageSize, notification IDs, document symbols, type, distribution date, deadline, HS/ICS fields, proposed effective date and document links;
5. compare the record with the ePing web UI and the underlying national regulation;
6. test whether old records before the current platform migration are accessible;
7. download one result export and establish CSV/XLSX format and maximum rows;
8. retain only data allowed under the actual API and attached-document terms.

Never commit the API key or paste it into chat.

## 14. Provisional assessment

**Provisional fit: useful product-regulation and market-access context source; supporting source, not a core transport feed.**

Reasons to keep:
- fills a gap left by QR (SPS/TBT requirements rather than quantitative restrictions);
- global Member coverage and product/HS/ICS search;
- notification lifecycle fields, product coverage and comment deadlines;
- free platform, free API-key signup and documented REST API;
- current notifications and daily/weekly email alerts;
- complements DGFT, WTO QR, UN Comtrade and transport feeds.

Reasons to constrain:
- no fixed notification schedule and incomplete notification coverage by nature;
- measures can be drafts or emergencies, not necessarily current law;
- no ePing-specific numeric API quota verified;
- current endpoint/schema detail came partly from an independent client, not the official API reference;
- history and export format need testing;
- reuse rights are not a simple open-data licence;
- not evidence of an actual shipment or transport disruption.

**Stage B disposition:** retain as a medium-priority supporting regulatory-context candidate. It is more relevant when the project tracks product categories whose market access depends on health, safety, technical, testing or certification requirements. It should not be a core live-disruption source. Compare it with DGFT and WTO QR at Stage D to determine whether the combination adds distinct value for the project's actual product/material scope.
