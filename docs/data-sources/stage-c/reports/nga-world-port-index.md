# Stage C — NGA World Port Index (Pub. 150) Feasibility Test Plan

**Research date:** 2026-12-25  
**Branch:** \`phase-2/source-feasibility\`  
**Source:** National Geospatial-Intelligence Agency (NGA), Maritime Safety Information  
**Dataset:** World Port Index (WPI), Publication 150 — official \`UpdatedPub150.csv\`  
**Source role:** Port reference attributes, coordinates and crosswalk validation  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Status:** **DIRECT CSV ENDPOINT HTTP 503; FEATURE SERVICE CONNECTION RESET WITH URLLIB; REQUESTS DIAGNOSTIC PREPARED; DATA TEST PENDING**

**New primary access test:** NGA's WPI Viewer is backed by a separate public ArcGIS Feature Service. A dedicated direct-query probe is now available at `experiments/source-probes/stage-c/probe_nga_wpi_feature_service.py`. It checks service/layer metadata, field schema, record count, then retrieves the complete dataset in ordered pages (maximum 3,000 records per request; 50,000-record safety cap), validating stable ObjectIDs and saving local JSON/CSV plus a summary. It uses no API key, retries, paid service, database or production code. This is the preferred automation-feasibility test.

## 1. Why this source

UN/LOCODE supplies standardized place identifiers and broad transport functions. The WPI may complement it with more detailed port reference information: port point coordinates, harbor type and size, port approach/depth characteristics, vessel size limits, facilities and services, and an explicit UN/LOCODE cross-reference where populated.

The World Port Index is a **selected reference of major ports and shipping facilities**, not an exhaustive register of every coastal place, berth, terminal or inland freight site. It is maintained for maritime reference. It does not report live cargo volume, vessel positions, congestion, berth availability, port closures or real-time operating status.

The WPI's main potential contribution to SupplySentry2 is a richer static maritime reference layer that can help describe and cross-reference port locations. The experiment must establish whether the current edition has useful, correctly located India records for Chennai, Ennore/Kamarajar and Kattupalli, and whether its port-specific attributes add enough beyond UN/LOCODE and OSM to justify retaining it.

## 2. Official access route and publication format

The selected route is the official NGA Maritime Safety Information download:

- WPI publications/viewer page: [NGA World Port Index](https://msi.nga.mil/Publications/WPI)
- Official current CSV download: [UpdatedPub150.csv](https://msi.nga.mil/api/publications/download?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv)
- Official field guide: [WPI Explanation of Data Fields](https://msi.nga.mil/api/publications/download?key=16920959%2FSFH00000%2FWPI_Explanation_of_Data_Fields.pdf&type=view)

NGA's field guide describes the online viewer as replacing the previous WPI publication edition. It identifies the CSV as the official version of the WPI content and says the online content is updated monthly. The CSV is therefore selected instead of an old third-party archive or an older static shapefile.

The exact live file size, Last-Modified, ETag and content type are **not assumed**. The probe checks these from the live download endpoint before fetching the file. It does not use an archived mirror or substitute an old copy when NGA is unavailable.

**CSV schema note:** NGA's PDF field guide shows a plain-language field label followed by the actual exported CSV name in brackets. For example, WPI Number is `wpinumber`, Main Port Name is `main_port_`, Alternate Port Name is `alternate_`, UN/LOCODE is `unlocode` and Country Code is `countryCode`. Latitude and Longitude retain those exact names. The probe maps the field-guide labels to these real CSV aliases and records the resolved headers in `summary.json`. This avoids treating the PDF's explanatory labels as literal CSV column names.

The direct download route was attempted by the user in run `20261225T070837Z`. The single HEAD preflight returned **HTTP 503** at Step 1/4, before a CSV was downloaded. No data rows were received, so this is an endpoint-availability failure only, not a WPI schema or data-quality failure. It does not establish that the endpoint is permanently unavailable.

NGA also provides its official [World Port Index Viewer](https://fgmod.nga.mil/apps/WPI-Viewer/). An IHO report describing NGA's WPI delivery states that the Viewer can download the complete WPI content as CSV, file geodatabase, shapefile, JSON or GeoPackage. This is the fallback route for the same NGA-maintained WPI dataset, not a third-party mirror. The probe now accepts a CSV exported by the user from that official Viewer and performs the same schema, global/India, crosswalk, coordinate and attribute analysis locally.

For the Viewer-export path, the probe records the local file path, size and SHA-256, but it cannot independently verify the export's origin or retrieve server-side Last-Modified/ETag metadata. The user must confirm that the file was exported from the official NGA Viewer and choose the full dataset, not a map-filtered subset. The direct CSV URL remains documented as a separate retrieval route that can be retried once at a later time if needed.

## 3. What the WPI can contribute

The official field guide includes the following classes of information (actual column labels are validated from the downloaded CSV):

### Identity and location

- World Port Index Number — the publisher's unique port/place identifier; the guide says WPI numbers remain consistent between updates.
- Main Port Name and Alternate Port Name.
- UN/LOCODE, where assigned.
- Country Code.
- Latitude and Longitude.
- Region and water-body context.
- Sailing Directions/publication and nautical chart references.

### Harbor and vessel characteristics

- Harbor size, type and use.
- Shelter afforded.
- Tidal range, entrance width and channel depth.
- Anchorage depth and cargo-pier depth.
- Oil-terminal and LNG-terminal depth.
- Maximum vessel length, beam and draft.

### Facilities, restrictions and services

- Container, wharf, anchorage, oil and LNG terminal facilities.
- Entrance restrictions such as tide, heavy swell, ice and other factors.
- Pilotage, tug assistance and other port services.
- Vessel Traffic Service and Traffic Separation Scheme fields.

The field guide says “Yes”, “No” and “Unknown” are distinct values. **Unknown means information is unavailable; it is not equivalent to No.** The test preserves the provider's raw values. Numeric zeros are also counted separately rather than silently rewritten as missing.

The field guide describes WPI coordinates as the location of the port. They are a port reference point, not a berth polygon, terminal gate, channel geometry or proof of the exact location of every facility in the record.

## Requests-based connectivity diagnostic

The first user-run test of the separate Feature Service used Python's standard-library `urllib.request` and failed at the service-metadata request with Windows `WinError 10054` (remote host forcibly closed the connection). No HTTP status or JSON body was received. The script's local output therefore records a transport failure, not an ArcGIS response.

A smaller diagnostic has now been added using the third-party `requests` library:

`experiments/source-probes/stage-c/probe_nga_wpi_requests.py`

It performs at most four GET requests: service metadata, layer metadata, count-only query and one sample feature. It uses TLS certificate verification, explicit connect/read timeouts, no configured retries, and records status/content type/redirect information and the exact exception if a connection fails. It deliberately does not download the full dataset.

Run from the repository root:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_nga_wpi_requests.py
~~~

If the script reports that `requests` is not installed for Python 3.12, install it for that interpreter with:

~~~powershell
py -3.12 -m pip install requests
~~~

The diagnostic writes only `summary.json` under `data/source-experiments/stage-c/nga-wpi-requests-diagnostic/run_<UTC>/`. Share the terminal output and summary. If the Requests diagnostic succeeds, use the same client approach for a subsequent bounded full-data retrieval test. If it fails with the same reset, compare the error details and network/proxy environment before changing the API strategy.

A separate attempt from the assistant's execution environment also could not resolve `vcps.nga.mil` through DNS. That environment's network restriction is not evidence that the user's Windows connection or NGA's public service is down. The web retrieval interface could read indexed service metadata but could not fetch the live REST response.

## Stage C decision: defer

**Decision: DEFERRED, NOT REJECTED.** Three user-run access attempts failed before any WPI record was retrieved:

| Attempt | Result |
|---|---|
| Official publication CSV endpoint, HEAD preflight (\`20261225T070837Z\`) | HTTP 503 |
| Official ArcGIS Feature Service, Python \`urllib\` (\`20261225T072038Z\`) | Windows \`WinError 10054\`, remote connection forcibly closed |
| Same Feature Service, Python \`requests\` (\`20261225T072742Z\`) | Read timeout after 12 seconds |

These outcomes establish that the selected access paths were not usable from the user's environment during these tests. They do **not** establish that the WPI dataset is poor, that the service is permanently unavailable, or that WPI has no useful India/pilot records. No WPI data, coverage, completeness or field-quality assessment was obtained.

Further retries are paused to avoid spending disproportionate Stage C effort on one static reference source. Keep the probes and documented endpoints for possible later reuse. Revisit WPI only if evaluation of the core sources identifies a concrete need for its port-specific attributes (for example, channel/cargo-pier depth, vessel limits, harbor characteristics, pilotage or VTS) that cannot be met adequately elsewhere.

Proceed to **OurAirports** as the next independent source validation. This decision is a Stage C access-based deferral, not a reversal of the earlier candidate-screening decision and not a source-quality rejection.

## Direct ArcGIS Feature Service test

The official WPI Viewer exposes a separate ArcGIS Feature Service endpoint:

`https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer`

The dedicated probe tests this service directly rather than relying on the publication CSV download URL. It performs:

1. Service metadata request and layer discovery.
2. Layer schema, ObjectID, geometry and query-capability inspection.
3. A count-only query.
4. Complete ordered retrieval in pages of at most 3,000 records, subject to a 50,000-record safety cap.
5. ObjectID completeness/uniqueness checks.
6. Local JSON and CSV output with SHA-256 for the retrieved JSON.

Run from the repository root:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_nga_wpi_feature_service.py
~~~

Expected outputs are under `data/source-experiments/stage-c/nga-wpi-feature-service/run_<UTC>/`: `summary.json`, `features.json`, and `features.csv`. Share the terminal output and `summary.json`; share `features.csv` only if requested for deeper content analysis. Do not commit raw service output.

This probe is deliberately a feasibility test, not a production connector. A successful query proves technical access only. Before automation approval, also review service update cadence, request limits, data attribution/reuse rights, and whether full-dataset polling is preferable to incremental queries. The probe does not assume the service supports change tracking.

## 4. Rights, attribution and disclaimer

NGA/ArcGIS item metadata describes the WPI port data as **public domain**. The probe retains the source name, download URL, retrieval time and SHA-256. Include NGA attribution in research materials and retain the source disclaimer.

The NGA metadata states that reproduction of NGA/NIMA/DMA products is not approved, authorized or endorsed by the U.S. Government, and that the government/NGA accepts no liability for accuracy or quality of the reproduction or use. This is not a warranty that individual fields are current, complete or operationally verified.

The source is therefore suitable for local non-commercial academic feasibility testing without creating an account or obtaining editing access. This test does not grant permission to imply NGA endorsement or treat WPI data as a substitute for current official charts, Sailing Directions, Notices to Mariners or port-authority operational data.

## 5. One consolidated local test batch

A single Python 3.12 standard-library probe has been added:

\`experiments/source-probes/stage-c/probe_nga_world_port_index.py\`

It does not require an API key, free account, paid subscription or editor role. It does not access an authenticated editor service and does not modify PostgreSQL, production connectors, agents, frontend files or other application code.

### F1 — official download access and metadata

The first direct-endpoint attempt returned HTTP 503 during the HEAD preflight. Do not repeatedly retry it. When the publication endpoint is unavailable, use the official [NGA WPI Viewer](https://fgmod.nga.mil/apps/WPI-Viewer/). In the Viewer, open the **WPI Data Download** tool, set **File Format** to **CSV**, leave the filter and area-of-interest options unused so the full dataset is exported, and start the download. The Viewer is a public, view-only application with download functions; CSV is one of its supported output formats. Then run:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_nga_world_port_index.py --input-csv "$HOME\Downloads\UpdatedPub150.csv"
~~~

Replace the sample path with the actual local file. The new `--input-csv` mode makes no network requests; it records file size and SHA-256 and runs the same CSV analysis. It does not independently verify that the file originated from NGA, so confirm the export source in the browser. In this mode, direct publication-endpoint availability remains unresolved.


**Direct-download procedure (only when the publication endpoint is responding):**

**Direct-download procedure (only when the publication endpoint is responding):**

1. HEAD the official \`UpdatedPub150.csv\` endpoint once.
2. Record HTTP status, content type, Content-Length, Content-Disposition, Last-Modified, ETag and final URL where exposed.
3. Enforce a 50 MB file safety cap.
4. Confirm disk space before download.
5. Ask the user to type the exact word \`DOWNLOAD\` before one GET.

No automatic retries are made. HTTP 401/403/429 are stop conditions. If HEAD is unsupported, the probe applies a conservative disk reserve and keeps the GET bounded by the 50 MB safety cap.

### F2 — file integrity and CSV structure

- Load the downloaded or user-supplied Viewer-export CSV. The direct mode downloads once with a bounded timeout; local mode makes no network requests.
- Record actual bytes, duration and SHA-256.
- Decode UTF-8 with BOM support, or Windows-1252 if the file requires it.
- Validate that the CSV has a header row and the required fields: WPI Number, Main Port Name, UN/LOCODE, Country Code, Latitude and Longitude.
- Record the total number of columns, exact header names, row counts and row field-count distribution.
- Detect rows containing extra CSV fields rather than silently ignoring them.

The probe does not hard-code a fixed column count. NGA can extend the schema; the required fields and actual optional columns are reported separately.

### F3 — global and India data quality

Report:
- global records and country-code/country-name distributions;
- blank WPI IDs and UN/LOCODE values;
- actual CSV header names and successful mapping from the official field-guide labels to the compact downloaded aliases;
- repeated WPI numbers and repeated UN/LOCODE values;
- valid, missing, nonnumeric/non-finite, out-of-range and zero/zero coordinates;
- available attribute columns and field coverage.

Filter India records using the WPI Country Code (GENC) and Country Name fields where present. Report India row count, unique WPI numbers, unique UN/LOCODEs, coordinate completeness, duplicate identifiers, and India distributions for the selected harbor/facility/restriction fields.

Country Code is identified by the WPI field guide as GENC-based. Do not assume every country code is directly interchangeable with ISO values without validation.

### F4 — pilot location search and UN/LOCODE crosswalk

Search India main/alternate port names and WPI UN/LOCODE values for:
- Chennai / Madras;
- Ennore / Ennur / Kamarajar;
- Kattupalli;
- Royapuram;
- Jawaharlal Nehru Port / Nhava Sheva / JNPT;
- Haldia;
- Tuticorin / Thoothukudi;
- Kochi / Cochin;
- Visakhapatnam / Vizag;
- Mumbai and Kolkata.

Also check the pilot UN/LOCODE candidates established in the completed UN/LOCODE experiment: \`INMAA\`, \`INENR\`, \`INKAT\`, \`INKTP\`, \`INNSA\`, \`INHAL\` and \`INRYP\`.

A name match is a candidate only. A shared city name does not make two records the same port. A matched UN/LOCODE is a crosswalk signal, but still needs its name, country, coordinates and identifiers reviewed. Report multiple WPI rows sharing a UN/LOCODE instead of silently merging them.

### F5 — coordinates and port attribute usefulness

- Parse Latitude/Longitude as numeric decimal coordinates; validate latitude/longitude ranges.
- Count missing, nonnumeric, out-of-range and (0,0) values separately.
- Calculate approximate straight-line distance from each India WPI point to the two pilot port reference coordinates.
- Identify the nearest India WPI point to Chennai and Kamarajar.
- For candidate matches, preserve selected harbor type/size/use, channel and anchorage depths, cargo-pier depth, maximum vessel dimensions, container/oil/LNG facilities, entrance restrictions, pilotage and VTS/TSS values where those columns exist.
- Report attribute completeness and observed value categories, including tidal range and entrance width. Preserve Unknown, blank and zero distinctly.

The distances are screening measures, not entrance or berth distances. Depths and vessel limits are reference attributes, not a live guarantee of safe draft, tide, channel clearance or current navigability. They must not be treated as operational authorization for a vessel movement.

### F6 — local outputs

The probe writes under:

\`data/source-experiments/stage-c/nga-world-port-index/run_<UTC>/\`

- \`summary.json\` — access metadata, integrity, schema, global/India counts, duplicate and coordinate diagnostics, India crosswalk/search candidates and selected attribute distributions.
- \`india_wpi_candidates.csv\` — India rows matched by pilot names or the selected UN/LOCODE crosswalk list, with selected reference attributes and distance calculations.
- \`india_attribute_coverage.csv\` — field population and observed value counts for selected WPI attributes.
- \`schema_anomalies_sample.csv\` — bounded sample of structural/coordinate anomalies.
- \`UpdatedPub150.csv\` — the downloaded source file in direct mode. With \`--input-csv\`, the source file stays at the path supplied by the user and is not copied into the run folder.

All outputs remain local and are excluded from Git. Do not commit or upload the CSV.

## 6. Commands

No installation step is required. Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_nga_world_port_index.py
~~~

Optional external-drive output (replace the example path with the actual mounted drive):

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_nga_world_port_index.py --output-dir "E:\SupplySentry2-StageC\nga-world-port-index"
~~~

The script checks the live file size and available disk space, then asks for \`DOWNLOAD\`. Docker and PostgreSQL are not required. No installation or credentials are required.

## 7. Review and disposition criteria

- **Access/integrity pass:** the official endpoint responds, the file downloads within the safety cap, SHA-256 is recorded and the CSV parses.
- **Schema pass:** key fields exist and row structure is consistent; unexpected fields or format changes are reported.
- **India coverage pass:** India port rows and useful names/coordinates can be identified without filtering out relevant records because of a country-code assumption.
- **Crosswalk usefulness:** WPI UN/LOCODE values match meaningful India entries, including pilot candidates, with no unresolved high-impact duplication.
- **Port-attribute usefulness:** WPI adds material port-specific attributes (for example, harbor characteristics, depths, vessel limits, facilities or approach restrictions) beyond UN/LOCODE and OSM.
- **Conditional:** source parses, but pilot locations, coordinates, key attributes or identifiers are incomplete, duplicate or semantically uncertain.
- **Fail for the intended role:** official access fails, schema is unusable, or WPI contributes no reliable port-reference information for the pilot.

Do not retain WPI merely because it contains many columns. Stage D should quantify what it adds to the existing location and infrastructure references. No production integration approval is granted by this test.

## 8. Explicit non-goals

This batch does not test:
- live vessel traffic, arrivals/departures, cargo throughput, berth occupancy or congestion;
- port closures, current channel depth, dredging, tide windows or operational restrictions;
- terminal polygons, berth-level coordinates or gate-level geometry;
- vessel-routing or port-call planning;
- authenticated WPI editing, data maintenance requests or account creation;
- comparison against current nautical charts or port-authority operating notices;
- a production database, port API, dashboard or monitoring connector.

## 9. Official references

- [NGA World Port Index (Pub. 150)](https://msi.nga.mil/Publications/WPI)
- [Official WPI CSV download](https://msi.nga.mil/api/publications/download?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv)
- [WPI Explanation of Data Fields](https://msi.nga.mil/api/publications/download?key=16920959%2FSFH00000%2FWPI_Explanation_of_Data_Fields.pdf&type=view)
- [NGA WPI Web Applications FAQ](https://msi.nga.mil/api/publications/download?key=16920959%2FSFH00000%2FWPIFAQ.pdf&type=view)
- [NGA World Port Index viewer metadata and public-domain statement](https://www.arcgis.com/home/item.html?id=b04b76b94059436e93757c301c10026c)
