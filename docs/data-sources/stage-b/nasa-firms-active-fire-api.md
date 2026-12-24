# Stage B source assessment — NASA FIRMS Active Fire API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; no MAP_KEY or live area-query payload was obtained in this checkpoint.  
**Source role:** Global satellite-observed active-fire and thermal-anomaly detection, with geospatial point data.

## 1. What NASA FIRMS provides

NASA FIRMS (Fire Information for Resource Management System) distributes near-real-time active-fire and thermal-anomaly data derived from satellite instruments.

Relevant sensors/products include:
- MODIS (Terra/Aqua): nominal spatial resolution about 1 km;
- VIIRS (Suomi-NPP, NOAA-20, NOAA-21): nominal spatial resolution about 375 m;
- Landsat 8/9 active-fire detections: 30 m, with geographic coverage and access varying by product;
- regional faster products and map services, especially for the United States and Canada.

Typical detection fields include:
- latitude and longitude of the detected thermal anomaly;
- acquisition date and time;
- satellite and instrument;
- brightness temperature and additional infrared measurements;
- fire radiative power (FRP);
- confidence/classification information;
- day/night flag;
- sensor/processing version;
- scan/track footprint dimensions.

Exact attributes vary between MODIS, VIIRS, Landsat and processing versions. Use the sensor-specific attribute guide and preserve the source product name.

**Critical interpretation:** a FIRMS hotspot is a satellite detection of a thermal anomaly that may indicate an active fire. It is not automatically a confirmed wildfire, a mapped fire perimeter, proof that a road/railway/airport is closed, or proof that an industrial facility is burning. Industrial heat, gas flares, volcanoes and other thermal sources may need filtering/verification.

## 2. Official documentation and access points

- NASA FIRMS global portal: https://firms.modaps.eosdis.nasa.gov/
- Global Active Fire data: https://firms.modaps.eosdis.nasa.gov/active_fire/
- API overview: https://firms.modaps.eosdis.nasa.gov/api/
- Area API: https://firms.modaps.eosdis.nasa.gov/api/area/
- MAP_KEY request: https://firms.modaps.eosdis.nasa.gov/api/map_key/
- Data availability: https://firms.modaps.eosdis.nasa.gov/api/data_availability/
- Archive download: https://firms.modaps.eosdis.nasa.gov/download/
- WMS/Web services: https://firms.modaps.eosdis.nasa.gov/mapserver/wms-info/
- NASA FIRMS FAQ / data guidance: https://www.earthdata.nasa.gov/data/tools/firms
- NASA Earthdata use and citation guidance: https://www.earthdata.nasa.gov/

The documented global Area API uses a URL structure like:

`https://firms.modaps.eosdis.nasa.gov/api/area/csv/{MAP_KEY}/{SOURCE}/{AREA_COORDINATES}/{DAY_RANGE}`

For a historical date, the endpoint includes a date segment:

`.../{DAY_RANGE}/{YYYY-MM-DD}`

The API accepts either a bounding box in west,south,east,north order or the special area value `world`. A date may be omitted to retrieve the most recent data. Supported source identifiers include MODIS_NRT, MODIS_SP, VIIRS NOAA-20/21/S-NPP NRT and SP variants, and other sensor-specific products.

## 3. Authentication and registration

- A free `MAP_KEY` is required for FIRMS web-service/API requests and map services.
- The key is requested using an email address and is sent to that email.
- This is not a commercial API subscription or paid API key.
- No OAuth client registration or paid account is described for the public Area API.
- Archive downloads older than the current near-real-time window use Earthdata Login or email-code authentication.

No MAP_KEY was requested or used for this assessment.

## 4. Data formats and service types

### Area API
- CSV is the documented Area API response format.
- The generated path explicitly contains `/csv/`.
- The user can select a geographic bounding box, sensor/source, date and day range.

### Other data products/services
- active-fire downloads: Shapefile, KML and text;
- archive download: Shapefile, CSV and JSON;
- WMS and WMS-Time map services (map-image output, not structured event rows);
- KML/KMZ fire footprints and centroid products;
- WFS for geospatial features on the regional US/Canada services;
- email alerts for user-defined areas of interest.

Do not treat WMS map imagery as a substitute for a structured database payload. For SupplySentry2, CSV/JSON/Shapefile/GeoJSON-compatible features are more useful.

## 5. Geographic coverage and spatial resolution

### Global near-real-time products
- MODIS Terra/Aqua: 1 km nominal resolution.
- VIIRS Suomi-NPP/NOAA-20/NOAA-21: 375 m nominal resolution.
- NASA LANCE global NRT active-fire data are generally available within **3 hours of satellite observation**.

### Faster regional products
The United States/Canada services provide additional Real-Time (RT) and Ultra Real-Time (URT) products. NASA defines RT as data made available within 60 minutes of satellite overpass; URT may be available in less than 60 seconds after overpass for much of the United States and Canada. These fast regional products should not be represented as worldwide.

### Other regional/archived products
- Landsat 30 m detections are limited by the product's geographic coverage and collection.
- Geostationary fire products may have regional coverage and different latency/resolution; verify current sensor availability in the data-availability endpoint rather than assuming all are available globally.

The Area API supports a global query and geographic bounding boxes, but the practical data density depends on satellite observations, clouds, orbit/overpass timing and sensor geometry.

## 6. Historical depth and update frequency

### Near-real-time data
- Global MODIS/VIIRS NRT detections: generally available within 3 hours of observation.
- US/Canada: separate faster RT/URT products exist.
- The public active-fire downloads expose recent 24-hour, 48-hour and 7-day products.
- The Area API supports day ranges 1–5 days per request.
- RT/URT data are removed when corresponding NRT detections are processed or when they become older than six hours.

### Historical/archive data
- Data older than the last seven days are accessed through the Archive Download service.
- Archive requires Earthdata Login or email-code authentication and is processed as a download request.
- NRT records are replaced by standard science-quality records when those become available, usually after a delay of roughly 2–3 months and potentially up to about 5 months, depending on the current product documentation.
- Public archive page reports:
  - MODIS Collection 6.1: 1 November 2000–present;
  - VIIRS S-NPP: 20 January 2012–2 November 2026 (the displayed archive availability date is not current through the assessment date);
  - VIIRS NOAA-20: 1 April 2018–present;
  - VIIRS NOAA-21: 1 March 2023–present;
  - Landsat 30 m: 20 June 2022–present.

**Date-range caution:** the archive availability table is product-specific and may lag the latest NRT observation. Check the live data-availability API for the selected sensor and exact dates before requesting a historic window.

## 7. Usage limits and request costs

- Free MAP_KEY allowance: **5,000 transactions per 10-minute interval**.
- Larger or more expensive queries may consume multiple transactions. NASA's page explicitly gives a multi-day query as an example of a request that may count as more than one transaction.
- Users can query the key-status endpoint to see current transactions.
- Users can contact NASA to request a limit increase.
- WMS is updated every 15 minutes; this is a map layer refresh schedule, not the refresh interval of each satellite observation.
- The Area API allows a maximum day range of **1–5 days per query**.
- There is no published monthly quota or paid tier/price for the free MAP_KEY in the public docs reviewed.

The 5,000 transactions per 10-minute interval is a key-level transaction allowance, not a promise that 5,000 large global requests can be processed. Query size and day range can count as multiple transactions.

NASA's FIRMS tutorial notes that a global VIIRS query can return tens of thousands of records per day (the tutorial gives a range of roughly 30,000–100,000+), so broad world downloads can be large. Query only relevant corridors/regions or use a more suitable bulk download when needed.

## 8. Pricing

The FIRMS MAP_KEY is free. The public API and data-access pages do not publish a paid subscription or per-request charge for ordinary use of the documented FIRMS services.

Historical archive download requires Earthdata authentication, not a separate paid API plan. The data are distributed under NASA's open-data policy, subject to source-specific conditions and proper citation.

## 9. Licensing, citation and disclaimers

NASA's Earthdata policy supports open access and appropriate reuse of NASA Earth science data. FIRMS asks users to provide the correct citation and to read the LANCE disclaimer and product-specific guidance.

Use the official FIRMS citation instructions for the sensor/product used. Preserve the source name (NASA LANCE/FIRMS) and the sensor/platform (MODIS or VIIRS).

Important limitations:
- data are satellite detections, not a verified ground investigation;
- NASA's NRT product may be replaced by standard science-quality records as processing completes;
- users should distinguish NRT operational monitoring from standard products intended for science-quality time-series work;
- third-party imagery, boundaries or other products shown in the viewer may have separate rights;
- follow the LANCE disclaimer; NASA does not warrant that every detection is correct or complete.

## 10. Data quality and interpretation risks

Strengths:
- global satellite-based active-fire observations;
- VIIRS 375 m and MODIS 1 km product resolution;
- NRT latency generally within 3 hours globally;
- regional faster products for US/Canada;
- spatial coordinates, confidence and FRP fields;
- free MAP_KEY with a published transaction limit;
- long historical MODIS/VIIRS archive.

Risks:
- hotspot is not a confirmed wildfire perimeter or official emergency alert;
- cloud cover, overpass timing and satellite orbit create temporal gaps;
- confidence field semantics vary between MODIS and VIIRS and across regions; NASA advises cautious use;
- false positives/thermal anomalies can occur, including gas flares, industrial heat and volcanoes;
- geolocation refers to the detected pixel/footprint, not an exact fire boundary;
- global NRT is slower than the US/Canada regional URT products;
- high-volume global VIIRS requests may return very large record counts;
- NRT data are provisional and later replaced by standard-quality records.

## 11. Complementarity within SupplySentry2

FIRMS could contribute a satellite-observed wildfire/thermal-hazard layer:
- road: identify hotspots near roads and logistics corridors;
- rail: identify hotspots near rail corridors or terminals;
- air: identify wildfire/smoke events near airports and potentially relevant air routes, but a hotspot is not itself a flight restriction;
- maritime: identify fires near ports, industrial areas or coastal facilities.

It complements:
- GDACS for multi-hazard alert/event context;
- Open-Meteo for weather conditions that may contribute to fire spread;
- transport-specific feeds for actual road, rail or flight disruption;
- official emergency/closure notices for verified impact.

FIRMS adds a different information type to GDACS: satellite-detected thermal anomalies rather than a multi-hazard event/impact assessment. However, a wildfire event may appear in both. We should determine whether the additional pixel-level location, confidence and fire radiative power fields justify retaining FIRMS alongside GDACS.

## 12. Practical testing status and next test

**Completed:** reviewed NASA FIRMS global overview, Area API syntax, free MAP_KEY procedure and transaction limit, data availability, active fire and archive pages, WMS refresh information, and NASA Earthdata guidance on NRT/standard data and detection confidence.

**Not completed:** no MAP_KEY was requested, no Area API call was made, no current CSV/JSON sample was parsed, and no India bounding-box coverage or missing-data test was performed.

For Stage C, after requesting a free key, use a narrow India bounding box and one recent day to avoid huge downloads. Keep the MAP_KEY in an environment variable and do not paste it into chat or commit it. Inspect:
- HTTP status and row count;
- source/product and satellite;
- acquisition date/time in UTC;
- coordinates and scan/track footprint;
- confidence and brightness values;
- FRP and day/night;
- duplicate detections from multiple satellites;
- whether the detected hotspot is near an actual transport corridor or facility.

Do not begin with a worldwide all-sensors, five-day query; it can generate a very large response and consume multiple transactions.

## 13. Provisional assessment

**Provisional fit: strong free global satellite-fire detection source, useful as a supporting hazard layer; not a transport-impact source.**

Strengths:
- global active-fire data from MODIS and VIIRS;
- nominal 375 m VIIRS resolution and 1 km MODIS resolution;
- generally under 3-hour global NRT latency;
- no monetary price for free MAP_KEY;
- 5,000 transactions / 10 minutes;
- CSV, JSON, Shapefile, KML, WMS and other GIS access routes;
- historical archive going back to 2000 for MODIS and 2012 for VIIRS.

Limitations:
- requires free MAP_KEY for web services;
- each request can consume multiple transactions;
- Area API maximum 5 days per request;
- global volume may be very high;
- hotspot confidence/false positives and geolocation need careful handling;
- NRT replaced by standard data after a multi-month lag;
- not a fire perimeter, official incident or road/rail/airport closure.

**Stage B disposition:** retain as a high-priority optional wildfire/thermal-hazard candidate. It is potentially useful alongside GDACS if pixel-level hotspot data materially improves corridor risk detection. It should be selected only if it contributes more than the wildfire information already present in the chosen multi-hazard source.
