# ArcGIS Traffic Map Service — Stage C Feasibility Report

**Research date:** 2026-12-26  
**Branch:** `phase-2/source-feasibility`  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu, India  
**Evidence state:** **DOCUMENTATION_VERIFIED; OFFLINE_PROBE_AND_TESTS_PREPARED; LIVE ACCESS PERMISSION-GATED; NO LIVE REQUESTS MADE**  
**Decision:** Keep as a conditional benchmark candidate. Do not execute live identify requests under the standard ArcGIS Location Platform terms unless Esri has provided written permission and an applicable agreement authorizes the intended result processing.

---

## 1. Service and value proposition

The official ArcGIS Traffic Map Service is a dynamic map service intended to visualize real-time traffic speeds and incidents such as accidents, construction and road closures. Esri states that traffic speed and incident information is updated every five minutes. It can be useful as a reference for visual traffic conditions, but the API is documented as a map service, not as a simple open bulk traffic feed.

Official service root:

```text
https://traffic.arcgis.com/arcgis/rest/services/World/Traffic/MapServer
```

Official documentation: [Traffic map service](https://developers.arcgis.com/rest/network/api-reference/traffic-service.htm).

The service's speed display represents traffic relative to free-flow conditions, not necessarily raw kilometres per hour. A visual speed class/colour must not be converted into a made-up numeric speed. The service also includes incident and road-closure layers. Traffic incidents are refreshed, not a permanent historic incident archive.

## 2. Relevant Asia Pacific layers

The service documentation lists these Asia Pacific layer IDs:

| Layer ID | Official layer name | Intended signal |
|---:|---|---|
| 42 | Live Traffic | Live traffic speed features |
| 43 | Traffic | Historical and live traffic layer |
| 48 | Traffic Incidents Detailed | Detailed incident features |
| 63 | Road Closures Detailed | Detailed closure features |

The same documentation lists India-specific duplicate traffic layers 34 and 35, but explicitly directs users not to use those for India because the same content is available through the Asia Pacific layers. The prepared probe therefore requests IDs **42, 43, 48 and 63**, not 34/35.

The separate ArcGIS Routing Service country-coverage table lists India as having Predictive Traffic and Traffic Incidents coverage. That is a country-level network-data statement, not proof that the Traffic Map Service will return features for either port approach. The two port-area requests are designed to test that distinction.

References:
- [ArcGIS Traffic Map Service and region/layer table](https://developers.arcgis.com/rest/network/api-reference/traffic-service.htm)
- [ArcGIS routing network data coverage](https://developers.arcgis.com/rest/network/api-reference/network-coverage.htm)

## 3. Correct REST operations

The package uses two documented operations:

### 3.1 MapServer metadata

`GET https://traffic.arcgis.com/arcgis/rest/services/World/Traffic/MapServer?f=pjson`

Checks:
- service response and version metadata;
- service `capabilities`, especially `Query`;
- presence and exact names of Asia Pacific layers 42, 43, 48 and 63;
- `timeInfo` and `maxRecordCount`, where supplied.

### 3.2 Identify within each pilot envelope

`GET https://traffic.arcgis.com/arcgis/rest/services/World/Traffic/MapServer/identify`

The operation requires Query capability. It returns result entries with layer ID/name, geometry/geometry type and attributes. The prepared query uses the documented envelope form:

- `geometryType=esriGeometryEnvelope`
- `geometry=minX,minY,maxX,maxY`
- `sr=4326`
- `layers=all:42,43,48,63`
- `tolerance=2`
- `mapExtent=minX,minY,maxX,maxY`
- `imageDisplay=1024,768,96`
- `returnGeometry=true`
- `f=json`

There is one separate envelope for Chennai Port and one for Kamarajar Port. These are spatial discovery windows around project reference points, not port-gate polygons or validated freight routes.

The probe reports only feature counts by layer, geometry-type counts, field-name diagnostics and transfer-limit flags. It does not retain attribute values, feature geometries or raw responses. It does not paginate. An empty identify response means no feature was returned for that query at that request time; it does not prove the city has no traffic.

Reference: [Identify (Map Service) REST operation](https://developers.arcgis.com/rest/services-reference/enterprise/identify-map-service/).

## 4. Access, pricing and legal restrictions

A valid ArcGIS access token or API key may be required, depending on the user's account/service entitlement. The probe reads a value from `ARCGIS_TRAFFIC_TOKEN` and supplies it as the REST `token` parameter. It does not create an account, generate a credential, enable a billing plan or print the token. The exact entitlement and pricing for this specific Traffic Map Service endpoint must be verified in the account before a live call; the general Location Platform price page is not a substitute for a service-specific quote or usage check.

**The legal gate is the main blocker.** The current ArcGIS Location Platform Agreement is revised 21 November 2025. Unless a signed agreement supersedes it, the agreement states, among other things:

- benchmark tests of availability, performance or functionality require prior written permission from Esri and its licensors;
- Resultant Output is limited to visualization within Customer Applications;
- Resultant Output may not be scraped, downloaded or extracted, nor cached/stored except for narrow stated exceptions.

The proposed `identify` call explicitly extracts feature results and inspects their fields. That is beyond a map-image-only visualization flow. A SupplySentry risk-analysis backend also needs to process structured results. Therefore **do not treat the public REST documentation or a valid token as permission to conduct this test or to use the output for SupplySentry analytics**.

Before any live request, obtain written clarification/permission that covers:
1. the bounded availability and feature-identify/benchmark test;
2. transient processing and inspection of returned attributes for academic research;
3. the intended non-commercial project use, dashboard display, retention and derived summaries;
4. the required Esri/third-party data attribution;
5. service entitlement, usage limits and any billable credits.

A different signed Esri agreement or third-party data licence may apply; the account-specific contract must be checked. Without written permission addressing these points, keep this candidate documentation-only and do not run `--run-live`.

References:
- [ArcGIS Location Platform Agreement (revised 2025-11-21)](https://www.esri.com/content/dam/esrisites/en-us/media/legal/platform/platform-legal.pdf)
- [ArcGIS Location Platform pricing](https://location.arcgis.com/pricing/)
- [ArcGIS authentication documentation](https://developers.arcgis.com/documentation/security-and-authentication/)

## 5. Bounded Stage C test package

Files:
- Probe: `experiments/source-probes/stage-c/probe_arcgis_traffic.py`
- Offline suite: `experiments/source-probes/stage-c/test_arcgis_traffic.py`

The live design is capped at three sequential GETs:

1. MapServer metadata once.
2. Identify once for Chennai Port.
3. Identify once for Kamarajar Port.

Safeguards:
- 3 requests maximum; no retries, redirects or pagination;
- 25-second timeout and 2 MiB response cap;
- stop after HTTP 401/403/429/498/499 or an ArcGIS JSON error indicating those conditions;
- validate Query capability and all requested Asia Pacific layers before sending identify requests;
- token from environment variable only;
- no response, geometry, attributes or derived file saved locally.

The script's live mode requires all of these command-line confirmations before any HTTP request is attempted:
- `--confirm-esri-written-permission`
- `--confirm-esri-analysis-rights`
- `--confirm-esri-billing-reviewed`

The offline suite validates request count, layer IDs, envelope parameter construction, port separation, metadata schema, identify parsing, layer counts, empty results, unknown layer IDs, transfer-limit warnings and error envelopes. Offline tests and plan mode make zero network requests.

## 6. Commands

From the repository root in Windows PowerShell:

```powershell
py -3.12 .\experiments\source-probes\stage-c\test_arcgis_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_arcgis_traffic.py --show-plan
```

These commands are safe offline checks.

**Do not run the following live command unless the written Esri approval and applicable usage rights described above have been obtained and the account's billing has been reviewed:**

```powershell
$env:ARCGIS_TRAFFIC_TOKEN = "YOUR_ARCGIS_TOKEN"
py -3.12 .\experiments\source-probes\stage-c\probe_arcgis_traffic.py --run-live --confirm-esri-written-permission --confirm-esri-analysis-rights --confirm-esri-billing-reviewed
Remove-Item Env:ARCGIS_TRAFFIC_TOKEN
```

The required switches are safeguards, not a substitute for Esri's written permission or a licence grant. Do not paste the token into chat or commit it.

## 7. Stage C decision criteria

- **Live Traffic layer 42 returns features:** evidence of a live traffic visualization feature in the sampled area, subject to legal approval and later road relevance checks.
- **Only layer 43 returns features:** combined/historical traffic context was returned; do not call it a live-only observation.
- **Incident/closure layers return features:** structured incident/closure context exists in that envelope, but the event's relationship to freight operations still needs validation.
- **No features:** only a no-feature result for the selected layer/envelope/time; not citywide absence.
- **Missing layer / Query capability / access token:** stop and document; do not attempt a different endpoint or access workaround.
- **Transfer limit reached:** mark the sample incomplete; do not paginate within this first screen.

Even if the service is accessible and returns features, its legal terms may make it unsuitable for a persistent multi-agent analytics backend. The source-selection decision must weigh legal permission before data quality.

## 8. Evidence accounting

This report records official documentation research and repository-level preparation on 2026-12-26. **No ArcGIS Traffic Map Service request was made by this research.** The India coverage note is a national-level documentation signal only, not a claim of Chennai or port-area service coverage.
