# Stage B source assessment — WTO Trade Monitoring Database (TMDB)

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; direct record export, exact update lag and detailed reuse conditions require further confirmation.  
**Source role:** Global trade-policy context — measures affecting goods, services and intellectual property.

## 1. What the source provides

The World Trade Organization (WTO) Trade Monitoring Database (TMDB) catalogs trade and trade-policy measures implemented by WTO Members and observers. Its stated role is to support the WTO's trade-monitoring exercise and periodic reports on the global trading environment.

The WTO Data Portal describes these categories:
- **Goods measures:** tariffs, non-tariff barriers, quantitative restrictions, licensing requirements and trade-remedy actions. These are grouped into trade remedies, trade-facilitating measures and other measures.
- **Services measures:** trade-related measures affecting services sectors such as telecommunications, finance and transportation, including horizontal measures and sector-specific measures.
- **Intellectual-property measures:** changes related to patents, trademarks and copyrights.
- **COVID-19-related measures:** separate historical/special compilation of goods, services, IP and support measures taken in the pandemic context.

The data are compiled from notifications and information submitted directly by WTO Members and observers, plus other official and public sources. The WTO says measures are shared with Members and Observers for verification.

## 2. Why it might matter to SupplySentry2

Potential value:
- detect broad policy changes that may affect imports, exports or services;
- find product-related tariffs, restrictions, licensing measures and trade remedies;
- identify country-level policy context that may help explain a supply-chain risk;
- identify transport-services policy measures that could affect logistics service markets;
- complement event feeds with a formal policy signal.

Important limitation: TMDB is not a real-time port, vessel, road, rail, airport or shipment feed. It does not tell us a specific supplier's inventory, the route a shipment took, whether a consignment is delayed, or whether a particular transport link is closed.

It is also not a legal determination about whether a measure conforms to WTO agreements. The WTO explicitly describes the exercise as a factual transparency process with no legal effect on Member rights/obligations and no legal implication regarding conformity with WTO agreements.

For project use, TMDB should be interpreted as a policy-monitoring record and used to find the underlying national measure/document where a legal or operational decision depends on it.

## 3. Official access points

- WTO Trade Monitoring Database dataset record: https://data.wto.org/dataset/wto_tmdb
- Interactive database: https://tmdb.wto.org/en
- Goods measures explorer: https://tmdb.wto.org/en/explore/goods
- Services measures explorer: https://tmdb.wto.org/en/explore/services
- WTO trade-monitoring overview: https://www.wto.org/english/tratop_e/tpr_e/trade_monitoring_e.htm
- TMDB About/methodology page: https://tmdb.wto.org/en/about
- WTO copyright and permissions: https://www.wto.org/english/info_e/copyrights_permissions_e.htm
- WTO website disclaimer: https://www.wto.org/english/info_e/disclaimer_e.htm

## 4. Access method and whether an API exists

The official WTO Data Portal exposes:
- an interactive HTML database;
- separate HTML goods, services and IP measures explorers;
- PDF trade-monitoring updates and factsheets.

The goods explorer supports filters by Member, measure type, dates, partners, products and measure class. The services explorer supports Member, sector, date and free-text filters. The IP explorer supports Member, category and date.

The current WTO API Developer Portal has a public API catalogue listing the **Quantitative Restrictions (QR) API**, ePing, WTO Timeseries API and other services. I did not find TMDB listed in that public API catalogue or a public TMDB REST/OpenAPI specification in the official material reviewed.

Therefore:
- **documented access:** web-based HTML exploration and PDF publications;
- **API status:** no public, documented TMDB API established in this pass;
- **not ruled out:** WTO may use internal/private data services or offer another access route on request; do not infer that an undocumented endpoint is supported.

Do not reverse engineer private browser calls or scrape the interactive application as a substitute for an API without checking WTO terms and obtaining permission where needed.

## 5. Formats and structure

WTO Data Portal metadata lists:
- HTML;
- PDF.

The web portal provides interactive filter/search views. The WTO Data Portal record does not list CSV, JSON, XML or XLSX as downloadable TMDB data formats.

The public portal page describes filtering capabilities, but the exact row schema, stable measure identifiers, product-code format, affected partner representation, dates, source links, status history and export behaviour were not exposed in the static documentation review. Those details require manual inspection of individual portal records or written clarification from the WTO.

The TMDB should not be treated as having a structured bulk dataset/API until such an access route is independently demonstrated.

## 6. Geographic and temporal coverage

- The WTO Data Portal metadata describes **global Member coverage**.
- The dataset metadata says temporal coverage is **2009-present**.
- The WTO's trade-monitoring page says the database provides information on measures implemented by Members and observers since **October 2008**. This differs slightly from the Data Portal's 2009-present metadata; retain both descriptions and verify the exact first record/date if the history matters.
- The TMDB About page identifies the reporting period 1 July 2025–30 June 2026 and the next period 1 July 2026–30 June 2027 at the date of this review.
- COVID-19 measure compilations are separate historical collections and the WTO says those lists are not exhaustive.

WTO Members and observers are global in scope, but data completeness depends on the information identified, submitted, and verified. Global scope does not guarantee every measure in every jurisdiction is captured.

## 7. Update frequency and timeliness

The WTO Data Portal metadata lists **semi-annual updates (July and December)**.

The WTO trade-monitoring page adds important context:
- monitoring of measures is a continuous process through the year;
- WTO-wide and G20 reporting trends are presented annually;
- since 2024 the reports are issued once a year in October/November;
- the database is updated when a new trade-monitoring report is discussed and reviewed by WTO Members.

These statements describe different parts of the exercise: continuous collection, database/portal update metadata, and annual publication of formal reports. They do not establish a dependable near-real-time feed. Individual records may be known to national authorities before they appear in the TMDB, and the exact lag is not guaranteed in the public documentation.

For SupplySentry2, assume policy-context data with possible reporting/verification lag, not an early warning for a disruption unfolding today.

## 8. Pricing, authentication and usage limits

- The public database and explorers are accessible without an API key in the material reviewed.
- No subscription or paid access requirement is stated for viewing the public TMDB pages.
- No registration requirement was identified for normal public browsing.
- No numeric request-per-minute, daily or monthly quota is published for the public HTML explorers in the material reviewed.
- No TMDB-specific API quota can be stated because a supported public TMDB API was not found.

Do not confuse the separate WTO Tariff & Trade Data (TTD) platform/API with TMDB. TTD provides tariff actions, Integrated Database (IDB), Consolidated Tariff Schedules (CTS) and related tariff/trade data, uses registered accounts/API keys for programmatic access, and has its own terms and limits. Those TTD quotas and terms do not apply to TMDB.

## 9. Licensing and reuse

The WTO general copyright page states:
- WTO website contents are copyrighted by the WTO;
- the WTO encourages broad dissemination, particularly for educational purposes;
- official publications may be reproduced for non-commercial purposes if the WTO is attributed and informed;
- commercial use of website materials requires written permission.

The general website disclaimer says site materials are informative and may have no official or legal status in the form published. It also states that summaries of schedules, disputes and ongoing negotiations are not intended to be exhaustive or official and do not affect Member rights/obligations.

I did not find a TMDB-specific open-data licence such as CC BY or CC0. Public visibility does not automatically grant permission to bulk-download, republish or expose the database records through a third-party API. Before storing large extracts or publishing TMDB-derived records in the project, request clarification from the WTO Trade Monitoring Section or review any terms linked within the portal.

Official contact shown for the Trade Monitoring Section: tprd-monitoringweb@wto.org.

## 10. Data quality and interpretation risks

Strengths:
- WTO-maintained policy-monitoring resource;
- global Member/observer scope;
- policy measures cover goods, services and IP;
- goods filters include products and affected partners;
- measures are shared with Members/Observers for verification;
- can expose a policy change that a transport feed would not contain.

Limitations:
- depends on notifications, official/public-source discovery and member verification;
- not all measures are necessarily found or fully verified;
- reporting and formal publication can lag behind national implementation;
- metadata lists HTML/PDF rather than a documented structured bulk format;
- exact machine-readable schema and stable IDs remain unverified;
- no documented public TMDB API or numerical API quota was found;
- the database's factual transparency purpose does not make it a definitive legal opinion;
- services measures are policy-level records, not a direct feed of freight capacity or carrier operations.

## 11. Complementarity within SupplySentry2

Potential complementarity:
- TMDB: trade-policy measure affecting goods/services/product groups and trading partners;
- QR database: more detailed notified import/export prohibitions and restrictions tied to HS product codes;
- UN Comtrade / national trade statistics: observed historical trade values and quantities;
- transport feeds: operational delay, closure, movement or service disruption;
- news/official government notices: faster discovery and primary legal/administrative documents.

TMDB is broader than the QR Database because it covers a wider range of trade policy measures and services/IP, while QR focuses specifically on quantitative restrictions. However, if only product-specific prohibitions/restrictions are needed, QR may be more directly useful and easier to operationalise via its separate API.

## 12. Practical testing status

**Completed:** reviewed the WTO Data Portal dataset metadata, interactive goods/services exploration descriptions, WTO Trade Monitoring page, current reporting-period labels, update-frequency metadata, methodology description, current public API catalogue, copyright and disclaimer pages.

**Not completed:** no structured TMDB data export or record-level API call was performed; no machine-readable full dataset was retrieved; exact schema and export capability remain unverified. The HTML portal's client-side result data could not be validated as a stable public API.

If a later Stage C test is worthwhile:
1. manually inspect several goods measures for India and one major trade partner;
2. inspect a product-specific record and a services/transport record;
3. record displayed measure IDs, dates, products/HS codes, partner/member, type and source links;
4. check if a supported export exists in the user interface;
5. ask the WTO whether an official data export/API and project-friendly reuse terms are available;
6. compare portal records against the national legal instrument/notification before treating them as current restrictions.

## 13. Provisional assessment

**Provisional fit: broad policy-context candidate, but weak as an automated operational source.**

Reasons to retain:
- globally scoped WTO trade-policy coverage;
- goods, services and IP categories;
- filters by Member, dates, partners and products;
- includes quantitative restrictions, licensing, tariffs and trade remedies;
- can complement transport and trade-flow data.

Reasons to constrain:
- no public documented TMDB API found;
- portal metadata lists HTML/PDF only;
- semi-annual metadata update and annual reporting, with possible lag;
- no numeric quota or bulk-export interface established;
- no TMDB-specific open-data licence found;
- informational transparency database, not a definitive legal source.

**Stage B disposition:** retain as an optional policy-context candidate, but do not place in the minimum operational source set unless an approved structured export/API is confirmed and the project needs broad trade-policy monitoring. For product-specific import/export bans and restrictions, assess the WTO QR database separately.
