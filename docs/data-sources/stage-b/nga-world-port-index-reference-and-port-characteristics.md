# Stage B source assessment — NGA World Port Index (WPI)

**Research date:** 2026-12-24  
**Project branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_AND_METADATA_VERIFIED; live feature query and Indian-port sample test pending.  
**Source role:** Maritime geographic/reference data — global port coordinates, nautical characteristics, access constraints and port facilities.

## 1. What the World Port Index is

The National Geospatial-Intelligence Agency (NGA) World Port Index (WPI, Publication 150) is a reference database that describes the location, characteristics, known facilities and available services of ports, shipping facilities and oil terminals worldwide.

The current ArcGIS metadata inspected for this assessment states that the dataset represents the World Port Index as of **October 2026**. Its purpose is to help users locate ports and understand their physical/nautical characteristics, not to report live port activity or current disruption status.

This is a maritime-specific reference layer. It complements UN/LOCODE:
- UN/LOCODE is cross-modal and provides standard trade-location identifiers, but published coordinates are coarse (about 1.8 km).
- WPI adds a port point location and much richer maritime characteristics, and it includes a UN/LOCODE field for matching where populated.

## 2. Official endpoints and documentation

- NGA World Port Index publication page: https://msi.nga.mil/Publications/WPI
- NGA explanation of WPI data fields (2022): https://msi.nga.mil/api/publications/download?key=16920959/SFH00000/WPI_Explanation_of_Data_Fields.pdf&type=view
- Official NGA WPI Viewer FeatureServer: https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer
- WPI layer 0 metadata: https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer/0?f=pjson
- WPI layer 0 query endpoint: https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer/0/query
- Official WPI Viewer application: https://fgmod.nga.mil/apps/WPI-Viewer/
- IHO / US national report describing WPI update and download methods: https://iho.int/uploads/user/Inter-Regional%20Coordination/RHC/ARHC/ARHC14/ARHC14_2024_B6_EN_US_National%20written%20report_final.pdf

The service metadata identifies one layer, World Port Index Viewer (layer 0), as a point Feature Layer. The service description says users can view, query and download locations and attributes of ports worldwide.

## 3. Access method and authentication

- Access method: ArcGIS REST FeatureServer / query service.
- Protocol: HTTPS.
- Authentication: the official service metadata and public viewer documentation indicate public query/download access. No API key, OAuth token or paid subscription is described for ordinary read-only queries.
- Format for the direct FeatureServer query: JSON is the supported query format listed for this service.
- The public Viewer has general-user query and download capability. Contributor/editing access is a separate, permission-based workflow and is not needed to read the dataset.

No credentials were created or used. The actual query endpoint could not be retrieved by the hosted research runtime during this pass. The service metadata was surfaced by search and the official metadata document was readable. This is a hosted access limitation, not evidence that the NGA service is unavailable.

## 4. Data formats and limits

The official WPI FeatureServer metadata lists:
- supported query format: JSON;
- point geometry;
- maximum record count: 3,000 for the current WPI Viewer service.

This 3,000 figure is a **per-response record cap**, not a requests-per-minute or monthly API quota. The reviewed service metadata does not state a public QPS/RPM limit.

The IHO's 2024 US national report says the WPI can be downloaded through the Viewer in CSV, file geodatabase, shapefile, JSON or GeoPackage formats. It distinguishes the authoritative complete CSV, which was described as updated monthly, from the ArcGIS Enterprise/Viewer version, described as updated weekly. This update cadence is based on the IHO 2024 report; re-check the current download page before relying on it as a present-day guarantee.

The FeatureServer query itself is JSON. Use a bulk download only if the entire reference set is needed; otherwise a small query by port/country/attribute is more efficient.

## 5. Identifiers and useful fields

The official WPI field explanation describes:
- OID;
- WPI number (wpinumber), a unique publisher-assigned port/place identifier that remains consistent between updates and is referenced by NGA Sailing Directions;
- region name;
- main port name and alternate name;
- UN/LOCODE;
- country code according to the US Government GENC standard.

The field explanation also lists decimal latitude/longitude attributes in the dataset and WPI point geometry. This is materially more precise for geospatial matching than UN/LOCODE's published degree/minute coordinate string, though the actual point may represent a port/location rather than a specific berth, gate or terminal entrance.

### Nautical characteristics

Useful published attributes include:
- relevant world water body and IHO S-130 sea-area identifier;
- NGA Sailing Directions/publication and link;
- standard nautical chart, S-57 ENC, S-101 ENC and Digital Nautical Chart references;
- tidal range;
- entrance width;
- channel depth and anchorage depth;
- cargo-pier depth, oil-terminal depth and LNG-terminal depth;
- maximum vessel length, beam and draft (including offshore dimensions);
- harbor size, type and use;
- shelter from wind, sea and swell;
- entrance restrictions related to tide, heavy swell, ice and other factors;
- overhead limits;
- under-keel-clearance management;
- holding ground and turning area;
- ISPS port-security indicator;
- ETA-message requirement;
- quarantine, traffic separation scheme, Vessel Traffic Service, first port of entry;
- pilotage requirements/availability and tug availability.

### Facilities and services

The WPI field guide includes yes/no/unknown indicators for many port facilities, including:
- wharves and anchorages;
- dangerous-cargo anchorage;
- Ro-Ro facilities;
- solid bulk, liquid bulk, container, breakbulk, oil-terminal and LNG-terminal facilities;
- cranes (fixed, mobile, floating, container) and lifting capacity bands;
- longshoremen, electrical, steam, navigation-equipment, electrical-repair, ice-breaking and diving services;
- provisions, potable water, fuel and other supplies.

The "Unknown" value is not equivalent to "No". Preserve three-state meaning. Some service/facility information may be sparsely populated or become outdated; check field completeness before using it for decisions.

## 6. Geographic coverage

The official ArcGIS service describes global port coverage. Its published extent includes approximately:
- longitude -177.37 to 179.37 degrees;
- latitude -77.85 to 81.63 degrees.

This is a point dataset of ports and selected shipping facilities. It does not cover every minor harbour, private terminal, inland terminal or all road/rail nodes. WPI's scope is curated according to NGA selection criteria, not random and not exhaustive of every logistics facility.

The current WPI metadata lists its data currency as October 2026. That is a dataset-level "stand" date in the metadata, not a promise that each individual port record was updated at that time.

## 7. Update frequency and historical depth

- The current ArcGIS metadata reports the dataset stand as October 2026.
- The IHO 2024 US national report describes the online/ArcGIS Viewer as updated weekly.
- The same report says the authoritative complete CSV is updated monthly.
- No public historical-version API, archive retention schedule, webhook or event stream was found in the reviewed material.

Use WPI as a periodically refreshed reference snapshot. It is not a live source of port closures, congestion, delays, vessel calls or current weather restrictions.

## 8. Pricing, request limits and access constraints

- No subscription fee or API-key purchase is documented for public read-only WPI queries/downloads.
- The ArcGIS FeatureServer reports maxRecordCount 3,000 per response.
- No numeric request-per-minute, daily or monthly quota was found in the official metadata/report reviewed.
- The general-user Viewer allows custom query/download; editing/contributor access is separately controlled and requires an NGA approval process.

Do not interpret the absence of a published RPM limit as unlimited throughput. Keep queries small, cache static reference data, and use the authoritative monthly CSV or a permitted bulk download rather than polling the service repeatedly.

## 9. Licensing, attribution and liability

The current ArcGIS item metadata inspected for the WPI layer states that all ports data have been released into the **Public Domain** and gives NGA as the credit.

The same metadata includes a clear disclaimer:
- a reproduction, partial or complete, of an NGA/NIMA/DMA product or data is not approved, authorised or endorsed by US DoD, Director of National Intelligence, NGA or another US Government element;
- the US Government and NGA accept no liability for the accuracy/quality of the reproduction or its use;
- use is at the user's own risk.

The public-domain statement is favourable for academic reuse. It should not be misread as NGA endorsement of third-party hosted copies or as a guarantee of navigational accuracy. Preserve NGA attribution and record the source URL, retrieval date and WPI dataset stand. For a production/public application, use the official NGA source and do not imply that the project is an official NGA product.

## 10. Reliability, quality and interpretation limits

### Strengths
- official NGA maritime reference dataset;
- global port points and decimal coordinates;
- unique WPI port identifier stable across updates;
- UN/LOCODE for matching with cross-modal trade-location data;
- rich vessel-draft, channel-depth, terminal, harbor and cargo-facility attributes;
- public ArcGIS JSON query and bulk-download options;
- public-domain data statement in current layer metadata.

### Limitations and risks
- WPI is a curated index of many ports, not every logistics facility.
- Coordinates represent the port/place point, not necessarily a specific berth or terminal.
- Static nautical characteristics can change and should not be assumed current without record-level dates or confirmation.
- The field guide uses Yes/No/Unknown; Unknown must remain distinct from No.
- Some fields are generalised to the port, such as the greatest usable cargo-pier depth, not the depth at every berth.
- A port's maximum vessel dimensions or channel depth do not describe today's operational restrictions or actual congestion.
- No port activity, live vessel movement, cargo manifest, commodity-specific shipment, supplier or closure events are provided.
- The official field explanation PDF is text-readable in the hosted research environment, but its screenshot endpoint was inaccessible. This assessment uses the parsed official field text and metadata rather than claiming a successful visual PDF inspection.
- The live WPI REST endpoint was not successfully queried in this hosted environment.

## 11. Complementarity with other SupplySentry2 sources

WPI complements UN/LOCODE in a particularly clean way:
- UN/LOCODE supplies cross-modal trade-location identity and mode-function flags.
- WPI supplies more detailed maritime port coordinates, port characteristics, nautical access limitations and facilities.
- WPI's UN/LOCODE field may allow a direct join; do not assume every WPI row has a code or that every UN/LOCODE port has a WPI record.

It can also complement:
- IMF PortWatch, by joining a daily port activity record to a port point and nautical characteristics;
- IMD Port Warning/Coastal Bulletin, by resolving port IDs/names and identifying port location and characteristics;
- commercial AIS data, by attaching WPI port and depth/facility context to vessel arrivals or anchorage events;
- weather/disaster feeds, by spatially identifying nearby ports and checking static harbor/approach characteristics.

This source does not provide any road/rail/air incident information. It should be a small static reference layer, not another regularly polled operational feed.

## 12. Practical testing status

**Completed in this assessment:**
- reviewed the official NGA WPI FeatureServer description, point geometry, JSON query format, current maximum record count and geographic extent from surfaced ArcGIS service metadata;
- reviewed the current ArcGIS metadata document, including "Stand: October 2026", public-domain statement, NGA credit and reproduction/non-endorsement disclaimer;
- reviewed the official NGA explanation of field names and semantics, including WPI number, UN/LOCODE, coordinates, depths, vessel-size limits, harbor restrictions and facilities;
- reviewed the IHO 2024 US national report for weekly Viewer update, monthly authoritative CSV update and downloadable formats.

**Not completed:**
- no authenticated request (none appears necessary) or anonymous query was successfully executed;
- no India-specific sample (Mumbai, Chennai, Mundra, Nhava Sheva, etc.) was parsed;
- no null-rate/coordinate accuracy/identifier-join test against UN/LOCODE or PortWatch was performed;
- no record-level update history or data-quality experiment was performed.

### Suggested small PowerShell query for Stage C

This read-only request asks for three fields/records and does not need an API key:

    $base = "https://vcps.nga.mil/nauticalpubs-feature/rest/services/WPI/World_Port_Index_Viewer/FeatureServer/0/query"

    $params = @{
        where = "1=1"
        outFields = "wpinumber,main_port_name,alternate_name,unlocode,wpi_cc"
        returnGeometry = "true"
        outSR = "4326"
        resultRecordCount = "3"
        f = "json"
    }

    $query = ($params.GetEnumerator() | ForEach-Object {
        [uri]::EscapeDataString($_.Key) + "=" + [uri]::EscapeDataString([string]$_.Value)
    }) -join "&"

    try {
        $r = Invoke-RestMethod -Uri ($base + "?" + $query) -Method Get -TimeoutSec 30
        "Features: $($r.features.Count)"
        $r.features | ForEach-Object {
            [pscustomobject]@{
                Attributes = $_.attributes
                Geometry = $_.geometry
            } | ConvertTo-Json -Depth 6
        }
    } catch {
        "WPI query failed: $($_.Exception.Message)"
    }

For an India-specific follow-up test, query by a known port name or country code only after inspecting the live layer field names and SQL filter syntax. Do not assume the field name is countryCode until the actual layer metadata is inspected.

## 13. Provisional assessment

**Provisional fit: high-value static maritime reference layer; not an operational disruption source; not approved for integration until sample validation.**

Reasons to retain:
- global port point layer and decimal coordinates;
- WPI unique ID and UN/LOCODE cross-reference;
- useful port geometry, nautical depth, draft limits, harbor restrictions and cargo-facility fields;
- public JSON query and bulk download;
- public-domain statement in current ArcGIS metadata;
- weekly Viewer and monthly complete CSV update pattern described by IHO.

Reasons not to overstate:
- reference data only, not current operations;
- port/place point not exact berth or terminal;
- selected ports, not every port or inland freight facility;
- metadata/current record status and field completeness need local testing;
- no published RPM;
- third-party reproduction is not endorsed by NGA.

**Stage B disposition:** retain as a high-priority static maritime reference candidate. It should probably be evaluated together with UN/LOCODE as a complementary pair rather than as competing operational sources. Stage C should test a handful of important Indian ports and the WPI-to-UN/LOCODE/PortWatch joins before we commit to loading the full layer into the database.
