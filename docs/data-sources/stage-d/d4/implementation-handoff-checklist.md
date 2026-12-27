# Post-Research Implementation Handoff Checklist

**Project:** Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** phase-2/source-feasibility  
**Purpose:** Start the actual software build without confusing research decisions, source permissions, synthetic fixtures and production integration.

## 1. What is complete before implementation

- [x] Stage A: 79 candidate entries discovered.
- [x] Stage B1: all 79 candidate entries screened.
- [x] Stage B2: 46 KEEP/CONDITIONAL entries individually investigated at documentation level.
- [x] Working pilot chosen: Chennai–Ennore–Kamarajar; Mumbai–JNPA/Navi Mumbai fallback.
- [x] Stage C: bounded experiments completed for the source portfolio, with explicit open access/rights and evidence gaps.
- [x] D1: Stage C evidence consolidated and source-report inconsistencies recorded.
- [x] D2-A/B/C/D: individual source evaluations completed.
- [x] D3: source combinations, overlap, gaps, dependencies and synthetic augmentation plan completed.
- [x] D4: smallest initial source portfolio and conditional extensions selected.
- [ ] Stage C formal close-out decision (still open).
- [ ] Ministry alternative-layout 13-label diagnostic (still open).
- [ ] Provider-specific permission/access gates (source-specific; listed in D4).
- [ ] Actual implementation, local tests and end-to-end workflow (not started by these research deliverables).

## 2. First implementation session: repository reality check

Before modifying any code:
- [ ] Inspect current default branch, active branch, uncommitted work and latest commits.
- [ ] Inspect the root README and actual backend/frontend folder structures.
- [ ] Inspect Python and Node package manifests, Docker Compose, environment examples and CI workflows.
- [ ] Inspect database models, Alembic migrations, current connection configuration and health endpoints.
- [ ] Inspect existing API routes, agent code, tests, fake/pre-generated responses and unused files.
- [ ] Preserve the old implementation until each reusable part is understood.
- [ ] Create a dedicated implementation branch; do not work directly on main.
- [ ] Record the actual versions/runtime present on the user's Windows laptop.

Do not assume the scaffold, database, Docker services or old code work merely because earlier setup notes said they did.

## 3. Establish the evidence and provenance foundation

- [ ] Define source registry fields: source ID, publisher, official URL, source type, terms, licence, access state and approved usage scope.
- [ ] Define raw-record metadata: retrieval timestamp, source timestamp, published/observed/forecast/valid time, original ID, original URL, response hash and parser version.
- [ ] Define controlled provenance labels. Minimum: REAL_OBSERVED, REAL_FORECAST, REAL_ALERT, STATIC_REFERENCE, HISTORICAL_BENCHMARK, SYNTHETIC_ENTITY, SYNTHETIC_SHIPMENT, SYNTHETIC_SCENARIO, USER_ASSUMPTION, SIMULATED_OUTPUT and MODEL_ESTIMATE.
- [ ] Keep raw source records immutable. Store normalized events and later interpretations separately.
- [ ] Keep null, missing, unavailable, valid empty, not applicable and numeric zero distinct.
- [ ] Never replace a real source's missing truck speed, flight delay, cargo quantity, location or event duration with a fabricated value in the same record.

## 4. Build one coherent synthetic EV company network

- [ ] Define one fictional manufacturer and its factories, warehouses and procurement relationships.
- [ ] Define suppliers, source countries and materials: lithium, nickel, cobalt, natural graphite, copper and rare-earth groups, with clear product/material scope.
- [ ] Define purchase orders/shipments, quantities, units, routes, ports/airports, costs, capacity and expected transit times.
- [ ] Define material consumption per factory and opening inventory.
- [ ] Define feasible alternative suppliers, routes, capacities and added costs.
- [ ] Add integrity tests: every shipment references valid entities, material units are consistent, inventory balance reconciles, alternative routes connect valid nodes and no scenario uses a nonexistent asset.
- [ ] Store synthetic business data separately from real-source observations.

## 5. Initial data foundation (only the selected roles)

Suggested implementation order:
1. [ ] OurAirports snapshot import for airport identity/runway reference, with snapshot hash and public-domain provenance.
2. [ ] USGS MCS 2026 CSV import for six material reference/benchmark categories, preserving units, estimates, notes and missing-value semantics; preserve DOI and file hash.
3. [ ] OSM/Geofabrik road network reference import, preserving source snapshot and ODbL attribution/derived-database review.
4. [ ] Ministry monthly cargo import using only the validated first-party table path; keep each port separate and retain the alternate-layout warning.
5. [ ] Open-Meteo Marine bounded academic/non-commercial connector, preserving issue/retrieval/valid time, grid coordinates, variable units, attribution and rate limits.
6. [ ] Reclaim.city optional bus-speed contextual import, only if useful; mark every measurement as bus-derived and never map it to truck speed.
7. [ ] Add AviationWeather METAR/TAF only after the source-origin and intended persistence/display terms review is recorded.

The sequence is not a permission bypass. If a source's specific use gate is unresolved, postpone that connector and work on schemas, reference fixtures or synthetic tests instead.

## 6. Conditional source approval checklist

Do not create scheduled persistence or public display for these until the stated gates are cleared:
- [ ] IMF PortWatch: written confirmation for systematic extraction, storage, derived analytics, agent processing and display.
- [ ] IPA: written clarification for recurring download, retention, derived metrics, third-party content and display.
- [ ] IMD: explicit authorization for current v1 products, limited test volume and applicable use terms, before live requests.
- [ ] AviationWeather.gov: document applicable source/data-content rights for worldwide METAR/TAF records and intended persistence/derivative use.
- [ ] GDACS: maintain attribution, pagination and authoritative validation rules; never treat alerts alone as confirmed impact.
- [ ] OSM: decide how ODbL attribution and any share-alike database obligation are handled for the exact product distribution.
- [ ] Open-Meteo: keep non-commercial free-tier terms for academic prototype; obtain a commercial plan/agreement if buyer/commercial use is planned.

## 7. Agent build order

- [ ] Agent 1 Monitoring and Discovery: deterministic Python connectors, parsers, deduplication, update tracking and raw provenance.
- [ ] Agent 2 Event Intelligence and Classification: Gemini with a strict Pydantic output schema. Preserve source evidence; missing fields remain unknown.
- [ ] Agent 3 Verification and Exposure Analysis: deterministic time, source-quality, geography and company-network checks; allow no-exposure/insufficient-evidence/possible-exposure/verified-exposure outcomes.
- [ ] Agent 4 Simulation and Decision Support: SimPy/NetworkX-based calculation of inventory, delivery, capacity, stockout, production and cost. Gemini may explain calculated results, not invent numbers.
- [ ] LangGraph orchestration after each agent has a meaningful, tested contract.
- [ ] Four specialist agents do not mean four LLMs. Do not misrepresent the architecture.

## 8. Required demonstration scenarios

- [ ] Maritime: real forecast/benchmark context plus a separately labelled synthetic port-operation or port-closure scenario.
- [ ] Road: real OSM geometry plus optional real MTC bus context plus synthetic freight-truck movement, HGV rule and road incident scenarios.
- [ ] Air: real airport reference plus conditional real METAR/TAF plus synthetic flight/cargo operations scenarios.
- [ ] Minerals: real USGS annual context plus synthetic India import/supplier-dependency records.
- [ ] Cross-source: synthetic hazard footprint/asset impacts and labelled expected exposure outcomes.
- [ ] Run one common shipment-to-inventory scenario through all applicable stages.

## 9. Testing and reporting gates

- [ ] Connector tests must distinguish provider availability, parsing, data quality, coverage and rights.
- [ ] Agent tests must validate schema, evidence citation and unsupported field generation.
- [ ] Exposure tests must include positive and negative cases, spatial near-misses, stale events and missing geometry.
- [ ] Simulation tests must have hand-calculated expected outcomes and reproducible assumptions.
- [ ] Run synthetic functional tests separately from real data quality reports.
- [ ] Do not report synthetic test metrics as real-world predictive accuracy.
- [ ] Do not report a local test as passed until the user runs it and shares the output.
- [ ] Do not use screenshots of pre-generated responses as proof of automated agents.

## 10. Research and demonstration honesty

Claims supported at the start of implementation:
- the tested source files and bounded API responses contained the exact structures documented in Stage C/D2;
- the selected reference/benchmark layers can seed a prototype;
- synthetic scenarios can test the missing data contracts and end-to-end logic;
- the project can demonstrate evidence lineage and simulated response comparisons once implemented and tested.

Claims not yet supported:
- global real-time coverage across all three transport modes;
- verified freight-truck traffic or HGV-legal routing;
- actual flight delays/cargo disruption;
- India-specific import dependence from USGS alone;
- port terminal/gate connectivity from area-level codes or proximity;
- predictive accuracy or causal disruption inference;
- production readiness, SLA or commercial rights for all sources.

**Start the implementation with a coherent data model and one complete, testable end-to-end path. Do not start by building every connector or all seven UI pages.**
