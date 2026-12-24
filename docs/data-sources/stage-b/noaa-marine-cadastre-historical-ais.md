# Stage B source assessment — NOAA Marine Cadastre historical AIS data

**Research date:** 2026-12-24  
**Project branch:** \`phase-2/source-feasibility\`  
**Stage:** B — detailed source feasibility  
**Assessment status:** \`DOCUMENTATION_AND_DOWNLOAD_INDEX_VERIFIED\`; no bulk file was downloaded or parsed during this assessment.  
**Source role:** Maritime transport — historical vessel broadcasts, vessel tracks and transit-count products for US coastal/ocean planning.

## 1. What this source provides

NOAA Office for Coastal Management and the Bureau of Ocean Energy Management publish historical Automatic Identification System (AIS) data derived from the US Coast Guard Nationwide AIS (NAIS) terrestrial receiver network.

The main product families are:
1. **Broadcast Point Data:** filtered historical AIS positions and vessel attributes. These are the rawer time-stamped vessel observations.
2. **AIS Vessel Tracks / Tracklines:** derived vessel-track geometries built by connecting point observations with a documented filtering algorithm.
3. **Transit Counts:** derived spatial counts of vessel transits over a period, useful for vessel-density and route-use context.

These products are historical and retrospective. NOAA's January 2024 FAQ explicitly says it does not have access to live AIS feeds and that the most current data it can publish are the data already on the website.

The current InPort catalogue has a **Nationwide Automatic Identification System 2025** data record and a separate **AIS Vessel Tracks 2025** record. The 2025 point-data metadata was updated on 2026-12-16 and identifies a full-year data range of 2025-01-01 through 2025-12-31. The 2025 track product was published on 2026-04-01.

## 2. Official pages and download locations

- Marine Cadastre vessel traffic page: https://hub.marinecadastre.gov/pages/vesseltraffic
- Marine Cadastre data hub: https://hub.marinecadastre.gov/
- AIS FAQ (January 2024): https://coast.noaa.gov/data/marinecadastre/ais/faq.pdf
- AIS data dictionary: https://coast.noaa.gov/data/marinecadastre/ais/data-dictionary.pdf
- 2025 broadcast-point metadata (NOAA InPort): https://www.fisheries.noaa.gov/inport/item/77594
- 2025 broadcast-point daily CSV index: https://noaaocm.blob.core.windows.net/ais/csv2/csv2025/index.html
- 2025 AIS vessel-track metadata: https://www.fisheries.noaa.gov/inport/item/79504
- 2025 track download index: https://ocmgeodatastor1.blob.core.windows.net/marinecadastre/ais/aistrack/index-aistrack.html
- Data citation/terms references are also linked from the FAQ and each NOAA metadata record.

The new Marine Cadastre hub is JavaScript-driven and did not expose readable content through the hosted browser in this pass. The authoritative InPort metadata and direct storage indexes were readable and provide the current-year product details.

## 3. Access method and authentication

This is primarily a **downloadable historical dataset**, not a documented live query API.

Available access patterns:
- public daily bulk-file indexes for broadcast points;
- direct download of daily CSV files from NOAA Azure Blob Storage;
- annual/region products for vessel tracks and transit counts;
- AccessAIS, which allows a user to select a geographic area and time period and request a custom point-data extract.

No API key, OAuth flow or paid subscription is described for these public downloads. The direct daily index and data files are publicly reachable.

AccessAIS constraints documented in NOAA's FAQ/help:
- a custom order cannot exceed **2 GB**;
- only one order per user can be submitted at a time;
- a download link expires after **14 days or five downloads**, whichever happens first;
- AccessAIS returns point data, not trackline or transit-count products (the transit-count layers shown in its interface are reference layers only);
- for larger time periods/areas, NOAA recommends the public bulk download index.

These are download/order constraints, not API request-per-minute quotas.

## 4. Formats and schema

### Broadcast Point Data

- Before 2015: File Geodatabase format.
- 2015 onward: compressed daily CSV files.
- 2025 onward/current 2025 product: daily files use Zstandard compression with \`.csv.zst\` extension.
- Current 2025 data dictionary: https://coast.noaa.gov/data/marinecadastre/ais/data-dictionary.pdf

The 2025 point dataset describes 17 fields:
- \`mmsi\`: Maritime Mobile Service Identity;
- \`base_date_time\`: full UTC timestamp;
- \`longitude\`, \`latitude\`;
- \`sog\`: speed over ground in knots;
- \`cog\`: course over ground;
- \`heading\`;
- \`vessel_name\`;
- \`imo\`;
- \`call_sign\`;
- \`vessel_type\`;
- \`status\`: navigation status;
- \`length\`, \`width\` in metres;
- \`draft\` in metres;
- \`cargo\`: AIS/NAIS cargo-type code;
- \`transceiver\`: AIS transceiver class (A/B).

Important: the \`cargo\` field is an AIS cargo-type code, not the commodity carried in the vessel or a cargo manifest. The dataset does not identify the actual shipment, supplier, consignee, container contents or material grade.

The 2025 dictionary has field-name and type changes compared with 2018–2024. In particular, fields are lower-case, longitude/latitude names changed, types became more explicit, and some invalid/sentinel values are now represented as null. This means 2025 data must not be concatenated with older annual files without a schema-version mapping.

### AIS Vessel Tracks

The 2025 track product is a **GeoPackage** vector dataset with line geometries. Its published attributes include:
- OBJECTID;
- MMSI;
- TrackStartTime and TrackEndTime;
- VesselType;
- Length and Width;
- Draft;
- DurationMinutes;
- VesselGroup.

The documented track-building parameters for the 2025 product are a **30-minute temporal filter and 1-nautical-mile distance filter**. These are derived lines, not the original sequence of every point.

### Transit Counts

Annual transit-count layers are derived spatial summaries/grids rather than vessel-by-vessel event records. NOAA FAQ says transit-count grids from 2015 onward use 100-metre cells. They may be useful for retrospective density comparisons, but they do not provide live incident reports or individual shipment status.

## 5. Actual download size and storage considerations

The public 2025 daily CSV index lists one compressed file per day for the full year. The sampled daily \`.csv.zst\` files are large:
- 2025-01-01: 192.8 MB;
- 2025-06-30: 258.5 MB;
- 2025-12-31: 228.7 MB.

This makes a full-year raw download a **tens-of-gigabytes** exercise before decompression and database indexes. It is not a sensible first test for our laptop or project database. Use a very small time/area selection or one day of data, and filter to a meaningful corridor before considering any larger import.

The 2025 track product is likely more compact and may be a better starting point for route-density research than every raw broadcast point, depending on the question.

## 6. Geographic coverage

This is not a global AIS feed.

NOAA's FAQ says the broadcast points originate from approximately 200 land-based NAIS receiving stations near important navigation routes in:
- the contiguous United States;
- Alaska (with important historical/coverage restrictions);
- Hawaii;
- Guam;
- parts of the Caribbean.

The same FAQ explicitly warns that data are generally unavailable:
- in foreign waters;
- in the Arctic;
- beyond roughly 40–50 nautical miles from the coast.

It does include many inland US waterways, with examples including the Upper Mississippi, Ohio and Missouri rivers.

**Alaska caveat:** some point data exist for Alaska from 2009, but the FAQ says Alaska broadcast data were filtered out of products beginning 2021-03-29 at the request of the Alaska Marine Exchange; trackline and transit-count products also omit Alaska for later years.

**Coverage type:** terrestrial AIS only. NOAA explicitly says it does not possess satellite AIS data. Therefore vessel movements offshore and far from receivers can be underrepresented.

The 2025 vessel-track metadata describes geographic coverage across the contiguous US, Hawaii, Guam, US Virgin Islands and Puerto Rico. It is a US-focused planning dataset, not a global maritime service.

## 7. Timeliness and historical depth

- **Historical depth:** point data back to 2009.
- **2009–2014:** File Geodatabase files.
- **2015 onward:** daily compressed CSV bulk files.
- **2025:** full-year daily files listed in NOAA's public index; associated data record published March 2026.
- **Trackline product:** the 2025 track dataset was published 2026-04-01.
- **Update frequency:** not live. Annual product records and daily files within a completed annual collection are published after collection/processing. No near-real-time feed or operational refresh interval is offered.
- **Point sampling:** NOAA's metadata says original records are filtered to a one-minute frequency rate. This is a sampling/processing choice, not a promise of exactly one record per minute for every vessel.

Do not use these annual files for live disruption monitoring. They are useful for historical baseline analysis, vessel-density experiments, route reconstruction and evaluating whether maritime traffic changed during a past event.

## 8. Reliability and data-quality constraints

NOAA provides unusually useful quality notes:

- Broadcast points are filtered to a one-minute sample rate.
- 2025 metadata states the compilation targets 10-metre horizontal accuracy at 95% confidence, but the presence/absence of records depends on receiver placement, antenna height, vessel transmitter power and radio interference.
- The 2025 metadata says records from all NAIS terrestrial receivers were received, but some regional records (notably Alaska) were filtered from the public products.
- In earlier data, daily file sizes and hourly receiver deliveries vary; NOAA documents known missing/low-record periods, including in 2018.
- Points may appear over land because of GPS/transmission errors or vessel transportation; NOAA advises filtering obvious outliers.
- Some law-enforcement, military and other federal agency vessels are excluded.
- The AIS FAQ says collision/accident events are not explicitly removed, but the data are only the selected AIS fields.
- In 2025, NOAA began using the AIS Vessel Identification Database (AVID) to validate or overwrite missing/incorrect vessel attributes; the metadata says this improved over 10% of total records.
- 2025 daily files use a changed schema and Zstandard compression. Sentinel and out-of-range values are now represented as null in certain fields.
- Older 2009–2014 MMSI values may be encrypted; NOAA provides an unsupported decoding tool.
- AIS records are not guaranteed to be truthful or complete. Vessel type, position, SOG/COG, draft and cargo-type fields require validation.

The FAQ also says:
- vessel ownership is not recorded;
- since 2015, voyage ID and destination are no longer included in the published broadcast point dataset because those values are often incomplete/inconsistent and voyage identification is subjective;
- tonnage and horsepower are not included;
- draft fields and AIS coding conventions changed over time.

The track product can have artificial spatial gaps because it is processed per ocean basin and merged. The 2025 metadata says track generation uses a 1-nautical-mile/30-minute filter and warns AIS signals can create gaps within a vessel track.

## 9. Cost, licence and redistribution

- The point and track datasets are publicly downloadable at no stated download fee.
- NOAA's FAQ says its MarineCadastre AIS data are derived from USCG NAIS and are **free for public use**.
- The FAQ says users may provide derived AIS products on other publicly available websites, provided they cite the data and follow the linked NAVCEN terms/copyright requirements.
- It provides a recommended citation form: Bureau of Ocean Energy Management (BOEM) and National Oceanic and Atmospheric Administration (NOAA), MarineCadastre.gov, dataset layer name and retrieval date.
- NOAA's metadata says data use is intended for coastal and ocean planning. This purpose statement should be respected and should not be mistaken for a separate general-purpose commercial API licence.
- NOAA also points users to USCG NAVCEN's terms for the underlying NAIS data. The USCG sharing page states that NAIS feeds/data may not be retransmitted or used for commercial or other purposes except as approved by USCG. That language concerns the broader NAIS sharing regime; it must not be confused with permission for the public historical derivative data MarineCadastre has already published. For any commercial product or redistribution of underlying raw AIS records, confirm the applicable NAVCEN conditions with NOAA/USCG.

Practical assessment for a student project:
- Historical public data are likely usable for academic analysis and derived public visualisations with proper attribution, based on NOAA's FAQ.
- Preserve NOAA/BOEM/USCG attribution and retrieval metadata.
- Do not redistribute raw daily AIS files as a substitute repository or claim unrestricted commercial rights without reading the applicable terms.
- If SupplySentry2 becomes a commercial product or redistributes raw point records, obtain written confirmation from NOAA/USCG.

## 10. Usage limits

There is no REST API and therefore no published API request-per-minute or monthly quota.

The main access constraints are:
- AccessAIS maximum order size: 2 GB;
- one outstanding order per user;
- download expires after 14 days or five downloads;
- the public bulk index lists very large daily compressed files and should be downloaded selectively.

The practical limit is primarily bandwidth, storage, decompression and processing capacity, not API credits.

## 11. Complementarity with sources already assessed

Potential value:
- **Historical baseline:** real vessel track and density data for the US, useful in retrospective scenario testing.
- **Independent public historical reference:** unlike paid commercial services, its public historical broadcast points and tracks can help validate broad vessel movement/density patterns in US waters.
- **Route/port context:** can support port-arrival/track reconstruction experiments and compare traffic density before/after a historical event.

Limitations and overlap:
- It overlaps with VesselFinder, Kpler/MarineTraffic and PortWatch in describing vessel activity, but differs by being a public, historical, US terrestrial dataset.
- It does not provide global or India-specific coverage, live AIS, port congestion analytics, commodity-specific flows, confirmed cargo or operational incident reports.
- It should not be counted as a core live maritime data provider for a project monitoring international corridors.
- It may still be valuable as a low-cost reference/evaluation dataset if our experiments include US ports or we need an open historical AIS source.

## 12. Practical test status

**Completed in this research pass:**
- reviewed the current NOAA InPort records for 2025 broadcast points and 2025 vessel tracks;
- opened the 2025 public daily CSV index and inspected sample daily file sizes across January, June and December;
- checked the 2025 field dictionary (including the 2025 schema change);
- reviewed NOAA's FAQ for coverage, no-live-feed status, historical start date, file formats, AccessAIS limits, data-quality caveats and reuse/citation;
- reviewed the 2025 track metadata for field list, GeoPackage format, US geographic extent and 1-nautical-mile/30-minute track-building filters.

**Not completed:**
- no daily \`.csv.zst\` file downloaded or decompressed;
- no point records parsed;
- no row count, null rate, timestamp continuity or track-quality experiment;
- no region-level coverage test for any particular US route;
- no local test of AccessAIS ordering.

## 13. Provisional assessment

**Provisional fit: strong free historical/evaluation dataset for US maritime activity; poor fit as a live/global operational source; not approved as a core production source.**

Strengths:
- free public historical point data back to 2009;
- 2025 daily compressed CSV files with 17 documented attributes;
- separate 2025 GeoPackage track product and transit-count products;
- official data quality, format, citation and AccessAIS documentation;
- useful for historical experiments and independent comparison in US waters.

Reasons not to select as a core source:
- no live feed or API;
- limited to US terrestrial receiver coverage and certain US waters;
- no satellite AIS, no foreign-water coverage and generally no data beyond 40–50 miles offshore;
- annual publication lag;
- raw daily point files are large (roughly hundreds of MB compressed per day in the inspected 2025 index), making full-year handling expensive in storage/processing;
- no destination/voyage ID since 2015 and no vessel ownership or actual cargo data.

**Stage B disposition:** keep as an optional historical validation/evaluation dataset if US case studies are relevant. Do not use it as the core maritime monitoring source for global or Indian routes.
