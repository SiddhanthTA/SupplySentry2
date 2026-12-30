# SupplySentry2 — Phase 1 Database Architecture

**Project:** Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Implementation branch:** `phase-3/implementation`  
**Research basis:** Phase 2 Stage A–D4, evidence cut-off 27 December 2026  
**Design status:** Implemented Phase 1 database baseline; implementation verification is recorded in [the Phase 1 close-out](phase-1-implementation-closeout.md)  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Mandatory transport modes:** Maritime, Road and Air

---

## 1. Purpose and scope

Phase 1 establishes the reusable relational database foundation and one internally consistent, fictional EV supply chain for VoltEdge Motors.

The database must support multiple companies and future sources even though Phase 1 seeds only one fictional manufacturer. It is designed to support the future four-agent workflow, but Phase 1 does **not** implement source connectors, Gemini, agents, event extraction, exposure algorithms, simulation, LangGraph or new dashboards.

All fictional company and operational records must be labelled synthetic. They must never be presented as actual suppliers, contracts, cargo movements, flight movements, traffic observations or disruption events.

### Phase 1 boundaries

Included:
- relational business model for companies, suppliers, materials, facilities, routes, shipments, inventory and consumption;
- maritime, road and air route support;
- alternatives and capacity constraints;
- source registry, source snapshots, raw-record storage contracts and provenance metadata;
- PostGIS points and optional route geometries;
- one idempotent synthetic seed dataset;
- migrations, integrity constraints, tests and documentation.

Excluded:
- live API calls, source-file downloads and source-data imports;
- Agent 1–4 implementation, Gemini, LangGraph and simulation;
- authentication, optimization and dashboard redesign.

The Phase 2 branch is a read-only research reference. Its source experiments and local outputs are not to be merged wholesale into this branch.

---

## 2. Research decisions that constrain the schema

The following points are controlling design inputs from the Phase 2 D4 portfolio, handoff checklist, Stage C matrix and comprehensive Stage A–D4 report.

### 2.1 The database must represent different kinds of evidence

The selected portfolio is a small, layered collection, not a set of interchangeable live feeds:

| Source / dataset | D4 role | Meaning the database must preserve |
|---|---|---|
| Open-Meteo Marine | Selected maritime environment context | Forecast, not an observation, port closure or navigational guarantee |
| Ministry of Ports monthly cargo reports | Selected periodic maritime benchmark | Monthly aggregate; Chennai and Kamarajar remain separate; not shipment tracking |
| OSM via Geofabrik | Selected road reference | Static mapped road network; sparse HGV attributes; missing access tags mean unknown |
| OurAirports | Selected air reference | Static airport and landing-surface reference; not airport operations |
| USGS MCS 2026 | Selected mineral benchmark | Annual material statistics; not Indian supplier/import dependency |
| Reclaim.city | Optional road context | MTC bus-speed context only; never truck speed or HGV legality |
| IMF PortWatch | Priority conditional | Weekly-updated daily AIS-derived port estimates; not individual vessel/shipment telemetry |
| IPA vessel-position reports | Priority conditional | Dated berth/anchorage aggregate snapshots; not vessel identities or tracks |
| IMD Marine Products | Access-gated conditional | Official warning products; no live payload tested; provider authorization required |
| AviationWeather.gov | Conditional | METAR observations and TAF forecasts; weather only, not flight status |
| GDACS | Conditional | Hazard discovery lead; pagination and authoritative corroboration required; a point is not an impact footprint |

Source selection, technical testing, access and integration permission are separate facts. A successful request or passing parser test does not grant permission for recurring retrieval, storage, derivative processing, display or redistribution.

### 2.2 Source gates must be explicit

The source registry will store separate fields for:
- portfolio disposition (selected, conditional, optional, deferred, deselected);
- access state (public, credentials needed, provider authorization needed, rights review needed, unknown);
- technical evidence state (documentation reviewed, bounded test, data-quality checked, blocked before request, not tested);
- integration approval state.

D4 states that no source has blanket production integration approval. Open-Meteo is selected only within its free non-commercial academic/educational terms and attribution requirements. OSM requires ODbL review. Ministry extraction must retain the 13-label alternate-layout diagnostic. IMF PortWatch, IPA, IMD and AviationWeather have their specific open gates. These facts must not be collapsed into one generic `enabled` flag.

### 2.3 Data meaning and gaps must remain honest

The schema must not equate:
- bus speeds with truck speeds;
- estimated port activity with named vessel tracking;
- berth/anchorage counts with manifests;
- monthly cargo totals with daily congestion;
- marine weather with a port closure;
- airport weather with flight delay;
- an event point with a hazard footprint;
- annual world mineral statistics with India's import dependency;
- an area-level location code with a terminal, berth or gate coordinate.

Synthetic records may fill functional data-contract gaps for experiments. They do not close real-data gaps or prove real-world predictive accuracy.

### 2.4 Pilot identities and geography

- Chennai Port and Kamarajar Port are separate facilities and separate records.
- The fallback Mumbai Port and JNPA are also separate identities if later seeded.
- Chennai International Airport and other airports must be represented by their own facility records.
- No port terminal, berth, gate or approach geometry may be claimed as authoritative without authoritative geometry.
- Any approximate or invented demonstration coordinate must be explicitly marked as synthetic or assumed, with its own geometry provenance and quality indicator.

---

## 3. Architecture overview

The schema is divided into five connected areas:

1. **Reference and identity:** companies, materials, units and facilities.
2. **Supplier and procurement network:** supplier relationships and material offers.
3. **Transport and operations:** routes, shipments, route legs, inventory, consumption, capacity and alternatives.
4. **Source catalogue and raw evidence:** source registry, source snapshots and raw source records.
5. **Provenance and scenarios:** record-level provenance, lineage links and synthetic scenarios.

This keeps the company's operational network separate from external source evidence. Later agents can compare them without rewriting the data model.

---

## 4. Entity catalogue

The initial design contains the following tables. Names are proposed SQL table names and will be used consistently in the implementation.

### 4.1 Reference and identity

| Table | Purpose | Important fields / rules |
|---|---|---|
| `companies` | All business organizations, including VoltEdge Motors and supplier companies | Stable code, name, company kind, country, active state, provenance |
| `facilities` | Physical or logical operating locations | Stable code, name, facility type, owning company, address/region, optional PostGIS point, geometry quality, record provenance and optional geometry provenance |
| `materials` | Controlled material catalogue | Stable code, name, material group, base unit, description, provenance |
| `units` | Controlled measurement units | Unit code, dimension, conversion factor to canonical base unit |

A supplier is a company, not a separate disconnected identity. A supplier can own multiple supplier sites. A facility can be owned by a company or be an external transport node.

The first material catalogue will include:
- lithium;
- nickel;
- cobalt;
- natural graphite;
- copper;
- rare-earth group (aggregate).

Rare-earth group values must not be silently expanded into individual elements such as Nd, Pr, Dy or Tb.

All operational material quantities use a controlled unit. The initial unit catalogue will use mass units such as kilograms and metric tonnes. Unit conversion is allowed only within the same dimension. Currency is stored separately as an ISO currency code and is never treated as a quantity unit.

### 4.2 Supplier and procurement network

| Table | Purpose | Important fields / rules |
|---|---|---|
| `company_supplier_relationships` | Connect a buyer company to a supplier company | Buyer, supplier, relationship status, effective dates, unique buyer/supplier pair, provenance |
| `supplier_material_offers` | Record which supplier can provide which material | Supplier company, material, capacity, capacity unit/period, lead time, minimum order, unit price, currency and provenance |
| `supplier_alternatives` | Record a feasible backup supplier for a buyer/material | Buyer, material, primary supplier, alternative supplier, added cost/time, capacity, assumptions and provenance |

A supplier may offer multiple materials. A material may have several suppliers. The alternative-supplier record must reference valid supplier/material offers for both the primary and alternative suppliers and valid relationships with the buyer. It cannot point to a supplier that does not offer the required material.

### 4.3 Facilities and transport

| Table | Purpose | Important fields / rules |
|---|---|---|
| `facility_capacities` | Record storage, production, throughput or other facility capacity | Facility, capacity type, value, unit, optional material, validity period and provenance |
| `transport_routes` | A single-mode route between two facilities | Origin, destination, mode, estimated transit time, cost/currency, capacity, optional geometry, geometry quality/provenance and assumptions |
| `route_alternatives` | Link a primary route to a feasible replacement route | Primary route, alternative route, additional cost/time, assumptions and provenance |

Facility types include `FACTORY`, `WAREHOUSE`, `PORT`, `AIRPORT`, `SUPPLIER_SITE`, `ROAD_HUB` and `OTHER`.

Transport mode is a controlled value: `MARITIME`, `ROAD` or `AIR`. Rail is not required in this phase.

A route represents one transport mode. Its endpoints must be different valid facilities. Route geometry is optional: when available it is a PostGIS LineString; when unavailable it remains NULL rather than being fabricated as a real route.

A route alternative must connect the same endpoint pair as the route it replaces. It may use another supported mode if the synthetic scenario explicitly models a modal change. Added cost, added time and assumptions must be recorded.

### 4.4 Shipments and operations

| Table | Purpose | Important fields / rules |
|---|---|---|
| `shipments` | A material consignment from a supplier to a destination | Buyer, supplier, material, quantity/unit, origin, destination, expected and actual times, status, cost/currency, optional scenario reference and provenance |
| `shipment_legs` | Ordered route legs belonging to a shipment | Shipment, sequence number, route, planned/actual times, leg cost, status and provenance |
| `inventory_snapshots` | Time-stamped inventory balance at a facility | Facility, material, on-hand quantity, reserved quantity, unit, recorded time |
| `material_consumption_records` | Material consumed by a factory over a period | Factory facility, material, quantity/unit, period start/end and provenance |

A shipment can contain one or more route legs. This supports a future multimodal movement such as a maritime leg followed by a road leg. Each route leg references one single-mode route. The route's transport mode is the single source of truth; it is not duplicated on the shipment header, so conflicting shipment/route mode values cannot be stored.

The shipment's first leg must start at its origin, the last leg must end at its destination, and consecutive legs must connect without a gap. These sequence/continuity rules will be checked by application validation and automated tests.

Inventory is stored as snapshots. The canonical available amount is calculated as:

`available_quantity = on_hand_quantity - reserved_quantity`

The database checks that reserved quantity is not negative and does not exceed on-hand quantity. A legitimate zero remains zero. Unknown or unavailable values remain NULL or carry an explicit state; they are never converted to zero.

Material consumption records must reference a facility registered as a factory. This facility-type rule will be checked by the service layer and tests.

### 4.5 Scenarios

| Table | Purpose | Important fields / rules |
|---|---|---|
| `scenarios` | Store controlled hypothetical disruption/test scenarios | Stable code, name, scenario type, description, assumed time window, status, provenance |

Phase 1 will seed a small number of clearly synthetic scenarios for future experiments. It will not implement event extraction, event-to-asset verification, impact calculations or simulation outputs.

### 4.6 Source registry and provenance

| Table | Purpose | Important fields / rules |
|---|---|---|
| `source_registry` | Catalogue a data publisher/source and its restrictions | Source ID/code, publisher, name, official URL, category/type, licence, terms URL, portfolio disposition, access state, technical state, integration approval, permitted scope, restrictions, attribution, last reviewed |
| `source_snapshots` | Describe a retrieved file/API batch or dataset release | Source, retrieval time, original URL, dataset/source version, publisher update time, content hash, metadata |
| `source_records` | Preserve one original provider record/response unit | Source/snapshot, external ID, original URL, retrieval time, separate source timestamps, raw JSON payload, response/record hash, parser version |
| `data_provenance` | Identify the origin class and generation/source metadata for each domain record | Exact provenance label, source/source-record link when applicable, generation time, generator/version, assumptions and notes |
| `provenance_inputs` | Preserve many-to-many lineage for derived records | Output provenance, input provenance and relationship type |

The source registry can be seeded with D4 catalogue metadata. This does **not** mean the source is connected or that a live source record has been imported.

Raw source snapshots and records are append-only evidence. A changed provider record is stored as a new retrieved version, not by overwriting the earlier payload. Original payloads and hashes are preserved. The implementation will enforce this with PostgreSQL triggers that reject UPDATE and DELETE operations on these raw-evidence tables; a correction is represented by a new snapshot/record version. Normalized future tables or interpretations can refer back to these records.

The raw record model keeps these times separate:
- retrieval time;
- publication time;
- observation time;
- forecast issue time;
- valid-from and valid-to;
- reporting-period start and end;
- provider/dataset update time at snapshot level.

A generic single `source_date` field will not replace these distinct meanings.

The provenance labels remain exactly:

- `REAL_OBSERVED`
- `REAL_FORECAST`
- `REAL_ALERT`
- `STATIC_REFERENCE`
- `HISTORICAL_BENCHMARK`
- `SYNTHETIC_ENTITY`
- `SYNTHETIC_SHIPMENT`
- `SYNTHETIC_SCENARIO`
- `USER_ASSUMPTION`
- `SIMULATED_OUTPUT`
- `MODEL_ESTIMATE`

Every business, operational and scenario record will reference a provenance record. Synthetic records will include generation metadata and assumptions. Real records will reference their source and raw source record. Derived records can link to multiple input provenance records.

Raw JSON payloads preserve the provider's original distinction between a missing property, explicit null, empty collection and numeric zero. Normalized metrics added later must also carry an explicit value state where that distinction is needed.

---

## 5. Main relationships

- One company can own many facilities.
- One company can have supplier relationships with many other companies.
- One supplier can offer many materials; each material can have many suppliers.
- One material has one canonical base unit; compatible display units can be converted through the unit catalogue.
- One facility can have many capacity records.
- One route connects an origin facility to a destination facility and has exactly one transport mode.
- One shipment belongs to a buyer company, supplier company and material.
- One shipment has one or more ordered route legs.
- One facility/material pair can have many inventory snapshots over time.
- One factory/material pair can have many consumption records over different periods.
- One source has many snapshots; one snapshot has many raw source records.
- One provenance record can identify one domain record's origin; an output provenance record can link to multiple input provenance records.
- One scenario can be referenced by multiple synthetic records in future scenario-specific tables.

---

## 6. Entity relationship diagram

The diagram shows the intended foreign-key relationships. Geometry columns are described in the facility and route entities but are omitted from the diagram for readability.

```mermaid
erDiagram
    UNITS ||--o{ MATERIALS : "base unit"
    UNITS ||--o{ SUPPLIER_MATERIAL_OFFERS : "capacity unit"
    UNITS ||--o{ FACILITY_CAPACITIES : "capacity unit"
    UNITS ||--o{ TRANSPORT_ROUTES : "capacity unit"
    UNITS ||--o{ SHIPMENTS : "quantity unit"
    UNITS ||--o{ INVENTORY_SNAPSHOTS : "quantity unit"
    UNITS ||--o{ MATERIAL_CONSUMPTION_RECORDS : "quantity unit"

    COMPANIES ||--o{ FACILITIES : owns
    COMPANIES ||--o{ COMPANY_SUPPLIER_RELATIONSHIPS : buyer
    COMPANIES ||--o{ COMPANY_SUPPLIER_RELATIONSHIPS : supplier
    COMPANIES ||--o{ SUPPLIER_MATERIAL_OFFERS : offers
    MATERIALS ||--o{ SUPPLIER_MATERIAL_OFFERS : offered_as
    SUPPLIER_MATERIAL_OFFERS ||--o{ SUPPLIER_ALTERNATIVES : primary_offer
    SUPPLIER_MATERIAL_OFFERS ||--o{ SUPPLIER_ALTERNATIVES : alternative_offer
    COMPANIES ||--o{ SUPPLIER_ALTERNATIVES : buyer
    MATERIALS ||--o{ SUPPLIER_ALTERNATIVES : material

    FACILITIES ||--o{ FACILITY_CAPACITIES : has
    FACILITIES ||--o{ TRANSPORT_ROUTES : route_origin
    FACILITIES ||--o{ TRANSPORT_ROUTES : route_destination
    TRANSPORT_ROUTES ||--o{ ROUTE_ALTERNATIVES : primary
    TRANSPORT_ROUTES ||--o{ ROUTE_ALTERNATIVES : alternative

    COMPANIES ||--o{ SHIPMENTS : buyer
    COMPANIES ||--o{ SHIPMENTS : supplier
    MATERIALS ||--o{ SHIPMENTS : material
    FACILITIES ||--o{ SHIPMENTS : origin
    FACILITIES ||--o{ SHIPMENTS : destination
    SHIPMENTS ||--|{ SHIPMENT_LEGS : contains
    TRANSPORT_ROUTES ||--o{ SHIPMENT_LEGS : uses

    FACILITIES ||--o{ INVENTORY_SNAPSHOTS : stores_at
    MATERIALS ||--o{ INVENTORY_SNAPSHOTS : inventory_of
    FACILITIES ||--o{ MATERIAL_CONSUMPTION_RECORDS : factory
    MATERIALS ||--o{ MATERIAL_CONSUMPTION_RECORDS : consumed

    SOURCE_REGISTRY ||--o{ SOURCE_SNAPSHOTS : publishes
    SOURCE_REGISTRY ||--o{ SOURCE_RECORDS : identifies
    SOURCE_SNAPSHOTS ||--o{ SOURCE_RECORDS : contains
    SOURCE_REGISTRY ||--o{ DATA_PROVENANCE : origin
    SOURCE_RECORDS ||--o{ DATA_PROVENANCE : evidence
    DATA_PROVENANCE ||--o{ PROVENANCE_INPUTS : output_lineage
    DATA_PROVENANCE ||--o{ PROVENANCE_INPUTS : input_lineage

    DATA_PROVENANCE ||--o{ COMPANIES : provenance
    DATA_PROVENANCE ||--o{ COMPANY_SUPPLIER_RELATIONSHIPS : provenance
    DATA_PROVENANCE ||--o{ SUPPLIER_MATERIAL_OFFERS : provenance
    DATA_PROVENANCE ||--o{ SUPPLIER_ALTERNATIVES : provenance
    DATA_PROVENANCE ||--o{ FACILITY_CAPACITIES : provenance
    DATA_PROVENANCE ||--o{ ROUTE_ALTERNATIVES : provenance
    DATA_PROVENANCE ||--o{ SHIPMENT_LEGS : provenance
    DATA_PROVENANCE ||--o{ FACILITIES : record_provenance
    DATA_PROVENANCE ||--o{ FACILITIES : geometry_provenance
    DATA_PROVENANCE ||--o{ MATERIALS : provenance
    DATA_PROVENANCE ||--o{ TRANSPORT_ROUTES : record_provenance
    DATA_PROVENANCE ||--o{ TRANSPORT_ROUTES : geometry_provenance
    DATA_PROVENANCE ||--o{ SHIPMENTS : provenance
    DATA_PROVENANCE ||--o{ INVENTORY_SNAPSHOTS : provenance
    DATA_PROVENANCE ||--o{ MATERIAL_CONSUMPTION_RECORDS : provenance
    DATA_PROVENANCE ||--o{ SCENARIOS : provenance
    SCENARIOS ||--o{ SHIPMENTS : scenario_context
```

The implementation may add association details and composite foreign keys not fully shown in this conceptual diagram.

---

## 7. Geographical data design

PostGIS is already enabled by the existing Docker initialization script. The application will use GeoAlchemy2 so SQLAlchemy can map spatial columns correctly.

- Facility position: nullable `geometry(Point, 4326)`.
- Route geometry: nullable `geometry(LineString, 4326)`.
- Spatial indexes: GiST indexes on populated geometry columns.
- SRID 4326 stores longitude/latitude coordinates.
- No facility point is assumed to be a terminal gate, berth or entrance.
- Geometry quality and geometry provenance are recorded separately from the business record's provenance.
- Synthetic route lines and assumed location points are visibly labelled as synthetic/assumed.
- Missing geometry stays NULL; it is not replaced with a city centre or guessed point.

GeoAlchemy2 is justified because the application needs to define, read and index PostGIS geometry through SQLAlchemy. It is a focused dependency, not a reason to add a full GIS processing stack in Phase 1.

---

## 8. Key integrity rules and validation

Database constraints will handle rules that can be expressed safely in SQL. Pydantic/service validation and pytest will handle cross-table and ordered-sequence rules.

### Database-level rules

- Stable business codes are unique.
- Company relationships cannot connect a company to itself.
- A route origin and destination must differ.
- Route mode must be one of MARITIME, ROAD or AIR.
- Shipment quantity must be positive.
- Inventory quantities cannot be negative and reserved cannot exceed on-hand.
- Validity and reporting periods must have start <= end.
- Expected arrival cannot precede expected departure.
- Shipment leg sequence numbers are unique per shipment.
- Alternative supplier cannot equal primary supplier.
- Provenance labels and source/approval statuses use controlled values.
- Foreign keys prevent orphan records.
- Required indexes support common joins, status/date queries and spatial filtering.

### Application-level and test rules

- Supplier and material on a shipment must have a matching supplier-material offer.
- Supplier companies must be linked to the buying company.
- All shipment legs must form a continuous path from shipment origin to destination.
- Every shipment leg must use a valid route; the route provides its authoritative transport mode.
- Alternative suppliers must offer the same material and be related to the buyer.
- Alternative routes must connect the same endpoints as the primary route.
- Material quantity units must be dimensionally compatible with the material's base unit.
- Inventory snapshots must reconcile with the explicitly defined synthetic opening/receipt/consumption assumptions.
- Material consumption must reference a factory facility, not an arbitrary facility.
- Every fictional record must use an appropriate synthetic provenance label.
- Chennai Port and Kamarajar Port must remain distinct facility records.
- Unknown, unavailable, valid empty, not applicable and zero must remain distinct.

---

## 9. Initial source-catalogue entries

The source registry may contain catalogue entries for the D4-selected and conditional source roles, using only the metadata established in the research documents.

The initial catalogue should include:
- Open-Meteo Marine;
- Ministry of Ports monthly cargo reports;
- OSM via Geofabrik;
- OurAirports;
- USGS MCS 2026;
- IMF PortWatch;
- IPA berth/anchorage reports;
- IMD Marine Products;
- Reclaim.city;
- AviationWeather.gov;
- GDACS.

The catalogue entries must preserve each source's role and restrictions. For example:
- Open-Meteo is forecast context and non-commercial for the free API.
- Reclaim.city is bus-speed context, never freight speed.
- OurAirports is static reference, not airport operations.
- USGS MCS is an annual mineral benchmark, not India import-dependency data.
- IMF PortWatch and IPA remain conditional pending the recorded rights gates.
- IMD remains blocked pending provider authorization.
- AviationWeather persistence/reuse review remains open.
- GDACS is discovery-only and needs corroboration.

Phase 1 does not call these sources, download their datasets or populate `source_records`. Source registry entries are catalogue metadata only. No `integration_approval_status` will be silently set to production-approved.

---

## 10. Seed-data design

The repeatable seed process will create one fictional manufacturer, VoltEdge Motors, with connected suppliers and synthetic operations.

The seed dataset will cover:
- the six required material groups;
- multiple fictional supplier companies and their supplier sites;
- factories and warehouses;
- separate Chennai Port and Kamarajar Port facility records;
- airport and road-hub facilities for representative air and road examples;
- maritime, road and air route examples;
- shipment records and ordered legs;
- supplier material offers and feasible backup suppliers;
- route alternatives with explicit extra cost/time assumptions;
- inventory snapshots and factory consumption records;
- a small set of hypothetical disruption scenarios;
- source-catalogue entries and provenance records.

All fictional suppliers, transactions, operational quantities, costs, capacities, route geometries and disruption scenarios will be marked synthetic or assumption-based. Any assumed coordinate will have explicit geometry quality/provenance metadata.

The seed command must:
1. use stable codes rather than generated random identities;
2. insert or retrieve records by their stable unique keys;
3. run inside a transaction;
4. create relationships only after their parent records exist;
5. be safe to run repeatedly without duplicate records;
6. never delete existing Docker volumes or reset user data.

---

## 11. Migration and implementation sequence

1. Add the focused GeoAlchemy2 dependency and any required model enums/types.
2. Implement SQLAlchemy models in small domain modules, not one large file.
3. Register all models in `backend/app/models/__init__.py` so Alembic sees the metadata.
4. Create and review the first Alembic migration, including PostGIS geometry columns and indexes.
5. Add Pydantic input/seed schemas and domain validation for cross-table rules.
6. Add the idempotent seed command and synthetic catalogue entries.
7. Add tests for schema constraints, provenance, shipment continuity, inventory and alternatives.
8. Extend CI for the implementation branch while preserving existing lint, tests and frontend build.
9. Update the README with migration, seed and verification commands.

The existing PostgreSQL host port (5433), Docker service port (5432), named volumes, health endpoints and frontend setup remain unchanged unless a verified technical issue requires a change.

---

## 12. Open research items deliberately not solved by Phase 1

Phase 1 will preserve, not conceal, these open points:

- Stage C formal close-out remains pending; D5 is deferred.
- Ministry of Ports alternate-layout 13-label diagnostic remains unresolved.
- PortWatch systematic-use permission remains open.
- IPA recurring retrieval/retention/display permissions remain open.
- IMD current v1 provider authorization remains blocked.
- AviationWeather source-origin and intended storage/display rights require review.
- OSM ODbL attribution/share-alike treatment requires a project-specific decision before distributing adapted data.
- Open-Meteo free use remains non-commercial only.
- Port terminal/gate/approach geometry is not authoritative.
- Freight-truck movement and HGV rules lack a validated real source.
- Flight/cargo operations lack a validated real source.
- India-specific mineral import dependencies lack an authorized real dataset.
- GDACS event impact needs authoritative geometry and corroboration.
- Real-world ground truth for predictive evaluation is not yet available.

These are not database blockers. The schema provides places to represent the evidence and the unresolved status without inventing results.

---

## 13. Phase 1 acceptance checks

The design is accepted for implementation when:
- all required entities and relationships are represented;
- all three mandatory modes are supported;
- a shipment can represent one or several connected route legs;
- source approval, technical status and portfolio role are separate;
- raw evidence can preserve original payload and distinct timestamps;
- every relevant business record has provenance;
- geometry has explicit accuracy/origin semantics;
- alternatives must be feasible, not merely named;
- quantities, units and inventory are validated;
- synthetic data is visibly distinct from real data;
- Chennai Port and Kamarajar Port are separate records;
- the seed process is repeatable;
- migrations, tests and documentation are committed on `phase-3/implementation`.

---

## 14. Research references

The following documents are the controlling research inputs. They remain on the read-only research branch:

1. [D4 Final Source Portfolio and Decision](https://github.com/SiddhanthTA/SupplySentry2/blob/phase-2/source-feasibility/docs/data-sources/stage-d/d4/final-source-portfolio-and-decision.md)
2. [Implementation Handoff Checklist](https://github.com/SiddhanthTA/SupplySentry2/blob/phase-2/source-feasibility/docs/data-sources/stage-d/d4/implementation-handoff-checklist.md)
3. [Stage C Progress Matrix](https://github.com/SiddhanthTA/SupplySentry2/blob/phase-2/source-feasibility/docs/data-sources/stage-c/stage-c-progress-matrix.md)
4. [Comprehensive Stage A–D4 Research Report](https://github.com/SiddhanthTA/SupplySentry2/blob/phase-2/source-feasibility/docs/data-sources/stage-d/final-stage-a-to-d4-research-report.md)


---

## 15. Implementation records

The fictional manufacturer and supplier network from Step 8 is documented in
[VoltEdge Motors and Synthetic Supplier Network](voltedge-synthetic-company-and-suppliers.md).
Facilities, transport routes and operational records from Steps 9 and 10 are
documented in [VoltEdge Facilities, Transport and Operations](voltedge-facilities-transport-and-operations.md).
The full 12-step completion ledger, validation evidence, implementation
boundaries and next-phase gates are recorded in the
[Phase 1 Implementation Close-out](phase-1-implementation-closeout.md).
