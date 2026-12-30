# VoltEdge Motors and Synthetic Supplier Network

**Implementation step:** Phase 1, Step 8  
**Dataset code:** `VOLTEDGE_BASELINE_V1`  
**Seed module:** `backend/app/seeds/voltedge_network.py`  
**Command:** `python -m app.seeds.seed_voltedge_network`

## 1. Purpose and status

Step 8 creates the fictional manufacturer **VoltEdge Motors** and a synthetic supplier network for the six material groups in the project scope. It establishes the company identities, supplier relationships, material catalogue, supplier material offers and backup-supplier pairs needed by later operational data.

Every company and every planning value in this dataset is invented for the prototype. The supplier names are not assertions that those businesses exist, are registered in the stated countries, sell the named materials, or have any relationship with VoltEdge Motors. The quantities and lead times are test assumptions, not provider quotes, market estimates, capacity evidence or service-level commitments.

All seeded company, material, relationship, offer and alternative records receive `SYNTHETIC_ENTITY` provenance with generator name `supplysentry_phase1_synthetic_seed`, version `1.0.0`, dataset code `VOLTEDGE_BASELINE_V1` and explicit synthetic flags.

## 2. Dataset composition

| Entity | Count | Purpose |
|---|---:|---|
| Manufacturer | 1 | VoltEdge Motors, India-assigned synthetic prototype company |
| Supplier companies | 11 | Fictional upstream suppliers with assigned country codes |
| Materials | 6 | One material definition for each required material group |
| Units | 2 | Kilogram base unit and metric-tonne conversion unit |
| Buyer-supplier relationships | 11 | One hypothetical baseline relationship per supplier |
| Supplier material offers | 12 | Two fictional offers for each material |
| Supplier alternatives | 6 | One primary/backup supplier pair for each material |

The seed does not create supplier addresses, supplier-site facilities, factories, warehouses, ports, airports, routes, shipments, inventory, consumption, operational scenarios or live source records. Those belong to subsequent implementation steps.

## 3. Fictional company roster

| Company code | Display name | Kind | Assigned country |
|---|---|---|---|
| `VOLTEDGE_MOTORS` | VoltEdge Motors | Manufacturer | IN |
| `ASTERION_LITHIUM_WORKS` | Asterion Lithium Works | Supplier | AU |
| `KAVERI_BATTERY_MATERIALS` | Kaveri Battery Materials | Supplier | IN |
| `NUSANTARA_NICKEL_WORKS` | Nusantara Nickel Works | Supplier | ID |
| `BOREAL_NICKEL_SUPPLY` | Boreal Nickel Supply | Supplier | FI |
| `MERIDIAN_COBALT_MATERIALS` | Meridian Cobalt Materials | Supplier | ZA |
| `DECCAN_GRAPHITE_WORKS` | Deccan Graphite Works | Supplier | IN |
| `ALPINE_ANODE_SUPPLY` | Alpine Anode Supply | Supplier | CA |
| `COPPERLEAF_CONDUCTORS` | Copperleaf Conductors | Supplier | IN |
| `PACIFIC_COPPER_FOILS` | Pacific Copper Foils | Supplier | JP |
| `NORTHSTAR_MAGNET_MATERIALS` | Northstar Magnet Materials | Supplier | JP |
| `RHINE_MAGNET_MATERIALS` | Rhine Magnet Materials | Supplier | DE |

Country codes are synthetic dataset assignments. They do not represent verified incorporation, factory location, mine origin or material origin.

## 4. Material catalogue and supplier coverage

All six material records use kilograms as their canonical base unit. The metric-tonne unit converts to 1,000 kilograms. This gives offer quantities a readable scale without changing the material's base-unit definition.

| Material code | Material name | Material group |
|---|---|---|
| `LITHIUM_CARBONATE` | Lithium carbonate | LITHIUM |
| `NICKEL_SULPHATE` | Nickel sulphate | NICKEL |
| `COBALT_SULPHATE` | Cobalt sulphate | COBALT |
| `NATURAL_GRAPHITE_ANODE` | Natural graphite anode material | NATURAL_GRAPHITE |
| `COPPER_FOIL` | Copper foil | COPPER |
| `RARE_EARTH_MAGNET_FEEDSTOCK` | Rare-earth magnet feedstock (aggregate) | RARE_EARTHS |

The rare-earth material is deliberately group-level. It does not invent element-level quantities or a particular magnet chemistry. Material names are representative prototype labels, not full technical specifications or approved purchasing grades.

| Material | Primary supplier in the fictional baseline | Backup supplier in the fictional baseline |
|---|---|---|
| Lithium carbonate | Asterion Lithium Works | Kaveri Battery Materials |
| Nickel sulphate | Nusantara Nickel Works | Boreal Nickel Supply |
| Cobalt sulphate | Kaveri Battery Materials | Meridian Cobalt Materials |
| Natural graphite anode material | Deccan Graphite Works | Alpine Anode Supply |
| Copper foil | Copperleaf Conductors | Pacific Copper Foils |
| Rare-earth magnet feedstock (aggregate) | Northstar Magnet Materials | Rhine Magnet Materials |

The labels “primary” and “backup” establish roles within this invented baseline only. They are not procurement recommendations or a ranking of real suppliers.

## 5. Synthetic offer assumptions

Each offer has a monthly capacity assumption, a lead-time assumption and a minimum-order assumption. All quantities use metric tonnes. Prices and currencies are intentionally left NULL because this step has no defensible basis for constructing commercial price data.

| Offer code | Supplier | Material | Capacity (tonnes/month) | Lead time (days) | Minimum order (tonnes) |
|---|---|---|---:|---:|---:|
| `OFFER_LITHIUM_ASTERION` | Asterion | Lithium carbonate | 1,800 | 21 | 25 |
| `OFFER_LITHIUM_KAVERI` | Kaveri | Lithium carbonate | 950 | 27 | 10 |
| `OFFER_NICKEL_NUSANTARA` | Nusantara | Nickel sulphate | 2,400 | 24 | 30 |
| `OFFER_NICKEL_BOREAL` | Boreal | Nickel sulphate | 1,250 | 30 | 15 |
| `OFFER_COBALT_KAVERI` | Kaveri | Cobalt sulphate | 650 | 26 | 10 |
| `OFFER_COBALT_MERIDIAN` | Meridian | Cobalt sulphate | 420 | 34 | 8 |
| `OFFER_GRAPHITE_DECCAN` | Deccan | Natural graphite anode material | 1,500 | 18 | 20 |
| `OFFER_GRAPHITE_ALPINE` | Alpine | Natural graphite anode material | 900 | 29 | 12 |
| `OFFER_COPPER_COPPERLEAF` | Copperleaf | Copper foil | 3,200 | 16 | 40 |
| `OFFER_COPPER_PACIFIC` | Pacific | Copper foil | 2,100 | 22 | 25 |
| `OFFER_RARE_EARTH_NORTHSTAR` | Northstar | Rare-earth magnet feedstock | 180 | 35 | 5 |
| `OFFER_RARE_EARTH_RHINE` | Rhine | Rare-earth magnet feedstock | 120 | 42 | 3 |

These numbers are intentionally synthetic fixtures. Do not use them as estimates of real global supplier capacity, actual lead times, market availability, import dependency, demand or financial exposure. Any future realism exercise must replace or separately validate these assumptions, preserving their provenance.

The six alternative records contain only an incremental lead-time assumption, calculated as the backup offer's assumed lead time minus the primary offer's assumed lead time. Added cost is NULL because a cost comparison requires a defined comparison quantity and a grounded price basis.

## 6. Relationship status and data meaning

The buyer-supplier relationships are inserted with status `ACTIVE` only to make the fictional baseline network usable by later prototype workflows. Their notes and provenance explicitly state that they do not represent real contracts or verified business relationships.

The offer's `is_active` field likewise means active inside the synthetic baseline, not commercially available from a real business. The seed intentionally does not update an existing record when rerun. This protects later manual review or test changes from being silently reset.

## 7. Repeatable seed behaviour

Run from the `backend` directory:

```powershell
python -m app.seeds.seed_voltedge_network
```

On a new database, the expected insertion totals are:

- 2 units;
- 6 materials;
- 12 companies (1 manufacturer and 11 suppliers);
- 11 buyer-supplier relationships;
- 12 material offers;
- 6 supplier alternatives.

On a later run, all of those records should be reported as already present. The seeder uses stable codes for units, materials, companies and offers, and natural unique-key combinations for relationships and alternatives. Existing rows are not overwritten. If a stable company, unit or material code is already occupied by a conflicting identity definition, the seeder stops with a descriptive error instead of silently replacing it.

The function flushes rows but does not commit. The CLI wraps the operation in one database transaction. It does not make network requests, modify source-catalogue review status, create provider snapshots or source records, delete rows, or reset Docker volumes.

## 8. Verification

The automated tests check:

- one manufacturer and eleven supplier definitions;
- all six material groups;
- exactly two offers per material;
- valid primary/backup offers for each material;
- stable identity and relationship links;
- correct kilogram/tonne conversion;
- synthetic provenance for every inserted company, material, relationship, offer and alternative;
- idempotent reruns;
- preservation of manual changes to an existing relationship and offer.

The database integration test runs in the existing PostgreSQL CI service when `RUN_DATABASE_MIGRATION_TESTS=1`. It rolls back its transaction. No new database migration is required for Step 8.

## 9. Relationship to subsequent implementation

Steps 9 and 10 are now implemented and documented in
[VoltEdge Facilities, Transport and Operations](voltedge-facilities-transport-and-operations.md).
That implementation adds synthetic planning nodes and operational records
without guessing supplier-site addresses, facility coordinates or route
geometries. Chennai Port and Kamarajar Port remain separate facility records.
All generated operational records carry explicit synthetic provenance.

The combined Phase 1 completion state and the remaining real-world data gaps
are recorded in the [Phase 1 Implementation Close-out](phase-1-implementation-closeout.md).
