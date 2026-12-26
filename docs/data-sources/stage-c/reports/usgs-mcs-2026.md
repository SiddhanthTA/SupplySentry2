# USGS Mineral Commodity Summaries 2026 — Stage C feasibility report

**Research date:** 2026-12-25  
**Research branch:** `phase-2/source-feasibility`  
**Source role:** Annual mineral production/reserves and U.S. salient-statistics context  
**Portfolio category:** Benchmark (source 14 of 14)  
**Status:** User-run CSV retrieval and target-row inspection complete; optional XML metadata retrieval returned HTTP 502; parser v1.0.1 target-row quality-gate correction committed; updated offline regression suite passed 13/13

## 1. Purpose and project fit

USGS Mineral Commodity Summaries (MCS) is an annual reference publication covering more than 90 nonfuel mineral commodities. The 2026 edition provides early 2025 mineral production estimates, and the companion MCS 2026 data release exposes machine-readable CSV tables extracted from the commodity chapters.

For SupplySentry2, this source is intended to provide **annual mineral-supply context**, especially country-level world production and reserves for lithium, nickel, cobalt, graphite, copper and rare earths. It can help establish which countries are important producers and how reported production/reserve figures vary by year and commodity.

This source is not a live disruption feed. It does not show India's import flows, individual supplier identities, shipments, port movements, factory inventories or current mine outages. UN Comtrade would be a complementary trade-dependency source if its separate usage-rights gate is resolved.

## 2. Official source and data access

Official publication:  
- MCS 2026 report: https://pubs.usgs.gov/publication/mcs2026  
- Report DOI: https://doi.org/10.3133/mcs2026  
- MCS 2026 data release: https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release  
- Data release DOI: https://doi.org/10.5066/P1WKQ63T  
- USGS Science Data Catalog record: https://data.usgs.gov/datacatalog/data/USGS%3A69837e43b66b01367d7ec7c7  
- ScienceBase API documentation: https://www.usgs.gov/sciencebase-instructions-and-documentation/api-and-web-services  
- ScienceBase search-query documentation: https://www.usgs.gov/sciencebase-instructions-and-documentation/search-queries  
- USGS reuse and credit policy: https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted

The official MCS 2026 data-release page says the database contains U.S. salient statistics and world production statistics for more than 90 nonfuel mineral commodities. It describes separate CSV table files with associated metadata files. Its stated rights are **CC0 1.0 Universal**. The Science Data Catalog record describes the dataset as data extracted from the MCS 2026 commodity chapters.

The official ScienceBase documentation supports JSON item retrieval using `?format=json`, JSON search using `/catalog/items?q=...&format=json`, and parent/child item organization. The probe therefore discovers the 2026 “Commodity Salient U.S. and World Statistics” item by title and reads its current file manifest, rather than hard-coding a file-download URL or ScienceBase item ID.

The expected structured file is `MCS2026_Commodities_Data.csv`. The probe requires exactly one matching attachment on the selected item. It also downloads one associated XML metadata file when one is attached. The exact item identity, item manifest, filename, file size, headers, row count and available metadata remain to be confirmed by the user-run test. No live request was made while preparing this package.

## 3. Bounded test design

The live probe makes at most **four sequential GET requests**:

1. Search the official ScienceBase catalog for the 2026 “Commodity Salient U.S. and World Statistics” item.
2. Retrieve the selected item's JSON metadata and attachment manifest.
3. Download only `MCS2026_Commodities_Data.csv`.
4. Download one associated XML metadata file if available.

The probe uses no login, API key, paid service, account creation, retries, pagination, bulk archive download, OCR, external parsing package or database changes. Each request has a fixed timeout and response-size cap. Only official ScienceBase/USGS hosts are allowed, including after redirects. A missing or ambiguous item/file fails closed; the probe will not silently substitute the PDF or another data release.

The 2026 publication includes the 2025 reference year. MCS figures for the latest year are estimates; the script records the 2025 rows and estimate markers found in their notes without assuming every row carries the same marker. Publication/release date, reporting year and retrieval time remain separate.

### Target material groups

| Material group | Purpose in the experiment |
|---|---|
| Lithium | Country-level production/reserves context |
| Nickel | Country-level production/reserves context |
| Cobalt | Country-level production/reserves context |
| Graphite | Country-level production/reserves context |
| Copper | Country-level production/reserves context |
| Rare earths | Country-level production/reserves context |

The parser matches the material names in the MCS chapter and commodity fields. It reports the actual labels returned by the source instead of converting them into more specific grades or products. In particular, “rare earths” is not equivalent to rare-earth permanent magnets.

## 4. Validation checks

The probe records and checks:

- ScienceBase search result identity and uniqueness of the intended 2026 child item;
- item JSON validity, file manifest, exact target CSV attachment and optional XML metadata attachment;
- HTTP status, final URL host, content type, declared size, actual size and request duration;
- CSV encoding (UTF-8 with optional BOM, with Windows-1252 fallback), headers, row/column counts and parse errors;
- records for all six target mineral groups;
- country-level rows in sections whose labels describe world production or reserves;
- country names and counts, year labels, section labels and source-provided units;
- missing required dimensions, duplicate candidate row keys and published value types;
- withheld, unavailable, dash, blank, text or qualified values without converting them to zero;
- 2025 estimate markers found in row notes and XML metadata attribute labels when supplied.

### Interpretation safeguards

1. **Values stay attached to their units.** Metric tons, thousand metric tons, percentages and monetary values are not interchangeable. The probe does not harmonize or sum unlike units.
2. **Published status markers are data.** Values such as `W`, `NA`, dashes, blanks and qualified text remain visible. Withheld values must not be interpreted as zero.
3. **Country coverage is not completeness.** The number of country rows is reported for the selected world-production/reserves sections. The probe does not claim that the list is exhaustive or that countries omitted from a table have zero production.
4. **Production, reserves and resources differ.** They must not be merged into one generic “supply” measure. Preserve the section and statistic definitions.
5. **The 2025 year is an estimate where the publication identifies it as such.** Do not present it as final measured output.
6. **Annual data is contextual, not operational.** It cannot independently confirm a current disruption, shipment delay, supplier relationship or Indian import dependency.

A result is a technical feasibility outcome only. A successful download does not itself approve production integration.

## 5. User-run retrieval and data inspection — 2026-12-25

The user-run probe completed as run `20261225T122542Z` using probe version `1.0.0`. All four planned requests were made sequentially within the cap:

| Request | Result |
|---|---|
| ScienceBase catalog search | HTTP 200; JSON; 2,220 bytes |
| ScienceBase item metadata | HTTP 200; JSON; 7,275 bytes |
| `MCS2026_Commodities_Data.csv` | HTTP 200; `text/csv`; 3,189,010 bytes |
| `MCS2026_Commodities_Data.xml` | HTTP 502; no body retrieved |

The selected item was **Mineral Commodity Summaries 2026 Data Release — Commodity Salient U.S. and World Statistics** (ScienceBase item `69837e43b66b01367d7ec7c7`). The downloaded CSV parsed as Windows-1252 into **8,886 rows and 12 columns**. Its SHA-256 is `582a0aa231aea53d8a97dc8d1cd3dfa5f885cf3760353e3d029d7f0ae4fbaaf5`.

The original v1.0.0 parser selected 817 rows across the six target groups and found no duplicate candidate row keys. Its full-export blank-dimension check counted 15 rows with an empty `Unit`, and consequently marked the CSV CONDITIONAL. Direct inspection of the uploaded original CSV and selected-row export established that:

- **All 817 selected target-material rows have all nine required dimensions populated, including `Unit`.**
- The 15 blank-`Unit` rows are outside the six target groups: five qualitative Gemstones price rows and ten Stone (Dimension) price rows. Their published values say that prices are variable by size/type/quality; these are not missing units in the selected mineral records.
- No selected target row has a blank required dimension.

The v1.0.1 correction now evaluates the required-dimension quality gate on selected target-material rows while retaining a separate `all_rows_missing_dimension_counts` diagnostic for the complete USGS export. Two regression tests cover both cases: an unrelated qualitative price row must not fail the target gate, while a target-material row missing a required unit must remain CONDITIONAL. The user subsequently ran the updated v1.0.1 offline suite: **13/13 tests passed**. **Do not repeat the four-request live probe just to validate this parser-only correction.**

### Observed target coverage

| Target group | Selected rows | World-section rows | Country rows (excluding aggregate labels) |
|---|---:|---:|---:|
| Lithium | 74 | 36 | 10 |
| Nickel | 127 | 33 | 9 |
| Cobalt | 102 | 42 | 12 |
| Graphite (natural) | 105 | 60 | 19 |
| Copper | 194 | 95 | 17 |
| Rare earths | 215 | 54 | 16 |

The rare-earth figure needs careful interpretation. The country-level world production/reserves table is for **rare earths as a group**. The CSV also has individual-element rows, including neodymium, praseodymium, dysprosium and terbium, but those are U.S. salient-statistics price records rather than country-level world production/reserve tables. Some element-specific import-source rows are also U.S. import context, not Indian import data. Do not describe this file as providing country-level production for each magnet rare-earth element.

2025 appears as the latest reference year in the selected records, but it is the publication's estimated year where identified. Preserve the estimate flags/notes and distinguish the reporting year from retrieval date.

**Interpretation of the run:** the CSV download and target-material structure/coverage are a useful technical result for annual benchmark context. The overall run remains CONDITIONAL because the optional XML metadata attachment returned HTTP 502 and the original v1.0.0 global missing-unit gate was overly broad. The XML result was not retried. The v1.0.1 regression suite passed **13/13**; no production integration is approved.


## 6. Rights and attribution

The USGS MCS 2026 data-release page marks the data release as CC0 1.0 Universal. USGS policy says USGS-authored or produced data and information are generally in the U.S. public domain and asks users to acknowledge USGS as the source. The companion MCS PDF separately warns that some material within the report may be copyrighted by third parties and requires permission from those copyright owners.

For this experiment:
- use the dedicated CC0 data-release CSV and its metadata, not third-party report images;
- cite the data release as: National Minerals Information Center, 2026, *Mineral Commodity Summaries 2026 Data Release*, U.S. Geological Survey, https://doi.org/10.5066/P1WKQ63T;
- cite the companion publication as: U.S. Geological Survey, 2026, *Mineral commodity summaries 2026* (ver. 1.3, May 2026), https://doi.org/10.3133/mcs2026;
- retain source/edition/version context and do not imply that derived or transformed results are official USGS statements;
- review third-party materials separately before reproducing content from the PDF.

The rights status is distinct from technical quality. The dedicated data release's CC0 mark is materially clearer than the unresolved automated-use wording found for UN Comtrade.

## 7. Offline tests and user commands

The probe and tests use only the Python 3.12 standard library. No new package installation is required.

From the repository root in Windows PowerShell:

```powershell
py -3.12 .\experiments\source-probes\stage-c\test_usgs_mcs_2026.py
```

Then print the bounded test plan without making requests:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_usgs_mcs_2026.py --show-plan
```

After reviewing the plan, run the user-controlled bounded retrieval:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_usgs_mcs_2026.py
```

Expected local outputs are written beneath:

`data/source-experiments/stage-c/usgs-mcs-2026/run_<UTC timestamp>/`

The run folder contains the downloaded source CSV, the selected-material subset CSV, the XML metadata file when supplied, and `summary.json`. Do not commit generated run outputs or downloaded data to Git.

## 8. Current decision

**Current state:** `ENDPOINT_TESTED; CSV_RETRIEVED_AND_PARSED; TARGET_ROWS_HAVE_COMPLETE_REQUIRED_DIMENSIONS; TARGET_GROUP_COVERAGE_REVIEWED; OPTIONAL_XML_METADATA_HTTP_502; V1.0.1_OFFLINE_TESTS_13_OF_13_PASS`.

**Stage C interpretation:** the core CSV retrieval, parsing and selected-target-row quality screen pass on the supplied user-run sample and direct file inspection. The overall run remains conditional because the optional XML metadata request returned HTTP 502, although the core CSV and target-row validation passed and the updated v1.0.1 regression suite passed 13/13. Retain USGS MCS 2026 as a useful annual mineral benchmark candidate, with the aggregated rare-earth coverage limitation recorded. Compare its incremental value against the other benchmark sources before final source selection. This is not production integration approval.
