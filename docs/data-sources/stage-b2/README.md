# Stage B2 — Complete Candidate Reconciliation and Stage C Handoff

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Status:** `STAGE_B2_CANDIDATE_RECONCILIATION_COMPLETE — AWAITING_USER_REVIEW`

## Purpose

Stage B2 was intended to investigate the candidates that survived the Stage B1 quick screen. The previous B2 work compared five Indian pilot regions, reviewed leading providers and drafted a small source shortlist. It did not yet provide a clear individual outcome for every KEEP and CONDITIONAL entry. This update closes that gap.

The [B2 candidate reconciliation matrix](candidate-reconciliation-matrix.md) now accounts for all **46 qualifying B1 entries**: 20 KEEP and 26 CONDITIONAL. Every entry has an individual source report. A supplementary reassessment also covers user-proposed Google News RSS and updates UKMTO using historical endpoint tests and current official access information; these do not change the original 46-entry B1 count.

## Controlling project scope

The MASTER PROJECT INSTRUCTIONS dated 2026-12-23 require:
1. Maritime
2. Road
3. Air

Rail remains optional/future research. It is not scored as a mandatory mode unless the project brief is formally changed.

## What B2 now contains

| Workstream | Status | Document |
|---|---|---|
| B2.1 — India/global geographical coverage | Completed at documentation level | [India geographical coverage](india-geographical-coverage.md) |
| B2.2 — Pilot-region comparison | Completed; Chennai–Ennore–Kamarajar is the working pilot, Mumbai–JNPA fallback | [Pilot-region comparison](pilot-region-comparison.md) |
| B2.3 — Leading-provider access, product and usage review | Completed at documentation level; outstanding access/rights gates recorded | [Detailed source evaluation](detailed-source-evaluation.md), [access and usage-rights register](access-and-usage-rights-register.md) |
| B2.4 — All KEEP/CONDITIONAL candidate reconciliation | **Completed for all 46 B1 entries** | [Candidate reconciliation matrix](candidate-reconciliation-matrix.md) |
| Per-source reports | **46 original B1 reports plus one supplementary Google News RSS report; UKMTO report reassessed** | [Candidate report index](candidate-reports/README.md) |
| Stage C test design | Proposed portfolio and test conditions documented; **not executed** | [Candidate reconciliation matrix, Stage C portfolio](candidate-reconciliation-matrix.md#4-recommended-stage-c-test-portfolio), [earlier test-plan notes](source-shortlist-and-stage-c-test-plan.md) |
| Completion handoff | Ready for user review | [Stage B completion decision](stage-b-completion-decision.md) |

The post-B1 [India hazard source addendum](india-hazard-source-addendum.md) records additional CWC, INCOIS and MOSDAC candidates; these do not change the original B1 count of 79.

## Main outcome

The 46 candidates are not 46 interchangeable live APIs. They include operational feeds, warnings, observations, reference layers, benchmarks, policy datasets, routing components and marketplaces. The matrix now distinguishes those roles and avoids counting Geofabrik as a second underlying source next to OSM, or the IMD catalogue as a separate connector from the actual IMD marine products.

The proposed Stage C portfolio remains **13 validation items plus one conditional USGS earthquake comparator**. Two supplementary candidates are recorded separately: Google News RSS (strong technical results, but HOLD pending rights clarification) and UKMTO (valuable maritime-security context, but access-gated after a historical 403):
- seven core operational/context candidates: PortWatch, Open-Meteo Marine, IMD marine products, TomTom, AviationWeather.gov, GDACS and IPA daily vessel-position reports;
- four reference layers: OSM/Geofabrik, UN/LOCODE, NGA WPI and OurAirports;
- three benchmarks: Ministry of Ports cargo statistics, UN Comtrade and USGS Mineral Commodity Summaries;
- one conditional comparator: USGS Earthquake Feeds against GDACS.

This is a proposal for experiments, not a decision to build 14 connectors. Stage D must compare actual results and remove redundancy; Stage E chooses the smallest useful and permitted combination.

Other candidates remain alternatives, optional use-case-dependent sources, permission-gated sources or deferred entries. See the [complete candidate matrix](candidate-reconciliation-matrix.md) for the reason for every decision.

## Pilot-region recommendation

**Working pilot: Chennai–Ennore–Kamarajar.**  
**Fallback: Mumbai–JNPA / Navi Mumbai.**

This remains a documentation-based working choice, not a validated winner for API quality. IPA's recent report and Ministry port statistics provide useful evidence that Chennai and Kamarajar can be treated separately, but Stage C must still validate actual data availability, freshness, access and permitted use.

## Important limitations

- No candidate has passed endpoint testing, response parsing, full data-quality evaluation, usage-rights review and integration approval merely by receiving a B2 report.
- No live provider endpoint was called as part of this 46-source reconciliation.
- A public webpage or PDF is not automatically an API.
- A forecast is not an observation; a warning is not a confirmed closure; a hazard alert is not confirmed local damage; aggregate data are not shipment-level data.
- Rights differ for viewing, automated download, persistent storage, derivative analysis, dashboard display and redistribution.
- No paid plan, API account, credentials or access request was created.

## Readiness lifecycle

`CANDIDATE_ONLY` → `DOCUMENTATION_VERIFIED` → `ENDPOINT_TESTED` → `RESPONSE_PARSED` → `DATA_QUALITY_CHECKED` → `USAGE_TERMS_REVIEWED` → `APPROVED_FOR_INTEGRATION`

The reports establish documentation-level understanding only. No source is `APPROVED_FOR_INTEGRATION`.

## What happens next

1. User reviews the 46-report index and [candidate reconciliation matrix](candidate-reconciliation-matrix.md).
2. User reviews the proposed Stage C portfolio and decides whether to approve it.
3. Only after explicit approval, Stage C begins with an access/rights preflight and bounded read-only tests.
4. Stage D compares actual response quality, local coverage, freshness, missingness, duplicates, costs and usage rights.
5. Stage E selects the smallest complementary source set that satisfies the project brief.

Do not run the earlier five-region PowerShell probe automatically. It remains a draft artifact, not an approved command sequence. Any eventual commands must be provided for Windows PowerShell and run only after the user approves Stage C. Credentials must remain on the user's machine and out of chat/Git.

## Research files

- [All 46 individual candidate reports](candidate-reports/README.md)
- [Candidate-by-candidate reconciliation matrix](candidate-reconciliation-matrix.md)
- [India geographical coverage](india-geographical-coverage.md)
- [Pilot-region comparison](pilot-region-comparison.md)
- [Detailed source evaluation](detailed-source-evaluation.md)
- [Access, cost and usage-rights register](access-and-usage-rights-register.md)
- [Earlier B2.4 shortlist and experiment notes](source-shortlist-and-stage-c-test-plan.md)
- [Stage B completion decision and Stage C handoff](stage-b-completion-decision.md)
- [India-specific hazard source addendum](india-hazard-source-addendum.md)

## Boundary

This Stage B work does not implement source connectors, agents, database changes, LLM workflows or simulations. No endpoint calls, accounts, keys, paid usage or Stage C probes were initiated. Stage C remains **on hold until the user explicitly approves after reviewing the B2 reconciliation**.
