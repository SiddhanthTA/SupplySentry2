# Stage B source assessment — USGS Mineral Commodity Summaries (MCS) and 2026 Data Release

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; CSV download/schema parsing and selected-commodity quality checks remain pending.  
**Source role:** Mineral supply-chain baseline and historical context — production, reserves, imports, exports, prices, consumption, and import reliance.

## 1. What USGS provides

The U.S. Geological Survey (USGS) National Minerals Information Center publishes **Mineral Commodity Summaries (MCS)** annually. The 2026 edition contains more than 90 non-fuel mineral commodity chapters and covers materials from basic metals and industrial minerals through strategic/critical materials.

Relevant materials include:
- lithium;
- cobalt;
- natural graphite;
- nickel;
- copper;
- rare earths;
- manganese;
- silicon;
- tungsten;
- tantalum;
- tin;
- aluminum and other industrial metals.

Each commodity chapter includes information on events, trends and issues, domestic industry structure, government programs, tariffs, five-year salient statistics, and world production, reserves and resources.

The separate **Mineral Commodity Summaries 2026 Data Release** makes the numerical tables available as separate CSV files with metadata files. The official release description says it contains U.S. salient statistics and world production statistics for over 90 non-fuel mineral commodities.

## 2. What information it gives

The exact fields differ by commodity, but the MCS data/reports can include:

### United States statistics
- mine and/or refinery production;
- imports and exports;
- stocks;
- apparent consumption;
- prices;
- employment;
- recycling;
- net import reliance;
- import-source countries;
- tariffs and other government-related context.

### World supply statistics
- mine or plant production by country;
- world production totals;
- reserves by country;
- resources and country distribution;
- supply/production events, trends and issues.

The 2026 edition includes five-year U.S. salient statistics (2021–2025, with 2025 estimates where applicable) and world production/reserve tables. Individual chapters may include notes, withheld values and differing units.

The USGS explicitly marks values as estimated or withheld where appropriate. For example, a production figure can be withheld to protect company proprietary data. Missing/withheld values must not be converted to zero.

## 3. Why it may help SupplySentry2

This is a strong candidate for **material supply exposure context**.

It can help the project:
- identify which countries produce a tracked mineral;
- see whether world production is concentrated among a small set of countries;
- understand reserve distribution and potential supply concentration;
- estimate U.S. import reliance and leading import sources;
- identify changes in production, trade, prices, recycling or government policy;
- provide a baseline against which a later disruption can be interpreted.

For example, the 2026 lithium chapter reports estimated world mine production by country and reserves, as well as U.S. import reliance and the leading U.S. import sources. The 2026 edition also includes a separate chapter/table for natural graphite and rare earths.

**Critical scope limitation:** detailed salient statistics and import-source concentration are U.S.-focused. World production/reserves are country-level, but the dataset is not a complete global supplier-by-supplier view and does not give every country's imports, consumption, stocks or shipment flows.

It does not tell us:
- whether a particular mine has stopped operating today;
- whether a supplier has inventory;
- whether a specific cargo or shipment is delayed;
- whether a port, road, railway or airport is blocked;
- the exact production available to an individual company.

## 4. Official access points

- MCS 2026 publication page: https://pubs.usgs.gov/publication/mcs2026
- 2026 data release page: https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release
- 2026 data release DOI: https://doi.org/10.5066/P1WKQ63T
- MCS 2026 report DOI: https://doi.org/10.3133/mcs2026
- USGS Mineral Commodity Summaries landing page: https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries/
- USGS Mineral Supply Chain Analysis: https://www.usgs.gov/programs/mineral-resources-program/science/mineral-supply-chain-analysis
- USGS commodity statistics and information: https://www.usgs.gov/centers/national-minerals-information-center
- Example individual commodity chapters:
  - Lithium: https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lithium.pdf
  - Natural graphite: https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-graphite.pdf
  - Rare earths: https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths_ver.1.2.pdf

## 5. Access method and API status

### Download access

The MCS publication is available as:
- a complete PDF report;
- individual commodity chapter PDFs;
- a separate data release containing CSV table files and metadata.

The USGS landing pages and publication links are publicly accessible. The data release page describes the release as public.

### API status

**No public, documented REST API for querying MCS commodity statistics was identified in the reviewed official documentation.**

The data are distributed as downloadable files rather than as a live query endpoint. The USGS Science Data Catalog/ScienceBase provides metadata and download links. A catalogue metadata endpoint should not be confused with a commodity-statistics API.

This is therefore best treated as a periodically refreshed dataset, not a source that our collector polls for live commodity prices or disruptions.

## 6. Data formats and structure

Officially documented data formats:
- CSV files for separate data tables in the 2026 data release;
- metadata files describing the CSV tables;
- PDF report and individual commodity chapter PDFs.

The 2026 data release page states that the data are divided into separate table files (entities) in CSV format. A third-party index of the public data release lists files such as:
- a combined commodities data CSV;
- figure tables for minerals in the economy, net import reliance, major import sources and price/consumption growth;
- tables for industry trends, economic trends, state value/rank, export controls, trade agreements and critical-mineral end uses;
- a ZIP of mineral-industry trends and salient statistics.

The exact filenames, CSV headers, row counts, relationships and metadata schema should be confirmed from the current official data-release attachment list and parsed files. They have not been independently downloaded and parsed in this Stage B pass.

The PDFs are useful for human interpretation and narrative context, while the CSV release is the appropriate machine-ingestion starting point.

## 7. Geographic and temporal coverage

- The report is global in its **world production and reserves** sections.
- The detailed salient statistics and import-source measures are primarily for the **United States**.
- The 2026 data release metadata describes data years **2021–2025**.
- The MCS 2026 report describes its tables as the earliest comprehensive source of 2025 mineral production data for the world.
- The 2026 edition covers more than 90 non-fuel mineral commodities.

Be careful not to mislabel the source as a complete global trade database. It provides some global country-level mine production/reserve information and U.S.-specific trade/import-reliance statistics, but not bilateral global trade for every reporter/partner/product. UN Comtrade and Indian TRADESTAT answer a different question.

The 2026 lithium chapter, for example, separately reports U.S. statistics, U.S. import-source percentages and country-level global mine production/reserves. The chapter also explains that some data are estimated, revised or withheld.

## 8. Update frequency and historical depth

- The MCS is published annually.
- The 2026 edition was first posted on **6 February 2026** and its publication record shows a revision on **27 May 2026**, version 1.3.
- The separate 2026 data release is dated **18 September 2026**.
- The current MCS edition includes approximately five years of salient statistics (2021–2025), with the latest year estimated where needed.
- Previous annual editions are available through the MCS landing page, with publication years going back decades. Individual commodity history and data definitions can vary by edition.

Do not assume every historical edition uses the same column structure, commodity classification, units or exact methodology. For a multi-year backtest, each year's data release must be versioned and normalized carefully.

## 9. Pricing, authentication and usage limits

- The MCS report and data release are publicly downloadable.
- No paid subscription or API key is stated as necessary for the public PDF/CSV downloads.
- The official 2026 data release marks its rights as **CC0 1.0 Universal**.
- Since it is a file-download dataset rather than a documented data API, no API request quota or request-per-minute limit applies to querying the statistics; no numerical file-download rate quota was found in the official material reviewed.

Avoid repeatedly downloading the same release. A reasonable approach is to check for a new/revised annual release on a scheduled basis and retrieve only the new version.

## 10. Licensing and reuse

The official USGS 2026 data release page identifies the work as **CC0 1.0 Universal**. This is a public-domain dedication intended to permit broad reuse without copyright restrictions, including copying, adaptation and redistribution.

The report and data release should still be attributed as good scientific practice, even when the underlying data release is marked CC0. Preserve:
- USGS publication citation;
- data-release DOI;
- edition/version and publication date;
- access/retrieval date;
- original CSV metadata and notes.

Do not assume all third-party price inputs or source material quoted inside a commodity chapter are necessarily governed by the exact same rights. For the USGS-published data release itself, the official data-release rights field is CC0; if redistributing an embedded third-party figure or quoted proprietary price series, inspect that individual material's terms.

## 11. Data quality and interpretation risks

Strengths:
- primary-source government mineral statistics;
- coverage of more than 90 non-fuel commodities;
- both U.S. salient statistics and world production/reserve tables;
- useful indicators of import reliance and source-country concentration;
- CSV tables suitable for structured ingestion;
- public-domain CC0 data release;
- annual edition/revision history and stable DOI.

Limitations:
- annual cadence, not early warning;
- a substantial part of the salient statistics is U.S.-focused;
- latest year may be estimated;
- some values are withheld for confidentiality;
- country-level production/reserves do not identify individual mines, operators, contracts or suppliers;
- world production/reserve figures are not equivalent to bilateral trade flows or available export supply;
- commodity units, definitions and product coverage vary by chapter;
- CSV headers/relations must be inspected; matching commodity names across table files may require controlled aliases;
- not every mineral in the broader critical-minerals universe will have the same depth of coverage.

Keep each statistic's unit, year, estimate flag, note/footnote, country and source commodity label. Do not combine mine output, refined production, reserves and resources as if they were the same quantity.

## 12. Complementarity within SupplySentry2

This can complement sources already researched:

| Source | What it adds |
|---|---|
| USGS MCS | Baseline production, reserves, U.S. import dependence, source-country concentration and selected prices |
| UN Comtrade | Bilateral product trade quantities/values across reporting countries |
| Indian TRADESTAT | India-specific monthly product/country import-export statistics |
| World Bank Pink Sheet | Monthly global benchmark prices for selected commodities |
| WTO QR / ePing / DGFT | Product-level trade restrictions and regulatory changes |
| News / conflict / disaster sources | Event context that may affect mining, production or exports |
| Transport feeds | Actual movement/closure/delay information |

A useful relationship could be: USGS shows that a mineral's production is concentrated in a small set of countries; UN Comtrade/TRADESTAT shows which trading partners are supplying the destination market; a conflict/disaster/policy event is then recorded in one of those producing or exporting regions; transport feeds provide separate evidence of route impact.

The USGS data does not prove a current shortage or disruption. It supplies the baseline needed to estimate why a disruption in a particular producing region might matter.

## 13. Practical testing status

**Completed:** reviewed the official MCS 2026 publication record, version/revision information, 2026 data release description, published commodity list, USGS mineral-supply-chain overview, official Data Catalog metadata and CC0 rights field, and representative lithium/graphite/rare-earth chapter content.

**Not completed:** no CSV attachment was downloaded or parsed in this hosted research pass; exact CSV schema, row counts, missing-value codes, data relationships and revision history have not been verified locally. The official USGS publication/data pages include bot-verification/JavaScript requirements in the hosted browser, and one attempted PDF screenshot could not be retrieved. This is a hosted-research access limitation, not evidence that the files are unavailable to a normal user or local script.

A later Stage C validation should:
1. download the 2026 data release from the official USGS/ScienceBase attachment link;
2. record HTTP status, file names, byte sizes and SHA-256 hashes;
3. inspect all CSV headers, rows, units, notes and metadata;
4. verify the presence of lithium, cobalt, graphite, nickel, copper, rare earths and any other selected project materials;
5. compare a sample of CSV rows with the corresponding MCS PDF chapter;
6. check estimate/withheld flags and preserve footnotes;
7. compare one or two commodities across the 2025 and 2026 editions to understand revisions and schema stability;
8. keep the U.S.-specific statistics separate from world production/reserve statistics.

## 14. Provisional assessment

**Provisional fit: strong baseline/reference dataset for mineral supply-chain exposure; supporting source, not a live disruption feed.**

Reasons to keep:
- covers more than 90 non-fuel mineral commodities, including many battery/critical materials;
- country-level world production and reserve information;
- U.S. import reliance and import-source concentration;
- public CSV data release and CC0 1.0 rights;
- stable annual reports, tables and DOI;
- useful complement to trade flows, commodity prices, policy restrictions and event feeds.

Reasons to constrain:
- annual rather than operational update;
- U.S.-centric salient statistics;
- global trade coverage is not comprehensive;
- values can be estimated or withheld;
- no documented live REST API;
- no supplier, mine-level live status or shipment information.

**Stage B disposition:** retain as a high-value supporting baseline dataset candidate if the project includes critical-mineral or material-supply risk. It is likely worth using for project context/evaluation because it supplies production concentration and reserve baselines that ordinary news/transport APIs do not. It should not be counted as one of the live operational transport feeds.
