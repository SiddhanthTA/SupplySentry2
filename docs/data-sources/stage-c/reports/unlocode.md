# Stage C — UN/LOCODE Feasibility Test Report

**Research date:** 2026-12-25  
**Branch:** \`phase-2/source-feasibility\`  
**Source:** United Nations Code for Trade and Transport Locations (UN/LOCODE), maintained by UNECE / UN/CEFACT  
**Source role:** Multimodal location identifiers and cross-source location reference  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Status:** **USER-RUN BOUNDED TECHNICAL AND DATA-QUALITY SCREEN COMPLETE; CONDITIONAL PASS FOR LOCATION REFERENCE; RIGHTS SCOPE UNRESOLVED**

## 1. Why this source

UN/LOCODE is a five-character location code: a two-character ISO country element followed by a three-character location element. It is used to identify named geographic places involved in international trade and transport. It can help SupplySentry2 standardise place references across port, cargo, trade, airport and other transport datasets.

It is a **location reference**, not an operational event feed, vessel feed, road graph, flight-status feed, terminal directory or precise geocoder. The code generally identifies a city, town or other trade-related location. A location may have several transport functions, but that does not make each terminal inside it a separate UN/LOCODE.

This source is being tested for one narrow role: stable location identifiers, transport-function indicators, names, subdivisions, status and approximate coordinates that can support cross-source matching.

## 2. Current publication choice

The official [UNECE UN/LOCODE Publications page](https://unlocode.unece.org/publications/) distinguishes:

- **Production:** official release for production use. The page currently identifies **2025-1** as the latest official production publication.
- **Pre-Release:** latest development version with recently added codes. It may change before an official release. The page showed **Last updated: November 5, 2026** when checked on 2026-12-25 and describes it as the latest codes approved by the maintenance team for use before the next biannual publication.

The probe selects the official UNECE **latest pre-release ZIP** for this feasibility screen because the official production edition shown on the page is older. The pre-release is a rolling snapshot, not a numbered stable production edition. The script records the publication page text, retrieval timestamp, archive size and SHA-256 so that this exact test input can be identified. Do not compare results from different pre-release dates as though they were the same edition.

The latest production edition remains the appropriate stable reference for an eventual production decision unless UNECE publishes a newer official edition. The probe does not silently relabel the pre-release as a production release.

## 3. Published schema and interpretation rules

The official [Data Attributes guide](https://unlocode.unece.org/docs/data-attributes/) describes 12 fields in downloadable CSV/TXT files:

1. \`Change\`
2. \`Country\`
3. \`Location\`
4. \`Name\`
5. \`NameWoDiacritics\`
6. \`SubDiv\`
7. \`Function\`
8. \`Status\`
9. \`Date\`
10. \`IATA\`
11. \`Coordinates\`
12. \`Remarks\`

The country and location elements form the five-character code when concatenated. Codes and function strings must be treated as text, not numeric values. A location element can contain letters and digits; leading or embedded characters must be preserved.

### Function

The published \`Function\` is an eight-position string. The positions describe functions at the coded location:

| Position | Indicator | Meaning |
|---:|---|---|
| 1 | 1 | Maritime port |
| 2 | 2 | Rail transport |
| 3 | 3 | Road transport |
| 4 | 4 | Air transport |
| 5 | 5 | International mail processing |
| 6 | 6 | Multimodal facility, such as an inland clearance depot |
| 7 | 7 | Fixed transport installation |
| 8 | 8 | Inland water transport |

The code \`B\` is a legacy border indicator in the eighth position. The first position also supports special values such as \`0\` and \`A\` under the Recommendation. A hyphen means that the corresponding function is not indicated.

**Critical interpretation:** Recommendation 16 says function \`1\` means a maritime port exists within the boundaries of the coded location. It does not mean the UN/LOCODE denotes only that port. Specific terminals or container depots inside the location should be described by child codes or another appropriate facility reference. Do not treat a matching city row as proof that Chennai Port or Kamarajar Port has a dedicated individual code.

### Status and change indicators

The status field indicates the position of an entry in the maintenance/approval process. Current statuses include \`AM\` (approved by the UN/LOCODE maintenance team), \`RL\` (recognised location, but trade relevance not confirmed), \`RQ\` (request under consideration; the Recommendation says it should not yet be used in international electronic communication), and \`XX\` (marked for removal from the next issue). Legacy status codes may remain in the published data.

The \`Change\` field identifies additions or amendments relative to a previous publication. Repeated country/location keys must therefore be reviewed together with \`Change\`, \`Date\` and name values. The test reports duplicates; it does not silently discard historical/reference rows.

### Coordinates and date

- \`Coordinates\` are a compact degrees-and-minutes string, latitude first and longitude second (for example, \`4230N 00131E\`). The probe parses this to decimal degrees for approximate distance checks.
- The published coordinate has one-minute resolution, roughly 1.8 km. It is a location reference, not a precise terminal gate or berth coordinate.
- \`Date\` is \`YYMM\`, year and month only. It does not provide a full timestamp or publication time.
- The \`IATA\` field is populated only where the IATA code differs from the location element.

## 4. Licence and terms gate — unresolved

The UNECE publications page footer states that UN/CEFACT standards are free to use under **CC BY 4.0**. However, the same site's [Terms and Conditions](https://unlocode.unece.org/terms/) describe general site materials as available for personal, non-commercial downloading/copying and restrict resale, redistribution and compilation/derivative works unless a more specific restriction or permission applies.

The publication page does not make the application of the CC BY 4.0 statement to every field of the raw downloadable location dataset sufficiently explicit to resolve this apparent scope tension. The official terms must not be silently interpreted in whichever direction is convenient.

For this feasibility experiment:
- the user downloads the official ZIP only after an explicit console confirmation;
- the archive, matched rows and summary remain local and outside Git;
- no raw data or derived output is redistributed;
- no production database, public dashboard, commercial use or downstream redistribution is approved.

Before integration, obtain a clear interpretation or written permission from UNECE/UN/CEFACT covering the intended use: automated retrieval, local/persistent storage, matching/derived analysis, dashboard display, and redistribution or publication of derived datasets. This report is not legal advice.

## 5. One consolidated local test batch

A single standard-library Python probe has been added:

\`experiments/source-probes/stage-c/probe_unlocode.py\`

It requires Python 3.12 but no third-party package, API key, account or paid access. It does not read or write PostgreSQL and does not change production code, agents or frontend files.

### F1 — Official publication and access

1. GET the official publications page once.
2. Capture the page hash and extract the currently displayed production edition and pre-release update text.
3. HEAD the official latest pre-release ZIP once to record content type, content length, Last-Modified and ETag where available.
4. Check the live size against a 100 MB safety cap and check available disk space.
5. Ask the user to type the exact word \`DOWNLOAD\` before issuing one ZIP GET.

No retries are made. HTTP 401/403/429 are stop conditions. If HEAD is unsupported, the bounded GET remains subject to the 100 MB cap and disk preflight.

### F2 — Archive integrity and contents

- Record downloaded bytes, duration and SHA-256.
- Verify ZIP CRCs with \`ZipFile.testzip()\`.
- Record archive member names, compressed and uncompressed sizes.
- Enforce an uncompressed-size safety cap to avoid extracting an unexpectedly large archive.
- Identify the official code-list CSV part files. The probe reads only the code-list CSV members; it does not need to process the Access database.
- Do not extract or commit the whole archive.

### F3 — Global schema and record checks

Parse all code-list CSV parts while preserving text values and blank fields. Detect the file encoding from UTF-8 (with BOM support) or Windows-1252, report the chosen encoding, identify optional header rows, and report row field counts.

Audit:
- total parsed records and counts by country;
- code shape (two-character country + three-character location element);
- eight-position function string and allowed positional indicators;
- detect a possible release-file defect in which the Function and Status columns are reversed, normalize the interpreted values for analysis, and preserve the original source-column values in matched-row output;
- count country-heading/support rows with no location code separately from actual location rows and malformed rows;
- known/current and legacy status values;
- change indicators;
- optional IATA field shape (three letters when present) and whether a location has any function marked;
- \`YYMM\` date shape and month range;
- coordinate format, parsing and coordinate range;
- country/location key repetitions and exact duplicate record candidates.

The probe does not assume that a country/location pair is always unique. It preserves all rows for later interpretation and reports duplicates rather than silently deleting them.

### F4 — India and pilot-area coverage

Filter country \`IN\` and report:
- total India records and unique country/location keys;
- subdivision counts (for example, the Tamil Nadu subdivision where present);
- function-position counts;
- status and change-indicator distributions;
- populated, parseable and invalid coordinate counts.

Search India location names and their no-diacritics forms for candidate terms covering Chennai/Madras, Ennore/Kamarajar, Kattupalli, Tuticorin/Thoothukudi, Cochin/Kochi, Mumbai/JNPT/Nhava Sheva, Visakhapatnam/Vizag, Kolkata/Haldia, Bengaluru/Bangalore, Delhi and Hyderabad.

The keyword search is intentionally a candidate search, not proof that each matched row is the port, terminal or airport itself. The CSV reports function, status, subdivision, code, date, IATA and raw/parsed coordinates for manual review.

### F5 — Approximate coordinate comparison

For every India record with parseable coordinates, calculate the nearest coded location to the Chennai Port and Kamarajar Port reference coordinates. Also include approximate distances for the selected name-match rows in the CSV. These are screening distances only. UN/LOCODE coordinates have one-minute resolution; do not use them to infer a gate, berth, terminal entrance or exact facility boundary.

### F6 — Local outputs

The probe writes under \`data/source-experiments/stage-c/unlocode/run_<UTC>/\`:

- \`summary.json\` — publication metadata, download/hash/ZIP integrity, parsed global and India statistics, validation findings and limitations;
- \`india_location_matches.csv\` — candidate India records matched by the chosen place-name groups;
- \`india_status_counts.csv\`;
- \`india_change_counts.csv\`;
- \`india_subdivision_counts.csv\`;
- \`india_function_position_counts.csv\`;
- \`schema_anomalies_sample.csv\` — bounded sample of malformed rows, if any;
- \`unlocode-latest.zip\` — local source archive.

All files are local experiment evidence and are excluded from Git. Do not upload the archive or CSV outputs to the repository.

## 6. Commands

No installation step is required. From the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_unlocode.py
~~~

Optional external-drive output (replace the example path with the actual mounted drive):

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_unlocode.py --output-dir "E:\SupplySentry2-StageC\unlocode"
~~~

The script checks available space and asks for \`DOWNLOAD\` before retrieving the ZIP. Declining the prompt records a preflight-only result.

## 7. Review and disposition criteria

- **Technical access pass:** the official publication page and current pre-release route are reachable, and the archive downloads within the size guard.
- **Integrity pass:** archive size is consistent with preflight where known, SHA-256 is recorded and ZIP CRC validation passes.
- **Parsing pass:** the recognised CSV parts parse with clear row structure; unexpected field counts or encoding errors are recorded.
- **Schema pass:** code, function, status, change, date and coordinate fields are checked without coercing codes into numbers or silently dropping records.
- **Pilot reference usefulness:** relevant India names/codes can be identified; the function indicators and subdivisions help distinguish locations and roles.
- **Conditional:** meaningful candidate rows exist, but duplicate/change states, missing coordinates, location granularity or licence terms constrain the use.
- **Fail for the intended role:** no usable India records or the relevant locations/functions cannot be identified after a reasonable bounded check.

A source can pass technical parsing and still be unsuitable for exact port/terminal mapping or public use. No source is approved for production integration by this test.

## 8. Explicit non-goals

This batch does not test:
- live port activity, vessel positions, cargo movements, road traffic or flight status;
- terminal gates, berths, warehouses or container-yard polygons;
- precise geocoding or route calculation;
- daily change-feed application or automated update operations;
- authoritative validation of every India entry;
- production database design, a public location API or a dashboard;
- rights for redistribution, commercial use or public display.

## 9. Official references

- [UNECE UN/LOCODE Publications](https://unlocode.unece.org/publications/)
- [UNECE UN/LOCODE Data Attributes](https://unlocode.unece.org/docs/data-attributes/)
- [UNECE Recommendation No. 16](https://unlocode.unece.org/recommendation16/)
- [UNECE UN/LOCODE Terms and Conditions](https://unlocode.unece.org/terms/)
- [UNECE UN/LOCODE overview](https://unece.org/trade/uncefact/unlocode)


## 10. User-run results — 2026-12-25

**Run ID:** \`20261225T064619Z\`  
**Probe version:** \`1.0.0\`  
**Outcome reported by probe:** \`ARCHIVE_VERIFIED_AND_CODE_LISTS_PARSED\`  
**Total duration:** 16.931 seconds

### F1/F2 — access and archive integrity: PASS

- The official publications page returned HTTP 200 (11,337 bytes). The page text showed the official production edition as **2025-1** and the pre-release last-updated text as **November 5, 2026**.
- The probe's \`production_edition_text\` field was null because its regular expression expected the spelling “UN/LOCODE Publication”, while the page's visible text says “UNLOCODE Publication”. The captured page excerpt nevertheless contains “UNLOCODE Publication - 2025-1”. This was a metadata extraction bug, not a provider or download failure; the probe regex has since been corrected.
- The archive HEAD returned HTTP 200, ZIP content type and a length of 13,257,712 bytes.
- The archive downloaded in 7.237 seconds. Download size matched the preflight Content-Length. SHA-256: \`387e0d18c574bc9114b525fc0315870ba8df32533861c695666f0f05ad3cd0bb\`.
- ZIP CRC validation passed. The archive inventory contained three code-list CSV parts, plus the Access database, text, XML/RDF and subdivision reference files. The three CSV code-list parts were all decoded as UTF-8 with BOM support.
- All 116,476 location rows parsed across the three CSV parts (54,895 + 27,664 + 33,917). Every nonempty code-list row had the expected 12 fields. The 249 country-header rows and 52 non-location support rows were counted separately from location records.

### F3 — global schema and data-quality findings

- **Code shape:** three records failed the published location-code rule because their three-character location element included the digit zero: \`DE 9B0\`, \`DE B90\` and \`IT 940\`. Recommendation 16 says numerals 2–9 may be used when letter combinations are exhausted; 0 and 1 should not be used. These are source-data anomalies, not parser failures.
- **Function shape:** one record, Dubai (\`AE DXB\`), had \`1-345--6\`. The published function is an eight-position string with each function digit in its corresponding position; the 6 appears in position 8 rather than position 6. This is one source-data anomaly.
- **IATA:** the single value flagged as malformed was \`---\` for McChord Air Force Base. It is a dash placeholder rather than a populated three-letter IATA code. The probe has been updated to count this separately as an unpopulated placeholder, not a malformed IATA value.
- **Status:** the original probe counted 823 statuses as unknown: 815 \`QQ\` values and 8 \`UR\` values. Recommendation 16 (2020) lists current active statuses (\`AM\`, \`RL\`, \`RQ\`, \`XX\`) and its listed legacy statuses (\`AA\`, \`AC\`, \`AF\`, \`AI\`, \`AS\`, \`AQ\`, \`RN\`). The older UNECE column description documents \`QQ\` as “original entry not verified since date indicated”; it is therefore retained here as a historical code outside the 2020 Recommendation table, not conflated with \`UR\`. The 8 \`UR\` values remain unrecognized against the official status references checked and need manual review. The probe has been updated to separate current, listed-legacy, historical and unrecognized status values.
- **Coordinates:** globally, 94,593 rows had a nonempty coordinate; 94,358 parsed and 235 did not.
- **Duplicates:** 139 country/location keys occurred more than once globally. There were zero exact duplicate records by the probe's selected fields. India contained 1,341 rows but 1,339 unique country/location keys. The matched-row CSV shows \`INNSA\` twice with different name/change records. The submitted summary did not expose the complete India duplicate-key list, so the other excess occurrence cannot be identified from these outputs alone. The probe has been updated to emit all India duplicate keys separately rather than relying on a truncated global top-50 sample.
- Date syntax had no invalid \`YYMM\` values. A valid YYMM value is a maintenance/reference date, not a full timestamp or proof that the location is currently operational.

### F4/F5 — India and pilot usefulness

- **India rows:** 1,341 across 1,339 unique country/location keys.
- **Tamil Nadu rows:** 155. Ninety-five India rows had no subdivision value.
- **India coordinates:** 918 records had a nonempty coordinate; 911 parsed and 7 did not. Thus 423 of 1,341 rows had no published coordinate, and only 67.9% of all India records had a parseable coordinate.
- **Name search:** 44 candidate records matched all 11 configured target groups. This is intentionally a candidate search, not a count of 44 ports. It includes SEZs, postal facilities, logistics sites and other names containing a city term; each record must be interpreted using its code, function, status, subdivision, change indicator and remarks.
- **Nearest coordinate-coded India locations:** \`INRYP\` Royapuram was nearest to the Chennai Port reference (1.462 km); \`INKAT\` Kattupalli was nearest to the Kamarajar reference (4.633 km). These are one-minute-resolution location points, not port gates or terminal coordinates.
- **Chennai:** \`INMAA\` (Chennai, ex Madras) has maritime, rail, road, air and postal functions, status \`AA\`, and a coordinate 2.464 km from the Chennai Port reference. \`INRYP\` Royapuram is closer as a coordinate point, but its being nearest does not make it the Chennai Port identifier. \`INENR\` is not a Chennai alias; it is the separate Ennore location.
- **Ennore / Kamarajar area:** \`INENR\` (Ennore) is marked with maritime function and status \`AA\`, which makes it a relevant area-level location reference. It has no published coordinates in this release. No row whose name is specifically “Kamarajar” was found in the 44 candidate matches.
- **Kattupalli:** \`INKAT\` (Kattupalli) and \`INKTP\` (Kattupalli Port) are separate codes with coordinates about 4.633 km and 5.872 km from the Kamarajar reference. Do not substitute these Kattupalli records for Kamarajar Port.
- **Other useful cross-reference examples:** \`INNSA\` identifies Jawaharlal Nehru / Nhava Sheva and appears twice in the candidate output with two name variants; \`INHAL\` identifies Haldia. Both maritime entries have no published coordinates in the matched records.

### Function and status interpretation

India's function-position counts are non-exclusive because one location may have several functions:

| Function | Records | Share of 1,341 India rows |
|---|---:|---:|
| Maritime port (1) | 282 | 21.0% |
| Rail terminal (2) | 125 | 9.3% |
| Road terminal (3) | 612 | 45.6% |
| Airport (4) | 135 | 10.1% |
| Postal (5) | 10 | 0.7% |
| Multimodal (6) | 444 | 33.1% |
| Fixed transport installation (7) | 3 | 0.2% |
| Historical border indicator (B) | 73 | 5.4% |

The \`B\` indicator is a former border function, not a current transport mode. The most common India status was \`RL\` (690 rows, 51.5%). Recommendation 16 defines RL as a recognized location whose name/existence is confirmed, while relevance to international trade is not confirmed. A further 515 rows (38.4%) used legacy \`AA\`, meaning approved by a competent national government agency in the older status convention. Status codes must not be interpreted as real-time operational status.

The India change field contained 1,330 blank values, six \`+\` additions, two \`#\` name changes, two \`|\` other changes and one \`X\` entry marked for deletion in the next issue. In the candidate output, \`INKOC\` (Kochi) carries \`X\`, so it should not be selected as a canonical location code. One \`INNSA\` row carries \`#\`, consistent with a location-name change. Preserve change records and do not deduplicate solely on the five-character code.

### Final disposition

**Conditional technical pass for a multimodal location-reference and cross-source matching role.** The publication and archive were reachable, the ZIP was intact, the three CSV parts parsed, and the release supplied 1,341 India records with usable names, codes, functions and subdivisions. It is worth retaining as a candidate cross-reference source.

It is **not** sufficient for exact port/terminal mapping by itself. In the pilot:
- Chennai can use \`INMAA\` as the broad city/trade-location reference, not a terminal identifier.
- Ennore can use \`INENR\` as a broad maritime location reference, but its coordinate is absent.
- Kattupalli has its own nearby codes and must remain distinct from Kamarajar Port.
- Port-location coordinates are frequently absent and have one-minute resolution when present.

The source adds standardized codes and multimodal context; it does not provide live operational events, terminal geometry, berth/gate positions or proof of port activity.

**No production integration approval.** Dataset-specific rights for local/persistent storage, derived matching, dashboard display and redistribution remain unresolved. Preserve the release/version and attribution for research, and resolve the licensing scope before any integration or public output.

### Post-run probe corrections (no second download required)

The outputs have been reviewed against UNECE's current Data Attributes page and Recommendation 16. The following corrections have been committed to the probe for future reproducibility:
1. Accept the publication page's visible “UNLOCODE Publication” spelling when extracting the production edition.
2. Separate current status codes, listed legacy codes, historical \`QQ\`/\`RR\` codes and unrecognized values such as \`UR\`.
3. Treat \`---\` in IATA as an empty placeholder rather than a malformed three-letter code.
4. Emit the full India duplicate country/location-key list in the summary.
5. Preserve the current run's findings as submitted; these code fixes do not silently rewrite or claim to regenerate the user's local output.

Official interpretation references: [UNECE Data Attributes](https://unlocode.unece.org/docs/data-attributes/), [Recommendation 16](https://unlocode.unece.org/recommendation16/), and [UNECE legacy column description](https://service.unece.org/trade/locode/Service/LocodeColumn.htm).
