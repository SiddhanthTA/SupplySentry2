# Stage B2 candidate 24 — NOAA International Comprehensive Ocean-Atmosphere Data Set (ICOADS)

**B1 inventory row:** 38  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for marine-observation archive; operational ingestion suitability is not established.

## 1. What this is

ICOADS is a large international collection of surface marine observations from ships, buoys and other observing platforms. It includes long historical records and near-real-time products. It is a scientific observation archive, not a curated live port-incident feed.

## 2. Evidence reviewed

- NOAA NCEI describes ICOADS as a comprehensive surface marine dataset spanning 1662 to the present: [official ICOADS product page](https://www.ncei.noaa.gov/products/international-comprehensive-ocean-atmosphere-data-set).
- The page lists near-real-time daily observations in IMMA1 and NetCDF, plus long historical/monthly observation and gridded-summary products. Global access is described as free.
- The NCAR access option provides spatial, temporal and parameter subsetting and quality-flag application.

## 3. Project fit and coverage

**Primary role:** global surface marine observation archive for scientific context and retrospective analysis.  
**Mode:** maritime.  
**Geography:** global but observation density is uneven and driven by ships/buoys/platform availability.  
**Time behaviour:** daily near-real-time files and long historical/monthly products.

ICOADS may support historical marine weather baselines or retrospective model evaluation. It is less suitable for a small operational risk-monitoring pipeline because of its heterogeneous observation formats, quality flags, irregular spatial distribution and processing overhead.

## 4. Access, cost and rights

NOAA NCEI describes free global distribution and provides NRT daily data in documented formats. The selected delivery route, download size, QC fields, and product-specific reuse/attribution terms must be checked. Do not treat the full archive as a small API response.

## 5. Limitations and risks

- Ship/buoy observation density varies greatly by region and time.
- Heterogeneous observation types and quality flags require careful filtering.
- Historical and gridded products are not equivalent to direct, current observations at a named port.
- Daily files can be large relative to the project's needs.
- Data processing may be disproportionate to the benefit for the Chennai pilot.

## 6. B2 disposition

**Defer from the primary operational shortlist; retain as a scientific/historical fallback.** Use only if a defined evaluation requires long-term marine surface observations that simpler India-focused products cannot provide.

## 7. Unresolved questions

1. Is there a specific historical or NRT analysis that requires ICOADS?
2. Does the selected NRT dataset have meaningful observations near Chennai?
3. Which file format and quality-control fields would be required?
4. What storage and processing resources would the chosen time window require?

## Sources

- [NOAA NCEI ICOADS](https://www.ncei.noaa.gov/products/international-comprehensive-ocean-atmosphere-data-set)
- [B1 consolidated matrix, row 38](../../source-screening-stage-b1.md)
