# Mappls World Traffic — Stage C Feasibility Report

**Research date:** 2026-12-26  
**Branch:** `phase-2/source-feasibility`  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu, India  
**Evidence state:** **DOCUMENTATION_VERIFIED; OFFLINE_TESTS_USER_RUN_PASS_18_OF_18; LIVE_COVERAGE_REQUEST_HTTP_401; PORT FLOW/INCIDENT ENDPOINTS NOT CALLED**  
**Decision:** The offline test package passes, but the live screen is currently blocked by HTTP 401 at the first coverage request. Do not retry until the exposed credential has been revoked/rotated and the account's Mappls World product entitlement/key configuration has been checked. Do not approve integration on the basis of this screen.

---

## 1. Why this candidate is being tested

TomTom was deselected after repeatable authentication failures and the user's decision not to pursue the evaluation/commercial workflow. Reclaim.city returned bus-derived speeds in both pilot circles, but those are MTC bus observations rather than general-vehicle or freight-truck speeds, and the Chennai query hit its feature cap. Mappls World is therefore a bounded alternative to check for direct road-segment traffic data.

**Product identity matters:** this test targets the newer **Mappls World Platform** at `api.mappls.world`. It does not target the legacy Mappls/MapmyIndia India Maps APIs or the Traffic Vector Overlay in a mapping SDK. The older India `route_eta` capability is an ETA/routing product, not the structured per-segment flow feed documented here. Do not combine their credentials, product terms or data semantics.

## 2. Verified endpoints and response meaning

Official API host: `https://api.mappls.world`  
API base: `https://api.mappls.world/v1`

| Purpose | Method and endpoint | Query fields |
|---|---|---|
| Dataset availability | `GET /v1/coverage` | No query required |
| Traffic flow | `GET /v1/live/traffic/flow` | Required `bbox=minLng,minLat,maxLng,maxLat`; optional `at`; `limit=1..2000` |
| Traffic incidents | `GET /v1/live/incidents` | Required `bbox`; optional `limit=1..1000` |

Authentication is a project API key in the `X-Mappls-Key` header. The probe reads it only from the `MAPPLS_WORLD_API_KEY` environment variable. It never places the key in a URL, prints it, or writes it to disk. The documented flow endpoint belongs to the `live.flow` API group; incidents belong to `live.incidents`.

### Traffic flow status is the most important test

The official schema distinguishes the following states:

- `live`: measured traffic speeds, with road-segment Mappls IDs (`mid`) when the ingested feed names them. `estimated` must be `false`.
- `stale`: measured data exists but is older than the dataset freshness window. It is not current-live evidence.
- `estimated`: a coarse grid of typical-traffic model samples. `estimated=true`; these are **not measured road speeds**.
- `scheduled`: a separate scheduled/timetable-derived state in the shared status vocabulary. Do not treat it as measured road traffic.
- `unavailable`: no data/feed for the answer. It is not a zero-speed observation.

The documented default freshness window for `traffic.speeds` is 10 minutes. Each returned item may contain `mid`, WGS84 `location`, `speedKmh`, `freeFlowKmh`, `level`, `roadClass` and its own `updatedAt`. The envelope has `status`, `estimated`, `updatedAt`, `source` and `at`.

The current public documentation's illustrative coverage state lists `traffic.speeds` as `estimated`. The flow example is an estimated typical-traffic sample. This is not evidence that Chennai is estimated or unavailable; the bounded port-area calls must establish the state for each actual query area.

### Incident feed semantics

The incidents response uses the same provisioned-data status envelope and an `items` array. A `live` response with an empty array means an available feed reported no incidents in that queried box. `unavailable` means the provider has no ingested feed/data for that query; it must not be reported as "no incidents".

Incident records can include an ID, type, location, severity, start/end times, road name and update time. The probe reports only counts, field presence and coordinate validity. It does not print or retain incident IDs, descriptions or raw attributes.

Official references:
- [Traffic flow API reference](https://developers.mappls.world/reference/op/get-live-traffic-flow)
- [Traffic incidents API reference](https://developers.mappls.world/reference/op/get-live-incidents)
- [Provisioned data APIs and current status examples](https://developers.mappls.world/docs/reference/provisioned-apis)
- [Data availability](https://developers.mappls.world/reference/data-availability)

## 3. Authentication, usage and licensing gate

The current Mappls World free plan documents 50,000 requests per month per project and 60 requests per minute per key. Exceeding a limit returns HTTP 429; paid credits are a separate choice by the project owner. This probe uses five requests maximum, sequentially, with no retries or pagination.

The key terms require secret keys to remain server-side, prohibit sharing keys, and state that API answers may be retained only for the duration specified by the response's `Cache-Control` header. The current flow and incidents references explicitly state that those endpoints send **no Cache-Control header** and that the answer is therefore not cacheable. The terms also prohibit bulk extraction/redistribution and use of API data to build or improve another map, search or routing product.

**Consequences for SupplySentry2:**
- The probe does not write raw responses, feature IDs, coordinates, incident text, CSV files or derived records to disk. It inspects each response in memory and prints only a compact diagnostic summary.
- The probe is not authorization to use Mappls results as persistent evidence in the SupplySentry database or to drive the agents.
- Before integration, obtain written clarification that transient processing and the intended supply-chain risk analysis/dashboard use are allowed under the applicable Mappls World agreement. The answer must cover retention, derived outputs, display/attribution and any use outside a map/routing product.
- The Mappls mark/attribution requirements apply when API outputs are shown to users.

Official references:
- [Mappls World acceptable-use and key terms](https://developers.mappls.world/docs/acceptable-use)
- [Mappls World pricing](https://about.mappls.world/pricing/)

## 4. Bounded Stage C test design

Files:
- Probe: `experiments/source-probes/stage-c/probe_mappls_traffic.py`
- Offline suite: `experiments/source-probes/stage-c/test_mappls_traffic.py`

At most five sequential GETs:

1. `GET /v1/coverage` once, to inspect the `traffic.speeds` dataset state and available bounds.
2. `GET /v1/live/traffic/flow` for the Chennai Port reference envelope.
3. `GET /v1/live/incidents` for the same Chennai envelope.
4. `GET /v1/live/traffic/flow` for the Kamarajar Port reference envelope.
5. `GET /v1/live/incidents` for the same Kamarajar envelope.

Each envelope is a small WGS84 box around that port's separate project reference coordinate. It is a discovery sample only, not a verified port-gate boundary or freight route. The flow limit is 200 records per port to bound the response; no pagination is attempted. A result count at the cap is reported as potentially incomplete.

Request safeguards:
- 5 requests maximum, sequential, 0.25-second pause;
- 25-second timeout, 2 MiB response cap;
- no redirects, retries, pagination or database changes;
- stop on 401, 403 or 429;
- API key via environment variable only;
- no local response or output files.

The offline suite tests request count, zero-network plan mode, separate port envelopes, WGS84 validation, coverage response parsing, each traffic status, the explicit `estimated` flag, road IDs, speed/location fields, feature-cap warning, and the difference between an empty live incident feed and an unavailable feed.

## 5. Commands

From the repository root in Windows PowerShell:

```powershell
py -3.12 .\experiments\source-probes\stage-c\test_mappls_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_mappls_traffic.py --show-plan
```

The above commands make **zero network requests**.

Only after reviewing the current terms and confirming the specific transient test is allowed:

```powershell
$env:MAPPLS_WORLD_API_KEY = "YOUR_MAPPLS_WORLD_KEY"
py -3.12 .\experiments\source-probes\stage-c\probe_mappls_traffic.py --run-live --confirm-mappls-world-test-rights
Remove-Item Env:MAPPLS_WORLD_API_KEY
```

Do not paste the key into chat or commit it. If the terms do not permit this academic test, do not run live mode; report the rights gate instead.

## 6. Stage C decision criteria

| Result | Interpretation |
|---|---|
| `live`, `estimated=false`, valid locations/speeds and road IDs | Measured traffic candidate in the sampled bbox; still needs corridor and rights review |
| `stale` | Measured data exists, but currentness is inadequate for a live risk signal |
| `estimated` | Typical-traffic model only; not a measured congestion feed |
| `scheduled` | Scheduled data class; not live measured road traffic |
| `unavailable` / `no_data` | No feed/data for that query; not evidence of a zero-speed or no-incident event |
| 401 / 403 / 429 | Stop and document; do not retry or bypass |
| Chennai or Kamarajar has no live sample | Record the geographic gap for that port independently |

Even a measured-live result is not enough for production selection. We would still need to establish that returned segments connect to real port access roads, that the observations reflect freight-relevant traffic, and that the rights permit the project's intended analytical and display use. Do not infer truck speed from a generic segment speed without source definitions.

## 7. Evidence accounting

This report is based on official documentation and repository-level probe preparation on 2026-12-26. **No Mappls API key was used and no Mappls live API request was made by this research.** All location and request envelopes are project-defined test inputs, not provider coverage claims.


## 9. User-run result — 2026-12-26

The user ran the offline suite successfully: **18/18 passed**. The `--show-plan` output confirmed five maximum sequential requests and zero plan-mode network calls. The first live attempt without an environment key correctly returned `BLOCKED_MISSING_API_KEY` without a request. After an API key was supplied, the probe made exactly one request to `/v1/coverage`; the server returned **HTTP 401**, and the probe stopped with `BLOCKED_ACCESS_OR_RATE_LIMIT`. No flow or incident endpoint was called for either port. The authentication/entitlement cause is not established from the status code alone. Do not infer that Chennai/Kamarajar coverage is absent.

The user pasted the API key in the conversation output. Treat it as compromised: revoke or rotate it before any further use. Then check in the Mappls account that the replacement credential belongs to the Mappls World Platform project, is active, and is entitled to the documented provisioned-data endpoints. Do not repeat the live request until the account/key configuration is verified. Do not paste the replacement key into chat.

The user also reported a non-fatal Python `SyntaxWarning` caused by the Windows command path in the module docstring. The module docstring is now raw (`r"""..."""`) to prevent the invalid-escape warning. The 18/18 test result remains valid; rerun the offline suite after pulling the docstring-only correction if desired.

## 10. User-run live result — 2026-12-26 (replacement Mappls World key)

The user loaded the replacement secret key from the local `.env` file into the current PowerShell process without printing it. Python confirmed that `MAPPLS_WORLD_API_KEY` was present. The local `.gitignore` excludes `.env` and `.env.*` while allowing `.env.example`; keep the actual key local and never commit it.

The user-run offline suite passed **18/18**. The show-plan output confirmed five maximum sequential requests and zero plan-mode network requests. The live probe then completed exactly five sequential GET requests; all five returned HTTP 200 and the request cap was respected:

| Query | HTTP | Result |
|---|---:|---|
| `/v1/coverage` | 200 | `traffic.speeds` found; provider dataset status `estimated`; no `updatedAt` or bounds found by the parser |
| Chennai Port flow | 200 | `estimated`, `estimated=true`; 25 items, all with valid speed and coordinates inside the requested bbox; no road-segment IDs or item timestamps |
| Chennai Port incidents | 200 | `unavailable`; no incident feed for this query, not evidence of zero incidents |
| Kamarajar Port flow | 200 | `estimated`, `estimated=true`; 25 items, all with valid speed and coordinates inside the requested bbox; no road-segment IDs or item timestamps |
| Kamarajar Port incidents | 200 | `unavailable`; no incident feed for this query, not evidence of zero incidents |

All three traffic-flow quality checks are structurally valid for estimated samples, but neither port returned measured-live traffic. The 25 samples per port are not measured observations, and the absence of road-segment IDs and item timestamps further limits their use for operational monitoring. The incident endpoint returned no available feed for either query. The probe's overall result was `NO_MEASURED_TRAFFIC_IN_TESTED_PORT_AREAS`.

The coverage response reported `cache_control_present=true`, while both flow and both incident responses reported `cache_control_present=false`. Do not infer that flow or incident responses may be retained. The probe states that no raw responses or derived records were written to disk. This live technical success does **not** grant persistent storage, downstream analytical, dashboard-display or agent-use rights. Obtain written Mappls clarification before any integration or retention.

**Stage C assessment:** Mappls World is not a measured-live road-traffic source for either sampled pilot-port area in this run. Keep it as an estimated-traffic-only / conditional candidate at most; do not promote it as a live traffic feed. This one sample does not establish conditions at every road or time, but it is sufficient to reject the current claim that the tested endpoints supplied measured-live port-area traffic. Do not repeat the same five-request test merely to seek a different status.

The user's local `--show-plan` and live output displayed a non-fatal invalid-escape `SyntaxWarning` at the module docstring. The current branch version of the probe uses a raw module docstring, so the local checkout appears not to include that correction. Pull the latest research branch before further offline work; no additional live request is needed.
