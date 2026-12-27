# Stage D — Comparative Evaluation Workspace

**Branch:** `phase-2/source-feasibility`  
**Working pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Mandatory modes:** Maritime, Road and Air; rail remains optional  
**Agreed endpoint:** D4, followed by the comprehensive Stage A–D4 report  
**D5:** deferred to a later phase

## Purpose

Stage D turns the Stage C feasibility record into an evidence-based evaluation of individual sources and source combinations. It does not automatically approve sources or begin production implementation.

| Substage | Purpose | Status |
|---|---|---|
| D1 | Reconcile Stage C findings, evidence provenance, source semantics, limitations and open gates | **Complete as a working evidence register; Stage C close-out and selected synchronization items remain open** |
| D2-A | Individual evaluation of maritime sources | **Complete** |
| D2-B | Individual evaluation of road sources | **Complete** |
| D2-C | Individual evaluation of air sources | **Complete** |
| D2-D | Individual evaluation of cross-mode/supporting sources | **Complete** |
| D3 | Compare complementary combinations, overlap, unique signals and coverage gaps | **Complete; reports and matrices committed** |
| D4 | Select the smallest viable source portfolio covering Maritime, Road and Air | **Complete; final portfolio and conditions recorded** |
| Final report | Comprehensive report covering discovery, screening, investigation, experiments and decisions from Stage A through D4 | **Complete; committed** |

D2 has four batches only. **D2-E is intentionally omitted.** D5 remains deferred. The final portfolio is not yet selected.

## D1 deliverable

- [D1 — Stage C evidence consolidation](d1-evidence-consolidation.md)
- [Stage C progress matrix](../stage-c/stage-c-progress-matrix.md)
- [Stage C experiment plan](../stage-c/stage-c-experiment-plan.md)
- [Stage C reports](../stage-c/README.md#research-records)

## D2 workspace

- [D2 overview and agreed four-batch process](d2/README.md)
- [D2 progress matrix](d2/d2-progress-matrix.md)
- [D2-A maritime evaluation](d2/batch-a-evaluation.md)
- [D2-B road evaluation](d2/batch-b-evaluation.md)
- [D2-C air evaluation](d2/air-individual-source-evaluations.md)
- [D2-D cross-mode evaluation](d2/cross-mode-individual-source-evaluations.md)

## D3 workspace

- [D3 overview and completion record](d3/README.md)
- [D3 detailed combination and complementarity analysis](d3/d3-combination-analysis.md)
- [D3 source-combination matrix](d3/source-combination-matrix.md)
- [D3 gap and dependency register](d3/gap-and-dependency-register.md)
- [D3 synthetic-data augmentation plan](d3/synthetic-data-augmentation-plan.md)

## D4 workspace

- [D4 overview and completion record](d4/README.md)
- [D4 final source portfolio and decision](d4/final-source-portfolio-and-decision.md)
- [Post-research implementation handoff checklist](d4/implementation-handoff-checklist.md)
- [Comprehensive Stage A–D4 research report](final-stage-a-to-d4-research-report.md)

D4 selects a compact real-source foundation plus conditional operational feeds and clearly labelled synthetic data for unavailable fields. Source selection does not mean recurring collection permission or production integration approval.

D3 compares the evidence layers and candidate combinations without making the final portfolio decision. The detailed reports record each source's actual signal, time semantics, join feasibility, geographic coverage, rights conditions and remaining gaps.

## Evaluation guardrails

1. Preserve each source's real semantics: observation, forecast, estimate, aggregate, event alert, static reference or benchmark.
2. Separate endpoint availability, parsing, data quality, local usefulness and legal/contractual permission. A successful HTTP response is not an integration approval.
3. Treat missing, unavailable and valid empty results as different states.
4. Do not infer freight-truck traffic from bus speeds, shipment exposure from nearby events, current operational status from historical aggregates, or official closure from a forecast.
5. Do not impose a fixed source count or rigid numerical score that eliminates imperfect but useful data. Evaluate sources against the actual project purpose and limitations.
6. Reuse completed Stage C evidence. Add tests only when an unanswered result could materially change a decision; do not repeat a live probe merely to create another log.
7. Treat a script's local request cap, a server's record-transfer cap or a previous run's request count as distinct from a provider's published quota.
8. Keep all research on `phase-2/source-feasibility`; do not merge to `main` unless explicitly requested.
9. Keep source permission conditions attached to the intended operation: retrieval, scheduled automation, local storage, derived analysis, agent processing, public display and redistribution are separate questions.
10. Preserve source provenance, native units, original identifiers, timestamp types, uncertainty and spatial precision in all cross-source analysis.
11. Synthetic datasets may be used for clearly labelled prototype scenarios and functional tests, but must remain segregated from real-source evidence, provider validation, coverage claims and real-world predictive evaluation.

## Current boundary

**Stage C remains formally open.** D1's outstanding source-report synchronization and close-out issues remain visible, including the Ministry alternate-layout diagnostic and the absence of a formal Stage C closure decision. D3 does not close Stage C.

**D4 is complete.** The final portfolio selects Open-Meteo Marine and Ministry monthly cargo for bounded maritime context; OSM/Geofabrik for static road geometry; OurAirports for static airport reference; USGS MCS 2026 for annual mineral context; and Reclaim.city as optional bus-speed context only. AviationWeather, GDACS, PortWatch, IPA and IMD are conditional under their stated terms/access gates. Road freight, air operations and mineral import-dependency gaps are assigned to explicitly synthetic datasets for the prototype. See the D4 decision and comprehensive Stage A–D4 report.

**No source is approved for production integration by D1, D2 or D3.** No production connectors, database tables, agents, LLM workflows, routing engine or dashboard work are part of these research stages. The comprehensive Stage A–D4 report is committed. D5 remains deferred.
