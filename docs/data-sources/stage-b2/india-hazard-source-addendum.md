# B2 Addendum — Additional India-Specific Water and Rainfall Sources

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Relationship to B1:** These are post-B1 discoveries. They are not silently added to the original 79-entry Stage A/B1 inventory or its decision counts.

## 1. Why this addendum exists

The original source scan already included IMD, GDACS, USGS, Open-Meteo and several Copernicus candidates. A deeper India-focused pass found three further candidates that may fill gaps:

- CWC Advisory Flood Forecast (river and reservoir flood forecasts);
- INCOIS wave and ocean forecast services / ERDDAP;
- MOSDAC GSMaP_ISRO rainfall.

They are documented here as **supplementary candidates**, not approved integration sources. The goal is to see whether they add a distinct risk signal beyond the existing candidates.

## 2. CWC — Advisory Flood Forecast (AFF)

**What it provides:** Forecast river water levels and reservoir inflows for flood-risk awareness. It may help identify possible inland flooding pressure near river crossings, industrial regions and transport corridors. It does not report a road closure or confirm that a shipment is affected.

**Official documentation:**
- CWC's 2024 appraisal report describes a seven-day advisory flood forecast for 20 major river basins across India.
- It describes coverage of 200 water-level forecast stations and 138 reservoir-inflow forecast stations.
- It says the system is updated every three hours for all stations.
- The model combines hydrological rainfall-runoff and hydrodynamic river/reservoir modelling. Forecasts depend on rainfall forecasts, reservoir releases, drainage conditions and measurement uncertainty.

**Live portal check:**
- Public portal: [CWC Advisory Flood Forecast](https://aff.india-water.gov.in/home.php).
- When checked on 2026-12-24, the portal displayed **Last model run: 2026-12-24 15:45** and said forecasts are updated every three hours.
- This is a fresh portal timestamp at the time of web inspection. It is not yet evidence that the underlying station values are accessible through a stable machine-readable API.
- The portal labels itself Beta and includes a disclaimer about forecast uncertainty and possible omissions.

**Access / technical status:**
- Public portal page is readable without a key in the browser.
- The actual forecast map/data feed, machine endpoint, response structure, station IDs, update handling and bulk retrieval limits are not yet established.
- The focused PowerShell probe requests the portal HTML, captures the current displayed model-run timestamp, and reports script references that may reveal the data-loading mechanism. It does not download all forecast values.

**B2 disposition:** `CONDITIONAL — HIGH VALUE TO INVESTIGATE`.

Why: This is a distinct India-wide flood forecast layer, potentially useful for inland road and logistics exposure. Keep it only if the current station forecast data can be accessed reliably and mapped to selected assets/corridors. Do not treat forecast station level as an observed closure.

## 3. INCOIS — wave and ocean prediction services / ERDDAP

**What it provides:** Ocean state and wave forecast information that could add an India-focused marine forecast layer near ports and along sea routes.

**Official wave model information:**
- INCOIS's Regional Specialized Meteorological Centre (RSMC) page describes a WAVEWATCH III-based operational wave forecast.
- Published horizontal resolution: **8 km × 8 km**.
- Published temporal resolution: **3-hourly**.
- Listed variables include significant wave height, swell wave height, wind-sea height, mean and peak wave periods, and swell/wind-sea periods.
- Published domain: 20°E–140°E and 80°S–30°N.
- INCOIS also provides marine warnings and services such as high-wave alerts and other ocean-state forecasts through its public service channels. App-level availability does not automatically mean that every product has a public API.

**ERDDAP access:**
- Public server: [INCOIS ERDDAP](https://erddap.incois.gov.in/erddap/index.html).
- ERDDAP supports standardised, programmatic subset requests through `griddap` for gridded data and `tabledap` for tabular data. It can return common formats such as CSV, JSON and NetCDF.
- The public server confirms that datasets can be searched and queried by coordinate/time ranges.
- Important distinction: the existence of an ERDDAP service does not prove that the operational RSMC wave forecast is exposed there as a current, downloadable dataset. A specific dataset ID, variables, coverage, time range and access conditions still need checking.

**B2 disposition:** `CONDITIONAL — HIGH VALUE TO INVESTIGATE`.

Why: It could complement IMD warnings with gridded ocean-state forecasts (especially waves and swell), but do not add it if the operational forecast product cannot be retrieved or if it merely duplicates an existing source without meaningful added value.

## 4. MOSDAC / ISRO — GSMaP_ISRO Rain

**What it provides:** Gauge-adjusted satellite rainfall estimates focused on the Indian landmass.

**Official product details:**
- Horizontal resolution: 0.1° × 0.1°.
- Temporal resolution: hourly.
- Available period: March 2000 onward.
- The product uses satellite rainfall inputs with IMD gauge adjustment.
- The current product page identifies Version 1.0 as Beta.
- The metadata says Open Access, but the page directs users to download the science product through MOSDAC Single Sign-On.
- The page also says new data will be added intermittently. Thus an hourly grid does not by itself prove that the latest observation is available in near real time.

**B2 disposition:** `DEFER — ACCESS/FRESHNESS CHECK REQUIRED`.

Why: It may be valuable as a rainfall observation/estimation dataset, but the apparent difference between the Open Access metadata and SSO download workflow, Beta status and intermittent updates need clarification. Do not make this a first-wave operational dependency.

## 5. Complementarity and priority

| Candidate | Distinct signal | Potential overlap | Current decision |
|---|---|---|---|
| CWC AFF | Modelled river levels and reservoir inflow forecasts | IMD basin rainfall forecast, GDACS flood alerts | Conditional; investigate actual station values and machine access |
| INCOIS wave forecast | Gridded waves, swell, wind-sea state and wave periods | IMD marine bulletins, Open-Meteo Marine | Conditional; find a current, accessible wave dataset ID |
| MOSDAC GSMaP_ISRO | Hourly gauge-adjusted satellite rainfall estimate | IMD rainfall, CWC model inputs and forecasts | Defer; resolve SSO, freshness and Beta limitations |

Do not automatically integrate all three. The CWC layer could fill an inland river-flood forecasting gap. INCOIS could fill a marine wave-state gap. MOSDAC should only be reconsidered if rainfall observation quality or history is a demonstrated gap.

## 6. Local checks added to the focused PowerShell probe

The [five-region pilot probe](../../../experiments/source-probes/probe_pilot_region.ps1) now includes:
- CWC AFF portal status and displayed Last model run time, plus page script references for identifying how the forecast map loads its data;
- INCOIS ERDDAP grid catalog lookup and a compact list of potential wave/wind/current/surge/swell dataset matches.

These are discovery checks, not full data validation. For any candidate INCOIS dataset, the follow-up must inspect its metadata, temporal coverage, geographic bounds, variable names/units and a tiny coordinate/time subset before considering it useful.

## 7. Official references

- [CWC Appraisal Report 2024, Chapter 5: Advisory Flood Forecast](https://cwc.gov.in/sites/default/files/appraisal-report-2024-publicationcompressed.pdf#page=43)
- [CWC Advisory Flood Forecast portal](https://aff.india-water.gov.in/home.php)
- [INCOIS RSMC Waves and Ocean Prediction](https://incois.gov.in/oceanservices/osf_w_rsmc.jsp)
- [INCOIS ERDDAP home](https://erddap.incois.gov.in/erddap/index.html)
- [INCOIS ERDDAP griddap documentation](https://erddap.incois.gov.in/erddap/griddap/documentation.html)
- [MOSDAC GSMaP_ISRO Rain product page](https://mosdac.gov.in/gsmap-isro-rain)

## 8. Status

No candidate in this addendum has passed endpoint testing, complete data-quality assessment or usage-rights review. No integration approval is implied.
