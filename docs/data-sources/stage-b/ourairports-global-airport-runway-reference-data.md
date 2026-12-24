# Stage B source assessment — OurAirports global airport and runway reference data

**Research date:** 2026-12-24  
**Project branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_VERIFIED; direct CSV retrieval and India record-quality checks pending.  
**Source role:** Aviation infrastructure/reference data — airports, runway/landing surfaces, radio frequencies, navigation aids, countries and administrative regions.

## 1. What OurAirports provides

OurAirports is a community-maintained aviation directory with open data downloads. It publishes regular CSV snapshots for:
- airports;
- airport radio frequencies;
- runways and other landing surfaces;
- radio navigation aids (navaids);
- countries;
- administrative regions;
- airport comments.

The download page describes the files as global and updated every night. As observed on 2026-12-24, the airport, frequency, runway, comment, navaid and region/country files had recently been modified (most showed 23 December 2026).

This is a **static aviation reference database**, not a live flight tracking, delay, cancellation, NOTAM, airport closure or weather feed.

It may add more structured airport/runway attributes than a general map source. It also provides stable identifiers to help connect airport records to flight and aviation data providers.

## 2. Official downloads and documentation

- OurAirports data downloads and terms: https://ourairports.com/data/
- Data dictionary and field definitions: https://ourairports.com/help/data-dictionary.html
- Public GitHub data repository: https://github.com/davidmegginson/ourairports-data
- Direct CSV mirror:
  - Airports: https://davidmegginson.github.io/ourairports-data/airports.csv
  - Runways: https://davidmegginson.github.io/ourairports-data/runways.csv
  - Airport frequencies: https://davidmegginson.github.io/ourairports-data/airport-frequencies.csv
  - Navaids: https://davidmegginson.github.io/ourairports-data/navaids.csv
  - Countries: https://davidmegginson.github.io/ourairports-data/countries.csv
  - Regions: https://davidmegginson.github.io/ourairports-data/regions.csv

The download page says the files moved to GitHub storage on 3 November 2021; cloning the data repository is another access option.

## 3. Access and authentication

- Access method: static file downloads (CSV) and public Git repository.
- Protocol: HTTPS.
- Authentication: no API key, OAuth, account or subscription is required to download the public data files.
- API availability: no public REST/GraphQL developer API was documented on the official download page. The primary supported machine-readable access method is the daily file snapshot.
- API quotas: not applicable to static file downloads; no download request-per-minute quota is published on the page.

A free OurAirports user account is used by contributors to submit corrections/additions through the website. It is not required to download/use the public CSV datasets.

## 4. Formats and encoding

All documented datasets use:
- comma-separated values (CSV);
- UTF-8 text encoding.

The files are small enough for ordinary local processing. The official download page gave the following sizes when checked:
- airports.csv: 12,792,508 bytes (about 12.2 MiB);
- airport-frequencies.csv: 1,304,804 bytes (about 1.2 MiB);
- airport-comments.csv: 4,692,722 bytes (about 4.5 MiB);
- runways.csv: 4,093,418 bytes (about 3.9 MiB);
- navaids.csv: 1,524,931 bytes (about 1.5 MiB);
- countries.csv: 24,583 bytes;
- regions.csv: 485,515 bytes.

The values are page observations from 2026-12-24 and can change. UTF-8 matters for international airport names and diacritics; preserve it when importing into PostgreSQL.

## 5. Useful fields and joins

### A. airports.csv

One row represents one airport/airfield. Important fields:
- id: persistent internal OurAirports integer ID;
- ident: text identifier, ICAO when available, otherwise local or internally generated identifier;
- type: large_airport, medium_airport, small_airport, heliport, seaplane_base, balloonport, closed_airport;
- name;
- latitude_deg and longitude_deg;
- elevation_ft;
- continent and iso_country;
- iso_region;
- municipality (the primary municipality served, not necessarily the physical municipality);
- scheduled_service (yes/no);
- gps_code, icao_code, iata_code and local_code;
- home_link, wikipedia_link and keywords.

Important: not every airport has an ICAO or IATA code. The ident field can be a local/internal identifier, so it must not be treated as equivalent to a globally valid ICAO code.

### B. airport-frequencies.csv

One row per airport radio frequency:
- id and airport_ref;
- airport_ident (foreign-key-like join to airports.csv ident);
- frequency type (examples include TWR, GND, ATIS, ARR, DEP, RMP, RDO);
- description;
- frequency_mhz.

The dictionary warns that frequency type values are not currently a controlled vocabulary. These are reference frequencies, not a live communication feed.

### C. runways.csv

One row per airport landing surface (runway, helipad or waterway). Important fields:
- id, airport_ref and airport_ident;
- length_ft and width_ft;
- surface type;
- lighted;
- closed (1/0);
- low-numbered runway-end identifier (le_ident);
- low/high runway-end latitude_deg and longitude_deg;
- runway-end elevation, true heading and displaced-threshold length.

The runway closed field is a community-maintained data value. It is not a live runway-status feed and is not a substitute for an official NOTAM or airport operator status. Check how current and complete the field is in the region being monitored.

### D. navaids.csv

One row per radio navigation aid:
- id, filename, ident and name;
- type (DME, NDB, NDB-DME, TACAN, VOR, VOR-DME, VORTAC);
- frequency_khz;
- latitude_deg, longitude_deg and elevation_ft;
- DME frequency/channel and coordinates;
- magnetic/slaved variation;
- usageType (HI, LO, BOTH, TERM, RNAV);
- power;
- associated_airport.

### E. countries.csv and regions.csv

These files provide lookup tables for country and top-level administrative region codes used by airport/navaid data. For joins:
- airports.iso_country -> countries.code;
- airports.iso_region -> regions.code;
- airport-frequencies.airport_ident -> airports.ident;
- runways.airport_ident -> airports.ident;
- navaids.associated_airport -> airports.ident (when populated).

Preserve OurAirports identifiers in their own namespace; do not assume they are interchangeable with ICAO, IATA, UN/LOCODE or OSM IDs.

## 6. Geographic coverage

- The downloads are described as worldwide/global.
- The airports dataset includes commercial airports, smaller airports, heliports, seaplane bases, balloonports and closed airports.
- The runways/frequencies/navaids files provide additional airport infrastructure and aeronautical reference.
- It includes India records if present in the current worldwide CSV, but the exact count, completeness and accuracy of Indian airports/runways have not yet been checked from a retrieved file.

The global download does not guarantee that every airport, runway, helipad, private airfield, frequency or navaid is represented. Coverage is community-maintained, and the project must filter by airport type and intended cargo/logistics relevance.

## 7. Update frequency and historical depth

- OurAirports says the CSV data dump is generated every night.
- The public GitHub repository says the files are generated daily, but the GitHub commit date only changes when file contents change. Thus, a file that has not changed may show an older timestamp even though the daily generation job ran.
- There is no documented historical API or full public historical archive in the reviewed download page. The public repository history may offer file-change history, but it is not documented as a guaranteed queryable time-series dataset.
- This is a snapshot/reference source, not a real-time operations stream.

## 8. Price and usage limits

- Cost: the data download page describes all data as Public Domain.
- Authentication: none for downloads.
- Request quotas: no published API quota because there is no API; no explicit download RPM quota found.
- Practical usage: ordinary HTTP downloads or Git clone/pull; cache snapshots locally and avoid unnecessary repeated full downloads.
- No guarantee of uptime, support or service-level agreement was found for the public static-file endpoint.

The small CSV size makes this much easier to use than a large global geospatial extract.

## 9. Licence and accuracy disclaimer

The official OurAirports data page says:
- all data are released to the **Public Domain**;
- attribution is appreciated but not required;
- there is **no guarantee of accuracy or fitness for use**.

This is favourable for SupplySentry2's research database and public demo from a reuse perspective. However, public-domain status does not make the data authoritative. Preserve a source/date field, show that it is community-maintained, and avoid treating the runway closed flag or airport service indicator as a current official operating decision.

## 10. Quality and operational limitations

Strengths:
- global airport/runway/radio/nav-aid dataset in simple UTF-8 CSV;
- persistent IDs and ICAO/IATA fields where available;
- decimal airport/runway coordinates;
- runway length, width, surface, lighting and end coordinates;
- country/region lookup tables;
- public-domain terms and nightly refresh.

Risks:
- community-maintained; no guarantee of accuracy or fitness for operational use;
- airport and runway completeness varies by country;
- some identifiers are local/internal, not ICAO/IATA;
- not every airport has frequencies, runway-end geometry or all metadata;
- runway closed and scheduled_service fields can be stale and do not replace NOTAMs/airport operational status;
- runway surface codes and frequency types are not controlled vocabularies in the current dictionary;
- no live flights, aircraft positions, delays, cancellations, NOTAMs, cargo volumes or supplier-specific records.

## 11. Complementarity within SupplySentry2

Potential contribution:
- airport location and type reference;
- ICAO/IATA identifier matching for FlightAware/Cirium/AAI data;
- runway geometry and physical attributes for airport capability/context;
- radio frequencies and navigation-aid reference (only if the application needs them);
- country/region enrichment.

How it complements other sources:
- **FlightAware/Cirium:** OurAirports gives static airport/runway identity and infrastructure; FlightAware/Cirium gives dynamic flight status, delays, cancellations, tracks and events.
- **AAI AIM India/eAIP:** AAI is authoritative Indian aeronautical information; OurAirports can provide a simple public reference dataset, but it should not supersede AAI for operational or official airport data.
- **OSM:** OSM provides richer geographic shapes for runway/taxiway/apron/terminal geometry where mapped; OurAirports provides structured runway dimensions, end coordinates and standard airport identifiers.
- **UN/LOCODE:** UN/LOCODE can support trade-location identifiers; OurAirports has ICAO/IATA and its own ident. Join through codes/name/country and confidence scoring, not by assuming identical IDs.

It does not detect disruptions and should not be added if OSM + official AAI data already provide sufficient airport geometry/reference for the project.

## 12. Practical testing status

**Completed in this assessment:**
- reviewed official download page, dataset terms and published file list/sizes;
- reviewed official data dictionary for airports, frequencies, runways, navaids, countries and regions;
- confirmed public-domain statement, no-accuracy-guarantee disclaimer and daily generation description.

**Not completed:**
- direct CSV file retrieval from the hosted research container failed due DNS name-resolution failure for the GitHub Pages host; this is an environment access limitation, not evidence the dataset host is down;
- no India airport/runway rows inspected;
- no row counts, null rates, duplicates, coordinate checks or airport-code matching against AAI/FlightAware performed;
- no completeness or currentness check of Indian runway closed flags.

### Suggested local PowerShell validation for Stage C

This is a small, read-only download of public CSV files. It stores them under the temporary directory and prints only selected Indian airport and runway information.

    $base = "https://davidmegginson.github.io/ourairports-data"
    $dir = Join-Path $env:TEMP "ourairports-stage-c"
    New-Item -ItemType Directory -Force -Path $dir | Out-Null

    foreach ($file in @("airports.csv", "runways.csv")) {
        Invoke-WebRequest -Uri "$base/$file" -OutFile (Join-Path $dir $file)
    }

    $airports = Import-Csv (Join-Path $dir "airports.csv")
    $india = $airports | Where-Object { $_.iso_country -eq "IN" }
    "Indian airport records: $($india.Count)"
    $india |
      Select-Object ident, icao_code, iata_code, name, type,
                    latitude_deg, longitude_deg, scheduled_service |
      Format-Table -AutoSize

    $runways = Import-Csv (Join-Path $dir "runways.csv")
    $indiaIdents = @{}
    foreach ($airport in $india) { $indiaIdents[$airport.ident] = $true }

    $indiaRunways = $runways | Where-Object { $indiaIdents.ContainsKey($_.airport_ident) }
    "Indian runway/landing-surface records: $($indiaRunways.Count)"
    $indiaRunways |
      Select-Object airport_ident, length_ft, width_ft, surface, lighted, closed,
                    le_ident, le_latitude_deg, le_longitude_deg,
                    he_ident, he_latitude_deg, he_longitude_deg |
      Format-Table -AutoSize

    Remove-Item $dir -Recurse -Force

Do not use the closed flag as proof of a current closure. Compare it with AAI/NOTAM and airport authority sources.

## 13. Provisional assessment

**Provisional fit: useful low-cost aviation infrastructure/reference dataset; not a core operational disruption source; data quality must be validated regionally.**

Why to retain:
- global airport and runway reference in easy CSV;
- daily updates;
- public-domain terms;
- airport identifiers and coordinates, runway geometry/dimensions and related infrastructure;
- useful joins for dynamic flight/NOTAM sources.

Why not overvalue it:
- no flight status, delays, cancellations, NOTAM or cargo flow;
- no official accuracy guarantee;
- community data can be incomplete or stale;
- overlaps with OSM and AAI for location/infrastructure data;
- runway closed/scheduled_service should not be used as real-time operational truth.

**Stage B disposition:** retain as a medium-priority optional aviation reference source. It may be useful if AAI/ICAO reference data are difficult to access and if local India airport/runway rows pass Stage C validation. It should not be selected automatically if OSM and AAI already supply the required airport identity and geometry.
