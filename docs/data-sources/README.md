# SupplySentry2 — Phase 2: Data Source Research

**Research date:** 2026-12-23  
**Working branch:** `phase-2/source-feasibility`  
**Base branch:** `main`  
**Phase boundary:** research, endpoint feasibility, data-quality evaluation and recommendations only.

## Purpose

This work identifies data sources that can provide useful, reliable and legally usable information for supply-chain disruption monitoring across maritime, road and air transport.

A source is not integration-ready merely because its website exists or an endpoint returns HTTP 200. The response must be parsed, its actual fields and geographic/temporal meaning checked, data quality assessed, and usage terms reviewed.

## Working rules

- Distinguish event reports, environmental observations, forecasts, operational restrictions, transport-network reference data, transport-activity indicators, news, historical benchmarks and synthetic scenario data.
- Never infer a confirmed road, port, airport, route or shipment closure from weather or a news headline alone.
- Preserve source provenance and original source semantics. Missing values remain unknown; do not fabricate coordinates, dates or severity.
- Do not collect, commit or request credentials in chat. Do not start paid subscriptions or billable usage.
- Use official documentation first. Record endpoint results with actual UTC test timestamps.
- A local PowerShell test is pending until the user runs it and shares its sanitized output.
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

## Experiments

Read-only probes live under [`experiments/source-probes/`](../../experiments/source-probes/README.md). They are deliberately small and should not be run repeatedly to stress rate limits.

## Initial repository checks

- Repository: [SiddhanthTA/SupplySentry2](https://github.com/SiddhanthTA/SupplySentry2)
- Default branch: `main`
- Phase 2 branch was created from `main` on 2026-12-23.
- The latest inspected `main` commit was `03b8ff50b94e3acca0397ce38b60d16d70a41d07`.
- GitHub Actions run [51324149362](https://github.com/SiddhanthTA/SupplySentry2/actions/runs/51324149362) completed with conclusion `success` for the inspected base `main` commit `03b8ff50b94e3acca0397ce38b60d16d70a41d07`, before Phase 2 commits were added. The workflow runs Ruff, backend pytest and the frontend Vite production build. This is not a CI result for the new Phase 2 branch commits.
- This CI run does **not** prove the local Docker/PostgreSQL/PostGIS service is running. The local `/api/v1/health/db` check still needs confirmation.
- Repository configuration and individual files were inspected. The GitHub connector did not provide a complete recursive file listing in this research session, so this is not claimed as a complete tree audit.

## Endpoint testing environment note

The hosted research runtime could not resolve most external source API hosts during direct HTTP probes. That is a network-access limitation of this environment, not evidence that the providers are down. USGS was separately retrieved and parsed through hosted web retrieval. All 14 local PowerShell probes remain unrun by the user and are pending local confirmation.

## Research change log

- **2026-12-23:** Created the Phase 2 branch and this research index. Inspected repository metadata, README, Compose configuration, backend health route/tests, dependency files, frontend package metadata and CI workflow. Started official-source review.
- **2026-12-23:** Successfully retrieved and parsed the USGS past-day GeoJSON endpoint via the hosted web retrieval path: feed metadata reported HTTP status 200, 225 features, and generated timestamp `2026-12-23T12:14:59Z`. Other direct endpoint retrievals remain pending local PowerShell tests.

- **2026-12-23:** Expanded the source review to include Copernicus EMS, GloFAS and Global Flood Monitoring, NOAA Marine Cadastre AIS, IMD Coastal Bulletin/Port Signal, India AAI aeronautical access, FAA SWIM, FlightAware and Cirium. Added dataset, quality, normalization, licensing and integration-planning documents; added a 14-request read-only PowerShell probe.
