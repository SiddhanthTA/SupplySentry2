# Stage B source assessment — FAA NOTAM Management Service (NMS) API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; API access must be requested and the authenticated API schema/quota tested.  
**Source role:** Official US aeronautical restrictions and hazard notices (NOTAMs).

## 1. What the source provides

The Federal Aviation Administration's **NOTAM Management Service (NMS)** is the modernised system replacing the legacy U.S. NOTAM System (USNS) and Federal NOTAM System (FNS).

NMS is intended to manage and distribute safety-critical aeronautical information. NOTAMs can describe temporary changes or hazards involving:
- airports and aerodromes;
- runways and taxiways;
- airspace and temporary restrictions;
- navigation facilities and procedures;
- obstacles and other hazards relevant to flight operations.

The NMS documentation describes digital NOTAM distribution to third-party software and pre-flight briefing providers. The interface can query/search, filter and sort NOTAMs, retrieve recently created or cancelled NOTAMs, and support geospatial queries.

**Critical distinction:** a NOTAM is an aeronautical notice. It is not itself a flight cancellation, airline delay record or cargo shipment status. It can help identify an operational restriction that may affect flights in a relevant area/time window.

## 2. Current status and official technical evidence

- FAA NMS information: https://www.faa.gov/about/initiatives/notam
- FAA NMS FAQs: https://www.faa.gov/about/initiatives/notam/faqs
- NMS portal: https://nms.aim.faa.gov/
- FAA NOTAM Modernization briefing, Aeronautical Charting Forum, 12 January 2026: https://www.faa.gov/air_traffic/flight_info/aeronav/acf/media/Presentations/5-notam-mod-brief.pdf
- API access request address on FAA's page: `7-AWA-NAIMES@faa.gov`
- Legacy FNS-NDS NOTAM web-service agreement portal: https://aa.data.faa.gov/data/service.jsf?uuid=56910255-54c7-49d9-8577-cf93291bf698

**Transition clarification:** an older FAA web-page passage still describes a planned late-Spring 2026 deployment. A later FAA briefing dated 12 January 2026 marks the NMS operational milestone **complete**, states that the NMS-API is available for user onboarding, and describes the new distribution interface. For current research, treat NMS as the new system and do not rely on the legacy FNS interface as the future integration target.

## 3. Access and authentication

The FAA's NMS FAQ says:
- internal FAA users sign in with MyAccess;
- external FAA users sign in using `login.gov`;
- user accounts are created by an organisation's Local Administrator;
- if an organisation has no Local Administrator, the user contacts the NOTAM Service Center to request an account;
- API access and documentation are requested from `7-AWA-NAIMES@faa.gov`.

The FAA briefing says to enrol in NMS-API from the NMS portal by selecting the NOTAM Management Service. This is an onboarding process, not an anonymous public API.

The public sources do not show a self-service API key flow or unauthenticated API access. Actual API credentials, supported authentication flow, organisation requirements and external-user eligibility require direct confirmation from the FAA.

## 4. Data formats and query capabilities

The FAA's January 2026 technical-modernisation briefing says NMS-API responses are available in:
- **AIXM 5.1** (Aeronautical Information Exchange Model);
- **GeoJSON**.

The same briefing lists:
- search/filter by time;
- location and accountability;
- radius and free text;
- retrieval of recently created or cancelled NOTAMs;
- delta queries for efficient incremental updates;
- geospatial filtering with latitude, longitude and radius;
- real-time and batch processing.

This is a useful feature set for a geographic event monitor. Delta queries could reduce repeated full downloads if exposed in the external API.

The public, unauthenticated sources do not expose the full current OpenAPI specification, base URL, resource paths, request parameters, pagination, field-level schema or exact delta-token semantics. Request the current API documentation from the FAA before writing a client. Do not reuse an old FNS API v1 URL or an old developer-portal API key example as if it were the current NMS-API.

## 5. Geographic coverage

NMS is the FAA's U.S. NOTAM management/distribution system. It covers the U.S. National Airspace System and the NOTAMs managed/distributed within the service.

It is not a global NOTAM database. The FAA FAQ notes that international users who currently receive NOTAMs via NADIN continue to access them through that route during the transition. The external NMS-API should therefore be treated as a US-specific source unless FAA confirms additional data coverage.

## 6. Update frequency and historical depth

The FAA briefing describes near-real-time NOTAM exchange and supports retrieving recently created or cancelled NOTAMs. It also states that the system supports both real-time and batch processing and provides delta queries.

The public sources do not specify:
- a numerical refresh interval or maximum data latency;
- how far back historical NOTAMs can be queried;
- retention period for cancelled/expired NOTAMs;
- whether deltas can be replayed from an arbitrary historical time;
- request limits for large time/radius queries.

Therefore, current-notice distribution is supported in principle, but exact freshness and historical retention must be confirmed from the current API documentation or an authenticated test.

## 7. Pricing, usage limits and service availability

The public FAA NMS materials reviewed do not publish an API price, free quota, requests-per-minute cap, daily quota or per-query charge.

Do not assume the API is free simply because it is an FAA service. Ask the FAA whether access is chargeable for an external academic project and whether there are technical limits, data-volume caps or approved use cases.

The January 2026 FAA briefing describes the cloud service's intended high-availability, disaster-recovery and multi-region failover architecture, but the public information reviewed does not establish a customer-facing numeric API SLA for this external user scenario.

## 8. Licence and data-use terms

The legacy FAA FNS-NDS service portal required registration before subscribing to the dataset and exposed current digital (AIXM) and non-digital NOTAM messages. Its general FAA Data Services terms say consumers must use the interface provided, follow the service-specific Service Description Document and comply with additional conditions.

These legacy terms should **not** be treated as the final licence for the new NMS-API without confirmation. The NMS API onboarding process and current API-specific agreement govern the new service.

The public NMS pages do not settle:
- academic project use;
- raw payload storage and retention;
- public dashboard display;
- redistribution to other users;
- publishing derived NOTAM summaries.

Obtain the current NMS-API Service Description Document and any subscriber agreement before persistent ingestion or public display.

## 9. Data quality and interpretation risks

Potential strengths:
- official national NOTAM source;
- structured digital AIXM 5.1 and GeoJSON formats;
- location/radius filtering;
- time and free-text searches;
- recent create/cancel retrieval;
- delta updates for incremental collection;
- near-real-time and batch support.

Risks:
- authenticated onboarding and organisation-based access;
- public API schema and endpoint paths not exposed;
- exact quota, price and historical retention unknown;
- U.S.-specific coverage;
- NOTAM text uses domain-specific abbreviations and Q-codes, requiring parsing/normalisation;
- NOTAMs can be cancelled, superseded or have estimated validity; the system must track lifecycle and avoid treating expired notices as active;
- NOTAM relevance to a particular flight depends on geography, altitude, time and operational context.

The FAA FAQ explicitly says NOTAM query results are not prioritised. SupplySentry2 would need its own relevance scoring and spatial/temporal correlation. It must not treat all notices returned for a region as equally important.

## 10. Complementarity within SupplySentry2

NMS could supply the aeronautical-restriction layer:
- AviationWeather.gov provides weather observations/forecasts/warnings.
- NMS provides NOTAMs for aerodrome, airspace and facility restrictions.
- FlightAware or another permitted flight-status source may show actual operational flight impact.
- Airport reference data links notices to aerodromes and geographic context.

This is a coherent combination: weather hazard + official aeronautical restriction + actual flight movement/status. Do not infer that a NOTAM automatically cancels or delays all flights in its region.

## 11. Practical testing status and next step

**Completed:** reviewed the FAA NMS programme page, FAQs, January 2026 modernization briefing (including its operational milestone and NMS-API details), and legacy FNS-NDS agreement portal as a transition comparison.

**Not completed:** no FAA account was created, no external-user onboarding was requested, no API access was requested by email, no credentials were issued, no API call was made and no response schema or latency was tested.

Next steps before a technical test:
1. request current NMS-API access and documentation from `7-AWA-NAIMES@faa.gov`;
2. ask whether an individual university student or academic project team can be onboarded, or whether an organisational Local Administrator is required;
3. request current authentication, base URL, endpoints, AIXM/GeoJSON schema, query/delta parameters, rate limits, costs and SLA;
4. request explicit terms for automated research collection, raw storage, public derived display and retention;
5. after approved access, make one small U.S. airport or radius query and validate notice IDs, geometry, Q-codes, effective/expiry times, create/cancel updates and delta behaviour.

Do not attempt to access private interfaces or old FNS service endpoints without an active agreement.

## 12. Provisional assessment

**Provisional fit: strong official U.S. aviation-restriction source, but access-gated and geographically limited.**

Strengths:
- official FAA distribution;
- AIXM 5.1 and GeoJSON;
- time/location/radius/free-text filters;
- recently created/cancelled notices;
- delta/incremental queries;
- near-real-time and batch options.

Limitations:
- not global and not an Indian NOTAM source;
- external account/API access must be requested;
- current API schema, authentication, pricing and rate limits not public;
- data rights and public display permissions need confirmation;
- no flight-level cancellation/actual cargo impact.

**Stage B disposition:** retain as a high-quality U.S.-specific NOTAM candidate, but do not treat it as satisfying global/Indian aeronautical-notice coverage. Compare it with AAI AIM India and commercial global providers; the final set may require one official regional feed plus a different global source if rights and budget permit.
