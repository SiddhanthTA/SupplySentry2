# Stage B source assessment — Indian Railways NTES LiveStation API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; customer credentials and permitted third-party use are not established.  
**Source role:** Passenger train station-arrival/departure information and delay indicators (not a freight-specific feed).

## 1. What this source provides

NTES is the National Train Enquiry System operated through Indian Railways/CRIS. Its public project description says users can query a running train's current status and expected arrival/departure at a station; diverted and partially cancelled routes are also shown in relevant cases.

The reviewed official integration specification describes one specific web service:

- API name: **LiveStation** (service number 951).
- Purpose: list trains arriving at or departing from a requested station within a specified forward time window.
- Supported time horizon: 30, 60, 120, 180, 240 or 480 minutes (the parameter description states 30 minimum and 480 maximum).
- Optional direction filter: `goingTo` station code.

The specification's train records include:
- 5-digit train number and train name;
- train type and subtype;
- source and destination station codes/names;
- actual source/destination fields for partial route changes;
- scheduled arrival/departure time and expected arrival/departure time;
- arrived/departed flags;
- arrival and departure delay strings;
- expected delay and current status text;
- platform number and arrival/departure indicator.

These fields are useful for passenger train service context. They are not evidence that the endpoint exposes freight rake or consignment movement. The official NTES specification is a station-board-oriented service and its examples use passenger train names/types. Treat freight applicability as unproven and do not use it as a substitute for FOIS.

## 2. Official access and endpoint

- CRIS NTES overview: https://www.cris.org.in/loadpage?page=proNTES
- Official NTES/IPIS LiveStation integration specification (2021): https://rb.indianrailways.gov.in/uploads/directorate/tele_comm/ImpLetters/API_based_NTES-IPIS_Integration.pdf
- Documented Internet endpoint: `https://enquiry.indianrail.gov.in/ntessrvc/TrainService?action=LiveStation`

The documented request is:
- HTTPS POST;
- JSON request body;
- request URI uses `TrainService?action=LiveStation`;
- sample JSON: `{"station":"NDLS","nextMins":60}`;
- optional `goingTo` field narrows the direction at junction stations.

The public CRIS NTES page also describes a Spot Your Train function and current running status/ETA/ETD. This does not establish that every public website capability has a supported API.

## 3. Authentication and access restrictions

The integration specification requires two request headers:
- `custID`;
- `custPass`.

The document states these values **will be shared separately**. That means the endpoint is not an anonymous public API and the spec does not describe a self-service API-key registration process.

The document describes the calling client as the IPIS (Integrated Passenger Information System) software at railway stations, which should call the service every three minutes to refresh station display boards. This is a specific operational integration use case, not an advertised public developer programme.

The specification also contains an explicit confidentiality statement: distribution is restricted and the document/content is not to be shown or released without prior CRIS consent. It states that the document belongs to CRIS and may not be copied or redistributed without written consent. This assessment records only the minimum technical facts needed to evaluate the source; it does not republish the specification.

**Practical implication:** do not try to call this endpoint with guessed headers, reverse-engineer the NTES website, or bypass credentials. A formal permission/credential request is required before a test.

## 4. Formats and schema

- **Protocol:** HTTPS REST-style service.
- **Method:** POST.
- **Request:** JSON.
- **Response:** the specification describes JSON payloads and documents a `vTrainList` array/object structure, plus service-call and service-data status flags.
- **Example input:** station code plus next-minute window.
- **Station codes:** short uppercase Indian Railway station codes (1–4 alphabetic characters in the specification).
- **Train number:** 5-digit number in the example schema.
- **Time strings:** date/time examples include `dd-MMM-yyyy HH:mm`; separate HH:mm display forms are also provided.
- **Output fields:** train ID/name/type, source/destination, scheduled and expected times, arrival/departure status, delay and platform.

No XML, CSV or GeoJSON output is documented for this service.

## 5. Geographic coverage

The LiveStation service queries stations in the Indian Railways NTES domain. This is India-specific, not global.

It returns a station-centred list of trains for a selected time window. The specification does not describe a global corridor query or a nationwide train-movement stream from this endpoint.

## 6. Update frequency and historical depth

- The integration guidance says station display software should call the LiveStation service every **3 minutes** to refresh the latest list. This is a recommended polling interval for the station-display client, not proof of a universal server-side update interval or an external user's permitted polling rate.
- The query looks forward up to 480 minutes.
- The reviewed spec does not provide a historical archive endpoint, event-history retention period or bulk historical download.

Use it as a near-current station board snapshot only if access is authorised. Do not assume the service allows retrospective analysis.

## 7. Pricing, usage limits and rate limits

The integration specification does not publish:
- a free or paid external developer tier;
- a monetary API price;
- a monthly request quota;
- a QPS/RPS limit;
- a public fair-use policy.

The document's 3-minute refresh recommendation is for IPIS station display systems. It must not be converted into an independent student's polling entitlement. Costs and permitted usage are unknown until CRIS/Indian Railways confirms access conditions.

## 8. Reliability and data quality considerations

Useful fields:
- scheduled vs expected arrival/departure;
- numeric-like delay duration represented as a time string;
- explicit arrived/departed flags;
- source/destination station identities;
- actual route endpoints to indicate partial cancellation or route change;
- train status and platform.

Risks:
- the source spec is dated 2021; current endpoint version/support must be reconfirmed;
- no public SLA or endpoint availability commitment was found;
- no public sample response was tested;
- station-board data only shows the selected station/time window, not complete route geometry;
- timestamps and delays need normalisation, especially for trains crossing midnight;
- no confidence/uncertainty field is established in the reviewed specification;
- the endpoint's passenger-service scope is not a freight-data source.

## 9. Licensing, storage and redistribution

The integration specification itself includes a confidentiality restriction and copyright statement requiring prior written consent for copying/redistribution of the document. Do not reproduce its specification contents in project deliverables.

That document does not provide a separate data licence for storing, processing, displaying or redistributing live NTES service data. Data-use rights, academic use, retention and downstream display must be explicitly confirmed with CRIS/Indian Railways as part of any credential request.

## 10. Complementarity within SupplySentry2

Potential use:
- identify a disruption/delay pattern affecting a particular passenger service or station;
- provide station-level rail service context alongside weather, disaster and geographic information;
- possibly corroborate broader network disruption reports.

Major limitation for our project:
- supply-chain freight normally moves via freight trains/rakes/consignments; this endpoint is not documented as exposing those.
- FOIS is the more directly relevant Indian freight candidate, although FOIS access is also unresolved.
- passenger service disruption at a station does not prove that freight services on the same route are delayed.

Therefore, even if NTES credentials were available, its relevance to freight-risk monitoring would be secondary and should be tested before inclusion.

## 11. Practical testing status and what would be needed

**Completed:** reviewed the official CRIS NTES description and the Railway Board-hosted LiveStation integration specification, including request method, credential headers, sample input, polling guidance, output schema and error-response descriptions.

**Not completed:** no credentials were requested, no authenticated API call was made, no current response was obtained, and no sample payload was parsed.

Before testing:
1. ask CRIS whether the service is currently supported and whether a university research project may access it;
2. ask whether a test account/customer ID and password can be issued;
3. confirm the intended data fields, scope and whether any freight train records are included;
4. obtain written permitted polling frequency, request limits and service costs;
5. obtain data rights covering storage, retention, public display and derivative outputs.

Do not use undocumented browser endpoints or credential workarounds.

## 12. Provisional assessment

**Provisional fit: technically defined but access-gated passenger-rail source; weak direct fit for freight supply-chain monitoring.**

Strengths:
- official Indian Railways/CRIS documentation;
- clear POST/JSON request shape;
- structured ETA/ETD, delay, status and station fields;
- India station coverage;
- a documented 3-minute polling model for its intended station-display client.

Limitations:
- credentials supplied separately;
- documented for IPIS station display, not open public developer use;
- usage, pricing and rate limits unknown;
- historical depth not documented;
- passenger-oriented scope; no proven freight rake/consignment fields;
- spec confidentiality and data-use rights need formal confirmation.

**Stage B disposition:** retain as a secondary Indian rail operations candidate only if passenger-service disruption context is useful. Do not select it as the project's primary rail-freight data source; keep FOIS as the freight-specific candidate pending authorised access.
