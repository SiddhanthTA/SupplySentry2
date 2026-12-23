# API Testing Report — Initial Pass

**Report date:** 2026-12-23  
**Testing status:** first local PowerShell batch prepared; user execution pending.

## 1. Test environment and result interpretation

The hosted research runtime attempted direct HTTP access to external API hosts but could not resolve external DNS names. This is a restriction of the hosted runtime. It is **not** evidence that GDACS, Open-Meteo, PortWatch or any other source is unavailable.

The hosted tools could inspect official documentation and some provider metadata, but no source data endpoint is marked as endpoint-tested based on those documentation requests.

## 2. First local probe batch

Run from the repository root:

```powershell
git switch phase-2/source-feasibility
powershell -NoProfile -ExecutionPolicy Bypass -File .\experiments\source-probes\probe_public_sources.ps1
```

The script records a UTC timestamp for each request and performs one small GET request per URL.

| ID | Source | Method | Request | Expected native format | Endpoint status |
|---|---|---|---|---|---|
| P01 | GDACS | GET | Documented SEARCH endpoint, rolling seven-day window, EQ/TC/FL event types | GeoJSON | PENDING_LOCAL_TEST |
| P02 | Open-Meteo Marine | GET | Chennai coordinates, one-day wave forecast | JSON | PENDING_LOCAL_TEST |
| P03 | IMF PortWatch | GET | ArcGIS `FeatureServer/0/query`, max 3 records | ArcGIS JSON | PENDING_LOCAL_TEST |
| P04 | IMD Port Warning | GET | Current port warning records | JSON | PENDING_LOCAL_TEST |
| P05 | IMD Sea Area Bulletin | GET | Current sea-area bulletin | JSON | PENDING_LOCAL_TEST |
| P06 | IMD Coastal Bulletin | GET | Current coastal bulletin with port-signal field | JSON | PENDING_LOCAL_TEST |
| P07 | NGA WPI | GET | ArcGIS query, max 3 port records | ArcGIS JSON with geometry | PENDING_LOCAL_TEST |
| P08 | AviationWeather | GET | VOMM METAR in JSON | JSON | PENDING_LOCAL_TEST |
| P09 | USGS | GET | Past-day summary feed | GeoJSON | ENDPOINT_TESTED + RESPONSE_PARSED via hosted retrieval; feed metadata status 200, count 225, generated 2026-12-23T12:14:59Z. Local PowerShell probe still pending. |
| P10 | Copernicus EMS | GET | First three public mapping activations | JSON | PENDING_LOCAL_TEST |
| P11 | GloFAS | GET | Published flood-forecast product download API index | API response; native format to inspect | PENDING_LOCAL_TEST |
| P12 | Google News RSS | GET | Small India-edition search feed | RSS XML | PENDING_LOCAL_TEST |
| P13 | GDELT | GET | 7-day, five-article search | JSON | PENDING_LOCAL_TEST |
| P14 | UKMTO legacy endpoint | GET | Project-brief historical URL | JSON expected, not guaranteed | PENDING_UNVERIFIED_ENDPOINT |

The complete URLs are stored in `experiments/source-probes/probe_public_sources.ps1`.

## 3. What each test must establish

For every successful response, record:
- UTC request time and HTTP status.
- Content-Type and response size.
- Whether the body parses as its declared format.
- Top-level keys and a small example record.
- Actual record count returned by the small query.
- Identifier and date/timestamp field names.
- Coordinate/geometry type and coordinate order.
- Null/missing fields in the returned sample.
- Whether the source data itself is current, delayed, forecast or historical.

The script prints only compact summaries. It does not save a full copy of the feed or a large dataset.

## 4. Known documentation facts versus observed endpoint results

### Documentation facts already checked

- GDACS provides a documented event API and GeoJSON-oriented retrieval/search methods.
- Open-Meteo Marine documents wave variables and forecast/historical datasets.
- PortWatch's inspected daily port table metadata exposes a date, port ID/name/country, vessel-call and import/export field families. It is an ArcGIS table, not a spatial feature layer. The actual query result has not yet been inspected.
- IMD's current API reference lists port warning, sea-area bulletin, coastal bulletin (including a Port Signal field), cyclone track/geometry and river-basin QPF APIs. It also lists an NHAI category with highway nowcast and five-day warnings, but exact NHAI request URLs/schema remain unclear. The older IMD API guide says IP whitelisting was required for the older endpoint family; do not assume the same rule applies to the newer v1 API.
- NGA WPI's official service describes global port location/attribute query and download.
- Copernicus EMS exposes public activation metadata and links to published mapping products. GloFAS forecasts river discharge/flood probability, whereas Global Flood Monitoring (GFM) supplies satellite-observed flood extent; do not treat those as the same data type.
- AviationWeather's current official API docs use /api/site/metar and related /api/site paths; products include worldwide METAR/TAF/SIGMET in machine-readable formats. Provider cache refresh frequency is not the same as new observation issue frequency.
- FlightAware AeroAPI and Cirium Sky provide flight-status information, but are authenticated/commercial products with usage and rights limits; neither supplies cargo manifests. AAI's Indian portal requires registration/administrator approval and does not document a general public REST API.
- AviationWeather documents worldwide METAR/TAF/SIGMET, JSON/GeoJSON and other formats, 30 days of query history, 100 requests/minute, and a common maximum of 400 records per query.
- USGS defines its earthquake summary format as GeoJSON FeatureCollection with event ID, magnitude, place, time, updated time, alert/status, tsunami and point geometry; past-hour/day/7-day/30-day summary feeds are updated every minute.
- Google News RSS is not treated as a formally documented Google developer API.
- UKMTO's supplied legacy endpoint is not treated as an official supported API.

### Observed source data responses

**USGS — past-day earthquake GeoJSON (2026-12-23):**

- Retrieved feed: `https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson`
- Response content type: JSON.
- Feed metadata: `status = 200`, `count = 225`, `generated = 1798028099000` milliseconds, equivalent to `2026-12-23T12:14:59Z`.
- Root structure: `FeatureCollection`; each inspected feature includes a string `id`, `properties` and `geometry`.
- Sample property names include `mag`, `place`, `time`, `updated`, `url`, `detail`, `alert`, `status`, `tsunami`, `net`, `code` and `type`.
- Geometry: `Point`; coordinate order is longitude, latitude, depth.
- Some optional properties (for example `tz`, `felt` and `alert` in inspected examples) are null. This is expected source variability, not a parsing error.
- The feed's own `generated` timestamp is recorded. The hosted fetch did not expose a separately instrumented request timestamp, and the local PowerShell probe has not yet been run.
- Assessment: the endpoint and schema are usable for hazard discovery. This is not evidence of transport impact, and full-feed quality, history retention, licence/terms and local network behaviour remain to be checked.

All other source data endpoints remain pending local tests.

## 5. Phase 1 checks to confirm locally

GitHub Actions run [51324149362](https://github.com/SiddhanthTA/SupplySentry2/actions/runs/51324149362) completed successfully for the inspected base `main` commit (`03b8ff50b94e3acca0397ce38b60d16d70a41d07`), before Phase 2 branch commits were added. This is not a CI result for the Phase 2 branch. The checked workflow is configured to run on pushes to `main` and pull requests targeting `main`, so the Phase 2 branch has not triggered CI. No pull request has been opened. That workflow ran:
- `ruff check backend`
- `pytest`
- `npm run build`

This proves the corresponding CI checks passed in GitHub Actions. It does not prove the user's currently running Docker services are healthy or the PostGIS check passes locally.

From a PowerShell terminal in the local repository root, with Docker Desktop running:

```powershell
docker compose ps
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health"
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health/db"
```

Expected successful response shapes from the checked backend health route:

- API health: `status = ok`, `service = supplysentry2-api`
- Database health: `status = ok`, `database = connected`, `geospatial_extension = postgis_available`

The database endpoint executes `SELECT PostGIS_Full_Version()`, so a successful result confirms PostgreSQL connectivity and PostGIS availability for the running backend.

If the stack is not already running, do not change its configuration yet. First share the output of `docker compose ps` and the relevant failing request.

## 6. Deferred authenticated tests

Do not create keys or paid accounts for the first round.

- HERE and TomTom: API key required; compare coverage/quotas first.
- NASA FIRMS: free MAP_KEY requires registration; test only after the free key is obtained and the user explicitly wishes to do so.
- OpenSky: OAuth2/account access and intended-use permissions require review.
- FAA NOTAM: registration and service dataset signup required.
- EUROCONTROL EAD/MyEAD: data-user agreement and possible service charges.
- EM-DAT: registration and non-commercial licence terms.
- IMD: access method for newer API still needs clarification; do not send passwords or tokens in chat.

## 7. Test log template

When local results arrive, replace the status with an evidence record:

| Source | Request UTC | HTTP | Content-Type | Parse | Records | Key fields/geometry | Data date range | Result / issue |
|---|---|---:|---|---|---:|---|---|---|
| Pending | — | — | — | — | — | — | — | Awaiting local probe |

Never claim `ENDPOINT_TESTED` based on a documentation page or a successful DNS lookup alone.
