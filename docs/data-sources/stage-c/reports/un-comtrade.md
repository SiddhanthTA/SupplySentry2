# UN Comtrade — Stage C practical source feasibility report

**Research date:** 2026-12-25  
**Research branch:** \`phase-2/source-feasibility\`  
**Stage C state:** Test package prepared; no live API call made by the research assistant. Live automated retrieval is gated pending written permission or explicit provider clarification.

## 1. Source role and decision question

UN Comtrade is a national trade-statistics source. It reports merchandise trade by reporter, partner, period and product classification. It does not identify an individual business shipment, supplier, vessel, port call or current shortage.

**Intended role in SupplySentry:** historical/structural import-dependency context for selected battery and critical-mineral product groups. It is a benchmark, not a real-time disruption feed. India is the reporter because the project is India-focused; annual imports are the bounded initial direction. The returned partner values represent the reporting country's trade statistics, not independently verified mine origin or final supplier identity.

Stage C asks whether a narrow, reproducible public-preview sample exposes useful product/partner records with interpretable HS classifications, time periods, values and physical quantity units.

## 2. Official access route and material caveat

Official API documentation describes the public API under \`https://comtradeapi.un.org/public/v1\`. Its \`/preview/C/A/HS\` goods/annual/HS endpoint needs no subscription key and is limited to 500 records. The preview accepts one period and one commodity code per request. The release-list endpoint \`/getComtradeReleases\` exposes recent releases, including reporter code, dataset description and release date.

The separate subscription page documents free registered API limits (500 calls/day, one call/second and up to 100,000 records per request) and paid Premium options. **This probe does not use the registered/keyed API or Premium.** It uses only the no-key public preview route.

**Critical rights issue:** the current UN Comtrade licence agreement says the service is subject to its usage terms even when used without a subscription. Section 5 broadly prohibits copying, automated browsing/downloading, redistribution, publication or commercial exploitation without prior written UN permission, except as otherwise permitted by applicable law. The API documentation's statement that the public endpoint may be called from a program does not, by itself, resolve this broader licence wording.

Therefore:
- The probe performs **zero network requests by default** and supports \`--show-plan\`.
- Live mode requires both \`--run-live\` and \`--confirm-authorized-api-use\`.
- The flag is only a user attestation. It does not grant permission, constitute legal advice or replace written authorization.
- Do not run live mode unless the user has written authorization or explicit provider clarification that this exact automated API preview use is permitted.
- A no-key endpoint is not treated as unrestricted data-use permission. Storage, derived analysis, dashboard display and redistribution also require separate review.

## 3. Bounded test design

If authorized, the live probe makes at most **11 sequential GET requests**:
1. One call to \`/getComtradeReleases\` to identify the latest annual goods release labelled \`CA YYYY\` for India (reporter code 699). It does not guess the latest year if no matching release is present.
2. Ten calls to \`/preview/C/A/HS\`, one product code per request, for the selected annual period and India's imports (\`flowCode=M\`). \`partnerCode\` is omitted so the available partner breakdown can be inspected within the public preview limit.

Requests are separated by at least 1.1 seconds. There are no retries, pagination, authentication attempts, account creation, paid calls, Premium endpoints, bulk downloads or database changes. The probe stops immediately on HTTP 401, 403 or 429. Each response has a byte cap and fixed timeout. Raw API responses are not saved; only a compact local \`summary.json\` is written.

### Candidate product codes

These are **test candidates**, not an exhaustive or one-to-one map of battery materials. The response's \`classificationCode\` and \`cmdDesc\` are authoritative for interpreting each returned row.

| HS6 candidate | Test label | Why included | Known boundary |
|---|---|---|---|
| 283691 | Lithium carbonates | Processed lithium compound | Does not distinguish battery grade |
| 282520 | Lithium oxide and hydroxide | Processed lithium compound | Oxide and hydroxide grouped |
| 260400 | Nickel ores and concentrates | Upstream nickel | Does not cover refined nickel or intermediates |
| 260500 | Cobalt ores and concentrates | Upstream cobalt | Does not cover processed cobalt |
| 810520 | Cobalt mattes/intermediates, unwrought cobalt and powders | Processed/intermediate cobalt | Broad basket; verify returned HS edition/description |
| 250410 | Natural graphite in powder or flakes | Natural graphite | Does not distinguish battery grade |
| 380110 | Artificial graphite | Synthetic/processed graphite context | Not battery-anode-grade specific |
| 260300 | Copper ores and concentrates | Upstream copper | Not refined copper/copper foil |
| 284690 | Other rare-earth compounds | Rare-earth compound context | Broad code; not a dedicated rare-earth magnet code |
| 850760 | Lithium-ion accumulators | Downstream battery-product proxy | Not a mineral quantity; keep separate from upstream mineral measures |

HS classification versions change, and broad headings can combine products with different supply-chain roles. A returned label is not evidence that every item in that group is battery-grade material. Rare-earth magnets are not treated as a dedicated HS6 product here; do not relabel a generic permanent-magnet heading as rare-earth-specific.

## 4. Validation checks

For each product response the probe records:
- HTTP status, content type, response size and request duration;
- API declared count versus actual row count;
- reporter, period, flow, partner, classification, commodity code and description;
- distinct partner codes/names and observed classification versions;
- quantity-unit and alternate-quantity-unit labels exactly as returned;
- presence/missingness of \`primaryValue\`, \`qty\`, \`altQty\`, \`netWgt\`, \`grossWgt\`, \`cifvalue\`, \`fobvalue\`, and \`isQtyEstimated\`;
- invalid numeric values, negative measures and duplicate composite keys;
- whether the public preview returned 500 rows, in which case possible partner truncation is flagged.

Null values remain null and are never converted to zero. The probe does not harmonize units or currencies, calculate trade-dependency shares, or sum values across incomparable measures. The reporter-period currency, import valuation (for example CIF) and trade-system metadata must be confirmed before any cross-product or cross-country comparison. The release date is kept separate from the reference period.

The result is a bounded evidence sample. A response below 500 records does not independently prove complete partner coverage; a response at the cap is explicitly conditional. A no-data response is not interpreted as proof that the material is absent from India's supply chain.

## 5. Offline regression coverage and commands

The probe uses only the Python 3.12 standard library. No dependency installation is required.

From the repository root in Windows PowerShell, first run the offline suite:

\`\`\`powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\test_un_comtrade.py
\`\`\`

Then print the test plan (zero network requests):

\`\`\`powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\probe_un_comtrade.py --show-plan
\`\`\`

Only after written permission/provider clarification has been obtained, live mode may be considered:

\`\`\`powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\probe_un_comtrade.py --run-live --confirm-authorized-api-use
\`\`\`

The suite covers release selection/no guessed period, bounded query construction, preservation of missing values and units, duplicate detection, 500-row cap handling, request-identity validation, the authorization gate and the narrow scope labels for rare-earth/battery proxies. It does not call the network.

Outputs, if live mode is authorized and run, are saved locally under \`data/source-experiments/stage-c/un-comtrade/\`. The folder is covered by the Stage C ignore rule. Do not commit downloaded/raw records or local summaries.

## 6. Preliminary disposition and remaining questions

**Current Stage C disposition: DOCUMENTATION_VERIFIED; TEST PACKAGE PREPARED; LIVE TEST BLOCKED PENDING RIGHTS CLARIFICATION.** No endpoint test, response parsing from live data, partner coverage or actual latest India period has been claimed.

UN Comtrade remains a plausible historical benchmark if:
1. automated public-preview use is confirmed as permitted in writing;
2. selected codes are checked against the actual returned HS classification and product descriptions;
3. India partner rows and latest available periods are sufficient for the chosen materials;
4. reporter-period currency, import valuation, quantity units and publication notes are understood; and
5. storage, derived use and dashboard display terms are clarified.

It must not be used as proof of a live disruption or specific shipment exposure.

## 7. Official and supporting references

- [UN Comtrade API documentation](https://comtrade.un.org/en/api-docs)
- [UN Comtrade subscription and API limits](https://comtrade.un.org/en/subscriptions)
- [UN Comtrade licence agreement](https://comtrade.un.org/en/license-agreement)
- [UNCTAD technical note on selected critical-mineral trade classifications](https://unctad.org/system/files/official-document/ditcmisc2023d1_en_0.pdf)
- [IEA Global Critical Minerals Outlook 2024](https://iea.blob.core.windows.net/assets/ee01701d-1d5c-4ba8-9df6-abeeac9de99a/GlobalCriticalMineralsOutlook2024.pdf)
- [Stage B2 candidate report 40 — UN Comtrade](../../stage-b2/candidate-reports/40-un-comtrade-api.md)
