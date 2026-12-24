# Stage B2 candidate 26 — WMO/NOAA cyclone archives including HURDAT2

**B1 inventory row:** 42  
**B1 disposition:** CONDITIONAL (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; geography is not suitable for the India pilot.

## 1. What this is

HURDAT2 is a historical best-track database for tropical and subtropical cyclones in the Atlantic and Northeast/North Central Pacific basins. It is not a global cyclone archive and not a live warning feed.

## 2. Evidence reviewed

- NOAA's National Hurricane Center [data archive](https://www.nhc.noaa.gov/data/) provides Atlantic HURDAT2 (1851–2025) and Northeast/North Central Pacific HURDAT2 (1949–2025).
- The data are comma-delimited text with six-hourly location, maximum wind, central pressure and, from 2004 onward, storm-size information.
- The official page records dataset revision dates in 2026. The latest update date is not the same as the latest season in the historical series.

## 3. Project fit and coverage

**Primary role:** historical tropical-cyclone track benchmark.  
**Mode:** cross-mode natural-hazard context.  
**Geography:** Atlantic and Northeast/North Central Pacific only; does not provide North Indian Ocean/Bay of Bengal best-track coverage.  
**Time behaviour:** historical archive with periodic revisions.

This may be useful for a US-focused historical evaluation, but it is not a suitable cyclone archive for the Chennai pilot. For Indian Ocean hazards, prefer official IMD/RSMC New Delhi products or a truly global source such as GDACS, while preserving their own native semantics.

## 4. Access, cost and rights

NHC provides public downloads in text format. Confirm NOAA data-use and attribution information for the selected file before republication. The data are a historical scientific archive rather than an API that needs frequent polling.

## 5. Limitations and risks

- Basin coverage excludes the Indian Ocean.
- Six-hourly historical best tracks are not live warning products.
- Archive revisions can modify historical records.
- It should not be described as a global cyclone source.
- A track does not prove that a particular port or shipment was affected.

## 6. B2 disposition

**Defer from the India pilot; retain only as a historical benchmark for a future US/Atlantic case study.** Do not add it to the project's operational pipeline.

## 7. Unresolved questions

1. Is a US/Atlantic historical cyclone evaluation part of the project?
2. If yes, which HURDAT2 basin matches that evaluation?
3. What version/revision date will be pinned?
4. Which Indian Ocean source will supply the relevant regional historical/operational track information instead?

## Sources

- [NOAA NHC Data Archive](https://www.nhc.noaa.gov/data/)
- [B1 consolidated matrix, row 42](../../source-screening-stage-b1.md)
