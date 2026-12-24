# Stage B2 candidate 11 — OpenStreetMap (OSM)

**B1 inventory row:** 17  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for network-reference role; local feature completeness and licence implementation require review.

## 1. What this is

OpenStreetMap is a community-maintained geographic database containing roads, paths, railways, ports, airports and other mapped features. For this project it is a reference network and asset-geometry source, not a live traffic or disruption feed.

## 2. Evidence reviewed

- OSM's official [Copyright and Licence page](https://www.openstreetmap.org/copyright) states that the database is licensed under the Open Database License (ODbL). Users may copy, distribute, transmit and adapt the data with attribution; certain public distribution of altered or built-upon databases carries share-alike obligations.
- The same page explains that required attribution depends on how the data is used, including map display, printed output and data distribution.
- OSM's data is community contributed. Feature presence and completeness can vary by place, feature class and local editing activity.

## 3. Project fit and coverage

**Primary role:** transport network geometry and facility reference.  
**Mode:** road, with optional rail features and some mapped port/airport assets.  
**Geography:** global, but completeness is uneven and must be measured in the pilot region.  
**Time behaviour:** community edits occur continuously; a reproducible project snapshot should be versioned with its retrieval timestamp.

OSM can provide a road graph and geometry for matching external incidents or hazard areas to routes. It does not tell us whether a road is currently open, congested or safe. OSM road tags should not be mistaken for official operating restrictions.

## 4. Access, cost and rights

The database is open under ODbL with attribution and share-alike conditions. The public OSM website's API is not a bulk-extraction service; for a repeatable project dataset, use a suitable regional extract or a provider whose terms fit the query volume. Keep OSM attribution visible and make the database licence clear where required.

## 5. Limitations and risks

- Road coverage, road class tags, access restrictions and facility entrances may be incomplete or stale.
- OSM geometry is not necessarily suitable for heavy-vehicle routing without additional restrictions and validation.
- Data-derived database distribution can trigger ODbL share-alike conditions; architecture and publication decisions need rights review.
- Live traffic, incident and official-closure status must come from separate providers.
- A map or network extract is not proof that a route is passable for a specific truck or cargo.

## 6. B2 disposition

**Retain as a core reference layer**, subject to local quality checks and correct ODbL compliance. Use one dated regional extract rather than repeatedly querying the public OSM API. Do not count OSM as an operational disruption source.

## 7. Unresolved questions

1. Does the Chennai–Ennore extract include the required port gates, industrial roads and connecting network?
2. Are highway classes, access restrictions, bridge/tunnel and one-way tags sufficiently complete?
3. How will route graphs and derived databases be distributed so ODbL requirements are met?
4. What exact attribution will appear in maps, reports and exported data?

## Sources

- [OpenStreetMap Copyright and Licence](https://www.openstreetmap.org/copyright)
- [Open Data Commons ODbL](https://opendatacommons.org/licenses/odbl/1-0/)
- [B1 consolidated matrix, row 17](../../source-screening-stage-b1.md)
