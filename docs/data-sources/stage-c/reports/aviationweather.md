# Stage C — AviationWeather.gov Data API Feasibility Report

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Source:** AviationWeather.gov Data API  
**Pilot station:** Chennai International Airport, ICAO `VOMM`  
**Current status:** **BOUNDED VOMM ENDPOINT TEST PASSED; RIGHTS AND BROADER COVERAGE REVIEW PENDING**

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

**Execution state:** The user ran the prepared probe on 2026-12-24. The VOMM METAR/TAF retrieval and parsed sample are recorded in Section 4 below. The result is a bounded one-time endpoint/structure screen, not a repeatability or broader-coverage test.

## 4. Bounded local result — 2026-12-24

The user ran the probe on Windows with Python 3.12. Run ID: `20261224T123358Z`; station: `VOMM`.

| Product | HTTP | Parsed records | Response size | Request time |
|---|---:|---:|---:|---:|
| METAR | 200 | 1 | 419 bytes | 0.668 s |
| TAF | 200 | 1 | 1,872 bytes | 0.600 s |

Both endpoints returned JSON and the probe parsed each record as an object. The METAR record identified `VOMM` / Chennai International, with coordinates `12.994, 80.18`. The report/observation time was `2026-12-24T12:30:00Z`; retrieval was at `12:33:58Z`. Available fields included temperature 27°C, dew point 23°C, wind 070° at 7 knots, visibility 6,000 m in the raw report, altimeter 1012 hPa, cloud cover FEW at 2,000 ft, and decoded flight category `MVFR`. The parsed numeric visibility field was 3.73, consistent with 6,000 m expressed in statute miles.

The TAF was issued at `2026-12-24T11:00:00Z` and was valid from `2026-12-24T12:00:00Z` through `2026-12-25T18:00:00Z`. Four forecast segments were returned, including a temporary `TEMPO` period from `2026-12-25T00:00:00Z` to `03:00:00Z` with fog (`BR`) and raw visibility of 1,500 m. The structured visibility value for that segment was 0.93, consistent with the raw metric value converted to statute miles.

The source provides distinct observation and forecast times, which is useful for temporal handling. The two products must remain separate. These are one-time samples, not a persistence, completeness, forecast-accuracy or operational-impact test. One record per endpoint does not establish duplicate behaviour or coverage across other Indian airports.

**Observed implementation note:** The first run displayed a non-fatal Python `SyntaxWarning` because the Windows command path appeared in a normal docstring. The probe source has been corrected to use a raw docstring. Its summary start-time field has also been corrected to capture the actual beginning of the run, rather than a time recorded after the requests.

## 5. What remains to establish

1. Repeat at a later time to observe whether the latest METAR and TAF are refreshed as expected.
2. Test at least one additional relevant Indian airport only if broader air-network coverage is needed for the source comparison.
3. Inspect missing/null values and timestamp behaviour over multiple runs.
4. Confirm terms for long-term storage, public display and redistribution before integration.

A 204 is a valid no-data response, not an API failure. A 401/403 is an access stop, and 429 is a rate-limit stop. Do not bypass either.

## 6. Rights and use limitations

The reviewed API guide establishes a public machine-to-machine access path and technical restrictions. It does not, by itself, settle all terms for long-term persistence, derived analysis, dashboard display or redistribution of the returned content. Those conditions remain to be checked before integration or public demonstration. Preserve provider attribution and any applicable notices.

## 7. Preliminary assessment

**Preliminary assessment: retain as a high-priority aviation-weather candidate.**

The VOMM test achieved an initial technical sample pass: both documented endpoints responded successfully, returned the expected JSON object structure, and exposed usable station and time fields. This is sufficient to close the first bounded endpoint/structure screen for VOMM.

It is **not** a forecast-accuracy test, long-term reliability assessment, airport-wide coverage assessment or proof of flight/cargo disruption. Rights for persistent storage and dashboard display remain unverified. AviationWeather.gov is not approved for production integration at this stage.

## 8. Official references

- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/)
- [AviationWeather.gov data product information](https://aviationweather.gov/help/data/)