# Stage D4 — Final Source Portfolio Selection

**Project:** Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** phase-2/source-feasibility  
**Evidence cut-off:** 2026-12-27  
**Working pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Mandatory transport modes:** Maritime, Road and Air  
**Status:** **D4 decision complete; Stage C remains formally open; D5 deferred**

## 1. Purpose

D4 converts the individual source evaluations (D2) and combination/gap analysis (D3) into the final project source portfolio. The target is the smallest useful set of complementary sources, not the largest collection of providers.

The project is allowed to use clearly labelled synthetic datasets when real operational fields are unavailable. Therefore, the final portfolio does not require a paid or unverified live provider for every missing Road, Air or mineral field. It requires a clear separation between:

- real source data that has actually been tested;
- real data selected for a bounded role subject to the source's licence and operating conditions;
- conditional providers that must not be wired into a recurring pipeline until their access and reuse gates are resolved;
- synthetic company, shipment and scenario data used to demonstrate missing data contracts and simulation behaviour.

## 2. Final D4 decision

The selected initial data foundation is:

- **Maritime:** Open-Meteo Marine for forecast sea-state context; Ministry of Ports monthly cargo statistics for periodic port throughput context.
- **Road:** OSM/Geofabrik for static network geometry. Reclaim.city may be used as an optional MTC bus-speed context layer only, never as freight-truck data.
- **Air:** OurAirports for static airport/runway reference. AviationWeather.gov is retained as a conditional METAR/TAF weather layer, subject to the unresolved dataset/use-rights review.
- **Cross-mode / minerals:** USGS MCS 2026 for annual production/reserve context. GDACS is retained as a conditional hazard-discovery layer with mandatory corroboration.
- **Priority conditional additions:** IMF PortWatch, IPA vessel-position reports and IMD Marine Products. Their value is clear, but recurring use or live access cannot be assumed.
- **Synthetic augmentation:** coherent fictional EV-company network, shipments and inventory, plus synthetic port operations, freight-road movements/restrictions/incidents, flight/cargo operations, material import dependencies, hazard-impact relationships and outcome labels.

A detailed source-by-source decision and conditions are in [Final source portfolio and D4 decision](final-source-portfolio-and-decision.md).

## 3. Deliverables

1. [D4 final source portfolio and decision](final-source-portfolio-and-decision.md)
2. [Comprehensive Stage A–D4 research report](../final-stage-a-to-d4-research-report.md)
3. [Implementation handoff checklist](implementation-handoff-checklist.md)

The complete Stage A-to-D4 report links to the 79-entry inventory, all 46 B2 individual evaluations, Stage C experiment evidence, D1 reconciliation, four D2 evaluations, D3 analysis and this D4 decision.

## 4. Decision boundaries

- D4 selects source roles and the implementation candidate portfolio. It **does not** grant legal permission, close an access gate or approve any production connector.
- Stage C remains formally open. In particular, the Ministry alternate-layout duplicate-label diagnostic and the formal Stage C closure decision remain unresolved, along with source-specific permission/freshness items.
- A synthetic dataset is not a data source and does not fill a real-world evidence gap. It makes the software contract and scenario workflow testable.
- A forecast, estimate, static map, aggregate statistic, alert and confirmed operational disruption remain different evidence types.
- No production data connector, database table, agent, LangGraph workflow, LLM prompt, simulation engine or dashboard was implemented as part of D4.
- D5 remains deferred.

## 5. Research record links

- [Stage A source discovery inventory](../../source-discovery-inventory.md)
- [Stage B1 screening of all 79 entries](../../source-screening-stage-b1.md)
- [Stage B2 candidate reconciliation and 46 individual reports](../../stage-b2/candidate-reconciliation-matrix.md)
- [Stage B2 pilot-region comparison](../../stage-b2/pilot-region-comparison.md)
- [Stage C progress matrix](../../stage-c/stage-c-progress-matrix.md)
- [Stage D1 evidence consolidation](../d1-evidence-consolidation.md)
- [D2-A maritime evaluation](../d2/batch-a-evaluation.md)
- [D2-B road evaluation](../d2/batch-b-evaluation.md)
- [D2-C air evaluation](../d2/air-individual-source-evaluations.md)
- [D2-D cross-mode evaluation](../d2/cross-mode-individual-source-evaluations.md)
- [D3 combination analysis](../d3/d3-combination-analysis.md)
- [D3 combination matrix](../d3/source-combination-matrix.md)
- [D3 gap register](../d3/gap-and-dependency-register.md)
- [D3 synthetic-data augmentation plan](../d3/synthetic-data-augmentation-plan.md)

**D4 completion statement:** The smallest practical initial source foundation and its conditional extensions have been selected across Maritime, Road and Air. Each selected source has a bounded role, and missing operational fields are assigned to clearly labelled synthetic demonstration datasets rather than fabricated real evidence. Stage C close-out and production-use approvals remain separate gates.
