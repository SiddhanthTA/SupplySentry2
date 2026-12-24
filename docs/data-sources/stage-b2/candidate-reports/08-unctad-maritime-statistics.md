# Stage B2 candidate 08 — UNCTAD maritime transport statistics

**B1 inventory row:** 12  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for statistical/benchmark role; exact series, refresh cadence and reuse terms need selection-specific review.

## 1. What this is

UNCTAD publishes maritime transport indicators and statistics, including port throughput, port calls, time spent in ports, fleet and connectivity measures. These are aggregate statistical products, not a real-time disruption feed or shipment tracker.

## 2. Evidence reviewed

- UNCTAD's statistical catalogue lists maritime datasets such as container port throughput, annual and semi-annual port-call performance, port-call counts, liner shipping connectivity and seaborne trade: [UNCTAD maritime statistics](https://stats.unctad.org/Maritime).
- The UNCTAD Review of Maritime Transport points readers to these data products and separates several measures and reporting periods: [UNCTAD maritime statistics references](https://digitallibrary.un.org/record/4092120/files/UNCTAD_RMT_2024--UNCTAD_RMT_2024_Corr.1-EN.pdf).
- World Bank Data360's UNCTAD Maritime dataset description explains that some port-call performance statistics are derived by combining AIS information with port mapping intelligence from MarineTraffic and cover commercial markets and vessels above a stated gross-tonnage threshold: [Data360 dataset description](https://data360files.worldbank.org/data360-data/datasetmetadata/UNCTAD_MT.pdf). This makes the provenance and aggregation method important when interpreting the figures.

## 3. Project fit and coverage

**Primary role:** historical maritime trade and port-performance context.  
**Mode:** maritime.  
**Geography:** country/port-level and global statistics, depending on the selected series.  
**Time behaviour:** annual, semi-annual or other statistical release intervals depending on the indicator; not continuous operational monitoring.

UNCTAD data could support baseline context and evaluation, such as comparing historical port throughput or port-call patterns. It should not be counted as a separate real-time maritime incident feed. Care is needed because some UNCTAD indicators have overlapping concepts with CPPI or PortWatch but use different definitions, time windows and aggregation methods.

## 4. Access, cost and rights

The statistics are publicly discoverable through UNCTAD's online data portals. Each selected series must be checked for download options, metadata, update dates, and licence/attribution or redistribution rules. No API entitlement or unrestricted bulk-reuse right is assumed from portal visibility alone.

## 5. Limitations and risks

- Statistical release lag prevents use as a current warning source.
- Different UNCTAD series can have different definitions, coverage and observation periods.
- Some metrics rely on AIS-derived or commercial-source inputs; provenance and vessel thresholds matter.
- Aggregates do not identify a specific company, supplier, cargo or shipment.
- Combining CPPI, PortWatch and UNCTAD without a defined analytical question may create redundant indicators or incompatible time series.

## 6. B2 disposition

**Retain as an optional historical benchmark family**, but select individual indicators only when they answer a defined evaluation question. Do not add the full catalogue as a live connector, and do not count each statistical series as a distinct operational source.

## 7. Unresolved questions

1. Which exact series are relevant to the project (throughput, port calls, time in port, connectivity)?
2. Are Chennai Port and Kamarajar represented separately and at a useful level?
3. What are each series' latest observation date, release cadence and revision policy?
4. What metadata and licence terms apply to local storage and dashboard display?

## Sources

- [UNCTAD maritime statistics](https://stats.unctad.org/Maritime)
- [UNCTAD Review of Maritime Transport 2024 statistical references](https://digitallibrary.un.org/record/4092120/files/UNCTAD_RMT_2024--UNCTAD_RMT_2024_Corr.1-EN.pdf)
- [World Bank Data360 UNCTAD maritime dataset description](https://data360files.worldbank.org/data360-data/datasetmetadata/UNCTAD_MT.pdf)
- [B1 consolidated matrix, row 12](../../source-screening-stage-b1.md)
