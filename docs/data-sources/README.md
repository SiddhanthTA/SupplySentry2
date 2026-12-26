# SupplySentry2 — Phase 2: Data Source Research

**Research date:** 2026-12-23  
**Latest research update:** 2026-12-26  
**Working branch:** `phase-2/source-feasibility`  
**Base branch:** `main`  
**Phase boundary:** research, endpoint feasibility, data-quality evaluation and recommendations only.


## Current research status — 2026-12-26

**Stage C bounded evidence collection has produced a per-source progress matrix and 19 source-specific reports. Stage C has not yet been formally closed; rights/access and documentation-reconciliation items remain open. Stage D1 evidence consolidation is complete as a working register; D2 has not started. No source is approved for production integration.** The working pilot is Chennai–Ennore–Kamarajar, with Mumbai–JNPA / Navi Mumbai as fallback. Stage B2's earlier pre-approval language remains a historical record and is superseded by the explicit Stage C approval recorded in the Stage C workspace.

- [Stage C workspace](stage-c/README.md)
- [Stage C experiment plan](stage-c/stage-c-experiment-plan.md)
- [Stage C progress matrix](stage-c/stage-c-progress-matrix.md)
- [Stage D workspace](stage-d/README.md)
- [Stage D1 evidence consolidation](stage-d/d1-evidence-consolidation.md)

Phase 2 remains research and feasibility work. Production connectors, database schema changes, agents and frontend implementation are outside this phase.

## Purpose

This work identifies data sources that can provide useful, reliable and legally usable information for potential supply-chain disruption monitoring. The controlling MASTER PROJECT INSTRUCTIONS dated 2026-12-23 require maritime, road and air transport. Rail candidates remain in the discovery inventory as optional/future research and are not a required transport mode under that brief.

A source is not integration-ready merely because its website exists or an endpoint returns HTTP 200. The response must be parsed, its actual fields and geographic/temporal meaning checked, data quality assessed, and usage terms reviewed.

## Working rules

- Distinguish event reports, environmental observations, forecasts, operational restrictions, transport-network reference data, transport-activity indicators, news, historical benchmarks and synthetic scenario data.
- Never infer a confirmed road, port, airport, route or shipment closure from weather or a news headline alone.
- Preserve source provenance and original source semantics. Missing values remain unknown; do not fabricate coordinates, dates or severity.
- Do not collect, commit or request credentials in chat. Do not start paid subscriptions or billable usage.
- Use official documentation first. Record endpoint results with actual UTC test timestamps.
- Stage C endpoint probes are now authorised by the user's 2026-12-24 continuation approval; run only the documented bounded tests, with paste-ready Windows PowerShell instructions.
- Keep production connectors, agents, final database tables, LLM workflows and simulations out of Phase 2.

## Readiness lifecycle

1. `CANDIDATE_ONLY`
2. `DOCUMENTATION_VERIFIED`
3. `ENDPOINT_TESTED`
4. `RESPONSE_PARSED`
5. `DATA_QUALITY_CHECKED`
6. `USAGE_TERMS_REVIEWED`
7. `APPROVED_FOR_INTEGRATION`

Passing one stage does not imply passing the next.

## Documents

| Document | Purpose |
|---|---|
| [Source catalog](source-catalog.md) | Providers, capabilities, official endpoints, formats and limitations |
| [Source feasibility matrix](source-feasibility-matrix.md) | Provisional evidence-based comparison and readiness |
| [API testing report](api-testing-report.md) | Actual endpoint tests, response structure and pending local probes |
| [Dataset catalog](dataset-catalog.md) | Historical and evaluation datasets |
| [Data quality assessment](data-quality-assessment.md) | Completeness, timeliness, location precision, duplicates and uncertainty |
| [Data normalisation proposal](data-normalisation-proposal.md) | Draft common observation structure, with native payload preservation |
| [Licensing and cost review](licensing-and-cost-review.md) | Authentication, usage quotas, pricing and redistribution conditions |
| [Integration recommendations](integration-recommendations.md) | Phase 3 shortlist and implementation order |
| [Research update — 2026-12-24](research-update-2026-12-24.md) | Dated endpoint evidence, additional official-source findings and revised provisional shortlist |
| [Stage A source discovery inventory](source-discovery-inventory.md) | Broad source universe across maritime, road, rail, air, weather, hazards, geopolitics, trade, news and reference datasets |
| [Stage B1 consolidated screening matrix](source-screening-stage-b1.md) | Candidate-by-candidate B1 disposition for all 79 Stage A inventory entries; separates KEEP, CONDITIONAL, DEFER, NOT A SOURCE, DUPLICATE and REJECT decisions |
| [Stage B1 supplemental screens](stage-b1/README.md) | Quick assessments for previously uncovered road, rail, maritime, weather, benchmark and reference candidates |
| [Stage C practical feasibility workspace](stage-c/README.md) | Current approved bounded experiment plan, progress matrix and individual Stage C reports |
| [Stage B2 research workspace](stage-b2/README.md) | Candidate-by-candidate B2 research and review handoff for all 46 KEEP/CONDITIONAL entries |
| [B2 access and usage-rights register](stage-b2/access-and-usage-rights-register.md) | Provider-specific access, quotas, cost, attribution, storage/display and outstanding permission gates |
| [B2 completion decision](stage-b2/stage-b-completion-decision.md) | Reconciled Stage B handoff for all 46 qualifying B1 candidates and explicit Stage C approval boundary |
| [B2 candidate reconciliation matrix](stage-b2/candidate-reconciliation-matrix.md) | Final documentation-level disposition for all 46 KEEP/CONDITIONAL entries; proposes core, reference, benchmark and conditional Stage C test roles |
| [B2 individual candidate reports](stage-b2/candidate-reports/README.md) | Index of 46 source-by-source B2 reports saved individually |
| [B2.1 India geographical coverage](stage-b2/india-geographical-coverage.md) | Documentation-level map of India/global coverage and local gaps for key source families |
| [B2.2 pilot-region comparison](stage-b2/pilot-region-comparison.md) | Five-region comparison; Chennai–Ennore–Kamarajar recommended as working Stage C pilot, Mumbai–JNPA as fallback |
| [B2.3 detailed source evaluation](stage-b2/detailed-source-evaluation.md) | Product, endpoint, access, cost, terms and complementarity review of core candidates |
| [B2.4 shortlist and Stage C plan](stage-b2/source-shortlist-and-stage-c-test-plan.md) | Provisional source roles, local tests, pass/fail handling and evidence required before Stage D |
| [India hazard source addendum](stage-b2/india-hazard-source-addendum.md) | Post-B1 screening of CWC flood forecasts, INCOIS wave/ocean forecasts and MOSDAC rainfall data |
| [Exploratory five-region probe draft](../../experiments/source-probes/probe_pilot_region.ps1) | Existing read-only draft covering five regions and multiple sources; it has not been run in this Stage B completion and is not approved to run as-is. See the reduced pilot-only Stage C plan first. |

## Stage B1 screening result

The Stage A inventory contains 79 candidate entries, not 79 unique APIs. A consolidated B1 screen records each entry's disposition and links it to an existing detailed report or a supplemental quick-screen report. B1 completion means the candidate universe has been triaged; it does not mean any source has passed endpoint, full data-quality or licence approval.

## Stage B2 status

Stage B2 documentation research has now been reconciled for **all 46 B1 KEEP/CONDITIONAL entries** (20 KEEP and 26 CONDITIONAL). Each has an individual report and an explicit outcome in the [candidate reconciliation matrix](stage-b2/candidate-reconciliation-matrix.md). The candidate universe includes operational feeds, observations, warning services, reference layers, benchmarks, routing components, policy/compliance datasets and marketplaces; these are not 46 interchangeable APIs.

The current Stage C portfolio contains **14 validation items plus one conditional USGS earthquake comparator**: seven operational/context candidates (PortWatch, Open-Meteo Marine, IMD marine products, TomTom, AviationWeather.gov, GDACS and IPA vessel-position reports), four reference layers (OSM/Geofabrik, UN/LOCODE, NGA WPI and OurAirports), and three benchmarks (Ministry of Ports cargo statistics, UN Comtrade and USGS Mineral Commodity Summaries). Open-Meteo Marine was promoted to core Stage C after the user's historical 2,112-measurement experiments were reviewed. This is a validation portfolio, not 14 integration commitments.

Chennai–Ennore–Kamarajar remains the working pilot, with Mumbai–JNPA / Navi Mumbai as fallback. The Stage B2 completion decision records the historical handoff before the user's explicit Stage C approval. As of 2026-12-24, **Stage C is approved and in progress**; the first controlled Open-Meteo Marine experiment is prepared but has not yet been run locally. No source is approved for production integration. See the [Stage B2 workspace](stage-b2/README.md), [46 individual reports](stage-b2/candidate-reports/README.md), [candidate reconciliation matrix](stage-b2/candidate-reconciliation-matrix.md), [Stage C workspace](stage-c/README.md) and [updated completion decision](stage-b2/stage-b-completion-decision.md).
## Experiments

Read-only probes live under [`experiments/source-probes/`](../../experiments/source-probes/README.md). They are deliberately small and should not be run repeatedly to stress rate limits.

## Initial repository checks

- Repository: [SiddhanthTA/SupplySentry2](https://github.com/SiddhanthTA/SupplySentry2)
- Default branch: `main`
- The branch `phase-2/source-feasibility` already existed. The latest comparison against `main` confirms that it is ahead and not behind; the tree comparison lists the Phase 2 documentation and read-only probe as additions. All Phase 2 research updates were committed to this branch; `main` was not modified.
- The inspected `main` commit was `03b8ff50b94e3acca0397ce38b60d16d70a41d07`.
- GitHub Actions run [51324149362](https://github.com/SiddhanthTA/SupplySentry2/actions/runs/51324149362) completed with conclusion `success` for the inspected base `main` commit, before Phase 2 commits were added. The workflow runs Ruff, backend pytest and the frontend Vite production build. This is not a CI result for later Phase 2 branch commits.
- This CI run does **not** prove the local Docker/PostgreSQL/PostGIS service is running. The local `/api/v1/health/db` check still needs confirmation.
- Repository configuration and individual files were inspected. The GitHub connector did not provide a complete recursive file listing in this research session, so this is not claimed as a complete tree audit.

## Endpoint testing environment note

The hosted research runtime could not retrieve most external source data endpoints directly. That is a network-access limitation of this environment, not evidence that the providers are down. The USGS past-day GeoJSON feed was separately retrieved and parsed through hosted web retrieval on 2026-12-24; its feed metadata reported 241 features and a generation time of `2026-12-24T03:36:18Z`. PortWatch layer metadata were retrieved; the daily table reports a 2026-12-22 data-edit timestamp, but the actual candidate-port data-row query remains pending. The existing exploratory five-region PowerShell probe is not approved to run as-is. The reduced Stage C plan awaits user review and explicit approval.

## Research change log

- **2026-12-23:** Created the Phase 2 branch and this research index. Inspected repository metadata, README, Compose configuration, backend health route/tests, dependency files, frontend package metadata and CI workflow. Started official-source review.
- **2026-12-23:** Retrieved and parsed the USGS past-day GeoJSON endpoint via hosted web retrieval: feed metadata reported status 200, 225 features, and generated timestamp `2026-12-23T12:14:59Z`. Other data endpoint tests remained pending local PowerShell tests.
- **2026-12-23:** Expanded the source review to include Copernicus EMS, GloFAS/GFM, NOAA Marine Cadastre AIS, IMD Coastal Bulletin/Port Signal, India AAI aeronautical access, FAA SWIM, FlightAware and Cirium. Added dataset, quality, normalisation, licensing and integration-planning documents; added a 14-request read-only PowerShell probe.
- **2026-12-24:** Compared the existing Phase 2 branch against `main`; inspected the existing source-research documents and probe. Added a dated evidence update covering the latest USGS response, PortWatch metadata, GDACS, IMD, OSM, TomTom Orbis v2, HERE, AviationWeather, BTS, Eurostat, Copernicus and CPPI. No integration approval was granted.
- **2026-12-24:** Completed a candidate-level Stage B1 screen of all 79 Stage A inventory entries. Reused the 52 existing Stage B reports, added four supplemental candidate-screen reports and the consolidated disposition matrix. Main remains untouched; no source was marked APPROVED_FOR_INTEGRATION.
- **2026-12-24:** Started Stage B2. Completed a documentation-based India coverage matrix and compared five candidate regions: Chennai–Ennore–Kamarajar, Mumbai–JNPA, Visakhapatnam, Kolkata–Haldia and Cochin–Kochi. Updated the comparison with FY 2025-26 official throughput data and left the pilot unselected pending comparative source samples. Completed the B2.3 documentation review and B2.4 provisional shortlist/test plan; added a focused five-region PowerShell probe. Added a separate post-B1 Indian hazard addendum for CWC, INCOIS and MOSDAC; original B1 counts remain unchanged. No source or pilot region has final approval.
- **2026-12-24:** Completed Stage B2 documentation research: updated provider access/terms findings, documented Chennai–Ennore–Kamarajar as the working Stage C pilot with Mumbai–JNPA fallback, reduced the preliminary set to five distinct operational/context candidates plus one reference layer, and prepared a bounded pilot-only test sequence. Added access/usage-rights register and Stage B completion handoff. No Stage C endpoint requests, account creation, credential requests or paid usage were performed. Awaiting user review before Stage C.
- **2026-12-24:** Stage C approval received in the user's continuation handoff. Created the Stage C experiment plan and tracker, added the bounded Open-Meteo Marine Batch 1A probe, and documented the first local test as pending. The current official Marine API page has inconsistent forecast-horizon text (overview says 16 days; parameter definition says 0–8), so the first test uses three days and leaves the effective maximum unresolved.
