# Stage C — Practical Source Feasibility Experiment Plan

**Date updated:** 2026-12-26  
**Research branch:** `phase-2/source-feasibility`  
**Status:** Approved to proceed. Existing Stage C gates remain source-specific. TomTom is deselected after HTTP 401 in two clients and the user's decision not to pursue evaluation/commercial access. The road-traffic alternatives documentation scan is complete; Reclaim.city is the first candidate for bounded validation, with GCC/OSM geometry and Chennai trajectory data evaluated separately. Reclaim.city probe v1.0.0 was user-run 2026-12-26 (8/8 HTTP 200); retrieval is technically successful, but coverage/data-quality remains conditional. The v1.0.1 test assertion fix is already on this branch; rerun the 36 offline tests only and do not repeat live retrieval. Mappls World and ArcGIS Traffic Map Service documentation screens and bounded offline test packages are prepared; no live calls have been made. ArcGIS live testing is explicitly permission-gated.
**Portfolio:** 14 validation items + 1 conditional comparator

## 1. Objective

Stage C turns the documentation findings from Stage B into measured, reproducible evidence. For each candidate, test whether a small and bounded sample can be accessed, parsed, interpreted correctly, matched to the relevant geography and time, and used under acceptable terms.

Stage C does not select the final integration set. Stage D compares sources and redundancy; Stage E selects the smallest useful portfolio. Production connectors and application implementation remain out of scope.

## 2. Scope and controlling assumptions

- Mandatory transport modes: maritime, road and air. Rail is not mandatory.
- Working pilot: Chennai–Ennore–Kamarajar. Fallback: Mumbai–JNPA / Navi Mumbai.
- Chennai Port and Kamarajar Port are separate locations. The first marine probe tests them separately.
- The four-agent architecture in MASTER PROJECT INSTRUCTIONS remains the project direction, but agents are not implemented in this research stage.
- The portfolio contains 14 validation items and one conditional USGS earthquake comparator.
- Google News RSS remains on hold for rights clarification. UKMTO remains access-gated. Do not add either to the automated test list without a specific new permission/access basis.
- No paid subscriptions, account creation, billing activation, API-key sharing in chat, access-control bypass or production database changes.

## 3. Common experiment protocol

For every source, record:

1. Experiment identifier and test date/time in UTC.
2. Provider documentation and exact endpoint/download URL.
3. Requested geography, date window, query parameters and other inputs.
4. Authentication/account requirements and whether access was granted.
5. HTTP/download status, content type, response size and request duration where available.
6. Actual records returned and their format.
7. Fields, identifiers, coordinates, units and timestamps actually present.
8. Missingness, invalid values, duplicates, inconsistent arrays/identifiers and parsing failures.
9. Publication/observation/forecast-valid time separately from retrieval time.
10. Repeatability and update behaviour, tested with a small number of controlled re-requests.
11. Licence, terms, attribution, automated access, storage, derived-use, display and redistribution conditions.
12. Unique supply-chain contribution, overlap with other sources, limitations and a reasoned disposition.

Preserve raw source metadata and a small raw response sample where terms allow. Record a cryptographic file hash for retained samples where practical. Do not retain or publish material that the provider's terms prohibit.

### Standard outcomes

- **PASS:** a bounded sample can be retrieved, parsed and mapped to the expected data meaning and geography; required fields are usable; no material access or rights blocker is found for the intended academic use.
- **CONDITIONAL:** useful evidence exists, but an access, rights, coverage, missingness, freshness or data-quality question remains.
- **FAIL:** the documented access route is unavailable or the returned content cannot support the stated role after a reasonable bounded test.
- **NOT TESTED / BLOCKED:** a test was not attempted because it requires approval, a key, an unresolved rights decision, or an unavailable sample.

A source does not pass simply because it returns HTTP 200. A technical pass does not imply `APPROVED_FOR_INTEGRATION`.

## 4. Portfolio experiment register

### Group A — Operational and context sources

| Source | Objective and bounded test | Required evidence / initial success criteria | Dependencies and blockers |
|---|---|---|---|
| **1. IMF PortWatch** | Use the current `PortWatch_ports_database` point layer and `Daily_Ports_Data` table. Make one narrow India reference query for Chennai/Madras/Kamarajar/Ennore name candidates (maximum 25), then for at most three candidate Port IDs request a row count, the oldest row and up to five latest daily rows. Do not automatically treat an Ennore-only name as Kamarajar. | Record both service schemas/edit timestamps; candidate `portid`, name, country/ISO3, LOCODE and coordinates; distinct Chennai/Kamarajar identity evidence; daily row counts/date span/latest observation dates; date ordering/gaps/duplicates; null versus zero and numeric quality for port-call and estimated-volume fields. Use only a small sample, not a historical series export. | Public ArcGIS services; no API key. IMF terms prohibit bulk automated downloads without explicit permission. This probe is capped at 12 sequential GETs and does not bulk-download. Confirm permissions before systematic collection, persistent product storage, public display, redistribution or commercial use. AIS-derived aggregates are not manifests, vessel tracks or proof of closure. See [IMF PortWatch Stage C report](reports/imf-portwatch.md). |
| **2. Open-Meteo Marine** | Reproduce a 72-hour sample at Chennai Port and Kamarajar Port separately, using the sea-grid selection. Make two immediate requests per location for a bounded consistency check; schedule a separate later-day run to assess forecast refresh on overlapping valid timestamps. | HTTP success; valid JSON; expected hourly arrays and units; parseable, ordered and unique timestamps; non-null coverage for all selected wave/current fields; requested-versus-returned grid offset measured; same-grid-cell reuse flagged; repeat values compared; model/update metadata recorded only when actually exposed. | No key for qualifying free use. Free API is non-commercial and rate-limited; CC BY 4.0 attribution applies. The current official Marine API page is internally inconsistent: overview text says up to 16 days, while the `forecast_days` parameter definition lists 0–8 days. The effective maximum remains unresolved; this experiment requests only three days, within both statements. Current/tide grids are approximately 0.08 degrees (~8 km) and are not suitable for coastal navigation. |
| **3. IMD Marine Products** | Current v1 reference documents Port Warning, Sea Area Bulletin and Coastal Bulletin. The probe and 26 offline tests are prepared. After explicit provider confirmation of the v1 access path and permission for a bounded academic test, make one GET to each endpoint (maximum three sequential requests). | Validate JSON root/records, documented fields, missing and blank values, duplicate port/bulletin IDs, issue/observation/valid-from/update timestamp parseability and timezone awareness, current pilot text candidates, and Chennai/Kamarajar separation. Keep warning/bulletin semantics distinct from confirmed disruption. | Live requests remain blocked until IMD confirms access eligibility/authentication and permission for temporary response inspection plus local derived analysis. 2023 IP-whitelisting instructions apply to legacy PHP routes only and are not generalized to v1. No retries, pagination, redirects, guessed port IDs or raw response retention. See `reports/imd-marine-products.md`. |
| **4. Road traffic alternatives (TomTom deselected)** | Reclaim.city's bounded live sample is complete (8/8 HTTP 200; 263 MTC bus-speed road IDs, 250 Chennai and 13 Kamarajar; Chennai cap reached). Rerun only its 36-test offline suite after the v1.0.1 assertion correction. Mappls World has a five-request documentation-led probe for coverage, measured/estimated flow and incidents, with separate Chennai and Kamarajar boxes. ArcGIS Traffic Map Service has a three-request metadata/identify design for AP layers 42/43/48/63, but live requests remain blocked pending written Esri permission, result-processing rights and billing review. | Reclaim.city remains bus proxy context, not truck speed; coverage/port-road relevance conditional. Mappls must distinguish measured-live from stale/modelled/scheduled/unavailable; no answer will be stored because flow/incidents have no Cache-Control. ArcGIS reports only per-layer counts/field-name diagnostics; no raw geometry or attributes stored. | Reclaim.city police-alert rights are separate from bus-speed CC BY 4.0. Mappls terms restrict cache/retention and use in other map/search/routing products; clarify the intended SupplySentry analytics/dashboard rights. ArcGIS agreement restricts benchmark testing and limits Resultant Output to visualization/extraction exceptions; obtain written permission before any live identify call. | Tests and plans are offline first. Mappls live mode only after transient-test terms confirmation and key availability. ArcGIS live mode only after documented written approvals and billing review. No integration approval. See `reports/reclaim-city-traffic.md`, `reports/mappls-traffic.md`, `reports/arcgis-traffic-service.md` and `reports/road-traffic-alternatives.md`. |
| **5. AviationWeather.gov** | Retrieve a bounded recent METAR and TAF sample for Chennai airport VOMM. Consider a single comparison airport only if needed after VOMM is understood. | Confirm response format, station identifier, observation/issue/validity times, weather fields, missingness and whether VOMM returns real records. Preserve METAR observations separately from TAF forecasts. | Public machine-to-machine API; use a custom User-Agent and small request volume. This is weather data, not flight status, cancellation or NOTAM confirmation. |
| **6. GDACS** | Retrieve a small recent event sample for documented hazard types; inspect one or two returned records and their geometry. Then test whether any returned event intersects or is near the chosen pilot area using its actual coordinates. | Confirm event ID, event type, alert level, event/episode dates, update time, geometry and feed semantics. A usable event record must retain its uncertainty and source attribution. | Public API documentation exists. Keep within stated terms/disclaimer. An alert is not proof of local damage, transport closure or company exposure. |
| **7. IPA vessel-position reports** | Retrieve the official Reports & Statistics index once; select the latest five distinct `as on` dates with direct PDF links; download each PDF once (maximum six sequential GETs including the index). Extract the one-page text layer with pinned `pypdf` using layout and plain modes; do not use OCR or archive scraping. | Record index/listing date separately from report `as on` date; PDF status, signature, size, SHA-256, metadata and page count; table headers; all expected port labels and duplicates; Chennai/Kamarajar rows separately; berth/anchorage counts and verbatim remarks; missing/ambiguous values; TOTAL-row reconciliation; date gaps and publication lags. Compare both pilot ports across the same report dates. | Public index and direct PDFs; no documented API/account. IPA copyright policy permits accurate reproduction with prominent source acknowledgement except identified third-party material. Automated polling frequency and any third-party material remain unresolved; no recurring download. Keep PDFs and output local. Counts are snapshots, not vessel identities, tracks or shipment status. See [IPA Stage C report](reports/ipa-vessel-position.md). |

### Group B — Reference datasets

| Source | Objective and bounded test | Required evidence / initial success criteria | Dependencies and blockers |
|---|---|---|---|
| **8. OSM via one Geofabrik regional extract** | Use the Southern Zone PBF after a live size/disk preflight and an extent check for both pilot ports. In one bounded run, verify download MD5/SHA-256, parse the full PBF, inspect local road geometry/classes/access attributes, node-location completeness, port/facility candidates and nearest road vertices to both ports. | Confirm current extract metadata and extent; parse the PBF; count nodes/ways/relations and pilot highway classes; report clipped local road length, geometry completeness, name/ref/surface/maxspeed/lanes/oneway/access/HGV tag coverage, simple node-degree indicators and port-tag/name candidates. All outputs are measured, not treated as ground-truth completeness. | Use the public Southern Zone `.osm.pbf` (about 536 MB at research time; live size is rechecked). PyOsmium 4.4.0 wheel for Python 3.12 Windows x86-64. Geofabrik is only the distribution route. ODbL attribution and downstream database/share-alike obligations remain to be reviewed. See [Geofabrik/OSM Stage C report](reports/geofabrik-osm.md). |
| **9. UN/LOCODE** | Download the official UNECE latest pre-release ZIP after a live size/disk preflight and explicit confirmation. Verify ZIP CRC/SHA-256, parse the code-list CSV parts, and inspect India plus a bounded set of port/airport place-name candidates. | Record publication metadata, edition/update label, code-list row counts, five-character code structure, eight-position functions, status/change values, YYMM dates, coordinate format/completeness, duplicate country/location keys, India subdivisions and port/airport name matches. Preserve all repeated/change rows for interpretation. Detect and report the known possible Function/Status column reversal without silently misreading it. | No key/account identified for the public download. The official page's CC BY 4.0 footer and general non-commercial/no-derivative terms need dataset-specific clarification. Archive and outputs stay local; no public redistribution or integration approval. See [UN/LOCODE Stage C report](reports/unlocode.md). |
| **10. NGA World Port Index** | Deferred after three user-run access failures: publication CSV HTTP 503, ArcGIS `urllib` connection reset, and ArcGIS `requests` read timeout. No WPI records were retrieved. If revisited, use the official complete snapshot/Viewer export or Feature Service, validate it once, and compare it with the locally stored version. | WPI is static port-reference information, not a live operational feed. Proposed future architecture: load a validated snapshot into PostgreSQL/PostGIS and have agents read locally. A six-month version check is an initial project proposal, not an NGA release guarantee; check for a newer edition, compare changes and update only when warranted. Actual schema, India/pilot coverage and field quality remain untested. | Deferred, not rejected. Revisit only if port-specific depths, vessel limits, harbor attributes, facilities, pilotage or VTS fill a demonstrated gap and official access is practical. No integration approval. See [NGA WPI Stage C report](reports/nga-world-port-index.md). |
| **11. OurAirports** | Four-file user-run snapshot completed: airports, runways/landing surfaces, countries and regions. Global files parsed; India subset assessed; Chennai VOMM/MAA, Mumbai VABB/BOM, INS Dega VOVZ and Bhogapuram VOVI/VTZ, Kolkata VECC/CCU and Cochin VOCI/COK resolved separately; landing-surface rows linked to airports. | Four HTTP 200 downloads; independent SHA-256 verification matched the summary; 86,601 airport records, 49,959 landing surfaces, 249 countries and 3,989 regions; 661 India airport/facility rows with 100% valid coordinate pairs; no duplicate airport IDs/idents; 300 India landing surfaces and all airport foreign keys resolve. Runway dimensions/surface fields have measurable missingness; surface labels are not controlled. | Public domain; provider gives no accuracy/fitness guarantee. Nightly file generation does not mean every record is freshly verified. A known dictionary/CSV type discrepancy (`closed_airport` vs `closed`) is recorded; use reference attributes only, not live operations. See [OurAirports report](reports/ourairports.md). |

### Group C — Benchmarks

| Source | Objective and bounded test | Required evidence / initial success criteria | Dependencies and blockers |
|---|---|---|---|
| **12. Ministry of Ports monthly Major Ports cargo statistics** | Retrieve the latest two distinct monthly Major Ports PDFs from the official TRW listing (one index GET + up to two PDF GETs). Parse Table 1 port-level Overseas/Coastal/Total rows and Table 2 all-major-port commodity rows in both layout and plain modes. | Check period/title match, PDF integrity, units, expected port/category/commodity labels, separate Chennai and Kamarajar values, estimate statuses, missingness, duplicates, Kolkata hierarchy (SMP Kolkata = KDS + HDC), 12-authority totals, commodity tonne totals and separate TEUs. Preserve monthly same-period year-over-year comparisons separately from cumulative April-to-month YTD values. | Probe prepared at `experiments/source-probes/stage-c/probe_ministry_ports_monthly_cargo.py`; Python 3.12 + pinned pypdf. Three sequential GETs maximum, no pagination/OCR/retries/non-major reports. Copyright allows accurate reproduction with attribution except third-party content; recurring access/storage/display terms remain to clarify. Commodity table is aggregate across Major Ports and cannot provide Chennai/Kamarajar commodity allocation. See `reports/ministry-ports-monthly-cargo.md`. |
| **13. UN Comtrade** | Test a small, documented query for India, selected partner countries and selected battery/critical-mineral commodity codes within the free allowance. | Confirm reporter/partner codes, HS classification/version, period, commodity code, quantity/value measures, units, record limits and latest available period. Record any code ambiguity. | Use public/free access only. Do not buy Premium. Do not assume a material name maps one-to-one to an HS code. |
| **14. USGS Mineral Commodity Summaries 2026** | Search the official ScienceBase catalog for the 2026 “Commodity Salient U.S. and World Statistics” item; retrieve its item JSON; download only `MCS2026_Commodities_Data.csv` and one associated XML metadata file if supplied (maximum four sequential GETs including search and item manifest). | Verify exact item/file identity, HTTP and file integrity, encoding/schema, six target mineral groups (lithium, nickel, cobalt, graphite, copper, rare earths), country-level world production/reserves coverage, reporting years, units, value markers, missingness, duplicate candidate keys and 2025 estimate notes. Preserve exact values, units, sections and country labels. | User run `20261225T122542Z` retrieved the official CSV (8,886 rows × 12 columns) and selected 817 target rows across six groups. Inspection confirmed all selected rows have all nine required dimensions; 15 blank-unit records belong to unrelated qualitative Gemstones/Stone price rows. Parser v1.0.1 scopes the quality gate to selected target rows while retaining full-export missingness diagnostics; offline tests passed 13/13. Optional XML metadata returned HTTP 502 and was not retried. Conditional CSV technical pass; annual benchmark, not live monitoring. See `reports/usgs-mcs-2026.md`. |

### Group D — Conditional comparator

| Source | Objective and bounded test | Required evidence / initial success criteria | Dependencies and blockers |
|---|---|---|---|
| **15. USGS Earthquake Feeds / ComCat** | Completed bounded user-run test: 25/25 offline tests passed; two fixed-window FDSN GeoJSON circle queries for 2026-12-10 through 2026-12-24 UTC, one `maxradiuskm=250` circle around each pilot port; up to two event-detail requests were available but not needed because both queries returned empty FeatureCollections. Reused the existing GDACS two-page sample locally. Maximum four sequential GETs; actual run used two. | Both ComCat requests returned HTTP 200, JSON media type and valid empty FeatureCollections (0 features each); no cap, invalid records or quality errors. GDACS baseline had 200 features / 182 earthquake records, with zero events within 250 km of either port. USGS therefore added no local event coverage in this matched 15-day sample. Do not generalize the empty window to all periods. | Conditional comparator remains unpromoted. Public endpoint required no key/account for this test. Review contributor-specific data/product terms before any persistent storage, public display or redistribution. A longer historical frequency/coverage test is optional only if independent seismic-catalogue coverage is a real requirement; see `reports/usgs-earthquake-feeds.md`. |

## 5. Batch execution order and dependencies

### Batch 1A — Open-Meteo Marine (first)

**Initial bounded technical test completed and reviewed (user-run 2026-12-24):**

- Two distinct pilot-port reference coordinates; two immediate requests per location (four requests total), with no automatic retries.
- 72 forecast hours; eight selected wave/swell/current variables.
- UTC timestamps and sea-grid selection.
- All four requests returned HTTP 200 and parsed successfully. Each response had 72 ordered, unique timestamps; 71 were at or after the next UTC hour boundary.
- Every selected variable had 72/72 numeric values (100% completeness) at each location.
- Requested-to-grid offsets: 8.876 km at Chennai and 4.590 km at Kamarajar; distinct returned grid cells.
- Immediate repeat values were unchanged for all eight hourly variables across all 72 common timestamps at both locations. Grid centres were also unchanged.
- Raw JSON hashes differed within both repeat pairs; the probe compares selected hourly fields, not the complete JSON payload. Cause not established.
- Raw responses, hourly CSV and summary were saved locally and are excluded from Git.

**Still required before source-level evaluation can close:**

- Run a later-day sample to assess whether forecasts are refreshed for overlapping valid timestamps. Immediate repeats do not test model-update behaviour.
- Confirm intended academic/demo usage against the provider's non-commercial free-service terms and implement the required attribution.
- Do not interpret this technical pass as forecast accuracy or integration approval.

The historical 2,112-measurement run remains separate historical evidence; it is not combined with the new Stage C counts.

### Batch 1B — AviationWeather.gov and GDACS

**AviationWeather.gov VOMM endpoint/structure screen passed on 2026-12-24.** Both METAR and TAF returned HTTP 200 and one JSON object each. The result is documented in the [AviationWeather.gov Stage C report](reports/aviationweather.md). Rights, repeatability and broader airport coverage remain open.

**GDACS final validation update:** the user-run offline proximity analysis covered all 200 saved features. All were Point geometries; none fell inside the pilot box or within 250 km of either port. The nearest was 1,692.368 km from Kamarajar. The consolidated temporal/schema audit is now available as `experiments/source-probes/stage-c/validate_gdacs_saved_pages.py`; it reads the saved pages and pagination summary with zero network requests. Event-detail/polygon retrieval is not warranted for this sample because no nearby candidate exists. No later snapshot request is justified now; rights remain conditional. Run the audit command in the [GDACS Stage C report](reports/gdacs.md). Do not repeat the first-page or pagination probes, and do not attempt an exhaustive event harvest.

**GDACS first-page and two-page pagination screens passed on 2026-12-24.** The two requests returned 200 distinct event IDs across two pages, with both pages at the 100-record cap; full-result completeness remains unknown. The user then completed offline proximity analysis of all 200 saved features: all were Point geometries, none fell inside the pilot box or within 250 km of either port, and the nearest was 1,692.368 km from Kamarajar. This is a pilot proximity screen, not an impact calculation. The remaining local step is the consolidated temporal/schema audit in `experiments/source-probes/stage-c/validate_gdacs_saved_pages.py`; the command is in the [GDACS Stage C report](reports/gdacs.md).
Do not treat GDACS alerts or impact estimates as confirmed transport disruption. Do not infer flight status from METAR or TAF.

### Batch 1C — Reference data (individual source probes)

Prepare up to 2–3 independent source packages together where useful, while retaining one script, report and output folder per source. User-run execution remains sequential: run one probe at a time and review its terminal output and summary before moving to another. Do not combine unrelated datasets into a mega-script:

1. **OSM / Geofabrik:** user-run batch `20261224T132706Z` passed download integrity, full PBF parsing, pilot coverage and way-node location resolution. Retain as a static road-network/reference candidate. Attribute sparsity prevents standalone HGV suitability decisions; port way/relation geometries were not assembled in the asset CSV; ODbL intended-use review remains open. No additional PBF scan is needed for this initial screen. See [the Geofabrik/OSM report](reports/geofabrik-osm.md).
2. **UN/LOCODE:** user-run batch `20261225T064619Z` is complete. The 13.26 MB UNECE pre-release ZIP passed CRC validation and its three CSV parts parsed into 116,476 global location rows. India coverage was 1,341 rows / 1,339 unique codes with 44 candidate name matches and 911 valid coordinates. Retain as a conditional multimodal location-reference candidate; it cannot provide exact terminal coordinates, and the data-specific reuse terms remain unresolved. The probe's metadata/status/IATA/duplicate reporting has been refined after reviewing the output; no second download is required for this initial screen. See [the UN/LOCODE report](reports/unlocode.md).
3. **NGA World Port Index:** deferred after three user-run access failures (official CSV HTTP 503, ArcGIS `urllib` connection reset, ArcGIS `requests` read timeout). No WPI records were retrieved, so data quality and pilot coverage remain untested. WPI is a static port-reference dataset, not a live feed. If revisited, the proposed design is to load a validated official snapshot into PostgreSQL/PostGIS and have agents read locally; check for a new version initially every six months, compare it with the stored snapshot and update only when warranted. The six-month interval is a project proposal, not an NGA publication guarantee. Retain the existing probes for possible later reuse. See [the NGA WPI report](reports/nga-world-port-index.md).
4. **OurAirports:** user-run batch `20261225T100403Z` completed with four HTTP 200 CSV downloads, full parsing and matching SHA-256 checks. Retain as a conditional static airport/landing-surface reference candidate. The selected airport crosswalks resolve; Visakhapatnam INS Dega (VOVZ) and Bhogapuram (VOVI/VTZ) are separate following the 17-Aug-2026 IATA transfer. The probe was corrected for this transition and the known `closed`/`closed_airport` data-dictionary mismatch; no repeat download is needed. See [the OurAirports Stage C report](reports/ourairports.md).

Check file size, release date and terms before each download. Avoid full-world data when one regional extract or a small filtered table is enough.

### Batch 2 — Maritime and port sources, one source at a time

1. **IMF PortWatch:** user-run bounded screen `20261225T102714Z` is complete. Nine sequential requests returned HTTP 200 JSON; the reference query identified Chennai `port235` and Kamarajar `port534`; daily counts were 2,909 rows per port, with oldest row 2019-01-01 and latest sampled date 2026-12-18. The five latest rows per port were structurally usable, with small one-unit trade-volume reconciliation residuals. Retain as a conditional candidate for weekly aggregate/historical context only. Systematic-use rights, full-history completeness and exact Kamarajar/Ennore LOCODE scope remain open. See [the IMF PortWatch Stage C report](reports/imf-portwatch.md).
2. **IPA vessel-position reports — complete:** user-run batch `20261225T105042Z` retrieved the official index and five PDFs with 6/6 successful GETs. Both pilot ports parsed separately in every report; all 13 expected rows and both published totals reconciled in all five dates. The result is a conditional technical pass for dated aggregate queue context. The sequence was 24, 23, 22, 21 and 18 December, with a gap between 21 and 18 December and listing delays of 0–4 days. Recurring automated-use and third-party-content rights remain open. No rerun is needed; see [the IPA Stage C report](reports/ipa-vessel-position.md).
3. **IMD Marine Products — access clarification required:** the current v1 Port Warning, Sea Area Bulletin and Coastal Bulletin routes and example schemas are documented. The public API reference does not specify the access entitlement, quota or intended-use rights. The legacy 2023 manual's IP-whitelist instruction applies to old PHP route names and must not be generalized to v1. No request was made; see [the IMD Stage C access preflight](reports/imd-marine-products.md). Obtain provider clarification before preparing a bounded endpoint sample.

Do not run the older multi-source `probe_pilot_region.ps1` or generic `probe_public_sources.ps1` for this PortWatch run; the new probe replaces their broad PortWatch requests with a targeted single-source sample.

### Batch 3 — Road traffic alternatives

TomTom is **DESELECTED**. Do not activate Traffic Stats Batch, run `--inventory`, change billing or make further TomTom requests.

**Reclaim.city user-run result:** Run `20261226T074158Z` completed the bounded eight-request sample. All requests returned HTTP 200 and parsed. The two speed queries returned 250 Chennai Port and 13 Kamarajar Port bus-road LineStrings, representing 263 distinct road IDs. Every returned geometry is valid; no duplicate IDs or below-threshold bus counts were found. Chennai reached the feature cap, while the 13 Kamarajar roads are all 4.25–4.91 km from the port reference point. Active-alert queries were empty; alert history returned one Chennai scheduled diversion at 4,799.9 m and no Kamarajar record. The summary endpoint returned HTTP 200, but its aggregate fields were not recognized by the compact parser. Overall: technical retrieval/pass for the sample, coverage and utility conditional. See the [Reclaim.city report](reports/reclaim-city-traffic.md).

The first run of the 36 offline tests had one `KeyError` in `test_plan_has_eight_request_cap_and_no_network_in_plan_mode`: the test looked for `maximum_requests` at the plan root rather than under `request_policy`. This has been fixed in v1.0.1, along with a non-fatal raw-docstring correction that removes the Windows-path `SyntaxWarning`. User should pull and rerun the offline suite only. Do not repeat the eight live requests for this test-only correction.

**Next after Reclaim.city:** compare GCC Chennai road-centerline KML with the already-tested OSM/Geofabrik graph without repeating the OSM download/import. Then assess SPT and Technion/Zenodo trajectory files for offline research after checking exact files, metadata, collection location/time and licence. IHMCL ATCC remains a targeted enquiry only if class-based freight counts add value and Chennai station-level coverage/sample access can be confirmed. IUDX catalogue visibility must not be confused with dataset access or open-data rights. PeMS/METR-LA/PEMS-BAY are optional California model benchmarks only, not Chennai traffic evidence.

### Batch 4 — Benchmarks

Keep reference statistics separate from real-time event feeds. Prepare and run one source-specific experiment at a time; the reports and probes must not be merged into one script.

#### 4.1 — Ministry of Ports monthly Major Ports cargo statistics

**User retest `20261225T115506Z` completed: 3/3 GETs succeeded, both PDFs passed integrity checks and the configured data-quality gate reported PASS. The alternative layout diagnostic still needs interpretation before treating every parser mode as settled; rights review remains open.**

- First run `20261225T112858Z` made exactly three sequential GETs. The official index returned HTTP 200 and selected the latest two distinct reports at that time: November 2026 and October 2026. Both 10-page PDFs returned HTTP 200, passed PDF-signature checks and had readable text in both `pypdf` extraction modes.
- The original parser returned only 14/42 Table 1 port detail rows and 1/3 aggregate rows. Chennai and Kamarajar totals were therefore missing, and the Table 2 Container TEUs row was not extracted. The first run incorrectly reported zero warnings/errors because data-quality failures were not part of its exit gate.
- Probe v1.1.1 now handles the real PDF text layouts: plain mode carries a port name across its three category rows; layout mode reads vertically merged port-name cells as three-row groups. It also handles the separate TEUs measure with TEU-specific field names and an explicit unit marker, plus the split Food Grains label.
- The new fail-closed quality gate requires all 42 port-category rows, all three aggregate rows, separate Chennai/Kamarajar values, all 24 Table 1 hierarchy/authority arithmetic checks, all expected Table 2 labels, and a successful commodity-tonnage reconciliation. Failed quality checks are recorded as warnings and cause a non-zero exit code.
- Offline replay of the corrected parser logic against the four original extracted-text variants (October/November in layout/plain modes) recovered 42/42 port rows, 3/3 totals, 24 matching Table 1 arithmetic checks, 22/22 commodity labels and a passing Table 2 tonnage reconciliation in each variant. This is offline parser validation, not a substitute for rerunning the committed probe.
- The corrected pilot-port current-month totals recovered from the original text are October 2026: Chennai 5,063,260 tonnes and Kamarajar 4,704,450 tonnes; November 2026: Chennai 5,193,672 tonnes and Kamarajar 4,128,541 tonnes.
- User retest `20261225T115506Z`: both latest PDFs returned HTTP 200, 10 pages each; 42 port detail rows and 21 Table 2 rows were reported; the configured gate passed with zero terminal warnings/errors. The accompanying summary also contains a 13-duplicate-label diagnostic for one layout extraction; selected-mode impact was not established in the reviewed summary, so retain this as a focused follow-up rather than silently dismissing it. See the source report.

Run the offline regression suite first from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_ministry_ports_monthly_cargo.py
~~~

Then run the bounded live probe:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ministry_ports_monthly_cargo.py
~~~

Expected: the offline suite reports five passing tests; the bounded probe prints `Data quality gate: PASS` and exits with code 0. If the live gate fails, preserve the complete output and `summary.json` for review; do not treat a retrieval-only success as a data-quality pass.

The probe still makes at most three sequential GETs (one official index plus up to two latest distinct Major Ports PDFs). It does not paginate, retry, use OCR, retrieve Non-Major Ports reports or modify the database. Keep the PDFs, extracted text and summaries local and do not commit them. Rights for recurring retrieval, persistent storage, derived analysis and dashboard display remain a separate review gate. Table 2 remains aggregate across all Major Ports and cannot allocate commodity tonnes to Chennai/Kamarajar.

#### 4.2 — UN Comtrade (probe and offline tests prepared; live use rights-gated)

UN Comtrade is the next benchmark. Its role is **historical national trade-dependency context**, not live disruption detection or shipment tracking.

The official public API provides a no-key preview endpoint with up to 500 records. The preview allows one period and one commodity code per request. The release-list endpoint exposes reporter/dataset/release metadata. However, the current licence agreement broadly restricts automated browsing/downloading without prior written permission. The API's programmatic-preview documentation does not resolve that separate terms issue. **Do not run live mode until written authorization or explicit provider clarification permits this exact automated API use.** The script defaults to no network activity; its confirmation flag is an attestation only, not permission.

Prepared files:
- experiments/source-probes/stage-c/probe_un_comtrade.py
- experiments/source-probes/stage-c/test_un_comtrade.py
- docs/data-sources/stage-c/reports/un-comtrade.md

The bounded design, if authorized, is one release-list request plus ten one-product annual India-import preview requests (maximum 11 sequential GETs). It selects India's latest annual-goods release (CA YYYY) dynamically and does not guess a year. Queries use reporter 699 (India), goods, annual frequency, HS search classification and import flow; the partner filter is omitted to inspect the available partner breakdown. Each preview is one HS6 code and one year. It uses the no-key public endpoint only; no account, API key, billing, Premium, bulk or async API.

Candidate product baskets:
- Lithium carbonate 283691 and lithium oxide/hydroxide 282520.
- Nickel ore 260400; cobalt ore 260500 and cobalt intermediate basket 810520.
- Natural graphite 250410 and artificial graphite 380110.
- Copper ore 260300; rare-earth compounds 284690.
- Lithium-ion accumulators 850760 as a downstream battery-product proxy, not a mineral measure.

These are candidate HS6 headings, not a complete or one-to-one material mapping. Check actual returned classification and description. Broad headings do not identify battery grade. 284690 is not a rare-earth magnet code; this probe does not claim to test rare-earth magnets as a distinct HS6 product. Keep lithium-ion battery product figures separate from mineral quantities.

The probe checks release-date versus reference-period semantics, reporter/period/flow/commodity identity, actual HS classification, partner codes/names, quantity and alternate-quantity units, missingness, numeric validity, duplicate composite keys and possible 500-row truncation. It preserves nulls and does not harmonize units/currencies. Reporter-period currency, import valuation and publication notes must be checked before comparisons. It saves no raw API payloads, only a compact local summary.

Run the offline regression suite and safe plan display from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_un_comtrade.py
py -3.12 .\experiments\source-probes\stage-c\probe_un_comtrade.py --show-plan
~~~

Expected: nine offline tests pass; plan display confirms zero requests and a maximum of 11 requests only for the authorized live test. Do not run the live command unless written permission/provider clarification has been obtained. If authorized, the exact command is documented in the dedicated source report.

If a live test is eventually permitted, preserve terminal output and summary.json; keep outputs local under data/source-experiments/stage-c/un-comtrade/. A capped preview or missing product record is conditional evidence, not proof of no trade. No integration approval is implied.

#### 4.3 — USGS Mineral Commodity Summaries 2026 (not yet prepared)

A separate official annual benchmark review will inspect only selected material chapters/tables, preserving country coverage, reporting years, units and the distinctions among production, reserves and resources. This is not a live monitoring source.

### Batch 5 — Conditional USGS / GDACS earthquake comparison

The USGS ComCat comparator has a dedicated probe, report and 22-test offline suite:

- Run the offline tests, then print the no-network plan, then execute the user-controlled bounded probe.
- The probe issues two fixed-window (2026-12-10 through 2026-12-24 UTC) 250 km circle queries, one centred on Chennai Port and one on Kamarajar Port. It may inspect up to two event-detail GeoJSON documents, for a maximum of four sequential GETs.
- The already-saved two-page GDACS sample is read locally; no second GDACS request is made. Both GDACS pages had reached their 100-record cap, so USGS additions are compared only with the retrieved sample. No fuzzy timestamp matching is attempted while GDACS timezone semantics are unresolved.
- The result determines whether USGS adds material local event coverage, stable identifiers or event-detail products. Otherwise, mark it redundant; do not retain it merely to increase source count.
- Probe: `experiments/source-probes/stage-c/probe_usgs_earthquake_feeds.py`; tests: `experiments/source-probes/stage-c/test_usgs_earthquake_feeds.py`; report: [USGS Earthquake / ComCat comparator](reports/usgs-earthquake-feeds.md). Keep raw outputs local and uncommitted.

## 6. Initial measurable checks

The following are screening checks, not universal provider quality standards. A threshold is a project decision and must be interpreted in the context of the source's stated resolution and intended use.

- **Retrieval:** one bounded request/download completes without access-control or rate-limit violations.
- **Parsing:** returned format is parsed without silently dropping records or fields.
- **Schema:** required fields are present or clearly recorded as unavailable.
- **Time:** original source times parse; ordering/validity is checked; retrieval time is recorded separately.
- **Geography:** relevant records can be located or matched; coordinate offsets and coordinate reference systems are recorded.
- **Completeness:** null counts and percentages are reported for every required field. For the first Open-Meteo slice, 80% completeness for the critical wave-height and current-velocity arrays is a provisional screening target; below that is flagged for review, not hidden.
- **Duplicates:** stable source IDs are preferred; approximate matches are only candidates, not proof of duplicate events.
- **Freshness:** compare the latest source timestamp with retrieval time and the provider's stated publication/update cadence.
- **Repeatability:** re-request only one representative sample where necessary; do not stress-test rate limits.
- **Rights:** verify the actual intended academic use, including automated retrieval, persistent storage, derived analysis, display and redistribution.

## 7. Experiment implementation rules

- Use Python 3.12 and Windows PowerShell commands.
- Prefer the standard library for small probes; add dependencies only where a format genuinely requires them.
- Use explicit timeouts, bounded requests, clear logs and useful exception handling.
- No uncontrolled retries. Stop on 429; do not bypass 401/403.
- Keep credentials in the user's local environment only. Never ask for them in chat or commit them.
- Raw responses, local result files and large downloads stay outside Git unless a small sample is clearly permitted and useful.
- No production database tables, connectors, agents or frontend features are created in Stage C.
- Keep each test reproducible with its input parameters, timestamp, source URL and script version.

## 8. Stage C completion criteria

Stage C is complete only when every portfolio item has an explicit disposition of tested, blocked/not tested, deferred or rejected, with enough evidence to support the decision. The final report must distinguish what ran locally from what was researched through documentation, and must identify all untested permissions/access gates.

Stage C completion does not automatically select production sources. Stage D performs comparative analysis, and Stage E makes the final smallest-useful-set recommendation for user review.


**2026-12-25 IMD update:** Added `probe_imd_marine_products.py` and `test_imd_marine_products.py` (26 offline tests passed locally). The probe is fail-closed: without `--confirm-provider-authorized` it makes zero requests. Provider clarification is still required before any live v1 endpoint call. See `reports/imd-marine-products.md`.


**IMD user-run verification — 2026-12-25:** The user ran the 26-test offline suite (26/26 passed), displayed the no-network plan, and ran the default probe. Run `20261225T130035Z` correctly stopped with `BLOCKED_PROVIDER_AUTHORIZATION_NOT_CONFIRMED`, zero requests and no errors. This verifies the package and access safeguard only; it is not an IMD endpoint test. Do not rerun. Await explicit provider clarification for the current v1 routes and limited test-use permissions. See `reports/imd-marine-products.md`.


### TomTom Traffic — deselected; Batch preflight archived

- The user-run real-time probe's 11 offline tests passed; the Orbis v2 Incident Details request returned HTTP 401, and an independent one-request Python `requests` diagnostic also returned HTTP 401. The precise entitlement cause remains unknown.
- Historical Traffic Stats API and Batch documentation were reviewed, but no historical sample/API result was retrieved and Chennai coverage/rights were not established.
- The user subsequently ran `test_tomtom_traffic_stats_batch.py`: **13/13 offline tests passed**. The `--show-plan` output showed zero network requests. No Batch evaluation, `--inventory`, Azure listing, file download, Avro parse or Chennai coverage test occurred.
- The Batch probe and tests remain in the branch only as an audit record. **Do not activate Batch or run the inventory probe.**
- See [reports/tomtom-traffic.md](reports/tomtom-traffic.md) for the decision record and [reports/road-traffic-alternatives.md](reports/road-traffic-alternatives.md) for the alternative-source research.



### Mappls World Traffic — bounded probe prepared

The documented endpoints are `GET /v1/coverage`, `GET /v1/live/traffic/flow` and `GET /v1/live/incidents` on `https://api.mappls.world`. The package consists of `probe_mappls_traffic.py` and `test_mappls_traffic.py`. It makes at most five sequential requests, no retries or pagination, a 25-second timeout and 2 MiB response cap. It queries the two port areas independently and writes no answer or derived data to disk because the endpoints document no Cache-Control header. The offline tests cover status semantics, measured-versus-estimated classification, coordinate/schema checks, cap warnings and no-incident versus no-feed interpretation. See [Mappls report](reports/mappls-traffic.md).

### ArcGIS Traffic Map Service — permission-gated probe prepared

The package consists of `probe_arcgis_traffic.py` and `test_arcgis_traffic.py`. It plans one MapServer metadata request and one identify request per port area, using Asia Pacific layers 42/43/48/63. The probe checks Query capability and layer names before identify, and stops on access/authorization error envelopes. Live mode requires all three confirmations: written Esri permission for benchmark/identify testing, contractual rights for analytical processing of Resultant Output, and billing review. Without these, it makes zero requests. See [ArcGIS report](reports/arcgis-traffic-service.md).
