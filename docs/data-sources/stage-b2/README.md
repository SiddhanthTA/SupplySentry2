# Stage B2 — Geographical Fit, Detailed Source Review and Stage B Handoff

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Status:** `STAGE_B_DOCUMENTATION_COMPLETE — AWAITING_USER_REVIEW`

## Purpose and scope

Stage B2 narrows the Stage A/B1 source universe using the controlling **MASTER PROJECT INSTRUCTIONS dated 2026-12-23**. The required transport modes are:

1. Maritime
2. Road
3. Air

Rail remains optional/future research. It is not scored as a mandatory mode under the controlling brief.

This workspace records documentation-level evidence and decisions. It does not claim that local endpoints have been tested, responses parsed, data quality validated or providers approved for integration.

## Stage B2 outputs

| Sub-stage | Result | Output |
|---|---|---|
| B2.1 — Geographic coverage | Documentation screen completed; source and local-coverage limitations recorded | [India geographical coverage](india-geographical-coverage.md) |
| B2.2 — Pilot comparison | Five regions compared; **Chennai–Ennore–Kamarajar recommended as the working pilot**, Mumbai–JNPA retained as fallback; local source quality still untested | [Pilot-region comparison](pilot-region-comparison.md) |
| B2.3 — Detailed source review | Core provider products, documented access, limits, cost and known terms/rights blockers reviewed | [Detailed source evaluation](detailed-source-evaluation.md) and [access/usage-rights register](access-and-usage-rights-register.md) |
| B2.4 — Shortlist and experiment design | Small complementary candidate set and bounded Stage C plan prepared; no source approved | [Shortlist and Stage C plan](source-shortlist-and-stage-c-test-plan.md) |
| Completion handoff | Decisions, gaps and stage boundary recorded | [Stage B completion decision](stage-b-completion-decision.md) |

The post-B1 [India hazard source addendum](india-hazard-source-addendum.md) records CWC, INCOIS and MOSDAC as supplementary candidates. They do not alter the original 79-entry B1 totals.

## Main Stage B decisions

- **Working pilot:** Chennai–Ennore–Kamarajar logistics cluster.
- **Fallback:** Mumbai–JNPA / Navi Mumbai if Chennai's local records or access are inadequate.
- **Preliminary operational candidates:** IMF PortWatch, IMD marine warnings, TomTom Orbis Traffic, AviationWeather.gov and GDACS.
- **Reference layer:** one OSM/Geofabrik regional extract, subject to ODbL handling.
- **Conditional supplements:** INCOIS wave forecast and CWC flood forecasts, only if a real machine-readable product, useful freshness and permitted use are established.
- **Comparators, not default additions:** HERE Traffic, Open-Meteo Marine and USGS earthquake feeds.
- **Discovery only:** Google News RSS / GDELT; they do not independently verify incidents.
- **Unresolved aviation operations gap:** AviationWeather provides weather, not flight delay/cancellation or NOTAM confirmation. AAI's NOTAM/METEO access requires registration and administrator approval; student-project eligibility and automated-use rights are not established.

The small shortlist is not a set of approved production dependencies. IMF's general terms require written permission for systematic downloading unless a specific exception applies; PortWatch's precise status under the IMF statistical-data exception remains unclear. IMD access/reuse terms and TomTom account/data-use conditions also require confirmation. See the [rights register](access-and-usage-rights-register.md).

## Readiness lifecycle

`CANDIDATE_ONLY` → `DOCUMENTATION_VERIFIED` → `ENDPOINT_TESTED` → `RESPONSE_PARSED` → `DATA_QUALITY_CHECKED` → `USAGE_TERMS_REVIEWED` → `APPROVED_FOR_INTEGRATION`

Stage B completes documentation review only. **No candidate has reached `APPROVED_FOR_INTEGRATION`.**

## What happens next

1. User reviews the Stage B decision and shortlist.
2. Stage C begins only after explicit user approval.
3. Stage C performs small, read-only endpoint checks for the recommended Chennai pilot, subject to permission and any required API key.
4. Stage D compares the actual responses, coverage, freshness, missing data, duplicates, cost and permitted use.
5. Stage E chooses the smallest source combination that passes those checks.

Do not run the older exploratory five-region probe automatically. The Stage C plan now prioritises the recommended pilot and uses other regions only if the Chennai results are inadequate or a comparator is justified. Any credentials stay out of chat and Git. No paid plan or access request may be started without separate user approval.

## Research files

- [B2.1 — India geographical coverage](india-geographical-coverage.md)
- [B2.2 — Pilot-region comparison and recommendation](pilot-region-comparison.md)
- [B2.3 — Detailed source evaluation](detailed-source-evaluation.md)
- [B2.3 — Access, cost and usage-rights register](access-and-usage-rights-register.md)
- [B2.4 — Preliminary shortlist and Stage C test plan](source-shortlist-and-stage-c-test-plan.md)
- [B2 — Completion decision and Stage C handoff](stage-b-completion-decision.md)
- [India-specific hazard source addendum](india-hazard-source-addendum.md)
- [Existing five-region PowerShell probe](../../../experiments/source-probes/probe_pilot_region.ps1) — retained as a draft artifact; **not executed or approved to run as-is**.

## Boundary

This Stage B workspace does not implement connectors, agents, database changes or simulations. It does not execute endpoints, create accounts, request credentials or start paid usage. It does not convert synthetic scenarios into real incidents.
