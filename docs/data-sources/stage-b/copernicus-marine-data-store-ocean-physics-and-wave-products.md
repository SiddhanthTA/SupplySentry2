# Stage B source assessment — Copernicus Marine Data Store (ocean physics, waves and reanalysis)

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; free account and authenticated Toolbox access have not been tested in this session.  
**Source role:** Maritime environmental conditions — ocean waves, currents, sea level, temperature, salinity and sea ice. This is a source family with several products/datasets, not one simple endpoint.

## 1. What Copernicus Marine provides

The Copernicus Marine Service publishes global-ocean and European regional-seas information for the physical ocean, sea ice and biogeochemistry. The relevant products for SupplySentry2 are:

1. **Global Ocean Waves Analysis and Forecast** — sea-state and swell conditions, wave heights, direction, periods and Stokes drift.
2. **Global Ocean Physics Analysis and Forecast** — three-dimensional ocean conditions, including currents, temperature, salinity, sea level, mixed-layer depth and sea ice.
3. **Global Ocean Physics Reanalysis (GLORYS12V1)** — long historical ocean-state reconstruction constrained by assimilated observations.
4. **Global Ocean Waves Reanalysis** — historical wave-state fields.

This is not a ship-position or port-operations service. It provides model-based ocean conditions that can help assess environmental exposure on maritime routes or near ports.

## 2. Most relevant product families

### A. Global Ocean Waves Analysis and Forecast

- Product ID: `GLOBAL_ANALYSISFORECAST_WAV_001_027`
- Product DOI: https://doi.org/10.48670/moi-00017
- Coverage: global ocean, approximately 80°S to 90°N.
- Product page grid resolution: 0.083° × 0.083° (roughly 8–10 km).
- Variables include significant wave height, maximum wave height, wave period/direction, primary and secondary swell height/period/direction, wind-wave parameters and Stokes drift.
- The product page describes daily analyses and forecasts up to 10 days.
- Product-page update schedule: daily at 00:00 and 12:00 UTC.
- Product page lists NetCDF-4.

The product's data-access page lists the principal gridded dataset as:

`cmems_mod_glo_wav_anfc_0.083deg_PT3H-i`

The data-access listing labels that dataset 3-hourly and shows its current available time window. There is a metadata nuance: the product summary page labels the temporal resolution as hourly, while the specific dataset listing and product documentation identify 3-hourly instantaneous values. The dataset-level frequency should be checked in the actual downloaded file before use; do not silently assume the product summary's "hourly" label applies to that dataset.

### B. Global Ocean Physics Analysis and Forecast

- Product ID: `GLOBAL_ANALYSISFORECAST_PHY_001_024`
- Product DOI: https://doi.org/10.48670/moi-00016
- Coverage: global ocean.
- Horizontal grid: 0.083° × 0.083° (approximately 8 km).
- Vertical levels: 50, extending from the surface into the deep ocean (product overview says 0–5,500 m).
- Forecast: 10 days, updated daily.
- Product overview describes a sliding two-year time series.
- Variables include eastward/northward ocean currents, temperature, salinity, sea-surface height, mixed-layer depth, sea ice and related parameters. It also has hourly mean surface fields for selected variables.
- Product page lists NetCDF-3 and NetCDF-4.
- Product update information lists daily updates at 12:00 UTC and monthly files around the 15th of the month.

The product has many datasets at different frequencies and for different variables, including:
- `cmems_mod_glo_phy_anfc_0.083deg_PT1H-m` — hourly physics fields;
- `cmems_mod_glo_phy_anfc_0.083deg_P1D-m` — daily means;
- `cmems_mod_glo_phy-cur_anfc_0.083deg_PT6H-i` — 6-hourly currents;
- `cmems_mod_glo_phy-cur_anfc_0.083deg_P1D-m` — daily current means;
- `cmems_mod_glo_phy-so_anfc_0.083deg_PT6H-i` — 6-hourly salinity;
- `cmems_mod_glo_phy-thetao_anfc_0.083deg_PT6H-i` — 6-hourly temperature;
- `cmems_mod_glo_phy_anfc_merged-uv_PT1H-i` — hourly surface-current dataset.

The names above are product-page examples, not a recommendation to retrieve every variable or dataset. The project should select only the variables and time/spatial subsets that have a clear route-risk use.

### C. Global Ocean Physics Reanalysis (GLORYS12V1)

- Product ID: `GLOBAL_MULTIYEAR_PHY_001_030`
- Product DOI: https://doi.org/10.48670/moi-00021
- Coverage: global ocean.
- Horizontal grid: 1/12° (approximately 8 km).
- Vertical levels: 50.
- Historical coverage starts on 1 January 1993 and extends to approximately the previous month (the current product page displayed data through 24 November 2026 during this review).
- Temporal resolution: daily and monthly means.
- Variables include temperature, salinity, eastward/northward currents, sea-surface height, mixed-layer depth and sea-ice variables.
- Product update frequency is annual for the completed reanalysis, with a recent interim extension; the exact transition between final and interim periods must be followed from the product metadata.
- NetCDF-4 is listed.

This reanalysis uses a numerical ocean model and assimilates observations such as satellite sea-level anomaly, sea-surface temperature, sea-ice concentration and in-situ temperature/salinity profiles. It is a reconstructed best estimate, not a direct raw observation at every grid point.

### D. Global Ocean Waves Reanalysis

- Product ID: `GLOBAL_MULTIYEAR_WAV_001_032`
- Product DOI: https://doi.org/10.48670/moi-00022
- Coverage: global ocean.
- Grid resolution: 0.2° × 0.2° (coarser than the wave forecast product).
- Historical coverage in the current catalogue was listed from 1 January 1980 through 31 October 2026.
- Time step: 3-hourly for averaged wave quantities.
- Variables include significant wave height, mean wave period/direction, swell and wind-wave conditions, and Stokes drift.
- NetCDF-4; product metadata describes monthly/annual update behaviour.

This product is more relevant for long retrospective analysis than immediate operational alerts.

## 3. Access methods and authentication

Official entry points:
- Copernicus Marine Data Store: https://data.marine.copernicus.eu/
- Product catalogue: https://data.marine.copernicus.eu/products
- Toolbox introduction: https://help.marine.copernicus.eu/en/articles/7949409-copernicus-marine-toolbox-introduction
- Download/access methods: https://help.marine.copernicus.eu/en/articles/16733110-how-to-access-and-download-copernicus-marine-data
- Toolbox CLI and Python API documentation: linked from the product's Data access tab.

The main automated method is the **Copernicus Marine Toolbox**, available as:
- Python package/API (`copernicusmarine`);
- command-line interface (CLI).

Common operations include:
- `login` — configure account credentials;
- `describe` — inspect available products/datasets and metadata;
- `get` — download original producer files;
- `subset` — download only selected variables, area, depth and date range;
- Python API operations such as `open_dataset` and `read_dataframe` for programmatic/remote access.

### Registration

- A free Copernicus Marine account is required for Toolbox access/downloads.
- Registration requires an email/account and password.
- Credentials can be configured in the Toolbox credential file or in environment variables:
  - `COPERNICUSMARINE_SERVICE_USERNAME`
  - `COPERNICUSMARINE_SERVICE_PASSWORD`
- On Windows, the documentation shows setting these as environment variables. The password should never be committed to GitHub or pasted into chat.
- No API key token was identified as the normal access method; the Toolbox uses account username/password credentials.

### API character

This is not a typical REST API that returns one small JSON object for each request. It is a data-access service for scientific gridded datasets, using the Toolbox's Python/CLI interfaces and Copernicus data services. Results are generally NetCDF/Zarr or tabular subsets.

## 4. Data formats and file size

Officially listed formats:

| Data type | Original/product format | Toolbox subset formats |
|---|---|---|
| Gridded ocean data | Primarily NetCDF-4; some products list NetCDF-3 | NetCDF, Zarr, CSV |
| Sparse/in-situ data | Dataset-specific | CSV, Parquet, NetCDF |

Important implementation notes:
- NetCDF is the default for gridded subsets and is the natural choice for scientific multidimensional fields.
- Zarr can be useful for chunked/cloud-oriented access and larger arrays.
- CSV is available for some gridded subsets but is not recommended for large grids because files and memory use can become very large.
- The original `get` operation retrieves producer-packaged files; `subset` creates a selected region/time/variable subset.
- Some Toolbox operations use xarray-style datasets/dataframes, which may require Python scientific-data libraries such as xarray and compatible NetCDF/Zarr engines.
- This is meaningfully more complex than parsing a JSON API response.

### Size restrictions

- GUI subset requests have an 800 MB limit per request.
- Programmatic Toolbox subset methods are documented without a fixed request-size restriction; practical limits still come from network bandwidth, processing time, local disk, and system memory.
- The service says there are no quotas on downloaded data volume or bandwidth for the Toolbox account. This must not be interpreted as an unlimited requests-per-second entitlement; no numeric global API request-rate quota was established in this research.

## 5. Geographic coverage and resolution

- Products assessed here cover the global ocean.
- The forecast/reanalysis grids are approximately 8–10 km for the higher-resolution products; global wave reanalysis is coarser at 0.2°.
- The service also contains European regional-seas products with different resolutions and variables.
- The grid is model-based and spatially regular/equirectangular in the listed products.

Important limitations for SupplySentry2:
- An 8 km grid may not resolve a narrow port entrance, channel, harbour basin, shallow coastal approach or a specific berth.
- Land/coast masks and bathymetry affect which grid cells are available near shore.
- A global grid does not guarantee equally useful accuracy near every port or route segment.
- We must test values at representative routes and ports (for example Indian Ocean approaches, Arabian Sea, Bay of Bengal, major East Asia–Europe routes) rather than assuming uniform coastal quality.

## 6. Update frequency and historical depth

Update frequency depends on product:
- Operational global wave forecast: two daily updates (00:00 and 12:00 UTC); forecast horizon up to 10 days.
- Operational global physics forecast: daily update at 12:00 UTC, with a 10-day 3D forecast and a sliding recent time series.
- GLORYS12V1 physics reanalysis: daily/monthly historical means from 1993; a recent interim extension is updated separately from the completed historical record.
- Global wave reanalysis: 3-hourly historical wave quantities from 1980; catalogue indicates monthly/annual update cycles.

Do not assume that "available through the current date" means every time point is final or fully quality-controlled. Operational analyses and forecasts can be revised; reanalysis products may have a production lag. Store product ID, dataset ID, data time, retrieval time, product version/metadata timestamp and whether a value is forecast, analysis, interim or completed reanalysis.

### Timestamp nuance

Copernicus documentation distinguishes original files retrieved with `get` from subset outputs produced through ARCO:
- original dataset timestamps may be represented at the centre of an averaging interval;
- subset outputs can use interval-start timestamps.

The project must inspect time-coordinate metadata and time bounds before comparing Copernicus values with Open-Meteo, IMD or event timestamps. A one-hour or three-hour offset can create false correlations if timestamps are interpreted incorrectly.

## 7. Cost, quotas and request limits

- The official Copernicus Marine product pages describe the service as free, open and systematic.
- A free registered account is required for downloads/subsets.
- The official Toolbox introduction says the service has no quotas on data-volume size or bandwidth for Toolbox usage.
- GUI subset requests are separately limited to 800 MB.
- I found no official numerical API requests-per-second, requests-per-minute or daily request quota in the documentation reviewed.
- No paid tier/price per call was found for these catalogue products during this review.

Interpretation:
- **Data-volume/bandwidth quota:** official documentation says none for Toolbox usage.
- **Request rate/QPS:** not established. Do not call this unlimited API request rate.
- **Practical limit:** large global multidimensional subsets can take substantial time, bandwidth, disk and memory. Keep requests spatially/temporally narrow.

## 8. Licensing, retention and redistribution

The official product page describes the information as "free, open, regular and systematic" and provides a link to the Copernicus Marine Service Licence. The official help page on citation says the actual Licence Agreement controls legal acknowledgement requirements and recommends acknowledging the service and citing the product DOI. For products assessed here, the DOIs are:
- Waves forecast: 10.48670/moi-00017;
- Physics forecast: 10.48670/moi-00016;
- Physics reanalysis: 10.48670/moi-00021;
- Waves reanalysis: 10.48670/moi-00022.

Required acknowledgement guidance shown by the official citation page includes:
- "E.U. Copernicus Marine Service Information; [insert all relevant DOIs links here]"
- For generated/derived works: "Generated using E.U. Copernicus Marine Service Information; [insert all relevant DOIs links here]"

**Licence-text limitation:** the official licence page is JavaScript-rendered and returned only a JavaScript/cookies notice in the hosted research browser, so I could not independently inspect the full current legal text in this session. A secondary dataset-catalogue summary checked in November 2026 describes the licence as granting worldwide, non-exclusive, royalty-free and perpetual permission to use, modify and redistribute products, while stating that the service is free of charge through 30 June 2028. Because that wording could not be confirmed directly from the official licence page here, treat it as a secondary summary and recheck the actual agreement before public redistribution or commercial use.

For this project:
- retain the source/product DOI and retrieval date with the derived values;
- include the required Copernicus Marine acknowledgement in project outputs/paper;
- confirm the live licence before publishing original files, large subsets or derived datasets.

## 9. Data quality and interpretation

Strengths:
- global ocean coverage;
- high-resolution operational wave and physics products;
- multi-day forecasts;
- long historical reanalysis (1980 waves; 1993 physics);
- multiple ocean variables that can complement weather and hazard observations;
- product documentation, quality documents, product IDs, dataset IDs and DOIs;
- access to selected variables and spatial/temporal windows instead of full global files.

Limitations:
- values are model output/analysis/reanalysis, not direct measurements at every grid cell;
- model/assimilation inputs and accuracy vary by product and variable;
- forecast, analysis, interim reanalysis and completed reanalysis must not be mixed;
- coastal grid resolution may be inadequate for a port basin or narrow channel;
- missing/land-masked cells and different time-coordinate conventions require inspection;
- scientific data files are larger and more complex than simple APIs;
- Copernicus Marine does not provide a confirmed route closure, vessel position, port call, shipment status or port-operational order;
- atmospheric wind/pressure forecasts are not the same thing as ocean-surface wave/current products; use an atmospheric weather provider for those variables.

## 10. Complementarity with Open-Meteo Marine and existing sources

Copernicus Marine and Open-Meteo Marine overlap on parts of the marine-weather domain, especially significant wave height and wave forecasts. They should not both be selected automatically.

Copernicus Marine's potential distinctive contribution:
- 3D ocean currents and deeper vertical layers;
- sea-surface height, salinity, mixed-layer depth and sea ice;
- high-resolution global physics analysis/forecast;
- long historical physics and wave reanalysis;
- product-level scientific quality documentation and reproducible DOIs.

Open-Meteo's potential advantage:
- simpler JSON-oriented API and simpler integration;
- convenient location/time-series queries without handling scientific NetCDF/Zarr files;
- useful marine forecast/reanalysis coverage for a lighter operational collector.

Copernicus Marine should earn a place only if the variables it uniquely provides (especially currents/sea level or product-specific wave data) improve route/port risk analysis enough to justify the extra data-processing complexity.

It complements:
- AIS/PortWatch by adding environmental exposure, not ship activity;
- IMD port/coastal bulletins by adding gridded ocean conditions, not official Indian warning/port-signal messages;
- GDACS/Copernicus EMS by adding ocean-state context, not event-specific disaster mapping;
- transport feeds by adding possible environmental conditions, not evidence of an actual operational delay.

## 11. Practical testing status

**Completed:** reviewed official product pages for waves forecast and physics forecast; product data-access listings and dataset IDs; official Toolbox access/format/limit documentation; official registration/authentication guidance; official physics and wave reanalysis catalogue entries; product update schedules, coverage, resolutions, variables and DOIs; official citation guidance.

**Not completed:** no Copernicus Marine account was created; no authenticated Toolbox `describe`, `subset`, `get` or `open_dataset` operation was run; no data file was downloaded or parsed; no route/port grid-cell coverage, latency or variable-quality test was completed; the official licence page could not be read through the hosted browser and must be checked directly before redistribution.

A later Stage C experiment should:
1. create a free account and install the official `copernicusmarine` Toolbox;
2. authenticate locally using environment variables, not a committed script;
3. run `copernicusmarine describe --contains GLOBAL_ANALYSISFORECAST_WAV_001_027` (or the current documented equivalent) and capture the exact dataset IDs/versions;
4. request a small subset around one or two known maritime route/port areas, using only significant wave height, swell, and selected current variables;
5. keep the time window small (for example a few days) and output NetCDF;
6. inspect file size, variable names, units, grid spacing, missing coastal cells, time coordinate/time bounds and update timestamps;
7. compare wave height/current direction against Open-Meteo Marine for the same cells and times;
8. test a historical window using the reanalysis product separately from the operational forecast;
9. record download duration, output bytes and local memory requirements;
10. confirm the current licence text and DOI attribution before using the data in a public demo/paper.

## 12. Provisional assessment

**Provisional fit: technically strong specialist maritime-environment source; optional supporting candidate, not a core transport-disruption feed.**

Reasons to keep:
- free registered access and no documented data-volume/bandwidth quota for Toolbox use;
- global coverage and high-resolution wave/physics products;
- multi-day forecast and long historical reanalysis;
- distinctive ocean-current/sea-level/depth variables not necessarily covered by a simple marine-weather API;
- clear product/dataset catalogue, NetCDF/Zarr options and DOIs.

Reasons to constrain:
- exact request-rate quota not established;
- scientific files are more complex and heavier to process than JSON;
- forecast and reanalysis time semantics must be handled carefully;
- coastal/port suitability needs real sample tests;
- some variables overlap Open-Meteo Marine;
- full current licence text could not be inspected in the hosted browser;
- it does not report vessel movements or confirmed port/route disruptions.

**Stage B disposition:** retain as a medium-to-high-priority specialist maritime-environment candidate for Stage C testing, focused on whether ocean currents and waves add meaningful information beyond Open-Meteo Marine and IMD. Do not integrate the whole catalogue. Select only the smallest number of variables and datasets that demonstrate clear additional value.
