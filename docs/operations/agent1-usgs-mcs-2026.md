# Agent 1: USGS MCS 2026 integration

## Purpose and bounded scope

USGS Mineral Commodity Summaries (MCS) 2026 is an annual historical benchmark for the six researched EV material groups: lithium, nickel, cobalt, natural graphite, copper and rare-earth groups.

The connector discovers the official ScienceBase item titled **Mineral Commodity Summaries 2026 Data Release — Commodity Salient U.S. and World Statistics**, then downloads only the MCS2026_Commodities_Data.csv file. It does not download the companion PDF or optional XML attachment.

The dedicated data release is marked CC0 1.0 Universal. The importer retains the original CSV as a SHA-256 content-addressed snapshot and creates source records for selected target-material rows. It preserves each original CSV field as text, including units, year labels, W, NA, dash markers, blank fields, notes and estimate qualifiers.

The expected Stage C reference file contained 8,886 rows and 12 columns, with 817 selected rows across the six material groups. The connector does not hard-code that row count as a permanent requirement: it checks the required schema, the presence of all six groups and completeness of the required fields in selected rows. If the provider changes the data, the new hash and actual counts are stored.

## Interpretation limits

- The dataset is an annual mineral-market benchmark, not a live disruption feed.
- World production and reserves are not import flows, proof of mine origin, or India-specific supplier/import dependencies.
- The 2025 reference-year values are estimates where the original row notes say so. The connector preserves the exact notes and does not label those values as final observed production.
- Rare-earth world production/reserve rows are group-level. They do not provide country-level production for every individual magnet rare-earth element.
- Do not convert W, NA, dashes, blanks or qualified text to numeric zero.
- Do not add values with different units or statistic definitions.
- The source does not establish that a supplier or shipment in the synthetic VoltEdge network depends on a specific producing country.

Every ingested row receives HISTORICAL_BENCHMARK provenance. An exact four-digit Year value is also represented as a reporting-period range in the database. The original year text remains unchanged in the raw row. Publication date, reporting year and retrieval time remain separate.

## Source review and execution

The source-review command records the narrow CC0 review in source_registry. It makes no provider request:

    cd <repository>\backend
    python -m app.ingestion.cli review-usgs-mcs-2026 --confirm-usgs-cc0-review

Check eligibility without contacting USGS:

    python -m app.ingestion.cli check USGS_MCS_2026

Only after the review is recorded, an explicit user-initiated retrieval can run:

    python -m app.ingestion.cli run USGS_MCS_2026 --allow-network

The connector makes three logical requests on a normal run: ScienceBase search, selected item metadata and the exact CSV attachment. It uses bounded retries and a maximum of five redirects per request. Every actual request attempt is stored. Only HTTPS ScienceBase/USGS hosts are allowed, including after redirects. The CSV response is capped at 20 MB; search and item metadata have smaller caps. HTTP 401/403 responses are not bypassed.

No scheduler or unattended polling is enabled.

## Stored evidence

The ingestion run stores:

- one raw CSV snapshot, its content hash, retrieval time, file size, media type, source URL and dataset edition;
- ScienceBase item ID/title, dataset DOI 10.5066/P1WKQ63T, publication DOI 10.3133/mcs2026, CC0 attribution and parser summary in snapshot metadata;
- one source record per selected original CSV row, retaining the complete original row as strings;
- a stable full-row SHA-256 record hash and CSV row locator;
- HISTORICAL_BENCHMARK provenance for every source record;
- the reported year as a reporting-period range only when it is an exact four-digit year;
- ingestion attempts, errors, retry information and parser warnings.

The Stage C reference CSV SHA-256 was:

    582a0aa231aea53d8a97dc8d1cd3dfa5f885cf3760353e3d029d7f0ae4fbaaf5

The actual retrieved hash is always retained. A difference from the Stage C reference hash is not silently treated as identical data; inspect the new CSV snapshot and metadata before relying on it.

## Automated tests

Offline tests use synthetic CSV fixtures and mocked HTTP responses. They cover:

- all six material groups and source-row preservation;
- UTF-8/BOM and Windows-1252 decoding;
- missing required dimensions and unrelated qualitative rows;
- W and NA value preservation;
- duplicate candidate-key reporting without key-only deduplication;
- exact ScienceBase item and CSV attachment selection;
- no optional XML/PDF download;
- blocked HTTP responses and external-host redirect refusal;
- source-specific provenance and reporting-period persistence in the PostgreSQL integration test.

Normal CI does not contact USGS. The live CSV retrieval occurs only when the user explicitly runs the CLI command above.
