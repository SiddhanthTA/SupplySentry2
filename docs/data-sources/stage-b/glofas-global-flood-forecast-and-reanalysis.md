# Stage B source assessment — Copernicus Global Flood Awareness System (GloFAS) v5.0

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; no EWDS account/token or download request was made.  
**Source role:** Global river-flood forecasting, river-discharge monitoring, hydrological reanalysis and seasonal/sub-seasonal outlooks.

## 1. What GloFAS provides

The Global Flood Awareness System (GloFAS) is the global river-flood forecasting and monitoring component of the Copernicus Emergency Management Service. It combines meteorological forcing with the LISFLOOD hydrological model to estimate river discharge and related hydrological conditions.

The main data products are:
- **Medium-range forecasts:** daily river-discharge forecasts, with ensemble information and flood thresholds/return-period context.
- **Historical reanalysis:** reconstructed historical river discharge and related hydrological variables.
- **Reforecasts:** retrospective forecasts generated for earlier dates, useful for skill evaluation and hindcasting.
- **Seasonal forecasts:** longer-term streamflow outlooks.
- **Sub-seasonal forecasts:** new v5 product for lead times up to 46 days.
- **Reporting points:** modelled river points/stations with hydrological forecast information.
- **Evaluation/skill data:** forecast skill scores and model-performance assessments.

The main hydrological variables include:
- average river discharge / discharge over 24 hours;
- runoff water equivalent;
- root-zone soil wetness index;
- snow depth water equivalent;
- river flood thresholds/return-period levels.

### What it does not provide

GloFAS is focused on **river flooding**. The official description explicitly says it does not provide real-time forecasts of flash-flood risk or coastal flooding, and does not map inundated areas. It therefore does not replace a satellite flood-extent product such as Global Flood Monitoring or an operational local flood warning/closure feed.

A river-discharge forecast is a modelled hazard signal, not confirmation that a nearby road, railway, airport, port or facility is inundated or closed.

## 2. Current operational version and official documentation

- GloFAS platform: https://global-flood.emergency.copernicus.eu/
- About GloFAS: https://global-flood.emergency.copernicus.eu/general-information/about-glofas
- Data and services: https://global-flood.emergency.copernicus.eu/general-information/data-and-services/
- Latest operational release: https://confluence.ecmwf.int/spaces/CEMS/pages/265028796/Latest+operational+GloFAS+release
- Model output catalogue: https://confluence.ecmwf.int/spaces/CEMS/pages/242067364/Model+Output
- EWDS API instructions: https://confluence.ecmwf.int/spaces/CEMS/pages/242067432/EWDS+API
- GloFAS v5 historical/reanalysis: https://confluence.ecmwf.int/spaces/CEMS/pages/690294321/GloFAS+v5+reanalysis
- EWDS v5 API request changes: https://confluence.ecmwf.int/spaces/CEMS/pages/699325478/Changes+to+the+EWDS+API+Request+to+download+GloFAS+Historical
- CEMS Early Warning Data Store (EWDS): https://ewds.climate.copernicus.eu/
- GloFAS terms are covered by the CEMS terms: https://global-flood.emergency.copernicus.eu/terms-and-conditions/

**Critical current-version update:** GloFAS v5.0 became operational on **9 December 2026 at 00 UTC**. Do not write new requests assuming older v4 or pre-v5 parameters. Version 4 data remain available alongside v5 until 10 September 2027, according to the current EWDS release notes.

## 3. Access and authentication

GloFAS forecast and historical data are openly available to registered users through the Copernicus Early Warning Data Store (EWDS). The main download path is the EWDS data catalogue and API.

Access workflow:
1. Register for an EWDS account.
2. Accept the applicable Copernicus data terms.
3. Obtain a personal EWDS API access token from the account.
4. Configure the official `cdsapi` Python client to use the EWDS API URL and token.
5. Select the GloFAS dataset and product type, variables, version, time range, lead times and optional area.
6. Submit a download/retrieval request and retrieve the generated file.

The current API example uses:
- EWDS API URL: `https://ewds.climate.copernicus.eu/api`;
- a personal access token in the local `.cdsapirc` configuration;
- Python package/client `cdsapi`;
- dataset identifiers such as `cems-glofas-historical` and product/version selectors such as `version_5_0`.

This is an authenticated data-download API, not a no-key REST JSON endpoint. The API token must be stored locally and never pasted into chat or committed to GitHub.

## 4. Data formats and request shape

GloFAS is gridded scientific data, not a simple JSON event feed.

The current model-output documentation lists:
- **GRIB2**;
- **NetCDF-4** for relevant forecast/reanalysis products;
- zipped or unarchived download packaging via EWDS.

The API request is a structured dataset-retrieval specification, not an ordinary one-record query. For v5, parameters include:
- system version;
- product type;
- hydrological model/forcing where applicable;
- variable;
- `timespan` (new mandatory selector distinguishing instantaneous vs time-mean);
- year, month, day or date/reference-date selectors depending on dataset;
- lead time(s);
- optional geographical area;
- data format and download format.

Important v5 request changes:
- historical date selectors changed from `hyear`, `hmonth`, `hday` to `year`, `month`, `day`;
- `timespan` is now mandatory;
- river discharge variable was renamed to `average_river_discharge_in_the_last_24_hours`;
- GRIB metadata/parameter identifiers changed; river discharge uses new parameter ID 235270.

Old v4/v3 scripts may fail or silently request a different product unless updated. Always build the request from the current EWDS dataset form or current API guide.

## 5. Geographic coverage and spatial resolution

- Global coverage, except Antarctica.
- Operational grid: **0.05° × 0.05°**, approximately 5 km at the equator (actual ground distance varies with latitude).
- Coordinate reference: regular latitude/longitude grid, EPSG:4326.
- Output variables are gridded hydrological quantities; river discharge is associated with modelled river network/grid cells and reporting points.

The grid is not a detailed local flood-depth model. A 5 km cell may be too coarse to resolve an individual road, rail embankment, bridge or industrial site. Spatially match the relevant river cell/catchment and nearby infrastructure; do not claim that every 5 km cell shows exact inundation.

The model coverage is global, but calibration station coverage and skill vary by basin and region. The v5 update added calibration stations and regional calibration; use the published skill layers and evaluation data rather than assuming uniform skill.

## 6. Update frequency, forecast horizon and historical depth

### Operational medium-range forecast
Current v5 information states:
- forecasts issued once daily at 00 UTC;
- daily 24-hour lead-time steps from 24 to 360 hours (15 days);
- ECMWF IFS ensemble forcing: 1 control + 50 perturbed members;
- ECMWF AIFS single forecast: 1 member, available from v5;
- forecast data updated daily.

This is a change from older versions that advertised 30-day operational forecasts. For v5, do not assume the medium-range product extends beyond 15 days.

### Sub-seasonal forecast
- New v5 dataset, issued daily at 00 UTC.
- Up to 46 days (24–1104 hours), in daily steps.
- 51 ensemble members (1 control + 50 perturbed).
- Uses ECMWF forecasts blended from medium-range (~9 km days 1–15) and extended-range (~36 km days 16–46) forcing; the hydrological output grid is 0.05°.
- Available from 9 December 2026 onward in v5.

### Historical reanalysis
- GloFAS v5 historical reanalysis covers **1 January 1980 to 31 December 2025**.
- Daily temporal resolution.
- 0.05° grid.
- Variables include average daily river discharge, soil wetness, snow water equivalent and runoff water equivalent.
- Reanalysis is a model reconstruction, not observed gauge data at every grid cell.

### Reforecasts and seasonal
- Reforecasts are produced at regular intervals and use earlier years/dates for forecast-skill evaluation.
- Seasonal v5 forecasts have a long archive from 1981 and lead times up to about seven months (5160 hours), updated monthly.
- Some reforecast datasets were reported incomplete at the initial v5 operational release due to archiving constraints; check the current catalogue before relying on a specific year/variable.

## 7. Pricing, quotas and usage limits

The Copernicus terms provide free, full and open access to Copernicus Service Information. No subscription fee or per-request charge is published for GloFAS data access.

Access does require an EWDS account/token. This is not the same as anonymous/no-auth access.

The public documentation reviewed does not specify a numerical:
- requests-per-minute quota;
- daily/monthly API call limit;
- per-user data-volume quota;
- guaranteed download bandwidth;
- API service SLA.

Practical constraints are driven by large scientific files, selected variables, time period, ensemble-member count and spatial extent. Full-global, multi-decade, all-variable and all-member requests can be very large. Use spatial subsets, selected variables and manageable date windows. Do not assume unlimited high-volume automated download merely because the data are open.

## 8. Licensing, storage and redistribution

Copernicus Service Information is provided free, full and open under the relevant EU Copernicus framework. The CEMS terms state open use is permitted without express/implied warranty, with limitations on transferability and liability.

For GloFAS data:
- free access to registered users;
- use/reproduction/adaptation/combination is generally permitted under Copernicus data terms;
- cite Copernicus/CEMS/GloFAS and the dataset/version;
- distinguish Copernicus-derived output from independent measurements;
- respect any dataset-specific notices or third-party data terms.

Copernicus data are supplied as-is. Users should not rely on them as the sole basis for safety-critical flood warning or operational closure decisions. National and local hydrological authorities remain the authoritative source for local warnings.

## 9. Data quality and interpretation risks

Strengths:
- global river-flood forecast and historical dataset;
- current v5 is operational as of 9 Dec 2026;
- 0.05° (~5 km) grid;
- 15-day daily ensemble forecast;
- new 46-day sub-seasonal forecast;
- 1980–2025 historical reanalysis;
- 51-member ensemble in IFS forecast;
- v5 model-performance scores for 5,378 calibration stations;
- open, free data through EWDS.

Risks:
- forecast is river-discharge focused, not flash or coastal flood prediction;
- does not map exact inundated areas or prove road/rail/airport closure;
- 5 km grid cannot resolve every local transport asset;
- model skill varies by basin and calibration coverage;
- reanalysis is modelled, not direct gauge observations everywhere;
- ensemble and forecast lead time introduce uncertainty;
- v5 introduced major methodological changes that substantially affect results; do not combine v4/v5 time series without version handling;
- output sizes and EWDS downloads require planning;
- no public numeric request quota/SLA.

## 10. Complementarity within SupplySentry2

GloFAS can provide **early warning of river-flow/flood risk** for all transport modes:
- road: river basins upstream of roads, bridges and highway corridors;
- rail: river basins near railway lines, bridges, embankments and terminals;
- air: river flood risk near airports and access routes (not airport runway inundation mapping);
- maritime: river discharge and flood conditions near river ports/inland waterways, but it does not forecast coastal flooding or ocean conditions.

It complements:
- Open-Meteo for meteorological rainfall/weather forecasts;
- GDACS for discrete multi-hazard alerts;
- Global Flood Monitoring for satellite-observed inundation;
- CEMS Rapid Mapping for post-event mapped damage;
- road/rail/flight/port operational sources for actual transport disruption.

GloFAS and Open-Meteo are not redundant: Open-Meteo provides meteorological conditions; GloFAS models the catchment/river response. GloFAS and Global Flood Monitoring also differ: GloFAS forecasts river discharge; GFM maps flood extent detected by Sentinel-1 radar.

## 11. Practical testing status and next steps

**Completed:** reviewed current GloFAS v5.0 operational release dated 9 December 2026; model-output product table; v5 release notes; EWDS API request examples; historical reanalysis specification; data access information; and official CEMS terms.

**Not completed:** no EWDS account/token was created, no `cdsapi` request was submitted, no GRIB/NetCDF file was downloaded or parsed, and no local India-basin coverage/skill test was performed.

Stage C should:
1. register an EWDS account and create a local token;
2. configure `cdsapi` against `https://ewds.climate.copernicus.eu/api`;
3. download a small variable/date subset for one Indian river basin (for example a short discharge forecast around a known reporting point);
4. inspect GRIB/NetCDF metadata, coordinates, units, lead times, ensemble members and missing cells;
5. compare output with local/international gauge observations or a known flood event;
6. record model version and forcing (IFS vs AIFS) for each sample;
7. measure download size/time and confirm whether a smaller spatial subset is practical.

Keep token credentials local; do not paste them into chat or commit them. Use a small subset first rather than downloading global multi-year data.

## 12. Provisional assessment

**Provisional fit: strong, free global river-flood forecasting and historical context source; more complex than a lightweight REST feed.**

Strengths:
- global coverage except Antarctica;
- daily 15-day ensemble forecast at 0.05° resolution;
- 46-day sub-seasonal extension in v5;
- 1980–2025 daily reanalysis;
- new skill/evaluation data;
- free, open registered access;
- complements weather and observed flood extent.

Limitations:
- registration/token and scientific download workflow required;
- large GRIB/NetCDF files rather than simple JSON events;
- no public requests/minute or data-volume quota;
- river floods only, not flash/coastal flooding;
- not exact inundation or transport closure;
- model skill varies regionally;
- current v5 is a major model change and historical continuity with v4 requires version-aware handling.

**Stage B disposition:** retain as a high-priority shared river-flood forecasting candidate if the project needs forward-looking flood risk. Do not confuse it with observed flood mapping. Compare its spatial relevance and workload with GFM and existing weather sources before final selection.
