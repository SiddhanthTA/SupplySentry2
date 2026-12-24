# Stage B1 Supplement: Road, Rail and Government Data Catalogues

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Stage:** B1, quick feasibility screen of candidates not yet given a dedicated Stage B report  
**Decision type:** research disposition only; not integration approval.

## Screening rules

A candidate advances only when it adds a distinct, useful data role; has a plausible access route; covers a relevant geography; and has manageable usage, licence and integration conditions. A data standard is not a provider. A portal is not itself a dataset. Public documentation is not proof of an accessible API or a permitted right to persist or redistribute its records.

## 1. Road traffic: INRIX APIs

**What it offers.** INRIX documents traffic products covering real-time traffic, speed, incidents/safety alerts, routing and related mobility data. Its developer documentation describes authenticated API access, with credentials used to obtain an access token. Responses and products vary by API.

**Coverage and value.** INRIX states broad multi-country coverage (the reviewed documentation describes more than 50 countries), making it a possible alternative to TomTom Orbis v2 and HERE Traffic. The exact coverage and quality on the project's target Indian roads must be confirmed at product and road-segment level; a broad country claim is not a guarantee of dense local data.

**Access, cost and terms.** API authentication is required. A public, clearly quantified no-cost student allowance and a complete self-service price/redistribution entitlement were not established in this screen. Do not treat a sales contact or documentation access as permission to call or store data.

**Limitations and overlap.** It overlaps heavily with HERE and TomTom for road flow and incidents. Adding all three would create redundant integrations before the project has shown that any one provider has sufficient coverage.

**B1 disposition: KEEP OUT OF FIRST WAVE / DEFER.** Keep INRIX as a replacement candidate only if TomTom and HERE fail on target-road coverage, usable quota or terms. It does not earn a parallel connector at this stage.

**Official reference:** [INRIX developer documentation](https://docs.inrix.com/).

## 2. Road traffic: Uber Traffic and Incidents APIs

**What it offers.** The documentation describes traffic speed on directed road segments and incident types such as closures, accidents and roadworks. The traffic and incident products are separate API capabilities.

**Access.** The reviewed documentation identifies these as private APIs. An application needs explicit OAuth permissions/scopes (including maps.traffic and/or maps.incidents) granted by Uber; credentials must be handled server-side. This is not an open anonymous endpoint.

**Coverage and usefulness.** Even if access were granted, the project would need to establish target-country and target-road coverage, incident semantics, update behaviour and any permitted academic use. No independent India entitlement or student quota was established in this screen.

**Limitations and overlap.** It overlaps with TomTom/HERE/INRIX, while its private-scope access creates a high onboarding dependency. API descriptions are not evidence that this project can obtain the required scopes.

**B1 disposition: DEFER / ACCESS-GATED.** Do not spend B2 time or design Agent 1 around Uber unless access is explicitly granted and the use terms are supplied.

**Official references:** [Uber Traffic and Incidents overview](https://developer.uber.com/docs/maps/traffic-incidents/introduction); [Uber authentication and scopes](https://developer.uber.com/docs/maps/traffic-incidents/guides/authentication).

## 3. GTFS Realtime: a standard, not a source

**What it is.** GTFS Realtime is a data format/protocol for public-transport information, including trip updates, vehicle positions and service alerts. It is normally distributed by a transit agency or other provider as a feed, often using Protocol Buffers.

**Why the distinction matters.** There is no universal GTFS-RT endpoint to query. Each agency controls whether it publishes a feed, which modes and services it covers, its update frequency, API terms and geographic reach. A GTFS-RT feed may describe passenger transit and should not be assumed to cover freight trains, line capacity or long-haul logistics.

**Licence and complexity.** The GTFS-Realtime specification repository is Apache-2.0, but that does not grant rights to the underlying feed data. A feed's provider-specific terms remain controlling.

**B1 disposition: NOT A PROVIDER / DEFER.** Record GTFS-RT as a supported format to recognise if a relevant rail/transit provider is selected. Do not count it as one of the project's source APIs.

**Official references:** [GTFS Realtime documentation](https://gtfs.org/documentation/realtime/); [GTFS-Realtime specification repository](https://github.com/google/transit).

## 4. Entur real-time public-transport feeds

**What it offers.** Entur publishes Norwegian public-transport real-time data using formats including SIRI and GTFS Realtime. The reviewed service information describes trip updates, vehicle positions and service alerts, with the feed collection refreshed on a short cadence (the page states 15 seconds).

**Coverage and fit.** This is a national Norwegian ecosystem, not a global rail feed. Its value is strongest for passenger/public transport in Norway. It does not establish access to Indian Railways freight movements or a global freight dataset.

**Access and terms.** Entur has a developer/data platform and provider-specific access conditions. Before use, an implementation would still need to inspect the selected dataset's licence, registration and rate constraints. A 15-second feed refresh does not guarantee each vehicle position or operational record is itself updated every 15 seconds.

**B1 disposition: DEFER.** Technically credible, but outside the likely India-first operating geography and not a suitable substitute for freight-focused rail operational evidence. Revisit only if a Norwegian passenger/rail test region is deliberately introduced.

**Official reference:** [Entur real-time data](https://developer.entur.org/pages-real-time-intro/).

## 5. UK Rail Data Marketplace

**What it offers.** The marketplace distributes UK rail data products, including passenger-facing service information and disruption/bulletin products. Some material uses UK rail-specific interfaces and controlled onboarding.

**Coverage and fit.** It is restricted to Great Britain rail services. The existence of passenger service disruption records does not prove freight train movement, wagon/load visibility or international freight coverage. Its potential value is as a UK rail operational context source, not a general rail connector.

**Access and rights.** Product onboarding, account eligibility, product-specific licence and any operational/commercial restrictions need to be checked for the selected product. Marketplace access does not automatically imply that every dataset is freely downloadable or storable.

**B1 disposition: CONDITIONAL.** Retain only if the fictional network or evaluation region includes Great Britain and the specific product supplies relevant rail disruption information with permitted academic use. Otherwise defer.

**Existing deeper reports:** [National Rail Disruptions API](../stage-b/nationalrail-disruptions-api-rdm.md), [Network Rail train movements](../stage-b/network-rail-open-data-train-movements.md), and [Darwin real-time train information](../stage-b/darwin-real-time-train-information-rdm.md).

**Official reference:** [UK Rail Data Marketplace](https://raildata.org.uk/).

## 6. OpenRailwayMap and OSM rail features

**What it offers.** OpenRailwayMap visualises railway infrastructure using OpenStreetMap-derived data. The underlying OSM rail tags can describe mapped railway lines, stations, yards and infrastructure attributes.

**Role and limitations.** This is network reference data, not real-time train operation, freight load tracking, line possession, incident or closure status. Completeness and tag quality depend on mapping and local contributors. It is complementary to an operational rail feed only as a geography/network layer.

**Licence.** The underlying OpenStreetMap database is ODbL. Attribution and possible share-alike obligations need to be assessed for the database and any produced derivative. A map viewer does not change the source-data licence.

**B1 disposition: DUPLICATE / KEEP AS OSM RAIL LAYER.** Do not create a separate provider integration alongside the already assessed OSM/Geofabrik candidate. Include rail features in the same regional OSM extract if the project uses them.

**Official references:** [OpenRailwayMap](https://www.openrailwaymap.org/); [OSM copyright and licence](https://www.openstreetmap.org/copyright).

## 7. India IMD highway warnings (NHAI category)

**What is documented.** The current IMD API catalogue lists highway-related products under an NHAI category, including a Highway Nowcast Warning and a five-day Highway Warning. The same catalogue also lists marine products such as Port Warning, Sea Area Bulletin and Coastal Bulletin.

**What it could contribute.** If the service returns spatially meaningful warnings, issue/validity timestamps and a clear highway/region reference, it could provide India-specific weather-risk context for road corridors. This would complement a road-network dataset and a traffic incident source.

**What it does not prove.** A highway weather warning is not a road-authority closure notice. Rain, wind or other weather conditions must not be normalised as a confirmed blocked road. The exact NHAI endpoint, response schema, access requirements, rate limits and reuse terms remain to be tested; the IMD catalogue listing alone is insufficient.

**Access.** The IMD API platform exposes an API reference and an account-oriented management portal. Whether the specific highway product is freely available to this academic project without IP allowlisting or approval must be checked before integration.

**B1 disposition: CONDITIONAL KEEP.** Preserve as an India-specific weather-warning candidate for B2 documentation/access verification. Do not call it an open public closure API and do not grant endpoint-tested status yet.

**Official references:** [IMD API catalogue](https://api.imd.gov.in/public/api_reference.html); [IMD API platform](https://api.imd.gov.in/).

## 8. Government Open Data Platform and flight schedule resource

**What it is.** data.gov.in is a catalogue and access platform for individual datasets from Indian public authorities. API availability, update frequency, fields and licence are dataset-specific. Registered users can obtain an API key for resources that expose a supported API.

**Flight schedule candidate.** The discovered Flight Schedule resource lists fields such as airline, days of operation, destination, flight number and origin. Its published granularity is half-yearly, and its page reports an update date of 23 October 2026. That does not make it a real-time flight-position/status feed, and the visible metadata alone does not prove a stable API response.

**Licence.** The Government Open Data License - India can permit reuse of covered shareable, non-sensitive public-funded datasets, including commercial and non-commercial uses, with attribution. It applies only where the individual dataset is actually published under that licence. Do not infer that every resource in the portal is automatically covered.

**B1 disposition:**
- **Portal:** NOT A SOURCE / DATASET DISCOVERY ONLY. Assess one named resource at a time.
- **Flight Schedule:** DEFER / REFERENCE ONLY. It may help construct a synthetic flight schedule lookup if a current downloadable/API record is confirmed, but it cannot support live delay/cancellation monitoring.

**Official references:** [data.gov.in Flight Schedule](https://data.gov.in/resource/flight-schedule); [data.gov.in API help](https://data.gov.in/help); [Government Open Data License - India](https://data.gov.in/sites/default/files/Government_Open_Data_License_-_India.pdf).

## Summary decisions

| Candidate | B1 disposition | Why |
|---|---|---|
| INRIX | DEFER | Commercial/authenticated and overlaps HERE/TomTom; no student quota established |
| Uber Traffic/Incidents | DEFER / ACCESS-GATED | Private API requiring granted OAuth scopes |
| GTFS Realtime | NOT A PROVIDER / DEFER | Protocol only; an agency feed is required |
| Entur | DEFER | Strong feed mechanics, but Norway passenger transport is not the target freight geography |
| UK Rail Data Marketplace | CONDITIONAL | Useful only for a Great Britain rail scenario and a permitted product |
| OpenRailwayMap | DUPLICATE | Reuse as an OSM rail layer, not an independent provider |
| IMD NHAI warnings | CONDITIONAL KEEP | India corridor weather-warning candidate; endpoint/access/schema unverified |
| data.gov.in portal | NOT A SOURCE | Dataset discovery platform; rights and access are resource-specific |
| data.gov.in Flight Schedule | DEFER / REFERENCE ONLY | Half-yearly schedule context, not live flight operations |

**B1 outcome:** no new operational source from this group is approved for integration. IMD NHAI and a region-specific UK rail product are the only candidates retained for conditional deeper checks, subject to the project geography chosen in B2.
