# Stage B source assessment — UN Comtrade international trade statistics and API

**Research date:** 2026-12-24  
**Project branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_VERIFIED; public preview endpoint not retrieved from this hosted runtime; local response and India-specific data-availability tests remain pending.  
**Source role:** Trade and commodity context — country/partner/product trade values and quantities, with mode-of-transport detail for selected reporting datasets.

## 1. What UN Comtrade provides

UN Comtrade is maintained by the United Nations Statistics Division (UNSD). It is a global repository of official International Merchandise Trade Statistics (IMTS) and trade-in-services statistics.

The platform provides annual and monthly data by:
- reporting country/territory;
- partner country/territory;
- goods commodity classification or services classification;
- imports, exports, re-imports, re-exports and other trade-flow categories;
- period;
- optionally, second partner/country of consignment;
- optionally, mode of transport and customs procedure for goods, when reported by the source country.

The official policy page describes coverage of approximately 200 countries and territories, representing more than 99% of world merchandise and services trade. This is a broad platform coverage claim, not a guarantee that every reporter submits every month, every commodity, every transport mode or every detailed field.

### What this means for SupplySentry2

It can help establish structural exposure, such as:
- which countries are major exporters/importers of a target commodity;
- which trade partners supply a country;
- reported import/export values and quantities by HS commodity code;
- whether a country reports any transport-mode breakdown for goods;
- how trade patterns have changed over several years.

It does **not** identify a shipment, supplier, buyer, vessel, truck, train, aircraft, port call or exact trade route. It should be treated as a background trade-dependency/context source, not a live transport-disruption feed.

## 2. Official documentation and endpoints

- UN Comtrade home: https://comtrade.un.org/en
- API documentation: https://comtrade.un.org/en/api-docs
- Subscriptions and plan limits: https://comtrade.un.org/en/subscriptions
- Data-use policy: https://uncomtrade.org/docs/policy-on-comtrade-data-use/
- Re-dissemination guidance: https://uncomtrade.org/docs/re-dissemination-of-data/
- Licence agreement: https://comtrade.un.org/en/license-agreement
- Data availability: https://comtrade.un.org/en/data-availability
- Reporter/partner codes: https://uncomtrade.org/docs/reporter-country-codes-and-their-custom-areas/
- Mode-of-transport explanation: https://uncomtrade.org/docs/mode-of-transport-and-trade-routes/
- Buyer/supplier-level data FAQ: https://uncomtrade.org/docs/does-un-comtrade-provide-buyer-supplier-level-data/
- Quantity-data interpretation: https://uncomtrade.org/docs/how-should-i-interpret-and-use-quantity-data-in-un-comtrade/
- Bulk trade data: https://comtrade.un.org/en/bulk-files
- Bulk API documentation: https://comtrade.un.org/en/bulk-api-docs

The current API host is `https://comtradeapi.un.org/public/v1`.

### Public preview example (no key)

`GET https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=36&period=2023&partnerCode=0&cmdCode=TOTAL&flowCode=X`

The example uses reporter 36 (USA) because it is the official documentation's example. India's reporter code is 699 in the official country-code reference.

### Main endpoint families

- Public preview: `/preview/{typeCode}/{freqCode}/{clCode}`
- Public tariff-line preview: `/previewTariffline/{typeCode}/{freqCode}/{clCode}`
- Data API: keyed endpoints for trade-data queries and metadata.
- Data availability API: checks whether a dataset exists, record count, checksum and first/last release timestamps.
- Release API: lists recent releases.
- Bulk API: obtains compressed full datasets, requiring Premium.
- Async API: queues large downloads and sends a download link, requiring Premium.

The API documentation distinguishes goods (`C`) and services (`S`); annual (`A`) and monthly (`M`) frequencies; goods classifications such as HS, SITC and BEC; and services classification EBOPS.

## 3. Access and authentication

There are two distinct access paths:

### A. Public preview API

- No account or API key required.
- Eight public endpoints are documented.
- Preview output is capped at **500 records**, even when the selected query would return more.
- Useful for a small sample or a one-off schema/access check, not for full collection.

### B. Keyed API

- A free UN Comtrade account provides an API subscription key for the keyed APIs.
- The official documentation recommends sending the key in the `Ocp-Apim-Subscription-Key` HTTP header. It can also be sent as a query parameter, but the header is safer because query parameters can be captured in URLs/logs.
- The key may need to be renewed from time to time on the Free plan; Premium keys are listed as permanent.
- The key provides access to API products available under the user's Free/Premium entitlement. A free key does not make Premium Bulk or Async products free.

No account was registered and no key was created during this research. No credentials should be committed or pasted into chat.

## 4. Data formats and fields

### Formats

- Public/keyed trade-data API responses: JSON.
- Website downloads: CSV, XLSX, JSON and TSV are listed for trade statistics exports.
- Bulk files: compressed `.txt.gz` files containing tab-separated text; the official example has 34 columns.
- No XML response format was identified in the current API documentation reviewed.

### Useful fields

The current example schemas include:
- `typeCode`, `freqCode`, `period`, `refYear`, `refMonth`;
- `reporterCode`, `reporterISO`, `reporterDesc`;
- `partnerCode`, `partnerISO`, `partnerDesc`;
- `partner2Code` and its description/ISO fields;
- `flowCode` (imports, exports, re-imports, re-exports and other flows);
- `classificationCode`, `classificationSearchCode`;
- `cmdCode`, `cmdDesc`, aggregation level, leaf flag;
- customs procedure code/description;
- mode-of-transport code/description (`motCode`, `motDesc`) and mode-of-supply code where applicable;
- quantity, quantity unit, alternative quantity/unit;
- net and gross weight;
- CIF value, FOB value and primary value;
- estimated-quantity flag.

Data availability endpoints additionally expose:
- total record count;
- dataset checksum;
- first release timestamp;
- last release/revision timestamp;
- whether extended partner, commodity, customs or mode-of-transport fields are available for that dataset.

Important: the presence of a field in the global schema does not mean a country/period reports it. Query the data-availability metadata for the reporter, period and classification before relying on transport-mode or second-partner fields.

## 5. Mode of transport — useful but easy to misinterpret

The API accepts a `motCode` filter for tariff-line queries, with documented code values. The platform's help page explains that the mode represents the transport used **when the goods cross the reporting country's border**.

It does not describe the complete journey from the original supplier to the final destination. For example, it may report the border-crossing mode even if goods originated in one country, were consigned from another, and passed through a third country.

Other caveats:
- not all countries provide mode-of-transport data;
- some records report only a broad category;
- categories such as SEA, WATER and INLAND WATERWAY must not be added together blindly;
- UN Comtrade records modes as reported and does not automatically aggregate hierarchical categories;
- when mode information is absent, it is not safe to infer a mode from the partner country or commodity.

This can provide a useful trade statistic split by maritime/road/air/rail for some reporters, but it cannot identify the precise route, port, airport, station, carrier or transshipment path.

## 6. Pricing and usage limits

The official current subscription comparison (checked 2026-12-24) lists:

| Plan | API calls/day | Rate | Data API records/call | Download per request | Bulk / Async |
|---|---:|---:|---:|---:|---|
| Free | 500 | 1 call/sec | Up to 100,000 | 100,000 | Not included |
| Premium Individual | 5,000 | 5 calls/sec | Up to 250,000 | 250,000 | Bulk included; Async up to 2.5 million |
| Premium Institutional | Unlimited/day | 5 calls/sec | Up to 250,000 | 250,000 | Bulk included; Async up to 2.5 million |

Other details:
- The no-key Public Preview API is capped at 500 rows.
- The Free account is available to one registered individual and has no annual fee.
- Premium is a paid subscription. The official plan page directs users to the UN Shop for current individual and institutional prices; no numeric price was exposed in the current plan comparison.
- Premium Institutional eligibility is through a subscribing institution's email domain. A university may already have a subscription, but this must be checked with the institution; do not assume it does.
- Premium Bulk files contain complete reporter-period datasets; Bulk is not available in Free.
- Premium Async/Deliver can process queries up to 2.5 million records in the background.
- Bulk file access is a different product from the standard API request allowance.

The Free plan may be sufficient for a small, targeted research context layer if queries are filtered by reporter, partner, product and period. We should not attempt to mirror every commodity/partner/month. The project does not need the full global trade database.

## 7. Geographic coverage and reporting completeness

- Platform coverage: approximately 200 reporters/territories and over 99% of world merchandise and services trade, according to the current UN Comtrade policy page.
- India is explicitly available as a reporter in the platform. Its Comtrade reporter code is 699.
- Partner country and second-partner/country-of-consignment dimensions are available, subject to country-level reporting.
- The data are compiled from national statistical/customs authorities and other official national sources.
- Reporter participation and data items differ. Some reporters provide annual data only; some provide monthly data; some provide only selected detailed fields such as transport mode or second partner.
- Gaps where a country has not reported are not filled in by the official bulk datasets.

The platform's headline coverage percentage should not be interpreted as a complete, uniform monthly panel for every reporter and HS code.

## 8. Timeliness, historical depth and revisions

- Frequency: annual and monthly datasets are available, but monthly availability varies by reporter and product.
- There is no single global publication calendar for a particular country's monthly data.
- UNSD requests annual and monthly merchandise/services submissions at set points in the year, but country submissions arrive at different times. Data are harmonised, validated and uploaded as received.
- Some countries publish monthly data within a month of the reference period; others submit quarterly or together with annual data. Some countries do not provide monthly breakdowns.
- Annual datasets may first appear as provisional and later be revised/finalised.
- The data availability API exposes first/last release timestamps and dataset checksum, allowing a collector to detect updated records.
- UN Comtrade follows a single-version policy for each dataset: later corrections replace the accessible current version rather than exposing a complete prior-version archive. If the project needs a historical record of what the system knew at a particular time, it must preserve its own dated snapshots.
- HS classifications are available across versions from HS 1992 through HS 2022; use the classification code/edition when comparing commodity history.

The separate historical International Merchandise Trade Statistics (IMTS) archive contains some historical data for 1900–1960, but that is a distinct dataset and should not be confused with uniform coverage of the current Comtrade API. Exact history depends on reporter, frequency and classification. Use the Data Availability API rather than assuming one universal start year.

## 9. Historical/statistical caveats and data quality

UN Comtrade is authoritative official trade statistics, but it is not shipment-level ground truth.

Important limitations:
- no buyer or supplier names/contact details;
- no individual shipment dates;
- no average prices per transaction;
- no origin/destination port fields;
- no cargo manifest, carrier, vessel, flight, train or truck identity;
- values are aggregated at reporter/partner/commodity/period granularity;
- imports and mirror exports may differ because of time of recording, valuation, country-of-origin/consignment treatment, re-exports, coverage and reporting practices;
- net/gross weight or quantity fields can be null or zero. The UN warns that zero and null often mean missing/unreported or estimated quantity and should not automatically be summed;
- quantity units vary between commodities; mixing kilograms, litres, number of pieces and other units leads to invalid aggregates;
- trade values and quantities can be revised when reporters submit new data;
- data availability and field completeness vary by reporting country.

For SupplySentry2, retain the reporter, partner, classification version, period, flow, quantity unit and publication timestamp alongside each value. Do not create false precision by treating an annual national value as a supplier shipment.

## 10. Licensing and re-dissemination

The formal UN Comtrade Licence Agreement is restrictive by default: it says copying, automated browsing/downloading, redistribution, publication and commercial exploitation require prior written permission unless otherwise permitted.

However, the current UN Comtrade Help Center's detailed **Policy on Comtrade Data Use** and **Re-dissemination** guidance provides practical permitted-use cases and exceptions. It distinguishes:
- internal research, analysis, processing, modelling and AI use;
- free visualisation/analytics applications;
- free data extraction/streaming applications with up to 100,000 original records;
- public display of limited data in a few tables/graphs;
- commercial re-dissemination and commercial APIs;
- genuinely substantially transformed analytical outputs.

Current help-center guidance says:
- internal research, modelling and AI use is allowed;
- free-of-charge visualization and analytics applications are exempt from a distribution licence fee;
- free extraction/streaming applications may offer up to 100,000 original records;
- changing format, rounding, renaming or sorting records does not count as substantial transformation;
- substantially different analytical outputs may be redistributed without a distribution licence fee;
- a free-of-charge dashboard may display transformed insights, but unchanged original records remain subject to re-dissemination rules;
- paid/commercial dashboards and applications have additional rules. A limited database with fewer than 100,000 original records may qualify for the small-data exemption, but commercial APIs/streaming are explicitly excluded from that exemption;
- redistribution of 100,000 or more original records to non-subscribers requires a License to Distribute; fee depends on volume and audience;
- attribution wording is "Source: UN Comtrade."

For the current student project:
- internal research and local storage for analysis are within the stated internal-use category;
- a free visualization/analytics demo using genuinely transformed indicators appears to fit the published exemption;
- do not expose a raw-data extraction API or republish large original Comtrade tables without checking the exact terms;
- do not assume converting a raw table to JSON/CSV/Parquet or hiding/relabeling columns makes it transformed;
- if the project later becomes monetized, offers raw downloads, streams original records or publishes 100,000+ records, obtain a distribution licence or written confirmation.

Because the licence agreement and the detailed help-center policy must be read together, record the specific use case (free student dashboard, derived concentration/risk measures, no raw bulk redistribution) and contact comtrade@un.org / subscriptions@un.org if there is any doubt before public launch.

## 11. Complementarity with SupplySentry2 sources

Potential unique contribution:
- commodity/country/partner exposure baseline;
- identify concentration of imports from a small set of supplier countries;
- identify which material categories may be most exposed to disruptions in a trading partner;
- historical trend and seasonal context;
- where the reporting country supplies it, mode-of-transport split of trade crossing a border.

How it complements operational sources:
- **PortWatch / AIS:** operational maritime activity and port-level changes can be interpreted alongside national commodity trade exposure.
- **Road/rail/air incident feeds:** transport disruption feeds can be prioritised using trade dependence on the affected country/commodity, but Comtrade cannot identify the individual route affected.
- **UN/LOCODE and port/airport references:** these locate facilities; Comtrade describes country-level commodity trade, not facility-level logistics.
- **News and official supplier announcements:** those may identify a specific factory/producer or event; Comtrade provides broader baseline context.

It should not be selected to replace supplier monitoring or transport event feeds. It is a contextual layer and may be optional if the project only needs event detection rather than country/commodity exposure analysis.

## 12. Endpoint testing status

**Completed in this research pass:**
- reviewed current official API documentation and all three subscription tiers;
- identified public no-key preview, keyed Data API, Bulk API and Async API differences;
- reviewed JSON schema fields and tariff-line mode-of-transport support;
- reviewed subscription request/day, rate and records/call limits;
- reviewed current reporter-code reference and confirmed India reporter code 699;
- reviewed official mode-of-transport explanation and buyer/supplier-level data FAQ;
- reviewed quantity-data caveats;
- reviewed data availability/revision policy;
- reviewed UN Comtrade Licence Agreement and current practical re-dissemination rules.

**Not completed:**
- no API response was successfully retrieved from the hosted environment;
- a direct Python requests call to the public preview endpoint failed at DNS resolution for comtradeapi.un.org in this runtime; this is an environment access limitation, not evidence the API is down;
- no India-specific preview payload was parsed;
- no actual India's latest monthly data release, completeness, mode-of-transport availability or HS product mapping was checked;
- no API account/key or Premium subscription was created;
- no local record counts, field null rates or data-quality checks were performed.

### Suggested PowerShell test for Stage C

This one-record-style preview query uses the public no-key endpoint. India reporter code is 699; use one annual period and World as partner to keep the query small.

    $uri = "https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=699&period=2023&partnerCode=0&cmdCode=TOTAL&flowCode=M"

    try {
        $r = Invoke-RestMethod -Uri $uri -Method Get -TimeoutSec 30
        "Elapsed: $($r.elapsedTime)"
        "Count: $($r.count)"
        $r.data | Select-Object typeCode, freqCode, period,
            reporterCode, reporterDesc, partnerCode, partnerDesc,
            flowCode, classificationCode, cmdCode, cmdDesc,
            netWgt, qty, qtyUnitAbbr, cifvalue, fobvalue, primaryValue |
            Format-List
    } catch {
        "UN Comtrade request failed: $($_.Exception.Message)"
    }

If this works, a second Stage C test should call the public data-availability endpoint for India and monthly HS datasets, then query a specific HS code only after we map the target material to the correct HS edition. Do not hardcode HS codes for lithium, nickel, cobalt, graphite, copper or rare-earth products without checking the official classification and concordance tables.

## 13. Provisional assessment

**Provisional fit: useful commodity/trade exposure context; not an operational disruption source; free tier is practical for small targeted queries; not approved for integration until India data and intended use are tested.**

Reasons to retain:
- broad global coverage and official country/partner/commodity statistics;
- annual/monthly data and long historical series where reporters provide them;
- API with a no-key public preview and free registered tier;
- useful commodity values, weights/quantities, partner data and optional mode-of-transport split;
- free tier limits (500 API calls/day, 1 per second, 100k records per keyed Data API call) can be sufficient for a tightly scoped country/material baseline;
- published rules permit internal research and free analytical/visualization apps under stated limits.

Reasons to limit its role:
- no supplier/buyer/company, shipment, port or route identity;
- no guaranteed latest monthly data for every country;
- transport-mode detail is optional and refers only to border crossing;
- units, missing values, reporting differences and revisions require careful treatment;
- Premium prices are paid but not listed on the public plan comparison;
- raw re-dissemination and commercial extraction have licence conditions.

**Stage B disposition:** retain as a medium/high-value contextual candidate if the project will quantify material/country exposure. It is not necessary for live transport event detection itself. Stage C should first verify India's data availability, a few target material HS classifications, and whether mode-of-transport fields exist for those datasets. Prefer the free plan and small targeted queries unless a demonstrated need justifies Premium.
