# Stage B source assessment — India Trade Intelligence and Analytics (TIA) Portal

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; public CSV/XLSX extraction, exact file schema and lawful automated access remain to be tested.  
**Source role:** India-specific trade analytics and filtered exports — monthly merchandise trade by partner, product, sector, port, state and district.

## 1. What the TIA portal provides

The Trade Intelligence and Analytics (TIA) Portal is a public-facing Department of Commerce, Government of India analytics portal. It uses India's DGCIS merchandise trade data and also includes services data from the Reserve Bank of India in its wider portal.

The current live India Trade dashboard reports:
- data coverage: **January 2016 to October 2026**;
- **241 trading partners**;
- **11,545 HS8 trade commodities**;
- source for merchandise data: DGCIS.

The public portal contains several modules:
- **India Trade:** exports to partner countries, merchandise trade trends, top export destinations/import sources, top exported/imported commodities, trade by region, port-wise trade and export by state/district;
- **Trade Watch — Country:** India's trade with a selected partner, merchandise trade with that partner, and exported commodities to that partner;
- **Trade Watch — Commodity:** sectoral trade performance, commodity shares, top traded commodities, destinations/import sources, port-wise and state/district views by sector;
- **Data Extraction:** user-selected trade statistics in downloadable tabular form;
- **Media & Insights:** narrative snapshots/commentary on India trade developments.

The public page's current data counter is more recent than the older user manual and FAQ PDFs. The manual describes 2016–2025 data; use the live page's October 2026 end date as the current displayed availability, while retaining the manual as evidence about portal modules and export workflow.

## 2. What data it can provide

Depending on the module and filter, the portal provides:
- India merchandise import/export values;
- monthly, annual, calendar-year and financial-year comparisons;
- partner-country and regional trade views;
- HS-code-level commodity or sector groupings;
- commodity share, value, growth and trade-balance metrics;
- top import sources/export destinations;
- port-wise trade views;
- state-wise and district-wise export trends;
- downloadable detailed tables after selecting filters.

The Data Extraction manual shows filters for:
- Calendar Year or Financial Year;
- year/month;
- country;
- Both / Import / Export;
- classification type: HS / PC / QE;
- HS2, HS4, HS6 or HS8 level;
- individual/multiple HS-code selection;
- value or volume;
- state selection;
- currency selection.

The manual's sample export table has columns such as HS Code, HS Description, Country Name and selected-period values in INR million and USD million. Exact headers may vary by selected filters/period.

## 3. Why it is relevant to SupplySentry2

TIA can help answer:
- Which countries supply India for a selected product category?
- How much does India import/export by HS code and partner?
- Is India's trade exposure concentrated in a small number of partners?
- Are monthly/annual values or quantities increasing or falling?
- Which Indian ports, states or districts appear in relevant export patterns?
- How does a policy, geopolitical or transport event relate to India's existing trade exposure?

It is especially useful for the project if India is one of the key destination/origin markets. It can provide India-specific exposure context alongside global trade data and mineral-production baselines.

It is **not**:
- a shipment/consignment tracker;
- a supplier/company-level database;
- a real-time transport or port-operations feed;
- evidence that a particular import has been delayed or a product is unavailable.

A decrease in a monthly trade value may be caused by price, demand, seasonality, currency, reporting revisions, policy or changes in sourcing—not automatically by disruption.

## 4. Official access points

- TIA public portal: https://trade-analytics.commerce.gov.in/
- Live India Trade dashboard: https://trade-analytics.commerce.gov.in/public/indiaTrade
- Trade Watch — Country: accessible from the live portal navigation.
- Trade Watch — Commodity: accessible from the live portal navigation.
- Public Data Extraction: accessible from the live portal navigation.
- Public user manual: https://trade-analytics.commerce.gov.in/public/de/quickfiles/User_manual_Public_Dashboard.pdf
- Public FAQ: https://trade-analytics.commerce.gov.in/public/de/quickfiles/FAQs_Final_Public_page.pdf
- Data Methodology: linked from the live portal's India Trade dashboard.
- Metadata: linked from the portal and Department of Commerce sources.
- Terms and Conditions: https://trade-analytics.commerce.gov.in/public/terms-and-conditions
- Privacy Policy: linked from the public portal.
- Department of Commerce contact: `trade.analytics@commerce.gov.in`.

## 5. Access method and API status

### Public dashboard

- Public dashboard pages are accessible without a paid subscription in the material reviewed.
- The live portal exposes charts, tables, partner filters, calendar/financial-year options and links to port-wise and state/district dashboards.
- Some dashboards support image/chart downloads.
- The portal's public FAQ says advanced tools and detailed analysis are available only to government organizations using sensitive data. Requests for that access must come from an official government email; a student should not assume eligibility.

### Data Extraction module

The official public user manual shows a user-facing Data Extraction workflow:
1. select calendar year or financial year;
2. select period/month and country;
3. choose Both, Import or Export;
4. select HS/PC/QE classification and HS2/HS4/HS6/HS8;
5. optionally select multiple HS codes;
6. select value/volume, state and currency;
7. submit filters;
8. view the result table and download as **CSV or Excel**.

This is the strongest machine-readable access route established in the public documentation. It is a user-driven export, not an openly documented bulk API.

### API status — important distinction

The TIA user manual says the portal **consumes DGCIS data through API integration**. The current TIA Terms and Conditions also say the portal uses DGCIS data sourced through APIs.

This confirms that the portal's own backend uses APIs; it does **not** prove that a public, self-service TIA REST endpoint is available to external students.

No public TIA API base URL, OpenAPI/Swagger specification, token-registration path or developer quota was found in the current public materials reviewed. Do not assume the DGCIS internal API can be called directly, and do not reverse engineer undocumented internal calls or bypass CAPTCHA/access controls.

The public dashboard and Data Extraction interface should be treated as the supported external route unless the Department of Commerce provides written API access.

## 6. Data formats and structure

Officially documented outputs:
- **HTML / interactive dashboard:** portal screens, filters, charts and tables;
- **CSV:** Data Extraction downloadable table;
- **Excel:** Data Extraction downloadable table;
- **Image:** some dashboard charts/maps can be downloaded as images;
- **PDF:** user manual, FAQ and other documentation; not the primary data output.

The exact CSV/XLSX schema depends on the selected filters and period. The manual sample indicates:
- serial number;
- HS code;
- HS description;
- country name;
- selected-period INR million values;
- selected-period USD million values.

The dashboard also presents value, volume, growth, share and trade-balance displays. The exact units and column labels should be taken from the exported file for each query.

No JSON/XML output for external public queries is documented.

## 7. Geography and product coverage

- Current live dashboard: **241 trading partners**.
- Current live dashboard: **11,545 HS8 commodities**.
- Coverage: January 2016–October 2026.
- Product hierarchy: HS2/HS4/HS6/HS8 and broader QE/PC groups.
- India-specific views include partner countries, regions, port-wise trade, state-wise exports and district-wise export trends.
- The older public FAQ says the portal provides state-wise and district-wise export trends.
- DGCIS metadata states export-by-state and export-by-district data are available since April 2021. Import-by-country-of-origin data are also described from April 2021 but carry a disclaimer.

The portal is focused on **India's trade with other countries**. It is not a substitute for a global bilateral trade matrix covering every country pair. For non-India reporter/partner comparisons, UN Comtrade is a separate and broader source.

## 8. Update frequency and freshness

- The public FAQ says data update after **45 days from the end of each month**.
- The live dashboard currently reports data through **October 2026**.
- The data update frequency is therefore monthly with a publication lag, not real-time.
- The Department of Commerce can revise or correct source data; the current terms say data may be corrected, revised or withdrawn without notice.

Distinguish:
- reference month of the trade transaction;
- publication/update date shown on the portal;
- retrieval date;
- whether the record is provisional, final or revised final in the underlying DGCIS module.

The 45-day figure is a portal FAQ statement, not a guaranteed SLA that every dataset will be complete by an exact day.

## 9. Cost, authentication and request limits

- Public dashboard and Data Extraction are presented as public resources.
- No fee or API key requirement is stated for normal public portal use.
- No public developer API has been documented, so there is no verified external API rate limit or per-call quota to report.
- No numeric quota for public dashboard navigation/downloads was found in the reviewed material.
- The public portal terms prohibit interfering with operations, circumventing controls or attempting unauthorized access.
- The manual shows a user-operated CSV/Excel download. Some data extraction steps in the FAQ/manual involve user-facing controls; automated bulk polling is not established as supported.

Do not infer unlimited automated access from the fact that a public page is visible. If the project needs recurring automatic extraction, request an approved interface and usage frequency from the Department of Commerce/DGCIS.

## 10. Licensing, retention and redistribution

The current TIA Terms and Conditions are more specific than a generic “government data is public” assumption.

Definitions include:
- Non-Commercial Use: academic research, education, journalism, public-interest reporting, personal analysis and non-commercial government/institutional analysis;
- Redistribution: making data available to a third party in original, modified, bulk or machine-readable form, including onward API supply, embedding in another database/platform or systematic transfer;
- Automated Extraction: collection through bots, scripts, crawlers, APIs or similar means, especially systematic or at scale;
- Transformative Use: defined separately in the terms.

Key clauses:
- rights in Source Data remain with the originating providers; portal availability does not transfer copyright/database rights;
- users may view and download available material for Non-Commercial Use, subject to source-specific terms;
- this permission does not authorize unrestricted bulk extraction, redistribution or commercial licensing;
- redistribution (including bulk mirroring, public databases, onward API feeds or third-party data products) requires prior written authorization unless the source licence or applicable law expressly permits it;
- transformative use that does not reproduce/expose substantial underlying data may be permissible subject to source licences;
- systematic extraction for commercially deployed AI/ML model development requires prior written authorization;
- publications/reproductions must preserve attribution and source notices.

Because TIA's underlying merchandise data are DGCIS source data, the TIA privacy/data-source policy says ownership and IP rights remain with the source provider. DGCIS metadata separately reserves copyright and restricts reproduction/re-dissemination beyond small non-commercial portions without prior permission.

**Project implication:** limited academic analysis may be allowed, but we should not assume we may automatically collect large datasets, store bulk copies in PostgreSQL, expose raw trade rows through our public dashboard/API or redistribute the extracted tables. A derived, non-reconstructive summary may be permissible subject to source-specific terms, but the system's automated collection/agent use should be clarified with the Department of Commerce/DGCIS before doing it.

This source is not automatically blocked for a student project; it has an explicit non-commercial use category. The key issue is the planned volume/method and whether the outputs expose or reproduce substantial source data. Request written clarification before persistent bulk storage, automated extraction or public display.

## 11. Data quality and interpretation risks

Strengths:
- official Department of Commerce public analytics portal;
- current India trade view with 241 partners and 11,545 HS8 commodities;
- monthly time series from 2016;
- filters by country, commodity, HS level, import/export, value/volume and currency;
- port-wise and state/district export views;
- CSV/Excel export documented in the user manual;
- Trade Watch views for country and commodity/sector analysis.

Limitations:
- source data come from DGCIS, so this is not an independent second data provider compared with TRADESTAT;
- no public external REST API established;
- data update after approximately 45 days from month end;
- data may be revised, corrected or withdrawn;
- dashboard values/aggregations are not necessarily exhaustive, final or legally authoritative;
- source data ownership remains with DGCIS;
- bulk automated extraction/redistribution rights are restricted;
- no company, supplier, shipment, consignment or invoice-level visibility;
- port-wise and state/district data do not necessarily identify a specific cargo movement;
- exact download schemas and classification/quantity units need CSV/XLSX inspection.

## 12. Relationship to TRADESTAT and UN Comtrade

### TIA vs TRADESTAT

Both use DGCIS merchandise trade data. They should be considered **two access/presentation routes to substantially overlapping underlying Indian trade statistics**, not two independent sources that double-confirm one another.

TIA's advantage:
- richer dashboards;
- trade watch by country and commodity;
- port-wise and state/district export visualisations;
- documented CSV/Excel Data Extraction with flexible HS level and value/volume filters.

TRADESTAT's advantage:
- direct DGCIS trade-data portal with MEIDB, FTSPCC and annual EIDB modules;
- explicit commodity-wise/country-wise table views and longer history in some modules;
- more direct DGCIS statistical database presentation.

Stage D should compare the two as **interfaces/access routes for DGCIS data**, and choose one that is usable, exportable and permitted for the project. Do not count them as independent corroborating evidence.

### TIA vs UN Comtrade

UN Comtrade has broader international reporter/partner coverage. TIA gives India's own DGCIS presentation, including more India-specific dashboard views and selected port/state/district context. They complement each other at a higher level, but values may differ because of data source, reporting basis, partner attribution, revisions, classification and methodology. Compare metadata before joining their time series.

## 13. Practical testing status

**Completed:** reviewed the current live India Trade dashboard and its 2016–October 2026 coverage, partner and HS8 counts; current portal navigation; public user manual; Data Extraction filters and CSV/Excel export instructions; current Terms and Conditions; FAQ update-lag and public/advanced access description; and DGCIS source linkage.

**Not completed:** no CSV/Excel export was actually performed; exact file headers, units, missing-value markers and file-size limits remain unverified; no public API request was made; no automated download or CAPTCHA workflow was tested; no written permission for scheduled extraction, PostgreSQL storage, agent processing or dashboard redistribution was obtained.

A later Stage C test should:
1. use the public Data Extraction UI manually for a small query (one HS8 commodity, one month, one partner);
2. export CSV and Excel, if available;
3. inspect headers, units, row counts, date/HS classification, currency and missing values;
4. compare the same query with TRADESTAT/MEIDB for differences;
5. check the result against DGCIS methodology (FOB/CIF, LEO/OOC, partner attribution);
6. preserve only permitted fields and source attribution;
7. request written permission from the Department of Commerce/DGCIS before recurring automation, bulk storage, agent use or public redistribution.

## 14. Provisional assessment

**Provisional fit: strong India-specific trade analytics interface; useful supporting source if India exposure is central, but not an independent data provider or live disruption feed.**

Reasons to keep:
- current coverage through October 2026;
- 241 partners and 11,545 HS8 commodities;
- monthly values and volumes since 2016;
- country, commodity, port, region, state and district views;
- documented CSV/Excel extraction;
- useful dashboards that can help explain material and partner exposure.

Reasons to constrain:
- underlying source is the same DGCIS merchandise data used by TRADESTAT;
- no public developer API established;
- ~45-day publication lag;
- DGCIS source rights and TIA restrictions limit bulk extraction/redistribution;
- automated extraction and persistent storage need clarification;
- no supplier/consignment/shipment visibility.

**Stage B disposition:** retain as the preferred *India-specific analytics/export interface candidate* to compare with TRADESTAT, not as a separate independent source. It may be easier for analysts to explore and export useful trade breakdowns, but a Stage C file test and written rights clarification are needed before recurring automation or database storage.
