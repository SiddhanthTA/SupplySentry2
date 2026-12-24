# Stage B2 candidate 19 — US BTS Airline On-Time Performance data

**B1 inventory row:** 32  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for US historical benchmark role; not a live or global operational feed.

## 1. What this is

The US Bureau of Transportation Statistics (BTS) publishes historical on-time performance records for reporting US air carriers. It includes scheduled and actual flight times, cancellations, diversions and delay causes.

## 2. Evidence reviewed

- The official [BTS Transtats table profile](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ) describes reporting-carrier on-time performance with monthly frequency, records from 1987 onward and flight-level schedule/actual time, cancellation, diversion, taxi and delay-cause fields.
- The [database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD) describes the coverage as certified US air carriers meeting the reporting threshold for domestic scheduled passenger revenue.

## 3. Project fit and coverage

**Primary role:** historical aviation delay/cancellation benchmark.  
**Mode:** air.  
**Geography:** US domestic scheduled passenger operations and reporting carriers; not India and not a global cargo dataset.  
**Time behaviour:** monthly release, with historical records.

The dataset can support an academic benchmark experiment about delay patterns, but it is geographically and operationally mismatched to an India-first freight risk pilot. It is not evidence about Chennai cargo flight reliability.

## 4. Access, cost and rights

BTS makes the data available through its Transtats database and download functions. The precise download endpoint, file format, API/bulk extraction mechanism, and rights for republication of derived tables should be documented if used. No paid subscription is assumed.

## 5. Limitations and risks

- Domestic US passenger-airline focus limits direct relevance to freight.
- Monthly aggregation/reporting lag makes it unsuitable for live risk monitoring.
- Carrier reporting thresholds create coverage-selection effects.
- US delay causes and operating conditions may not generalize to India.
- Do not combine this benchmark with global airport weather observations as if they describe the same flight population.

## 6. B2 disposition

**Retain only as an optional historical benchmark**, useful if the project includes a US aviation-method evaluation. It should not enter the Chennai operational source set and should not be counted as a live feed.

## 7. Unresolved questions

1. Is there a defined research question requiring US domestic passenger delay data?
2. Can any analysis be transferred to cargo operations without misleading generalization?
3. What is the intended time range and required table granularity?
4. What attribution and derived-data publication conditions apply?

## Sources

- [BTS Reporting Carrier On-Time Performance table](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ)
- [BTS Airline On-Time database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD)
- [B1 consolidated matrix, row 32](../../source-screening-stage-b1.md)
