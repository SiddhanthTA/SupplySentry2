# Stage B source assessment — India DGFT Regulatory Updates and ITC(HS) Import/Export Policy

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; a stable notification API was not found; automated page/PDF collection and complete update coverage require local testing.  
**Source role:** India-specific primary trade-policy source — import/export status and policy conditions against ITC(HS) product codes.

## 1. What this source provides

The Directorate General of Foreign Trade (DGFT), under India's Ministry of Commerce and Industry, publishes:
- Foreign Trade Policy (FTP) and amendments;
- ITC(HS) import and export policy schedules;
- notifications, public notices, circulars and trade notices;
- product-specific changes from Free to Restricted/Prohibited or the reverse;
- conditions such as licences, authorisations, quotas, minimum export prices and destination/partner-specific conditions;
- SCOMET (Special Chemicals, Organisms, Materials, Equipment and Technologies) export-control list amendments.

FTP 2023 says imports and exports are generally “Free” except where regulated through Prohibition, Restriction or exclusive trading through State Trading Enterprises (STEs), as indicated in the ITC(HS) Export/Import classification. It also states that goods may be “Free” but remain subject to other laws or conditions.

The ITC(HS) policy is divided into:
- **Schedule I:** Import Policy;
- **Schedule II:** Export Policy.

The Indian ITC(HS) classification is aligned with the international Harmonized System at six digits, while India maintains national tariff lines at eight digits. Goods are grouped/classified at 2, 4, 6 or 8 digits.

## 2. Why this is useful to SupplySentry2

This is one of the most relevant India-specific policy sources for a system that tracks materials and trade risks.

Potential uses:
- detect a change in India's import/export status for a tracked material or component;
- identify the precise ITC(HS) code and product description affected;
- extract the effective date and policy condition;
- detect export bans, import restrictions, state-trading requirements, quota conditions or Minimum Export Price changes;
- connect Indian policy events to UN Comtrade trade flows, commodity price trends, news and transport corridors.

Examples from current APEDA-hosted DoC/DGFT notification listings:
- Notification 47/2026-27 (9 November 2026) amends export-policy conditions under HSN 1006 for rice and lists ITC(HS) codes and destination/certificate conditions.
- Notification 45/2026-27 (19 October 2026) amends the import policy condition for raw sugar under Exim Code 170114 by extending a duty-free Tariff Rate Quota period from 31 October to 31 December 2026.
- The list also includes 2026 updates for wheat/wheat flour, import policy and SCOMET controls.

These examples show that notices may be policy-condition amendments or quota/time extensions, not necessarily a new outright ban. The system must preserve the exact kind of change.

## 3. Official access points

- DGFT main portal: https://www.dgft.gov.in/
- DGFT notifications page (portal route): https://www.dgft.gov.in/CP/?opt=notification
- DGFT Regulatory Updates is the official location FTP 2023 points to for prohibited, restricted and STE items: https://dgft.gov.in
- DGFT official content/file host: https://content.dgft.gov.in/Website/
- FTP 2023, Chapter 2: https://content.dgft.gov.in/Website/dgftprod/9158887c-cdfb-4312-92f1-15eeb8e8aa70/%5BUPDATED%5D%20CHAPTER%202%20OF%20FTP.pdf
- Official example of ITC(HS) export policy schedule, Notification 50/2024-25 (13 January 2025): https://content.dgft.gov.in/Website/Notification_ITCHS.pdf
- APEDA-hosted DoC/DGFT notifications index: https://apeda.gov.in/dgft-notifications
- APEDA-hosted filtered 2026 listing: https://apeda.gov.in/dgft-notifications?combine=2026&field_dgft_product_type_target_id=All
- APEDA website and statutory role: https://apeda.gov.in/about-us

APEDA is a statutory Government of India body under the Ministry of Commerce and Industry. Its page exposes a separate “DoC/DGFT Notifications” listing and links to PDF documents. Treat it as a government-hosted discovery/mirror index; the underlying legal instrument remains the DGFT notification and any Gazette publication.

## 4. Access method and API status

### Public pages and documents

- The DGFT main portal's Regulatory Updates/Notifications pages are the official navigation points.
- Notification listings are available as HTML pages with notification number, publish date, upload date, title and PDF link (the APEDA-hosted DoC/DGFT index exposes these fields).
- The underlying DGFT notification and ITC(HS) schedule documents are published as PDFs under the official `content.dgft.gov.in` host.
- Public policy documents were accessible without a sign-in prompt in the reviewed links. No fee is stated for public access.

### Public API for notifications

**No public, documented REST/JSON/XML API for the DGFT notification/Regulatory Updates feed was found in this pass.** The DGFT notifications route could not be retrieved by the hosted research browser, but that is a research-tool access limitation and does not establish that the portal is unavailable to normal users.

A third-party Apify actor advertises an API/scraper for DGFT notifications and policy alerts. It is not an official DGFT API; it is a separate third-party parsing service and should not be confused with a DGFT-operated endpoint.

### Important API distinction: DGFT eBRC

DGFT does publish documentation for an **eBRC API Management for Exporters** service. This is for exporters to generate electronic Bank Realisation Certificates, not for downloading or monitoring policy notifications.

Its access requirements include:
- a DGFT website user linked to an Importer-Exporter Code (IEC);
- generated API credentials in the logged-in exporter portal;
- a public IP address supplied and whitelisted (the guide shows a maximum of 20 IPs);
- JSON request/response handling;
- API register visibility for the last 30 days.

This API is a private business workflow and not a public regulatory-data feed. Do not build the source connector around it.

## 5. Formats and data structure

Verified public formats:
- **HTML:** notification listings/search pages and APEDA's DoC/DGFT listing.
- **PDF:** official notifications, public notices, Foreign Trade Policy and ITC(HS) import/export schedules.

No official notification feed format of CSV, JSON, XML, RSS or REST was established in this assessment.

A typical notification PDF may contain:
- notification number and policy year (for example 47/2026-27);
- publication/notification date;
- issuing authority and legal powers invoked;
- subject/title;
- affected ITC(HS) / Exim codes;
- item descriptions;
- previous and revised policy status/conditions;
- effective date and any sunset/expiry date;
- partner/destination limitations, certification/licensing requirements or quota details;
- “Effect of Notification” summary;
- file number and signatory.

The consolidated ITC(HS) schedule PDF includes structured tables with chapter number, ITC(HS) code, description, import/export policy, policy condition, notification number and notification date. Tables may span many thousands of rows and include notes at section, chapter, heading and subheading levels. A parser must preserve both item-level conditions and the higher-level notes that apply to groups of products.

## 6. Geographic, product and temporal coverage

- **Geographic scope:** India-specific import and export policy.
- **Product scope:** merchandise/goods classified under India's ITC(HS) system, with national codes up to 8 digits and a 6-digit HS alignment.
- **Policy types:** Free, Restricted, Prohibited, STE and product-specific conditions; notifications may also change quotas, minimum export prices, authorisation/certificate requirements or other conditions.
- **Temporal scope:** the schedules show policy as current from their effective date, while individual notifications amend the schedule at specified dates. The notification history is document-based and may span multiple Foreign Trade Policy/HS versions.

Important: an eight-digit Indian tariff line is more granular than an international HS six-digit code. Codes can be split, merged or revised when the tariff nomenclature changes. Keep the original code, classification version, policy schedule and effective period. Do not match an international HS6 code to an Indian 8-digit code without a controlled concordance/mapping.

## 7. Update frequency and freshness

- There is no fixed calendar update frequency for DGFT notifications. They are issued as policy changes are made.
- The master ITC(HS) schedules are refreshed through notifications and periodic harmonisation with Finance Act/customs tariff changes.
- Current APEDA-hosted DoC/DGFT listing examples show both **publish date** and **uploaded date**. For example, Notification 47/2026-27 shows publish date 9 November 2026 and uploaded date 19 November 2026, a 10-day difference. Duplicate PDF rows are present for the same notification.
- Notification 45/2026-27 shows an effective policy extension for raw sugar through 31 December 2026.
- Some changes are effective immediately; others specify a future date or transition period.

A collector must distinguish:
1. legal notification date;
2. public portal publication date;
3. upload/availability date;
4. policy effective-from date;
5. expiry/termination date, if any;
6. local retrieval time.

Do not assume a notice is effective on the day it appears in the portal. Read its operative clause.

## 8. Pricing, authentication and usage limits

- Public policy notifications and PDF schedules reviewed are accessible without a sign-in prompt.
- No paid subscription is shown for reading/downloading public policy documents.
- No API key is required for the public PDF links reviewed.
- No numeric HTTP request-per-minute/day limit or public notification API quota was found.
- DGFT eBRC API credentials/IP whitelist do not apply to public notification documents.

Do not assume “no published quota” means bulk scraping or frequent full-document downloads are permitted. A conservative process should monitor the official/approved listing pages at a modest interval and download only new/changed documents.

## 9. Licensing and reuse

The official documents are government policy notifications and official schedules. However, I did not find an explicit DGFT open-data licence or a blanket permission statement covering systematic bulk republication of the full notification archive.

Public accessibility is not the same as unrestricted redistribution. Before mirroring PDFs, redistributing the consolidated schedule, or exposing extracted records in a public project API, check applicable Government of India/DGFT website terms and any restrictions on the specific material. Preserve the issuing authority, notification number, date, original URL, version, effective date and a hash of the document.

The primary legal effect is in the notification and applicable statutory framework, not in an APEDA summary row or a third-party AI-generated digest. For important policy states, cross-check the Gazette/official document and later amendments.

## 10. Data quality and interpretation risks

Strengths:
- Indian government primary-source policy documents;
- product/ITC(HS) code-level policy conditions;
- separate import and export schedules;
- official notification number and date;
- legally meaningful effective dates and sometimes expiry dates;
- exact policy conditions and authorisation/certificate requirements;
- APEDA-hosted government index exposes search, product-type filtering, publish/upload dates and PDF links.

Limitations:
- mostly PDF/HTML, not a documented public machine-readable API;
- some policy conditions are expressed in long legal prose;
- section/chapter notes can apply to many product lines, requiring hierarchical parsing;
- notification and upload dates may differ;
- duplicate PDF entries occur in the listing;
- 8-digit India-specific ITC(HS) codes need HS-version mapping;
- not all restrictions are issued by DGFT; other regulators/laws can impose conditions;
- FTP says even items marked “Free” may be subject to conditions under other Acts/laws;
- policy changes may need to be interpreted together with prior notifications and amendments.

The biggest technical risk is treating a single PDF row as the whole rule. An item can inherit policy conditions from its chapter/section notes, general notes or later amendments. A robust collector must retain the legal source text, hierarchy and amendment chain.

## 11. Complementarity within SupplySentry2

Potential combination:
- DGFT notification: India's policy change for a product/HS code;
- WTO QR: international/member-notified record of some quantitative restrictions;
- UN Comtrade/TRADESTAT: historical trade flows and material/country dependence;
- commodity prices: market response/context;
- road/rail/air/maritime feeds: actual transport disruption observations;
- news and government notices: discovery and corroboration of policy announcements.

DGFT is especially useful for India-specific policy changes; WTO QR provides international notification context but may lag and have incomplete Member coverage. They are complementary, not duplicate sources.

Example: a DGFT notice changes the export condition for rice or a critical input; the system records the precise ITC(HS) code, effective date and conditions; trade data helps estimate exposure; transport feeds show actual route disruptions separately. Do not infer that a policy change has already stopped a shipment.

## 12. Practical testing status

**Completed:** reviewed FTP 2023 Chapter 2, the DGFT import/export policy classification and ITC(HS) structure, an official consolidated Schedule-II export policy PDF, current APEDA-hosted DoC/DGFT notification listing, sample Notification 47/2026-27 (rice export conditions), sample Notification 45/2026-27 (raw sugar import TRQ date extension), and DGFT's separate eBRC API guide.

**Not completed:** no authenticated API call (none for public policy notices identified); no complete automated HTML listing extraction; no full ITC(HS) PDF workbook/table parse; no test of change detection, duplicate handling, pagination or public-site rate limits; no explicit reuse licence review for bulk republication. The DGFT notification landing route could not be retrieved by the hosted web browser, but public PDFs and the APEDA-hosted listing were retrievable.

For a later Stage C test:
1. retrieve the public DoC/DGFT notification listing and identify the current page/filter/pagination behaviour;
2. extract notification number, publish date, upload date, title and PDF URL;
3. download a single small PDF and parse its text/tables;
4. compare the parsed data with a human-reviewed screenshot/page to catch OCR/table-layout errors;
5. check for duplicate documents and version/replace behaviour;
6. test one product code (e.g. an ITC(HS) 8-digit code) against the master Schedule-I/Schedule-II table and the latest amending notification;
7. compare the legal effective date and conditions with the Gazette/official notification;
8. store raw source file, URL, hash, retrieval time and full amendment chain.

## 13. Provisional assessment

**Provisional fit: high-value India-specific policy reference; weak as a direct automated API until an approved structured route is found.**

Reasons to keep:
- authoritative India import/export policy source;
- detailed ITC(HS) code-level classifications and conditions;
- official notifications can change restrictions, quotas, authorisations and destination conditions;
- public documents and searchable government-hosted index;
- complements WTO QR and international trade-flow datasets.

Reasons to constrain:
- no public notification REST API established;
- PDF/HTML ingestion creates parsing and amendment-tracking work;
- publication/upload lag and duplicate listings;
- legal policy rules require context and cross-referencing;
- no blanket bulk redistribution licence was confirmed.

**Stage B disposition:** retain as a high-priority India-specific policy source if the project includes Indian supply-chain exposure or Indian origin/destination scenarios. Treat DGFT notices and ITC(HS) schedules as one logical source family, but keep individual notifications as separate versioned documents. Do not count the unrelated eBRC API as a source for policy monitoring.
