# VoltEdge Motors: Facilities, Transport and Operating Dataset

**Implementation steps:** Phase 1, Steps 9 and 10  
**Dataset code:** `VOLTEDGE_OPERATIONS_V1`  
**Seed command:** `python -m app.seeds.seed_all`  
**Implementation branch:** `phase-3/implementation`

## 1. Purpose

Steps 9 and 10 extend the Step 8 VoltEdge manufacturer and supplier network into a repeatable synthetic operating dataset. It creates facility identities, single-mode transport routes, route alternatives, facility capacities, baseline and draft disruption scenarios, shipments with ordered route legs, inventory snapshots and monthly material consumption.

The seed is designed to exercise the relational and PostGIS-ready schema end to end. It is not a simulation engine, live data integration or evidence of real-world supply-chain performance.

## 2. Critical distinction: synthetic data versus real geography

All new records in this dataset are fictional prototype records. Supplier dispatch sites, export gateways, transit durations, capacity assumptions, shipments, inventory balances and consumption figures are invented.

The Phase 2 research found that authoritative terminal, berth, gate and approach geometry was not established. For that reason:

- Chennai Port and Kamarajar Port are represented by separate facility records.
- The Chennai and Kamarajar port nodes have no point coordinates.
- The synthetic supplier sites and generic export gateways have no point coordinates.
- The Chennai airport interface is a synthetic planning node, not a cargo-terminal or operations record.
- All route geometries are NULL. No straight-line or guessed road/sea/air line is presented as a real route.
- Geometry quality and geometry provenance remain NULL when the geometry itself is absent. If an illustrative geometry is added in a later step, it must be explicitly labelled synthetic and carry its own provenance.

The port records preserve the pilot's distinct identities without inventing terminal coordinates. A database row for a port planning node is not a claim that a route, gate, berth or port operation has been observed.

This is consistent with PostGIS's distinction between planar geometry and geodetic geography. The existing application uses SRID 4326 geometry for stored shapes and geography casts for distance calculations in metres. See the [PostGIS data-management documentation](https://postgis.net/docs/using_postgis_dbmanagement.html) and [GeoAlchemy2 geometry type documentation](https://geoalchemy-2.readthedocs.io/en/stable/types.html).

## 3. Facility catalogue

The seed creates 20 facility/planning nodes:

| Facility category | Count | Notes |
|---|---:|---|
| Supplier dispatch sites | 11 | One per fictional supplier; no street address or coordinate |
| Synthetic export gateways | 3 | Two generic export-port nodes and one generic export-airport node |
| Pilot port nodes | 2 | Chennai Port and Kamarajar Port, separate records |
| Chennai airport interface | 1 | Synthetic planning node |
| VoltEdge warehouse | 1 | Synthetic demonstration facility |
| VoltEdge factory | 1 | Synthetic demonstration facility |
| **Total** | **20** | |

VoltEdge owns the synthetic warehouse and factory records. Supplier companies own their corresponding synthetic supplier-site records. Generic transport gateways and pilot reference nodes have no company owner assigned.

The facility names and `region_name` fields explicitly indicate synthetic or planning-node status. No physical supplier site is inferred from a supplier's assigned country code.

## 4. Transport network

The route catalogue contains 16 single-mode route records:

| Transport mode | Route count | Intended role |
|---|---:|---|
| Maritime | 4 | Two baseline overseas gateway-to-Chennai port corridors and two longer alternatives |
| Air | 2 | One baseline export-airport-to-Chennai airport corridor and one alternative |
| Road | 10 | Supplier transfers, port/airport-to-warehouse links, Kamarajar-to-warehouse and internal warehouse-to-factory link |
| **Total** | **16** | |

Every route has an estimated transit duration, but the durations are synthetic planning assumptions. No freight costs, currency values, route capacities, service schedules or route geometries are invented.

Three `route_alternatives` connect the same origin and destination as their respective primary route: two maritime corridor alternatives and one air-cargo duration alternative. Added time is a synthetic difference between the two assumed durations. These are not assertions about Suez, Cape of Good Hope, specific flight paths or available carrier services.

The model retains the transport mode on each route. It does not duplicate a mode on the shipment header. A shipment can therefore use several ordered route legs to represent a multimodal journey.

## 5. Baseline shipments

The dataset contains one baseline shipment for each of the six EV material groups:

| Shipment | Supplier | Material | Quantity (tonnes) | Route pattern |
|---|---|---|---:|---|
| `SHIPMENT_VOLTEDGE_LITHIUM_001` | Asterion Lithium Works | Lithium carbonate | 120 | Road → Maritime → Road |
| `SHIPMENT_VOLTEDGE_NICKEL_001` | Nusantara Nickel Works | Nickel sulphate | 100 | Road → Maritime → Road |
| `SHIPMENT_VOLTEDGE_COBALT_001` | Kaveri Battery Materials | Cobalt sulphate | 35 | Road |
| `SHIPMENT_VOLTEDGE_GRAPHITE_001` | Deccan Graphite Works | Natural graphite anode | 60 | Road |
| `SHIPMENT_VOLTEDGE_COPPER_001` | Copperleaf Conductors | Copper foil | 45 | Road |
| `SHIPMENT_VOLTEDGE_RARE_EARTH_001` | Northstar Magnet Materials | Rare-earth magnet feedstock (aggregate) | 8 | Road → Air → Road |

Each shipment starts at its supplier's synthetic dispatch site and ends at the VoltEdge warehouse. The maritime and air shipments pass through generic synthetic gateways and the corresponding Chennai pilot interface node. The domestic shipments use direct synthetic road abstractions.

All six shipment headers are marked `DELIVERED` and their actual timestamps equal their planned timestamps because this is a deterministic baseline fixture. This does not represent actual cargo movement, tracking or on-time performance. Freight cost is NULL.

The route legs are ordered, numbered from one and checked for endpoint continuity. The first leg starts at the shipment origin, each next leg starts where the previous leg ends, and the final leg reaches the shipment destination.

## 6. Capacity, inventory and consumption

The seed creates seven facility-capacity records:

- one synthetic warehouse storage capacity of 6,000 tonnes;
- six synthetic factory production-capacity assumptions, one per material, expressed in tonnes per month.

The warehouse receives six synthetic inventory snapshots, one per material, at the same fixed month-end timestamp. Both on-hand and reserved quantities are explicitly marked `KNOWN`; reserved quantity never exceeds on-hand quantity. Available inventory can therefore be calculated as on-hand minus reserved. The numbers are fixtures, not measured stock balances.

The factory receives six synthetic material-consumption records for the November 2026 reporting period, one per material. They are not production measurements, customer orders or audited consumption.

The fixed timestamps make reruns deterministic and allow the same records to be identified by stable natural keys. They do not imply that the database contains a continuous time series.

## 7. Scenarios

Four scenario definitions are seeded:

| Scenario code | Type | Status | Purpose |
|---|---|---|---|
| `BASELINE_VOLTEDGE_OPERATIONS` | OTHER | READY | Groups the six synthetic baseline shipments |
| `SCENARIO_CHENNAI_PORT_DELAY` | PORT_DISRUPTION | DRAFT | Future what-if test for a port delay |
| `SCENARIO_CHENNAI_AIR_CARGO_DELAY` | AIR_DISRUPTION | DRAFT | Future what-if test for air-cargo delay |
| `SCENARIO_CHENNAI_ROAD_ACCESS_DELAY` | ROAD_DISRUPTION | DRAFT | Future what-if test for road-access delay |

The three disruption scenarios are definitions only. No disruption event, impact, exposure score, route closure, delay calculation or simulated output is created in Steps 9 and 10. Those functions belong to later agent and simulation work.

## 8. Provenance and data classification

All records created by this seed have explicit provenance:

| Record family | Provenance type |
|---|---|
| Facilities, routes, route alternatives, capacities, inventory, consumption | `SYNTHETIC_ENTITY` |
| Shipments and shipment legs | `SYNTHETIC_SHIPMENT` |
| Scenario definitions | `SYNTHETIC_SCENARIO` |

Each provenance record includes generator name/version, dataset code, record code and explicit `synthetic` / `not_real_world_claim` flags. No source snapshot or source record is created. The seed does not call a provider API or convert any synthetic fixture into real evidence.

## 9. Repeatable seed process

Run from the `backend` directory:

```powershell
python -m app.seeds.seed_all
```

The command runs the source registry, VoltEdge company/material/supplier network and operational dataset seed functions in one database transaction. If a stage fails, the transaction is rolled back as a whole.

Expected operational record counts on an empty database:

| Record family | Count |
|---|---:|
| Facilities | 20 |
| Transport routes | 16 |
| Route alternatives | 3 |
| Facility capacities | 7 |
| Scenarios | 4 |
| Shipments | 6 |
| Shipment legs | 12 |
| Inventory snapshots | 6 |
| Material-consumption records | 6 |
| **Operational records total** | **86** |

The Step 8 VoltEdge seed contributes 49 records (2 units, 6 materials, 12 companies, 11 buyer-supplier relationships, 12 offers and 6 supplier alternatives). The source catalogue contributes 11 metadata records. Thus a clean Phase 1 seed run inserts 146 domain/catalogue records, excluding their associated provenance rows and timestamps.

A second run inserts no duplicate records. Existing records are not overwritten or deleted. If an existing stable facility, route, scenario or shipment code points to a conflicting identity, the seed stops with an error rather than silently replacing it. The seed does not reset the database or Docker volume.

The individual seed functions flush but do not commit. Only the `seed_all` CLI owns the transaction boundary.

## 10. Verification

Automated tests validate:

- all three mandatory transport modes;
- distinct Chennai Port and Kamarajar Port identities;
- explicit absence of unverified facility and route geometry;
- route-alternative endpoint consistency;
- one shipment per material;
- shipment route-leg continuity and correct origin/destination;
- facility capacities, inventory and consumption record counts;
- scenario types and baseline association;
- synthetic provenance classification;
- idempotent reruns and preservation of manual changes.

The PostgreSQL integration test runs in CI with `RUN_DATABASE_MIGRATION_TESTS=1` and rolls back its transaction. No new schema migration is needed because Steps 9 and 10 use the existing Phase 1 tables.

## 11. Explicit non-goals

These steps do not implement:

- real supplier-site discovery or geocoding;
- real port terminal, berth, gate or airport cargo-terminal coordinates;
- route calculation, traffic, HGV legality, flight schedules or vessel tracking;
- source API ingestion or recurring provider collection;
- shipment delay prediction, disruption impact or material exposure scoring;
- agent orchestration, LLM calls, optimization or dashboards.

Those capabilities must be designed and validated separately, with their own data permissions and evidence.
