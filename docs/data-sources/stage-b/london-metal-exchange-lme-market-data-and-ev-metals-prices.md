# Stage B source assessment — London Metal Exchange (LME) Market Data and EV Metals

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; account/licence terms and any data download need separate validation.  
**Source role:** Industrial and battery-metal benchmark pricing, selected market statistics and exchange/warehouse context.

## 1. What LME provides

The London Metal Exchange (LME) publishes international reference prices and market data for metals traded on its exchange. Relevant non-ferrous benchmarks include aluminium, copper, nickel, zinc, lead, tin, cobalt, aluminium alloy and NASAAC. It also has ferrous and EV/minor-metal products.

Its data products include:
- Official Prices and settlement prices;
- Closing Prices;
- bid/offer and last-traded prices for selected products;
- monthly average prices;
- volumes/turnover, open interest and options information;
- warehouse stock movements and warrant information;
- reports on commitments of traders and off-warrant stocks;
- historical data reports and licensed XML/LMElive feeds.

The LME states that its non-ferrous prices are used as global reference prices. These are exchange and benchmark prices, not a complete record of physical transactions or a supplier's actual purchase price.

## 2. Battery and critical-material relevance

The EV metals area is relevant to battery materials, but coverage must be read contract by contract.

- **Cobalt:** LME lists a physically settled cobalt contract, code CO, quoted in US dollars per tonne. The LME describes it as a physically settled EV-sector contract. It also publishes monthly-average and stock-breakdown reports for cobalt.
- **Lithium hydroxide:** LME lists a cash-settled future, code LH, named **LME Lithium Hydroxide CIF (Fastmarkets MB)**. It is quoted in USD per metric tonne, with monthly prompts out to 15 months. Its final settlement is based on a specified Fastmarkets battery-grade lithium hydroxide spot-price assessment for China, Japan and South Korea.
- **Important distinction:** the lithium benchmark is a Fastmarkets assessment used by an LME cash-settled futures contract. Do not describe it as an LME-produced physical spot price or assume it is part of the same LME Official Price series as copper/nickel.
- **Nickel and copper:** standard LME non-ferrous benchmark metals and important industrial/battery supply-chain inputs.
- Other EV/minor-metal contracts include products such as molybdenum and other benchmarked materials; availability and benchmark provider vary by product.

The LME does not provide a directly equivalent global reference benchmark for every critical material. In particular, graphite and rare-earth magnets are not covered by the core Official Price list shown on its reports page. A product-specific Fastmarkets/Argus/other benchmark should not be attributed to LME unless the contract specification names that provider.

## 3. Official access points

- Market data reports and data: https://www.lme.com/market-data/reports-and-data
- Accessing market data: https://www.lme.com/market-data/accessing-market-data
- Historical data: https://www.lme.com/en/Market-data/Accessing-market-data/Historical-data
- Market Data FAQs: https://www.lme.com/about/FAQs/Market-Data-FAQs
- Subscriptions: https://www.lme.com/subscriptions
- EV metals: https://www.lme.com/Metals/EV
- LME cobalt: https://www.lme.com/en/metals/ev/lme-cobalt
- Lithium contract specification: https://www.lme.com/Metals/EV/About-Lithium/Contract-specification
- Market Data Services Agreement and data-licensing documents: https://datalicensing.lme.com/pages/documents
- 30 November 2026 market-data licensing framework announcement: https://www.lme.com/news/press-releases/2026/lme-introduces-new-standardised-market-data-licensing-framework
- 2026 fee schedule (effective 27 October 2026): https://www.lme.com/-/media/files/trading/access-the-market/fees-and-charges/lme-group-fees-and-charges-27-october-2026.pdf

## 4. Access methods and authentication

LME offers several distinct access channels:

### Public website reports and tables
- LME.com shows selected prices and market-data reports.
- Current-calendar-year market data is currently described as available on a next-day-delayed basis for non-ferrous, ferrous and EV metals.
- Selected intraday products are displayed with a 15-minute delay.
- Users may need to register/log in to access all reports and data.

### LMElive
- Subscription product for real-time or delayed market data.
- Direct platform access; not an unrestricted public REST endpoint.
- Four-week free trial is advertised, limited to one trial per year and automatically expiring.

### Next-day delayed XML feed
- Licensed XML feed for programmatic use.
- Contains daily reference prices, foreign-exchange rates and key reports including traded volumes and warehouse stock movements.
- Previous trading day's data is made available at 00:10 UK time.
- Annual subscription is required.

### Historical downloads
- Data published before the current calendar year is purchasable through the LME Portal.
- The portal sells report downloads and certain premium/extended data products.
- Standard/premium report files are downloadable formats rather than an open public API.

**API status:** no generic, unauthenticated public REST/JSON commodity-price API was found. Programmatic access is through the licensed XML feed, LMElive/vendor products or specified paid API products. The LME website table itself should not be scraped as a substitute for a data licence or feed.

## 5. Data formats and useful fields

Formats depend on the product:
- **HTML/web tables:** selected current-year price pages and market-data reports.
- **XML:** next-day delayed licensed feed.
- **PDF:** historical standard and premium reports.
- **Excel/XLSX:** selected monthly average, volume and stock reports; some historical downloads are offered in Excel after purchase.
- **LMElive/vendor feeds:** product-specific electronic market-data formats and connections.

Potential fields include:
- trade date and contract/metal code;
- contract month/prompt date (e.g. cash, 3-month, monthly prompts);
- bid, offer and last-traded price;
- Official Price and Official Settlement Price;
- opening/high/low/closing price for premium reports;
- daily/monthly average price;
- turnover/volume, open interest and options information;
- warehouse stock movements, on-warrant stocks and selected off-warrant stock data;
- currency and unit (commonly USD per metric tonne).

### Meaning of price fields matters

- LME Official Prices are derived from bid and offer prices in the relevant Ring session. The Official Settlement Price is the last cash offer for settlement/delivery two business days forward (T+2).
- Cash, 3-month and longer prompt prices refer to different delivery/settlement horizons. They must not be combined as though they were the same spot price.
- Closing Prices are a different product from Official Prices, and their licensing/access treatment is changing under the 2027 framework.
- Cobalt is a physically settled LME contract; lithium hydroxide LH is cash-settled against the named Fastmarkets assessment.

The exact XML element names, product-specific fields, data dictionary, and historical workbook schema must be taken from the licensed developer guide/sample before building a parser.

## 6. Geographic coverage and product scope

- LME benchmark prices are international market reference prices, not country-specific supplier quotations.
- Metal contract specifications define metal/product grade, delivery and settlement characteristics. These definitions differ by contract.
- The lithium hydroxide index used for LH is tied to a named battery-grade material specification and a CIF China/Japan/South Korea reference market; other Fastmarkets lithium assessments can have different locations, terms and units.
- LME warehouse stock reports reflect LME-approved warehouse network data, not all global metal inventories.
- Not every critical mineral/material has an LME contract or public benchmark.

The global price reference does not make the dataset a global physical inventory map. It does not identify all mines, refiners, producers, supplier contracts or end-user availability.

## 7. Update frequency and history

- Official reference prices and settlement prices are published on trading days according to the LME's daily publication schedule. Official/settlement prices are generally established during the Ring session around 12:20–13:25 London time.
- Selected closing prices and other market products have their own publication times.
- Monthly average prices, monthly volumes, monthly stock and monthly overview reports are also published.
- The next-day XML feed supplies the previous trading day's data at 00:10 UK time.
- Current-year web data is made available on a delayed basis; prior calendar-year data is purchased through the historical-data portal.
- Historical depth varies by product and report. Specific historical years and contract reports are purchased separately.

### Important upcoming access change

On **30 November 2026**, the LME announced a revised standardised market-data licensing framework to be implemented by **1 July 2027**:
- LME Closing Prices, derived from electronic trading, are to be available free on the LME website with a 15-minute delay.
- Selected electronic bid/offer quotes and trade data are to be available free with a 15-minute delay.
- LME Official Prices will no longer be openly accessible on a one-day-delayed basis; access will move to paid/licensed arrangements.
- The LME also announced new historical tick and raw packet-level data products in December 2026.

This is a future transition at the date of this report. Do not assume that the current-year next-day delayed Official Price display has already ended on 24 December 2026. The new framework is scheduled for 1 July 2027. Also, 15-minute delayed electronic Closing Prices are not automatically interchangeable with Official Prices.

## 8. Pricing and usage limits

### Current published 2026 fees (USD)

| Product | Published price | Notes |
|---|---:|---|
| Next-day delayed XML feed | **$2,740/year** | Current LME Group Fees schedule effective 27 October 2026. Annual subscription. |
| Historical standard reports | **$85/report** | Priced per LME contract, per year, per report type; first five reports in one purchase at $85 each, subsequent standard reports $55 each. |
| Historical premium reports | **$470/report** | Product-specific premium historical reports, subject to exact report availability. |
| Daily off-warrant stock report/API | **$1,200/year, pro-rated** | Specific off-warrant stocks product, not a general all-metal price API. |
| LMElive real-time | **$315/month or $3,780/year** | Published 2026 price schedule. |
| LMElive 30-minute delayed | **$210/month or $2,520/year** | Published 2026 price schedule. |

A discrepancy exists between the LME Market Data FAQ, which still states **$2,490/year** for the XML next-day feed, and the newer 2026 fee schedule (effective 27 October 2026), which lists **$2,740/year**. This report uses the newer fee schedule and records the FAQ discrepancy. Obtain a current quote before purchasing.

### Free access
- Current-year selected data are currently shown on the website on a next-day-delayed basis.
- Selected 15-minute delayed intraday data are currently visible for some product types.
- A four-week LMElive trial is advertised, one per year.
- Free webpage visibility is not the same as permission to automatically collect, store, redistribute or publish the data.
- The announced 15-minute free access for broader electronic data/Closing Prices is scheduled for 1 July 2027, not yet in effect on the research date.

### Request quotas
- No generic public REST API quota is published because no generic public REST API was identified.
- The XML feed is subscription/licence-controlled rather than governed by a public requests-per-minute quota.
- LMElive/vendor access is governed by account and market-data licensing.
- Historical download availability is governed by the product order/portal terms.
- A product-specific off-warrant stocks API is separately priced; its entitlement and any technical usage limits must be checked in its licence.

## 9. Licensing, retention and redistribution

LME market data is commercially licensed and should not be treated as open data.

The LME licensing portal has separate agreements for:
- distribution;
- LME usage;
- non-display use;
- derived data (several product categories);
- natural users/private investors;
- market data services and historical downloads.

This distinction matters for SupplySentry2:
- displaying prices on a website/dashboard is a display/distribution use;
- scheduled automated collection into PostgreSQL or machine/agent analysis can be a non-display use;
- calculated indexes/indicators may fall under derived-data terms;
- allowing other users to retrieve original or derived values can require additional distribution or usage rights.

The standard LME agreement gives a limited, non-exclusive, revocable, personal and non-transferable licence, subject to the service-specific terms. It reserves all rights not expressly licensed. Do not assume one personal subscription permits a public dashboard, classroom demo for unrestricted users, backend storage, or publication in a paper.

Before any use beyond viewing public delayed website information, obtain written confirmation from LME for:
1. academic/student project use;
2. storage and retention in the project's PostgreSQL database;
3. non-display/automated processing by agents;
4. showing derived values or original prices in a project dashboard;
5. using values/screenshots in a conference paper;
6. redistribution or sharing with evaluators/other users.

LME's public 2027 licensing announcement also confirms that the exchange is actively changing its market-data licensing framework. Re-check the applicable agreement before implementation.

## 10. Data quality and interpretation risks

Strengths:
- well-known international benchmark prices;
- daily market data for important industrial metals;
- cash/3-month/prompt structure useful for distinguishing spot and forward market conditions;
- volumes/open interest/warehouse information can add context beyond a single price;
- specific battery-metal contracts for cobalt and lithium hydroxide;
- historical data products and stable contract specifications.

Limitations:
- price movements do not prove physical shortage, shipment delay or supplier failure;
- price can move due to macroeconomic conditions, demand, inventories, currency, speculative positioning or policy, not just disruption;
- each contract has its own grade, delivery location, Incoterm, prompt and settlement basis;
- the lithium LH contract is settled using a Fastmarkets assessment, not a general LME lithium spot quote;
- not every critical mineral is covered;
- current-year free website display is delayed and not equivalent to a machine-readable API;
- XML/historical data costs are substantial for a student project;
- data-retention, non-display and redistribution rights can add licence cost/administrative complexity.

Preserve product/contract code, price type, date, prompt date, currency, unit, grade and delivery basis. Never combine LME Official Price, Closing Price, a third-party Fastmarkets assessment and a derived index without explicitly identifying their different definitions.

## 11. Complementarity within SupplySentry2

Potential combination:
- LME: benchmark price/market trend for selected industrial and battery metals;
- USGS MCS: production/reserve/import-reliance baseline and country concentration;
- UN Comtrade/TRADESTAT: bilateral and India-specific trade flows;
- WTO QR/ePing/DGFT: product-level policy restrictions and regulatory measures;
- news/geopolitical/disaster sources: possible event context;
- transport feeds: actual road/rail/air/maritime delays and closures.

Example: USGS indicates production concentration for a mineral, trade data shows destination-country dependence, a conflict or restriction is reported in a producing region, and an LME benchmark price later moves. These observations may complement each other, but price movement is not proof of a shortage or that a particular consignment was impacted.

## 12. Practical testing status

**Completed:** reviewed the current LME Reports and Data page, Official Prices/Closing Prices products, market-data subscription pages, historical data prices, XML feed FAQ, current 2026 fee schedule (27 October 2026), EV metals pages, cobalt contract information, lithium contract specification, and 30 November 2026 market-data licensing framework announcement.

**Not completed:** no LME account was created; no LMElive trial was started; no XML subscription was purchased; no licensed XML/Excel feed was downloaded or parsed; no market-data agreement was accepted; no non-display, storage or redistribution rights were confirmed. Public webpage values were not ingested into the project.

For a later Stage C test, only proceed after the user explicitly approves any account/subscription and rights check. A no-cost manual review of publicly displayed delayed data can be used to understand fields, but should not become automated collection without confirming terms. If the XML feed is too expensive, it should be excluded from the practical source shortlist rather than reverse-engineering the web page.

## 13. Provisional assessment

**Provisional fit: valuable specialist commodity-market benchmark, but a weak candidate for the minimum student-project source set because of licensing and cost.**

Reasons to keep as a reference:
- strong global price benchmarks for copper, nickel and cobalt;
- cobalt and lithium-related battery products;
- daily price/volume/stock market context;
- useful complement to USGS and trade data.

Reasons to avoid automatic selection:
- next-day XML subscription costs $2,740/year;
- historical data is separately priced;
- non-display and display/distribution rights require distinct licensing;
- the lithium contract uses a Fastmarkets benchmark and is not a generic LME spot price;
- the upcoming 1 July 2027 licensing changes will alter free/paid product access;
- prices are supporting context, not direct disruption signals.

**Stage B disposition:** retain as a commercial benchmark candidate for comparison, but do not plan to integrate it in the initial minimum source set unless the project specifically needs LME benchmark prices and receives suitable academic/non-display/display permissions. Free public sources such as USGS, UN Comtrade and the World Bank Pink Sheet are likely more practical for the first version.
