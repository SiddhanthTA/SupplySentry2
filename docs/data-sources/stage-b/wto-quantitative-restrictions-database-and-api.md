# Stage B source assessment — WTO Quantitative Restrictions (QR) Database and API

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; API authentication/response schema and workbook download still need a local authenticated test.  
**Source role:** Global product-level trade-policy restrictions — import/export prohibitions, quotas, non-automatic licensing and related measures.

## 1. What the source provides

The WTO Quantitative Restrictions (QR) Database compiles notifications from WTO Members about import/export prohibitions and other quantitative restrictions. It is much narrower than the broader Trade Monitoring Database (TMDB), but it is more directly relevant when we need to know whether a product or product category is subject to a notified import/export restriction.

The QR portal supports searches by:
- reporting Member;
- notification status;
- product description and Harmonized System (HS) code;
- effective-from and effective-to dates;
- type of measure;
- WTO justification;
- notification/period and other filters.

The database's public interface showed 2,422 records at the time of this review. Individual records can include:
- reporting Member and notification reference;
- notification date and biennial reporting period;
- general description of the restriction;
- in-force start and end/termination dates;
- national legal basis and administrative mechanism;
- affected HS tariff lines and product descriptions;
- HS version used;
- WTO legal justification;
- non-WTO commitments and affected/non-affected partners where provided;
- type/symbol of reported restriction and links to official notification documents.

The WTO FAQ says the information is included **if notified**. Not every field is necessarily populated for every measure.

## 2. Types of restrictions represented

The notification system uses measure symbols including:
- `P`: prohibition;
- `CP`: prohibition except under defined conditions;
- `GQ`: global quota;
- `GQC`: global quota allocated by country;
- `BQ`: bilateral quota;
- `NAL`: non-automatic licensing;
- `STR`: quantitative restriction through state-trading operations;
- `MXR`: mixing regulation;
- `MPR`: minimum price triggering a quantitative restriction;
- `VER`: voluntary export restraint.

Suffixes can indicate export (`X`) and seasonal (`S`) measures. One notification may describe more than one type of restriction.

The database does **not** cover all non-tariff measures. The QR Decision excludes:
- sanitary and phytosanitary (SPS) measures;
- technical barriers to trade (TBT);
- automatic import licensing;
- tariff-rate quotas (TRQs);
- export taxes.

These categories require other WTO datasets or national sources. Do not describe the QR database as a complete global import/export restriction register.

## 3. Why this matters to SupplySentry2

Potential use:
- identify a notified restriction affecting a watched material or product;
- match HS product codes to materials or components that the project tracks;
- connect the restricting Member, partner and affected product with trade-flow data (for example UN Comtrade) and transport-route observations;
- identify whether a restriction is import-side, export-side, seasonal, temporary, quota-based, a prohibition or a licensing requirement;
- provide the underlying legal instrument/notification as evidence for later validation.

Example: if a country notifies an export prohibition for an HS product group used in battery components, the system could flag a potential supply-side policy risk. If the product is shipped from that country through a particular port/airport/rail/road corridor, transport data can add route exposure context.

Limitations:
- a QR is a trade-policy measure, not proof that the product is unavailable, a shipment was stopped, or a transport route is blocked;
- it does not identify a particular supplier, company contract, consignment, inventory or stock level;
- the measure may apply to specific origins, destinations, products, dates, exemptions or conditions, all of which must be preserved;
- a notification may arrive after the measure entered into force.

## 4. Official access points

- WTO QR Database: https://qr.wto.org/en
- Search records: https://qr.wto.org/en/qrs
- Notifications and reporting-cycle explanation: https://qr.wto.org/en/notifications
- About and definitions: https://qr.wto.org/en/about
- India Member profile: https://qr.wto.org/en/profile/india
- WTO QR FAQs: https://www.wto.org/english/tratop_e/markacc_e/qrfaq_e.htm
- WTO QR legal framework: https://www.wto.org/english/tratop_e/markacc_e/qr_e.htm
- WTO QR API listing: https://apiportal.wto.org/apis
- WTO API Developer Portal: https://apiportal.wto.org/
- WTO Data Portal QR dataset: https://data.wto.org/dataset/ext_qr

## 5. Access methods: web app, downloadable data and API

### Public web application

The QR FAQ states that the web database is free of charge to the public, but **registration is required to use the application**. The portal provides dynamic queries, member profiles, notification records and product/HS searches.

### Dataset download

The WTO Data Portal lists:
- HTML dashboard and search resources;
- XLSX full list of notifications by Member and biennial period, sourced from the notification portal.

The QR Data Portal metadata lists formats as HTML and XLSX, global Member coverage, temporal coverage 2012-present and biennial update frequency.

The XLSX resource link was visible, but the hosted research environment did not successfully retrieve the workbook. Exact workbook sheets, columns, completeness and revision behaviour therefore remain unverified.

### REST API

The current WTO API Developer Portal explicitly lists **Quantitative Restrictions (QR)** as a REST API. Its product page lists a **Standard** subscription that is free.

The API is intended to expose QR notifications and supporting information such as products/tariff lines, members, notifications, HS versions, QR details and QR lists. A community-maintained client published in 2024 reports these endpoint groups: HS Versions, Member, Notification, Product, QR details and QR list. This is useful corroboration, but it is not a substitute for the official interactive OpenAPI specification.

A public example in an older API integration discussion shows a request path shaped like:

`https://api.wto.org/qr/v1/notifications?locale=en&type=complete-notification&status=published`

The request path is recorded as a **discovery clue**, not as a confirmed current endpoint contract. The exact official operation path, supported parameters and response schema must be copied from the current authenticated API documentation before integration.

### API key/authentication

- WTO Developer Portal says users sign up for an API key and can start consuming its APIs; it describes the service as free.
- The API product requires a Standard subscription.
- Current WTO APIs on the same gateway use the `Ocp-Apim-Subscription-Key` request header. The QR-specific current reference should be checked after login before using this exact header for QR.
- Do not put the API key in chat, GitHub, browser-visible client code or committed scripts. Use an environment variable locally.

## 6. Formats and data structure

Documented data formats from the official WTO Data Portal:
- **HTML** for interactive web views;
- **XLSX** for the full notification list by Member and biennial period.

The REST API is classified as REST by the API Developer Portal. The official public page does not expose enough schema text in the hosted documentation view to conclusively state its response media type for every QR operation. JSON is a likely API response format, but must be confirmed from the authenticated API docs/sample response rather than treated as verified here.

The browser-visible record structure shows fields such as:
- notification ID and version number;
- reporting Member;
- notification document symbol/date;
- in-force start and termination date;
- description;
- national legal basis;
- administrative mechanism;
- HS version;
- WTO justification;
- affected/non-affected partners;
- measure symbol;
- HS code/tariff-line code, product description and applicable-part notes.

Exact field names, data types, null conventions and paging parameters for the API remain pending.

## 7. Geographic and temporal coverage

- The WTO Data Portal describes the database as global, organized by WTO Members.
- Data Portal temporal coverage is 2012-present.
- The notification system started with the first complete notifications due on 30 September 2012.
- WTO FAQ says subsequent complete notifications are submitted at two-year intervals.
- Members can also notify changes between complete notifications and may submit reverse notifications about restrictions maintained by another Member.
- The QR notifications are accepted in English, French or Spanish. The WTO says the notification content is not generally translated; the detailed sections may therefore remain in the language in which the Member submitted them.

The portal can display records for a Member that has notified measures, but "global" does not mean every Member has complete notifications for every period. A 2024 WTO factsheet reported that 54% of Members had notified at least once; this is a coverage warning, not a current exact completeness percentage.

## 8. Update frequency and timeliness

There are two distinct cadences:

1. **Complete notification cycle:** all quantitative restrictions in force are to be notified every two years.
2. **Changes between complete notifications:** Members should notify changes as soon as possible and no later than six months after the measure enters into force. Members may also correct their own notifications at any time.

The database may therefore receive between-cycle updates, but it is not a near-real-time feed. Notifications can be delayed, incomplete, or absent if a Member has not reported the measure. The current QR portal lists biennial periods through 2026–2028, and records in the current interface include measures entered into force in 2026.

For SupplySentry2, the date the restriction actually entered into force must be kept separate from the notification date and the date our system retrieved the record.

## 9. Pricing, quota and rate limits

- Public QR website: free of charge, according to the WTO FAQ.
- WTO QR API: the WTO Developer Portal lists a free Standard subscription.
- Standard product quota published by the Developer Portal:
  - **10 calls per second**;
  - **maximum 10,000 calls per hour**.
- The portal also lists a 1 call/second limitation for time-series `data` and `data_count` operations. That note is for time-series data and should not be assumed to apply to QR endpoints.
- No monthly paid price is shown for the free QR Standard subscription.
- No QR-specific daily quota was established in the documentation reviewed.

The 10,000/hour limit is a gateway/product rate allowance, not a target polling frequency. A project collector should query only when needed, use pagination/cursors and conditional refresh if the API supports it, and avoid repeated full-list downloads.

## 10. Licensing, reuse and legal interpretation

The QR FAQ confirms free public access to the website, but the material reviewed does not identify a dedicated CC BY/CC0 licence for the QR dataset/API or explicitly authorize unrestricted redistribution of raw notification data.

WTO website copyright guidance says:
- WTO material is copyrighted;
- official publications may be reproduced for non-commercial purposes with attribution and informing the WTO;
- commercial reproduction requires written permission.

The QR-specific interface and API subscription terms should be checked before we retain large snapshots or republish records through a public dashboard/API. Free access is not equivalent to open-ended redistribution permission.

The WTO also emphasizes that QR notifications are for transparency and do not by themselves imply a violation of Article XI of GATT. Some restrictions may be permissible under specific exceptions. A QR record is not, by itself, a legal conclusion about compliance or the effect on a specific shipment.

## 11. Important coverage and quality limitations

Strengths:
- product-level restriction details with HS codes and HS version;
- restriction symbols and import/export direction;
- effective/termination dates and national legal instrument where supplied;
- Member and partner context;
- WTO justification and links to original notifications;
- public search UI, XLSX resource and a free REST API Standard product;
- India-specific Member profile and current notifications.

Limitations:
- only restrictions notified under the QR Decision;
- does not include SPS, TBT, automatic import licensing, TRQs or export taxes;
- Member notifications are not uniformly complete;
- non-English notification details may remain French/Spanish;
- biennial complete notification cycle and a possible six-month delay for between-cycle changes;
- HS versions vary across years; mapping across HS revisions is needed;
- national legal texts should be consulted where exact current legal effect matters;
- no shipment/supplier/transport event information.

The same physical product may map differently across HS versions or national tariff-line subdivisions. Store the original classification version and code, and use an explicit HS concordance process rather than matching only on a text label.

## 12. Complementarity within SupplySentry2

The QR database is a distinct and potentially strong supporting source:
- **QR:** notified product-level import/export restrictions, legal basis and dates.
- **UN Comtrade / national trade statistics:** historical trade flows and product/country values/quantities.
- **Commodity price datasets:** market price context.
- **Transport feeds:** actual movement, closure, delay or service disruption.
- **News and official notices:** faster discovery and corroboration of newly announced policy changes.
- **Sanctions lists:** party-based restrictions (different legal mechanism from product quantitative restrictions).

Example relationship: a notified export prohibition for a battery-material HS code could be joined to the reporter country and relevant trading partners, then compared with historical trade flows and transport routes. The QR record is the policy signal; it does not demonstrate that a specific shipment stopped.

## 13. Practical testing status

**Completed:** reviewed official WTO QR database metadata, live search interface and an individual 2026 measure record; inspected India Member profile; reviewed WTO QR notification rules, timing, excluded measure types, product/HS and legal fields, free website access, API Developer Portal listing and Standard subscription quota.

**Not completed:** no API key was requested; no authenticated QR REST call; no XLSX workbook retrieval/parsing; no exact API response schema/pagination test; no data-retention or redistribution approval.

For later Stage C testing:
1. create a free WTO API Developer Portal account only when ready and subscribe to QR Standard;
2. copy the current QR API OpenAPI path and authentication requirement from the authenticated portal;
3. store the key in an environment variable;
4. make one small read-only request for a recent published notification and one query for India;
5. record HTTP status, response headers, content type, response size, data count, field names, pagination and error behaviour;
6. inspect the matching notification page and national legal document;
7. download the XLSX once and compare it with the API for duplicate/version/update behaviour.

Do not use an unofficial endpoint guess as a production dependency until confirmed against the current official API documentation.

## 14. Provisional assessment

**Provisional fit: strong supporting trade-policy candidate for product-specific supply-chain risk; not a transport operations feed.**

Reasons to keep:
- direct product/HS-code connection;
- restriction type, import/export direction, effective dates, justifications and legal references;
- global Member scope;
- free public UI and free REST API Standard subscription;
- published 10 calls/second and 10,000 calls/hour allowance;
- complements UN Comtrade, commodity data and transport-specific feeds.

Reasons to constrain:
- biennial complete notification cycle and potential reporting delay;
- notification coverage is incomplete across Members;
- excludes several significant non-tariff measure categories;
- HS-version mapping and multilingual records add processing work;
- exact API schema and key-header requirement still need authenticated verification;
- redistribution terms are not established.

**Stage B disposition:** retain as a higher-priority supporting trade-policy source than TMDB if the project needs product-specific restrictions. It should not be part of the minimum operational transport feed set by itself. Compare it against India's DGFT notifications and other national legal sources before final selection.
