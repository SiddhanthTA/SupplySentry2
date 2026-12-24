# Stage B source assessment — UCDP Georeferenced Conflict Events API and datasets

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; API currently reports maintenance, and token access/sample retrieval is pending.  
**Source role:** Shared geopolitical context and historical conflict-event data.

## 1. What UCDP provides

The Uppsala Conflict Data Program (UCDP), at Uppsala University's Department of Peace and Conflict Research, publishes structured datasets on organised violence. The most relevant for geospatial event monitoring is the **UCDP Georeferenced Event Dataset (GED)**.

GED records individual events of organised lethal violence at a specific time and place. The dataset is intended for conflict research, not for reporting every kind of unrest, protest, political development, transport incident or commercial disruption.

The current dataset download page describes:
- **UCDP GED global version 26.1:** the main disaggregated event dataset.
- **UCDP Candidate Events Dataset:** a more recent, provisional monthly event series.
- Additional annual datasets: UCDP/PRIO Armed Conflict, Dyadic, Non-State Conflict, One-Sided Violence, Battle-Related Deaths and Organized Violence Country-Year.

## 2. SupplySentry2 relevance

Potential value:
- identify organised violence near ports, airports, logistics hubs, rail terminals, roads, suppliers or border regions;
- provide geospatial and temporal conflict context that can be compared with transport-specific incident reports;
- support retrospective scenario analysis and risk-model evaluation.

UCDP is not a transport operations feed. It does not report road closures, train delays, flight cancellations, port congestion, vessel positions or shipment status. A conflict event near a route is a proximity-based risk signal, not proof that the route is disrupted.

### Difference from ACLED

UCDP GED focuses on events of organised lethal violence and has a clear conflict-research definition. ACLED's event taxonomy also includes demonstrations and a wider strategic-development category. There is overlap in conflict events, but the datasets are not interchangeable. UCDP's monthly Candidate Events release is useful for more recent conflict-event context; its final GED is more suitable for stable historical analysis.

## 3. Official access points

- Dataset download centre: https://ucdp.uu.se/downloads/
- API documentation: https://ucdp.uu.se/apidocs/
- API endpoint host: https://ucdpapi.pcr.uu.se/
- Historical dataset versions: https://ucdp.uu.se/downloads/olddw.html
- Dataset definitions/methodology: https://ucdp.uu.se/definitions/
- Research data publications: https://ucdp.uu.se/downloads/replication_data.html

### Documented API endpoint shape

`https://ucdpapi.pcr.uu.se/api/<resource>/<version>?pagesize=<n>&page=<n>`

Main GED resource:
`gedevents`

The API also exposes annual resources including `ucdpprioconflict`, `dyadic`, `nonstate`, `onesided`, `battledeaths` and `organizedviolencecy`.

## 4. Authentication and access

- The API is described as free of charge.
- Authenticated token access is now required.
- A user must contact the API maintainer and briefly describe their research project/intended use to request a token.
- The documentation says token requests are reviewed and responded to within 3–5 working days.
- Every API request includes the token in the HTTP header `x-ucdp-access-token`.
- Because a custom header is required, the API must be called using an HTTP client such as Python `requests`, PowerShell/.NET, curl, R or Stata; simply opening the API URL in a browser address bar is insufficient.
- No account was created and no token was requested for this assessment.

## 5. Current API availability

**Important live documentation status:** the API documentation currently displays “Maintenance in progress” and says the API is temporarily unavailable. The status notice is dated 14 December 2026, 13:00 CET.

As of this research pass, therefore:
- API technical documentation exists;
- the service's displayed operational status is unavailable/maintenance;
- we have not established whether the API has since resumed outside that status notice;
- do not assume the endpoint can be used now, and do not treat the maintenance notice as proof of permanent discontinuation.

The downloadable dataset portal remains a separate access path and advertises current datasets for free download.

## 6. Formats and data schema

### API

- HTTPS REST.
- JSON response.
- Response envelope includes `TotalCount`, `TotalPages`, previous/next page URLs and a `Result` array.
- Each GED event record includes fields such as:
  - numeric `id` and stable relative event identifier `relid`;
  - year and active-year indicator;
  - conflict/dyad identifiers and names;
  - actors/sides;
  - source article/source office/source date/source headline/source original;
  - location precision and description;
  - administrative area names;
  - latitude, longitude and WKT point geometry;
  - country, country ID and region;
  - event clarity/date precision, date start/date end;
  - deaths by actor/civilian/unknown and best/high/low estimates;
  - Gleditsch-Ward country codes.

### Downloads

The current download centre lists CSV, Excel and codebook options for GED. Historical releases may provide additional formats, including R/Stata and, for selected older releases, GIS formats such as shapefile or GeoJSON. Do not assume every format exists for the current version without checking the download entry.

## 7. Geographic and temporal coverage

- Current **GED 26.1** is described as global and covers **1 January 1989 through 31 December 2025**.
- The event dataset is georeferenced; the download centre says events can be located down to individual villages in the highest-resolution cases and temporal duration can be disaggregated to individual days.
- Actual precision varies by record. Keep `where_prec`, `event_clarity`, `date_prec`, and any coordinates/geometry fields when present.
- The current UCDP Candidate Events Dataset is based on GED and is released monthly. Its description states that it provides global candidate events with no more than a month of lag. The API docs list current monthly and quarterly Candidate versions.
- Candidate data are provisional and should not be silently treated as final GED records.

The published GED 26.1 is a historical/final dataset ending in 2025, not a real-time 2026 operations feed. Candidate Events is the more recent product but still has a stated monthly release cycle and a lag.

## 8. API query, pagination and limits

The API requires pagination:
- request `pagesize` and `page`;
- each response supplies the total row count, total number of pages and next/previous page URLs;
- filters allow a subset by event ID, country, geography/bounding box, start/end dates, type of violence, dyad and actor;
- multiple values in a filter are comma-separated (OR); multiple different filters are combined (AND);
- for geographic filters, coordinates are passed in latitude/longitude order, not the longitude/latitude order commonly used by GeoJSON;
- the date filters operate on `date_end` and should be understood carefully when events span date ranges.

Published quota:
- **5,000 API requests per day**.
- Failed/error requests count toward the daily total.
- The API documentation does not state a separate requests-per-second value in the material reviewed.

The daily request limit is separate from page size and total rows available.

## 9. Dataset cost and licence

The current UCDP Dataset Download Center says all current datasets are:
- free of charge;
- licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**;
- usable and redistributable under the licence provided the relevant UCDP publications are cited.

This is a comparatively permissive reuse position for a research project. Preserve dataset version and citation with stored records, because versions can be revised and the API requires version-specific requests to preserve reproducibility.

The licence permits reuse subject to attribution; it does not make UCDP records proof of transport disruption or remove the need to respect the dataset's definitions and precision fields.

## 10. Data-quality and interpretation limitations

Strengths:
- georeferenced event records;
- stable versioned datasets and explicit codebooks;
- historical global coverage over multiple decades;
- candidate monthly releases for newer events;
- documented versioned API and filters;
- downloadable CSV/Excel formats and CC BY 4.0 licence.

Limitations:
- GED's unit of analysis is organised lethal violence, not general political unrest or operational transport disruption;
- event reporting and coding are retrospective research processes, not live sensor observations;
- a point coordinate may represent a town/village rather than the exact facility or road;
- time may be interval/uncertain; retain date precision and event-clarity fields;
- candidate monthly records are provisional;
- data are not continuously updated minute by minute;
- API is currently marked under maintenance in its documentation.

## 11. Complementarity within SupplySentry2

Potential data relationship:
- UCDP: organised-violence event, location, dates and conflict context;
- transport-specific feed (rail/road/aviation/maritime): actual delay, closure, cancellation or movement change;
- weather/disaster feed: separate hazard context;
- reference network: spatially match the event to corridors and facilities.

A defensible result would state that an organised-violence event was recorded near a logistics corridor in a given date window and that another independent feed reports a transport issue. Do not claim causal connection without separate corroboration.

## 12. Practical testing status

**Completed:** reviewed current API availability notice, token onboarding, JSON response model, versioned endpoints, paging, filters, event-field schema, quota, GED coverage, Candidate Events release description, downloadable formats and CC BY 4.0 reuse statement.

**Not completed:** API token not requested; no authenticated endpoint test; no data file downloaded and parsed in this session; no local data-quality measurement.

If Stage C testing becomes worthwhile:
1. first check whether the API maintenance notice has been cleared;
2. request a token through the maintainer, describing the SupplySentry2 academic project;
3. keep the token in a local environment variable and send it only in the `x-ucdp-access-token` header;
4. retrieve a single small page filtered to a target country/date range;
5. inspect coordinates, precision fields, date intervals, source metadata and nulls;
6. separately inspect the current Candidate Events download and compare it with final GED for the same period.

## 13. Provisional assessment

**Provisional fit: useful global historical conflict context; limited value as a near-real-time operational source.**

Reasons to retain:
- worldwide event dataset with 1989–2025 GED history;
- monthly candidate events with stated less-than-one-month lag;
- useful coordinates, administrative fields, source metadata and event precision;
- 5,000 API calls/day and free API access after token issuance;
- downloadable data free under CC BY 4.0.

Reasons not to rely on it operationally:
- API currently reports maintenance;
- authentication token must be requested from the maintainer;
- latest final GED ends in 2025;
- Candidate Events is monthly and provisional;
- records cover organised lethal violence, not general disruption or transport operations.

**Stage B disposition:** retain as a supporting/historical conflict dataset candidate. Prefer the downloadable GED/Candidate dataset path if the API remains unavailable. It is likely complementary to transport feeds, but it overlaps with ACLED at a broad conflict-context level. Later comparison should determine whether one of the two is enough; do not automatically integrate both.
