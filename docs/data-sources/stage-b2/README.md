# Stage B2 — Geographical Fit and Detailed Source Investigation

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Status:** B2.1 documentation coverage screen completed; B2.2 compared five Indian logistics regions but selected no final pilot; B2.3 documentation review completed for core candidates; B2.4 provisional shortlist and five-region Stage C test plan documented. Local endpoint samples, final data-quality checks and usage-rights confirmation remain pending. A separate post-B1 addendum records CWC, INCOIS and MOSDAC as new supplementary candidates without changing B1's 79-entry totals.

## Purpose

Stage B2 narrows the large Stage A/B1 source universe using the project's actual geographical and operational needs. It must not become another broad catalogue exercise.

The controlling project brief is the **MASTER PROJECT INSTRUCTIONS dated 2026-12-23**. It requires three transport modes:

1. Maritime
2. Road
3. Air

Railway candidates remain in the Stage A/B1 inventory as optional or future research. They are not counted as a required transport mode under the current controlling brief. The older repository specification and earlier index wording that describe a different scope must not silently override the 2026-12-23 instructions.

## B2 sequence

| Sub-stage | Purpose | Status | Output |
|---|---|---|---|
| B2.1 | Map source coverage, geography and limitations for the important retained candidates | **Completed (documentation screen)** | [India geographical coverage](india-geographical-coverage.md) |
| B2.2 | Compare possible Indian pilot regions and select one based on evidence | **Compared; pilot not selected** | [Pilot-region comparison](pilot-region-comparison.md) |
| B2.3 | Investigate exact products, endpoints, fields, update behaviour, access, cost and terms for the relevant candidates | **Documentation review completed; local evidence pending** | [Detailed source evaluation](detailed-source-evaluation.md) |
| B2.4 | Reduce candidates into an operational shortlist, references/context list and a Stage C test plan | **Provisional shortlist and test plan documented** | [Shortlist and Stage C test plan](source-shortlist-and-stage-c-test-plan.md) |

## Decisions already made

- The pilot region is a test and evaluation boundary, not a permanent product restriction.
- A source does not need to cover every mode. The combined set must provide useful coverage.
- National and global sources may be valuable even when they do not publish city-specific data.
- A hazard warning, weather forecast, traffic measurement, news article, port-activity estimate and confirmed operational closure are different kinds of evidence.
- No source is approved for integration solely because documentation exists or an HTTP request succeeds.
- Keep the final combination small and complementary.
- Do not start paid plans or request/commit credentials.
- Local probes are read-only and should be run once, conservatively, when their value is clear.

## Readiness lifecycle

`CANDIDATE_ONLY` → `DOCUMENTATION_VERIFIED` → `ENDPOINT_TESTED` → `RESPONSE_PARSED` → `DATA_QUALITY_CHECKED` → `USAGE_TERMS_REVIEWED` → `APPROVED_FOR_INTEGRATION`

Each transition requires evidence. A failed or inaccessible hosted request is not proof that the provider is down. A public endpoint is not automatically permission for automated storage or redistribution.

## Current pilot status

**No pilot region has been selected yet.** Five candidates are being compared: Chennai–Ennore–Kamarajar, Mumbai–JNPA / Navi Mumbai, Visakhapatnam, Kolkata–Haldia and Cochin–Kochi. The updated comparison uses FY 2025-26 port cargo figures where available, but throughput is not a source-readiness score. The focused probe checks port records, IMD marine/district/basin warnings, CWC portal freshness, INCOIS catalog availability, marine forecast samples, global hazard-feed structure, airport weather and local news discovery across the five regions. CWC and INCOIS are post-B1 conditional candidates; their presence in the probe does not mean they are approved.

## Next work

1. Run the focused, read-only five-region probe once and review PortWatch, IMD marine/district/basin forecasts, CWC portal metadata, INCOIS ERDDAP catalog, Open-Meteo Marine, GDACS, AviationWeather and Google News RSS results.
2. Resolve the aviation operational-data gap: AAI's registered Central Aeronautical Data Access Portal advertises NOTAM/METEO retrieval for approved aviation stakeholders, but academic eligibility and automated-use permission remain unconfirmed.
3. If road API access can be obtained without starting paid usage, compare TomTom Orbis v2 and HERE Traffic v7 on equivalent documented port-access corridors across the strongest remaining candidate regions. Do not share API keys.
4. Decide whether Open-Meteo Marine adds enough information beyond IMD to justify a second weather provider, given the free API's non-commercial restriction.
5. Select the pilot only after comparing usable local data, not port scale or city preference alone.

## Research files

- [B2.1 — India geographical coverage](india-geographical-coverage.md)
- [B2.2 — Pilot-region comparison](pilot-region-comparison.md)
- [B2.3 — Detailed source evaluation](detailed-source-evaluation.md)
- [B2.4 — Provisional shortlist and Stage C test plan](source-shortlist-and-stage-c-test-plan.md)
- [India-specific hazard source addendum](india-hazard-source-addendum.md) (post-B1: CWC, INCOIS and MOSDAC)
- [Focused five-region pilot-candidate PowerShell probe](../../../experiments/source-probes/probe_pilot_region.ps1)

## Scope note

This Stage B2 workspace is a research record. It does not change the product brief, implement connectors, alter database schema, or approve sources.
