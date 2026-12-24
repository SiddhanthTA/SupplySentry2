# Stage B2 candidate 40 — UN Comtrade API

**B1 inventory row:** 58  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for public/free API tiers; product-specific reporting lag and material-code coverage need review.

## 1. What this is

UN Comtrade is the United Nations' global database of official international merchandise and services trade statistics. It records imports and exports by reporting country, partner, period and product classification. It is not an individual company shipment database.

## 2. Evidence reviewed

- The [official API documentation](https://comtrade.un.org/en/api-docs) describes public preview endpoints and keyed Data API endpoints. The public preview needs no API key but is limited to 500 rows and one period/product per call.
- The [official subscription page](https://comtrade.un.org/en/subscriptions) states that a free registered account can make up to 500 API calls per day, at one call per second, with up to 100,000 records per request. Premium tiers raise limits and add bulk/async downloads; they are not required for a bounded academic analysis.
- A free API key may be required for the registered-user data APIs and can be renewed periodically. Premium is for larger data volumes and is not assumed here.

## 3. Project fit and coverage

**Primary role:** historical trade-dependency benchmark.  
**Mode:** cross-mode supply-chain context.  
**Geography:** global reporting countries and trade partners, depending on the reporter/product/year coverage.  
**Time behaviour:** annual and monthly reporting, with national reporting and revision lags.

Comtrade can help estimate a country's dependence on imports of lithium, nickel, cobalt, graphite, copper or selected components, subject to HS classification. It cannot reveal a particular supplier, port call, shipment or current shortage. Country-level trade concentration is a baseline signal, not proof of exposure to a specific company.

## 4. Access, cost and rights

Public previews are free without a key. A free registered user account supports more substantial but bounded API access. Premium access is paid and unnecessary for the initial research scope. Review the dataset's terms and attribution requirements and preserve reporter, partner, HS revision, flow, period, quantity/value units and retrieval/version metadata.

## 5. Limitations and risks

- National trade data can be released with a lag and later revised.
- HS codes change between revisions; material mapping must be versioned.
- Commodity-level aggregates cannot identify suppliers or specific cargo.
- Quantity units may differ by commodity and country; values may be reported in different currencies.
- Avoid using trade statistics as a current disruption observation.

## 6. B2 disposition

**Retain as a useful historical/structural benchmark**, not a live monitoring feed. It is suitable for material-dependency context and evaluation baselines if the project defines exact HS codes and accepts reporting lag. Use the free account tier first; do not purchase Premium.

## 7. Unresolved questions

1. Which HS codes and revisions best represent the selected battery materials?
2. Are monthly records sufficiently complete for India and the chosen partner countries?
3. What are the latest available periods for each selected product/reporter pair?
4. Is the free API quota sufficient for a bounded annual/monthly data pull?

## Sources

- [UN Comtrade API documentation](https://comtrade.un.org/en/api-docs)
- [UN Comtrade free and premium subscriptions](https://comtrade.un.org/en/subscriptions)
- [UN Comtrade help center](https://uncomtrade.org/docs/un-comtrade-api/)
- [B1 consolidated matrix, row 58](../../source-screening-stage-b1.md)
