# Stage B source assessment — India Meteorological Department (IMD) Marine Weather and Port Warning APIs

**Research date:** 2026-12-24  
**Project branch:** \`phase-2/source-feasibility\`  
**Stage:** B — detailed source feasibility  
**Assessment status:** \`DOCUMENTATION_VERIFIED\`; API authentication/entitlement, live payload, quotas, reuse permission and update behaviour still require confirmation.  
**Source role:** India-specific maritime weather, coastal/sea-area bulletins and port warnings; potential supporting hazard context for other transport modes.

## 1. What the source provides

IMD's current public API reference lists four Marine APIs:
1. Port Warning;
2. Sea Area Bulletin;
3. Coastal Bulletin;
4. Fishermen Warning.

The current reference also lists separate cyclone products (track, wind warning and cone of uncertainty), river-basin quantitative precipitation forecasts, and NHAI highway warnings. Those are separate endpoints/products and are not automatically included in this marine assessment.

### A. Port Warning

The current API reference documents:
\`GET https://api.imd.gov.in/api/v1/portwarning\`
and an optional \`?id=PortId\` filter.

Documented fields:
- Port ID (unique port identifier);
- Port Name;
- Issued By (CWC or ACWC);
- Date of Issue (YYYY-mm-dd);
- Warning (text).

This is potentially the most direct port-specific warning signal in the IMD marine API family. However, the public field reference does not document a standard severity code, geographic coordinates, validity end time, or an explicit "port closed" boolean. A textual warning must be interpreted according to its exact wording and issuing authority. Do not convert every weather warning into a port closure.

### B. Sea Area Bulletin

The current API reference documents:
\`GET https://api.imd.gov.in/api/v1/seabulletin\`
with an optional \`?id=...\` filter.

Its sample includes:
- bulletin/area ID;
- Date of Observation;
- Layer (for example, "South West Bay");
- issuing office;
- Valid From timestamp;
- Validity (sample uses 12 hours);
- TTT Warning;
- Wind;
- Synoptic Situation;
- Weather;
- Visibility;
- Sea Condition;
- Port Signal in the current reference's example;
- Update Time.

This can provide a marine-area warning/forecast and conditions context. It is not a vessel tracking or port-operations feed.

### C. Coastal Bulletin

The current API reference documents:
\`GET https://api.imd.gov.in/api/v1/coastalbulletin\`

Its example includes:
- bulletin ID;
- Date of Observation;
- Layer (sample: "South Tamilnadu coast");
- issuing office (sample: ACWC Chennai);
- Valid From timestamp;
- Validity (sample: 12 hours);
- TTT Warning;
- Wind;
- Synoptic Situation;
- Weather;
- Visibility;
- Sea Condition;
- Port Signal;
- Update Time.

This is particularly relevant to Indian coastal logistics because the bulletin gives a named coastal layer and explicitly includes a Port Signal field. The sample is an example, not a stable schema contract: older API PDF examples use different field labels, including \`Part 4\`, \`Part 5\`, and \`Part 6\` rather than the current reference's \`Port Signal\`. The actual live payload must determine the response schema for the endpoint/version we access.

### D. Fishermen Warning

The current API reference lists a separate Fishermen Warning API, but the publicly visible reference content inspected in this pass did not expose a complete endpoint URL, detailed field schema, update cycle, or access conditions. Keep it as a related candidate only; do not assume it can be called or parsed until the official endpoint details are obtained.

## 2. Official documentation and access links

- Current IMD API Management portal: https://api.imd.gov.in/public/
- Current API reference and marine endpoints: https://api.imd.gov.in/public/api_reference.html
- Registration page: https://api.imd.gov.in/public/register.php
- Portal support: https://api.imd.gov.in/public/contact.php
- IMD API implementation page: https://mausam.imd.gov.in/responsive/apis.php
- Older published API documentation (31 March 2023): https://mausam.imd.gov.in/imd_latest/contents/api.pdf
- Port warning visualisation: https://rsmcnewdelhi.imd.gov.in/port-warning.php
- Sea area bulletin visualisation: https://mausam.imd.gov.in/responsive/marine_forecast.php
- Coastal bulletin visualisation: https://mausam.imd.gov.in/responsive/coastal_forecast.php
- IMD Nodal Officer / API access support: sankar.nath@imd.gov.in (the current portal also lists other API support contacts).

The current API reference uses the \`api.imd.gov.in/api/v1/...\` endpoint family. The older PDF documents a different \`mausam.imd.gov.in/api/*.php\` family. Treat these as separate API generations until IMD confirms whether they share authentication, support and usage policies.

## 3. Authentication and access path

### Current API Management portal / v1 endpoints

The current portal exposes account registration and login. Its registration page asks for first name, last name, email, password (minimum 8 characters) and CAPTCHA. It says government organisations registering must use an official email address from specified government/organisation domains.

The public documentation reviewed does **not** specify:
- whether v1 endpoints require a session, API key, bearer token, IP allow-list or some combination;
- how API credentials are issued after registration;
- whether each Marine API requires separate approval;
- whether the account registration alone grants access.

The current portal's existence does not prove the v1 marine endpoints are anonymously accessible or self-service for every user. Contact the IMD API support/Nodal Officer for the access procedure if registration does not expose the endpoint entitlement.

### Older PHP endpoints

The 31 March 2023 API PDF explicitly says users must provide their public IP address to IMD so it can be whitelisted for the old:
- \`https://mausam.imd.gov.in/api/port_wx_api.php\`;
- \`https://mausam.imd.gov.in/api/seaarea_bulletin_api.php\`;
- \`https://mausam.imd.gov.in/api/coastal_bulletin_api.php\`.

The IMD APIs implementation page also links to an IP-whitelisting process.

**Do not assume** that the IP whitelist rule applies identically to the new \`api.imd.gov.in/api/v1\` endpoints. Conversely, do not assume the new portal registration removes the whitelist requirement. That is a specific access question for Stage C / IMD support.

No account was registered, no IP whitelist request was submitted, and no API token was created in this assessment.

## 4. Data formats and structure

- **Protocol:** HTTPS GET-style REST endpoints are documented.
- **Format:** current API reference provides JSON-array sample responses for Sea Area and Coastal Bulletins, and field tables for Port Warning. The older PDF also provides JSON examples.
- **Other formats:** XML, CSV or GeoJSON output was not documented for these specific marine endpoints in the reviewed references.
- **Coordinates:** the sample marine bulletins identify geographic coverage through a named \`Layer\`; no polygon or coordinate geometry is shown in the documented sample.
- **Time fields:** \`Date of Observation\`, \`Valid From\`, \`Validity\` and \`Update Time\` are provided in bulletin examples. The time zone for these exact fields is not fully specified in the visible API reference; confirm whether values are IST or UTC from IMD and preserve raw strings until verified.

The samples use mixed conventions (capitalised names with spaces, numeric IDs as strings and values embedded in text). This is easy to ingest as JSON but requires a careful normalisation step. Keep the complete original payload and do not silently coerce narrative weather fields into numeric severity values.

## 5. Geographic coverage

- These are India Meteorological Department products for Indian ports, sea areas and coastal layers.
- The coastal example explicitly identifies "South Tamilnadu coast" and issuing office ACWC Chennai.
- Sea-area examples include areas such as the South West Bay of Bengal, and the official marine bulletin system covers Indian coastal/sea regions.
- The older API gives a unique \`Port Id\` for each port, but the full port-ID mapping/list was not exposed in the reviewed page.
- The public reference does not provide a complete geospatial polygon dataset or a clear country-by-country coverage statement.

**Coverage classification:** India-specific, not a global marine-weather API. It could be useful as an authoritative national source alongside global marine forecasts such as Open-Meteo Marine or Copernicus Marine.

## 6. Timeliness and historical depth

The public API reference examples include issue/validity/update timestamps, but do not state:
- a guaranteed endpoint refresh interval;
- an API polling interval;
- a historical query parameter or retained archive depth;
- a public change-notification/webhook mechanism.

A separate WMO tropical cyclone manual explains operational coastal bulletins are normally broadcast twice daily and that extra/special/storm bulletins can be issued when a depression, tropical cyclone or other weather system affects the coast. This describes bulletin operations, not an API SLA or guaranteed exact API refresh schedule.

Therefore:
- treat the endpoint as a current bulletin/warning product;
- use the bulletin's own observation/validity/update time;
- do not assume historical archive access;
- do not poll frequently without an IMD-specified interval and cache policy.

## 7. Cost and usage limits

What is publicly established:
- the API Management portal allows account registration;
- the official API pages do not display a published price schedule for the current marine v1 endpoints;
- the reviewed references do not publish a numerical daily/monthly request quota or requests-per-minute limit.

What remains unknown:
- whether the new API endpoints are free for all approved users;
- whether student/academic use requires formal approval;
- per-endpoint request limits, QPS and concurrent-request limits;
- any data-volume or monthly usage cap;
- whether a quota is shown only after login.

Do not label the source "free" merely because the endpoint is documented or the registration page is public. The correct Stage B status is **no public price or quota found; obtain IMD confirmation**.

## 8. Licensing, attribution and retention

The IMD API implementation page says to provide proper attribution to IMD and use client-side caching to optimise performance during peak weather events. The 2023 API guide tells interested organisations to contact the Nodal Officer and use the APIs subject to IMD's terms and conditions.

The documents reviewed do **not** clearly grant blanket permission for:
- long-term storage of every raw bulletin;
- redistribution of the source payload;
- public re-hosting of IMD warnings through our own API;
- commercial use;
- public display of every field without further permission.

A separate IMD Data Service Portal concerns historical meteorological data procurement. Its terms state commercial reproduction is not permitted without competent-authority permission. A 2025 RTI response also says commercial use of AWS observations is not permitted and requires formal requests/approval. These statements are for the historical Data Service Portal/AWS product, not proof that the marine bulletin API has identical conditions. They do show that IMD data-use rights can be product-specific and should not be inferred across all IMD endpoints.

For SupplySentry2, request written confirmation for student project use, automated polling, PostgreSQL retention, public dashboard display, derived risk indicators and any redistribution. At minimum, preserve explicit IMD attribution and implement caching as advised.

## 9. Data quality, limitations and interpretation

### Potential strengths
- authoritative Indian government meteorological source;
- port-specific warning endpoint;
- sea-area and coastal bulletins with validity and update times;
- explicit coastal layer and Port Signal in the current API reference sample;
- narrative wind, weather, visibility and sea-condition information;
- potential complement to port activity/AIS and transport-specific incident feeds.

### Risks and limitations to validate
- narrative fields are not standardised numeric severity values;
- no documented coordinates/polygons in sample; location mapping depends on layer/port identifiers;
- current and older API examples have different field names;
- validity is a duration in the sample, but exact unit/time-zone conventions must be confirmed;
- endpoint update cadence and data retention are not documented;
- port warning is text-only in the published schema;
- the presence of a "Port Signal" field does not automatically mean an official closure order;
- no cargo, vessel, shipment, supplier, road, rail or aircraft data;
- a weather warning is evidence of a condition/hazard, not proof of its impact on a specific transport service.

A coastal bulletin can help describe environmental conditions; a separate operational source is still needed to establish whether a port, road or transport service is actually disrupted.

## 10. Complementarity within SupplySentry2

Potential unique contribution:
- India-specific port warnings and port-signal text;
- coastal/sea-area weather conditions from an official national meteorological authority;
- official issue and validity times;
- Tamil Nadu coastal coverage in documented examples.

How it complements other sources:
- **Open-Meteo Marine / Copernicus Marine:** model-based or broader ocean conditions; IMD adds official Indian bulletin language and port-signal information.
- **GDACS / USGS / cyclone sources:** hazard event context; IMD can add local warning and coastal conditions.
- **PortWatch / AIS provider:** activity signal; IMD can provide a possible weather-warning context to compare with changes in port activity.
- **Road/rail/air transport feeds:** IMD weather warnings can be shared cross-modally when the geographic area overlaps a land corridor or airport, but marine-only sea bulletins should not be treated as road/rail disruptions.

Do not automatically ingest all IMD weather endpoints if Open-Meteo already provides the same general weather variables. The potentially differentiating IMD products are the Port Warning and Coastal Bulletin, especially Port Signal.

## 11. Practical endpoint test status

**Completed in this assessment:**
- inspected the current IMD API Management portal and registration form;
- reviewed current API reference for Port Warning, Sea Area Bulletin and Coastal Bulletin;
- reviewed older API PDF for legacy PHP endpoint paths and explicit public-IP whitelisting requirement;
- inspected IMD's implementation page for attribution, caching guidance and support contacts;
- compared the current API reference sample with older PDF samples and identified field-name differences.

**Not completed:**
- no API endpoint response could be retrieved by the hosted web environment; attempts to open the live v1 Port Warning and Sea Area Bulletin endpoints and older PHP endpoints were inaccessible there;
- no local request was run;
- no registration, IP-whitelist request or API access request was submitted;
- no authenticated response, quota headers, rate limit, latest update timestamp or historical depth has been verified;
- no written licence/retention/public-display permission was obtained.

This is a hosted access limitation, not evidence that IMD's endpoints are down.

### Suggested low-volume PowerShell probe for Stage C

After IMD confirms the access method and, if required, whitelists the public IP, test one request per endpoint. Do not put any password/token in the script. The current v1 endpoints are shown separately from the old PHP endpoint examples.

\`\`\`powershell
$urls = @(
  "https://api.imd.gov.in/api/v1/portwarning",
  "https://api.imd.gov.in/api/v1/seabulletin",
  "https://api.imd.gov.in/api/v1/coastalbulletin"
)

foreach ($url in $urls) {
  Write-Host "\`n--- $url ---"
  try {
    $response = Invoke-WebRequest -Uri $url -Method Get -TimeoutSec 30
    Write-Host "HTTP:" $response.StatusCode
    Write-Host "Content-Type:" $response.Headers["Content-Type"]
    $body = $response.Content
    Write-Host "Body characters:" $body.Length
    try {
      $json = $body | ConvertFrom-Json
      $json | ConvertTo-Json -Depth 8
    } catch {
      Write-Host "Response was not valid JSON. First 1000 chars:"
      $body.Substring(0, [Math]::Min(1000, $body.Length))
    }
  } catch {
    Write-Host "Request failed:" $_.Exception.Message
  }
}
\`\`\`

Run this only after IMD provides/approves access. Share sanitized output only. Inspect the response body and headers, not just HTTP 200; the response could be an HTML login, whitelist or error page.

## 12. Provisional assessment

**Provisional fit: valuable India-specific supporting source, especially for port/coastal warnings; access and reuse status unresolved; not approved for integration.**

Reasons it merits further attention:
- government-authority source;
- differentiated Port Warning and Coastal Bulletin products;
- port-specific IDs and explicit Port Signal field;
- India-specific coast/sea-area coverage, including Tamil Nadu coastal bulletin examples;
- structured JSON samples.

Reasons to withhold selection:
- new API authentication/approval process is unclear;
- older endpoint generation requires public IP whitelisting;
- no public price, request quota or QPS found;
- no documented historical archive or exact API refresh interval;
- no complete port ID/layer geometry mapping in the reviewed API reference;
- long-term storage, public display and derived-data rights are not clearly granted.

**Stage B disposition:** retain as a high-priority India-specific marine-warning candidate for Stage C access testing and permission confirmation. It can complement a global marine forecast source rather than replace it. Do not assume it is free, openly redistributable or operationally equivalent to a port-closure feed until IMD confirms those points.
