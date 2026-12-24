# Stage B2 — Geographical Fit and Detailed Source Investigation

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Status:** B2.1 completed as a documentation-based coverage screen; B2.2 has a provisional pilot recommendation; B2.3/B2.4 remain open pending deeper source checks and targeted local samples.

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
| B2.2 | Compare possible Indian pilot regions and recommend one based on evidence | **Provisional recommendation** | [Pilot-region comparison](pilot-region-comparison.md) |
| B2.3 | Investigate exact products, endpoints, fields, update behaviour, access, cost and terms for the relevant candidates | In progress / pending local samples | Detailed source assessments and focused test records |
| B2.4 | Reduce candidates into an operational shortlist, references/context list and a Stage C test plan | Pending B2.3 | Shortlist and test plan |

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

## Current working recommendation

Use the **Chennai–Ennore–Kamarajar Port logistics cluster** as the leading pilot candidate, subject to Stage B2.3 local checks. Mumbai–JNPA remains a strong alternative, and Kolkata–Haldia remains a useful comparison candidate. The selection is not final until the local PortWatch, IMD, road-traffic and aviation-weather checks have been reviewed.

## Next work

1. Verify exact Chennai/Kamarajar port records in PortWatch, not just generic rows.
2. Obtain current IMD response samples and determine the access procedure for its v1 endpoints.
3. Compare TomTom Orbis v2 and HERE Traffic v7 on the same Chennai road corridors if legitimate developer access is available.
4. Retrieve METAR and TAF samples for Chennai airport identifier VOMM from AviationWeather.gov.
5. Review GDACS event geometry and a small local event sample.
6. Resolve the aviation operational-data gap: public AAI aeronautical reference information is available, but a permitted, practical public machine-readable NOTAM feed has not yet been established.
7. Decide whether Open-Meteo Marine adds enough information beyond IMD to justify a second weather provider, given the free API's non-commercial restriction.

## Research files

- [B2.1 — India geographical coverage](india-geographical-coverage.md)
- [B2.2 — Pilot-region comparison](pilot-region-comparison.md)

## Scope note

This Stage B2 workspace is a research record. It does not change the product brief, implement connectors, alter database schema, or approve sources.
