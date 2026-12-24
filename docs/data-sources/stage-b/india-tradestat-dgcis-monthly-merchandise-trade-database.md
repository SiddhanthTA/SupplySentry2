# Stage B source assessment — India TRADESTAT / DGCIS Monthly Merchandise Trade Database

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; table exports, exact query payloads and any permitted automation route require local testing/clarification.  
**Source role:** India-specific trade-flow statistics — monthly merchandise imports/exports by product, partner, region and selected port dimensions.

## 1. What TRADESTAT provides

TRADESTAT is a public Department of Commerce, Ministry of Commerce and Industry portal backed by merchandise trade statistics compiled by the Directorate General of Commercial Intelligence and Statistics (DGCIS), Kolkata.

The portal exposes multiple database modules rather than one uniform data product:

### MEIDB — Monthly trade, harmonised commodity classification
The current monthly trade page describes:
- data from **January 2018 through October 2026**;
- page last updated **18 December 2026**;
- revised-final data through March 2026 and final data through October 2026 (as the page labels them);
- exports and imports;
- commodity-wise, principal-commodity/all-HS-code, commodity-wise all-countries, country-wise, country-wise all-commodities, region-wise and predefined/custom country-group reports.

### FTSPCC — Monthly Foreign Trade Statistics
The separate FTSPCC module currently describes:
- data from **January 2010 through October 2026**;
- page last updated **30 November 2026**;
- import, export and total-trade views;
- commodity-wise, five-year commodity, commodity-by-country monthly/annual, country-wise, region-wise and country-group reports, plus commodity-by-country matrices.

### EIDB — Annual Export Import Data Bank
The annual EIDB module provides financial-year views. A current commodity-wise import page showed data for FY 2017–18 through FY 2025–26 and a last update of 7 August 2026. Treat annual EIDB, monthly MEIDB and monthly FTSPCC as separate modules with potentially different classification vintages, definitions, update dates and data ranges.

The portal also contains a trade-at-a-glance section with monthly/annual aggregate exports, imports and trade balance. Some older summary pages may carry older final/provisional dates and should not be confused with the most recently updated monthly MEIDB product.

## 2. What data it can provide

The monthly MEIDB/FTSPCC interfaces support reports by:
- commodity or ITC(HS) code;
- commodity across all countries;
- country across all commodities;
- commodity-country;
- region;
- predefined and customised country groups;
- month/year and financial/calendar year options;
- import/export (and total trade in FTSPCC);
- selected value units/currency options.

Official DGCIS/TIA metadata describes the underlying merchandise trade dissemination at monthly aggregated level by:
- commodity at 8-digit ITC(HS) level and Principal Commodity Groups;
- country;
- port;
- export by state of origin and district of origin (since April 2021);
- import by country of origin (since April 2021), with a disclaimer on the latter two categories.

The official TradeStat Help page says quantity is available at 8-digit level. It also warns that the standard unit may change over time and old ITC(HS) codes may be dropped or reallocated.

This is a trade-statistics dataset, not a shipment/consignment database.

## 3. Why this is relevant to SupplySentry2

Potential uses:
- identify India's import dependence on specific materials/products and source countries;
- calculate monthly import/export trends and changes by partner;
- connect product-level trade flows with USGS production/reserve baselines and commodity prices;
- compare a country/product trade trend with a later conflict, disaster, policy restriction or transport disruption;
- provide India-specific context alongside UN Comtrade, which is broader and supports multi-reporter international trade analysis.

For example, a monthly fall in India's reported imports of a product from a partner could be an indicator worth investigating. It does **not** prove a shortage, supplier shutdown or shipment delay: trade flows can change due to demand, price, seasonality, policy, reporting revisions, sourcing changes and other causes.

## 4. Official access points

- TRADESTAT portal: https://tradestat.commerce.gov.in/
- MEIDB monthly commodity-wise import: https://tradestat.commerce.gov.in/meidb/commoditywise_import
- MEIDB monthly commodity-wise export: https://tradestat.commerce.gov.in/meidb/commoditywise_export
- MEIDB commodity-wise all countries (imports): https://tradestat.commerce.gov.in/meidb/commodity_wise_all_countries_import
- MEIDB country-wise all commodities (imports): https://tradestat.commerce.gov.in/meidb/country_wise_all_commodities_import
- FTSPCC monthly commodity-wise import: https://tradestat.commerce.gov.in/ftspcc/import_commodity_wise
- EIDB annual commodity-wise import: https://tradestat.commerce.gov.in/eidb/commodity_wise_import
- MEIDB help: https://tradestat.commerce.gov.in/meidb/help
- EIDB help: https://tradestat.commerce.gov.in/eidb/help
- Department of Commerce trade statistics landing page: https://www.commerce.gov.in/ministryofcommerce/node/893
- Data source/metadata/ownership controls are exposed in the portal's pages.
- DGCIS is the compiling agency; the official metadata is also published on the Department of Commerce's Trade Intelligence & Analytics (TIA) portal.

## 5. Access method and API status

### Public web access

- The portal's report pages are publicly viewable and show filters/forms for report type, month, year, commodity/HS code, country, region and value units.
- No paid subscription is stated for public browsing.
- The user selects filters and submits a report; the result is rendered by the portal.
- The official pages expose Data Source, Metadata on DGCIS, Ownership, Feedback, Disclaimer and Help controls.

### Public machine-readable API

**No general public REST/JSON/XML API specification for the TRADESTAT report pages was found in the official public material reviewed.**

The Department of Commerce has referenced a TradeStat API module used for transfer to the National Data and Analytics Platform (NDAP), and an API module for a Minister's unified dashboard. The annual report states the latter API is not accessible to the general public and data can only be accessed through that dashboard. TIA documentation also says TIA obtains DGCIS data via APIs. These statements show that APIs exist in Department-to-Department or internal platform integrations, but do not establish a self-service public API available to SupplySentry2.

Do not assume the public web interface's internal network calls are an officially supported API. Do not reverse engineer or poll undocumented endpoints as a production data source.

### Download formats

- The public pages render report tables and expose selection controls.
- The exact file-export options for each MEIDB/FTSPCC report page and whether a CSV/XLSX bulk extract exists were not established from the public static documentation in this pass.
- TIA's separate dashboard FAQ documents Excel/image downloads for some state/district visualisations; that does not prove every TRADESTAT report has the same download formats.
- A machine-readable report export should be tested in the browser UI/local environment before claiming CSV or XLSX support for the relevant report.

## 6. Authentication and access restrictions

- No login prompt was identified for viewing the public TRADESTAT monthly report pages.
- No API key or OAuth workflow for public TRADESTAT report queries was documented.
- Advanced tools in the separate TIA portal are restricted to government organizations, according to its public FAQ. The public TIA pages remain accessible, but access to advanced tools is not a general student entitlement.
- Internal/NDAP and unified-dashboard API credentials are not described as publicly available.

## 7. Formats, classification and statistical methodology

### Classification
- Uses India's ITC(HS) classification, which extends the World Customs Organization's HS nomenclature from six digits to eight digits for national tariff needs.
- The TIA metadata says 168 Principal Commodity Groups aggregate homogeneous ITC(HS) tariff heads.
- Different TradeStat modules and time periods may use different HS/ITC versions.

### Quantity and value
- The official Department of Commerce portal says quantity is available at 8-digit level.
- Quantity units are defined by the customs tariff classification at that 8-digit item level.
- The TradeStat Help page states units can change over time; a product measured in kilograms in one period may have been measured in tonnes in another.
- Trade value can be represented in rupees or US dollars depending on report/module options.
- DGCIS/TIA metadata states exports are recorded on a free-on-board (FOB) basis and imports on a cost-insurance-freight (CIF) basis.
- The metadata states US dollar values use the average monthly rupee/US-dollar exchange rate supplied by the Reserve Bank of India.

### Trade recording and partner attribution — important
DGCIS/TIA metadata describes India's General Trade System and customs recording basis:
- exports are recorded at the **Let Export Order (LEO)** stage;
- imports are recorded at the **Out of Charge (OOC)** stage when goods arrive and are cleared from Customs;
- the export partner is the country of destination recorded by Customs;
- imports are, by and large, credited to the **country of consignment**;
- DGCIS metadata says information on the last known destination for exports and the country of origin for imports is not compiled in the standard partner attribution described there.

A separate DGCIS dissemination for imports by country of origin exists from April 2021, but the TIA metadata says it is published with a disclaimer. Do not silently treat country of consignment as country of origin.

### Confidentiality
The official metadata states that transaction-level Shipping Bill/Bill of Entry, shipment/consignment/invoice-level, daily-date-level data are not disseminated. Company/firm/vendor/organization/IEC/exporter/importer-level data are also not disseminated.

Therefore, the data cannot identify individual suppliers, consignments, customers or shipments.

## 8. Coverage and historical depth

- **Country coverage:** India's merchandise exports/imports; partner-country and region views.
- **Commodity coverage:** ITC(HS), up to 8 digits in the detailed product classification; principal commodity groups.
- **Geography within India:** selected port-level statistics, export state/district of origin since April 2021, and import country-of-origin tables since April 2021 (with disclaimer), per DGCIS metadata.
- **MEIDB monthly:** Jan 2018–Oct 2026 on the page checked 24 Dec 2026.
- **FTSPCC monthly:** Jan 2010–Oct 2026 on the page checked 24 Dec 2026.
- **EIDB annual:** FY 2017–18 to FY 2025–26 on the page checked 24 Dec 2026.
- The Department of Commerce's older trade statistics page describes monthly import/export data from January 2007, but the current module's coverage should be taken from its own data page rather than assumed identical across modules.

It is India-specific. It does not provide bilateral trade tables for every pair of foreign countries.

## 9. Update frequency and publication lag

- The MEIDB monthly page was last updated **18 December 2026** and showed data through **October 2026**.
- The FTSPCC monthly page was last updated **30 November 2026** and showed data through **October 2026**.
- The older EIDB annual page displayed FY 2017–18 to FY 2025–26 and a last update of **7 August 2026**.
- The Department of Commerce's TIA public FAQ says its DGCIS-based trade data updates **after every 45 days from the end of each month**.
- An older Department of Commerce annual report describes historical DGCIS release lags (principal commodity data by around the 20th of the next month and 8-digit item data within about one and a half months). This is historical guidance and should not override the current observed portal update dates.

The 45-day statement is a general update target for the TIA portal, not a guarantee that every TradeStat module or product/partner series is complete on that exact day. MEIDB and FTSPCC show different last-updated dates even though their data range currently ends in October 2026.

## 10. Cost, rate limits and usage quotas

- Public TRADESTAT report pages are accessible without a paid subscription in the reviewed material.
- No public API key requirement or per-call fee was established because no general public API was found.
- No numeric request-per-minute, requests-per-day or monthly quota was published for the public interactive report pages in the material reviewed.
- The public data pages should not be polled aggressively or scraped at high frequency, especially because no published quota or automated-use agreement was found.

“No published rate limit found” is not equivalent to unlimited automated requests. If the project needs scheduled automated extraction, request the supported access route and permissible frequency from DGCIS/Department of Commerce.

## 11. Licensing, reuse and redistribution — major restriction

The TIA metadata published by the Department of Commerce states:
- copyright in the trade data is reserved by DGCIS Kolkata;
- except for small portions used for non-commercial purposes with appropriate acknowledgement, data received by users must not be reproduced or re-disseminated without prior permission from the Director General, DGCIS Kolkata.

The TIA Portal privacy/data-source policy further states that:
- external source ownership and IP rights remain with the original providers;
- availability through the portal does not transfer ownership or IP rights;
- access, download, reproduction and subsequent use remain subject to provider terms/licensing;
- portal materials are not to be sold, licensed, redistributed or commercially exploited without prior written authorization from the Department and, where applicable, data providers.

The intended SupplySentry2 use (automated storage, aggregation, analytical transformation and public demonstration) may exceed the stated permission for small non-commercial portions. Obtain written permission from DGCIS/Department of Commerce before bulk storage, redistribution, dashboard display or publication of substantial extracts.

## 12. Data-quality and interpretation risks

Strengths:
- primary Indian government compilation (DGCIS);
- product detail to 8-digit ITC(HS);
- monthly import/export statistics;
- commodity-country and country-commodity views;
- port, state and district dimensions for selected data series;
- quantity and value information;
- explicit final/revised-final status labels in current MEIDB page.

Limitations:
- aggregate data only, no shipment, firm or supplier records;
- partner attribution often uses country of consignment for imports, not country of origin;
- no last-known export destination in the standard partner attribution described in DGCIS metadata;
- units can change by HS item and across periods;
- HS codes can be dropped or reallocated; this is particularly important from April 2026, when the live MEIDB page explicitly warns that code/unit changes may occur;
- revised-final/final data can replace earlier values;
- DGCIS release timing is delayed relative to the month being measured;
- report page formats and downloadable exports have not been validated;
- no documented public API;
- substantial reuse/redistribution restrictions.

For any time-series analysis, preserve:
- module name (MEIDB/FTSPCC/EIDB);
- HS code and classification version;
- commodity description and unit for each period;
- import/export/total-trade flag;
- value currency and basis (FOB/CIF);
- partner attribution type (consignment/origin/destination);
- data status (provisional/final/revised final);
- month and fiscal/calendar-year type;
- page update date and retrieval time.

Do not concatenate MEIDB, FTSPCC and EIDB values without confirming comparable definitions and classification. The 2026 HS/unit warning means a time-series join based only on code can become wrong.

## 13. Complementarity within SupplySentry2

TRADESTAT could complement:
- **UN Comtrade:** broad international reporter/partner/product trade analysis; TRADESTAT is India's official DGCIS presentation with India-specific details and selected port/state/district dimensions.
- **USGS MCS:** global production/reserves and U.S. import reliance; TRADESTAT can provide India's own import exposure by ITC(HS) code and trading partner.
- **WTO QR / ePing / DGFT:** product policy restrictions and regulation;
- **World Bank Pink Sheet / LME:** commodity price context;
- **Transport sources:** actual incidents/delays/closures. TRADESTAT is aggregated trade quantity/value and not an operations feed.

Potential relationship: identify India's historical import exposure for a material from a set of partner countries, use USGS or other sources to understand production concentration, then compare policy/disaster/conflict events and transport disruptions. It cannot identify which individual supplier or shipment is affected.

## 14. Practical testing status

**Completed:** reviewed current MEIDB monthly import/export pages, commodity-wise/country-wise/all-country report options, FTSPCC monthly page, annual EIDB page, current data availability/update labels, 2026 HS/unit warning, TradeStat help text, Department of Commerce monthly trade description, TIA public FAQ and DGCIS/TIA metadata describing compilation, aggregation, classification, recording basis, partner attribution, missing transaction-level data and copyright restrictions.

**Not completed:** no report was submitted through the web UI; no actual result table or Excel/CSV file was downloaded; no browser network calls were tested; no public API request was made; no file export format or rate limit was verified; no permission for automated storage/republication was requested.

A later Stage C test should:
1. use a normal browser/local PowerShell test of the current MEIDB report interface;
2. select one commodity HS8 code and one month, then test commodity-by-country and country-by-commodity output;
3. compare the same product/month in MEIDB and FTSPCC to understand differences;
4. record displayed currency, quantity/unit, HS code, partner attribution and status (final/revised);
5. download one report if the UI offers an export and inspect exact file format/headers;
6. test whether output is rendered server-side, downloadable or generated by an undocumented internal request; do not make that internal request a production dependency without confirmation;
7. compare the report with DGCIS official releases and preserve the source module/update date;
8. obtain written permission before bulk extraction, persistent storage or public display.

## 15. Provisional assessment

**Provisional fit: strong India-specific trade-exposure dataset, but not a real-time source and with significant reuse/access constraints.**

Reasons to keep:
- official India merchandise import/export data compiled by DGCIS;
- detailed ITC(HS) 8-digit product codes;
- partner, region and selected port/state/district breakdowns;
- monthly and annual history;
- quantity and value series;
- complements UN Comtrade and USGS with India's national trade view.

Reasons to constrain:
- no public documented general-purpose API;
- data delayed (TIA states after 45 days from month end);
- monthly series may be revised;
- HS codes/units can change and require version-aware mapping;
- partner-country attribution may be consignment rather than origin;
- no shipment/supplier/company detail;
- DGCIS copyright requires prior permission for more than small noncommercial portions to be reproduced or re-disseminated.

**Stage B disposition:** retain as a high-value India-specific trade-statistics candidate for later comparison with UN Comtrade. It may be a better India-focused view for some use cases, but it does not replace global bilateral trade coverage. Do not automate bulk extraction or publish the data until DGCIS/Department of Commerce confirms permissible use and an appropriate supported access method.
