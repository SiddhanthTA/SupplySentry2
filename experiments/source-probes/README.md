# Read-only source probes

Run these scripts from the repository root in Windows PowerShell. Stage C probes perform bounded GET requests and print compact summaries; some preserve raw provider responses locally for reproducibility. They do not repeat calls to stress or test provider limits.

## Current Stage C instruction

Batch 1A Open-Meteo Marine's bounded technical sample has been run and reviewed. Batch 1B AviationWeather.gov's VOMM METAR/TAF endpoint and structure screen has passed. GDACS's endpoint and two-page pagination screens passed; the user has also completed the offline proximity analysis of the 200 saved features. No point was inside the pilot box or within 250 km of either port. The consolidated offline temporal/schema audit has now also been run and reviewed:

```powershell
py -3.12 .\experiments\source-probes\stage-c\validate_gdacs_saved_pages.py --run-dir .\data\source-experiments\stage-c\gdacs-pagination\run_20261224T125127Z
```

The audit made no network requests and passed the bounded schema/time/geometry checks for all 200 saved records: 200 unique IDs, no required-field gaps, one optional missing country value, no unexpected event/alert values, no timestamp parse failures or calendar-window anomalies, and no invalid coordinates. All three timestamp fields are timezone-naive, so their UTC convention is unresolved. Neither page proves query completeness because both reached 100 records. No event-detail geometry request or snapshot re-fetch is justified for this geographically remote sample. Rights remain conditional. Review the [GDACS Stage C report](../../docs/data-sources/stage-c/reports/gdacs.md).

The GDACS bounded two-page audit is complete for the saved 200 records; see the [GDACS Stage C report](../../docs/data-sources/stage-c/reports/gdacs.md).

## Next source: OSM via Geofabrik (one complete batch)

The full test plan and single-run probe are prepared. **The test has not been run and no regional PBF has been downloaded yet.**

Install the pinned PyOsmium wheel for Python 3.12:

```powershell
py -3.12 -m pip install --only-binary=:all: osmium==4.4.0
```

Then run from the repository root:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_geofabrik_osm.py
```

The probe checks the live Southern Zone PBF size and published extent for both ports, validates disk space, obtains the MD5 sidecar and requires you to type `DOWNLOAD` before downloading. The public PBF was listed at about 536 MB when researched; live size is rechecked. The disk-backed parser index also needs free space. Use `--output-dir "E:\SupplySentry2-StageC\geofabrik-osm"` only after replacing the example with the actual external-drive path if the repository drive lacks the required space.

The single run checks download integrity, full PBF parsing, pilot roads, geometry completeness, highway classes, access/vehicle attributes, port/facility tag/name candidates and road proximity to both ports. It writes a JSON summary and three CSV files under the chosen output directory. No project database or production files are modified. Keep all downloaded data and outputs out of Git.

After reviewing this source's complete output, prepare the next source's separate batch. Do not start UN/LOCODE, NGA World Port Index or OurAirports in parallel.

The older `probe_pilot_region.ps1` is a Stage B exploratory draft that bundles multiple providers and regions. It is **not** the Stage C current instruction. The general discovery probe is also not the current batch instruction. Follow the [Stage C experiment plan](../../docs/data-sources/stage-c/stage-c-experiment-plan.md) and [progress matrix](../../docs/data-sources/stage-c/stage-c-progress-matrix.md).

## Run

Before switching branches or pulling updates, inspect your local working tree and protect any uncommitted work. From the repository root:

```powershell
git status --short
git branch --show-current
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility
py -3.12 -m pip install --only-binary=:all: osmium==4.4.0
py -3.12 .\experiments\source-probes\stage-c\probe_geofabrik_osm.py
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
