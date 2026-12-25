# Stage C — OurAirports Reference Dataset Validation Plan

**Research date:** 2026-12-25  
**Branch:** \`phase-2/source-feasibility\`  
**Source role:** Global airport and runway reference data  
**Transport mode:** Air  
**Pilot:** Chennai airport VOMM; Chennai–Ennore–Kamarajar remains the project pilot area  
**Fallback / comparators:** Mumbai VABB, Visakhapatnam VOVZ, Kolkata VECC and Cochin VOCI  
**Status:** **PROBE PREPARED; USER-RUN TEST PENDING**

## 1. Purpose and project fit

OurAirports publishes community-maintained CSV reference datasets for airports, runways, radio frequencies, navigation aids, countries and administrative regions. It is a reference dataset, not an operational aviation feed.

For SupplySentry2, the useful first question is whether a small local snapshot provides reliable-enough airport identities, country/region references, coordinates and runway reference attributes for the selected Indian airports. The main cross-check is Chennai airport VOMM, which was already queried through AviationWeather.gov. Mumbai is included as the fallback-region reference; Visakhapatnam, Kolkata and Cochin are bounded India coverage comparators.

This source may complement AviationWeather.gov by resolving airport identifiers and reference locations. It does not provide live flight positions, flight schedules, delays, cancellations, NOTAMs, confirmed airport closures, cargo movements or real-time runway availability.

## 2. Official source findings

- The official [OurAirports open-data page](https://ourairports.com/data/) says the downloadable global CSV datasets are updated nightly and can be imported into a local database.
- The same page says the data are released to the public domain, with no guarantee of accuracy or fitness for use. It says credit is appreciated but not required.
- The official [data dictionary](https://ourairports.com/help/data-dictionary.html) documents UTF-8 CSV files and the airport, runway, frequency, navaid, country and region fields.
- The publisher's [data repository README](https://github.com/davidmegginson/ourairports-data) says files are generated daily, but a GitHub file date changes only when the file contents change. A Last-Modified date is therefore a file/snapshot indicator, not proof that each individual airport record was updated that day.
- The airport dataset's internal \`id\` is intended to persist when an airport code changes. \`ident\` is the interoperability identifier; code fields such as ICAO, GPS and IATA should be retained separately.
- Runway rows refer to airport rows through \`airport_ref\` and \`airport_ident\`. The runway dataset includes surface dimensions and runway-end fields. It also contains landing surfaces such as helipads and waterways, so row counts must not be described as runway counts without inspecting the records.

## 3. Data files selected for the first screen

The probe downloads these four small official CSV snapshots, sequentially:

| File | Purpose |
|---|---|
| \`airports.csv\` | Global airport identity, type, location, country/region, scheduled-service and code fields |
| \`runways.csv\` | Airport-linked runway / landing-surface dimensions, surface, lighting, closed flag and end coordinates |
| \`countries.csv\` | Country-code lookup used by airport records |
| \`regions.csv\` | Administrative-region lookup used by airport records |

The probe intentionally does not download \`airport-comments.csv\`, \`airport-frequencies.csv\` or \`navaids.csv\) in this first pass. They are not required to answer the initial airport-identity, pilot-coverage and runway-reference questions. Radio frequencies and navaid coverage can be considered later only if a concrete project requirement emerges.

Official direct CSV base URL:

\`https://davidmegginson.github.io/ourairports-data/\`

Each file is downloaded once. The probe does not clone the repository, call undocumented endpoints, create an account, use an API key, retry failed requests or change the project database.

## 4. Consolidated probe and test plan

The complete script is:

\`experiments/source-probes/stage-c/probe_ourairports.py\`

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
- the number of India region references resolved through \`regions.csv\`;
- whether India code \`IN\` is present in \`countries.csv\`.

Coordinates are validated for numeric type and legal latitude/longitude range. A valid coordinate does not establish survey accuracy or exact terminal-gate position. Missing values remain missing.

### F4 — Pilot, fallback and India airport crosswalk

Search the India airport rows by all available code fields, keeping each field distinct:

- Chennai: VOMM / MAA — required primary cross-check;
- Mumbai: VABB / BOM — fallback-region comparator;
- Visakhapatnam: VOVZ / VTZ;
- Kolkata: VECC / CCU;
- Cochin: VOCI / COK.

For every match, report the source ID, \`ident\`, name, type, municipality, country/region, ICAO/GPS/IATA/local codes, coordinates, elevation and scheduled-service flag. Report no-match and multi-match cases explicitly.

The VOMM test is an identifier-level cross-check against the earlier AviationWeather.gov sample. It does not compare live weather values or prove that the weather station and the airport database record have identical operational scope.

### F5 — Runway / landing-surface linkage and completeness

Across the full runway file:

- check duplicate runway/surface IDs;
- count blank or unresolved \`airport_ref\` and \`airport_ident\` references;
- check whether both references identify the same airport when both are populated;
- retain the India runway/landing-surface rows;
- report India completeness for length, width, surface, closed/lighted flags and runway-end identifiers/coordinates;
- report surface, closed and lighted value distributions;
- list the selected target airports' associated runway/landing-surface rows and counts.

Do not treat a blank field as zero, a blank closed flag as open, or a community runway record as proof of operational availability. The source's \`closed\` field is a reference attribute, not a live airport closure feed or NOTAM.

### F6 — Update behaviour, rights and project usefulness

The first run records file metadata and hashes for a reproducible local snapshot. It does not run repeated same-day downloads or infer freshness from the date alone. A later version comparison is only justified if the dataset is retained after this initial quality review.

The provider states that the data are public domain and gives no accuracy/fitness guarantee. Record the source URL, retrieval time, file metadata and SHA-256. Dataset-specific public-domain terms are favourable for local academic analysis and persistence, but do not remove the need to preserve provenance and verify important airport facts against authoritative operational sources.

Assess whether OurAirports adds useful airport reference coverage beyond the VOMM weather station identifier and whether the runway fields are sufficiently complete for the intended contextual role. Do not promote it to an operational source.

## 5. Run instructions

From the repository root in Windows PowerShell:

\`\`\`powershell
git status --short
git branch --show-current
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility

py -3.12 .\\experiments\\source-probes\\stage-c\\probe_ourairports.py
\`\`\`

If the repository is on a drive with limited free space, use an external folder for the result:

\`\`\`powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\probe_ourairports.py --output-dir "E:\\SupplySentry2-StageC\\ourairports"
\`\`\`

Replace the example drive path with the actual destination. The script creates a timestamped run folder inside the selected output directory.

No pip installation is required. The downloads total only a modest CSV snapshot; the script stops if an individual file exceeds its 35 MiB safety cap.

## 6. Expected local outputs

The default output is under:

\`data/source-experiments/stage-c/ourairports/run_<UTC timestamp>/\`

It contains the four original CSV snapshots and \`summary.json\`. All experiment outputs must remain local and must not be committed to Git. The existing Stage C \`.gitignore\` rule covers the default output directory.

Please share the complete terminal output and the generated \`summary.json\) with the research conversation. The CSVs do not need to be uploaded unless a specific anomaly needs inspection. Do not share credentials; this probe does not require any.

## 7. Review and disposition criteria

- **Technical retrieval/parse pass:** all four files download once, integrity hashes are recorded, and the documented core schema parses.
- **Reference-coverage pass:** VOMM resolves to an unambiguous India airport row with usable identity and coordinates; comparator results and runway coverage are reported.
- **Conditional:** data are accessible but meaningful code, coordinate, region, runway-linkage, completeness or provenance limitations remain.
- **Fail for this role:** the documented public download is unavailable after the bounded attempt, required datasets cannot be parsed, or the pilot airport cannot be reliably resolved for the intended reference purpose.
- **Not tested / blocked:** an access, network or local execution blocker prevents a valid sample.

No arbitrary minimum number of Indian airports or runway rows is invented as a pass threshold. The actual coverage and completeness will be reviewed. A successful download is not source approval, and a technical pass is not \`APPROVED_FOR_INTEGRATION\`.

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

## 10. User-run results and final disposition

Pending. Do not fill this section until the user has run the probe and shared the terminal output and \`summary.json\`.
