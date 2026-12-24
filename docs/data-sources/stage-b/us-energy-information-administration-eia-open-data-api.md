# Stage B source assessment — U.S. Energy Information Administration (EIA) Open Data API

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; API key creation and route-level authenticated tests remain pending.  
**Source role:** Energy supply/price/flow context — petroleum, natural gas, coal, electricity and international energy statistics.

## 1. What EIA provides

The U.S. Energy Information Administration (EIA) publishes large collections of energy statistics through its Open Data API v2 and bulk download facility.

The most relevant data families include:

- **Petroleum:** production, reserves, imports/exports, movements, prices, stocks, refining/processing, and crude imports by country of origin and port of entry.
- **Natural gas:** production, supply/disposition, prices, storage and trade.
- **Coal:** production, shipments, mine/plant receipts, prices, exports/imports and stocks.
- **Electricity:** hourly balancing-authority demand, generation and power transfers; monthly generation, capability and retail sales.
- **International energy:** monthly and annual production, consumption, imports/exports and other country-level energy series.
- **Total energy / State Energy Data System (SEDS):** consolidated U.S. energy statistics.
- **Energy outlooks:** short-term monthly and long-term annual forecasts, including international outlook products.

The API contains a very large hierarchy of datasets and series. The documentation says the system contains millions of data series across the EIA families. The exact useful dataset must be chosen by route and metadata rather than querying every category.

## 2. Why it may help SupplySentry2

Potential relevance:
- monitor energy prices that affect transport, manufacturing and logistics costs;
- monitor petroleum imports/exports by country, grade, destination and port of entry;
- understand energy supply/disposition and storage context;
- identify country-level international energy trade changes;
- compare a disruption with changes in energy flows or fuel prices.

The petroleum import datasets are especially relevant to logistics because EIA lists crude-oil imports by country of origin and port of entry, including grade, quantity and movement method (tanker, pipeline and barge) in specific datasets.

However:
- EIA is a **U.S. government energy statistics source**, not a global supply-chain event feed.
- The international data are estimates compiled from multiple sources and are not generally official U.S. government statistics in the same sense as survey-based U.S. data.
- It is not a named shipment tracker, vessel AIS feed, port closure feed, supplier inventory system or mine-disruption alert.
- It does not provide critical-mineral trade data for lithium, cobalt, graphite or rare earths as a general substitute for UN Comtrade/TRADESTAT/USGS.

This source is useful only if fossil energy, electricity, fuel costs or U.S.-linked energy flows are within the project's chosen risk scope.

## 3. Official access points

- EIA Open Data: https://www.eia.gov/opendata/
- Developer/API overview: https://www.eia.gov/developer/
- API v2 technical documentation: https://www.eia.gov/opendata/documentation.php
- API registration: https://www.eia.gov/opendata/register.php
- API FAQs and throttling guidance: https://www.eia.gov/opendata/faqs.php
- Bulk downloads: https://www.eia.gov/opendata/v1/bulkfiles.php
- International Energy Statistics: https://www.eia.gov/international/data/
- EIA API terms of service: https://www.eia.gov/opendata/terms-of-service.php
- EIA copyright and reuse policy: https://www.eia.gov/about/copyrights_reuse.php

Main API host:

`https://api.eia.gov/v2/`

API v2 uses a RESTful hierarchy of route segments and query parameters. A route can be explored by requesting parent nodes and following child dataset routes.

Example route family:
`https://api.eia.gov/v2/electricity/...`

The API v1 is legacy/deprecated. New work should use API v2.

## 4. Authentication and access

### API

- A free EIA API key is required.
- Registration is available through the official EIA site.
- The key is emailed to the registered address.
- The API key is passed as a query parameter: `api_key=...`.
- EIA's API terms apply to access and use.
- A key is associated with the user's usage; throttling can temporarily suspend access when limits are exceeded.

Do not paste the key into chat, commit it to GitHub, or place it in frontend code. Keep it in a local environment variable.

### Bulk files

- A key is **not required** for the bulk download facility.
- EIA provides a bulk manifest listing dataset identifiers, descriptions, update dates, access URLs, formats and other metadata.
- Each bulk file is distributed as a ZIP. The extracted text file contains JSON objects (one complete object per line) for the series and categories in that dataset.

For bulk snapshots, the manifest can help detect updated datasets without repeatedly requesting each series.

## 5. Formats and response structure

### API v2

- HTTPS REST-style GET requests.
- Default output: JSON.
- XML output can be requested with the `out=xml` parameter.
- The API supports route metadata and data requests.
- The API uses hierarchical route segments, data columns, frequency, facets, date ranges, sort and pagination.
- Metadata requests can return the available child routes, data descriptions, frequencies, facets and other dataset metadata.
- Data queries use the `/data` route suffix and a `data[]` parameter to select fields.

Typical response content includes:
- response metadata;
- dataset/route information;
- frequency and date format;
- total matching row count;
- returned data rows;
- echoed request parameters;
- API version;
- warnings where the request exceeded a documented return cap or parameter range.

### Bulk data

- Manifest file: text/metadata manifest.
- Downloaded bulk files: ZIP.
- Extracted content: text file with one complete JSON object per line.
- Bulk collections include Electricity, Natural Gas, Petroleum, Coal, International Energy Data, Total Energy, SEDS, Short-Term Energy Outlook, U.S. Electric System Operating Data and other EIA data families.

The bulk facility is useful for datasets that need periodic snapshots, while API v2 is more suitable for narrowly filtered, incremental queries.

## 6. Coverage and temporal frequency

Coverage and temporal frequency vary by dataset.

Examples:
- U.S. petroleum prices may be daily, weekly, monthly or annual depending on series.
- U.S. petroleum imports/exports include weekly, monthly and annual series; monthly/annual crude imports can be organized by port of entry and other dimensions.
- U.S. electricity balancing-authority operations include hourly demand, generation and power-flow information.
- Electricity generation and retail sales include monthly and annual datasets.
- EIA International Energy Statistics include monthly/quarterly/annual datasets for selected fuels and countries.

At the time of review, EIA's International Energy Statistics page listed:
- petroleum and other liquids monthly data through September 2026;
- quarterly petroleum data through Q3 2026;
- annual petroleum and natural gas datasets through 2025;
- annual coal trade/reserves and electricity through 2025;
- other energy datasets with varying latest years.

The International Energy Statistics page explicitly warns that:
- these international datasets are not generally official U.S. government statistics;
- EIA does not collect them through its own surveys;
- they are estimated using a variety of methods and sources, including government and third-party commercial sources.

Therefore, country coverage, series availability and data quality must be checked for the exact fuel/series rather than inferred from the general international data label.

## 7. Update frequency and freshness

There are two separate update concepts:

### API data

EIA says API v2 directly accesses its public-facing databases and is updated constantly, not at regular intervals. Specific routes may update according to their underlying source publication schedules. For some weekly petroleum/natural gas storage reports, EIA says API data are available within two hours after publication.

### Bulk download service

- The bulk manifest is generally updated daily.
- The bulk download update runs twice daily at 5:00 a.m. and 3:00 p.m. Eastern Time.
- Updated bulk data should be available within approximately 30–45 minutes after the update begins.

The actual data frequency still depends on the underlying dataset. A twice-daily bulk manifest does not mean every energy statistic is refreshed twice daily.

## 8. Request limits, pagination and throttling

EIA does not publish its exact API firewall/throttling rules, because it says they depend on factors such as API-key usage, current demand against a data series and requests from the user's IP.

EIA's FAQ gives practical guidance:
- under ideal network conditions, sustained usage below approximately **9,000 requests per hour**;
- burst rate below **5 requests per second**;
- individual API routes may have lower limits.

If these tolerances are exceeded, the API key may be temporarily disabled for seconds to minutes. A severe case can last longer, but the FAQ says key bans do not normally last beyond an hour.

Separate response-size limits:
- JSON response: maximum **5,000 rows** per request;
- XML response: maximum **300 rows** per request;
- larger result sets require pagination using `offset` and `length`, or additional facets/date filters.
- the response includes the total number of matching rows, so the client can determine whether more pages remain.

The 5,000/300 limits are row caps, not API request quotas.

## 9. Pricing and licence/reuse

- EIA API is described as a free public service.
- Public bulk downloads are available without an API key.
- No paid tier or per-call fee was found in the official material reviewed.

EIA's copyright/reuse page states that U.S. government publications are in the public domain and that users may use/distribute EIA data, files, databases, reports, charts and other information products. It requests an acknowledgement such as a source statement with publication date.

Important exceptions:
- some photographs, illustrations, documents or other resources may be contributed or licensed by private organizations and may remain protected;
- the EIA logo is a trademark and may not be used without permission;
- API terms prohibit modifying or falsely representing EIA content while continuing to claim it as EIA content;
- EIA can impose limitations on access/calls and can temporarily or permanently block use in breach of the terms.

For SupplySentry2, the structured EIA data can generally be used under the public-domain policy, but preserve attribution and avoid treating third-party embedded material or the EIA logo as freely reusable.

## 10. Data quality and interpretation risks

Strengths:
- official U.S. statistical agency;
- large and well-documented API v2 dataset hierarchy;
- hourly, daily, weekly, monthly and annual data depending on series;
- detailed U.S. petroleum and energy data;
- crude imports with country-of-origin/port-of-entry dimensions;
- free API key and free no-key bulk download route;
- public-domain reuse for EIA-created data;
- machine-readable JSON, XML and bulk JSON-lines data.

Limitations:
- strong U.S. focus; the international data are estimated from diverse source inputs;
- different series can have different definitions, units, frequencies and publication lags;
- the same API route may combine more than one EIA publication/source;
- API v2 no longer has the old API v1 quota-free update query that returned all series in a category and each last-update timestamp;
- no mineral critical-material supply coverage equivalent to USGS MCS or UN Comtrade;
- energy-price movements are not direct evidence of a particular supply-chain disruption;
- crude import port data are not shipment/vessel-level data.

Preserve the dataset route, series/columns, units, frequency, facets, period, update/revision information and data source notes. Do not combine different energy products or units without documented normalization.

## 11. Complementarity within SupplySentry2

Potential combinations:
- EIA petroleum/energy flows + port/ship sources: compare U.S. crude import volumes by port and country with maritime activity/route events.
- EIA fuel prices + road/air/maritime transport feeds: add context for rising transport input costs.
- EIA energy supply/storage + news/disaster/geopolitical events: provide a market/system context for energy-related risk.
- EIA International Energy Statistics + UN Comtrade: compare selected energy commodity estimates with reported merchandise trade statistics, while retaining their different methodologies.

EIA does not replace:
- UN Comtrade/TRADESTAT for broader merchandise trade by HS product;
- USGS MCS for mineral production/reserves/import reliance;
- transport-specific feeds for current operational events;
- supplier-level information.

## 12. Practical testing status

**Completed:** reviewed the current official EIA Open Data/API pages; API v2 technical documentation and patch notes; registration requirements; API FAQ and throttle guidance; bulk-download facility and update timing; international energy statistics coverage/latest data notes; API terms of service; and public-domain copyright/reuse policy.

**Not completed:** no API key was requested; no authenticated API request was made; no actual API response or bulk ZIP was downloaded and parsed; no specific petroleum import route or country/port facet was validated; no route-specific data quality or revision analysis was performed.

A later Stage C test should:
1. register a free API key locally (do not paste it into chat or GitHub);
2. query a parent route to discover current petroleum/international routes;
3. test one small monthly crude-import query filtered by country of origin and port of entry;
4. record the actual units, frequency, period, row count, facets and metadata;
5. compare API output against the corresponding EIA published table;
6. request one small bulk manifest and confirm how the dataset's ZIP/JSON-lines snapshot maps to the API;
7. check the source series' publication lag and revision behaviour;
8. keep request rates comfortably below EIA's practical guidance.

## 13. Provisional assessment

**Provisional fit: useful optional energy-market/logistics context source; not a core multi-modal transport disruption source.**

Reasons to keep:
- free API and no-key bulk downloads;
- practical request throttling guidance and row pagination;
- detailed petroleum imports by origin/port of entry and movement method;
- daily/weekly/monthly/annual series;
- public-domain EIA data reuse;
- can connect energy import and fuel-price context to transport or port observations.

Reasons to constrain:
- largely U.S.-focused;
- international datasets are estimates, not survey-based official statistics;
- not a critical-mineral dataset;
- route-level schema and selected dataset usefulness need testing;
- no specific incident/closure/shipments or supplier-level data.

**Stage B disposition:** retain as a low-to-medium priority optional energy-context source if U.S. energy exposure or fuel-cost impacts become part of the project scope. It should not be a core source merely because it has a broad free API. The international and petroleum import routes are the most relevant candidates for a small Stage C probe.
