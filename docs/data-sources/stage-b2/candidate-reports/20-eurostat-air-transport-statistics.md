# Stage B2 candidate 20 — Eurostat air transport statistics

**B1 inventory row:** 33  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for European statistical benchmark role; specific series and usage terms need confirmation.

## 1. What this is

Eurostat publishes European air transport statistics covering passenger transport, freight/mail, flight numbers, airports, infrastructure and aircraft fleet. The datasets are statistical products, not live flight-operation feeds.

## 2. Evidence reviewed

- Eurostat's [air transport topic page](https://ec.europa.eu/eurostat/en/web/transport/information-data/air-transport) lists freight and mail tonnes, flight counts, passenger and airport infrastructure indicators.
- Eurostat describes monthly data reporting by EU countries plus EFTA and candidate countries for airports above the specified passenger-unit threshold. This means coverage should not be assumed for all airports or every freight operator.
- Eurostat provides free programmatic API access to public statistical datasets and metadata; the [API introduction](https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-introduction) documents twice-daily database updates when new data or structural changes are available.
- The topic page says monthly data are published with substantial lag (up to seven months after the reference month for some regulated series), and final annual data later.

## 3. Project fit and coverage

**Primary role:** historical/aggregate air freight and airport-activity benchmark.  
**Mode:** air.  
**Geography:** EU, EFTA and candidate countries depending on dataset; not India.  
**Time behaviour:** monthly/annual statistics with release lag.

This source can provide European freight/mail context if the research scope includes European routes or a comparative benchmark. It cannot supply current cargo flight status, local Chennai weather or an individual shipment movement.

## 4. Access, cost and rights

Eurostat's public REST APIs provide free access to statistical data and metadata. The dataset's own metadata and Eurostat reuse notice should be checked for the selected table, including attribution and whether any third-party source restrictions apply. No paid access is assumed for ordinary public datasets.

## 5. Limitations and risks

- The geography excludes India.
- Many tables have substantial reporting lag.
- Airport reporting thresholds and confidentiality restrictions affect completeness.
- Aggregates do not identify a specific airline shipment or company cargo.
- It overlaps conceptually with other aggregate statistics, so only named datasets should be selected.

## 6. B2 disposition

**Retain as an optional European air-freight benchmark**, not as part of the Chennai live-monitoring source set. Use only if an international/european baseline is explicitly needed in the evaluation.

## 7. Unresolved questions

1. Which Eurostat dataset code contains the exact freight/mail measures required?
2. Does it cover the target airports and freight-only flights consistently?
3. What are the latest observation date and final/preliminary revision rules?
4. What reuse and attribution statement applies to downloaded data and derived charts?

## Sources

- [Eurostat air transport statistics](https://ec.europa.eu/eurostat/en/web/transport/information-data/air-transport)
- [Eurostat API introduction](https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-introduction)
- [Eurostat API getting started](https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-getting-started)
- [B1 consolidated matrix, row 33](../../source-screening-stage-b1.md)
