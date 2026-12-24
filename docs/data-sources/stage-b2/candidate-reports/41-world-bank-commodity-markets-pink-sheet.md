# Stage B2 candidate 41 — World Bank Commodity Markets / Pink Sheet

**B1 inventory row:** 59  
**B1 disposition:** CONDITIONAL (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for monthly/annual publications and terms framework; exact material coverage needs review.

## 1. What this is

The World Bank's Commodity Markets data, commonly called the Pink Sheet, publishes international benchmark prices for primary commodities. It provides monthly and annual price series and supporting reports. It is not an inventory of physical supply, a shortage alert or a shipment tracker.

## 2. Evidence reviewed

- The official [Commodity Markets page](https://www.worldbank.org/en/research/commodity-markets) lists monthly and annual price data. The page currently exposes **December 2026** monthly and annual XLS publications, along with a historical data archive.
- The page identifies the data-use and licensing section. The World Bank's [Dataset Terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets) generally provide public datasets free of charge under CC BY 4.0 with attribution, but explicitly warn that some third-party datasets may have different or restricted terms.
- The World Bank's [summary terms](https://data.worldbank.org/summary-terms-of-use) permit API use and data reuse subject to attribution and the dataset-specific conditions.

## 3. Project fit and coverage

**Primary role:** monthly/annual commodity-price context and historical benchmark.  
**Mode:** cross-mode supply-chain context.  
**Geography:** global benchmark series; individual price series may refer to a named benchmark market or price assessment rather than every country.  
**Time behaviour:** monthly and annual releases, with publication lag and revisions.

This can add a macroeconomic/price context layer for relevant metals and energy inputs. However, lithium, nickel, cobalt, graphite, copper and rare-earth materials may not all have equivalent Pink Sheet series. The series' exact commodity definition and price benchmark must be checked. A price rise does not prove a physical shortage, transport disruption or supplier risk.

## 4. Access, cost and rights

Monthly/annual XLS and historical archives are publicly downloadable. World Bank dataset terms generally allow reuse and redistribution with attribution under CC BY 4.0, subject to third-party exceptions and additional terms. No paid data subscription is needed for the public files. Preserve the series label, source/benchmark, currency/unit, period, retrieval date and any revisions.

## 5. Limitations and risks

- Not all EV battery materials have a matching benchmark series.
- Price benchmarks may reflect a market location or contract type and not Indian procurement prices.
- Monthly cadence is too slow for operational incident detection.
- Market price changes are influenced by demand, policy, inventory and financial factors, not just logistics.
- Third-party source exceptions in World Bank data terms must be checked per series.

## 6. B2 disposition

**Retain as an optional economic benchmark**, outside the operational disruption pipeline. Include only if the project explicitly uses commodity-price context or scenario sensitivity, and only for series with clear definitions and relevant coverage.

## 7. Unresolved questions

1. Which exact Pink Sheet series correspond to the project's monitored materials?
2. Are lithium/graphite/rare-earth series absent or defined differently from the project's material categories?
3. What is the data source and benchmark market behind each chosen series?
4. Does any selected series carry third-party licence restrictions?

## Sources

- [World Bank Commodity Markets / Pink Sheet](https://www.worldbank.org/en/research/commodity-markets)
- [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets)
- [World Bank summary terms](https://data.worldbank.org/summary-terms-of-use)
- [B1 consolidated matrix, row 59](../../source-screening-stage-b1.md)
