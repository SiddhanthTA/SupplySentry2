# Stage B source assessment — Cirium Sky NOTAMs API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; contract entitlement, credentials, price and live response remain unverified.  
**Source role:** Global aeronautical restrictions and hazard notices — NOTAMs by FIR, aerodrome, country, code, text or geometry.

## 1. What the source provides

Cirium's current Sky NOTAM APIs provide access to the current set of issued NOTAM alerts. NOTAMs can cover airport/aerodrome conditions, closed runways or airspace, obstacles, navigation-related restrictions and other aeronautical hazards.

The current product documentation exposes retrieval by:
- ICAO Flight Information Region (FIR) code;
- ICAO aerodrome code;
- country code;
- NOTAM Q-code;
- text phrase;
- user-defined GeoJSON geometry.

The geometry endpoint searches notices whose geometry falls wholly or partly within 1 nautical mile of the axis-aligned bounding box of the supplied GeoJSON geometry. The country volumes endpoint splits multi-polygon notices into separate geometry objects for mapping.

This is directly relevant to identifying operational restrictions near airports and routes. It is not a flight-status feed, cargo manifest or proof that a named shipment has been affected.

## 2. Official documentation and product route

- Current Cirium Sky NOTAMs API reference: https://developer.studios.cirium.io/apis/cirium-sky-api/notam
- Cirium Sky API subscription plans: https://developer.cirium.com/apis/cirium-sky-api/subscriptions
- Cirium API overview: https://developer.cirium.com/apis/overview
- Cirium Sky Developer Studio: https://developer.studios.cirium.io/
- Cirium Sky Stream overview: https://developer.cirium.com/apis/cirium-sky-stream/get-started
- Cirium NOTAM product documentation states the API is contract-gated.

The current endpoint base shown by the API reference is:

`https://api.sky.cirium.com/v1/notams`

Documented path examples include:
- `GET /fir-code-icao/{firCodeIcao}`
- `GET /aerodrome/{aerodromeCodeIcao}`
- `GET /qcode/{qcode}`
- `GET /text/{text}`
- `POST /` for a user-defined GeoJSON geometry query
- `GET /country-code-iso/{countryCodeIso}`
- `GET /country-code-iso/{countryCodeIso}/volumes`

## 3. Authentication and access

- Authorization is required by the API.
- The public API reference lists an `Authorization` header but does not expose the full credential-generation and token scheme in its public page text.
- The API's licensing section says **NOTAM Data APIs currently require a contract**.
- Cirium advertises a general 14-day free Cirium Sky API trial with limited queries; this does not establish that this specific NOTAM API is included in the trial. Confirm the entitlement before assuming it can be tested.
- Current subscription options include a pay-as-you-go plan for a selection of APIs and contract plans for full/high-volume access. The NOTAM endpoint's direct contract requirement takes precedence over assuming it is available on the general pay-as-you-go tier.

No Cirium account, contract, credentials or API call was made for this assessment.

## 4. Data formats and query structure

The current NOTAM API reference documents:
- JSON responses for FIR, aerodrome, Q-code, text and country queries (the response contains GeoJSON-style NOTAM features);
- GeoJSON response for user-defined geometry queries using `Accept: application/geo+json`;
- JSON or GeoJSON media types depending on endpoint;
- optional gzip transfer when the client sends `Accept-Encoding: gzip`; a compressed response is confirmed by `Content-Encoding: gzip`.

Supported query filters:
- `qcode`: five-character ICAO Q-code beginning with Q;
- `text_contains`: a comma-separated list of short alphanumeric phrases, with all listed words required to match;
- FIR/aerodrome/country code path filters;
- GeoJSON polygon body for area search.

The API has an OpenAPI specification downloadable from the documentation page. The full current field schema and response pagination/maximum-record behaviour need to be inspected from that spec and an authenticated sample. Do not take the old Laminar Data Hub v2 schema as an exact contract for the current Sky API unless Cirium confirms the schema is identical.

## 5. Geographic coverage

The current NOTAM documentation states **global coverage**. It supports lookup by FIR, ICAO aerodrome and country code.

"Global coverage" is a provider statement; actual completeness may vary by national NOTAM source, FIR, message type and the geometry provided. The country-code field is derived from the NOTAM's location property where that location is a valid ICAO designator, not from the free-text message or geometry. This means a notice may not be assigned a country code merely because its geometry overlaps a country's territory.

The API is not limited to the United States or India; it is the strongest explicitly global NOTAM candidate identified in this part of Stage B.

## 6. Update frequency and historical depth

- The current API page says NOTAM API responses are cached for **60 seconds**.
- This is an API response cache duration, not a guarantee that each underlying NOTAM source refreshes every minute.
- The API is described as returning the current set of issued NOTAM alerts.
- The reviewed documentation does not establish a historical archive period, query-by-issued-date history, retention of expired/cancelled notices or a replay endpoint.

Treat this as a current-notice query source only until a contract/API test proves historical access. For historical NOTAM analysis, another data product or an agreed archive may be necessary.

## 7. Pricing and usage limits

Current published information:
- NOTAM API: contract required.
- Cirium Sky general trial: 14 days of free access with limited queries.
- Cirium's general subscription page describes a pay-as-you-go plan with billed monthly access to a selection of APIs and contract plans with unlimited queries subject to contract.
- The NOTAM-specific page does not publish its monetary contract price, numeric request quota, calls per minute, data-volume limit or per-query price.

Important qualification:
- The general 14-day trial is not proof that the contract-only NOTAM endpoint is enabled for every trial user.
- The old FlightStats/Laminar developer pages describe legacy platform tiers and request caps. They are being replaced by the new Cirium API platform and must not be used as current pricing/limit figures for this Sky NOTAM API.
- Any rate limit or quota beyond the API's cache policy must be confirmed in the contract/account.

**Cost status:** not publicly priced; likely a commercial procurement decision. Do not assume it is affordable for the project.

## 8. Licence, storage and redistribution

The current API documentation states a contract is required. The publicly accessible endpoint page does not provide enough detail to establish:
- academic/student project rights;
- storage and retention of raw NOTAM responses;
- display of raw text or geometries on a public dashboard;
- sharing with a university team;
- redistribution of raw or derived records;
- usage after a trial ends or a contract terminates.

The governing Cirium Sky product agreement and NOTAM-specific contract must be reviewed before any persistent collection or public display. A free trial, if granted, does not automatically grant long-term storage or redistribution rights.

## 9. Data quality and interpretation risks

Potential strengths:
- global NOTAM coverage claim;
- query by FIR, aerodrome, country, Q-code, text and geometry;
- structured JSON/GeoJSON output;
- geometry-aware filtering and a country-volume endpoint;
- unique NOTAM API cache policy;
- current API documentation with downloadable OpenAPI specification.

Risks to test:
- completeness by country/FIR and individual NOTAM category;
- missing or approximate geometries;
- geometry inference from text and Q-line can be imperfect;
- the geometry filter uses a 1-NM proximity rule around an axis-aligned bounding box, which may return notices that are near but not fully inside the intended route/area;
- countryCode derives from location indicator, not actual geometry;
- no exact historical retention confirmed;
- current quota and rate limits are contract-specific/unknown;
- contract requirements make it potentially expensive for a student project.

## 10. Complementarity within SupplySentry2

Cirium NOTAMs could supply an aeronautical restriction layer:
- AAI AIM India: authoritative national Indian notices, subject to access limitations;
- FAA NMS: official U.S. notices, subject to access limitations;
- AviationWeather.gov: weather observations, forecasts and SIGMET warnings;
- FlightAware or another flight operations feed: actual movement/status and observed operational impact;
- airport/airspace reference data: location and FIR matching.

This is coherent because weather and actual flight status do different jobs from NOTAM restrictions. Cirium could reduce the need to integrate separate FAA and AAI interfaces if its global feed includes the notices required for those regions and its licence allows the project use. That must be verified; do not assume global coverage means every national authority is fully represented.

## 11. Practical testing status and next step

**Completed:** reviewed the current Cirium Sky NOTAM API reference, query shapes, geographic coverage statement, required authorization, GeoJSON output, gzip behaviour, 60-second response cache, contract requirement, and general Sky subscription/trial information.

**Not completed:** no account was created, no contract was requested, no trial entitlement confirmed for NOTAMs, no credential was issued, no live response was retrieved and no current OpenAPI document was downloaded.

Before a sample call:
1. ask Cirium whether the NOTAM API can be enabled for its 14-day student/academic trial or only under a paid contract;
2. obtain the API OpenAPI file and exact auth/credential instructions;
3. request price, request quota/QPS, record/response caps and history retention;
4. confirm raw-storage, academic use and public-display/redistribution permissions;
5. if approved, query one FIR and one Indian aerodrome, and compare results with an official AAI notice list;
6. test duplicate/cancel/replacement lifecycle, geometry completeness, update timestamps and the 60-second cache behaviour.

Do not send frequent repeated requests during feasibility research. The 60-second cache means repeated calls inside that window may not return new source data.

## 12. Provisional assessment

**Provisional fit: technically strong global NOTAM source, but expensive/access-gated and rights-dependent.**

Strengths:
- global coverage claim;
- JSON/GeoJSON;
- FIR, airport, country, Q-code, text and geometry filtering;
- 60-second response cache;
- useful for linking airspace/aerodrome restrictions to flight/weather observations.

Limitations:
- NOTAM APIs require a contract;
- general 14-day trial does not prove NOTAM entitlement;
- no public price or numeric usage quota;
- exact field schema and pagination need authenticated/OpenAPI inspection;
- no historical archive depth confirmed;
- data licence and storage/display rights contract-dependent.

**Stage B disposition:** keep as a high-capability global NOTAM benchmark, but low-priority for actual student-project selection unless Cirium offers trial access and affordable academic terms. Compare it against official AAI/FAA access first. It may be the cleanest global notice layer if budget and data rights are solved, but we should not build the system around it on a vague free-trial assumption.
