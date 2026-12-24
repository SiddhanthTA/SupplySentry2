# Stage B2 candidate 12 — Geofabrik OSM extracts

**B1 inventory row:** 19  
**B1 disposition:** KEEP (DISTRIBUTION)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for distribution role; exact region extract and derived-data rights require confirmation.

## 1. What this is

Geofabrik operates a download service that packages OpenStreetMap data into regional extracts. It is a convenient distribution method for an OSM snapshot, not a separate underlying map database or an independent source of road events.

## 2. Evidence reviewed

- Geofabrik's [download server](https://download.geofabrik.de/) offers free regional OSM extracts in formats including OSM PBF and GeoPackage.
- The provider says its extracts are normally updated daily.
- Its [technical details](https://download.geofabrik.de/technical.html) explain that the provider updates a local planet copy and splits it into regional extracts, usually once a day around 21:00 CET.
- The public downloads omit contributor usernames, user IDs and changeset IDs; Geofabrik says these are treated as personal data under European data-protection requirements.
- Because the data are derived from OSM, the underlying ODbL obligations remain relevant.

## 3. Project fit and coverage

**Primary role:** reliable, repeatable distribution of a regional transport-network snapshot.  
**Mode:** road network reference; optional rail and other mapped features.  
**Geography:** country/region extracts are available; a Tamil Nadu/India-relevant extract must be selected and checked for boundaries.  
**Time behaviour:** normally daily updates, but a project should pin the exact downloaded file date/checksum rather than assume a live connection.

Geofabrik can reduce download and extraction complexity for the Chennai pilot. It does not improve the underlying completeness of OSM and does not add live road condition data.

## 4. Access, cost and rights

The public download server is offered free of charge. The exact file format and size depend on the selected region. The applicable OSM attribution and ODbL terms must be followed. Verify whether the chosen extract has any additional Geofabrik notices and retain source/version metadata.

## 5. Limitations and risks

- Completeness is inherited from OSM.
- Regional borders may be polygonal/simplified and can include nearby features outside the nominal boundary.
- Daily update timing is not a guarantee that every feature is correct or newly surveyed.
- OSM data are subject to ODbL; do not assume Geofabrik's free download removes those obligations.
- This is a delivery mechanism, so it must not be counted as a second operational source alongside OSM.

## 6. B2 disposition

**Retain as the preferred distribution route for a versioned OSM regional reference extract**, pending exact region selection and licence implementation. Treat OSM + Geofabrik as one underlying reference data layer, not two sources.

## 7. Unresolved questions

1. Which Geofabrik extract best contains Chennai, Ennore, Kamarajar and all pilot road corridors?
2. What is the extract file size and format suitable for the project's local memory/storage limits?
3. How will the retrieved file date, checksum and ODbL attribution be stored?
4. Are Geofabrik terms or notices additional to the underlying OSM licence?

## Sources

- [Geofabrik download server](https://download.geofabrik.de/)
- [Geofabrik technical details](https://download.geofabrik.de/technical.html)
- [OSM Copyright and Licence](https://www.openstreetmap.org/copyright)
- [B1 consolidated matrix, row 19](../../source-screening-stage-b1.md)
