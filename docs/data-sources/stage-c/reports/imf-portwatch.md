# Stage C — IMF PortWatch Daily Port Activity Validation Plan

**Research date:** 2026-12-25  
**Branch:** \`phase-2/source-feasibility\`  
**Source role:** Aggregate daily port-activity and estimated maritime trade context  
**Transport mode:** Maritime  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu, assessed separately  
**Status:** **PROBE PREPARED; USER-RUN TEST PENDING**

## 1. Purpose and project fit

IMF PortWatch is a platform for monitoring maritime trade activity and disruption risk. The Stage C candidate is the Daily Port Activity Data and Trade Estimates dataset, not the separate trade-nowcast, chokepoint, disruption, spillover-simulator or climate-scenario products.

The daily port table contains one record per port and date, with vessel port-call counts and estimated import/export volumes. The IMF methodology describes these as aggregate AIS-derived indicators. Port calls are an activity measure; shipment volumes are estimates based on vessel payload changes and are expressed in metric tons. These are not vessel identities, cargo manifests, customs declarations or individual shipment records.

For SupplySentry2, the intended contribution is a dated aggregate signal that may show changes in activity at a port. It can complement weather, hazard and direct port-context sources. It cannot by itself prove that a port is closed, that a particular vessel or company shipment is delayed, or that a cargo category is affected.

## 2. Official source and API findings

### PortWatch publication and update behaviour

- The [official PortWatch Data & Methodology page](https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology) describes daily port activity and preliminary trade-volume estimates for a global port set. It states that the data page is updated weekly, on Tuesdays at 9 AM US Eastern Time.
- The same page records changes to port coverage, port boundaries, tracked vessels and methodology. Its November 2026 notes include six newly added ports and a port-boundary refinement. Historical values may therefore be revised; a local comparison must not assume the series is immutable.
- The IMF's [Nowcasting Global Trade from Space paper](https://www.elibrary.imf.org/view/journals/001/2025/093/article-A001-en.xml) explains that vessel activity and estimated shipment volumes are AIS-derived. It also discusses differences from official trade statistics and limitations in AIS reception and timing.

### Current ArcGIS services selected

The probe uses two separate public ArcGIS REST services:

1. Port reference layer:  
   \`https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/PortWatch_ports_database/FeatureServer/0\`

   The current layer metadata exposes a point geometry and fields including \`portid\`, \`portname\`, \`country\`, \`ISO3\`, \`fullname\`, \`lat\`, \`lon\` and \`LOCODE\`. The layer has a unique index on \`portid\`. Its current metadata reports a data edit timestamp of 21 November 2026. The probe records the live metadata rather than hard-coding that date.

2. Daily port activity table:  
   \`https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0\`

   The table exposes a \`date\` field, port identifiers and names, country and ISO3, port-call counts by vessel category, and import/export estimates by vessel category. Its ArcGIS metadata reports a maximum record count of 1,000 and a DateOnly date field. The probe records the live fields, types, maximum record count and data-edit timestamp at run time.

The two services are joined using the \`portid\` value. Do not join by display name alone.

### A note about older layers and draft probes

The older \`PortWatch_ports\` / \`PortWatchPorts_v2\` layer is not selected as the primary reference layer for this test; its published metadata shows a much older data-edit date. The newer \`PortWatch_ports_database\` layer is used instead.

The repository also contains the older broad five-region draft in \`experiments/source-probes/probe_pilot_region.ps1\` and a generic PortWatch sample in \`probe_public_sources.ps1\`. Do not run either script for this Stage C task. The dedicated single-source probe below replaces their broad/generic PortWatch requests and is limited to Chennai/Kamarajar/Ennore-name candidates.

## 3. Port identity rules for this experiment

Chennai Port and Kamarajar Port are distinct port entities and must be tested separately.

The reference query searches Indian PortWatch records for name candidates containing Chennai, Madras, Kamarajar or Ennore. The result is a candidate list, not an automatic canonicalization:

- A Chennai/Madras result is assessed as a Chennai candidate.
- A result explicitly named Kamarajar is assessed as a Kamarajar candidate.
- An Ennore-only name is kept as an **identity-review candidate**. It is not automatically renamed to Kamarajar. Ennore-area facilities are not interchangeable merely because their names are geographically related.
- Preserve the PortWatch \`portid\`, name, UN/LOCODE value, country code and returned point geometry. Compare those with the Stage B2 UN/LOCODE reference and the actual pilot geography before concluding that the correct port has been identified.

If the current reference layer does not have a direct Kamarajar record, record that finding explicitly. Do not silently substitute an Ennore-name record and claim Kamarajar coverage.

## 4. Consolidated bounded experiment

The dedicated script is:

\`experiments/source-probes/stage-c/probe_imf_portwatch.py\`

It uses Python 3.12 and the standard library only. It sends sequential, read-only GET requests and writes one compact local \`summary.json\`. It does not download a full daily time series, export a country dataset, save raw service responses, or modify the project database.

### F1 — Service access and metadata

Retrieve metadata for the current port-reference layer and daily activity table. Record:

- HTTP status, content type, response size and request duration;
- service/layer name and type;
- data-edit/schema-edit timestamps when exposed;
- maximum record count and pagination support;
- actual field names, Esri types and nullability;
- the reference point geometry type and the daily table's date-field type.

This verifies that the two published services are reachable and that the expected join/measurement fields are available. Do not infer a daily observation date from the layer edit timestamp.

### F2 — Targeted port-reference candidate lookup

Make one filtered query restricted to India (\`ISO3='IND'\`) and the selected Chennai/Madras/Kamarajar/Ennore name terms. Return no more than 25 candidate reference rows, using only the identity fields, UN/LOCODE, latitude/longitude and point geometry.

Report:

- each candidate's unique PortWatch \`portid\`;
- display name and full name;
- country and ISO3;
- LOCODE when present;
- attribute and geometry coordinates;
- whether the point lies inside the coarse Chennai–Ennore–Kamarajar pilot bounding box;
- direct Chennai, direct Kamarajar or Ennore-name-review classification;
- duplicate or ambiguous candidate IDs and any transfer-limit indicator.

This is not a query of all India ports. If the candidate query reaches its transfer cap, stop and report the candidate list as incomplete; do not paginate into a larger automated harvest.

### F3 — Daily table link and coverage

For at most three unique candidate Port IDs, make:

1. one \`returnCountOnly\` query to report the total number of daily rows for that Port ID;
2. one ascending-date query returning the oldest available row;
3. one descending-date query returning up to the latest five rows.

This bounded sample establishes whether a candidate Port ID has a daily series, the date span visible from its oldest and latest records, and the most recent values returned by the service. It does not retrieve the historical series in full.

If no exact Kamarajar reference candidate exists but an Ennore-name candidate is returned, the probe may sample that candidate as an identity-review case. Its data must remain labelled as Ennore-name candidate until the PortWatch identity is corroborated. Do not state that this proves Kamarajar coverage.

### F4 — Daily schema, date and value quality

For each candidate's latest sample, inspect:

- date, year, month and day consistency;
- returned Port ID/name/country/ISO3 consistency with the reference candidate;
- duplicate dates within the sample;
- date ordering and calendar gaps within the sample;
- null/missing values separately from numeric zero;
- numeric parseability and negative values for the port-call and estimated-volume fields;
- completeness for the actual fields exposed by the live table.

The daily table includes total and vessel-category port-call measures and import/export measures. The IMF methodology describes the estimated shipment volumes in metric tons. Retain raw field names and raw values in the local summary; do not normalize or infer missing observations into zero.

The script does not impose an unsupported arithmetic formula on total fields. It reports the source's own totals and category fields for review.

### F5 — Freshness and update interpretation

Compare three distinct timestamps:

- the retrieval timestamp of this experiment;
- the newest daily observation date returned for each candidate port;
- the data-edit timestamp in the ArcGIS layer metadata.

The PortWatch Data & Methodology page describes a weekly publication/update cycle. The latest observation date can lag the service edit timestamp, and past daily values can be revised. A single run cannot establish long-term freshness, revision history or update consistency. A later comparison is only justified if PortWatch remains a useful candidate after the first screen.

### F6 — Access and usage-rights review

The IMF [Copyright and Usage page](https://www.imf.org/en/About/copyright-and-terms) includes special terms for published statistical data that explicitly identify the IMF as the source. Those terms permit some copying, derivative use and distribution with accurate attribution and integrity safeguards. The same page also states that bulk automated downloads of IMF content require explicit permission, and that general terms continue to apply unless the data-specific terms override them.

This probe deliberately requests only a small, bounded sample. It does not download the full daily series or set up scheduled automated collection. Before systematic extraction, continuous synchronization, persistent product storage, public dashboard display, redistribution or commercial use, the exact terms applicable to this PortWatch-derived layer must be confirmed. The IMF's general terms also say third-party material may remain subject to its respective rights holder.

No rights or production integration approval is inferred from public endpoint access.

## 5. Request and safety limits

- Maximum 12 GET requests in one run: two metadata requests, one narrow reference query, and up to three requests for each of at most three candidate Port IDs.
- The normal Chennai + Kamarajar case should use no more than 9 requests; an additional Ennore-name candidate can increase this to 12.
- Each query returns metadata, a count, one oldest row or up to five latest rows only.
- 35-second request timeout; 2 MiB response-body safety cap.
- Requests are sequential and have no automatic retries.
- Stop immediately on HTTP or ArcGIS 401, 403 or 429. Do not work around access controls or retry a rate-limit response.
- If the narrow reference query exceeds its transfer limit, do not paginate or broaden the query.
- No account, API key, paid service, billing activation or external package is required.
- No database, application connector, agent or frontend changes are made.

## 6. Run instructions

From the repository root in Windows PowerShell:

\`\`\`powershell
git status --short
git branch --show-current
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility

py -3.12 .\\experiments\\source-probes\\stage-c\\probe_imf_portwatch.py
\`\`\`

Use the same repository and research branch already used for the OurAirports run. Protect any uncommitted local work before switching branches or pulling.

The optional output-directory argument allows the summary to be written outside the repository:

\`\`\`powershell
py -3.12 .\\experiments\\source-probes\\stage-c\\probe_imf_portwatch.py --output-dir "E:\\SupplySentry2-StageC\\imf-portwatch"
\`\`\`

Replace the example path with the actual external destination. The script creates a timestamped run folder inside it.

## 7. Expected local output and what to share

The default output is:

\`data/source-experiments/stage-c/imf-portwatch/run_<UTC timestamp>/summary.json\`

Only a compact summary is written. It includes request metadata, port-reference candidates, per-port daily counts, oldest row, up to five latest daily rows, field-completeness diagnostics, timestamps and errors. Do not commit the experiment output.

Please share:
1. the complete terminal output; and
2. the generated \`summary.json\`.

Do not upload or commit any complete PortWatch exports. This probe does not create them.

## 8. Review and disposition criteria

- **Technical retrieval pass:** both service metadata endpoints and the narrow candidate query return usable JSON; selected daily count/sample queries parse.
- **Port-identity pass:** Chennai resolves to a distinct PortWatch Port ID, and Kamarajar resolves to a separate, supportable Port ID. An Ennore-only name is not enough to declare Kamarajar identified.
- **Daily-data usefulness:** each intended port has dated rows, usable port-call/estimated-volume fields and a sufficiently recent observation date for the proposed context role.
- **Conditional:** the service works but port identity, data coverage, latest-date lag, missingness, field meaning or terms remain material uncertainties.
- **Fail for this pilot role:** the documented current service cannot be accessed under the bounded request policy, or the intended port records do not exist / cannot be reliably identified after the small candidate lookup.
- **Not tested / blocked:** access, network, local execution or a rights gate prevents a valid sample.

A returned row or HTTP 200 is not enough to approve the source. PortWatch remains a candidate for aggregate maritime activity context only. It is not shipment-level evidence, a live port-closure service, an AIS vessel tracker or a cargo manifest. No source integration decision is made in this report.

## 9. Official and supporting references

1. [PortWatch platform](https://portwatch.imf.org/)
2. [PortWatch Data & Methodology, dataset coverage and update history](https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology)
3. [PortWatch current port-reference layer metadata](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/PortWatch_ports_database/FeatureServer/0?f=pjson)
4. [PortWatch daily port activity table metadata](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0?f=pjson)
5. [IMF Working Paper 2025/093 — Nowcasting Global Trade from Space](https://www.elibrary.imf.org/view/journals/001/2025/093/article-A001-en.xml)
6. [IMF Copyright and Usage](https://www.imf.org/en/About/copyright-and-terms)
7. [IMF team-developed ArcGIS REST API tutorial](https://bookr.basbakker.us/5-Data/7_PortWatch.html)

## 10. User-run results and final disposition

Pending. Do not enter technical results or a source disposition until the user has run the dedicated probe and shared the terminal output and \`summary.json\`.
