# Read-only source probes

Run these scripts from the repository root in Windows PowerShell. Stage C probes perform bounded GET requests and print compact summaries; some preserve raw provider responses locally for reproducibility. They do not repeat calls to stress or test provider limits.

## Current Stage C instruction

Batch 1A Open-Meteo Marine's bounded technical sample has been run and reviewed. Batch 1B AviationWeather.gov's VOMM METAR/TAF endpoint and structure screen has passed. GDACS's endpoint and two-page pagination screens passed; the user has also completed the offline proximity analysis of the 200 saved features. No point was inside the pilot box or within 250 km of either port. The consolidated offline temporal/schema audit has now also been run and reviewed:

```powershell
py -3.12 .\experiments\source-probes\stage-c\validate_gdacs_saved_pages.py --run-dir .\data\source-experiments\stage-c\gdacs-pagination\run_20261224T125127Z
```

The audit made no network requests and passed the bounded schema/time/geometry checks for all 200 saved records: 200 unique IDs, no required-field gaps, one optional missing country value, no unexpected event/alert values, no timestamp parse failures or calendar-window anomalies, and no invalid coordinates. All three timestamp fields are timezone-naive, so their UTC convention is unresolved. Neither page proves query completeness because both reached 100 records. No event-detail geometry request or snapshot re-fetch is justified for this geographically remote sample. Rights remain conditional. Review the [GDACS Stage C report](../../docs/data-sources/stage-c/reports/gdacs.md).

The GDACS bounded two-page audit is complete for the saved 200 records; see the [GDACS Stage C report](../../docs/data-sources/stage-c/reports/gdacs.md).

## Completed source: OSM via Geofabrik

The user-run Geofabrik/OSM batch `20261224T132706Z` is complete. The 536.27 MiB Southern Zone PBF passed MD5 verification and full parsing. The pilot contained 288,514 highway ways, with all 2,388,052 road-way node references resolved. Retain OSM as a static road-network/reference candidate only: vehicle restrictions and HGV attributes are sparse, and the asset CSV does not contain assembled port way/relation geometries. ODbL intended-use review remains open. Do not repeat the large PBF scan for this initial screen. See the [Geofabrik/OSM report](../../docs/data-sources/stage-c/reports/geofabrik-osm.md).

## Completed source: UN/LOCODE

The user-run UN/LOCODE batch `20261225T064619Z` completed. The 13.26 MB official UNECE pre-release ZIP passed CRC validation and its three code-list CSV parts parsed into 116,476 global location rows. India coverage was 1,341 rows / 1,339 unique country/location codes; 44 candidate rows matched the selected transport-place name groups and 911 India coordinates parsed successfully. Retain UN/LOCODE as a conditional multimodal location-reference source, not a precise port/terminal geocoder. The report covers missing coordinates, repeated/change entries, status history, malformed values and a dataset-specific rights question. See the [UN/LOCODE validation report](../../docs/data-sources/stage-c/reports/unlocode.md).

The probe was refined after result review to parse the publication edition text correctly, distinguish historical `QQ`/`RR` status values from unknown statuses, treat `---` as an IATA placeholder, and emit all India duplicate keys. The original run remains the evidence record; these refinements do not imply it was re-run. No second ZIP download is required for this initial screen.

## Deferred source: NGA World Port Index

NGA WPI is **deferred, not rejected**, after three unsuccessful live-access attempts:

- Official publication CSV endpoint: HTTP 503 at HEAD preflight (`20261225T070837Z`).
- Official ArcGIS Feature Service via `urllib`: Windows `WinError 10054` connection reset (`20261225T072038Z`).
- Same Feature Service via `requests`: read timeout after 12 seconds (`20261225T072742Z`).

No WPI records were retrieved, so there is no data-quality or pilot-coverage result. Repeated retries are paused. The probes and diagnostic remain in the repository for later reuse:

- `experiments/source-probes/stage-c/probe_nga_wpi_feature_service.py`
- `experiments/source-probes/stage-c/probe_nga_wpi_requests.py`
- `experiments/source-probes/stage-c/probe_nga_world_port_index.py`

WPI may add port-specific reference attributes such as harbor characteristics, depths, vessel size limits, facilities, pilotage and VTS beyond UN/LOCODE/OSM. It does not provide live port operations. Revisit only if a concrete gap in those attributes remains after the core source set is evaluated. See [the NGA WPI Stage C report](../../docs/data-sources/stage-c/reports/nga-world-port-index.md).

**Completed next source: OurAirports**, tested separately as an aviation reference dataset. The test run and review are complete; it remains a conditional static-reference candidate.


## Completed source: OurAirports

The dedicated reference-data probe is:

`experiments/source-probes/stage-c/probe_ourairports.py`

Run it from the repository root in Windows PowerShell:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ourairports.py
```

It downloads four official CSV files once each (airports, runways, countries and regions), sequentially. It uses Python's standard library, a 45-second timeout, a 35 MiB per-file cap and no automatic retries. It validates the CSV schemas, global/India airport records, code fields, coordinates, country/region crosswalks, runway foreign keys and selected airport/runway records for Chennai VOMM, Mumbai VABB, Visakhapatnam VOVZ, Kolkata VECC and Cochin VOCI.

User-run batch `20261225T100403Z` completed: four HTTP 200 downloads, all four CSVs parsed, and independent SHA-256 checks matched the summary. India contained 661 airport/facility rows with valid coordinates; all region references resolved. There were 300 India landing surfaces and all runway-to-airport references resolved. Retain as a conditional static reference candidate, not a live operational source. The two Visakhapatnam records are INS Dega (VOVZ) and Bhogapuram (VOVI/VTZ), not duplicates. The probe was updated for this transition and for the `closed` / `closed_airport` dictionary mismatch; no rerun is needed. The CSV snapshots and `summary.json` remain local and must not be committed. See the [OurAirports Stage C report](../../docs/data-sources/stage-c/reports/ourairports.md).



## Completed initial screen: IMF PortWatch

User-run batch `20261225T102714Z` returned HTTP 200 and valid JSON for all nine requests. The port-reference query found distinct Chennai (Madras) `port235` and Kamarajar Port `port534` records. Each daily series reported 2,909 rows, with the oldest inspected row dated 2019-01-01 and the latest five rows covering 2026-12-14 through 2026-12-18. The ten latest rows had 200/200 numeric metric values, no negative values, and consecutive dates. A few one-unit metric-tonne arithmetic residuals are recorded in the report.

The observation date was seven days old at retrieval. Treat PortWatch as weekly refreshed aggregate/historical port context, not a same-day operational feed. The Kamarajar row's `IN ENR` field is an Ennore-area cross-reference, not proof of a dedicated terminal code. Systematic-use rights remain open. The original run emitted a non-fatal Python docstring `SyntaxWarning`; the probe was corrected after the run and the submitted evidence was not rerun. See the [IMF PortWatch Stage C report](../../docs/data-sources/stage-c/reports/imf-portwatch.md).

The dedicated Stage C probe is:

`experiments/source-probes/stage-c/probe_imf_portwatch.py`

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_imf_portwatch.py
~~~

It queries the current PortWatch port-reference layer for India-only Chennai/Madras/Kamarajar/Ennore-name candidates, then checks the daily activity table for at most three candidate Port IDs. For each it requests a total row count, the oldest available row and up to five latest daily rows. The hard cap is 12 sequential GET requests, with no automatic retries, API key, account or paid service.

This is deliberately not a full time-series extract. The IMF terms restrict bulk automated downloads without explicit permission. The script preserves only a compact local `summary.json`; do not commit it or any output. It does not automatically merge Ennore-name records into Kamarajar. Review the [IMF PortWatch Stage C report](../../docs/data-sources/stage-c/reports/imf-portwatch.md).

**Do not run the older `probe_pilot_region.ps1` or `probe_public_sources.ps1` for this source test.** Those are broad multi-source / generic probes, not the dedicated single-source Stage C validation.

## Prepared source: IPA daily vessel-position reports

The dedicated Stage C probe is:

`experiments/source-probes/stage-c/probe_ipa_vessel_position.py`

Install the pinned parser dependency:

~~~powershell
py -3.12 -m pip install -r .\experiments\source-probes\stage-c\requirements-ipa.txt
~~~

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ipa_vessel_position.py
~~~

It makes one request to the official IPA Reports & Statistics index and up to five requests for the latest five distinct dated vessel-position PDFs (six GET requests maximum). It records index listing dates separately from PDF `as on` dates, saves PDFs locally, validates file signatures/hashes/page counts, extracts text with `pypdf` and checks all port rows, Chennai/Kamarajar counts, remarks, totals and gaps. No API key, login, retries, pagination, OCR, full archive download or database change is used.

The local output is under `data/source-experiments/stage-c/ipa-vessel-position/`, containing `summary.json` and downloaded PDFs. Do not commit the output. Share terminal output and summary for review. See the [IPA Stage C report](../../docs/data-sources/stage-c/reports/ipa-vessel-position.md).

## Run

Before switching branches or pulling updates, inspect your local working tree and protect any uncommitted work. From the repository root:

```powershell
git status --short
git branch --show-current
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility
# Run only the source-specific probe documented in its Stage C section.
```

For PowerShell 7, `pwsh -NoProfile -File ...` is also fine.

## General discovery probe: `probe_public_sources.ps1`

This first-pass script makes 14 small requests across the broad candidate set. It is useful for an initial overview, but its PortWatch query is generic and does not compare the candidate port IDs.

## Focused pilot probe: `probe_pilot_region.ps1`

After switching to the research branch, use this focused script to compare five candidate regions: Chennai–Ennore–Kamarajar, Mumbai–JNPA / Navi Mumbai, Visakhapatnam, Kolkata–Haldia and Cochin–Kochi. It:

- queries the PortWatch India port reference rows and filters for candidate ports in all five regions;
- reads the PortWatch daily table metadata and requests up to five latest rows for each matched port ID;
- queries IMD Port Warning, Sea Area Bulletin and Coastal Bulletin v1 endpoints, plus district-wise warning, district-nowcast and river-basin QPF APIs, without credentials or access-control workarounds;
- checks the CWC Advisory Flood Forecast portal's current model-run timestamp and prints page script references for further data-endpoint investigation;
- uses the documented INCOIS ERDDAP advanced search endpoint for wave-related datasets and prints candidate IDs, titles and summaries;
- queries Open-Meteo Marine once per candidate region using a matching PortWatch port coordinate;
- queries one recent global GDACS event sample and prints event properties/geometry for later review;
- runs one 30-day location-focused Google News RSS search per region and prints only title, publisher, published time and link;
- queries AviationWeather METAR and TAF for Chennai (VOMM), Mumbai (VABB), Visakhapatnam (VOVZ), Kolkata (VECC) and Cochin (VOCI);
- reports status/content type and compact data samples; it does not save the full responses.

Run the focused script **instead of** the general script for this five-region comparison. Do not run both in the same test session, because that would repeat some provider requests. The focused script does not require API keys and does not save full responses.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\experiments\source-probes\probe_pilot_region.ps1
```

## What is tested by the general discovery probe

- GDACS recent event feed
- Open-Meteo Marine forecast at Chennai
- IMF PortWatch daily port activity service
- IMD port warning, sea-area bulletin and coastal bulletin (includes port-signal text)
- NGA World Port Index query
- AviationWeather METAR for Chennai airport (VOMM) in the broad discovery probe; the focused pilot probe checks VOMM/VABB/VOVZ/VECC/VOCI
- USGS global earthquake daily GeoJSON feed
- Copernicus EMS first three public mapping activations
- GloFAS published flood-forecast product download API index
- Google News RSS search feed
- GDELT DOC 2.0 news search
- The historical UKMTO endpoint supplied in the project brief

The UKMTO URL is explicitly treated as an **unverified legacy endpoint**, not as a confirmed official public API.

## Safety and interpretation

- Each URL is requested once per script run. Do not loop or repeatedly rerun it to test rate limits.
- No API keys, passwords or account tokens are included.
- Do not paste any secrets in chat. The script does not need them.
- HTTP 200 proves only that a response was returned. We still need to verify whether the payload contains useful, current, correctly located records.
- HTTP 204 may be a valid no-data response for a specific query. A 403 may indicate access control or IP restrictions. A 429 means stop and respect the provider's rate limit.
- The report prints response keys and a small sample only. It does not archive whole feeds or news articles.
- If a source fails, share the source name, HTTP status/error, content type and response snippet. Remove any personal or secret values before sharing.

## Tests deliberately deferred

HERE, TomTom, NASA FIRMS and OpenSky require API keys, account access or a licensing/permission review for the intended usage. FAA NOTAM machine-to-machine access requires registration and a service agreement. Do not create credentials or accept paid terms just for this first test round.


## Road traffic alternatives — Mappls World and ArcGIS Traffic Map Service

The Reclaim.city v1.0.1 correction is already in the research branch. Rerun only its offline suite; do not repeat the completed eight-request live run.

### Mappls World

```powershell
py -3.12 .\experiments\source-probes\stage-c\test_mappls_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_mappls_traffic.py --show-plan
```

Live mode is a separate five-request cap and requires a Mappls World key plus reviewed transient-test terms. The script writes no API response or derived records because the current traffic flow and incident API references say the answer is not cacheable. See [Mappls World Stage C report](../../docs/data-sources/stage-c/reports/mappls-traffic.md).

### ArcGIS Traffic Map Service

```powershell
py -3.12 .\experiments\source-probes\stage-c\test_arcgis_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_arcgis_traffic.py --show-plan
```

**Do not run ArcGIS live mode without written Esri permission for the benchmark/identify test, explicit rights for the intended processing of Resultant Output, and account billing review.** The probe's three confirmation switches do not replace a written agreement. See [ArcGIS Traffic Map Service Stage C report](../../docs/data-sources/stage-c/reports/arcgis-traffic-service.md).
