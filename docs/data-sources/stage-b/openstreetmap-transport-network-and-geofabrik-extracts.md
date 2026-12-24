# Stage B source assessment — OpenStreetMap transport network and Geofabrik extracts

**Research date:** 2026-12-24  
**Project branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_VERIFIED; no local extract download or tag-completeness test performed.  
**Source role:** Cross-modal infrastructure reference — road network, railway lines/stations, airports, ports and logistics facilities.

## 1. What OpenStreetMap provides

OpenStreetMap (OSM) is a global, community-maintained geographic database. It maps physical features such as roads, paths, railways, stations, airports, runways, ports, terminals, buildings and other logistics infrastructure.

The raw data is structured as:
- **Nodes:** coordinate points.
- **Ways:** ordered sequences of nodes, commonly used for roads, rail lines and boundaries.
- **Relations:** collections of nodes/ways/other relations that describe complex features, including route relations, multipolygons and administrative boundaries.
- **Tags:** key-value attributes attached to those elements, for example highway=primary or railway=rail.

This is a **static/periodically refreshed infrastructure reference**, not a live traffic, train movement, aircraft position, road closure, port status or shipment feed.

### Main useful transport tags

| Transport / feature | Common OSM tags | What they describe |
|---|---|---|
| Road network | highway=motorway, trunk, primary, secondary, tertiary, residential, service | Road class and function in the network |
| Railway infrastructure | railway=rail, railway=station, railway=yard, railway=siding, railway=halt | Rail lines, stations and associated facilities |
| Rail attributes | gauge, electrified, voltage, frequency, usage, service | Track gauge, electrification, intended use and railway service type |
| Airports | aeroway=aerodrome, runway, taxiway, apron, terminal, heliport | Airport and physical aviation infrastructure |
| Ports / logistics | port/harbour and facility tags, industrial/logistics land-use tags, named terminals | Mapped ports, terminals and logistics sites, where contributors have recorded them |

The tags are community conventions, not a centrally enforced schema. Different countries and contributors may map the same real-world feature with different completeness and detail. The value of a tag also has to be interpreted according to the OSM tagging documentation, not by its name alone.

The main OSM data model and relevant tag references:
- https://wiki.openstreetmap.org/wiki/Data_model
- https://wiki.openstreetmap.org/wiki/Key:highway
- https://wiki.openstreetmap.org/wiki/Railways
- https://wiki.openstreetmap.org/wiki/Aeroways

## 2. Official data and access options

- OSM data/licence: https://www.openstreetmap.org/copyright
- Planet and extract information: https://wiki.openstreetmap.org/wiki/Planet.osm
- OSM Foundation API usage policy: https://operations.osmfoundation.org/policies/api/
- Geofabrik free extracts: https://download.geofabrik.de/
- Geofabrik extraction/update technical details: https://download.geofabrik.de/technical.html
- India extract: https://download.geofabrik.de/asia/india/index.html
- India Southern Zone extract: https://download.geofabrik.de/asia/india/southern-zone/
- Overpass API documentation and public-instance policies: https://wiki.openstreetmap.org/wiki/Overpass_API
- OSM attribution guidelines: https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
- ODbL legal FAQ: https://osmfoundation.org/wiki/Licence_and_Legal_FAQ

There are three different ways to obtain data. They should not be confused:

### A. Geofabrik extracts — recommended bulk-data route

Geofabrik is a third-party provider of free regional downloads derived from OSM. It offers:
- raw OSM PBF (.osm.pbf);
- selected GeoPackage (.gpkg.zip) and Shapefile (.shp.zip) extracts for many regions;
- change files (.osc.gz) to keep a downloaded regional extract up to date;
- machine-readable index of available areas and downloads.

The public download service is free of charge. It normally updates country/region extracts daily. The free downloads exclude contributor usernames, user IDs and changeset IDs; full contributor metadata is not provided through the public download server.

Geofabrik's PBF is the complete unfiltered OSM dataset for that region (without edit history). Shapefile packages are selected/filtered layers, not a complete copy of the OSM dataset.

### B. Overpass API — small, targeted read-only queries

Overpass is a separate read-only query service in the OSM ecosystem. It accepts Overpass QL or XML queries, commonly via HTTPS POST, and returns structured OSM elements with geometry/tags in XML or JSON.

It is suitable for a small, one-off query such as retrieving roads, railway lines or airport/port objects within a limited bounding box. It is not a globally guaranteed service and public instances have different usage policies and capacity.

The currently documented FOSSGIS main instance policy says it is for community use, one-off manual queries and scripts that help quality-assure OSM. Use in apps/websites that only consume OSM data is strongly discouraged; commercial app/website usage is generally against that instance's policy. It warns public instances can become overloaded. Do not build a production connector around a shared community Overpass server without checking the selected host's current terms and obtaining permission if required.

A different Overpass provider may publish a different quota or offer a paid plan. There is no single universal Overpass rate limit.

### C. OpenStreetMap editing API — not the right read-only service

OSMF's API usage policy explicitly says the core editing API exists to edit map data, not for read-only projects. It can block clients without notice if they affect service levels. Large/frequent data users should use planet/extract downloads or other alternatives.

Do not use the main OSM editing API for periodic bulk data collection.

## 3. India-specific download size and suitability

The current Geofabrik India page (checked 2026-12-24) lists:
- full India latest PBF: approximately **1.6 GB**;
- full India free GeoPackage: not available on that page;
- full India free Shapefile package: not available on that page;
- regional sub-extracts are available.

The India Southern Zone page lists:
- latest PBF: approximately **536 MB**;
- latest GeoPackage package: approximately **1.2 GB**;
- latest Shapefile package: approximately **1.2 GB**.

The latest Southern Zone files observed on the page were less than one day old. The exact boundary needs to be inspected before assuming it covers every target state/corridor. The PBF is smaller than the GeoPackage/Shapefile package, although it requires an OSM-aware importer or filter.

For our laptop and PostGIS, do **not** download full India just to test feasibility. A very small Overpass bounding-box sample or a targeted local extraction from the regional PBF is the sensible first experiment. The report does not assume that Southern Zone is the final geographic scope.

## 4. Formats and integration shape

| Access path | Format | Notes |
|---|---|---|
| Geofabrik full regional dataset | OSM PBF (.osm.pbf) | Compact, complete OSM data for the region; use Osmium, osm2pgsql, imposm or another OSM parser |
| Geofabrik processed extract | GeoPackage / Shapefile | Selected layers and tags; formats and layer selection vary by region |
| Geofabrik change updates | .osc.gz | OSM change files for synchronising regional extracts |
| Overpass API | JSON or XML | Targeted OSM elements, tags and geometry |
| OSM Planet | PBF | Complete global database extract; far too large for our initial project test |

OSM is not a simple table with one fixed schema. Different feature classes use different tags. A good integration stores the original OSM element type, element ID, geometry, tags and source timestamp/version where available, then maps only the required tags into project-level fields.

Do not flatten all tag values into rigid columns prematurely. Preserve the raw tags so that an unfamiliar or newly added attribute is not lost.

## 5. Coverage

OSM is global and covers all transport modes, but **global coverage does not imply equal completeness or accuracy**.

- Road geometry is often well mapped in cities and major road corridors, but minor roads, access restrictions, turn restrictions, surface types and private/industrial roads can be missing.
- Railway lines, stations, yards, sidings and attributes such as gauge/electrification may be mapped, but completeness varies by country and region.
- Airports, runways, taxiways, aprons and terminals can be mapped, but operational status and exact facility detail vary.
- Ports and logistics sites can be mapped, but port boundaries, individual berths and inland cargo facilities are not guaranteed to be complete.

OSM has local contributor communities and may be more detailed in some regions than others. We should sample the specific Indian and international corridors relevant to the project rather than treating country coverage as a quality score.

## 6. Freshness and history

- The central OSM database is continuously edited; the broader planet data can be synchronised through minutely diffs.
- Geofabrik says its regional extracts are normally updated daily, with its planet copy refreshed around 21:00 CET and region extracts produced from that copy.
- Geofabrik also offers .osc.gz diff updates between successive regional extracts.
- Public Geofabrik downloads do not include the full edit history. Full history extracts are separate and require a contributor login on its internal server.
- Overpass results include the OSM base timestamp for the data snapshot. Historical/attic query support depends on the chosen Overpass instance and its retention.

This frequency is useful for reference-map maintenance, not a live operational event feed. A recently edited road geometry does not establish when a road opened, whether a closure is active, or whether a train is running.

## 7. Cost, authentication and limits

### Geofabrik
- Cost: public regional extracts are free to download.
- Authentication: no login/API key for public extracts.
- Request quota: no public requests-per-minute or monthly quota was found for ordinary file downloads.
- Practical limits: bandwidth, file size, available disk, download throughput and processing time.
- India full PBF is about 1.6 GB; Southern Zone PBF about 536 MB at the time checked.
- Download only what is required. Use timestamped files and checksum files for reliable downloads; use .osc.gz diffs to avoid redownloading full extracts.

### Overpass
- There is no universal quota. Limits differ by server.
- The FOSSGIS public instance policy is community-oriented and discourages app use; large or frequent requests can overload it.
- Other Overpass services may require API keys, be paid, or publish their own quotas.
- Do not interpret a public instance that currently answers as a guaranteed production service.
- If repeated or high-volume access is required, use downloaded regional extracts or run a controlled/self-hosted service.

### Core OSM editing API
- Not designed for read-only data consumption; avoid it for our source collection.

## 8. Licensing and public display

OSM data is licensed under the **Open Database License (ODbL 1.0)**.

Core obligations:
- attribute OpenStreetMap and its contributors;
- make clear the database is available under ODbL;
- if OSM data or a Derivative Database is distributed, the distributed OSM data/Derivative Database must remain under ODbL (share-alike);
- a Produced Work (such as a rendered map image or a larger presentation) can use other terms, but the OSM Foundation's legal guidance says recipients must be offered the underlying data and any Derivative Database, or a means of creating them, upon request;
- whether the project's output is a Produced Work, Derivative Database or Collective Database depends on how OSM and other independent data are combined.

This matters for SupplySentry2 because the project may store OSM-derived road/rail graph data in PostgreSQL and expose it through a public dashboard. We must decide whether our combined network database becomes a derivative database or whether source layers remain independent in a collective database. Keep OSM data logically separated and retain source/licence provenance where appropriate; do not assume that adding a separate OSM layer automatically subjects every other source or the entire application to ODbL. Review the OSMF legal guidance for the exact design before publishing a database dump or public API.

The OSMF attribution guidelines and licence FAQ are the authoritative starting points. If a commercial product or more complex derivative database is later planned, get legal review.

## 9. Reliability and data-quality risks

Strengths:
- broad global coverage across road, rail and aviation infrastructure;
- includes actual geometry/topology and a wide set of attributes;
- unique OSM element type/ID can help track mapped feature identity;
- open data with public download and change-update options;
- can provide a consistent base network for route/corridor overlays.

Risks:
- community-maintained, not an official government inventory;
- completeness and tagging practices vary by region and mode;
- roads/rail lines may be disconnected, incorrectly classified or missing restrictions;
- an OSM feature's existence does not prove that it is currently open or operational;
- tags such as access, service, usage and electrification may be absent or stale;
- map geometry does not encode real-time congestion, road closures, train movements or flight schedules;
- port/airport/station points and terminals may be incomplete or not aligned to exact logistics gates/berths;
- ODbL obligations must be handled carefully in a public project.

Any route graph generated from OSM needs topology/connected-component checks, one-way/access restrictions, bridge/tunnel handling, turn restrictions, mode-specific filtering and comparison against an authoritative route/transport source.

## 10. Complementarity with SupplySentry2

OSM provides the static infrastructure layer that live event/operations feeds generally do not.

- **HERE or TomTom:** OSM supplies the road graph and geometry; HERE/TomTom supplies dynamic incident/flow observations.
- **Network Rail / Darwin / future Indian rail sources:** OSM supplies mapped rail lines/stations/yards; operational railway feeds supply actual train movement and disruption.
- **FlightAware / Cirium / AAI:** OSM can contribute airport and physical infrastructure geometry; flight status and NOTAM sources provide operations/restrictions.
- **UN/LOCODE:** UN/LOCODE supplies standard trade-location codes; OSM supplies detailed geometry and local mapped infrastructure. Their IDs are not guaranteed to join directly, so use name, country, IATA/locode tags and spatial matching with confidence scoring.
- **WPI:** WPI supplies nautical port attributes; OSM may supply local port/terminal geometry and nearby access roads/rail links.

It does not compete directly with HERE/TomTom or train/flight operations feeds because it answers a different question: where the infrastructure is and how the mapped network connects.

## 11. Practical testing status

**Completed in this assessment:**
- reviewed official OSM data model and key road, rail and airport tag references;
- reviewed OSM Foundation data usage policy and confirmed the editing API is not for read-only projects;
- reviewed ODbL attribution, share-alike and Produced Work / Derivative Database guidance;
- reviewed Geofabrik public download and technical documentation;
- inspected current India and Southern Zone download listings, sizes and update timestamps;
- confirmed daily regional extract process and .osc.gz update availability.

**Not completed:**
- no Overpass query executed;
- no PBF/GeoPackage/Shapefile downloaded;
- no road/rail/airport/port feature counts or completeness test;
- no graph connectivity or route calculation experiment;
- no South India boundary overlay test;
- no PostGIS import or licence classification of a combined project database.

### Suggested small Overpass query for Stage C

Use a small bounded area around a test corridor only. The following Overpass QL returns nearby road and rail ways in JSON; replace the bounding box with a carefully chosen small area before execution.

    [out:json][timeout:25];
    (
      way["highway"](11.00,76.90,11.10,77.00);
      way["railway"~"rail|subway|light_rail"](11.00,76.90,11.10,77.00);
    );
    out geom;

The numbers above are an illustrative bounding box around a small Coimbatore-area sample, not a validated corridor boundary. A later test should also sample an airport and a port/terminal and check the response timestamp, element count, tag distribution and geometry completeness. Use a User-Agent that identifies the project and do not run parallel/high-frequency queries against shared public services.

## 12. Provisional assessment

**Provisional fit: high-value cross-modal infrastructure reference; not a live disruption source; ODbL and regional completeness require care.**

Why to retain:
- global road/rail/airport/port infrastructure data;
- geometry/topology useful for corridor mapping and event-to-route matching;
- open downloads, no key required for Geofabrik public extracts;
- daily regional extracts and incremental diffs;
- Southern Zone PBF is available at a more manageable size than all of India.

Why not overstate:
- uneven community mapping completeness;
- no live conditions or operational status;
- public Overpass servers are not a guaranteed production service;
- OSM editing API is not a read-only endpoint;
- ODbL share-alike/Produced Work implications need proper design;
- full India PBF is large and may be unnecessary.

**Stage B disposition:** retain OSM via regional Geofabrik extracts as a high-priority cross-modal infrastructure reference candidate. Prefer downloaded/cached regional extracts over recurring public Overpass polling for larger workloads. For Stage C, start with a small bounding-box query or a limited Southern Zone sample, then check road/rail connectivity and matching to UN/LOCODE, WPI and operational source locations.
