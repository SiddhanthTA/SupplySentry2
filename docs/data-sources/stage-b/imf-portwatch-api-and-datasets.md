# Stage B source assessment — IMF PortWatch data services

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_AND_METADATA_VERIFIED`; live row-level query and data-quality test pending.  
**Source role:** Maritime transport — daily port activity, estimated maritime trade volumes and chokepoint transit indicators.

## 1. What PortWatch provides

IMF PortWatch is an open platform for monitoring and analysing disruptions to maritime trade. It is built using vessel/AIS information sourced from the UN Global Platform (UNGP). It is not a vessel-by-vessel tracking API like VesselFinder or MarineTraffic.

The platform's current home page (checked 2026-12-24) advertises:
- 2,099 ports and chokepoints in its data universe;
- around 95,000 ships tracked;
- daily trade data beginning in 2019;
- a provider-stated coverage of 99% of maritime trade;
- a trade-nowcast page with monthly estimates and weekly revisions.

These are PortWatch's own platform figures, not an independently audited guarantee of coverage. The IMF's 2025 working paper described 1,666 ports and 24 critical maritime passages at that time. The higher current platform count appears to reflect later platform coverage/updates; do not mix the two dated figures as if they were simultaneous.

### Main data roles

1. **Daily port activity:** Daily counts by port and vessel category, including container, dry bulk, general cargo, Ro-Ro and tanker categories.
2. **Daily maritime trade estimates:** Port-level import/export shipment-volume estimates, calculated from AIS-derived vessel payload changes. These are estimates/proxies, not customs records.
3. **Daily chokepoint activity:** Transit calls and estimated transit trade volume for key maritime passages.
4. **Port reference data:** Port identifiers, names, country/ISO codes, coordinates, UN/LOCODE and other contextual attributes.
5. **Trade nowcasts and platform analysis:** Monthly trade nowcasting for selected economies, with weekly revisions according to the current portal.

The IMF methodology explains that port calls count arrivals/departures for tankers and cargo ships, while shipment volumes are estimated in metric tonnes using changes in vessel payload around port calls and vessel deadweight information. Transit calls and volumes are also estimated for critical passages.

## 2. Official access and service endpoints

- PortWatch platform: https://portwatch.imf.org/
- IMF and Oxford launch description: https://www.imf.org/en/news/articles/2023/11/13/pr23390-imf-university-of-oxford-launch-portwatch-platform-monitor-simulate-trade-disruptions
- IMF Working Paper WP/25/93, "Nowcasting Global Trade from Space": https://www.imf.org/en/Publications/WP/Issues/2025/05/09/Nowcasting-Global-Trade-from-Space-567050
- ArcGIS service directory: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services?f=pjson
- Daily port activity table metadata: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0?f=pjson
- Port reference database metadata: https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/PortWatch_ports_database/FeatureServer/0?f=pjson
- ArcGIS query API reference: https://developers.arcgis.com/rest/services-reference/enterprise/query-feature-service-layer/

The accessible services use the ArcGIS REST FeatureServer model. The following endpoints were identified in the current service directory:
- `Daily_Ports_Data/FeatureServer/0/query`
- `Daily_Chokepoints_Data/FeatureServer/0/query`
- `PortWatch_ports_database/FeatureServer/0/query`
- current trade-related services include `Daily_Trade_Data_WLD` and `Daily_Trade_Data_REG` (and a `Daily_Trade_Data_TEST4` entry).

**Important endpoint-version observation:** older public code examples refer to a service named `Daily_Trade_Data`. That exact service name was not present in the current service-directory response inspected on 2026-12-24; current names include the `_WLD` and `_REG` variants. Do not copy an older example's exact URL into production without checking the current service directory and its table metadata.

## 3. Access and authentication

- The service directory and layer metadata were retrievable anonymously through HTTPS during this research pass.
- The query interface is a public ArcGIS REST service; no API key, OAuth flow or account registration is described in the accessible layer metadata.
- This is evidence of public read access to the directory/metadata, not proof that every related service, bulk export or future service will always remain unauthenticated.
- No account or API key was created.

## 4. Data formats and structure

ArcGIS metadata for `Daily_Ports_Data` reports query formats:
- JSON;
- GeoJSON;
- PBF (Protocolbuffer Binary Format).

The metadata also lists export formats including CSV, GeoJSON, KML, Excel, Parquet and several GIS formats. These are service capabilities; the actual query output format is selected in the request (for example, `f=json` or `f=geojson`).

### Daily_Ports_Data — fields directly confirmed in current metadata

It is a **Table**, not a spatial Feature Layer. The inspected fields include:
- `date`, `year`, `month`, `day`;
- `portid`, `portname`, `country`, `ISO3`;
- `portcalls_container`, `portcalls_dry_bulk`, `portcalls_general_cargo`, `portcalls_roro`, `portcalls_tanker`, `portcalls_cargo`, `portcalls`;
- `import_container`, `import_dry_bulk`, `import_general_cargo`, `import_roro`, `import_tanker`, `import_cargo`, `import`;
- `export_container`, `export_dry_bulk`, `export_general_cargo`, `export_roro`, `export_tanker`, `export_cargo`, `export`.

Most of these are nullable integer fields in the ArcGIS schema. The names alone do not establish their measurement unit. Do not label these port activity fields as tonnes without confirming the specific table's data dictionary/methodology. A separate trade-data service is used in published examples for estimated imports/exports in volume terms.

### PortWatch_ports_database — reference fields confirmed in metadata

This is a point Feature Layer, not just a table. Metadata shows fields including:
- `portid`, `portname`, `country`, `ISO3`, `continent`, `fullname`;
- `lat`, `lon`;
- `vessel_count_total` and category counts such as container, dry bulk, general cargo, Ro-Ro and tanker;
- top industry categories;
- shares of country maritime imports and exports;
- `LOCODE` and a PortWatch page identifier;
- point geometry.

The reference layer's geometry uses Web Mercator (WKID 3857 / 102100). A query should request a known output spatial reference (for example EPSG:4326) if latitude/longitude output is needed. Do not assume geometry and the explicit `lat`/`lon` attributes are interchangeable without checking samples.

## 5. Usage limits and pagination

For the inspected `Daily_Ports_Data` table, current ArcGIS metadata reports:
- `maxRecordCount = 1000`;
- `standardMaxRecordCount = 32000`;
- pagination is supported.

This is a **per-response record cap**, not a request-per-minute quota. Published World Bank training examples retrieve the PortWatch time series in successive 1,000-record pages using `resultOffset`. This confirms a workable pattern for historical extraction, but it is not an official promise that every PortWatch service has the same limit.

No fixed public requests-per-minute or daily-call quota was found in the reviewed PortWatch pages or layer metadata. This must be recorded as **unknown**, not unlimited. Avoid aggressive polling; use date/port filters, pagination and local caching. Check each service's own metadata before applying the Daily_Ports_Data cap to chokepoint or trade tables.

## 6. Geographic coverage

- The current PortWatch home page advertises 2,099 ports and chokepoints and 99% of maritime trade coverage.
- The IMF 2025 methodology paper described 1,666 ports and 24 critical maritime passages at that publication date.
- The platform includes global port and key-passage monitoring, rather than only one country or sea lane.
- Port reference data includes country, ISO3, coordinates and LOCODE fields, which can support joins to external port and location-reference datasets.

Coverage caveats:
- The 99% statement is a PortWatch platform claim and needs to be understood within its definition of maritime trade covered.
- AIS reception gaps, vessel reporting gaps, port boundary/coverage definitions and subsequent methodology revisions can affect estimates.
- Global port coverage does not mean every inland terminal, warehouse, road/rail node or individual shipment is represented.
- The service's current row-level distribution and the completeness of Indian-port records have not yet been tested.

## 7. Update frequency and historical depth

- Port activity and trade indicators are described as **daily**.
- The current website states daily trade data since 2019.
- The 2025 IMF working paper describes daily port calls and shipment volume data starting 1 January 2019.
- The Trade Nowcast page is a different product: estimates are updated monthly, with weekly revisions according to the current platform home page.
- The precise operational publication delay for the daily ArcGIS tables, and how soon a completed day becomes available, were not established in the reviewed documentation.
- IMF documents state that data may be revised due to changes in upstream AIS inputs, methodology and port/vessel coverage.

Therefore the daily tables are a daily-frequency historical/context source; do not assume they are minute-by-minute live vessel tracking.

## 8. Pricing

- The PortWatch platform describes itself as an open platform and its service directory and metadata are publicly readable.
- No API subscription fee, request charge or API key price was found for the public ArcGIS read endpoints.
- There is no published per-request monetary quota in the reviewed documentation.

However, publicly reachable data is not automatically unrestricted for systematic extraction, persistent storage or redistribution. The licensing section below is material.

## 9. Licensing, retention and redistribution

This is **not yet cleared for unrestricted production use**.

The IMF's general Copyright and Usage page distinguishes statistical data from other IMF content:
- IMF statistical data may generally be downloaded, extracted, copied, transformed, published and distributed subject to source attribution and integrity conditions.
- For other IMF content, systematic downloading or substantial reuse/redistribution can require written permission.
- The PortWatch home page calls the platform open and its data are AIS-derived from UNGP, but the layer metadata inspected has blank copyright text. The reviewed pages do not unambiguously classify each PortWatch ArcGIS table under the IMF statistical-data terms or specify the upstream UNGP licence for each dataset.

Practical rule for SupplySentry2:
1. Keep PortWatch as a promising public-access candidate.
2. Before automated recurring collection or exposing the data through a public dashboard/API, obtain confirmation from IMF/PortWatch on the applicable data licence, permitted retention, derivative use, attribution and redistribution.
3. Preserve source attribution and do not intentionally misrepresent estimates as official customs statistics.
4. Do not assume the IMF general statistical-data permission applies to every PortWatch layer until confirmed.

Official terms: https://www.imf.org/en/About/copyright-and-terms

## 10. Data meaning, strengths and limitations

### Strengths
- Global daily port-level signals rather than one region's operational feed.
- Historical baseline from 2019, useful for normalising and comparing activity.
- Vessel categories and port IDs support aggregation and joining.
- Chokepoint series can capture route-level disruptions that a single-port dataset misses.
- Complements event sources: a disruption alert can be compared with observed/estimated port or passage activity.

### Limitations
- This is AIS-derived estimation, not an official customs declaration.
- It does not identify the actual commodity, supplier, consignee, purchase order or individual shipment.
- A fall in port calls or estimated trade volume is a signal of changed activity, not proof that the port is closed or that a named supply chain is disrupted.
- AIS reception gaps and methodology assumptions can affect estimates.
- Revisions can change historical values.
- Daily data has lower temporal resolution than a live AIS feed.
- Daily_Ports_Data is a table without its own geometry; join with the reference port layer using the matching `portid`.
- PortWatch and a commercial AIS provider overlap at the broad vessel-activity level, but their outputs differ: PortWatch is an aggregated daily indicator, while an AIS tracker returns individual vessel movements and identities.

## 11. Complementarity within SupplySentry2

Potential distinct contribution:
- **Daily maritime activity baseline:** detect unusually low/high port calls or trade estimates relative to historical patterns.
- **Chokepoint monitoring:** measure changes in vessel transits and estimated transit trade volume.
- **Port impact context:** compare a hazard/security incident with changes in port or chokepoint activity.
- **Historical evaluation:** 2019-onward daily observations enable retrospective baseline experiments.

It should complement, not replace:
- maritime security warnings (what incident was reported);
- weather/disaster data (what environmental event occurred);
- detailed AIS tracking (which vessels/positions are involved);
- trade statistics (what products/countries are involved in actual customs flows).

## 12. Endpoint testing status

**Verified in hosted research:**
- PortWatch website accessible and current headline coverage figures observed.
- ArcGIS service directory accessible.
- `Daily_Ports_Data` layer metadata retrieved and parsed; confirmed Table type, field schema, query formats, pagination support and record limits.
- `PortWatch_ports_database` layer metadata retrieved and parsed; confirmed point Feature Layer, reference fields and geometry.

**Not verified:**
- No successful row-level query was retrieved during this pass.
- The hosted browser could open metadata endpoints, but not the actual query URL.
- A separate container-side HTTP attempt failed at DNS resolution for the ArcGIS host. This is an environment connectivity limitation, not evidence the provider is down.
- Latest actual data date, row completeness, null rates, Indian-port coverage, ID consistency, duplicate behaviour and latency remain unknown.
- The current `Daily_Trade_Data_WLD` and `Daily_Trade_Data_REG` schema/fields still need direct metadata inspection or a local probe.

### Suggested small PowerShell probe for later local testing

This read-only request asks for a few rows and does not require an API key:

```powershell
$base = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0/query"
$params = @{
    where = "1=1"
    outFields = "date,portid,portname,country,ISO3,portcalls_container,portcalls_dry_bulk,portcalls_general_cargo,portcalls_roro,portcalls_tanker,portcalls_cargo,portcalls"
    returnGeometry = "false"
    orderByFields = "date DESC"
    resultRecordCount = "5"
    f = "json"
}
$url = $base + "?" + (($params.GetEnumerator() | ForEach-Object {
    [uri]::EscapeDataString($_.Key) + "=" + [uri]::EscapeDataString([string]$_.Value)
}) -join "&")
try {
    $r = Invoke-RestMethod -Uri $url -Method Get -TimeoutSec 30
    "Rows: $($r.features.Count)"
    $r.features | ForEach-Object { $_.attributes | ConvertTo-Json -Depth 5 }
} catch {
    "HTTP/API request failed: $($_.Exception.Message)"
}
```

Do not treat a successful 200 response as sufficient. Capture the latest date, a few India port IDs, null counts and the raw field values. Run a second small query against the current trade/chokepoint service only after its metadata has been inspected.

## 13. Provisional assessment

**Provisional fit: strong complementary maritime activity/history source; not approved for integration yet.**

Why it deserves attention:
- global port and chokepoint monitoring;
- daily historical series since 2019;
- publicly accessible ArcGIS metadata and query interface;
- no API-key requirement observed;
- different value from a vessel-by-vessel AIS subscription.

Why it is not fully cleared:
- row-level payload test is pending;
- current trade-service naming/schema needs verification;
- no fixed request-per-minute limit found;
- exact daily data publication delay is unknown;
- systematic extraction, retention and redistribution permissions are not yet unambiguous;
- its estimated trade volumes are not commodity-specific customs facts.

**Stage B disposition:** retain as a high-priority maritime candidate for Stage C practical probing and licensing confirmation. It may provide a useful historical/activity layer even if we later decide not to pay for a detailed real-time AIS feed.
