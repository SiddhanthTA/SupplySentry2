# Stage B source assessment — AviationWeather.gov Data API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; no successful live endpoint payload test in this research session.  
**Source role:** Aviation weather and meteorological hazard context — not flight status or aircraft tracking.

## 1. What the source provides

AviationWeather.gov is the Aviation Weather Center's machine-to-machine data API. It provides decoded and raw aviation weather information.

Most relevant products for SupplySentry2:
- **METAR:** airport/terminal weather observations, including wind, visibility, cloud/ceiling, temperature and pressure.
- **TAF:** terminal aerodrome weather forecasts.
- **SIGMET:** significant meteorological warnings affecting aviation, for example hazardous weather phenomena along areas of airspace.
- **PIREPs/AIREPs:** pilot/aircraft reports of observed flight conditions, primarily the US and North Atlantic.
- **Station and airport reference information:** weather-observation stations, airport information and navigation features.

The API also lists US-specific products such as G-AIRMETs, Center Weather Advisories, Meteorological Impact Statements and convective forecasts.

**Critical distinction:** this is an aviation-weather source. It does not supply an airline's authoritative flight status, actual cargo load, flight cancellation reason, flight plan or aircraft position feed. METAR/TAF/SIGMET observations can help identify hazardous conditions that might affect air operations, but must not be translated directly into a confirmed flight delay or closure.

## 2. Official access and endpoints

- Official Data API documentation: https://aviationweather.gov/data/api/
- OpenAPI specification: linked as OpenAPI YAML from the official documentation page.
- Example current METAR query from the official docs: `https://aviationweather.gov/api/site/metar?ids=KMCI&format=json`
- Cache files: `https://aviationweather.gov/data/cache/`
- Help / data API status links: https://aviationweather.gov/help/

The API is a REST service over HTTPS. Official documentation says it can be called using a web browser, command-line utilities or programming-language HTTP libraries such as Python requests.

The endpoint family documented by the current site is under `/api/site`. The page's explicit example is a METAR query using an ICAO station identifier and `format=json`.

The current docs present no API-key or token setup step for this public Data API. They do not describe authenticated account registration as a prerequisite for the sample machine-to-machine endpoints. This should be recorded as **no authentication requirement stated in the public Data API instructions**, rather than a claim that every underlying source product is necessarily unrestricted.

## 3. Data formats

The official product table lists these formats:

| Product | Published formats |
|---|---|
| METAR | Raw text, JSON, GeoJSON, CSV, XML, IWXXM |
| TAF | Raw text, JSON, GeoJSON, CSV, XML, IWXXM |
| PIREPs/AIREPs | Raw text, JSON, GeoJSON, XML |
| SIGMETs | Raw text, JSON, GeoJSON, XML |
| G-AIRMETs | JSON, GeoJSON, XML |
| AIRMETs (Alaska) | Raw text, JSON, GeoJSON, IWXXM |
| Center Weather Advisories | Raw text, JSON, GeoJSON |
| TFM Convective Forecast | Raw text, GeoJSON |
| Station / airport / navigation information | JSON, GeoJSON, XML |
| Some legacy/area forecasts | Text |

XML XSD schemas are linked for products including METAR, TAF, SIGMET, CWA, G-AIRMET and station information.

The format list is product-specific: do not assume every endpoint supports every format.

## 4. Geographic coverage

The official documentation describes:
- METAR: worldwide;
- TAF: worldwide;
- SIGMET: worldwide;
- station and airport information: worldwide;
- PIREPs/AIREPs: primarily US and North Atlantic;
- G-AIRMET: contiguous 48 United States;
- some other forecast products: US, Alaska or US/Canada-specific.

This gives the service potentially useful global aviation-weather context, including Indian airports where reporting stations are available. However, "worldwide" is the provider's listed scope; it does not guarantee equal station density, report frequency or completeness at every airport.

## 5. Historical depth and update frequency

- The API's weather database currently allows access to up to the **previous 30 days**.
- The provider says most METARs update about once per hour.
- TFM Convective Forecast is issued every other hour.
- Cache-file publication schedule is stated separately:
  - current METAR cache XML/CSV: once per minute;
  - current TAF cache XML: once per minute;
  - current SIGMET cache XML/JSON: once per minute;
  - current G-AIRMET cache XML: once per minute;
  - current AIREP/PIREP cache XML/CSV: once per minute;
  - station listings XML/JSON: once per day.

The cache update frequency is the file refresh schedule, not a guarantee that each underlying METAR/TAF observation itself changes every minute. METAR/TAF source issuance remains dependent on the observing station and product.

For this project, 30 days is suitable for a short recent-event retrospective, but not for multi-year historical training or validation. Longer historical aviation weather must be sourced separately.

## 6. Usage limits and access behaviour

The official API page states:
- all requests are rate-limited to **100 requests per minute**;
- most endpoints return a maximum of **400 entries**;
- larger data retrieval should use the provider's cache files;
- set a custom User-Agent to avoid inadvertent automated filtering;
- wait between consecutive requests and keep queries scoped;
- CORS is not permitted;
- undocumented query parameters are rejected;
- exceeding request limits can cause access to be blocked.

Documented response codes include:
- 204: valid query but no data available (except GeoJSON behaviour);
- 400: invalid query/parameter or URL;
- 403: endpoint restricted or request blocked by firewall;
- 404: missing endpoint/item;
- 429: too many requests;
- 500/502/504: server or temporary gateway problems.

There is no per-key quota because the public docs do not describe a key-based plan. They state the 100-requests/minute limit. No paid tiers or usage price are documented for this API.

## 7. Pricing

The official Data API documentation presents public machine-to-machine access and does not list a paid tier, per-request charge or subscription fee. It describes how to use the REST endpoints and bulk cache files.

Record pricing as **no API charge published / appears publicly accessible**, not as a legal conclusion that every downstream use of every international observation is unrestricted.

## 8. Licensing and reuse

The U.S. National Weather Service's official disclaimer says NWS website information is public domain unless specifically noted otherwise and may be used without charge for lawful purposes, subject to conditions:
- do not claim NWS information as your own or claim copyright in it;
- do not imply NWS/NOAA endorsement or affiliation;
- do not modify material and present it as official government material.

Important qualification: AviationWeather products include information received from national and international sources. The reviewed AWC API page does not provide a complete dataset-by-dataset licence statement for every global METAR/TAF/SIGMET record. Confirm whether particular third-party source data carry their own restrictions before redistributing raw observations.

For a research collector, preserve source and observation metadata, do not present transformed values as official AWC output, and review any third-party conditions before public redistribution.

## 9. Data quality and interpretation risks

Strengths:
- authoritative aviation-weather provider;
- worldwide METAR, TAF and SIGMET coverage as documented;
- several machine-readable formats;
- up to 30 days of history;
- minute-refreshed cache files for bulk/current datasets;
- published schema and clear request limits.

Risks:
- station coverage and observation recency vary internationally;
- data can be absent for an airport or time interval;
- METAR is a point observation at a station, not a route-wide weather measurement;
- TAF is a forecast, not an observed condition;
- SIGMET is a warning polygon/time interval and needs careful spatial/temporal matching;
- a warning or poor weather is not proof of airport closure or flight cancellation;
- many products (G-AIRMET/CWA/TCF) are US-only and not appropriate as global signals;
- only 30 days of API history is currently described;
- third-party global data reuse conditions may differ.

## 10. Complementarity within SupplySentry2

Potential contribution:
- provide airport-area observed conditions (METAR);
- provide short-term airport weather outlook (TAF);
- provide wider aviation hazard alerts (SIGMET);
- provide a limited number of pilot-reported conditions (PIREPs/AIREPs).

These can complement a separate operational flight-status or NOTAM source:
- AviationWeather explains hazardous atmospheric conditions;
- flight-status/tracking data can show whether an aircraft actually departed, arrived, or is delayed;
- NOTAMs can describe airspace/runway/navigation restrictions, if a suitable source is found.

These datasets should not be conflated. A METAR showing a thunderstorm does not establish that an airport closed, and a TAF forecasting fog does not establish that a specific flight is delayed.

## 11. Practical testing status and next test

**Completed:** reviewed the official current API documentation, product coverage/formats, cache schedule, history window, limits, response codes, and NWS public-domain disclaimer.

**Hosted endpoint access test:** attempted to open a small METAR query for the Indian airport VOMM from the hosted research environment, but the web retrieval tool could not access that exact API URL. This is a limitation of the hosted retrieval environment, not evidence that AviationWeather.gov is down. No successful payload or HTTP status was obtained.

**Not completed:** no parsed live METAR/TAF/SIGMET payload, no field-level data-quality test and no local PowerShell/Python request.

When ready for Stage C, use a single targeted request and a descriptive User-Agent, for example:

```powershell
$uri = "https://aviationweather.gov/api/site/metar?ids=VOMM&format=json"
$headers = @{ "User-Agent" = "SupplySentry2-Feasibility/1.0 contact: [your-email]" }
$response = Invoke-RestMethod -Uri $uri -Headers $headers -Method Get
$response | ConvertTo-Json -Depth 8
```

Do not paste credentials because the documented public endpoint does not show a key requirement. Share the returned status and a sanitized sample only. Keep requests below the published limit; for larger data collection, use cache files.

## 12. Provisional assessment

**Provisional fit: strong, low-cost global aviation-weather supporting source; not an operational flight-disruption source.**

Strengths:
- global METAR, TAF and SIGMET products;
- no key/subscription requirement stated in the public API documentation;
- public access with explicit 100 requests/minute limit;
- multiple structured formats;
- 30-day query history;
- one-minute cache refresh for current bulk datasets;
- NWS public-domain reuse principle, with third-party-data caveat.

Limitations:
- does not provide flight position, actual flight status, cargo flight identity or airline cancellation reason;
- 30 days is a short history window;
- 400 results per query for most endpoints;
- global coverage is not necessarily uniform;
- not all product types are global;
- hosted live request not verified; local sample pending;
- third-party global data conditions require checking.

**Stage B disposition:** retain as a strong aviation-weather supporting candidate. Pair it with a separate flight operations source only if flight-level status is needed. Do not count it as satisfying the aviation operational-disruption requirement by itself.
