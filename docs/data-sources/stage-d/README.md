# Stage D — Comparative Evaluation Workspace

**Branch:** `phase-2/source-feasibility`  
**Working pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Mandatory modes:** Maritime, Road and Air; rail remains optional  
**Agreed endpoint for this research phase:** D4, followed by the comprehensive Stage A–D4 report  
**D5:** deferred to a later phase; not part of the current execution plan

## Purpose

Stage D converts the Stage C feasibility record into a reconciled, source-by-source evidence base and then evaluates combinations. It does not automatically approve sources or begin implementation.

| Substage | Purpose | Status |
|---|---|---|
| D1 | Reconcile Stage C findings, evidence provenance, source semantics, limitations and open gates | **Complete — evidence register committed; report-sync and Stage C close-out items carried forward** |
| D2-A | Individual evaluation of maritime sources | **Preparation committed; awaiting user-run offline evidence analysis** |
| D2-B | Individual evaluation of road sources | Not started |
| D2-C | Individual evaluation of air sources | Not started |
| D2-D | Individual evaluation of cross-mode/supporting sources | Not started |
| D3 | Compare complementary combinations, overlap, unique signals and coverage gaps | Not started |
| D4 | Select the smallest viable source portfolio covering Maritime, Road and Air | Not started |
| Final report | Comprehensive report covering all discovery, screening, investigation, experiments and decisions from Stage A through D4 | After D4 |

D2 has four batches only. **D2-E is intentionally omitted.** Deferred, deselected, access-blocked and non-promoted candidates remain documented in their original records and D1; they will be included in the final Stage A–D4 report, but will not receive a separate D2 batch.

## D1 deliverable

- [D1 — Stage C evidence consolidation](d1-evidence-consolidation.md)
- [Stage C progress matrix](../stage-c/stage-c-progress-matrix.md)
- [Stage C experiment plan](../stage-c/stage-c-experiment-plan.md)
- [Stage C reports](../stage-c/README.md#research-records)

## D2 workspace

- [D2 overview and agreed four-batch process](d2/README.md)
- [D2 progress matrix](d2/d2-progress-matrix.md)
- [D2-A maritime batch plan and runbook](d2/batch-a-maritime-plan.md)

## Evaluation guardrails

1. Preserve each source's real semantics: observation, forecast, estimate, aggregate, event alert, static reference or benchmark.
2. Separate endpoint availability, parsing, data quality, local usefulness and legal/contractual permission. A successful HTTP response is not an integration approval.
3. Treat missing, unavailable and valid empty results as different states.
4. Do not infer freight-truck traffic from bus speeds, shipment exposure from nearby events, current operational status from historical aggregates, or official closure from a forecast.
5. Do not impose a fixed source count or rigid numerical score that eliminates imperfect but useful data. Evaluate each source against the actual project purpose and its limitations.
6. Reuse completed Stage C evidence. Add tests only when an unanswered result could materially change an evaluation; do not repeat a live probe merely to create another log.
7. Treat a script's local request cap, a server's record-transfer cap or a previous run's request count as distinct from a provider's published quota.
8. Keep all work on `phase-2/source-feasibility`; do not merge to `main` unless explicitly requested.

## Current boundary

Stage C has generated a substantial set of bounded technical results, but its formal close-out has not been recorded. D1 therefore carries forward unresolved source-report synchronization, provider permissions, freshness and geographic gaps. **No source is marked `APPROVED_FOR_INTEGRATION`.** D2 is an evidence-based individual assessment; D3 handles overlap/complementarity; D4 makes the final portfolio choice. No production connectors, database tables, agents, LLM workflows or dashboard work are part of these stages.
