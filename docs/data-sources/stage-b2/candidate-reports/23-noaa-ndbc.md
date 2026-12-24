# Stage B2 candidate 23 — NOAA National Data Buoy Center (NDBC)

**B1 inventory row:** 37  
**B1 disposition:** CONDITIONAL (US REGION)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; geographic mismatch with Chennai pilot remains.

## 1. What this is

NOAA NDBC publishes observations from coastal and offshore buoys and other marine stations, including meteorological and wave measurements. These are observations, not forecasts or warnings.

## 2. Evidence reviewed

- NOAA's [NDBC Web Data Guide](https://www.ndbc.noaa.gov/docs/ndbc_web_data_guide.pdf) says most public data are available as ASCII files over HTTPS.
- The guide describes the `realtime2` directory as holding current data for roughly the last 45 days. These real-time records have undergone automated quality-control checks as received and are released through the Global Telecommunications System.
- Station data include standard meteorological, continuous wind, wave spectral and other files, depending on station/instrument.

## 3. Project fit and coverage

**Primary role:** direct marine/weather observations from instrumented stations.  
**Mode:** maritime.  
**Geography:** NDBC station network is focused on US coastal and offshore areas; it is not an Indian coastal observing network.  
**Time behaviour:** real-time operational files plus historical archives, with product/station-specific availability.

NDBC demonstrates the value of actual buoy observations, but it does not fill the Chennai local-data need. It could be useful for a future US-based comparative case study, not the current pilot.

## 4. Access, cost and rights

The documentation describes direct public HTTPS downloads. No paid access is identified for ordinary public station data. Check NOAA's current data-use and attribution information before republishing. NOAA documentation warns against relying on FTP for future workflows and recommends HTTPS.

## 5. Limitations and risks

- Geographic mismatch with India is decisive for the current pilot.
- Not every station measures every variable.
- A station's data may be missing, delayed or quality-flagged.
- Observations are point samples and should not be treated as conditions over an entire port or sea corridor.
- Realtime data's 45-day history is not a substitute for a long historical archive.

## 6. B2 disposition

**Defer from the Chennai operational source shortlist.** Retain as a comparator/reference if a US-region pilot is ever chosen. For India, prioritize IMD/INCOIS and evaluate Copernicus products for marine observations/forecasts.

## 7. Unresolved questions

1. Is there any future US-region evaluation requiring direct buoy data?
2. Which station variables and QC flags are available for that test?
3. What are the current NOAA reuse/attribution conditions?
4. Can an Indian station network provide the same kind of local observation more directly?

## Sources

- [NDBC Web Data Guide](https://www.ndbc.noaa.gov/docs/ndbc_web_data_guide.pdf)
- [NDBC Realtime2 data directory](https://www.ndbc.noaa.gov/data/realtime2/)
- [B1 consolidated matrix, row 37](../../source-screening-stage-b1.md)
