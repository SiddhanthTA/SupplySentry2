# D2-D — Cross-mode and Supporting Individual Source Evaluations

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Pilot geography:** Chennai–Ennore–Kamarajar, Tamil Nadu, India. Chennai Port and Kamarajar Port remain separate facilities.  
**Batch:** D2-D — Cross-mode/supporting  
**Stage C evidence:** GDACS `20261224T125127Z`; USGS MCS 2026 `20261225T122542Z`; UN/LOCODE `20261225T064619Z`  
**D2-D offline analyzer:** `1.0.0`, user run `20261227T140535Z`  
**Status:** **INDIVIDUAL EVALUATION COMPLETE; outcomes provisional until D3/D4**

## 1. Executive conclusion

D2-D evaluated three sources that provide distinct information classes. None is a substitute for the others.

| Source | Provisional D2 outcome | Appropriate role | Main constraint |
|---|---|---|---|
| GDACS | **Conditional candidate** | Global multi-hazard event discovery and contextual alerting | The saved two-page sample is incomplete and geographically remote from the pilot; alerts need authoritative validation |
| USGS Mineral Commodity Summaries 2026 | **Supporting candidate** | Annual mineral production/reserves and benchmark context for six target material groups | Not a live disruption feed and does not establish Indian import dependency or supplier relationships |
| UN/LOCODE | **Conditional supporting candidate** | Standard trade/transport location identifiers for cross-source reference matching | Dataset-specific reuse terms need clarification; several pilot rows are not terminal-grade or fully verified trade-location matches |

These are individual evaluations, not a ranking or final portfolio decision. GDACS has a valid discovery role but no pilot-relevant event was demonstrated in the bounded saved sample. USGS provides useful structural mineral context but not operational disruption intelligence. UN/LOCODE provides a valuable standardised identifier layer, but its area-level semantics, candidate-row status and reuse terms prevent treating it as a production-ready terminal geocoder.

No source is approved for production integration by this document. D3 evaluates combinations and gaps; D4 selects the final portfolio.

## 2. Evidence provenance and execution record

### 2.1 User-run validation

The user ran the committed package in Python **3.12.10**:

- `test_analyze_d2d_cross_mode.py`: **13 tests passed**.
- `analyze_d2d_cross_mode.py --show-plan`: all three expected Stage C input directories resolved; zero network requests and zero database connections declared.
- Offline analyzer run: `20261227T140535Z`.
- All three source input groups were read and reconciled; no live provider requests or database connections were made.
- Analyzer reported no modification to Stage C evidence, database, production files or Git-tracked data.

### 2.2 Output files reviewed

The user supplied and the review inspected all five generated artifacts:

1. `summary.json`
2. `source_evidence.csv`
3. `gdacs_event_distribution.csv`
4. `usgs_material_coverage.csv`
5. `unlocode_pilot_candidates.csv`

The summary records these Stage C run IDs and verifies the source-specific hashes/row reconciliations described below. The analyzer's successful execution proves that the supplied local snapshots were processed consistently; it does not prove provider completeness, long-term availability, operational accuracy or legal permission beyond the cited source terms.

## 3. GDACS evaluation

### 3.1 Intended signal and project value

GDACS is a multi-hazard event discovery and alerting source. Its custom-search API returns geospatial event records for hazards such as earthquakes, tropical cyclones and floods. This can help a monitoring workflow discover candidate events that may warrant a later asset, port, corridor or supplier-location check.

GDACS is not a direct observation of port operations, road/rail/air availability, cargo throughput or shipment status. A hazard alert does not prove that a SupplySentry asset or shipment is affected.

### 3.2 Stage C sample reconciled in D2-D

The offline D2-D analyzer reconciled the saved event CSV against the Stage C audit summary:

| Check | Result |
|---|---:|
| Audited event records | 200 |
| Unique event IDs | 200 |
| Valid point-coordinate rows | 200 |
| Events matching the coarse pilot bounding box | 0 |
| Events within 250 km by recorded nearest-port point/vertex screen | 0 |
| Pages in saved sample | 2 |
| Records on each page | 100 |
| Pages reaching configured page size | 2 |
| Full query completeness proven | **No** |

Event distribution:

| Event type | Records |
|---|---:|
| Earthquake (EQ) | 182 |
| Flood (FL) | 15 |
| Tropical cyclone (TC) | 3 |
| **Total** | **200** |

Alert distribution:

| Alert level | Records |
|---|---:|
| Green | 199 |
| Orange | 1 |
| **Total** | **200** |

Both saved pages reached the documented 100-record maximum. The two-page sample is therefore a bounded sample, not evidence that the full search result was exhausted. The query may contain further pages or other matching events.

All 200 records use Point geometry and passed the analyzer's basic coordinate-validity check. All supplied `fromdate`, `todate` and `datemodified` timestamps were classified as timezone-naive. The analyzer does not infer UTC or assign a timezone.

The nearest-port comparison is a coarse point/vertex proximity screen. It is not a hazard footprint, flood extent, cyclone wind field, earthquake impact radius or transport-network exposure model. The result means only that none of these 200 saved event points passed the tested pilot proximity screen. It does **not** mean that the pilot region has no disaster risk.

### 3.3 API access, attribution and terms

The official GDACS API quick-start says GDACS data are free and available through its APIs. It requests acknowledgement using the source name **“Global Disaster Awareness and Coordination System, GDACS”** and links to the GDACS disclaimer. The same guide documents the custom-search route and explains that the API returns no more than 100 records at once, with `pagenumber` used to retrieve subsequent blocks.

The linked disclaimer states that earthquake, tsunami and tropical-cyclone notifications can be generated automatically without prior human review; outputs may contain uncertainty or errors; alerts and impact estimates require validation; GDACS does not replace official national/local authority alerts; and completeness and timeliness are not guaranteed. Preserve attribution and validation context wherever the source is used.

The conservative analyzer rights label `CONDITIONAL_MANUAL_REVIEW_REQUIRED` should not be read as evidence that API access is paid or prohibited. The quick-start explicitly describes free API access. It is a reminder not to infer an unrestricted data licence or operational guarantee from a successful API response.

### 3.4 D2 disposition

**Outcome: Conditional candidate for multi-hazard discovery/context.**

The source has a clear discovery function and documented free API access with attribution requested. However, the tested sample is geographically remote from the pilot, both pages hit the result cap, timestamps are timezone-naive, and automated alerts require authoritative corroboration. The source should not be promoted to a core operational disruption feed on this evidence.

A future targeted experiment is justified only if D3 identifies a concrete geographic/event coverage question. It should use a selective spatial/time query or a controlled pagination plan, preserve the API's 100-record cap, and compare event footprints against actual port/asset geometries. Do not repeat the broad Stage C sample merely to create another run.

## 4. USGS Mineral Commodity Summaries 2026 evaluation

### 4.1 Intended signal and project value

The USGS MCS 2026 data release contains U.S. salient statistics and world production statistics for more than 90 nonfuel mineral commodities. Its annual country/commodity statistics can provide structural context for supply-chain exposure, production concentration and material availability.

The D2-D analysis focused on six project target groups:

- Lithium
- Nickel
- Cobalt
- Natural graphite
- Copper
- Rare earths

This source can help establish an annual baseline for where production and reserves are reported. It cannot independently identify current mine outages, port disruptions, shipment delays, Indian import volumes, the project's actual supplier relationships or the material content of a particular shipment.

### 4.2 File integrity and parser evidence

The analyzer verified the existing Stage C file `MCS2026_Commodities_Data.csv`:

| Check | Result |
|---|---:|
| File size | 3,189,010 bytes |
| SHA-256 | Match |
| Encoding reused | cp1252 |
| Rows reparsed | 8,886 |
| Columns | 12 |
| Selected target-material rows | 817 |
| Duplicate candidate target-row keys | 0 |
| Parser version | 1.0.1 |

The actual SHA-256 matched the Stage C manifest exactly. The analyzer imported the reviewed Stage C parser v1.0.1 and refused an unreviewed parser version. No redownload was performed.

### 4.3 Six-material coverage

| Material | Selected rows | World production/reserves rows | Distinct country labels in world section | 2025 rows | 2025 rows with estimate marker in notes |
|---|---:|---:|---:|---:|---:|
| Lithium | 74 | 36 | 10 | 31 | 15 |
| Nickel | 127 | 33 | 9 | 39 | 27 |
| Cobalt | 102 | 42 | 12 | 39 | 25 |
| Natural graphite | 105 | 60 | 19 | 48 | 26 |
| Copper | 194 | 95 | 17 | 73 | 51 |
| Rare earths | 215 | 54 | 16 | 65 | 43 |
| **Total** | **817** | **320** | — | **295** | **187** |

The country counts are distinct country labels within each material's world production/reserves section. They are not a count of verified suppliers to India or a guarantee that every producing country is represented in the same way across all materials.

The dataset preserves multiple statistical sections, years, units and value types. For example, the six groups contain U.S. salient statistics, import-source rows and world production/reserves rows. Units vary by material and statistic, including metric tons, thousand metric tons, percentages and price units. These measures must not be combined without respecting the published definition and unit.

The 2025 row counts include estimate markers in some, but not all, notes. Preserve the published note/footnote and estimate semantics for each value. Values such as `W`, `NA`, dashes, blanks and qualified text are not numeric zero. Do not silently coerce them to zero or treat unlike measures as comparable.

The rare-earth world production/reserves tables are group-level in this data representation. They do not establish country-level mine production for every individual magnet rare-earth element such as neodymium, praseodymium, dysprosium or terbium.

### 4.4 Optional XML request

The Stage C run's optional XML metadata request returned HTTP 502 and was not retried. This does not invalidate the already downloaded and hash-verified CSV, which was successfully parsed. The XML request is not required for the D2-D evaluation.

### 4.5 Rights, provenance and lifecycle

The official USGS data-release landing page marks the MCS 2026 data release **CC0 1.0 Universal**. The data-release DOI is **10.5066/P1WKQ63T**. Retain the USGS citation and DOI in project provenance. The companion MCS report is a separate publication; its own notice says the report is public domain but permission must be secured from individual copyright owners for third-party material reproduced within it. Do not automatically apply the CSV data-release rights statement to third-party content in the PDF.

USGS has published a ScienceBase modernization plan. Its current FAQ says the legacy ScienceBase API will remain operational during the transition, but is planned for retirement in June 2027; the replacement data-release system has a new API and data model. The MCS data release should therefore be referenced by its persistent DOI/official landing page, not by treating the legacy ScienceBase item URL as a permanent integration contract. This is an endpoint-lifecycle consideration, not a defect in the local CSV snapshot.

### 4.6 D2 disposition

**Outcome: Supporting candidate for annual mineral baseline/context.**

This is the strongest rights/access position among the three D2-D sources: the data release is public and explicitly CC0 1.0, the saved CSV hash matched, and the reviewed parser successfully reprocessed 817 target-material rows across the six selected groups. Its limitation is semantic rather than technical: it is an annual statistical baseline, not live supply-chain disruption intelligence or India-specific import dependency data.

A future risk workflow would need a separate, reliable trade-flow, supplier-dependency or operational event source before using these annual statistics to infer India's exposure to a specific supplier or disruption.

## 5. UN/LOCODE evaluation

### 5.1 Intended signal and project value

UN/LOCODE is a five-character location coding system intended to identify places related to international trade and transport. It can reduce ambiguity when joining differently named places across shipping, customs, transport and supply-chain records. Its functions describe transport modes/facilities associated with the coded location.

It is a location reference, not a live operational feed and not a terminal/berth/gate geocoder. Recommendation 16 explicitly distinguishes a location code from child codes that can identify facilities providing services within a location. Do not treat a city/area UN/LOCODE as an individual terminal identifier.

### 5.2 Archive integrity and India coverage

The analyzer verified the existing Stage C pre-release archive:

| Check | Result |
|---|---:|
| Archive | `unlocode-latest.zip` |
| Size | 13,257,712 bytes |
| SHA-256 | Match |
| ZIP CRC integrity | Passed |
| Code-list CSV members | 3 |
| Global location rows | 116,476 |
| Global duplicate country/location keys | 139 |
| India location rows | 1,341 |
| Distinct India country/location keys | 1,339 |
| India rows with a coordinate string | 918 |
| Coordinates successfully parsed | 911 |
| Coordinate parse failures | 7 |
| India rows without a coordinate string | 423 |
| Parseable coordinate share of India rows | 67.93% |

The 139 global duplicate keys and the two-row difference between India rows and unique India keys demonstrate why entries must be interpreted with their Change and Date attributes rather than blindly deduplicated. The seven coordinate parse failures remain unresolved; the 423 rows without coordinate strings must not be assigned guessed coordinates.

The archive is a rolling pre-release. The publications page identified the tested snapshot as updated November 5, 2026, while the official production edition displayed was 2025-1 (January 2025). The saved archive hash and Stage C retrieval date identify the actual version evaluated. Do not call the rolling `latest` URL a version-pinned endpoint or assume the archive remains identical.

### 5.3 Candidate-name matching and focused pilot extract

The Stage C India name-matching step recorded **44 candidate-name match rows**, representing **43 distinct code values** because `INNSA` appeared twice. This is a broad candidate-name search result, not 44 confirmed ports, terminals or usable pilot locations.

The focused D2-D extract contains **8 rows** for seven named code values; the eighth row is the second `INNSA` entry. The reviewed rows are:

| Code | Published name | Function | Status | Change | Coordinates | Evaluation |
|---|---|---|---|---|---|---|
| `INMAA` | Chennai (ex Madras) | Maritime, rail, road, air, postal | AA | blank | Present | Useful Chennai area/trade-location crosswalk. Function 1 means a maritime port exists within the location; it does not mean this code denotes Chennai Port alone. |
| `INENR` | Ennore | Maritime | AA | blank | Missing | Relevant separate Ennore location candidate. No coordinate in this snapshot; do not equate it automatically with a Kamarajar terminal polygon or gate. |
| `INKAT` | Kattupalli | Maritime, rail, road | RL | blank | Present | Location existence/name is recognised, but current Recommendation 16 defines RL as not confirming relevance to international trade. Do not treat as a fully validated trade location. |
| `INKTP` | Kattupalli Port | Maritime, rail, road | RL | blank | Present | Same RL trade-relevance limitation. Keep distinct from INKAT; do not use as a Kamarajar identifier. |
| `INNSA` | Jawaharlal Nehru (Nhava Sheva) | Maritime | AA | # | Missing | The # marks a location-name change. A second row with the same code is present. Preserve both rows/change dates until reconciled against an official production release; do not collapse by code alone. |
| `INNSA` | Nhava Sheva (Jawaharlal Nehru) | Maritime | AA | blank | Missing | Second same-code row. Do not assume this row is the canonical current name without checking edition and maintenance history. |
| `INHAL` | Haldia | Maritime | AA | blank | Missing | Area-level maritime location candidate; no coordinate in this snapshot. |
| `INKOC` | Kochi | Road, postal | AS | X | Present | X marks the entry for removal in the next issue. The row's function flags do not include maritime. Do not use it as a current maritime port reference. |

Important interpretation details:

- Function code `1` means a maritime port exists within the boundaries of the coded location; it does not mean the code denotes only the port.
- `AA` is a legacy status meaning approved by a competent national government agency. `AS` is approved by a national standardisation body.
- Under current Recommendation 16, `RL` means the location name/existence was recognised against a gazetteer or other reference, but its relevance to international trade is **not confirmed**. Both Kattupalli rows carry RL in the tested snapshot.
- Change `#` denotes a location-name change. Change `X` means the entry is marked for removal in the next issue; it is not a live operational closure indicator.
- The one-minute degree/minute coordinate format is suitable as a broad location reference, not terminal/gate positioning. Recommendation 16 also allows locations to represent an administrative or economic area.
- Chennai and Kamarajar Ports must remain separate. `INMAA` is a Chennai location reference; `INENR` is a separate Ennore location row. The presence of `INENR` does not prove that its geometry precisely represents Kamarajar Port.
- Kattupalli (`INKAT`, `INKTP`) is a separate nearby location and must not be substituted for Kamarajar.
- The Kochi row is especially instructive: a name match alone would be misleading because its tested function flags are road/postal only and its Change field is X.

### 5.4 Access and reuse conditions

The official Publications page distinguishes the official production release from the rolling pre-release and provides downloadable CSV/archive formats. The official site footer states that UN/CEFACT standards are free to use under CC BY 4.0. However, the site's general Terms page grants permission to download/copy Materials for personal, non-commercial use and restricts resale, redistribution and derivative works unless a more specific permission applies.

The relationship between the general site terms, the CC BY 4.0 statement for UN/CEFACT standards and the specific raw UN/LOCODE dataset/archive was not conclusively resolved by the Stage C evidence or the official pages reviewed. Treat raw archive retention, automated refresh, derived matching, public display and redistribution as **permission-clarification gates**. Do not assume that a footer statement alone settles the terms for every file and use case.

### 5.5 D2 disposition

**Outcome: Conditional supporting candidate for standardised location reference and cross-source matching.**

The archive is technically accessible and integrity-verifiable, and the standard is explicitly designed for trade/transport location identification. However, its coordinates and semantics are area-level; India coordinate coverage is incomplete; the focused pilot extract contains missing coordinates, RL statuses, duplicate/change rows and a deletion-marked Kochi entry; and dataset-specific reuse terms remain unresolved.

If retained for later design, use it as an alias/code reference only. Link codes to separately verified port, airport, terminal and gate geometries. Preserve status, change, date, function and edition/hash. Do not use it as the sole authority for port identity or asset coordinates until the specific rows and reuse conditions are resolved.

## 6. Cross-source D2-D observations (not D3/D4)

The three sources serve distinct roles:

- **GDACS:** “What candidate hazard events should we investigate?”
- **USGS MCS:** “What annual mineral production/reserves context exists for selected material groups?”
- **UN/LOCODE:** “What standard trade/transport location code may help match this place across datasets?”

They do not substitute for one another. D2-D does not determine whether the three should all be included in the final portfolio.

The batch exposes three different evidence gaps for later stages:

1. GDACS needs asset-level spatial matching and authoritative hazard/operational corroboration before inferring disruption.
2. USGS MCS needs India-specific trade-flow and supplier-dependency evidence before inferring material import exposure.
3. UN/LOCODE needs a reliable terminal/asset reference layer and clarified data-use terms before it can safely support automated location matching.

These are handoff observations, not a combined-source recommendation.

## 7. Remaining gates and whether more D2-D tests are required

The planned D2-D technical reconciliation is complete. The following are limitations or later-stage gates, not reasons to repeat the completed offline run:

1. **GDACS:** The 200-event two-page sample is not exhaustive and showed no pilot-proximate records. A targeted follow-up is warranted only if D3 needs a specific geographic/event coverage answer.
2. **USGS:** The local CSV is hash-verified and parsed. The optional XML HTTP 502 is non-blocking. The future connector should use the DOI/data-release landing page and account for the ScienceBase migration.
3. **UN/LOCODE:** The ZIP is hash/CRC verified. No fresh rolling pre-release download is needed for D2-D. Permission clarification and authoritative pilot-location crosswalk remain unresolved.
4. No further generic API call, archive download or parser rerun is justified merely to create additional evidence.

## 8. Final D2-D batch decision

D2-D is **complete as an individual source-evaluation batch**.

- GDACS: **Conditional candidate** for multi-hazard discovery/context.
- USGS MCS 2026: **Supporting candidate** for annual mineral baseline/context.
- UN/LOCODE: **Conditional supporting candidate** for standardised location reference, subject to reuse-term clarification and row-level validation.
- Regression tests: **13 passed** in the user's Python 3.12.10 environment.
- Offline evidence reconciliation: **complete**, run `20261227T140535Z`.
- Provider requests during D2-D: **0**.
- Database connections during D2-D: **0**.
- Local run outputs: retained outside Git; original Stage C evidence unchanged.
- Production integration approval: **not granted**.
- Stage C: **not formally closed**.
- D3 source-combination/complementarity/gap analysis: **not started**.
- D4 final source portfolio selection: **not started**.

D2 as a whole is now complete across batches A–D. The project can proceed to D3. Stage C remains formally open as a separate research-stage boundary, with unresolved source permissions/evidence synchronization carried forward rather than silently closed.

## 9. Evidence artifacts and official references

### User-run local evidence (not committed)

- Analyzer run: `20261227T140535Z`
- `summary.json`
- `source_evidence.csv`
- `gdacs_event_distribution.csv`
- `usgs_material_coverage.csv`
- `unlocode_pilot_candidates.csv`
- Regression tests: 13 passed.

### Official references

**GDACS**
1. API quick-start: https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf
2. API Swagger: https://www.gdacs.org/gdacsapi/swagger/index.html
3. Terms/disclaimer linked by the quick-start (March 2025): https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf

**USGS**
4. MCS 2026 publication: https://pubs.usgs.gov/publication/mcs2026
5. MCS 2026 data release and CC0 statement: https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release
6. Data-release DOI: https://doi.org/10.5066/P1WKQ63T
7. ScienceBase modernization FAQs: https://www.usgs.gov/sciencebase-instructions-and-documentation/sciencebase-modernization-faqs

**UN/LOCODE**
8. Publications and production/pre-release distinction: https://unlocode.unece.org/publications/
9. Recommendation 16, including function/status/change semantics and child codes: https://unlocode.unece.org/recommendation16/
10. Download data attributes: https://unlocode.unece.org/docs/data-attributes/
11. General site terms: https://unlocode.unece.org/terms/
12. UN/CEFACT standard footer/license statement: https://unlocode.unece.org/
