# NGA World Port Index (WPI): Reference-Data Assessment

**Source:** National Geospatial-Intelligence Agency (NGA), World Port Index (WPI), Publication 150  
**Research branch:** `phase-2/source-feasibility`  
**Research date:** 2026-12-25  
**Stage C disposition:** **DEFERRED, NOT REJECTED**  
**Proposed role:** Periodically refreshed maritime port-reference dataset  
**Live operational feed required:** **No**

## 1. Executive assessment

The World Port Index is a catalogue of selected ports and shipping facilities. It provides relatively stable descriptive and geographic information about ports, rather than a stream of live port activity.

SupplySentry does **not** need to query WPI continuously or require a live feed. If a usable official dataset can be obtained, the appropriate design is to retrieve a complete snapshot, validate it, load the relevant records into our own PostgreSQL/PostGIS database, and let the application and agents read from that local reference layer.

A six-month review/update interval is a reasonable **initial operating proposal**, not a verified NGA publication schedule or a guarantee that every record changes only twice a year. WPI's online content has been described in the source documentation as updated monthly. The project should therefore check for a newer edition or snapshot at a chosen review interval (initially every six months), compare it with the stored version, and apply only validated changes. If an important port attribute is known to have changed sooner, an earlier refresh can be triggered.

The current Stage C deferral is due to unsuccessful access attempts from the user's environment, not evidence that WPI is poor-quality or unnecessary. No WPI records were retrieved in those attempts, so this research has **not** established India coverage, Chennai/Kamarajar coverage, schema quality, field completeness or the actual incremental value of WPI records.

## 2. What information WPI contains

WPI's field guide describes information in several groups:

### Port identity and location
- WPI number and main/alternate port names.
- UN/LOCODE cross-reference, where populated.
- Country/region information and latitude/longitude.
- Nautical publication and chart references.

### Harbor and vessel characteristics
- Harbor size, type, use and shelter.
- Tidal range, entrance width and channel depth.
- Anchorage depth and cargo-pier depth.
- Oil-terminal and LNG-terminal depth.
- Maximum vessel length, beam and draft.

### Facilities, restrictions and services
- Container, wharf, anchorage, oil and LNG facilities.
- Entrance restrictions and other harbor characteristics.
- Pilotage, tug assistance and related services.
- Vessel Traffic Service (VTS) and Traffic Separation Scheme (TSS) fields.

The source field guide distinguishes values such as Yes, No and Unknown. Unknown must remain distinct from No; blank, zero and Unknown must not be silently merged.

WPI is a **selected port/shipping-facility reference**, not a complete register of every berth, terminal, coastal place or inland freight site. Coordinates are port reference points, not precise berth polygons, terminal gates or channel geometry.

## 3. What WPI does not provide

WPI should not be treated as a real-time operational source. It does not establish:
- Current vessel positions or arrivals/departures.
- Live congestion, queue length or berth availability.
- Current port closure or disruption status.
- Current cargo throughput or shipment/manifest status.
- Real-time channel navigability, tide clearance or vessel-movement authorization.

Some stored attributes, especially depths, vessel limits, facilities and services, can change as infrastructure or rules change. That does not make them minute-by-minute data. WPI values are reference information and should not override current port-authority notices, nautical publications or operational feeds.

## 4. Recommended SupplySentry data architecture

If WPI becomes accessible and passes the later comparative evaluation, use a snapshot-and-refresh model:

1. **Acquire:** Download the official complete WPI dataset from an NGA publication/download route or the official WPI Viewer.
2. **Preserve provenance:** Record the source URL, retrieval time, publication/version metadata if supplied, file size and SHA-256 hash.
3. **Validate:** Check file structure, required fields, identifiers, coordinate ranges, duplicate IDs, null/Unknown values and country/pilot-region records.
4. **Normalize:** Map provider fields into a documented internal schema without discarding raw source values or their meaning.
5. **Load locally:** Store the accepted snapshot in PostgreSQL/PostGIS. Keep source identifiers (especially WPI number and UN/LOCODE where available), source version, retrieval timestamp and provenance.
6. **Compare before replacing:** On refresh, compare the new snapshot with the current version. Report added, removed and changed records/fields; investigate material changes before applying them.
7. **Serve internally:** Agents and application components read the local database. They do not call NGA every time they need port attributes.
8. **Retain history appropriately:** Preserve prior snapshot metadata or versioned records where useful for auditability, subject to the applicable source terms and storage policy.

The database should distinguish at least:
- Provider/source identifier and internal record identity.
- Main and alternate names.
- Country and UN/LOCODE cross-reference.
- Point geometry and coordinate provenance.
- Harbor, depth, vessel-limit, facility and service attributes.
- Raw source value, normalized value and missing/Unknown state where normalization is applied.
- Source edition/version, retrieval timestamp and last-checked timestamp.

Do not create production tables or connectors during Stage C. This is a proposed architecture for later design, not an implementation approval.

## 5. Refresh policy: six months as a starting point

**Recommended initial policy for evaluation:** check for a newer official WPI snapshot every six months.

This is a project-side review interval, not a claim that NGA publishes only every six months. The documentation reviewed for this research describes online WPI content as updated monthly. We should not assume that every monthly publication contains material changes, nor that every port attribute is unchanged for six months.

At each scheduled check:
- Check whether NGA has published a newer version/snapshot.
- If no newer version exists, record the check and keep the current database snapshot.
- If a newer version exists, download it once, validate it and compare it with the stored version.
- Apply only accepted changes; retain a clear record of what changed and when.
- Trigger an earlier targeted review if a trusted notice or operational source indicates a material change to a port attribute.

The six-month interval should be revisited during implementation based on observed release history, the importance of the attributes actually used, and the cost of keeping the reference layer current. There is no reason to poll WPI continuously.

## 6. Potential value alongside existing reference sources

WPI may add port-specific attributes beyond the roles of:
- **UN/LOCODE:** standardized location identifiers, names and transport-function information.
- **OpenStreetMap:** mapped roads and infrastructure features, subject to the available mapping tags and geometry.

Potential WPI-specific incremental value includes channel/cargo-pier/anchorage depths, vessel size limits, harbor characteristics, facilities, pilotage and VTS fields. Whether those fields are sufficiently complete and useful for the project's selected ports remains untested.

For the Chennai–Ennore–Kamarajar pilot, any future matching must keep Chennai Port, Kamarajar Port and Kattupalli distinct. A shared city/area name or nearby coordinate is not enough to merge records. Validate identifiers, names, coordinates and crosswalks together.

WPI should be retained only if it supplies useful, sufficiently reliable attributes that are not already adequately covered by the other selected reference sources. It is not mandatory merely because it is available.

## 7. Access attempts and Stage C decision

Three user-run attempts were made on 2026-12-25. None retrieved WPI records:

| Attempt | Observed result | What it establishes |
|---|---|---|
| Official publication CSV endpoint, HEAD preflight, run `20261225T070837Z` | HTTP 503 | The endpoint did not serve the preflight at that time. No CSV was downloaded. |
| Official ArcGIS Feature Service using Python `urllib`, run `20261225T072038Z` | Windows `WinError 10054`, remote host forcibly closed connection | Transport connection failed before a usable service response was received. |
| Same Feature Service using Python `requests`, run `20261225T072742Z` | Read timeout after 12 seconds | No usable service response or WPI records were received within the configured timeout. |

The assistant's separate execution environment also could not resolve the Feature Service hostname. That is a limitation of that environment and is not evidence about the user's network or NGA's service availability.

**Decision: DEFER WPI, NOT REJECT IT.** Further retries are paused because the source is a non-live reference dataset and the access troubleshooting is disproportionate at this point in Stage C. No claim is made about WPI's actual data quality or pilot-region coverage.

The following reusable probes remain in the repository:
- `experiments/source-probes/stage-c/probe_nga_world_port_index.py` — validates an official Viewer-exported CSV locally.
- `experiments/source-probes/stage-c/probe_nga_wpi_feature_service.py` — tests the ArcGIS Feature Service and bounded paginated retrieval.
- `experiments/source-probes/stage-c/probe_nga_wpi_requests.py` — small Requests-based connectivity diagnostic.

Revisit WPI only if a concrete evaluation gap remains around port depths, vessel limits, harbor characteristics, facilities, pilotage or VTS, and a practical official download route can be confirmed.

## 8. Official references

- [NGA World Port Index publication page](https://msi.nga.mil/Publications/WPI)
- [Official UpdatedPub150.csv download](https://msi.nga.mil/api/publications/download?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv)
- [WPI Explanation of Data Fields](https://msi.nga.mil/api/publications/download?key=16920959%2FSFH00000%2FWPI_Explanation_of_Data_Fields.pdf&type=view)
- [Official NGA WPI Viewer](https://fgmod.nga.mil/apps/WPI-Viewer/)
- [NGA WPI ArcGIS Feature Service](https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer)

The field guide describes the online content as updated monthly and explains the WPI attributes. Public-domain metadata was identified for the WPI data; preserve NGA attribution and the source disclaimer. Rights and terms should still be reviewed against the exact intended storage, derived-use and display model before production use.

## 9. Final status

- **Role:** Static/periodically refreshed maritime port-reference dataset.
- **Continuous live feed:** Not required.
- **Local database storage:** Recommended if access, data validation and intended-use review pass.
- **Initial refresh proposal:** Check for a new snapshot every six months; compare versions and update only when warranted. Earlier targeted refreshes remain possible.
- **Actual WPI data quality and pilot coverage:** Not tested; no records retrieved.
- **Stage C disposition:** Deferred, not rejected.
- **Integration approval:** Not granted.
- **Next Stage C source:** OurAirports.
