# Stage B — Completion Decision and Handoff to Stage C

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Status:** STAGE_B_DOCUMENTATION_COMPLETE — AWAITING_USER_REVIEW

## 1. What Stage B was intended to decide

Stage B narrows the 79 candidate entries from Stage A and B1 using:
- the controlling project scope: maritime, road and air;
- useful coverage in an Indian pilot region;
- what each provider really reports;
- documented access route, cost and usage limits;
- storage, display, attribution and redistribution conditions;
- overlap and complementarity between sources;
- a small, controlled Stage C experiment plan.

Rail is not a required transport mode under the controlling MASTER PROJECT INSTRUCTIONS dated 2026-12-23. Rail candidates remain optional/future research and are not included in required-mode scoring.

## 2. Completion summary

| Work item | Stage B result |
|---|---|
| Stage A source discovery | Completed: 79 candidate entries |
| Stage B1 quick screening | Completed: 79 entries screened; 20 KEEP, 26 CONDITIONAL, 19 DEFER, 3 NOT A SOURCE, 10 DUPLICATE, 1 REJECT |
| B2.1 geography/coverage review | Completed at documentation level for maritime, road, air and shared hazard/reference layers |
| B2.2 pilot comparison | Five Indian logistics regions compared; Chennai–Ennore–Kamarajar recommended as the working pilot boundary, subject to Stage C go/no-go |
| B2.3 detailed provider review | Completed for leading operational candidates and important India-specific supplementary candidates |
| Access/cost/usage-rights register | Added; explicit blockers and permission questions recorded |
| B2.4 preliminary shortlist | Reduced to a small set of complementary candidates, separated from reference layers and optional comparators |
| Stage C experiment plan | Defined as a bounded, read-only, no-paid-usage validation sequence |
| Source approval | None. No source has passed all required stages to APPROVED_FOR_INTEGRATION |

## 3. Pilot recommendation

**Recommended working pilot: Chennai–Ennore–Kamarajar Port logistics cluster.**

This is a provisional evaluation boundary, not a claim that Chennai has the best live API coverage in India.

Reasons:
1. It contains two distinct port facilities, Chennai Port and Kamarajar Port, whose identities can be checked separately rather than merged.
2. Kamarajar's published road-connectivity information gives specific port-access corridors and links to national highways, making it possible to define a bounded and repeatable road-traffic sample.
3. Chennai International Airport is a documented aviation station candidate (VOMM), and AviationWeather.gov documents worldwide METAR/TAF coverage.
4. IMD documents national marine-warning products, and its examples show ACWC Chennai issuing coastal bulletins. The available example is for the South Tamilnadu coast, **not proof of a current warning layer for north-Chennai ports**.
5. The region is sufficiently compact for a first multi-port/road/airport pilot and is easier to frame as a single corridor than the geographically wider Kolkata–Haldia system.

Why not simply choose Mumbai? Mumbai Port plus JNPA had the largest combined FY 2025-26 cargo total among the five candidates, but throughput is not a measure of API quality. The Mumbai/JNPA geography is broader and more complex for the first bounded test. Mumbai–JNPA remains the strongest alternative if Chennai data checks fail or the project later prioritises container-port scale.

Why not claim Chennai is already proven best? Documented provider coverage is largely national or global. No documentation-only source establishes that Chennai has better PortWatch rows, IMD warning coverage, traffic-incident density or aviation-weather availability than Mumbai, Visakhapatnam or Cochin. Stage C must validate the local sample. If Chennai lacks minimum usable evidence, revisit the pilot rather than defending it with cargo statistics.

## 4. Preliminary source shortlist

The shortlist is intentionally small. These are candidates to validate, **not approved production dependencies**.

| Role | Candidate | Why it remains | Required gate |
|---|---|---|---|
| Maritime activity | **IMF PortWatch** | Distinct daily port-activity indicator; potentially useful for comparing port activity over time. It is not a vessel manifest or shipment-delay record. | Row-level records for Chennai and Kamarajar; understand every measure; written confirmation for systematic automated use and downstream storage/display where needed. |
| India marine warnings | **IMD Port Warning / Coastal Bulletin / Sea Area Bulletin** | Official India-specific warning context that complements port activity indicators. | Establish current account/authentication path, port IDs and coastal layers, response validity/update fields and permitted automated use. |
| Road incidents/flow | **TomTom Orbis Traffic** | Documented India incident and flow coverage, with a published free monthly allowance for relevant detail/segment products. | Same-corridor Chennai sample, correct product version, quota units and data caching/display terms. No paid usage without separate permission. |
| Aviation weather | **AviationWeather.gov** | Worldwide METAR/TAF/SIGMET and airport/station references; a low-friction aviation-weather layer. | VOMM sample, timestamps and missing-data behaviour; explicitly retain that it does not provide flight delay/cancellation status. |
| Cross-mode hazards | **GDACS** | Free documented GeoJSON event API and a shared hazard layer that can be spatially compared with port, road and airport assets. | Inspect event IDs, geometry, update/episode semantics and local intersection; preserve its model/uncertainty disclaimer and source attribution. |
| Reference geography | **OSM/Geofabrik regional extract** | Road-network and asset-location geometry needed to connect source events to corridors. | Select one regional extract; follow ODbL attribution and share-alike obligations where applicable. |

### Conditional supplements and deliberate exclusions

- **INCOIS RSMC wave forecast:** strong candidate for an India-focused ocean-state forecast supplement, but confirm the actual downloadable product, freshness and Terms & Conditions before automation.
- **CWC Advisory Flood Forecast:** potentially valuable inland flood forecast for road exposure, but the public portal alone does not establish a stable machine-readable station-data API.
- **IMD NHAI highway warnings:** product names are listed, but endpoint/schema/access details are missing. Request official details; do not guess a route.
- **HERE Traffic v7:** keep as a comparator only if TomTom coverage is weak or an exact, affordable account entitlement is established. Do not integrate both by default.
- **Open-Meteo Marine:** use only as a comparison if the free non-commercial terms clearly fit the intended academic use and if it adds information beyond IMD/INCOIS.
- **AAI NOTAM/METEO access:** registration and approval are required. Academic eligibility and automated-use rights are unknown. If no permitted access path exists, record an aviation-operational-data gap and use clearly labelled synthetic scenarios for evaluation.
- **USGS Earthquake Feeds:** optional comparator only if it adds a distinct earthquake signal beyond GDACS.
- **Google News RSS / GDELT:** discovery only, never a verified incident feed; no full article-text ingestion until rights and relevance are reviewed.
- **MOSDAC GSMaP_ISRO:** deferred because the product is Beta, download requires SSO and the page says additions are intermittent.
- **NGA WPI, UN/LOCODE, OurAirports and statistical benchmarks:** do not ingest all of them. Add only specific reference or benchmark fields actually needed after the pilot identity model is defined.

## 5. Known coverage gaps that must remain visible

1. **Maritime:** PortWatch is an activity proxy and IMD is a warning layer. Neither alone proves that a specific vessel, shipment or port operation is delayed. Rights/access and local port rows remain unverified.
2. **Road:** TomTom/HERE country coverage does not prove complete local road coverage. Traffic incidents/flow are not automatically official authority closure notices.
3. **Air:** AviationWeather provides weather context, not flight status, cargo-flight delays, cancellations or airport closure confirmation. AAI operational NOTAM/METEO access remains restricted/uncertain.
4. **Flood exposure:** CWC has a valuable forecast product, but its programmatic accessibility and reuse conditions are not established.
5. **Ocean state:** INCOIS has a documented model and public-facing forecast/download pages, but the current downloadable dataset and reuse terms still require checking.
6. **News:** discovery results can be duplicated, mislocated or unverified. They must never independently establish a confirmed incident.
7. **Rail:** optional future scope, not a mandatory coverage gap in the controlling brief.

Do not turn missing live data into invented real-world incidents. Synthetic events must be marked SYNTHETIC in the database, UI, evaluations and paper.

## 6. Stage C plan prepared, not executed

Stage C is the next stage **only after the user reviews and approves this Stage B handoff**. Recommended sequence:

1. **Rights and access preflight:** verify the current account/permission route and usage conditions for IMD, PortWatch and TomTom before repeated collection. Do not create paid plans or request account approvals without the user's decision.
2. **Pilot reference check:** define exact port identities, VOMM airport and port-access roads using authoritative identifiers and one OSM/Geofabrik regional extract.
3. **Maritime checks:** query PortWatch references and a small date window for Chennai Port and Kamarajar separately; query current IMD marine products and record authentication/no-data states.
4. **Road check:** use one or two small read-only requests per TomTom product on the same documented port-access corridors. Compare HERE only if TomTom is not usable or the free/access conditions justify a comparison.
5. **Air check:** retrieve a small VOMM METAR/TAF/SIGMET sample. Do not label it as a flight-status feed. AAI NOTAM access remains a separate permission inquiry, not a script that guesses endpoints.
6. **Shared hazard check:** retrieve a small GDACS sample and inspect identifiers, geometry, alert level and timestamp. A global event sample is not proof of local exposure.
7. **Supplement decision:** investigate INCOIS and CWC only if their documented product adds a distinct signal and access/terms gates can be met. Open-Meteo is optional and subject to its non-commercial terms.
8. **Quality report:** compare freshness, local coverage, nulls, event relevance, duplicate behaviour, schema stability and safe request limits. Preserve sanitized raw examples and retrieval timestamps.

### Stage C pass rules

- HTTP 200 means only that the endpoint responded. Continue to parse and inspect data.
- HTTP 204 or an empty result may mean no data in the requested area/time, not a broken source.
- 401/403 means stop and follow the documented access route; do not bypass.
- 429 means stop and respect provider limits.
- One timeout or browser-access error is not enough to declare a provider unavailable.
- A source cannot be approved until data quality and usage conditions are separately reviewed.

## 7. Stage B completion boundary

Stage B is complete because documentary research, comparison, provisional recommendation, access/rights register and test design are documented.

The following are deliberately **not** claimed complete:
- endpoint access from the user's machine;
- actual pilot-region response records;
- payload parsing or data-quality validation;
- local coverage density or completeness;
- permission for every intended storage, display, derivative or redistribution use;
- integration approval.

Those are Stage C/D/E questions. No probe was run in this completion step. No endpoint test, account creation, paid subscription, credential request, code implementation or database change is part of Stage B.


## Research documents

- [Stage B2 overview](README.md)
- [India geographical coverage](india-geographical-coverage.md)
- [Five-region pilot comparison and working recommendation](pilot-region-comparison.md)
- [Detailed provider evaluation](detailed-source-evaluation.md)
- [Access, cost and usage-rights register](access-and-usage-rights-register.md)
- [Preliminary shortlist and controlled Stage C plan](source-shortlist-and-stage-c-test-plan.md)
- [India-specific hazard source addendum](india-hazard-source-addendum.md)

**Handoff state:** STAGE_B_DOCUMENTATION_COMPLETE — AWAITING_USER_REVIEW. Do not start Stage C until the user explicitly approves the handoff.
