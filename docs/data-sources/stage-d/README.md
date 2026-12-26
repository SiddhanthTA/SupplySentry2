# Stage D — Comparative Evaluation Workspace

**Branch:** `phase-2/source-feasibility`  
**Working pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu  
**Mandatory modes:** Maritime, Road and Air; rail remains optional  
**Current phase:** D1 complete; D2 is next

## Purpose

Stage D converts the Stage C feasibility record into a reconciled, source-by-source evidence base for comparative evaluation. It does not automatically approve sources or begin implementation.

| Substage | Purpose | Status |
|---|---|---|
| D1 | Reconcile Stage C findings, evidence provenance, source semantics, limitations and open gates | **Complete — evidence register committed; report-sync and Stage C close-out items carried forward** |
| D2 | Evaluate each source individually against agreed criteria | Not started |
| D3 | Compare complementary combinations and overlap | Not started |
| D4 | Identify the smallest viable source portfolio covering Maritime, Road and Air | Not started |
| D5 | Finalise the recommended source architecture and decision register | Not started |

## D1 deliverable

- [D1 — Stage C evidence consolidation](d1-evidence-consolidation.md)
- [Stage C progress matrix](../stage-c/stage-c-progress-matrix.md)
- [Stage C experiment plan](../stage-c/stage-c-experiment-plan.md)
- [Stage C reports](../stage-c/README.md#research-records)

## Evaluation guardrails

1. Preserve each source's real semantics: observation, forecast, estimate, aggregate, event alert, static reference or benchmark.
2. Separate endpoint availability, parsing, data quality, local usefulness and legal/contractual permission. A successful HTTP response is not an integration approval.
3. Treat missing, unavailable and valid empty results as different states.
4. Do not infer freight-truck traffic from bus speeds, shipment exposure from nearby events, current operational status from historical aggregates, or official closure from a forecast.
5. No numerical ranking or final portfolio decision is part of D1. Those belong to D2–D5.
6. Keep all work on `phase-2/source-feasibility`; do not merge to `main` unless explicitly requested.

## Current boundary

Stage C has generated a substantial set of bounded technical results, but its formal close-out has not been recorded. D1 therefore carries forward unresolved source-report synchronization, provider permissions, freshness and geographic gaps. **No source is marked `APPROVED_FOR_INTEGRATION`.**
