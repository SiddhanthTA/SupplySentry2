# Stage B source assessment — OpenSky Network REST API and research data

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; no account, authenticated request, or sample response tested.  
**Source role:** Aviation surveillance — aircraft positions/state vectors and historical flight/trajectory records (not airline-confirmed flight status).

## 1. What OpenSky provides

OpenSky Network is a Swiss non-profit association operating a crowdsourced air-traffic surveillance network. The network collects ADS-B and Mode S transmissions through volunteer, industrial, academic and governmental sensors.

The REST API supports:
- current state vectors for all aircraft or an area/selected aircraft;
- flight records in a time interval;
- flight records for one aircraft;
- arrivals and departures at an airport;
- aircraft track/trajectory waypoints.

Useful state-vector fields include:
- ICAO 24-bit transponder address (`icao24`);
- callsign (may be null);
- origin country inferred from transponder address;
- position and last-contact timestamps;
- longitude/latitude;
- barometric/geometric altitude;
- on-ground flag;
- ground speed, true track/heading and vertical rate;
- sensor IDs;
- transponder squawk;
- position source and aircraft category.

Flight records and tracks can provide aircraft identity, departure/arrival airport and time, and movement trajectory, depending on endpoint.

**Critical distinction:** OpenSky exposes surveillance data observed by its receiver network. It is not an airline reservation/operations system and does not provide guaranteed official cancellation reasons, passenger/freight manifests, shipment identities or airline-confirmed delay explanations. A missing position is not proof that a flight was cancelled; it may be outside receiver coverage or not transmitting a usable message.

## 2. Official documentation and access points

- OpenSky REST API documentation: https://openskynetwork.github.io/opensky-api/rest.html
- OpenSky data hub: https://opensky-network.org/data
- OpenSky about/network overview: https://opensky-network.org/about
- Network coverage: https://opensky-network.org/about/coverage
- FAQ and OAuth2 setup: https://opensky-network.org/about/faq
- Current terms/data licence: https://opensky-network.org/about/terms-of-use
- Historical database / Trino: https://opensky-network.org/data/trino
- Scientific datasets: https://opensky-network.org/data/datasets

REST base URL:

`https://opensky-network.org/api`

The API is HTTPS REST and returns JSON. OpenSky also has a historical database accessed separately through Trino/MinIO; this should not be confused with the REST API's limited historical windows.

## 3. Authentication

Current API documentation says OpenSky exclusively supports OAuth2 client credentials for authenticated access; Basic username/password authentication is no longer accepted.

Workflow:
1. create/sign in to an OpenSky account;
2. create an API client to obtain `client_id` and `client_secret`;
3. exchange these using the OAuth2 client-credentials flow;
4. send the returned bearer token in the `Authorization` header.

Tokens expire after 30 minutes. The official docs include a Python `requests` TokenManager example that automatically refreshes the token.

Anonymous access to current state vectors is still supported, but it has a smaller credit allowance and does not allow a historical `time` query. For programmatic use, OpenSky recommends OAuth2 authentication.

## 4. Formats and request shape

- **Transport:** HTTPS REST.
- **Response format:** JSON.
- **Authentication:** OAuth2 bearer token for authenticated clients; anonymous access is permitted for the limited current-state route.
- **State endpoint:** `GET /states/all`.
- **Historical flight endpoint:** `GET /flights/all`.
- **By-aircraft endpoint:** `GET /flights/aircraft`.
- **Airport arrivals/departures:** `GET /flights/arrival`, `GET /flights/departure`.
- **Track endpoint:** `GET /tracks` / `GET /tracks/all` according to the selected aircraft/query scope.

The state response is a JSON object containing a response time and a two-dimensional `states` array. Each array item is positionally encoded (the field order is documented). A normalisation layer must map indexes to named fields carefully; do not treat it as a normal object-per-aircraft JSON payload.

Flight records are JSON arrays of objects. Track responses are JSON objects with a waypoint path represented as arrays to reduce bandwidth.

Query examples:
- state vector bounding box: latitude/longitude bounds;
- state vector by aircraft: `icao24`;
- historical flights: Unix epoch `begin` and `end`;
- airport arrivals/departures: airport ICAO identifier and Unix epoch interval.

## 5. Geographic coverage

OpenSky describes its network as a worldwide air-traffic surveillance network. Data are collected through a distributed network of ground receivers operated by volunteers and supporting organisations.

This is **not uniform guaranteed global coverage**. Receiver density and reception range vary by geography, terrain, antenna placement, aircraft altitude, oceanic coverage and local participation. Remote areas and ocean regions may have gaps. The official API page says its REST state vectors do not currently expose MLAT or ADS-C positions (these are available through specific Trino tables instead).

For India and the project's target corridors, a local sample should measure how many aircraft and position updates are actually visible. Do not assume a global network label proves comprehensive Indian airport or cargo-flight coverage.

## 6. Timeliness and history

### Current state vectors
- Anonymous users receive only the most recent state vectors; the `time` parameter is ignored.
- Anonymous resolution is 10 seconds.
- Authenticated users can retrieve state vectors up to one hour in the past.
- Authenticated state-vector resolution is 5 seconds.

The 5-second/10-second values are API sampling resolution, not proof that every aircraft transmits/appears every 5 or 10 seconds.

### Flights and tracks
- `/flights/all`: query interval cannot exceed two hours.
- `/flights/aircraft`: query interval cannot exceed two days; records are updated in a nightly batch, so only flights from the previous day or earlier are available.
- Airport arrivals are also described as updated in a nightly batch, with previous-day-or-earlier availability.
- Track API is marked experimental, its response ordering may change, and it cannot retrieve tracks more than 30 days old.
- Tracks are simplified trajectories; the documentation says a waypoint is generally included at least every 15 minutes in flight, plus selected turns/altitude/on-ground changes. It is not a full position-by-position history.

For historical data spanning more than one hour, the official API docs point users to the separate Trino/MinIO historical database. OpenSky says this database provides its wider archived dataset to university-affiliated researchers, governmental organisations and aviation authorities for aviation-related research/incident investigations; private/commercial entities must request a licence. Availability and permitted query volume must be confirmed with the provider.

## 7. Usage limits and API credits

OpenSky uses credits rather than a simple fixed request/minute cap. Credits are tracked in three independent daily/hourly buckets: state vectors, tracks and flights. Credits spent in one bucket do not affect the others.

Published current REST quotas **per endpoint bucket**:

| Tier | Credits | Refill |
|---|---:|---|
| Anonymous | 400 | Daily |
| Standard authenticated user | 4,000 | Daily |
| Active feeder (at least 30% monthly uptime) | 8,000 | Daily |
| Licensed user | 14,400 | Hourly |

Credit costs:
- `/states/all`: 1 credit for a box up to 25 square degrees or serial-only query; 2 for 25–100; 3 for 100–400; 4 for larger or global queries.
- `/flights/*` and `/tracks/*`: live or under 24 hours = 4 credits; 1–2 day partitions = 30; 3–10 = 60 × N; 11–15 = 120 × N; 16–20 = 240 × N; 21–25 = 480 × N; over 25 = 960 × N, where N is the documented day-partition count.

When credits are exhausted, the API returns HTTP 429 and a retry-after header. The response includes rate-limit remaining information.

OpenSky says active feeder tier is automatically based on a receiver online for at least 30% of the month. Do not install a receiver merely to increase the quota without evaluating cost, coverage and the project's real need.

## 8. Pricing

The REST API does not publish a per-request monetary price for the regular non-profit research/educational tier. Its usage is controlled by credits, not a paid request tariff.

However, **free access does not mean unrestricted operational use**:
- the public REST API is provided for non-profit research and education within its stated terms;
- an operational/automated use requires a prior written agreement under the current Terms of Use;
- commercial/for-profit use also requires written licence permission.

Historical Trino data access is separately governed and may require institutional research eligibility. Private/commercial entities must contact OpenSky for a licence.

## 9. Licensing and permitted use — critical project issue

The current General Terms of Use & Data License Agreement states:
- the REST API is for non-profit research and educational use only;
- any use of the REST API in an operational capacity (including integration into a live product, service or automated system) requires a prior written licence, even for a non-profit/governmental entity;
- commercial/for-profit use requires a written licence;
- users may not create multiple accounts to circumvent restrictions;
- collaborating researchers must request access separately and directly;
- the applicable restrictions and obligations must accompany subsequent uses/disclosures.

The FAQ's general answer that the API can be used for personal and non-profit applications must be read together with the more specific and current Terms of Use. The automated, recurring collector envisaged for SupplySentry2 could fall into the operational-use category. Therefore, do not build a continuously polling live integration on the assumption that student status alone is enough. Ask OpenSky for written permission covering the academic prototype and any automated collection.

OpenSky's historic database page is a separate access method and may have different research eligibility; it is not a shortcut around the REST licence.

## 10. Data quality and interpretation risks

Strengths:
- genuine aircraft surveillance positions and movement observations;
- real-time/current and some historical endpoints;
- position timestamps, lat/lon, altitude, speed and on-ground fields;
- aircraft identity via ICAO24 and callsign where present;
- official Python `requests` client pattern;
- precise credit-cost schedule.

Risks:
- volunteer sensor coverage is uneven;
- callsigns can be absent and may not identify a commercial flight unambiguously;
- state vector fields can be null;
- position data can go stale or disappear with no explicit cancellation meaning;
- no cargo/freight manifest or operational delay reason;
- no MLAT/ADS-C in REST state vectors;
- historical REST API windows are constrained;
- flight/track endpoints have batch/experimental behaviour and limited query intervals;
- current terms create an operational-use licensing blocker for an automated collection system.

## 11. Complementarity within SupplySentry2

OpenSky could contribute actual aircraft position and observed movement. It could complement:
- flight-status services such as FlightAware, which provide airline/flight identifiers, scheduled/estimated/actual times and delay/airport information;
- AviationWeather.gov, which explains relevant weather hazards;
- NOTAM feeds, which provide aviation restrictions;
- airport reference data, which maps airport identifiers and locations.

OpenSky and FlightAware may overlap on aircraft position/flight movement. If a single permitted flight-status provider already provides reliable positions, OpenSky may be redundant. Its unique advantage is a research-oriented receiver network and an academic historical-data path, but its licence and coverage need confirmation.

## 12. Practical testing status and next step

**Completed:** reviewed current REST API documentation, state-vector schema, endpoints, OAuth2 client setup, token expiry, time resolution, historical endpoints, API credits, network description, FAQ and current Terms of Use.

**Not completed:** no OpenSky account/API client was created; no credentials were requested; no authenticated or anonymous request was made; no Indian-airspace response sample or receiver coverage test was performed; no Trino research request was made.

Before any automated Stage C test:
1. determine whether a one-time academic test is allowed under the standard research terms;
2. ask OpenSky in writing whether periodic automated collection for a university prototype requires a licence;
3. if permitted, create one account/API client and store client ID/secret in local environment variables;
4. run one small India bounding-box query;
5. measure state count, null positions, timestamp age, callsign availability, source type and coverage;
6. compare state vectors with airport/flight identifiers from another source;
7. do not exceed per-bucket credits or create multiple accounts to bypass limits.

## 13. Provisional assessment

**Provisional fit: technically useful open aircraft surveillance/research source, but legally conditional for the intended automated system.**

Strengths:
- current and historical flight-position/record data;
- JSON REST interface;
- public/authenticated credit allowances;
- global receiver network and a university-research historical database;
- useful aircraft movement fields and well-documented limits.

Limitations:
- uneven receiver coverage;
- no confirmed cargo or airline delay/cancellation reason;
- state-vector history only one hour for authenticated REST users; track history 30 days; Trino is a separate research route;
- API response uses positional arrays for state vectors;
- credit quotas can be consumed quickly for larger boxes/history;
- current terms require written agreement for operational automated integration.

**Stage B disposition:** keep as a conditional aviation movement/research candidate, but do not select for continuous system ingestion until OpenSky provides written permission for the project's automated academic use. Compare against FlightAware; avoid integrating both unless each adds a demonstrable distinct capability.
