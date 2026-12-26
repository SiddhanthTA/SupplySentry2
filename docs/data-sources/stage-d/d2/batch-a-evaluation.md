# D2-A — Maritime Individual Source Evaluations

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Pilot geography:** Chennai Port and Kamarajar Port, Tamil Nadu, India. These are separate facilities and must remain separate in data matching.  
**Evaluation basis:** Stage C evidence, D1 reconciliation, D2-A offline analyzer v1.2.4, run `20261226T143815Z`.  
**Decision boundary:** Individual D2 outcomes only. D3 evaluates combinations and D4 selects the final portfolio. No source is approved for production integration by this document.

## 1. Batch conclusion at a glance

| Source | Signal | Provisional D2 outcome | Main unresolved gate |
|---|---|---|---|
| Open-Meteo Marine | Forecast marine conditions: waves, swell and ocean currents | **Conditional candidate** | Confirm the permitted use for the intended project/deployment; forecast accuracy is not validated |
| IMF PortWatch | Daily AIS-derived estimated port activity and trade-flow indicators | **Conditional candidate** | Written clarification/permission for systematic extraction, storage and derived/public use |
| IPA vessel-position reports | Dated port-level berth and anchorage counts | **Supporting candidate, conditional on reuse rights** | Automated retrieval, retention and republication terms are not established |
| Ministry of Ports monthly cargo | Monthly port-specific cargo throughput and all-major-port commodity totals | **Supporting candidate, conditional on reuse rights** | Automated collection, retention and derivative/public-use permission |
| IMD Marine Products | Official marine warnings and bulletins | **Conditional candidate, access-blocked** | Explicit confirmation for current v1 API access, test volume and use |

These outcomes are not a ranking and do not force a fixed source count. A source may be useful while remaining conditional. The portfolio decision belongs to D3/D4.

## 2. Evidence provenance and analyzer integrity

The accepted local run is:

- Analyzer version: `1.2.4`
- Run ID: `20261226T143815Z`
- Stage C input groups found: 4/4
- Missing inputs: 0
- Analyzer errors: 0
- New network requests: 0
- Database connections: 0
- Raw provider data copied into D2 output: no

The user ran the offline test suite successfully: **10 tests passed**. The analyzer consumed existing Stage C summaries and Open-Meteo hourly sample CSVs. The IMF port-identity fallback was corrected and verified in this run.

The D2 run is evidence processing, not a new provider test. Its successful execution proves that the local evidence could be read and summarized; it does not independently prove provider correctness, legal permission or operational reliability.

## 3. Open-Meteo Marine

### Intended signal and project value

The Marine API supplies forecast marine conditions around the pilot ports. The tested variables were:

- Wave height (m), direction (degrees) and period (s).
- Swell-wave height (m), direction (degrees) and period (s).
- Ocean-current velocity (km/h under the tested default unit) and direction (degrees).

This is a useful environmental context signal for maritime disruption analysis. It can support an agent that flags potentially adverse sea conditions around a port or along a maritime corridor. It must not be used alone to assert that a port is closed, a vessel cannot berth, or a shipment is delayed.

### Evidence observed

Two existing Stage C retrieval batches were compared: December 24 and December 26, 2026. Each had previously returned HTTP 200 for both pilot locations and immediate repeated requests. The D2 analyzer compared the second retrieval from each run, matching location and exact valid timestamp and retaining only common timestamps that were future at both retrievals.

- 16 port-variable comparisons were produced: 8 variables × 2 locations.
- Each comparison had 25 common future timestamps.
- No missing or non-numeric paired values were reported in those comparisons.
- The values changed between retrieval dates for most variables. The change counts varied by variable and port; current-velocity values changed less often than wave/swell values in the prior comparison.
- Repeated requests within each individual Stage C run had previously returned unchanged values for the 72-hour common horizon.

The requested and returned grid coordinates are not exact port-gate or berth measurements. Prior Stage C checks recorded approximate grid offsets of 8.876 km for Chennai and 4.590 km for Kamarajar. Preserve the returned grid coordinates and offsets with the data.

### Interpretation and limitations

1. These are forecasts, not measured sea-state observations.
2. A changed forecast between retrievals is not evidence that the earlier forecast was wrong, nor does it establish forecast accuracy. No matched observed marine dataset was tested.
3. The API response's processing-time field is not a model initialization timestamp.
4. Coastal model accuracy is limited; the source is not a navigation or safety authority for vessel operations.
5. Direction semantics differ: wave/swell direction describes the direction waves come FROM, while ocean-current direction describes the direction the current flows TOWARDS. Do not normalize these as if they meant the same thing.
6. The documentation has an inconsistency in the published forecast horizon: the overview, parameter reference and OpenAPI schema have not all stated the same maximum. The tested 72-hour horizon is within all stated limits, so this did not affect this experiment.
7. The marine grid is relatively coarse for port-level inference. Treat values as nearby model-grid context, not measurements inside a berth or terminal.

### Access, quota and terms

The official free API terms publish call limits (including daily, hourly, minute and monthly limits) and CC BY 4.0 attribution requirements. The free API is restricted to non-commercial use. The terms describe public research at public institutions and educational content as examples of non-commercial use, while commercial products and certain undisclosed research contexts are examples of commercial use. Do not assume that a future commercial deployment, a commercial sponsor, or a commercialized project is covered by the free tier. Confirm the intended use and applicable terms before integration.

Official references:
- https://open-meteo.com/en/docs/marine-weather-api
- https://open-meteo.com/en/terms

### D2 evaluation

**Outcome: Conditional candidate.**

The source has a clearly useful, complementary maritime-environment signal, successful bounded access and structured hourly fields. It is one of the stronger technical candidates in this batch. Its forecast nature, grid offsets, coastal limitations, lack of accuracy validation and non-commercial-use restriction prevent unconditional selection.

**Potential role:** Forecast context for marine-weather risk, with forecast issue/retrieval time, valid time, units, grid coordinates, model/source attribution and uncertainty retained.

**Do not claim:** observed conditions, port closure, vessel safety, actual disruption or predictive accuracy based solely on this API.

**D3 question:** Does this signal add meaningful maritime risk context alongside operational port snapshots and port activity estimates, or is its value sufficiently distinct to justify the access/terms constraint?

## 4. IMF PortWatch

### Intended signal and project value

PortWatch provides daily port activity indicators, including port calls and import/export estimates with cargo-type groupings. It can supply historical and recent context for port activity and help identify unusual changes in estimated activity.

### Evidence observed

The Stage C probe completed nine bounded requests. The accepted D2-A run correctly identifies the two pilot records:

| Port | PortWatch ID | Country | Reported daily records | Oldest date | Latest sampled date |
|---|---|---|---:|---|---|
| Chennai (Madras) | `port235` | India | 2,909 | 2019-01-01 | 2026-12-18 |
| Kamarajar Port | `port534` | India | 2,909 | 2019-01-01 | 2026-12-18 |

For each port, five latest sample rows covered December 14–18, 2026. The sample had no date gaps or duplicate dates. The latest sampled date was seven days old at the Stage C retrieval time.

The sampled metric fields include port calls and import/export quantities, broken down into container, dry bulk, general cargo, RoRo and tanker categories. In both five-row samples, the analyzer found all 21 numeric metric fields present and numeric, with no negative values. Some categories legitimately contained zero values. Zero must remain distinct from missing data.

The corrected analyzer extracts the port identity from actual sample-row fields when the higher-level candidate object does not carry identity. The resulting identity is now explicit in the D2 summary. LOCODE and coordinates remain null in this evidence and must not be fabricated or inferred from the port name.

### Interpretation and limitations

1. PortWatch metrics are aggregate AIS-derived/modelled estimates, not confirmed cargo declarations, customs data, manifests, vessel-level tracks or real-time port status.
2. The 2,909 figure is the reported daily-record count for each selected series; the D2 field-quality inspection sampled five latest rows. Do not describe the five-row quality check as validation of every historical row.
3. The latest sampled date being seven days old shows that this retrieval was not real-time. Publication/update cadence and revisions should be treated as part of the signal.
4. A zero estimate is a numeric value, not proof of no real-world activity. Preserve the provider's metric and uncertainty semantics.
5. Missing LOCODE and coordinates limit automatic location matching. Port IDs are the primary identity for this dataset.
6. Do not map an Ennore-only candidate to Kamarajar Port automatically. Preserve exact provider port identity.
7. Port calls and trade estimates do not reveal individual shipment routes, specific cargo owners, vessel schedules or confirmed disruptions.

### Access, quota and terms

The existing Stage C probe used a small number of ArcGIS FeatureServer requests. Local script caps and ArcGIS per-response record limits are not provider-wide rate quotas. The reviewed IMF copyright terms distinguish non-systematic downloads from systematic downloads/substantial reuse and indicate written permission may be required for systematic extraction. The specific PortWatch layers, third-party AIS-derived content, recurring automation, persistent storage, derived/public display and redistribution permissions have not been conclusively cleared.

Official references:
- https://portwatch.imf.org/
- https://www.imf.org/en/About/copyright-and-terms

### D2 evaluation

**Outcome: Conditional candidate.**

PortWatch offers unusually useful historical breadth and a daily port-activity signal for both pilot ports. It complements static port references and monthly cargo statistics. However, the values are estimates, the tested freshness was about a week behind, sample-level validation is limited, location metadata is incomplete and systematic-use permission remains unresolved.

**Potential role:** Historical/recent port-activity context and anomaly baselining, provided the data-use gate is cleared and the system labels values as estimates.

**Do not claim:** confirmed throughput, actual vessel position, live status, shipment-level cargo or customs-verified trade.

**D3 question:** Does its daily estimated activity add enough temporal detail beyond IPA snapshots and Ministry monthly totals to justify a separate source, subject to permission?

## 5. Indian Ports Association vessel-position reports

### Intended signal and project value

IPA publishes dated reports with aggregate vessel counts by port, including vessels at berth and at anchorage. This is a direct operational snapshot signal and is particularly relevant to the two pilot ports.

### Evidence observed

The Stage C index parser found 120 HTML table rows, 65 dated PDF links and 64 distinct as-on dates. Five latest reports were selected and parsed. The five PDFs were each one page, and the six requests (index plus five PDFs) returned HTTP 200.

The five report dates and pilot-port values were:

| As-on date | Listing date | Lag (days) | Chennai berth | Chennai anchorage | Kamarajar berth | Kamarajar anchorage |
|---|---|---:|---:|---:|---:|---:|
| 2026-12-24 | 2026-12-24 | 0 | 8 | 4 | 6 | 1 |
| 2026-12-23 | 2026-12-24 | 1 | 10 | 4 | 5 | 1 |
| 2026-12-22 | 2026-12-24 | 2 | 9 | 5 | 4 | 3 |
| 2026-12-21 | 2026-12-22 | 1 | 12 | 2 | 5 | 2 |
| 2026-12-18 | 2026-12-22 | 4 | 13 | 3 | 6 | 3 |

All five reports parsed the expected 13 port rows, with no missing expected port labels and no duplicate labels. Published all-port berth and anchorage totals reconciled with the sum of parsed port rows in all five reports. Chennai and Kamarajar were separately identified in each report.

The extraction selected the layout-based parser. The alternate plain-text extraction also found 13 rows and passed the header check in the reviewed reports, providing a useful cross-check. Remarks contain contextual text about waiting reasons and vessel categories, but these remarks should be preserved as source text rather than converted into stronger claims without a defined parser and validation.

### Interpretation and limitations

1. These are point-in-time aggregate counts, not vessel-level AIS tracks or continuous monitoring.
2. The report's “as on” date is the reference date for the count; the listing/publication date is a separate timestamp. Both must be stored.
3. The five-report sample has a gap between December 18 and December 21. Do not interpolate missing daily counts or assume a daily report was published every day.
4. Counts do not establish vessel identity, cargo, exact waiting duration, dwell time, shipment status or cause of delay.
5. Anchorage count is not automatically equivalent to congestion severity. It needs port-specific context and corroborating signals.
6. Report remarks can be useful context but may be free text and should not be treated as a validated structured event feed.
7. The reports cover the wider major-port set, which is useful for comparative context, but the D2 pilot assessment focuses on Chennai and Kamarajar.

### Access, quota and terms

The index and PDFs are publicly reachable, and the bounded probe succeeded. A published API quota was not identified. Public availability of a PDF does not by itself establish permission for automated recurring retrieval, local retention, derived analysis, public display or redistribution. These rights remain open and should be clarified before building a recurring collector.

Official index:
- https://ipa.org.in/reports-statistics

### D2 evaluation

**Outcome: Supporting candidate, conditional on reuse rights.**

IPA supplies a strong, understandable, port-specific operational snapshot with good extraction and arithmetic reconciliation in the tested sample. Its signal is valuable even if only daily/periodic snapshots are available. It is not a substitute for vessel tracking or a complete congestion model.

**Potential role:** Dated berth/anchorage context, retaining as-on date, listing date, port, count type, remarks and report provenance.

**Do not claim:** real-time vessel positions, confirmed delay durations, individual vessel identity or causal explanations.

**D3 question:** Is IPA sufficiently complementary to PortWatch's daily estimated activity to justify retaining both, or can one source provide enough operational context for the prototype?

## 6. Ministry of Ports monthly cargo statistics

### Intended signal and project value

The Ministry's Major Ports monthly cargo publication provides historical port-specific cargo throughput and broader commodity context. It can help establish monthly baselines and contextualize changes in port activity.

### Evidence observed

The Stage C probe retrieved the official index and two monthly PDFs (three HTTP 200 requests). The D2-A analyzer processed two report periods. The reviewed November 2026 report had:

- A 10-page PDF.
- 42 port-detail rows.
- 21 commodity rows, plus the total row.
- A passing quality gate.
- Separate Chennai and Kamarajar entries.
- 24/24 port-table reconciliation checks passed.
- Commodity rows reconciled to the published aggregate totals in all four tested time bases.

For November 2026:

| Port | Current-month cargo | Comparable month prior year | Current-month change | Current YTD cargo |
|---|---:|---:|---:|---:|
| Chennai | 5,193,672 tonnes | 4,072,370 tonnes | +27.53% | 38,459,527 tonnes |
| Kamarajar | 4,128,541 tonnes | 4,014,494 tonnes | +2.84% | 34,819,265 tonnes |

The report separates Overseas, Coastal and Total categories. The hierarchy also matters: SMP Kolkata is an aggregate of KDS and HDC and must not be counted again alongside its components.

The commodity table includes broad categories such as POL, coal, iron ore, fertilizer, food grains, edible oil, other ores, cement, iron and steel, project cargo and container tonnes/TEUs. It has no port dimension. The analyzer explicitly preserves this scope. No explicit critical-material terms were identified in the tested commodity labels.

### Interpretation and limitations

1. Monthly totals are historical throughput context, not current congestion or a live disruption signal.
2. Port-level cargo totals are useful for Chennai and Kamarajar, but the all-major-port commodity table cannot be allocated to either port.
3. The broad “Other Ores” category does not identify lithium, nickel, cobalt, graphite, copper or rare-earth shipments individually.
4. A month-on-month or year-on-year change is descriptive; it does not establish the cause of the change.
5. The source does not expose shipment-level manifests, individual cargo movements or real-time vessel status.
6. The PDF extraction is layout-sensitive. The November report passed the quality gate and the tested totals reconciled, but the parser should retain source period, page, table and extraction provenance.
7. Do not sum an aggregate port authority row with its component port rows. This is particularly important for SMP Kolkata, KDS and HDC.

### Access, quota and terms

The source is a public PDF publication index rather than a documented public JSON API. The bounded index/PDF probe succeeded. A published request quota was not identified. Public PDF access does not by itself establish permission for systematic automated collection, retention, derived analysis, public display or redistribution. Keep those permissions open pending applicable terms or clarification.

Official index:
- https://shipmin.gov.in/node/2017

### D2 evaluation

**Outcome: Supporting candidate, conditional on reuse rights.**

The source has useful, reconciled monthly port-level totals for both pilot ports and offers an official historical baseline. It is less suitable for operational risk detection because of monthly cadence and the absence of port-specific commodity detail. Its value is complementary rather than primary.

**Potential role:** Monthly historical throughput baseline and broad port activity context, retaining month, category, unit, port hierarchy and report provenance.

**Do not claim:** live activity, port-specific critical-mineral volumes, individual shipment exposure or a causal risk signal from monthly changes alone.

**D3 question:** Does this monthly baseline add enough context beyond PortWatch and IPA to justify its lower cadence, or can it remain a supporting/reference dataset?

## 7. IMD Marine Products

### Intended signal and project value

IMD's marine products include official port warnings, sea-area bulletins and coastal bulletins. They could provide high-value authoritative warning context that is not equivalent to a numerical wave forecast.

The documented current v1 routes are:
- Port warning: `/api/v1/portwarning`
- Sea-area bulletin: `/api/v1/seabulletin`
- Coastal bulletin: `/api/v1/coastalbulletin`

Potential fields include port identity, issue date, warning text, observation date, validity, wind, weather, visibility, sea condition, update time and port signal. Field availability differs by product.

### Evidence observed

The local offline test suite passed 26 tests. However, the Stage C live probe ran in plan mode and returned `BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED`. It made zero live requests. The D2-A analyzer correctly retained this as documentation-only and made zero requests.

Therefore, no live response shape, live field completeness, current endpoint availability, actual quota or retrieval repeatability has been established in this project.

### Interpretation and limitations

1. A warning or bulletin is not proof that a port is closed or a shipment is delayed.
2. Issue date, observation date, valid-from time, validity period and update time are separate concepts and must not be collapsed.
3. Timezone semantics must be confirmed rather than guessed.
4. Port and sea-area identifiers need mapping validation before matching to Chennai and Kamarajar.
5. The offline parser tests prove local test coverage, not provider connectivity or API entitlement.
6. Do not fall back to old legacy endpoints or attempt guessed credentials.

### Access and terms

The current v1 API requires explicit provider confirmation for the planned request volume, temporary response inspection and local derived summary. Confirm account/token/IP requirements, per-route access, quota, cadence, timestamp semantics and permitted automation/storage/display/redistribution before any live request.

Official references:
- https://api.imd.gov.in/public/
- https://api.imd.gov.in/public/api_reference.html

### D2 evaluation

**Outcome: Conditional candidate, access-blocked.**

The signal is highly relevant and potentially complementary to Open-Meteo: IMD provides official warning/bulletin context, while Open-Meteo provides model forecasts. However, there is no live evidence in this project yet, and the authorization gate must not be bypassed.

**Potential role:** Official warning and bulletin context, only after explicit authorization and validation of fields, timestamps and port mapping.

**Do not claim:** successful live API integration, measured current warning coverage or verified port closure.

**D3 question:** If authorized, does IMD add distinct official warning information beyond the forecast signal from Open-Meteo? Until then, keep it conditional and do not count it as a proven live source.

## 8. Cross-source observations for D3

The five sources cover different layers of maritime context:

| Signal layer | Source | Time character | Main gap |
|---|---|---|---|
| Marine environment | Open-Meteo Marine | Hourly forecast | No observed accuracy validation; coarse grid |
| Port activity | IMF PortWatch | Daily estimated historical/recent series | Estimate semantics; freshness and systematic-use rights |
| Port operations | IPA | Dated snapshots | Gaps, non-continuous reporting and reuse rights |
| Cargo throughput | Ministry of Ports | Monthly historical statistics | Low cadence; no port-specific commodity split |
| Official marine warnings | IMD | Bulletin/warning validity periods | Live authorization and access not established |

Do not combine these signals into one undifferentiated “risk score” without preserving their different meanings. For example:
- A marine forecast is not an observed incident.
- A high anchorage count is not automatically a delay cause.
- A change in estimated port activity is not a confirmed cargo disruption.
- Monthly cargo growth is not a real-time congestion signal.
- A marine warning is not a confirmed port closure.

### Potential augmentation

Synthetic data may be useful for testing missing cases and agent workflow behavior, such as:
- a warning with a future validity window;
- a high wave forecast without an official warning;
- an anchorage count that rises while port calls fall;
- a missing report day;
- a port-identity mismatch;
- stale monthly cargo context.

All synthetic records must be clearly marked as synthetic and kept separate from real provider evidence. Synthetic scenarios can test parsing, reasoning and workflow behavior; they cannot validate real-world predictive accuracy.

## 9. Open decisions and follow-up evidence

| Issue | Required action | Decision impact |
|---|---|---|
| Open-Meteo free-tier use | Confirm project and deployment use remain within applicable non-commercial terms or obtain an appropriate plan | Could change whether it remains viable |
| IMF PortWatch systematic use | Obtain written clarification for recurring extraction, persistence and derived/public use | Could change whether it can be a core operational source |
| IPA reuse rights | Establish permission/terms for automated retrieval, retention and display | Could change whether recurring use is viable |
| Ministry PDF reuse rights | Establish permission/terms for automated collection and derivative/public use | Could change whether it can be retained in the operational pipeline |
| IMD v1 authorization | Obtain provider confirmation before any live test | Required before source can be evaluated as a live feed |
| Forecast accuracy | Obtain suitable observed marine data if accuracy validation becomes a project requirement | Needed before making accuracy claims, not needed merely to test forecast-context workflows |
| PortWatch location metadata | Preserve provider IDs; resolve missing LOCODE/coordinates through a separately validated reference mapping | Needed before spatial joins |
| Report freshness | Define acceptable age for each signal and retain source timestamps | Needed before runtime alerting |

No additional live request is authorized by this evaluation. Reuse existing evidence unless a specific unresolved question would materially change a D2/D3/D4 decision.

## 10. Batch A conclusion

D2-A now has an accepted offline evidence run and source-specific individual evaluations. Open-Meteo, IMF PortWatch, IPA and Ministry evidence are technically usable for research purposes within their documented semantics. IMD remains documentation-only and authorization-blocked.

This batch does **not** approve any source for production integration and does **not** select the final maritime portfolio. The next stage is D2-B (Road). D3 must later test complementarity and redundancy across sources; D4 must select the smallest viable portfolio that covers Maritime, Road and Air. All access and reuse conditions remain part of the final decision register.
