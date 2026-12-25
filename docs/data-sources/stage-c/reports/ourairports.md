# Stage C — OurAirports Reference Dataset Validation Plan

**Research date:** 2026-12-25  
**Branch:** `phase-2/source-feasibility`  
**Source role:** Global airport and runway reference data  
**Transport mode:** Air  
**Pilot:** Chennai airport VOMM; Chennai–Ennore–Kamarajar remains the project pilot area  
**Fallback / comparators:** Mumbai VABB, Visakhapatnam VOVZ, Kolkata VECC and Cochin VOCI  
**Status:** **USER-RUN BOUNDED TECHNICAL / DATA-QUALITY SCREEN COMPLETE; CONDITIONAL PASS FOR STATIC AIRPORT REFERENCE**

## 1. Purpose and project fit

OurAirports publishes community-maintained CSV reference datasets for airports, runways, radio frequencies, navigation aids, countries and administrative regions. It is a reference dataset, not an operational aviation feed.

For SupplySentry2, the useful first question is whether a small local snapshot provides reliable-enough airport identities, country/region references, coordinates and runway reference attributes for the selected Indian airports. The main cross-check is Chennai airport VOMM, which was already queried through AviationWeather.gov. Mumbai is included as the fallback-region reference; Visakhapatnam, Kolkata and Cochin are bounded India coverage comparators.

This source may complement AviationWeather.gov by resolving airport identifiers and reference locations. It does not provide live flight positions, flight schedules, delays, cancellations, NOTAMs, confirmed airport closures, cargo movements or real-time runway availability.

## 2. Official source findings

- The official [OurAirports open-data page](https://ourairports.com/data/) says the downloadable global CSV datasets are updated nightly and can be imported into a local database.
- The same page says the data are released to the public domain, with no guarantee of accuracy or fitness for use. It says credit is appreciated but not required.
- The official [data dictionary](https://ourairports.com/help/data-dictionary.html) documents UTF-8 CSV files and the airport, runway, frequency, navaid, country and region fields.
- The publisher's [data repository README](https://github.com/davidmegginson/ourairports-data) says files are generated daily, but a GitHub file date changes only when the file contents change. A Last-Modified date is therefore a file/snapshot indicator, not proof that each individual airport record was updated that day.
- The airport dataset's internal `id` is intended to persist when an airport code changes. `ident` is the interoperability identifier; code fields such as ICAO, GPS and IATA should be retained separately.
- Runway rows refer to airport rows through `airport_ref` and `airport_ident`. The runway dataset includes surface dimensions and runway-end fields. It also contains landing surfaces such as helipads and waterways, so row counts must not be described as runway counts without inspecting the records.

## 3. Data files selected for the first screen

The probe downloads these four small official CSV snapshots, sequentially:

| File | Purpose |
|---|---|
| `airports.csv` | Global airport identity, type, location, country/region, scheduled-service and code fields |
| `runways.csv` | Airport-linked runway / landing-surface dimensions, surface, lighting, closed flag and end coordinates |
| `countries.csv` | Country-code lookup used by airport records |
| `regions.csv` | Administrative-region lookup used by airport records |

The probe intentionally does not download `airport-comments.csv`, `airport-frequencies.csv` or `navaids.csv` in this first pass. They are not required to answer the initial airport-identity, pilot-coverage and runway-reference questions. Radio frequencies and navaid coverage can be considered later only if a concrete project requirement emerges.

Official direct CSV base URL:

`https://davidmegginson.github.io/ourairports-data/`

Each file is downloaded once. The probe does not clone the repository, call undocumented endpoints, create an account, use an API key, retry failed requests or change the project database.

## 4. Consolidated probe and test plan

The complete script is:

`experiments/source-probes/stage-c/probe_ourairports.py`

It uses Python 3.12 and the standard library only. One script performs the four downloads and the offline checks below.

### F1 — Access, snapshot metadata and integrity

For each CSV, record:

- requested and final URL;
- UTC retrieval time;
- HTTP status, content type and declared content length;
- Last-Modified and ETag when supplied;
- actual byte count, request duration and local SHA-256;
- successful non-empty download.

Each file has a 35 MiB safety cap, a 45-second timeout and no automatic retry. Requests run sequentially. On HTTP 401, 403 or 429 the script stops; it does not bypass access controls or continue after a rate-limit response.

### F2 — CSV schema and parsing

- Decode as UTF-8 with optional BOM and parse using Python's CSV parser.
- Record row count, column count and actual column names.
- Check the documented key fields needed by this experiment.
- Detect duplicate column headings, malformed row widths and parsing failures.
- Preserve the original downloaded CSV snapshots locally.

### F3 — Global and India airport quality

For the full airport file and the India subset, report:

- global and India row counts;
- airport-type distribution, including closed records;
- scheduled-service values;
- completeness of identifiers, names, coordinates, municipality and region fields;
- valid, missing, one-sided and out-of-range coordinate pairs;
- duplicate internal IDs and duplicate interoperability identifiers;
- repeated ICAO/GPS/IATA/local codes for review rather than silently merging them;
- the number of India region references resolved through `regions.csv`;
- whether India code `IN` is present in `countries.csv`.

Coordinates are validated for numeric type and legal latitude/longitude range. A valid coordinate does not establish survey accuracy or exact terminal-gate position. Missing values remain missing.

### F4 — Pilot, fallback and India airport crosswalk

Search the India airport rows by all available code fields, keeping each field distinct:

- Chennai: VOMM / MAA — required primary cross-check;
- Mumbai: VABB / BOM — fallback-region comparator;
- Visakhapatnam: VOVZ / VTZ;
- Kolkata: VECC / CCU;
- Cochin: VOCI / COK.

For every match, report the source ID, `ident`, name, type, municipality, country/region, ICAO/GPS/IATA/local codes, coordinates, elevation and scheduled-service flag. Report no-match and multi-match cases explicitly.

The VOMM test is an identifier-level cross-check against the earlier AviationWeather.gov sample. It does not compare live weather values or prove that the weather station and the airport database record have identical operational scope.

### F5 — Runway / landing-surface linkage and completeness

Across the full runway file:

- check duplicate runway/surface IDs;
- count blank or unresolved `airport_ref` and `airport_ident` references;
- check whether both references identify the same airport when both are populated;
- retain the India runway/landing-surface rows;
- report India completeness for length, width, surface, closed/lighted flags and runway-end identifiers/coordinates;
- report surface, closed and lighted value distributions;
- list the selected target airports' associated runway/landing-surface rows and counts.

Do not treat a blank field as zero, a blank closed flag as open, or a community runway record as proof of operational availability. The source's `closed` field is a reference attribute, not a live airport closure feed or NOTAM.

### F6 — Update behaviour, rights and project usefulness

The first run records file metadata and hashes for a reproducible local snapshot. It does not run repeated same-day downloads or infer freshness from the date alone. A later version comparison is only justified if the dataset is retained after this initial quality review.

The provider states that the data are public domain and gives no accuracy/fitness guarantee. Record the source URL, retrieval time, file metadata and SHA-256. Dataset-specific public-domain terms are favourable for local academic analysis and persistence, but do not remove the need to preserve provenance and verify important airport facts against authoritative operational sources.

Assess whether OurAirports adds useful airport reference coverage beyond the VOMM weather station identifier and whether the runway fields are sufficiently complete for the intended contextual role. Do not promote it to an operational source.

## 5. Run instructions

From the repository root in Windows PowerShell:

```powershell
git status --short
git branch --show-current
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility

py -3.12 .\experiments\source-probes\stage-c\probe_ourairports.py
```

If the repository is on a drive with limited free space, use an external folder for the result:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ourairports.py --output-dir "E:\SupplySentry2-StageC\ourairports"
```

Replace the example drive path with the actual destination. The script creates a timestamped run folder inside the selected output directory.

No pip installation is required. The downloads total only a modest CSV snapshot; the script stops if an individual file exceeds its 35 MiB safety cap.

## 6. Expected local outputs

The default output is under:

`data/source-experiments/stage-c/ourairports/run_<UTC timestamp>/`

It contains the four original CSV snapshots and `summary.json`. All experiment outputs must remain local and must not be committed to Git. The existing Stage C `.gitignore` rule covers the default output directory.

Please share the complete terminal output and the generated `summary.json` with the research conversation. The CSVs do not need to be uploaded unless a specific anomaly needs inspection. Do not share credentials; this probe does not require any.

## 7. Review and disposition criteria

- **Technical retrieval/parse pass:** all four files download once, integrity hashes are recorded, and the documented core schema parses.
- **Reference-coverage pass:** VOMM resolves to an unambiguous India airport row with usable identity and coordinates; comparator results and runway coverage are reported.
- **Conditional:** data are accessible but meaningful code, coordinate, region, runway-linkage, completeness or provenance limitations remain.
- **Fail for this role:** the documented public download is unavailable after the bounded attempt, required datasets cannot be parsed, or the pilot airport cannot be reliably resolved for the intended reference purpose.
- **Not tested / blocked:** an access, network or local execution blocker prevents a valid sample.

No arbitrary minimum number of Indian airports or runway rows is invented as a pass threshold. The actual coverage and completeness will be reviewed. A successful download is not source approval, and a technical pass is not `APPROVED_FOR_INTEGRATION`.

## 8. Explicit non-goals

This first screen does not test:

- live flight status, tracking, delays or cancellations;
- schedules, airline operations, NOTAMs or live closures;
- real-time runway availability or regulatory certification;
- airport cargo throughput or shipment records;
- airport capacity or congestion inference from runway dimensions;
- radio-frequency operational use or navaid navigation;
- continuous synchronisation, diff application or database ingestion;
- complete authoritative airport/terminal geometry.

These are separate data sources or later research tasks. Do not expand this probe into an aviation operations connector.

## 9. Official references

1. [OurAirports open-data downloads and terms](https://ourairports.com/data/)
2. [OurAirports dataset data dictionary](https://ourairports.com/help/data-dictionary.html)
3. [OurAirports data repository and direct download links](https://github.com/davidmegginson/ourairports-data)
4. [OurAirports airports.csv](https://davidmegginson.github.io/ourairports-data/airports.csv)
5. [OurAirports runways.csv](https://davidmegginson.github.io/ourairports-data/runways.csv)
6. [OurAirports countries.csv](https://davidmegginson.github.io/ourairports-data/countries.csv)
7. [OurAirports regions.csv](https://davidmegginson.github.io/ourairports-data/regions.csv)
8. [Ministry of Civil Aviation Gazette notification S.O. 4173(E), 28 July 2026](https://egazette.gov.in/WriteReadData/2026/274893.pdf)
9. [AAI AIP AIRAC Amendment 05-26, effective 11 June 2026](https://aim-india.aai.aero.in/eaip/eaip-v2-05-2026/amendment/CoverSheet.pdf)
10. [OurAirports data dictionary issue #44: `closed` versus `closed_airport`](https://github.com/davidmegginson/ourairports-data/issues/44)

## 10. User-run results and final disposition

**User-run batch:** `20261225T100403Z` (started 2026-12-25 10:04:03 UTC).

### F1/F2 — Access, snapshot integrity and CSV parsing: PASS

All four official CSV downloads returned HTTP 200, contained non-empty CSV data and parsed without errors. They were fetched sequentially with no retries. Independent SHA-256 recomputation against the four uploaded CSV files matched every hash stored in `summary.json`.

| Dataset | Rows | Columns | Bytes | Last-Modified (UTC) | SHA-256 |
|---|---:|---:|---:|---|---|
| `airports.csv` | 86,601 | 19 | 12,793,195 | 2026-12-25 02:54:05 | `6580b6598505f8965c96f48dd2409a5891d18250860ab2b519ca6466d7b2dc5b` |
| `runways.csv` | 49,959 | 20 | 4,093,481 | 2026-12-25 02:54:03 | `1c3d2d12f96784f2efd2b749d8134af9f2a4142c908f68bf28ccc9bb9a3e2e7f` |
| `countries.csv` | 249 | 6 | 24,583 | 2026-12-25 02:54:05 | `2a9dbee691125b0cdb8ceb5fe227c48c903f99c488963b8e53e2ab366521c639` |
| `regions.csv` | 3,989 | 8 | 485,515 | 2026-12-25 02:54:05 | `bc2847233583793e987545674407e44bf898d7b1baaeea798cb07dd37da4a503` |

The provider's open-data page says the global files are updated nightly, releases them to the public domain and gives no accuracy or fitness guarantee. The recorded Last-Modified values describe the downloaded file snapshots; they do not establish when each individual airport or runway record was verified. Preserve the retrieval time and hashes if the files are retained.

### F3 — Global and India airport reference quality: PASS WITH COVERAGE LIMITATIONS

- The global airport CSV contains 86,601 records. All 86,601 have numeric latitude/longitude pairs within legal coordinate ranges; no missing, one-sided, out-of-range or (0,0) pairs were found.
- India has 661 airport/facility records. All 661 have valid coordinate pairs and non-empty internal ID, `ident`, name, type, country code, region code and scheduled-service value.
- The India type distribution is 43 large airports, 98 medium airports, 178 small airports, 310 heliports, 1 seaplane base and 31 records typed `closed`. The dataset therefore includes many non-commercial facilities and closed locations; 661 must not be described as 661 commercial airports.
- Scheduled-service values: 120 `yes`, 541 `no`.
- India code-field completeness: ICAO 183/661 (27.69%), GPS 264/661 (39.94%), IATA 165/661 (24.96%) and local code 57/661 (8.62%). These figures cover the entire mix of facilities, not just major commercial airports. The five selected major-airport records resolved their relevant codes.
- No duplicate global airport IDs or `ident` values were found. No duplicate India code values were found in the five checked code fields.
- The India country code `IN` resolves through `countries.csv`; all 661 India `iso_region` values resolve through `regions.csv` (37 India region records are present in the lookup).

#### Documented airport-type mismatch

The live CSV uses the type value `closed`, whereas the published data dictionary lists `closed_airport`. The 13,790 global `closed` rows (31 in India) are therefore not treated as malformed records. This is a known provider-side discrepancy also documented in the OurAirports data repository issue tracker. The probe has been corrected to accept the value found in the actual CSV and report the dictionary mismatch separately rather than flagging every `closed` record as unexpected.

### F4 — Selected airport crosswalk and pilot/fallback coverage: PASS

- **Chennai:** one India row, internal ID `26618`, `ident=VOMM`, ICAO/GPS `VOMM`, IATA `MAA`, scheduled service `yes`, municipality Chennai, region `IN-TN`. Coordinates: 12.990005, 80.169296. This is an exact identifier-level cross-check with the earlier AviationWeather.gov VOMM sample.
- **Mumbai:** one row, ID `26434`, `ident=VABB`, IATA `BOM`, scheduled service `yes`; two linked runway records.
- **Kolkata:** one row, ID `26496`, `ident=VECC`, IATA `CCU`, scheduled service `yes`; two linked runway records.
- **Cochin:** one row, ID `26609`, `ident=VOCI`, IATA `COK`, scheduled service `yes`; one linked runway record.

#### Visakhapatnam is a genuine two-airport code transition, not a duplicate

The original probe grouped `VOVZ` and `VTZ` together as one regional comparator and returned two rows. That grouping needed correction:

1. **Existing Visakhapatnam Airport / INS Dega:** OurAirports record ID `26523`, URL identifier `VEVZ`, ICAO/GPS `VOVZ`, no IATA code, scheduled service `no`, two linked landing-surface records.
2. **Bhogapuram / Alluri Sitarama Raju International Airport:** OurAirports record ID `610317`, identifier and ICAO/GPS `VOVI`, IATA `VTZ`, scheduled service `yes`, one linked landing-surface record.

This distinction is supported by the Ministry of Civil Aviation Gazette notification S.O. 4173(E), dated 28 July 2026: scheduled commercial operations at the INS Dega civil enclave were to close for 30 years after Bhogapuram commenced operations, the IATA code `VTZ` was transferred to Bhogapuram effective 00:01 on 17 August 2026, and non-scheduled commercial operations could continue at INS Dega. AAI's 11 June 2026 AIP amendment separately lists VOVZ for Visakhapatnam Airport (Indian Navy) and VOVI for Bhogapuram. These are two distinct airport records and must never be merged as duplicate codes or duplicate facilities.

The prepared probe has been updated to test INS Dega (`VOVZ`) and Bhogapuram (`VOVI/VTZ`) as separate target groups. The already completed run does not need repeating; the source CSV rows and authoritative transition evidence were sufficient to resolve the initial two-row result.

### F5 — Runway / landing-surface linkage and field quality: PASS WITH LIMITATIONS

The provider's data dictionary defines each `runways.csv` row as one airport landing surface, which may be a runway, helipad or waterway. Accordingly, the 49,959 global rows and 300 India rows are landing-surface records, not necessarily conventional runways alone.

- No duplicate landing-surface IDs were found.
- All 49,959 `airport_ref` values resolve to an airport ID; all 49,959 `airport_ident` values resolve to an airport `ident`; no row had an ID/identifier mismatch.
- India field completeness across 300 landing-surface rows: length 296/300 (98.67%), width 278/300 (92.67%), surface 286/300 (95.33%), low-end identifier 300/300, high-end identifier 299/300, low-end coordinates approximately 83%, high-end coordinates approximately 83%.
- The India records include 11 surfaces with `closed=1` and 289 with `closed=0` in this snapshot. Do not treat this as a live closure service.
- Surface labels vary in spelling and abbreviation (for example, `ASP`, `ASPH`, `ASPHALT`, `CON`, `Concrete`, `Bitumen`). The provider says the surface field is not a controlled vocabulary. A later normalization layer would need explicit mapping and preservation of the original value.
- Selected linked landing-surface rows: Chennai 2; Mumbai 2; INS Dega 2; Bhogapuram 1; Kolkata 2; Cochin 1. For Chennai, both rows have populated lengths and widths and are marked `closed=0` in this snapshot.

A populated runway/landing-surface record, length or `closed=0` value does not prove current operational availability, regulatory compliance, or the condition of a runway. Those questions require current authoritative aviation information.

### F6 — Update cadence, rights and project usefulness

OurAirports states that the CSV downloads are updated nightly and released to the public domain; credit is appreciated but not required. The source is suitable for storing a dated, hashed reference snapshot for local academic analysis, subject to preserving provenance and not treating community-maintained values as authoritative operational truth. A nightly file publication is not a guarantee that each record was freshly surveyed or changed.

Its useful project role is a static airport identity, coordinate and landing-surface reference layer. It complements the earlier AviationWeather.gov VOMM sample by linking the weather station identifier to an airport record. It does not add flight status, delay, cancellation, NOTAM, live runway status, airport closure confirmation or cargo-flow information.

### Final Stage C disposition

**CONDITIONAL TECHNICAL PASS — retain as a static airport and landing-surface reference candidate.**

The four official files were retrieved, hashed and parsed; India coverage and reference joins are strong; the pilot/fallback airports resolve; and all runway/landing-surface foreign keys are consistent. Public-domain terms are favourable for the intended local academic reference role.

Conditions and limitations: code fields are absent for many of the 661 India facilities, community data are not guaranteed accurate, runway-surface labels are not standardized, and the snapshot is not live operational information. The old INS Dega / new Bhogapuram code transition must be explicitly represented. No production integration is approved; retain the raw snapshot locally only if needed and compare it later with authoritative aviation sources for any operationally important facts.

No second CSV download or repeat run is required for this initial Stage C screen. The updated probe is ready for any future controlled snapshot, with the SyntaxWarning and target-airport grouping corrected.
