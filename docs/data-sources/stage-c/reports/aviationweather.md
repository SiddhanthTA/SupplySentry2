# Stage C — AviationWeather.gov Data API Feasibility Report

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Source:** AviationWeather.gov Data API  
**Pilot station:** Chennai International Airport, ICAO `VOMM`  
**Current status:** **DOCUMENTATION VERIFIED; LOCAL TEST PREPARED; ENDPOINT NOT YET TESTED**

## 1. Purpose and project role

AviationWeather.gov is being evaluated as an aviation-weather context source. The initial pilot is limited to VOMM and two products:

- **METAR:** terminal weather observation. Its observation/report time must be retained as an observation timestamp.
- **TAF:** terminal aerodrome forecast. Its issue time and validity interval must be retained separately from retrieval time.

The source does not provide flight status. A METAR or TAF must not be represented as confirmation of a flight delay, cancellation, airport closure, runway restriction or cargo disruption.

## 2. Official documentation findings

The current official Data API guide states:

- METAR and TAF are available worldwide.
- JSON is a supported response format for both products.
- The documented route is under `https://aviationweather.gov/api/site`; the guide's example uses `/api/site/metar?ids=KMCI&format=json`.
- A custom User-Agent is recommended for automated clients.
- The service rate-limits requests to 100 per minute; most endpoints return at most 400 entries.
- A valid request with no available data can return HTTP 204.
- The guide describes access to up to the previous 30 days of weather data.
- The provider asks clients to keep request scope and frequency limited.

These are documentation findings, not proof that VOMM currently returns records or that every intended downstream use is permitted.

## 3. Bounded local experiment

A standard-library Python 3.12 probe has been added:

`experiments/source-probes/stage-c/probe_aviationweather.py`

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_aviationweather.py
~~~

The probe requests one METAR and one TAF sample for VOMM; uses the documented `/api/site` route and `format=json`; sends a custom User-Agent and uses a 30-second timeout; makes no automatic retries and stops after HTTP 401, 403 or 429; records retrieval time, status, content type, response size, duration and SHA-256; preserves raw response bodies and writes a compact summary of actual fields and selected time/location/weather values; and saves outputs locally under `data/source-experiments/stage-c/aviationweather/`, excluded from Git.

**Execution state:** The probe has been prepared and committed to the research branch. It has not been run on the user's machine. No endpoint status, record count, VOMM coverage or data-quality result is claimed yet.

## 4. What the local output must establish

After the user runs the probe, inspect:

1. Whether each endpoint returns HTTP 200, 204, or an access/error response.
2. Whether the response is valid JSON with the expected record structure.
3. Whether returned records identify station `VOMM` and include usable coordinates.
4. For METAR, whether observation/report timestamps parse and are recent relative to retrieval time; inspect available wind, visibility, temperature, cloud and raw-report fields.
5. For TAF, identify the actual issue and validity fields returned; do not assume field names or infer forecast validity if absent.
6. Missing/null fields, duplicate records, unexpected station identifiers and timestamp anomalies.
7. Whether the response includes enough metadata to preserve source time separately from retrieval time.

A 204 is a valid no-data response, not an API failure. A 401/403 is an access stop, and 429 is a rate-limit stop. Do not bypass either.

## 5. Rights and use limitations

The reviewed API guide establishes a public machine-to-machine access path and technical restrictions. It does not, by itself, settle all terms for long-term persistence, derived analysis, dashboard display or redistribution of the returned content. Those conditions remain to be checked before integration or public demonstration. Preserve provider attribution and any applicable notices.

## 6. Preliminary assessment

**Documentation-level assessment: retain as a high-priority aviation-weather candidate.**

The documented worldwide METAR/TAF products match the project's aviation-weather context requirement. Whether it is technically useful at VOMM remains **untested** until the bounded local probe is run and reviewed. Whether the data may be stored and displayed in the intended project remains subject to terms review.

No source-level PASS, integration approval or claim of operational disruption detection is made at this stage.

## 7. Official references

- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/)
- [AviationWeather.gov data product information](https://aviationweather.gov/help/data/)