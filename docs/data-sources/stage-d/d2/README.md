# Stage D2 — Practical Individual Source Evaluation

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Branch:** `phase-2/source-feasibility`  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Mandatory modes:** Maritime, Road and Air  
**Endpoint:** D2-D. D2-E is omitted. D5 is deferred.

## Purpose

D2 evaluates whether each candidate source contributes useful information and whether it can be used meaningfully within its actual limitations. This is individual-source evaluation, not final portfolio selection. D3 compares source combinations; D4 selects the final portfolio.

## Agreed batches

| Batch | Scope | Sources |
|---|---|---|
| D2-A | Maritime | Open-Meteo Marine; IMF PortWatch; IPA vessel-position reports; Ministry of Ports monthly cargo; IMD Marine Products |
| D2-B | Road | OSM/Geofabrik; Reclaim.city; Mappls World Traffic |
| D2-C | Air | AviationWeather.gov; OurAirports |
| D2-D | Cross-mode/supporting | GDACS; USGS Mineral Commodity Summaries 2026; UN/LOCODE |

There is no D2-E. Previously deferred, deselected, access-blocked and non-promoted sources remain documented in their original Stage A–C records and D1, and will appear in the final Stage A–D4 report. They do not receive a separate D2 batch.

## Evaluation dimensions

Every candidate is assessed qualitatively on:
1. Project usefulness and actual supply-chain risk/context signal.
2. Source semantics: observation, forecast, estimate, aggregate, alert, static reference or benchmark.
3. Practical availability and permitted acquisition method.
4. Schema quality, field coverage, missingness, duplicates, units and timestamp integrity.
5. Pilot geography and wider coverage potential.
6. Freshness and update cadence appropriate to its intended use.
7. Historical/baseline value.
8. Integration practicality (assessment only, not implementation).
9. Unique contribution and overlap.
10. Limitations and unsupported inferences.
11. Usage conditions: automation, temporary inspection, persistence, derived analysis, display and redistribution.
12. Augmentation needs, including clearly labelled synthetic test data where justified.

Outcomes: Core candidate, Supporting candidate, Conditional candidate, Synthetic augmentation, Deferred or Discard. No rigid weighted score eliminates imperfect but useful information. D2 outcomes remain provisional until D3 and D4.

## Batch workflow

1. Inspect Stage C reports, progress matrix, local summaries and D1 evidence for every source in the batch.
2. Identify unresolved questions that could materially change an evaluation.
3. Reuse existing evidence. Do not repeat successful live probes just to generate another log.
4. Prepare the batch plan, any targeted offline analysis, tests, commands and summary formats together.
5. Commit preparation to this branch; the user pulls and runs the specified commands.
6. Review each source individually. Shared test success does not make every source a pass.
7. Produce individual evaluations and a batch-level comparison. Do not decide D3/D4 portfolio selection prematurely.

Preparation is batched; validation and conclusions remain source-specific.

## Evidence and access safeguards

- HTTP success is not proof of project value or permission to integrate.
- Distinguish missing data, unavailable feeds and valid empty results.
- Do not infer freight-truck speed from bus speed, shipment exposure from a nearby hazard, port closure from a warning, or current conditions from historical aggregates.
- A script request cap, ArcGIS maxRecordCount or previous probe request count is not a provider quota. Report quotas only when official documentation states them; otherwise say undocumented.
- HTTP 401, 403 and 429 are stop-and-review outcomes. Do not retry, bypass authentication or use undocumented legacy routes.
- Never commit credentials.
- Keep raw provider payloads, PDFs and derived D2 run outputs local and ignored. Commit plans, scripts, tests and research documentation only.
- Preserve timestamps, units, provenance and uncertainty. Never convert null to zero or forecast to observation.
- No production connectors, database tables, agents, LLM workflows or dashboard work are part of D2.

## Deliverables

Each completed batch has a reproducible plan/runbook; bounded scripts and offline tests where needed; source-specific evidence summaries; an individual evaluation for each candidate; an updated progress matrix; and a batch conclusion that records unresolved issues without pre-empting D3/D4.

The comprehensive Stage A–D4 report is prepared after D4 and covers discovery, screening, source investigation, Stage C evidence, D1 reconciliation, D2 evaluations, D3 combination analysis, D4 portfolio rationale and deferred issues.

## Current boundary

D1 remains the consolidated Stage C evidence baseline. Stage C is not formally closed; outstanding permission and evidence-synchronization items remain visible. D2 does not silently close Stage C or approve sources for production integration.

## Batch plans and completion records

### D2-A — Maritime

- [D2-A maritime batch plan and runbook](batch-a-maritime-plan.md)
- [D2-A maritime individual source evaluations](batch-a-evaluation.md)
- D2-A completed as an individual evaluation batch; outcomes remain provisional until D3/D4.

### D2-B — Road

- [D2-B road batch plan and runbook](batch-b-road-plan.md)
- [D2-B road source individual practical evaluations](batch-b-evaluation.md)
- D2-B completed as an individual evaluation batch: OSM/Geofabrik is a Core candidate for static road reference; Reclaim.city is a Supporting candidate for MTC bus-speed context only; Mappls World Traffic is Deferred. D3/D4 still decide the final portfolio.

### D2-C — Air

- [D2-C Air source batch plan and runbook](batch-c-air-plan.md)
- [D2-C air individual source evaluations](air-individual-source-evaluations.md)
- D2-C completed: OurAirports is a strong candidate for static airport reference data; AviationWeather.gov is a conditional supporting candidate for airport weather context. The bounded live probe, offline analyzer and regression tests were reviewed. AviationWeather storage/derived-use/display/redistribution rights remain unresolved.
- D2-C is complete as an individual evaluation batch only. No production integration approval is implied; D3/D4 remain separate.

### D2-D — Cross-mode/supporting

- [D2-D cross-mode batch plan and runbook](batch-d-cross-mode-plan.md)
- [D2-D cross-mode individual source evaluations](cross-mode-individual-source-evaluations.md)
- D2-D completed: GDACS is a conditional multi-hazard discovery candidate; USGS MCS 2026 is a supporting annual mineral-baseline candidate; UN/LOCODE is a conditional supporting location-reference candidate. The user-run offline analyzer reconciled all three Stage C snapshots; 13 regression tests passed; no provider requests or database connections were made.
- D2-D is complete as an individual evaluation batch only. UN/LOCODE reuse terms and pilot-row validation remain unresolved; GDACS query completeness/pilot relevance remain limited; USGS is annual context rather than live disruption evidence. No production integration approval or D3/D4 decision is implied.

See [D2 progress matrix](d2-progress-matrix.md) for batch status.
