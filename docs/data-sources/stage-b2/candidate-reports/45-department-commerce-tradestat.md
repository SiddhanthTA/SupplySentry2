# Stage B2 candidate 45 — Department of Commerce TRADESTAT

**B1 inventory row:** 75  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for portal and reporting scope; observed data currency needs caution.

## 1. What this is

TRADESTAT is the Department of Commerce's Export Import Data Bank. It presents India's imports and exports by commodity, country and region, in rupee and US-dollar values, with quantity at detailed product-code level.

## 2. Evidence reviewed

- The Ministry's [Trade Statistics page](https://www.commerce.gov.in/ministryofcommerce/node/893) says monthly export/import statistics are available from January 2007 and are updated monthly based on DGCI&S data. Quantity is available at the 8-digit commodity level.
- The [Department of Commerce Trade Data & Statistics page](https://www.commerce.gov.in/ministryofcommerce/node/1050) distinguishes annual and monthly data-bank products.
- A current [TRADESTAT monthly report page](https://tradestat.commerce.gov.in/tag/monthly_trade_rs), viewed on 24 December 2026, displayed a report date of 23 December 2026 but its note said final data were available only through March 2024 and provisional data through June 2024. It also states the figures have no legal sanctity and are for general reference, with official DGCI&S publications to be checked for formal reference.
- A Ministry annual report describes TradeStat API modules for other government dashboards, but says the API used for the Minister's unified dashboard is not publicly accessible. It does not establish a general public API for the TRADESTAT portal: [Ministry Annual Report](https://www.commerce.gov.in/wp-content/uploads/2024/12/Annual-Report-English-Lower-Resolution-1.pdf).

## 3. Project fit and coverage

**Primary role:** India trade-dependency benchmark by product and partner country.  
**Mode:** cross-mode upstream supply-chain context.  
**Geography:** India imports/exports, with commodity, country and region breakdowns.  
**Time behaviour:** intended monthly reporting, but the observed page's data note indicates a substantial lag in the data currently displayed.

This can provide detailed product/country context for the materials used in the project, potentially at 8-digit HS/ITC-HS granularity. It cannot identify suppliers or individual shipments. Its present reporting lag weakens use as a timely risk indicator but does not necessarily invalidate a historical baseline.

## 4. Access, cost and rights

The public portal offers report tables and Excel output. No general public API entitlement has been established. Ministry pages state that data are sourced from DGCI&S. The displayed disclaimer says portal figures are for general reference and should be verified against official DGCI&S publications. Reuse, automated retrieval and long-term storage conditions require review.

## 5. Limitations and risks

- The visible 23 December 2026 report page still identifies final data only through March 2024 and provisional data through June 2024. A recent page timestamp is not the same as recent observations.
- An official Ministry API exists for specific government dashboard integrations, but public access is not established.
- HS classification revisions and commodity definitions need version control.
- National trade totals do not reveal the supplier or shipment exposure of a fictional company.
- Data on the portal carry an explicit general-reference/no-legal-sanctity disclaimer.

## 6. B2 disposition

**Retain only as a historical India trade benchmark, with a significant freshness warning.** It should not be part of the operational monitoring pipeline. Before any Stage C test, decide whether a historical trade-dependency baseline is actually needed and whether current official DGCI&S data can be accessed more directly.

## 7. Unresolved questions

1. Is the June 2024 provisional cutoff still the latest data available through the displayed TRADESTAT view?
2. Is a public data export/API available beyond the Excel report interface?
3. Which current HS code revision and material codes should be used?
4. Can the latest official DGCI&S release be used instead of this portal's lagged view?

## Sources

- [Ministry of Commerce — monthly Trade Statistics](https://www.commerce.gov.in/ministryofcommerce/node/893)
- [Department of Commerce — Trade Data & Statistics](https://www.commerce.gov.in/ministryofcommerce/node/1050)
- [TRADESTAT monthly report](https://tradestat.commerce.gov.in/tag/monthly_trade_rs)
- [Ministry of Commerce Annual Report](https://www.commerce.gov.in/wp-content/uploads/2024/12/Annual-Report-English-Lower-Resolution-1.pdf)
- [B1 consolidated matrix, row 75](../../source-screening-stage-b1.md)
