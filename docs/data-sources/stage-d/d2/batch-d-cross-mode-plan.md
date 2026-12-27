# D2-D — Cross-mode and Supporting Source Batch Plan and Runbook

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Batch:** D2-D — Cross-mode/supporting  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Status:** **TEST PACKAGE PREPARED; AWAITING USER-RUN OFFLINE VALIDATION**

## 1. Objective and boundary

D2-D individually evaluates three sources with different jobs:

1. **GDACS:** multi-hazard event discovery and contextual alerting.
2. **USGS Mineral Commodity Summaries 2026:** annual mineral production/reserves and U.S. salient-statistics benchmark context.
3. **UN/LOCODE:** standard trade/transport location identifiers and cross-source location matching.

These are not interchangeable datasets. GDACS can identify candidate events, but it does not establish an asset or shipment disruption. USGS MCS provides annual mineral context, not live outages or Indian import flows. UN/LOCODE standardises a trade-related location reference, not a terminal gate or berth coordinate. D2-D records each source's individual contribution and limitations. It does not conduct D3 source-combination/gap analysis or D4 final selection, and does not approve production integration.

## 2. Confirmed Stage C evidence to reuse

This batch deliberately reuses the completed Stage C evidence instead of issuing the same requests again. The default local input folders are the exact run locations reported in Stage C:

| Source | Stage C run | Existing evidence reused |
|---|---|---|
| GDACS | `data/source-experiments/stage-c/gdacs-pagination/run_20261224T125127Z/` | Two saved GeoJSON pages, pagination summary, offline pilot-proximity analysis, consolidated event/schema/time audit and event CSV |
| USGS MCS 2026 | `data/source-experiments/stage-c/usgs-mcs-2026/run_20261225T122542Z/` | Downloaded `MCS2026_Commodities_Data.csv`, SHA-256 manifest, request summary and optional XML request result |
| UN/LOCODE | `data/source-experiments/stage-c/unlocode/run_20261225T064619Z/` | Downloaded pre-release ZIP, SHA-256/CRC record, parsed global/India metrics and India candidate-location CSV |

The analyzer also discovers the latest qualifying `run_*` folder under each Stage C source directory by default. An explicit run directory can be supplied when local evidence has been moved to another drive.

### 2.1 GDACS — existing endpoint and findings

The Stage C test used the official documented custom-search route:

`https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH`

The documented search dimensions used were event type (`eventlist`: `EQ`, `TC`, `FL`), `fromdate`, `todate` and `alertlevel`; pagination uses `pagenumber`, with optional `pagesize`. The current Swagger describes the search operation as `GET /api/Events/geteventlist/search`, while the API quick-start gives the custom-search route `https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH`. The Stage C probe used that documented `/SEARCH` route. The documented result cap is 100 events per page; the `pagenumber` parameter was used for a two-page follow-up. The probe did not claim that two pages exhaust the query. The user-run sample returned 100 distinct IDs on each page and both pages reached the configured 100-record size.

The saved two-page sample contained 200 unique events: 182 earthquakes, 15 floods and 3 tropical cyclones. The audited sample contained 199 green and 1 orange alert. No returned point was inside the coarse pilot bounding box or within the 250 km pilot screening threshold of either port. The nearest returned point was more than 1,600 km away. These are point/vertex proximity screens, not hazard footprints or impact-radius calculations. All saved event timestamps were timezone-naive; this D2 analyzer does not assign UTC or infer timezone semantics.

**D2 action:** verify the saved event CSV reconciles with the audit summary, re-count event/alert distributions and preserve the query-cap, timezone and local-relevance limitations. Do not call the endpoint again for D2-D. The Stage C snapshot/update check was not run because the returned sample was geographically remote; a fresh call is not justified merely to create another request log.

Official references:
- [GDACS API Swagger](https://www.gdacs.org/gdacsapi/swagger/index.html)
- [GDACS API quick-start guide](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf)
- [GDACS Terms of Use, October 2025](https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Oct_25.pdf)

The March 2025 disclaimer linked by the API quick-start says that some notifications are algorithmically generated and can contain uncertainty or errors, are not a replacement for official national/local authority alerts, may require validation, and have no completeness/timeliness guarantee. The API quick-start explicitly says GDACS data are free and asks users to acknowledge the source as “Global Disaster Awareness and Coordination System, GDACS”. The API is therefore not treated as a paid-access or blocked source. Preserve attribution and the disclaimer; do not infer operational guarantees from access success.

### 2.2 USGS MCS 2026 — existing data file and parser

The Stage C run located the official MCS 2026 “Commodity Salient U.S. and World Statistics” item through the ScienceBase catalog, downloaded `MCS2026_Commodities_Data.csv`, and recorded its SHA-256. The core CSV retrieval succeeded. The optional XML metadata request returned HTTP 502 and was not retried. The user subsequently ran the corrected Stage C offline tests: 13/13 passed.

The exact legacy ScienceBase route pattern used by the existing Stage C probe was:

- Search: `GET https://www.sciencebase.gov/catalog/items?q=Mineral+Commodity+Summaries+2026&format=json&max=100`
- Item metadata: `GET https://www.sciencebase.gov/catalog/item/69837e43b66b01367d7ec7c7?format=json`
- CSV file: the download URL is selected from the `files` metadata returned by that item response. D2-D deliberately does not hard-code or call a separate file URL again.

These are the legacy ScienceBase catalog endpoints actually encoded in `probe_usgs_mcs_2026.py` v1.0.1. The downloaded CSV is the input to D2-D; no ScienceBase search, item lookup or file download is repeated.

The current Stage C parser is `experiments/source-probes/stage-c/probe_usgs_mcs_2026.py`, version **1.0.1**. D2-D imports its CSV decoding and parsing functions and re-parses the existing CSV. Version 1.0.1 applies the required-dimension gate to the six selected target-material groups while retaining whole-export missingness as a separate diagnostic. This avoids allowing unrelated qualitative Gemstones/Stone price rows to make the target-material records appear incomplete.

The six selected groups are lithium, nickel, cobalt, graphite, copper and rare earths. The Stage C evidence recorded 817 selected target-material rows. All selected rows had the required dimensions populated. World-production/reserves country rows, reporting years, units, notes and values must remain attached to their published definitions. Values such as `W`, `NA`, dashes, blanks and qualified text are not zero. The 2025 reporting-year values are estimates where the USGS publication identifies them as estimates. Rare-earth world tables are group-level; they do not establish country-level production for each individual magnet rare-earth element.

**D2 action:** verify the existing CSV hash against the Stage C manifest; re-run the repository's v1.0.1 parser against that local file; report per-material rows, world-section rows, countries, years, units and estimate markers. Do not redownload the CSV or retry the optional XML file.

Official references:
- [USGS MCS 2026 publication](https://pubs.usgs.gov/publication/mcs2026)
- [USGS MCS 2026 data release](https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release)
- [USGS data release DOI](https://doi.org/10.5066/P1WKQ63T)
- [ScienceBase API and web services](https://www.usgs.gov/sciencebase-instructions-and-documentation/api-and-web-services)
- [ScienceBase search-query documentation](https://www.usgs.gov/sciencebase-instructions-and-documentation/search-queries)

The official USGS data-release page labels the dedicated data release CC0 1.0 Universal; retain USGS attribution and the data-release DOI. The companion PDF may contain third-party material, which is outside the CC0 CSV assumption. USGS's current ScienceBase modernization notice says the current API remains operational during the transition but is planned for eventual retirement in June 2027. This is an endpoint lifecycle watch item, not a reason to invalidate the already downloaded data. A future production connector should use the DOI/data-release landing page and be checked against the replacement catalog/API before implementation.

### 2.3 UN/LOCODE — existing archive and pilot reference rows

The Stage C run downloaded the official latest pre-release ZIP after an explicit user confirmation. The run summary recorded the archive size, SHA-256 and ZIP CRC result. Three code-list CSV parts were parsed. The Stage C report recorded 116,476 global location rows and 1,341 India rows, with 1,339 distinct India country/location keys. Of the India rows, 918 had a non-empty coordinate and 911 parsed successfully. The remaining rows should not be assigned invented coordinates.

The exact Stage C acquisition routes were `GET https://unlocode.unece.org/publications/` followed by a preflight `HEAD` and, only after explicit confirmation, `GET https://unlocode.unece.org/downloads/unlocode-latest.zip`. The ZIP URL is a rolling `latest` pre-release, not a version-pinned archive. The reviewed public workflow is a publications-page plus ZIP-file download; no general-purpose public JSON API was established by the Stage C probe. D2-D checks the saved archive and does not make either request again.

The currently displayed official production edition is 2025-1 (January 2025). The pre-release is a rolling development snapshot and the Publications page showed it was last updated November 5, 2026 when the Stage C evidence was collected. The pre-release may change before an official publication; use the downloaded archive hash and retrieval time to identify the tested version.

Pilot candidate records from Stage C include:

| Code | Recorded place | D2 interpretation guardrail |
|---|---|---|
| `INMAA` | Chennai / ex Madras | Broad trade-location reference, not a dedicated Chennai Port terminal code |
| `INENR` | Ennore | Separate location reference with maritime function; no published coordinate in the tested release; do not label it a Kamarajar-specific terminal code |
| `INKAT` | Kattupalli | A distinct nearby location, not a substitute for Kamarajar Port |
| `INKTP` | Kattupalli Port | Separate code from `INKAT`; not a Kamarajar identifier |
| `INNSA` | Jawaharlal Nehru / Nhava Sheva | Appears in more than one name/change row; interpret with change/date, do not collapse solely by code |
| `INHAL` | Haldia | Area-level location reference; tested matched row has no published coordinate |
| `INKOC` | Kochi | Stage C row carries the `X` change indicator; do not select it as a canonical current entry without checking a later official edition |

The Recommendation's Function code `1` indicates that a maritime port exists within the coded location boundaries. It does not mean that the code denotes only the port. UN/LOCODE's location coordinates are recorded in degrees/minutes with one-minute resolution, approximately 1.8 km, and are not terminal/gate coordinates. Status and Change are reference-maintenance fields, not live operating status.

**D2 action:** verify the existing ZIP SHA-256 and all ZIP CRC records; reconcile the pilot candidate CSV row count with the Stage C summary; emit the specified candidate rows for review. Do not download a fresh rolling pre-release during D2-D.

Official references:
- [UNECE UN/LOCODE Publications](https://unlocode.unece.org/publications/)
- [UNECE Data Attributes](https://unlocode.unece.org/docs/data-attributes/)
- [UNECE Recommendation 16](https://unlocode.unece.org/recommendation16/)
- [UNECE Terms and Conditions](https://unlocode.unece.org/terms/)

The official site's footer says UN/CEFACT standards are free to use under CC BY 4.0, while the general site terms restrict personal/non-commercial copying, resale, redistribution and derivative works unless a more specific permission applies. The Stage C/D2-D review did not conclusively resolve whether the CC BY statement governs the raw downloadable archive and each intended downstream use. D2-D preserves this as **unresolved**; it does not grant permission for automated refresh, persistent storage, derived matching, dashboard display or redistribution.

## 3. D2-D analyzer and regression tests

Two Python 3.12 standard-library files accompany this plan:

- `experiments/source-probes/stage-d/analyze_d2d_cross_mode.py`
- `experiments/source-probes/stage-d/test_analyze_d2d_cross_mode.py`

The offline analyzer:

1. Locates the latest complete Stage C run for each source, or uses explicitly supplied run folders.
2. Checks the GDACS audit CSV against saved event totals and unique IDs, then reports event/alert distributions, geometry, point/vertex proximity, timestamp status, page-cap and rights limitations.
3. Verifies the USGS CSV SHA-256, imports the current Stage C v1.0.1 parser, and re-parses the local CSV. It does not make ScienceBase requests.
4. Verifies the UN/LOCODE ZIP SHA-256, checks ZIP CRCs, reconciles the India candidate CSV row count and extracts the seven named pilot/fallback candidate codes where present.
5. Writes `summary.json` plus four CSVs under `data/source-experiments/stage-d/d2-d-cross-mode/run_<UTC>/`.

The analyzer makes **zero network requests and zero database connections**. It does not alter Stage C input files, the ZIP archive, the project database, production code, agents, frontend or Git-tracked data. It fails closed if required input files, source hashes or the source summary/CSV reconciliations do not match. Local output is expected to remain ignored by Git.

The regression suite uses synthetic fixtures to test the analyzer's data contract and guardrails. It covers successful three-source reconciliation, offline-only operation, GDACS row-count and duplicate-ID checks, source-hash and ZIP integrity rejection, missing input handling, latest-run selection, plan generation and full output creation. The tests do not assert that the user's real Stage C data are valid; the analyzer performs those checks when it is run against the real local evidence.

## 4. Windows PowerShell runbook

Run from the repository root:

```powershell
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility

# 1. Run D2-D offline regression tests
py -3.12 .\experiments\source-probes\stage-d\test_analyze_d2d_cross_mode.py

# 2. Inspect the exact input paths/checks; zero network calls
py -3.12 .\experiments\source-probes\stage-d\analyze_d2d_cross_mode.py --show-plan

# 3. Run the offline D2-D analysis against the existing Stage C evidence
py -3.12 .\experiments\source-probes\stage-d\analyze_d2d_cross_mode.py
```

If your Stage C output folders are on another drive, keep them there and pass the exact run folders. Example:

```powershell
py -3.12 .\experiments\source-probes\stage-d\analyze_d2d_cross_mode.py `
  --gdacs-run-dir "E:\SupplySentry2-StageC\gdacs-pagination\run_20261224T125127Z" `
  --usgs-run-dir "E:\SupplySentry2-StageC\usgs-mcs-2026\run_20261225T122542Z" `
  --unlocode-run-dir "E:\SupplySentry2-StageC\unlocode\run_20261225T064619Z"
```

Use the actual path on your system if your folder names differ. Do not move or rename the source ZIP/CSV merely to satisfy the defaults. The analyzer's `--show-plan` displays which folders it found and performs no source reads or requests.

## 5. What to send back

After running the three commands, send:

1. Full terminal output from `test_analyze_d2d_cross_mode.py`.
2. Full `--show-plan` output.
3. Full analyzer terminal output.
4. Generated `summary.json`, `source_evidence.csv`, `gdacs_event_distribution.csv`, `usgs_material_coverage.csv` and `unlocode_pilot_candidates.csv`.
5. Any error/warning output.

Do not upload the UN/LOCODE ZIP, USGS original CSV or GDACS raw GeoJSON pages again unless a reported hash/schema/input problem makes a particular source file necessary. The analyzer only writes summaries and candidate crosswalk extracts; it does not copy the full provider datasets.

## 6. D2-D completion criteria

D2-D can be marked complete only after the user-run analyzer output is reviewed and each of the three sources has an individual written evaluation recording its actual evidence, unique contribution, limitations, practical availability and usage conditions. A passing regression suite is not a source-quality pass.

The batch conclusion must keep the following separate:
- GDACS: hazard discovery capability versus demonstrated local pilot relevance, query completeness and alert validation.
- USGS MCS: annual material benchmark value versus absent live disruption and Indian import-flow evidence.
- UN/LOCODE: cross-source location reference utility versus geographic precision, code/status semantics and unresolved reuse rights.

D2-D will not decide the combined portfolio or rank these sources against D2-A/B/C. That is the job of D3 and D4. D2-D does not close Stage C, and no source is approved for production integration by the test package.
