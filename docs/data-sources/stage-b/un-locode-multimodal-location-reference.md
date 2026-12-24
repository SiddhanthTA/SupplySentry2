# Stage B source assessment — UN/LOCODE multimodal trade and transport location reference

**Research date:** 2026-12-24  
**Project branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_VERIFIED; archive download, country-specific record checks and licence clarification remain pending.  
**Source role:** Shared geographic/reference data — standard location identifiers for maritime, rail, road, air, inland waterway and multimodal trade locations.

## 1. What UN/LOCODE is

UN/LOCODE means the United Nations Code for Trade and Transport Locations. It is maintained by UNECE through UN/CEFACT. It is a five-character code that identifies geographic places used in international trade and transport.

The current UNECE page reports more than **103,034 locations in 249 countries and territories**. The code system covers places such as:
- seaports and maritime ports;
- rail locations, including freight terminals and train stations (but excluding passenger-only terminal function under the Recommendation);
- road-connected trade/transport locations;
- airports used for cargo air traffic;
- inland clearance depots, dry ports, container depots and inland freight terminals;
- inland-waterway ports;
- other fixed transport installations.

This is a **reference dataset**, not a real-time event feed, map-routing engine, traffic source or vessel/aircraft tracking source.

Its main value for SupplySentry2 is matching location information from multiple operational providers. A port may appear in one provider's payload as a name, in another as a UN/LOCODE, and in a third with a country code. UN/LOCODE gives a common trade-location code that can help standardise those records.

## 2. Official sources and downloads

- UNECE UN/LOCODE overview: https://unece.org/trade/uncefact/unlocode
- Current dedicated UN/LOCODE site: https://unlocode.unece.org/
- Publications/download page: https://unlocode.unece.org/publications/
- Data attributes / file format: https://unlocode.unece.org/docs/data-attributes/
- Recommendation No. 16: https://unlocode.unece.org/recommendation16/
- Terms and conditions: https://unlocode.unece.org/terms/
- Official pre-release archive URL: https://unlocode.unece.org/downloads/unlocode-latest.zip
- UNECE codes-for-trade downloads: https://unece.org/trade/cefact/UNLOCODE-Download

The publication page currently distinguishes:
- **Production official release:** the page lists UN/LOCODE 2025-1, published January 2025.
- **Pre-Release:** a continuously updated approved-code working version, last updated 2026-11-05 when checked.

The pre-release may contain more recent additions or changes than the official production release, but the page warns that pre-release material may change before formal publication. For a stable baseline, use an official release; for latest available codes, evaluate the pre-release separately and preserve its download date/version.

## 3. Access method and authentication

UN/LOCODE is supplied primarily as a downloadable reference publication:
- official release archive;
- country/territory location listings;
- CSV, TXT and Microsoft Access formats;
- SKOS vocabulary in Turtle format.

The new site also offers an online searchable directory and a data-maintenance request process.

**No public REST API, API-key process, OAuth flow, public query quota or developer API specification was found in the official material reviewed.** Do not describe UN/LOCODE as a live API. The intended programmatic pattern is to download a versioned snapshot and load it into a local reference table, then refresh when a new official/pre-release dataset is published.

The official downloadable release does not require an API key or subscription in the reviewed publication documentation. This is a public download, not a paid API plan.

## 4. Data formats and record structure

The current site documents:
- CSV;
- TXT;
- Microsoft Access database;
- SKOS vocabulary in Turtle (linked-data format).

The online directory shows 11 columns. The downloadable data files split the five-character UN/LOCODE into separate Country and Location fields, so they contain 12 fields per location record.

The published file columns are:
1. Change — one-character change indicator;
2. Country — ISO 3166-1 alpha-2 country code;
3. Location — three-character place code;
4. Name — official location name;
5. NameWoDiacritics — name without diacritics;
6. SubDiv — ISO 3166-2 subdivision code;
7. Function — eight-character positional string describing available functions;
8. Status — two-character status;
9. Date — year/month of the last change (YYMM);
10. IATA — IATA code where it differs from the location code;
11. Coordinates — compact degrees/minutes coordinate string;
12. Remarks — free-text remarks, sometimes tagged.

A five-character code is formed from two-character country code + three-character location code (example pattern: INMAA). The website may display it with a space for readability, such as IN MAA; the space is not part of the code.

### Function codes

The eight-character Function string records the presence of transport/location functions. Important positions are:

| Code position/value | Meaning |
|---|---|
| 1 | Maritime / seaport |
| 2 | Rail transport |
| 3 | Road transport |
| 4 | Air transport / airport |
| 5 | International mail processing centre |
| 6 | Multimodal transport facility (e.g., ICD, dry port, container depot, inland freight terminal) |
| 7 | Fixed transport installation |
| 8 | Inland waterway |

Each location can have multiple functions. A hyphen in a position means that function is not recorded. The eight-character field is therefore a compact set of flags, not a single transport-mode label.

### Status codes and changes

Current status examples:
- AM: approved by the UN/LOCODE maintenance team;
- RL: recognised location, but its relevance to international trade is not confirmed;
- RQ: request under consideration; should not be used for international electronic communication until validated;
- XX: marked for removal in the next issue.

The Change field records additions, changes, name changes and removal indicators. Preserve these values and map them from Recommendation 16 rather than discarding them.

## 5. Coordinates and geographic precision — important limitation

The published Coordinates field is not decimal latitude/longitude. It is formatted as:
- latitude: two degree digits + two minute digits + N/S;
- a space;
- longitude: three degree digits + two minute digits + E/W.

There are no seconds or decimal fractions. The resolution is one minute of arc, which the official documentation describes as approximately **1.8 km**. It locates the administrative/economic location at a general reference level, not the exact gate, berth, terminal entrance, rail yard or airport cargo apron.

The maintenance system stores contributor-submitted decimal coordinates internally, but the official downloadable release formats (CSV, TXT, MS Access and SKOS) do **not** include those decimal coordinates.

Consequently:
- do not use UN/LOCODE coordinates for precise route matching or turn-by-turn geospatial calculations;
- do not assume each airport, railway station or terminal receives its own separate UN/LOCODE;
- for exact facility coordinates, combine UN/LOCODE with a more detailed source such as NGA World Port Index, OurAirports, OSM or an official port/airport registry;
- preserve the published coordinate string as well as any converted approximate decimal point.

## 6. Geographic coverage and modal coverage

- Official page claim: more than 103,034 locations across 249 countries/territories.
- Global trade/transport location coverage, not uniform coverage of every terminal or road segment.
- Maritime: sea ports.
- Rail: locations with railway terminals such as cargo terminals or train stations, excluding passenger-terminal-only locations under the Recommendation.
- Road: locations connected to other locations by roads; this does not provide a road-network graph or live road restrictions.
- Air: airports with permanent facilities for loading/unloading cargo-moving aircraft.
- Multimodal: ICDs, dry ports, container depots and inland freight terminals.
- Inland waterways: river and lake ports.

The Recommendation clarifies that UN/LOCODE identifies a city/town or administrative/economic area. A specific terminal or facility inside that location may be a child code maintained by another organisation. This matters for granular logistics tracking.

## 7. Update frequency and history

- The official production release is described as biannual; the current publication page lists 2025-1, January 2025.
- UNECE states that release cut-off dates are 31 March and 30 September.
- The pre-release is continuously updated as codes are approved; its page showed last update 2026-11-05 at the time of this research.
- No REST API update interval, webhook or streaming change feed is documented.
- Version-to-version comparison should use the Change indicator, Date field and preserved release snapshots.

There is a notable freshness distinction: as of 2026-12-24, the site showed a formal production release from January 2025 but a pre-release updated November 2026. The pre-release is potentially more current, but may change before official release. Use it only if the project deliberately accepts provisional-code risk and pins a dated copy.

## 8. Usage limits, cost and access constraints

- The official publication and pre-release are available as downloadable files without a published subscription or per-request charge.
- No API exists in the reviewed documentation, so there is no API QPS, requests-per-minute or monthly API quota to report.
- The practical constraints are download availability, release size, file format and refresh frequency. The exact archive size was not established in this pass; inspect the actual download before importing.
- Public download availability does not imply unlimited rights to redistribute or publish the data in another compiled dataset.

## 9. Licensing and redistribution — unresolved issue

There is a material ambiguity in the official material:

1. The UN/LOCODE site's Terms say users may download/copy site materials for **personal, non-commercial use**, with no right to resell, redistribute, compile or create derivative works, unless more specific restrictions apply.
2. The same Terms page footer says **all UN/CEFACT standards are free to use under CC BY 4.0**.
3. Recommendation 16 says updated UN/LOCODE directories are published on the UNECE website free of charge.
4. The public datasets/un-locode GitHub mirror explicitly reports that it could not establish whether the CC BY 4.0 footer applies to the actual UN/LOCODE code-list data. Its own repository/data-preparation scripts licence does not automatically cover the underlying UNECE data.

These statements do not clearly answer whether SupplySentry2 may permanently store the full code list in PostgreSQL, expose derived location matches through a public demo, redistribute a modified code list or use the dataset commercially.

Do not treat "free download" as equivalent to "open data with unrestricted reuse." Before publishing a project that embeds the data or exposes derived lists, ask UNECE for written clarification on the data-specific licence and permitted storage/redistribution. Always attribute UNECE as the source.

## 10. Reliability, quality and limitations

### Strengths
- internationally standardised five-character location identifier;
- maintained through national focal points and UNECE/UN/CEFACT process;
- explicit multi-function flags for sea, rail, road, air, multimodal and inland-waterway modes;
- status and change indicators;
- country and administrative subdivision fields;
- names with and without diacritics;
- global coverage useful for provider-to-provider joins.

### Limitations and risks
- UN/LOCODE identifies an area/location, not necessarily a precise facility.
- Coordinates are coarse (one minute of arc, approximately 1.8 km), and are not decimal in the public download.
- Missing/incorrect coordinates or incomplete function declarations may exist; new and modified records require coordinates, but that does not guarantee all legacy entries have equally precise geometry.
- The UN/CEFACT Recommendation says the Secretariat has no means to verify every data item and seeks validation by national authorities; statuses must be respected.
- RQ entries must not be used as validated operational codes; XX entries are scheduled for removal.
- Location function 3 means the location is connected to roads, not that a particular road freight terminal is present.
- Function 2 includes railway cargo terminals/stations but does not represent real-time train service or train movement.
- Function 4 is about airports supporting cargo air traffic; it does not provide flights or schedules.
- Function 1 identifies a maritime port within the location, not port operating status, capacity or congestion.
- Child codes for individual terminals are separately maintained and may not be complete in UN/LOCODE itself.

## 11. Complementarity within SupplySentry2

Potential contribution:
- common identifiers for ports, airports, rail locations, road-connected trade locations and multimodal terminals;
- matching provider-specific location names/IDs to a standard country/location code;
- filtering locations by available transport function;
- attaching country/subdivision attributes to operational events;
- linking maritime/rail/road/air event sources to common trade-location concepts.

It complements:
- TomTom/HERE road incidents, by supplying location codes rather than road geometry;
- railway operational sources, by normalising station/terminal locations where matching codes exist;
- FlightAware/Cirium/AAI, by providing standard airport-related trade-location context;
- PortWatch/IMD/AIS, by supplying port/area codes and names;
- OSM/NGA WPI/OurAirports, which provide more detailed spatial geometry but different feature coverage and semantics.

It does **not** replace:
- road network data (OSM/Geofabrik);
- exact port coordinates (World Port Index or authoritative port data);
- exact airport/runway reference data (OurAirports or official aeronautical data);
- live traffic, train or flight feeds.

## 12. Practical testing status and download check for Stage C

**Completed in this assessment:**
- reviewed UNECE's current overview and location-count claim;
- reviewed current publication page and confirmed production 2025-1 plus the 2026-11-05 pre-release update;
- reviewed official Recommendation 16 for location identity, transport function and status semantics;
- reviewed file formats and data attributes;
- reviewed coordinate precision and confirmed decimal coordinates are not in the published release;
- reviewed the UN/LOCODE site terms and identified the reuse ambiguity.

**Not completed:**
- no release archive downloaded or opened in this assessment;
- no CSV row count or India-specific record extraction;
- no completeness/duplicate/coordinate/status data-quality test;
- no comparison with PortWatch, NGA WPI, AAI or rail-provider IDs;
- no API call (no public API was documented);
- no written licence clarification from UNECE.

### Suggested PowerShell download/inspection commands for Stage C

This only downloads the versioned public archive; it does not call an API or modify the project repository.

    $url = "https://unlocode.unece.org/downloads/unlocode-latest.zip"
    $zip = Join-Path $env:TEMP "unlocode-latest.zip"
    $dest = Join-Path $env:TEMP "unlocode-inspect"

    Invoke-WebRequest -Uri $url -OutFile $zip
    Get-Item $zip | Select-Object Name, Length, LastWriteTime

    if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
    Expand-Archive -Path $zip -DestinationPath $dest -Force

    Get-ChildItem $dest -Recurse |
      Select-Object FullName, Length

    # Locate CSV files and inspect their first rows without loading the full dataset:
    Get-ChildItem $dest -Recurse -Filter "*.csv" | ForEach-Object {
      Write-Host "`n--- $($_.Name) ---"
      Get-Content $_.FullName -TotalCount 5
    }

When we reach Stage C, a small Python requests + zipfile + csv probe can count records and inspect selected Indian locations without importing the whole file into PostgreSQL.

## 13. Provisional assessment

**Provisional fit: very useful cross-modal reference dataset; licence ambiguity and coarse coordinates require care; not an operational event source.**

Why it merits inclusion in the reference-data comparison:
- one standard for maritime, rail, road, air, multimodal and inland-waterway trade locations;
- large global location coverage;
- easy static-file ingestion (CSV/TXT/MS Access/SKOS);
- no API key or paid API subscription observed;
- supports entity matching across otherwise unrelated providers.

Why it should not be overused:
- no real-time event data;
- no precise terminal coordinates or road/rail network geometry;
- official production release lags the continuously updated pre-release;
- licence wording is ambiguous for redistribution/compiled derivative databases;
- statuses and function semantics require careful filtering.

**Stage B disposition:** retain as a high-priority cross-modal reference-data candidate, subject to licence clarification and Stage C checks for the Indian locations and provider IDs that matter. It could help sources complement each other by making their locations joinable, but it cannot itself detect a disruption.
