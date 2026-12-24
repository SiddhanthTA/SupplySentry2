# Stage C — Geofabrik / OpenStreetMap Regional Extract Validation Plan

**Research date:** 2026-12-24  
**Branch:** \`phase-2/source-feasibility\`  
**Source role:** Road-network and transport-facility reference layer  
**Selected distribution route:** Geofabrik public OSM extract server  
**Selected region:** India — Southern Zone  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Status:** **USER-RUN BOUNDED TECHNICAL SCREEN COMPLETE; CONDITIONAL PASS FOR STATIC ROAD REFERENCE AND RIGHTS REVIEW**

## 1. Why this source and this extract

OpenStreetMap is the underlying map dataset. Geofabrik is the distributor used to obtain a regional snapshot; it is not a separate map source or connector.

The project needs a road/facility reference layer for the mandatory road transport mode. The source should help us identify road classes and geometry, access restrictions, road attributes, and possible connections near the two pilot ports. It is not a live traffic, road-closure, shipment-status or routing service.

The Geofabrik India page currently lists six large subregions rather than a Tamil Nadu-only extract. Its Southern Zone page lists the public \`southern-zone-latest.osm.pbf\` at approximately **536 MB** at research time, compared with approximately 1.2 GB for its free GeoPackage and Shapefile packages. The public PBF is therefore the smallest full-data option listed for the region. The exact live size and extent will be rechecked before download; do not rely on the snapshot size in this report.

The script checks the published Southern Zone extent GeoJSON against both port reference coordinates before downloading. This prevents spending bandwidth on a regional extract that does not cover the pilot.

## 2. Official documentation findings

- Geofabrik says its public regional extracts are normally updated daily. Its technical page describes the extract process and says \`.osc.gz\` difference files are available to update an existing extract.
- The \`.osm.pbf\` files contain raw OSM objects for the region, without historical edit versions. Geofabrik's public download files omit contributor usernames, user IDs and changeset IDs; its technical page says those fields have been absent from public files since May 3, 2018.
- Geofabrik warns that extract boundaries are polygon-based, sometimes simplified or buffered, and that large ways/multipolygon relations crossing the boundary may cause some neighbouring data to be included. The pilot must therefore be checked against the actual published extract boundary and the downloaded object data.
- The public Geofabrik page identifies OpenStreetMap Contributors as the data creators and displays ODbL 1.0 as the licence.
- OSM Foundation's copyright page says OSM data are licensed under the Open Database License (ODbL). Users must credit OpenStreetMap and its contributors and make clear that the data are available under the ODbL. If altered or built upon data are distributed, the ODbL share-alike obligations need to be considered for the resulting database. The precise obligations for the project's eventual database, public dashboard and distribution model need a separate review; this research note is not legal advice.
- PyOsmium is the parser selected for the PBF. Its official documentation explains that ways store references to nodes rather than line coordinates, and that a location cache is needed to reconstruct way geometry. It also warns that some ways can have missing node locations or incomplete geometries. A disk-backed sparse location index is used to limit RAM use on Windows.
- PyOsmium 4.4.0 publishes a CPython 3.12 Windows x86-64 wheel. The test pins that version for repeatability.

## 3. One consolidated local test batch

A single script has been added:

\`experiments/source-probes/stage-c/probe_geofabrik_osm.py\`

It uses Python 3.12, the standard library and PyOsmium 4.4.0. It does not modify PostgreSQL, application code, production data, agents or frontend files.

### F1 — Source access and live extract metadata

The script makes a bounded request set:

1. GET the official Southern Zone region page.
2. HEAD the latest PBF file to record its live content length, Last-Modified header, ETag and content type.
3. GET the small MD5 sidecar.
4. GET the published extract extent GeoJSON.
5. GET the PBF once, only after the preflight and explicit console confirmation.

No automatic retries are made. The PBF size is capped at 1 GB by the script. If the server does not publish a usable Content-Length, if the file exceeds the safety cap, or if the output drive does not have at least 2.5 times the live PBF size plus 200 MiB free, the script stops before downloading.

### F2 — Integrity and format

For the downloaded PBF, record:

- actual bytes and download duration;
- expected provider MD5 and locally computed MD5 comparison;
- locally computed SHA-256;
- successful parsing of the full PBF by PyOsmium;
- PBF object counts by node, way and relation.

A successful HTTP response alone is not a pass. The MD5 must match, and the PBF parser must read the full file.

### F3 — Regional coverage and pilot geography

Before downloading, test whether the published Southern Zone extent contains both Chennai Port and Kamarajar Port reference coordinates.

After parsing, inspect the actual PBF for nodes inside the established pilot bounding box:

- longitude 79.0 to 82.0;
- latitude 12.0 to 14.0.

The script records the coordinate bounds of all nodes in the extract, local node counts, and tagged local nodes. Port/facility candidates are searched using common OSM tags such as \`landuse=port\`, \`industrial=port\`, \`seamark:type=harbour\`, \`harbour\`, \`port\`, \`man_made=pier\`, \`man_made=quay\` and \`waterway=dock\`. It also checks names containing the pilot port/area terms Chennai, Kamarajar, Ennore, Kattupalli and Royapuram.

A tag or name match is only a candidate feature. It is not treated as an authoritative port boundary or complete asset inventory.

### F4 — Road-network content and geometry

For every \`highway=*\` way in the PBF, the script counts regional highway classes. For ways touching the pilot bounding box, it records:

- OSM way ID, name and reference;
- \`highway\` classification;
- whether its class is in the script's vehicle-road candidate set;
- surface, smoothness, maxspeed, lanes, oneway, access, motor-vehicle, motorcar, HGV, bridge, tunnel and junction tags;
- number of node references and number with valid resolved coordinates;
- missing node locations and whether at least two node coordinates are resolved;
- road segments clipped to the pilot box and estimated segment length inside it.

Length is calculated from clipped line segments using great-circle distance between coordinates. It is an approximate screening measure in WGS84, not an engineering measurement or a route-cost calculation.

The script also reports a simple road-node way-membership degree count (endpoint, through-node and degree-three-plus candidates). This is not a complete routable graph. It cannot establish that crossings are at grade, that a road is legally traversable by trucks, or that an end-to-end route exists.

### F5 — Road access and attribute usefulness

For local highway ways, report how often name, reference, surface, smoothness, maxspeed, lanes, oneway, access and vehicle restriction fields are populated. Record actual values for access-related fields, including \`access\`, \`motor_vehicle\`, \`motorcar\` and \`hgv\`.

Do not assume missing values mean a road is unrestricted. Do not assume \`highway=service\` or another classification is suitable for heavy vehicles without checking its access tags and local meaning.

The script counts road ways with vertices within 5 km and 25 km of the port reference points. These are nearest-vertex screening counts, not exact line-to-point distances or proof of a drivable port entrance.

### F6 — Update/freshness and rights evidence

Record Geofabrik's live extract page metadata and the PBF's Last-Modified header. The official documentation describes daily regional updates and \`.osc.gz\` diffs, but this bounded test does not download/apply a diff or run a second snapshot comparison. This source is evaluated as a reference snapshot, not a live event feed.

Review the ODbL attribution and share-alike obligations separately from technical access. For the current research stage, preserve the source URL, retrieval date, extract version/metadata and required attribution. Do not assume that public download automatically resolves persistent storage, derived-database, dashboard or redistribution obligations.

## 4. Installation and run command

Install the pinned parser wheel once:

~~~powershell
py -3.12 -m pip install --only-binary=:all: osmium==4.4.0
~~~

Then run the complete batch from the repository root:

~~~powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\probe_geofabrik_osm.py
~~~

The script prints the live extract size and checks available disk space. It asks for the exact word \`DOWNLOAD\` before fetching the PBF. If the project folder is on a drive without enough free space, select a suitable external-drive destination (replace the example path with the actual mounted drive):

~~~powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\probe_geofabrik_osm.py --output-dir "E:\\SupplySentry2-StageC\\geofabrik-osm"
~~~

The script will not overwrite an existing PBF whose size or MD5 differs from the live provider file. Move an old file aside or choose a new output directory deliberately if a new snapshot is required.

## 5. Expected local outputs

All files are local and must not be committed to Git:

- \`summary.json\` — provider metadata, file integrity, PBF parse results, spatial coverage, quality metrics, road attribute coverage, rights notes and limitations.
- \`pilot_road_features.csv\` — local highway ways and their selected tags/geometry diagnostics.
- \`pilot_asset_features.csv\` — local candidate port/facility features and matching target names.
- \`road_class_counts.csv\` — regional versus pilot-bbox highway class counts and clipped length estimates.
- \`southern-zone-latest.osm.pbf\` — downloaded regional extract, stored in the output root and excluded from Git.
- Temporary node-location index — disk-backed and removed after scanning when possible.

The default output directory is covered by the existing \`.gitignore\` rule for \`data/source-experiments/stage-c/\`. If an external output directory is used, it remains outside the repository.

## 6. Review and disposition criteria

- **Technical retrieval/integrity pass:** provider endpoints respond, live file size is known, MD5 matches and the complete PBF parses.
- **Pilot coverage pass:** the published extent includes both pilot ports and actual PBF objects/roads appear in the pilot area.
- **Road-data usefulness:** vehicle-relevant highway classes, local road geometry, access attributes and reasonable node-location completeness are present. All attribute missingness is reported rather than hidden behind a single score.
- **Facility-reference usefulness:** port/facility tag and target-name matches are reported. Missing tag matches do not automatically mean OSM lacks a facility; mapping may use other tags or incomplete names.
- **Conditional:** a technical pass with material local coverage/geometry gaps, missing important access fields, or unresolved intended-use rights.
- **Fail for this pilot role:** the selected extract does not cover the pilot, the PBF cannot be validated/parsed, or the pilot area contains no usable highway ways.

No minimum number of port-tagged objects is invented as a pass criterion. The actual records and limitations will be reviewed together. A technical pass does not mean complete road coverage, truck-route suitability, ODbL clearance for every use, or approval for production integration.

## 7. Explicit non-goals

This batch does not test:

- live traffic speed, incidents, congestion or road closures;
- a route planner or end-to-end truck routing;
- whether a road is physically passable today;
- complete port polygons, gates or terminal access boundaries;
- all Indian states or alternative Geofabrik regions;
- OSM tile rendering, map tiles or geocoding services;
- applying daily OSM change files or maintaining a continuously updated local database.

Those are separate capabilities or later tasks. Do not enlarge this batch into an OSM service/API integration.

## 8. Official references

- [Geofabrik Southern Zone download page](https://download.geofabrik.de/asia/india/southern-zone/)
- [Geofabrik download technical details](https://download.geofabrik.de/technical.html)
- [OpenStreetMap Copyright and Licence](https://www.openstreetmap.org/copyright)
- [PyOsmium — Working with Geometries](https://docs.osmcode.org/pyosmium/latest/user_manual/03-Working-with-Geometries/)
- [PyOsmium — Iterative Data Reading](https://docs.osmcode.org/pyosmium/latest/reference/File-Processing/)
- [PyOsmium on PyPI](https://pypi.org/project/osmium/)


## 9. User-run batch results and disposition — 2026-12-24

**Run:** 20261224T132706Z. The user ran the complete probe locally. It finished at 13:59:03Z, about 31 minutes 57 seconds after its 13:27:06Z start. The full PBF scan itself took 1,769.157 seconds (about 29 minutes 29 seconds).

### F1/F2 — access, coverage metadata and file integrity: PASS

- The region page, PBF HEAD, MD5 sidecar and extent GeoJSON all returned HTTP 200.
- The live PBF was 562,319,715 bytes (536.27 MiB). Its Last-Modified header was Thu, 24 Dec 2026 00:13:59 GMT. The page did not expose a separate OSM data-cutoff value in the captured metadata.
- Both Chennai Port and Kamarajar Port reference coordinates fell inside the published Southern Zone extract extent.
- Disk preflight passed with 49.47 GiB free against an approximately 1.50 GiB reserve.
- One PBF download completed in 85.397 seconds. The local MD5 matched the provider sidecar: 81597ca8d156ac1d259d533d838df6cb. SHA-256: 630ace451a0f05dc15a398b88bc18ab2c46bdaaa58007ed6b23545e3ca85acfd.
- PyOsmium 4.4.0 parsed the full file. The extract contained 78,399,217 nodes, 11,707,105 ways and 48,552 relations.

### F3/F4 — pilot geography and road geometry: PASS WITH SCOPE LIMITATIONS

- The pilot bounding box contained 4,423,576 nodes, including 80,648 tagged nodes, and 288,514 highway ways.
- All 2,388,052 node references belonging to the local highway ways had valid resolved locations. Missing node locations: zero. All 288,514 local highway ways had at least two resolved nodes.
- The scan clipped 2,085,219 road segments to the pilot box. Estimated clipped length was 79,629.492 km across all highway classes.
- The CSV's explicit vehicle-road-class allowlist marked 274,961 ways (95.3%) as vehicle-road candidates, with about 74,527.072 km of clipped length. This is a classification shortlist, not proof that the road is legally or physically suitable for a truck.
- Among those vehicle-road candidates, 5,961 ways had a vertex within 5 km of Chennai Port and 94,779 within 25 km. For Kamarajar Port, the counts were 600 within 5 km and 36,793 within 25 km. The nearest mapped road vertices were 0.025 km from the Chennai reference point and 0.646 km from the Kamarajar reference point.
- These are nearest-vertex screening measures. They do not prove an entrance connection, road continuity, at-grade junctions or an end-to-end truck route.

### F5 — access and attribute usefulness: CONDITIONAL

Across all 288,514 pilot highway ways, populated attributes were sparse: name 9.75%, ref 3.66%, surface 6.54%, maxspeed 0.90%, lanes 2.49%, oneway 6.00%, access 8.33%, motor_vehicle 0.32%, motorcar 0.05%; only two ways had an hgv tag. Missing values must remain unknown, not be interpreted as unrestricted access.

This means the extract is useful for static road geometry and broad road-class context, but it is not sufficient by itself to determine heavy-goods-vehicle restrictions, truck suitability or current road conditions. The source should be paired with a suitable traffic/incident or authoritative restriction source for operational road-risk decisions.

### Export-level consistency check

- The road CSV contains 288,514 rows with 288,514 unique OSM way IDs; no duplicate road IDs were found.
- The asset CSV contains 2,089 rows with unique (object type, OSM ID) keys; no duplicate asset keys were found.
- The regional highway-tag inventory contains 14 values with no corresponding pilot-bbox ways. This group includes ordinary non-motorway categories as well as unusual raw values such as "NH 44", "bridge" and "Sri Lakshmi Apartments". They are preserved as raw OSM tag values, not treated as a normalized road-class taxonomy. The pilot-bbox class counts themselves did not contain these values.

### F3 — port/facility candidates: CONDITIONAL

- The asset CSV contains 88 rows flagged by the selected port/facility tag rules: 3 nodes, 84 ways and 1 relation. Seven of these also matched the pilot-name terms. Examples include Chennai Port Trust, the Chennai Port relation, Kamarajar Port Limited, Ennore Minor Port, Kattupalli Port, the L&T Kattupalli shipyard and Kattupalli Container Terminal.
- Many other tag candidates are generic piers, docks or quay-like features. The separate target-name matching is deliberately broad: it also catches unrelated places and businesses containing words such as Chennai or Kamarajar. Name matches must not be counted as port assets.
- Way and relation rows in the asset CSV do not contain assembled line/polygon geometry; they carry placeholder geometry descriptions. The PBF contains the source objects, but this CSV alone is not a usable port-boundary layer or complete terminal inventory.

### F6 — freshness and rights: OPEN

The PBF Last-Modified value provides a snapshot timestamp, not proof of completeness or live update behaviour. This batch did not apply a daily diff or compare two snapshots. OSM's ODbL attribution and share-alike requirements were reviewed at a high level, but the project's exact database, dashboard and redistribution model still needs an intended-use review before integration. See the official [OSM copyright and licence page](https://www.openstreetmap.org/copyright) and [OSM Foundation licence FAQ](https://osmfoundation.org/wiki/Licence_and_Legal_FAQ).

### Final Stage C disposition

**Bounded technical screen complete. Conditional pass for a static road-network/reference layer.** The extract covers the pilot, downloaded with verified integrity, parsed completely and supplied extensive local road geometry with no unresolved way-node locations. It is worth retaining as the static geographic foundation for the road mode.

Do not use this result to claim truck-route readiness, HGV compliance, live congestion/closures, verified port access or authoritative port boundaries. Attribute sparsity and ODbL intended-use review remain explicit conditions. No production integration is approved. No second PBF download or full scan is required for this initial Stage C screen.

The user-provided summary and CSV outputs remain local and are excluded from Git; only this research record is committed.
