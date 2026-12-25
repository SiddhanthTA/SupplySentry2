# Stage C — Progress Matrix

**Last updated:** 2026-12-25  
**Branch:** `phase-2/source-feasibility`  
**Stage status:** Approved to proceed; Open-Meteo initial technical screen reviewed; AviationWeather.gov VOMM endpoint/structure screen passed; GDACS bounded two-page technical, spatial and temporal/schema audit completed; Geofabrik/OSM conditional static-reference pass; UN/LOCODE conditional location-reference pass; OurAirports conditional static airport/landing-surface reference pass; remaining source-specific tests and selected rights reviews remain open.

## Status interpretation

The maximum evidence state at Stage C entry is `DOCUMENTATION_VERIFIED` based on the Stage B2 reports. Open-Meteo has separate historical project experiment evidence (2,112 measurements); that evidence is not relabelled as a new Stage C run. The result column records the actual evidence state per source. Open-Meteo's initial and expanded v1.1.0 runs have been reviewed; its cross-time forecast-refresh and rights checks remain pending.

| # | Source | Role | Transport mode | Access / dependency | Current evidence state | Retrieval / parsing / quality | Freshness / coverage focus | Rights gate | Stage C result / next action |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | IMF PortWatch | Operational context | Maritime | Public ArcGIS-style service documented | DOCUMENTATION_VERIFIED | NOT RUN | Chennai and Kamarajar separate port IDs; latest daily rows; date lag | Systematic retrieval, storage, derived use and display need confirmation | NOT RUN — test port reference and small daily sample after Batch 1 |
| 2 | Open-Meteo Marine | Model forecast context | Maritime | Public free API; no key for eligible non-commercial use | DOCUMENTATION_VERIFIED; v1.1.0 bounded retrieval, parsing, completeness and immediate-repeat checks completed | Four HTTP 200 responses; 72 timestamps/location/response; 71 future-hour timestamps; 100% numeric completeness for all eight variables; ordered/unique timestamps; repeat values unchanged across 72 common timestamps | Grid offsets 8.876 km / 4.590 km; distinct grid cells; raw hashes differ between repeats although selected hourly arrays match; model-run time not exposed | Free service is non-commercial; CC BY 4.0 attribution; intended demo/use must fit terms | TECHNICAL SAMPLE PASS — later-day forecast-refresh comparison and rights confirmation remain; not approved for integration |
| 3 | IMD Marine Products | Official warning context | Maritime | Access/approval or IP allow-list may be required | DOCUMENTATION_VERIFIED | NOT RUN | Port/sea-area coverage, issue/validity times, bulletin format | Automated use and reuse need confirmation; do not bypass access | BLOCKED PENDING ACCESS PREFLIGHT |
| 4 | TomTom Orbis Traffic v2 | Road flow/incidents | Road | User-owned API key; free tier only | DOCUMENTATION_VERIFIED | NOT RUN | Chennai approach roads, segment geometry, incident/flow timestamps | No billing, paid credits or upgrade; key stays local | NOT RUN — proceed only if free-tier key is available |
| 5 | AviationWeather.gov | Aviation weather context | Air | Public machine-to-machine API documented; no key stated in official guide | ENDPOINT_TESTED; RESPONSE_PARSED; selected VOMM fields and timestamps inspected (one sample per product) | Two HTTP 200 responses; one METAR and one TAF object parsed; METAR report time 12:30Z and TAF issue/validity fields present; four TAF forecast segments | Single VOMM snapshot only; no repeat, cross-airport coverage or forecast-accuracy test | Limited requests, custom User-Agent; storage/display/redistribution terms need review | TECHNICAL SAMPLE PASS — VOMM endpoint/structure screen complete; terms and broader coverage remain open; no integration approval |
| 6 | GDACS | Multi-hazard discovery | Cross-mode | Public GeoJSON search API documented; no key stated in quick-start guide | ENDPOINT_TESTED; RESPONSE_PARSED; PAGINATION_VERIFIED; DATA_QUALITY_CHECKED for 200 saved records | 200 records; 200 unique IDs; zero duplicate IDs; zero required-property gaps; one optional country value missing; 182 EQ / 3 TC / 15 FL; 199 GREEN / 1 ORANGE; 200 valid Point geometries; no timestamp parse/window/order anomalies; all timestamps timezone-naive | Zero pilot-box matches or events within 250 km; nearest 1,692.368 km from Kamarajar; both pages reached 100 cap, so full search completeness unknown | Quick-start attribution recorded; disclaimer reviewed; timezone convention and persistent storage, derived use, dashboard display and redistribution still need clarification | BOUNDED TWO-PAGE DATA-QUALITY SCREEN COMPLETE — retain for comparative evaluation only; F2/F3 not warranted for remote sample; no integration approval |
| 7 | IPA vessel-position reports | Aggregate port snapshot | Maritime | Public dated PDF reports; no API confirmed | DOCUMENTATION_VERIFIED | NOT RUN | Report continuity; separate Chennai/Kamarajar rows; counts at berth/anchorage | Automated download/storage/reuse still to be checked | NOT RUN — Batch 2 |
| 8 | OSM via Geofabrik | Road/facility reference | Road / multimodal infrastructure | Public Southern Zone PBF; user-run download and full parse completed | DOCUMENTATION_VERIFIED; PBF_DOWNLOADED_AND_HASH_VERIFIED; RESPONSE_PARSED; DATA_QUALITY_CHECKED | HTTP 200 metadata/extent; MD5 and SHA-256 recorded; 78.4M nodes, 11.7M ways, 48.6K relations; 288,514 pilot highway ways; 2,388,052/2,388,052 way-node references resolved; 274,961 vehicle-road-class candidates | 536.27 MiB snapshot; Last-Modified 2026-12-24 00:13:59Z; no later snapshot or diff application tested | ODbL attribution required; intended database/dashboard/redistribution treatment remains open | CONDITIONAL TECHNICAL PASS — retain as static network/reference layer; HGV/access attributes are sparse (2 hgv-tagged ways), port asset geometry is not assembled in CSV; no integration approval |
| 9 | UN/LOCODE | Multimodal location identifiers | Maritime / road / air | Public UNECE latest pre-release ZIP; no API key identified | DOCUMENTATION_VERIFIED; ARCHIVE_DOWNLOADED_AND_CRC_VERIFIED; RESPONSE_PARSED; DATA_QUALITY_CHECKED | HTTP 200 page/ZIP; 13.26 MB archive; 116,476 global rows; 1,341 India rows / 1,339 unique codes; 44 candidate name matches; 911 parseable India coordinates; code/function/status anomalies reviewed | Production 2025-1; pre-release updated 2026-11-05; coordinate resolution one minute; YYMM maintenance dates only | CC BY 4.0 footer vs general website terms still need data-specific clarification; no redistribution or persistent production use approved | CONDITIONAL TECHNICAL PASS — retain as cross-source location-reference candidate; weak for exact terminal positioning, incomplete India coordinates, change/duplicate records need care; no integration approval |
| 10 | NGA World Port Index | Static port-reference attributes | Maritime | Official CSV, WPI Viewer export and ArcGIS Feature Service documented; three user-run access attempts failed before data retrieval | DEFERRED AT STAGE C; no WPI records retrieved | No data-quality, schema, India/pilot coverage or completeness result can be claimed | Not a live feed; proposed future pattern is a validated snapshot stored in PostgreSQL/PostGIS, with agents reading locally. Initial six-month version check is a project proposal, not an NGA release guarantee; compare versions and update only when warranted | Public-domain metadata identified; preserve NGA attribution/disclaimer and review intended storage/display terms before production | DEFERRED, NOT REJECTED: revisit only if port-specific attributes fill a demonstrated gap and official access is practical; see detailed WPI report; next source is OurAirports |
| 11 | OurAirports | Static airport and landing-surface reference | Air | Four public CSV downloads; no key/account required | DOCUMENTATION_VERIFIED; ENDPOINT_TESTED; RESPONSE_PARSED; DATA_QUALITY_CHECKED | Four HTTP 200 downloads; 86,601 airport rows, 49,959 landing-surface rows, 249 countries, 3,989 regions; India 661 airports/facilities with 100% valid coordinate pairs; no duplicate airport IDs/idents; 300 India landing surfaces; all airport foreign keys resolve | VOMM/MAA resolves; VABB/BOM, VECC/CCU, VOCI/COK resolve; INS Dega VOVZ and Bhogapuram VOVI/VTZ are correctly separated after 17-Aug-2026 IATA transfer | Public domain; credit appreciated but not required; provider gives no accuracy/fitness guarantee; preserve snapshot metadata | CONDITIONAL TECHNICAL PASS — retain as static airport/landing-surface reference candidate; not live aviation operations and not approved for integration |
| 12 | Ministry of Ports monthly cargo statistics | Aggregate benchmark | Maritime | Public reports / possible data export | DOCUMENTATION_VERIFIED | NOT RUN | Chennai and Kamarajar separately; periods, categories, units and lag | Check report reuse and automated extraction terms | NOT RUN — Batch 4 |
| 13 | UN Comtrade | International trade benchmark | Cross-mode supply context | Public/free API; bounded query | DOCUMENTATION_VERIFIED | NOT RUN | Partner/product/year coverage, HS versions, units, latest period | Free-tier limits; no Premium purchase | NOT RUN — Batch 4 |
| 14 | USGS Mineral Commodity Summaries 2026 | Mineral benchmark | Cross-mode supply context | Official publication/download | DOCUMENTATION_VERIFIED | NOT RUN | Selected minerals, country coverage, reporting years and units | Confirm 2026 release and third-party material notes | NOT RUN — Batch 4 |
| 15 | USGS Earthquake Feeds | Conditional comparator to GDACS | Cross-mode hazard | Public GeoJSON feed documented | DOCUMENTATION_VERIFIED | NOT RUN | Matched event window, IDs, coordinates, magnitude/depth, duplicates and unique events | Preserve source attribution and semantics | CONDITIONAL — Batch 5 only if GDACS comparison gap exists |

## Initial batch plan

| Batch | Sources | State |
|---|---|---|
| 1A | Open-Meteo Marine | v1.1.0 bounded technical test reviewed; later-day refresh and rights checks pending |
| 1B | AviationWeather.gov, GDACS | AviationWeather.gov VOMM endpoint/structure screen passed; GDACS bounded endpoint, pagination, spatial and temporal/schema audit completed; timezone semantics, full query completeness and reuse rights remain conditional |
| 1C | Reference data, tested one source at a time | OSM/Geofabrik and UN/LOCODE user-run screens complete; NGA WPI deferred after three access failures; OurAirports user-run four-CSV screen complete with a conditional static airport-reference pass; corrected probe is retained for later snapshot checks |
| 2 | IMF PortWatch, IMD Marine Products, IPA reports | Not started; access/rights gates apply |
| 3 | TomTom Orbis Traffic v2 | Not started; free-key gate |
| 4 | Ministry of Ports, UN Comtrade, USGS MCS 2026 | Not started |
| 5 | USGS Earthquake Feeds versus GDACS | Conditional; not started |

## Decisions and update log

- **2026-12-25:** WPI report and experiment plan clarified that WPI is a static/periodically refreshed port-reference dataset, not a live feed. If later adopted, use a validated local PostgreSQL/PostGIS snapshot; six-month version checks are an initial project proposal, not an NGA publication guarantee. WPI remains deferred because no records were retrieved in the three access attempts.

- **2026-12-25:** OurAirports user-run batch \`20261225T100403Z\` completed: all four CSVs returned HTTP 200, parsed, and had independently rechecked SHA-256 hashes matching the summary. Counts: 86,601 airports, 49,959 landing surfaces, 249 countries and 3,989 regions; India 661 airport/facility rows with valid coordinates; 300 India landing surfaces with all airport references resolving. Retain as a conditional static reference candidate, not an operational feed. The two Visakhapatnam matches are separate INS Dega (VOVZ) and Bhogapuram (VOVI/VTZ) records after the 17-Aug-2026 IATA transfer. The script was corrected for that transition and the known \`closed\` versus \`closed_airport\` documentation mismatch; no rerun is needed for this screen.

- **2026-12-25:** User-run NGA WPI probe `20261225T070837Z` received HTTP 503 from the official direct CSV endpoint during the single HEAD preflight. No CSV was downloaded and no WPI data were parsed. This is recorded as an endpoint-availability blocker, not a source-data quality failure. The probe was updated to accept a complete CSV exported from the official NGA WPI Viewer; the Viewer-export path is prepared but not yet run.

- **2026-12-24:** Stage C approved by the user in the continuation handoff. This supersedes the historical Stage B2 "awaiting approval" status; it does not alter the historical Stage B records.
- **2026-12-24:** GDACS official API documentation and March 2025 terms reviewed. Added a bounded GeoJSON probe for a 14-day EQ/TC/FL search at red/orange/green alert levels.
- **2026-12-24:** User-run GDACS probe `20261224T124510Z` returned HTTP 200 and a valid GeoJSON FeatureCollection in 2.201 seconds (134,100 bytes). It returned 100 Point features: 90 EQ, 9 FL and 1 TC; 99 Green and 1 Orange; zero duplicate event IDs within the page. Zero points were inside the coarse pilot box. Since the page reached the documented 100-record cap, completeness was unresolved; zero in-box points was not evidence of no regional impact. A bounded two-page `pagenumber=2` verification probe was prepared.
- **2026-12-24:** User-run pagination probe `20261224T125127Z` returned HTTP 200 on both pages. Each had 100 unique IDs; overlap was 0 and page 2 contributed 100 new IDs. Page 1 contained 90 EQ / 9 FL / 1 TC (99 Green / 1 Orange); page 2 contained 92 EQ / 6 FL / 2 TC (100 Green). Both pages reached the 100-record cap, so the total event count remains unknown. Pagination is technically verified.
- **2026-12-24:** User-run offline proximity analysis covered all 200 saved features with no network requests. All 200 records had coordinates and Point geometry; all 200 IDs were unique in the CSV; event types were 182 EQ / 15 FL / 3 TC; alert levels were 199 Green / 1 Orange. Zero points were inside the pilot box or within 250 km of either port. The nearest event was 1,692.368 km from Kamarajar. A consolidated temporal/schema audit script was added; the user-run audit remains pending. Event-detail geometry and snapshot requests are not warranted for this geographically remote sample. Rights remain conditional.
- **2026-12-24:** Confirmed 14 validation sources plus one conditional earthquake comparator. Google News RSS remains on hold and UKMTO remains access-gated.
- **2026-12-24:** Open-Meteo Marine selected for Batch 1A because historical project experiments recorded 2,112 measurements and current documentation supports a bounded, no-key test. Its earlier test results are historical evidence, not a new Stage C outcome.
- **2026-12-24:** User-run v1.1.0 probe completed four successful requests (two per port). Each response contained 72 ordered, unique timestamps and eight complete hourly arrays; 71 timestamps were at or after the next UTC hour boundary. The immediate repeats matched on all 72 timestamps, selected variable values and returned grid coordinates. Raw response hashes differed, so full-payload equality is not claimed.
- **Pending:** Repeat at a later time to assess forecast refresh for overlapping valid timestamps; confirm intended-use terms and attribution. Technical sample success is not integration approval.
- **2026-12-24:** Current Open-Meteo Marine documentation is internally inconsistent: overview text says up to 16 days, while the `forecast_days` parameter definition lists 0–8 days. The effective maximum remains unresolved; the first experiment requests three days, within both statements.
- **Pending:** Update individual source rows only from actual user-run outputs, dated endpoint observations and terms evidence. No source is approved for integration.


### Open-Meteo evidence update — 2026-12-24

- First bounded Stage C run reviewed from user-provided output: both port requests returned HTTP 200 and parsed successfully.
- Each location returned 72 timestamps; the combined CSV had 144 rows. No nulls or duplicate location/time pairs were observed.
- Requested-to-grid offsets were 8.876 km (Chennai) and 4.590 km (Kamarajar); the returned grid points were distinct.
- The original daily-based request included elapsed/current-hour timestamps. Do not treat all 72 rows as future forecasts.
- Probe upgraded to v1.1.0: `forecast_hours=72`, two requests per location, future-hour classification, repeat comparisons, per-response hashes and consolidated CSV/JSON.
- Expanded local run is still required. Immediate repeatability does not establish forecast accuracy or long-term model update reliability.
- No integration approval granted.


### Open-Meteo expanded evidence update — 2026-12-24

- User provided the v1.1.0 run with ID `20261224T122612Z`: four requests returned HTTP 200 and parsed successfully.
- All four responses contained 72 timestamps; 71 were future-hour timestamps relative to retrieval. All eight hourly arrays had 100% numeric completeness, with chronological and unique timestamps.
- Both repeat pairs had unchanged grid coordinates and no changes in the selected hourly values across 72 common timestamps.
- Raw response SHA-256 hashes differed within both repeat pairs. Since the probe did not compare every response field, the cause is unresolved and the full payloads are not considered identical.
- Open-Meteo Batch 1A is technically screened for retrieval, parsing, selected-field completeness, port-grid differentiation and immediate repeat consistency. A later-day refresh check and rights/attribution confirmation remain open. Integration is not approved.


### AviationWeather.gov preparation and test update — 2026-12-24

- Reviewed the current official Data API guide. It documents worldwide METAR and TAF products, JSON support, the `/api/site` route, a custom User-Agent recommendation, a 100-requests/minute ceiling, and a maximum of 400 entries for most endpoints. The guide says historical access extends to the previous 30 days.
- Prepared and ran the standard-library Python 3.12 probe for Chennai airport VOMM. Run ID `20261224T123358Z`; exactly two bounded requests, one METAR and one TAF, with no retries and a 30-second timeout.
- Both products returned HTTP 200; one JSON record was parsed from each. The METAR observation/report time, coordinates and weather fields were present. The TAF issue and validity fields were present, with four forecast segments returned.
- The first run emitted a non-fatal invalid-escape `SyntaxWarning` from the Windows command path in the module docstring. The probe has been corrected with a raw docstring; summary start-time metadata was also corrected. The successful test output remains valid.
- VOMM's initial endpoint/structure screen is complete. Repeatability, other-airport coverage, forecast accuracy and persistent-storage/display/redistribution rights remain untested. No integration approval is granted.
- A weather record is not evidence of a flight delay, cancellation, NOTAM or airport closure.


### GDACS final bounded audit update — 2026-12-24

- User ran `validate_gdacs_saved_pages.py` against the two saved pages; zero network requests.
- All 200 event IDs were present and unique across the pages. No duplicate IDs within/across pages and no page overlap.
- No required properties were missing. One optional `country` value was missing.
- All event types and alert levels were within the requested vocabulary. All 200 geometries were valid Point records with coordinate data; no invalid coordinate groups were found.
- All 600 timestamp strings across `fromdate`, `todate` and `datemodified` parsed. No start/end ordering, calendar-window overlap or post-window modification anomalies were found. All timestamp values are timezone-naive; timezone convention remains unresolved.
- Zero records were within the pilot box or 250 km of either port. Both pages reached 100 records; full query completeness remains unknown.
- Event-detail/polygon retrieval and a later snapshot request were not warranted for this geographically remote sample. Rights for persistence, derived use, display and redistribution remain conditional.
- Bounded Stage C technical/data-quality screen is complete for the 200 returned records. Retain GDACS only for comparative evaluation; no integration approval.


### Geofabrik / OpenStreetMap test preparation — 2026-12-24

- Reviewed the current Geofabrik India and Southern Zone download pages, Geofabrik technical details, OSMF copyright/licence guidance, PyOsmium geometry/location documentation and the current PyPI wheel matrix.
- Selected the Southern Zone `.osm.pbf` because it was the smallest full-data format listed for the broad region at research time (about 536 MB); GeoPackage/Shapefile archives were about 1.2 GB. The probe checks the live size and published extent before download; the static size is not assumed.
- Added `experiments/source-probes/stage-c/probe_geofabrik_osm.py` and the detailed [Geofabrik/OSM Stage C report](reports/geofabrik-osm.md). The single run covers metadata/access, extent, download integrity, PBF parsing, local highway geometry/attributes, port/facility candidates, and local road-to-port proximity.
- The probe uses PyOsmium 4.4.0 and a disk-backed node-location index. It requires the matching Python 3.12 wheel, performs no automatic retries, enforces a file-size/disk-space guard and requires an explicit `DOWNLOAD` confirmation before fetching the PBF.
- The test is **prepared, not run**. No OSM file has been downloaded or parsed by the user in this stage. All outputs remain local and are excluded from Git.


- **2026-12-24:** User-run Geofabrik/OSM full batch `20261224T132706Z` completed. The 536.27 MiB Southern Zone PBF matched the provider MD5 and parsed fully. The pilot contained 288,514 highway ways; all 2,388,052 node references resolved. The extract is retained as a static road-reference candidate, but HGV/access attributes are too sparse for standalone truck suitability and port way/relation geometry was not assembled in the CSV. Rights/use review remains open; no production integration approval.


- **2026-12-25:** Researched the official UNECE publication page and Recommendation 16. The latest official production edition shown is 2025-1; the latest pre-release was shown updated 2026-11-05. Added a one-run Python 3.12 standard-library probe for the latest pre-release ZIP. It validates archive integrity, published CSV structure, code/function/status/date/coordinate fields, duplicates and India/pilot place-name coverage. The dataset's reuse terms remain unresolved because the site's general terms and CC BY 4.0 footer require scope clarification. Probe is prepared but not yet run; local output only and no integration approval.


- **2026-12-25:** User-run UN/LOCODE batch `20261225T064619Z` downloaded the official pre-release ZIP (13,257,712 bytes), passed ZIP CRC validation and parsed 116,476 global location rows. India coverage: 1,341 rows, 1,339 unique codes, 44 candidate name matches, 911 parseable coordinates. Retain as a conditional location-reference source, not terminal-level geocoding. Data-specific use rights remain unresolved. The report records malformed codes/functions, status history, duplicate/change handling, coordinate gaps and probe metadata corrections.


- **2026-12-25:** Prepared a single-batch NGA World Port Index (Pub. 150) probe using the official UpdatedPub150.csv endpoint. It validates the actual downloaded CSV aliases listed in the NGA field guide, file integrity, India WPI identifiers and UN/LOCODE crosswalks, coordinates, port attributes and duplicates. No local test has been run; keep outputs local and compare its added value against UN/LOCODE and OSM before retaining the source.
