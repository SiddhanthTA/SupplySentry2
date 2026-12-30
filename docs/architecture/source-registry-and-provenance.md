# Source registry and provenance implementation

## 1. Purpose

This document records the Phase 1 source catalogue and the application rules for data provenance. It implements the D4 research handoff without calling a provider, downloading source data or approving production integration.

The D4 evidence cut-off is 27 December 2026. The catalogue records that decision snapshot; it is not a live terms monitor. Provider terms, endpoint status and permissions must be rechecked before a later integration.

## 2. Source registry semantics

Each source row separates four different questions:

- **Portfolio disposition:** whether D4 selected, conditionally retained or otherwise classified the source.
- **Access state:** whether the source is publicly accessible or needs provider authorization/authentication.
- **Technical state:** what the bounded Stage C endpoint/file and parser evidence established.
- **Integration approval:** whether this project has reviewed and approved the exact intended integration.

A technically passed sample does not approve recurring collection, storage, analysis, agent use, dashboard display, redistribution or commercial deployment. Every source inserted by the initial catalogue starts with integration approval `NOT_REVIEWED`. The IMD entry is explicitly `PROVIDER_APPROVAL_REQUIRED` and technically `BLOCKED` because the live v1 endpoints were not tested.

The catalogue seeder makes no HTTP requests. On first run it creates the D4 entries. On later runs it updates descriptive catalogue fields but preserves dynamic portfolio/access/technical/approval states and the last-reviewed timestamp. It never deletes catalogue rows or snapshots.

## 3. Initial D4 catalogue

The seeder creates these eleven source rows:

| Stable code | Source | D4 disposition | Access | Bounded technical state | Role |
|---|---|---|---|---|---|
| `IMF_PORTWATCH` | IMF PortWatch | Conditional | Public | Passed | Weekly-updated daily AIS-derived aggregate port activity/trade context; not vessel tracking |
| `OPEN_METEO_MARINE` | Open-Meteo Marine | Selected | Public | Passed | Hourly wave/swell/current forecast context; non-commercial free API and CC BY 4.0 attribution |
| `IMD_MARINE_PRODUCTS` | IMD Marine Products | Conditional | Provider approval required | Blocked | Official Indian warnings/bulletins; live v1 access not tested |
| `OSM_GEOFABRIK_SOUTHERN_ZONE` | OSM via Geofabrik | Selected | Public | Passed | Static road-network reference; ODbL review required |
| `RECLAIM_CITY_BUS_SPEED` | Reclaim.city | Selected, optional | Public | Passed | MTC bus-speed context only; never truck speed/HGV legality |
| `AVIATIONWEATHER_GOV` | AviationWeather.gov | Conditional | Public | Passed | METAR/TAF weather context only; reuse review open |
| `GDACS` | GDACS | Conditional | Public | Passed | Candidate hazard discovery, with pagination, uncertainty and corroboration limits |
| `IPA_VESSEL_POSITION_REPORTS` | IPA berth/anchorage reports | Conditional | Public | Passed | Dated aggregate port snapshots, not vessel identities/tracks |
| `MINISTRY_PORTS_MONTHLY_CARGO` | Ministry of Ports monthly cargo | Selected | Public | Passed | Periodic port-level monthly cargo baseline, not real-time activity |
| `OURAIRPORTS` | OurAirports | Selected | Public | Passed | Static airport and landing-surface reference, not airport operations |
| `USGS_MCS_2026` | USGS MCS 2026 CSV release | Selected | Public | Passed | Annual production/reserve benchmark for six material groups |

TomTom was deselected in the research decision and is not seeded. Mappls and ArcGIS remain road-traffic alternatives, not members of the final initial source portfolio. UN/LOCODE, NGA WPI, UN Comtrade, UKMTO, NGA MSI, FlightAware/Cirium and Copernicus Marine are not promoted into this initial catalogue.

The D4 report's pilot identifiers are preserved where important: IMF PortWatch Chennai `port235` and Kamarajar `port534`. These are provider identifiers, not terminal-level identities. The two ports remain separate.

## 4. Provider-specific semantics and restrictions

- **Open-Meteo Marine:** forecast context, not observations, port closure, vessel delay or navigation-safety status. Free API use is non-commercial and requires CC BY 4.0 attribution, licence link and change indication. The cross-run forecast refresh comparison remained open at the evidence cut-off.
- **Ministry of Ports monthly cargo:** monthly aggregate benchmark. The 13-label alternate-layout parser diagnostic remained unresolved. All-port commodity totals must not be turned into port-by-material values.
- **IMF PortWatch:** weekly-updated daily AIS-derived estimates. Written clarification for systematic retrieval, storage and derivatives/display remained open.
- **IPA reports:** berth/anchorage aggregate snapshots and remarks. Recurring automation, retention, display and third-party content permissions remained open.
- **IMD Marine Products:** no live v1 request; the provider authorization gate must be resolved before any request.
- **OSM/Geofabrik:** static road reference. Sparse HGV/access tagging means missing tags are unknown, not unrestricted. ODbL treatment must be reviewed for the actual distributed database.
- **Reclaim.city:** optional MTC bus-speed context only. Its measurements do not represent freight truck speeds; police-alert rights are separate.
- **OurAirports:** public-domain airport/landing-surface reference with no accuracy/fitness warranty. VOVZ and VOVI are separate facilities.
- **AviationWeather.gov:** METAR observation and TAF forecast only. Weather is not flight delay, cancellation, diversion or cargo status; mixed-origin persistence/reuse rights need review.
- **GDACS:** candidate hazard discovery only. The tested pages reached the 100-record cap, the point is not an impact footprint, timestamps were timezone-naive, and authoritative corroboration is required.
- **USGS MCS 2026:** annual benchmark, not India import dependency. Preserve W, NA, dash and blank as distinct states; rare-earth data are group-level. Data release DOI: `10.5066/P1WKQ63T`.

## 5. Provenance labels

The project uses these existing controlled labels:

| Label | Use |
|---|---|
| `REAL_OBSERVED` | A named source record containing an actual observation |
| `REAL_FORECAST` | A named source record containing a forecast |
| `REAL_ALERT` | A named source record containing an alert/warning |
| `STATIC_REFERENCE` | A named source record from a static reference layer |
| `HISTORICAL_BENCHMARK` | A named source record from a delayed/monthly/annual benchmark |
| `SYNTHETIC_ENTITY` | Fictional companies, suppliers, factories, warehouses, materials or assets |
| `SYNTHETIC_SHIPMENT` | Fictional orders, shipments and movement legs |
| `SYNTHETIC_SCENARIO` | Hypothetical disruptions and scenario inputs |
| `USER_ASSUMPTION` | Explicit, user-supplied assumption |
| `SIMULATED_OUTPUT` | Output calculated by the simulation engine |
| `MODEL_ESTIMATE` | Model output that is neither an observation nor simulation ground truth |

Real evidence labels require both `source_id` and `source_record_id`, and the helper verifies that the record belongs to that source. Synthetic, assumed and derived records cannot directly point to a provider record; their evidence is linked through `provenance_inputs`. Synthetic and generated outputs require generator name and version. User assumptions require an explicit assumption payload or note. Generated timestamps are timezone-aware.

## 6. Provenance lineage

Lineage direction is **output → input**. For example, a simulated disruption impact points to the scenario assumption, the source event evidence and the relevant business/network inputs that contributed to it.

`link_provenance_input`:
- checks both provenance records exist;
- rejects self-links;
- returns an existing role-specific link on repeat calls;
- rejects lineage cycles;
- leaves transaction commit/rollback to the caller.

The database already enforces foreign keys, a unique output/input/role key and direct self-link prevention. The service adds semantic checks and cycle prevention at application level.

## 7. Seed and verification

Run from the `backend` directory:

```powershell
python -m alembic current
python -m app.seeds.seed_source_registry
python -m app.seeds.seed_source_registry
```

The second seed should report zero inserts and zero updates when no catalogue description has changed. Dynamic review states remain unchanged on repeated runs.

No network call is made by this command. It only inserts/updates `source_registry` metadata. It does not create `source_snapshots`, `source_records`, `data_provenance` or `provenance_inputs` for any real provider until actual evidence is lawfully collected in a later integration step.

Run the full suite with PostgreSQL/PostGIS integration checks enabled:

```powershell
$env:RUN_DATABASE_MIGRATION_TESTS = "1"
$env:TEST_DATABASE_URL = "<development/test database URL>"
python -m pytest -q
```

The tests verify the D4 catalogue, idempotent seeding, preservation of manual review decisions, real-source record matching, synthetic/assumption rules and acyclic provenance inputs.
