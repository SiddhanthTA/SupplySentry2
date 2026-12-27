# D3 Addendum — Synthetic Data Augmentation for Evidence Gaps

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Branch:** phase-2/source-feasibility  
**Evidence basis:** D2-A through D2-D and D3 combination/gap analysis  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Purpose:** Define how explicitly synthetic sample datasets can demonstrate missing source fields and end-to-end workflows without misrepresenting fabricated values as observed facts.

## 1. Decision and boundary

SupplySentry2 may use **synthetic datasets** to demonstrate how the system would work if a future customer, data provider or partner supplied the required fields. This is a valid prototype and integration-contract strategy when real data is unavailable, access is restricted, or a provider does not expose the needed operational signal.

This addendum adopts the following distinction:

- **Real-source evidence:** data actually retrieved from a named source and retained with its original provenance, timestamp semantics, licence and limitations.
- **Synthetic scenario data:** fabricated records created by the project for controlled demonstrations, pipeline tests, scenario analysis and interface/model integration.
- **Derived data:** values calculated from real or synthetic inputs. The lineage of every derived value must identify which input class it used.

Synthetic records are **not** evidence that an event occurred, a provider supplies a field, a route is truck-legal, an airport was disrupted, a supplier ships a material to India, or a model predicts real events accurately. They cannot close Stage C access/coverage gaps, resolve licensing, or turn a conditional source into a validated real source.

The purpose is to prove the **data contract and system behaviour**, not to fabricate source validation. D3 remains a comparison and gap-analysis milestone. This document does not implement connectors, create production datasets, authorize source use, close Stage C or make the D4 portfolio selection.

## 2. Synthetic-data governance rules

Every synthetic dataset and record must carry explicit provenance. At minimum:

| Field | Requirement |
|---|---|
| `record_origin` | Literal value `SYNTHETIC` |
| `dataset_id` | Stable identifier, e.g. `SYN-ROAD-FREIGHT-001` |
| `scenario_id` | Scenario grouping, e.g. `CHN-PORT-APPROACH-QUEUE-01` |
| `generated_at` | When the project generated the record, stored as an offset-aware timestamp |
| `valid_time_start` / `valid_time_end` | Scenario period represented, not confused with generation time |
| `generation_method` | Rule-based, hand-authored, seeded simulation, or other documented method |
| `assumption_set_version` | Version of assumptions used to generate the values |
| `is_observed` | Always `false` for synthetic records |
| `source_provider` | Null or `project_synthetic_generator`, never a real provider falsely attributed |
| `notes` | Plain-language statement that values are fabricated and what they demonstrate |

Additional rules:

1. Keep synthetic and real records distinguishable at the database, API, UI, export and model-evaluation levels. Do not rely on a note in a report alone.
2. Never label synthetic records as coming from OSM, Reclaim.city, AviationWeather.gov, GDACS, USGS, UN/LOCODE, an airport, a port authority or a customs authority.
3. Do not silently fill missing fields in real records with fabricated values. Store synthetic augmentation as a separate linked record or dataset.
4. Use unmistakable synthetic identifiers. Do not create fake real-world flight numbers, vessel identities, company identities, customs declarations or official incident IDs.
5. If real location names or codes are used to make a scenario understandable, mark the event, geometry, movement, quantities and operational attributes as synthetic. A real place name does not make a scenario factual.
6. Keep synthetic scenarios out of real-world source freshness statistics, provider coverage calculations, incident counts and model performance claims.
7. Do not train a final predictive model on synthetic labels and then present its test metrics as real-world predictive performance. Synthetic-only testing is functional validation, not external validation.
8. If synthetic data is later mixed with real data for development, preserve an immutable origin field and report results separately by origin.
9. Prefer deterministic generation with a recorded seed and versioned assumptions so test runs are reproducible.
10. Use plausible ranges only as engineering test values, not as claims about actual traffic, cargo volumes, delays, risk probabilities or supplier shares.

## 3. Road: freight movement, restrictions and port access

### 3.1 What real evidence can be used

- **OSM/Geofabrik:** real static road geometry and road tags from the tested extract. This can provide network topology and candidate road-segment references, subject to ODbL obligations and incomplete HGV/access tagging.
- **Reclaim.city:** real MTC bus-speed observations and its seven-day typical bus profile for the measured roads. This is bus movement context only. It must not be relabelled as truck traffic or used as a truck-speed calibration target.
- **Mappls World Traffic:** remains deferred on the tested evidence because its sampled values lacked stable segment identity and item timestamps, and the tested response did not establish a persistence basis.

### 3.2 What is missing

The tested sources do not provide verified freight-truck speeds, truck travel times, truck trajectories, HGV-legal access, truck-specific incidents, freight queue lengths, or verified port-gate-to-road connectivity. Kamarajar bus coverage is weak. OSM road presence alone does not establish that a heavy vehicle may legally use a road.

### 3.3 Proposed synthetic datasets

| Dataset | Purpose | Required fields (minimum) |
|---|---|---|
| `synthetic_road_freight_observations` | Demonstrate freight movement ingestion and time-series analysis | `scenario_id`, `vehicle_token`, `vehicle_class`, `road_segment_ref`, `observed_at`, `speed_kph`, `travel_time_seconds`, `direction`, `load_band`, `record_origin` |
| `synthetic_hgv_access_rules` | Demonstrate restriction-aware route evaluation | `rule_id`, `road_segment_ref`, `vehicle_class`, `access_status`, `restriction_type`, `valid_from`, `valid_to`, `evidence_status`, `record_origin` |
| `synthetic_freight_road_incidents` | Demonstrate incident ingestion and severity handling | `scenario_event_id`, `event_type`, `road_segment_ref`, `start_time`, `end_time`, `severity`, `affected_direction`, `estimated_delay_minutes`, `status`, `record_origin` |
| `synthetic_port_access_assets` | Demonstrate gate/terminal/approach-road relationships | `asset_id`, `asset_type`, `port_scope`, `geometry_ref`, `connected_segment_refs`, `verification_status`, `record_origin` |

**Illustrative synthetic record (not a real observation):**

```json
{
  "dataset_id": "SYN-ROAD-FREIGHT-001",
  "scenario_id": "CHN-PORT-APPROACH-QUEUE-01",
  "record_origin": "SYNTHETIC",
  "is_observed": false,
  "vehicle_token": "SYN-TRUCK-0007",
  "vehicle_class": "heavy_goods_vehicle",
  "road_segment_ref": "SYN-SEGMENT-CHN-0042",
  "observed_at": "2026-12-27T09:15:00+05:30",
  "speed_kph": 12.5,
  "travel_time_seconds": 480,
  "load_band": "loaded",
  "generation_method": "rule_based_scenario",
  "assumption_set_version": "road-scenario-v1"
}
```

The segment reference above is deliberately synthetic. If a test uses an actual OSM way ID, the record must state that only the base geometry reference is real; the truck movement and speed remain fabricated. Do not assert the road is HGV-legal unless independently verified.

### 3.4 What this demonstrates and what remains unresolved

Synthetic records can demonstrate time-window aggregation, speed thresholds, congestion scenarios, incident correlation, missing-data handling, road-segment joins and a future provider API contract. They do **not** demonstrate real freight congestion, legal HGV routing, actual gate connectivity, truck-speed coverage or Kamarajar operational conditions.

A future real provider/customer would need to supply stable segment or coordinate references, vehicle class, observation timestamp and timezone, speed/travel-time semantics, direction, coverage metadata, quality flags, retention rights and (for restrictions) authoritative rule source, jurisdiction and validity period.

## 4. Air: airport operations and cargo disruption

### 4.1 What real evidence can be used

- **OurAirports:** real static airport identity, codes, coordinates and landing-surface reference data. It is not an operational status source.
- **AviationWeather.gov:** tested real METAR observations and TAF forecasts for six selected airports. Weather context only; its reuse rights for the intended persistence/derived/display workflow remain unresolved.

### 4.2 What is missing

No tested source supplies flight arrivals/departures, delays, cancellations, diversions, airline/flight status, runway closure, NOTAM-derived operational restrictions, ground handling disruption, cargo terminal status or air-cargo throughput. Weather must not be converted directly into an assertion that flights were delayed or cargo was disrupted.

### 4.3 Proposed synthetic datasets

| Dataset | Purpose | Required fields (minimum) |
|---|---|---|
| `synthetic_flight_operations` | Demonstrate arrival/departure and disruption state processing | `scenario_flight_id`, `airport_ref`, `movement_type`, `scheduled_time`, `estimated_time`, `actual_time`, `status`, `delay_minutes`, `diversion_airport_ref`, `record_origin` |
| `synthetic_air_cargo_operations` | Demonstrate cargo flow and handling disruption | `scenario_cargo_id`, `airport_ref`, `cargo_category`, `planned_weight_kg`, `handled_weight_kg`, `handling_status`, `backlog_weight_kg`, `event_time`, `record_origin` |
| `synthetic_airport_operational_events` | Demonstrate runway/terminal/ground-handling events | `scenario_event_id`, `airport_ref`, `event_type`, `severity`, `start_time`, `end_time`, `affected_operation`, `status`, `record_origin` |

**Illustrative synthetic record (not a real flight):**

```json
{
  "dataset_id": "SYN-AIR-OPS-001",
  "scenario_id": "VOMM-CARGO-HANDLING-SLOWDOWN-01",
  "record_origin": "SYNTHETIC",
  "is_observed": false,
  "scenario_flight_id": "SYN-FLIGHT-00031",
  "airport_ref": "VOMM",
  "movement_type": "arrival",
  "scheduled_time": "2026-12-27T10:00:00+05:30",
  "estimated_time": "2026-12-27T10:42:00+05:30",
  "status": "scenario_delayed",
  "delay_minutes": 42,
  "generation_method": "hand_authored_scenario",
  "assumption_set_version": "air-ops-v1"
}
```

VOMM is a real airport identifier used only to anchor the demonstration to a known airport reference. The flight ID, delay and event are fabricated. Do not use a real airline name or imply that a real flight was delayed.

### 4.4 What this demonstrates and what remains unresolved

Synthetic records can demonstrate airport-level event timelines, cargo backlog calculations, delay classification, weather-to-operations scenario logic and integration contracts for a future aviation data provider. They cannot prove actual flight status, air-cargo disruption, operational airport coverage or that a weather observation caused a delay.

A future real provider/customer would need stable airport and flight identifiers, scheduled/estimated/actual timestamps, status definitions, delay/cancellation/diversion reasons, cargo handling metrics, event validity, source update cadence, historical depth and commercial reuse permission.

## 5. Minerals: India import dependency and supplier exposure

### 5.1 What real evidence can be used

- **USGS MCS 2026:** hash-verified and parsed annual production/reserves context for lithium, nickel, cobalt, natural graphite, copper and rare earths. The data release is CC0 1.0. It is an annual structural benchmark, not current Indian import dependence.
- **Ministry of Ports:** real monthly port-level total cargo and broad all-major-port commodity aggregates. The commodity table does not provide a port-by-target-mineral breakdown.
- **IMF PortWatch:** real aggregate port activity estimates, but no material-level shipment classification in the tested data.
- **UN Comtrade:** not available for live automated use under the reviewed permission gate. No India import figures should be fabricated and then presented as Comtrade evidence.

### 5.2 What is missing

The current evidence does not establish India's import quantities by target mineral and partner country, supplier concentration, shipment/port linkage, company/supplier relationships, material-specific cargo at Chennai/Kamarajar, or current mine/refinery disruption exposure. USGS world production/reserves cannot be used as a substitute for India's trade profile. Rare-earth group-level values do not establish individual Nd/Pr/Dy/Tb supply.

### 5.3 Proposed synthetic datasets

| Dataset | Purpose | Required fields (minimum) |
|---|---|---|
| `synthetic_mineral_import_flows` | Demonstrate country/material/port import flow analysis | `scenario_shipment_id`, `material_code`, `material_name`, `origin_country`, `destination_country`, `destination_port_ref`, `quantity`, `unit`, `period_start`, `period_end`, `record_origin` |
| `synthetic_supplier_dependencies` | Demonstrate concentration and dependency calculations | `scenario_supplier_id`, `material_code`, `supplier_country`, `share_percent`, `dependency_period`, `confidence_class`, `record_origin` |
| `synthetic_material_disruption_events` | Demonstrate material-specific supply disruption scenarios | `scenario_event_id`, `material_code`, `affected_country_or_region`, `event_type`, `start_time`, `severity`, `estimated_supply_impact_percent`, `record_origin` |

**Illustrative synthetic record (not a customs/trade statistic):**

```json
{
  "dataset_id": "SYN-MINERAL-FLOW-001",
  "scenario_id": "LITHIUM-SUPPLIER-DISRUPTION-01",
  "record_origin": "SYNTHETIC",
  "is_observed": false,
  "scenario_shipment_id": "SYN-SHIP-00018",
  "material_code": "LITHIUM",
  "material_name": "Lithium-bearing material",
  "origin_country": "SYNTHETIC_ORIGIN_A",
  "destination_country": "IN",
  "destination_port_ref": "SYN-PORT-CHENNAI-01",
  "quantity": 1200,
  "unit": "tonnes",
  "period_start": "2026-10-01",
  "period_end": "2026-10-31",
  "generation_method": "seeded_scenario",
  "assumption_set_version": "mineral-dependency-v1"
}
```

The origin and port identifiers are intentionally synthetic. The quantity is a test value and must not be interpreted as an Indian import statistic. If a later scenario uses a real country or real port identifier for demonstrative joins, the trade quantity, supplier relationship and shipment record must remain marked synthetic.

### 5.4 What this demonstrates and what remains unresolved

Synthetic records can demonstrate material taxonomy, partner concentration, dependency scoring, shipment-to-port joins, scenario propagation and how USGS annual context might sit beside trade-flow data. They cannot establish actual Indian import dependence, actual supplier shares, customs volumes, critical-mineral cargo at a specific port or a real disruption.

A future real provider/customer would need authorized trade records with commodity classification, partner country, quantity and unit, reporting period, re-export treatment, revisions, port/shipment linkage where available, supplier identity or a defensible proxy, and clear rights for storage and derived commercial use. HS-to-material mapping must be versioned and reviewed; one HS code should not be assumed to map cleanly to one mineral without checking product composition.

## 6. Cross-source: hazard impact, asset identity and outcome labels

### 6.1 What real evidence can be used

- **GDACS:** candidate hazard-event discovery. The tested two-page sample contained 200 records, both pages at the 100-record cap, with no pilot-proximate point/vertex matches. The sample is not exhaustive and its point geometry is not an impact footprint.
- **UN/LOCODE:** conditional location-code and alias reference. The tested pilot rows contain missing coordinates, area-level semantics, duplicate/change rows and status caveats; file-specific reuse terms remain unresolved.
- **OSM and OurAirports:** real reference geometry/identity within their documented limits.
- **Other real mode sources:** retain native timestamps and measurement semantics. Do not invent a common operational status from unlike source fields.

### 6.2 What is missing

The project lacks verified hazard footprints linked to assets and routes, authoritative port/terminal/gate geometries, a complete location crosswalk, validated event-to-asset impact labels and a ground-truth disruption dataset. A GDACS point near a location does not prove that the location was affected. A UN/LOCODE area code does not locate a specific terminal or gate.

### 6.3 Proposed synthetic datasets

| Dataset | Purpose | Required fields (minimum) |
|---|---|---|
| `synthetic_hazard_scenarios` | Demonstrate hazard event ingestion and lifecycle | `scenario_event_id`, `hazard_type`, `geometry`, `start_time`, `end_time`, `severity_class`, `scenario_source`, `record_origin` |
| `synthetic_asset_registry` | Demonstrate common asset identity across modes | `asset_id`, `asset_type`, `display_name`, `mode`, `location_ref`, `geometry`, `alias_list`, `verification_status`, `record_origin` |
| `synthetic_event_asset_impacts` | Demonstrate spatial/temporal exposure joins | `scenario_event_id`, `asset_id`, `impact_type`, `impact_level`, `intersection_method`, `impact_start`, `impact_end`, `confidence_class`, `record_origin` |
| `synthetic_disruption_outcomes` | Demonstrate labelled evaluation and explainability | `scenario_outcome_id`, `asset_or_route_ref`, `outcome_type`, `outcome_start`, `outcome_end`, `observed_effect`, `label_origin`, `record_origin` |
| `synthetic_location_crosswalk` | Demonstrate code/alias normalization without asserting official equivalence | `alias_value`, `candidate_asset_id`, `match_method`, `match_status`, `review_note`, `record_origin` |

**Illustrative synthetic event-to-asset link (not a real disaster impact):**

```json
{
  "dataset_id": "SYN-CROSS-IMPACT-001",
  "scenario_id": "CHN-COASTAL-HAZARD-IMPACT-01",
  "record_origin": "SYNTHETIC",
  "is_observed": false,
  "scenario_event_id": "SYN-HAZARD-0004",
  "asset_id": "SYN-ASSET-CHN-PORT-APPROACH-01",
  "impact_type": "access_disruption_scenario",
  "impact_level": "moderate",
  "intersection_method": "synthetic_scenario_geometry",
  "impact_start": "2026-12-27T06:00:00+05:30",
  "impact_end": "2026-12-27T12:00:00+05:30",
  "confidence_class": "scenario_assumption",
  "generation_method": "hand_authored_scenario",
  "assumption_set_version": "cross-impact-v1"
}
```

The event geometry and asset geometry in this example are simulated. It is not a claim that a coastal hazard affected Chennai or its port approach on that date.

### 6.4 What this demonstrates and what remains unresolved

Synthetic scenarios can demonstrate geometry intersection, time-window matching, asset exposure graphs, source corroboration workflows, impact propagation and event outcome labelling. They cannot validate real hazard footprints, official warnings, actual asset damage, terminal coordinates, real-world impact probability or predictive accuracy.

A future real provider/customer would need authoritative event geometry and validity, source authority and verification status, precise asset/gate/terminal geometry, stable identifiers, impact observations, event/outcome timestamps, and permission for spatial processing and derived outputs.

## 7. Recommended source-plus-synthetic operating pattern

| Domain | Real data retained for what it proves | Synthetic augmentation for what it demonstrates | Do not claim |
|---|---|---|---|
| Road | OSM network reference; Reclaim MTC bus-speed context | Truck observations, HGV rules, freight incidents, gate links | Real truck speeds, legal access or actual port queues |
| Air | OurAirports facility reference; AviationWeather METAR/TAF | Flight status, delay, cancellation, cargo backlog and airport operational events | Actual flight/cargo disruption or weather-caused delay |
| Minerals | USGS annual production/reserves; broad Ministry/PortWatch context | India import flows, supplier shares, shipment-port links and material disruptions | Actual India import dependence or mineral cargo at a named port |
| Cross-source | GDACS candidate alerts; OSM/OurAirports reference; conditional UN/LOCODE aliases | Hazard footprints, asset impacts, crosswalk test records and outcome labels | Actual hazard impact, official asset geometry or validated predictive performance |

A recommended demonstration should show both data paths side by side:

1. **Observed path:** only real records from tested/authorized sources, with their actual limitations.
2. **Scenario path:** synthetic records with an unmistakable `SYNTHETIC` origin label.
3. **Combined workflow:** the same processing contract can accept both paths, but every output carries lineage describing whether its evidence was observed, synthetic or mixed.
4. **Evaluation:** functional tests can use synthetic data. Real-world accuracy evaluation must use independent real outcomes and a separately held-out real test set.

## 8. Minimum acceptance tests for future synthetic datasets

Before a synthetic dataset is used in a demonstration, test that:

- Synthetic origin and scenario identifiers are mandatory and cannot be dropped during ingestion.
- Synthetic records cannot be mistaken for provider records in the UI, API responses, exports or logs.
- Required fields, units, enums, coordinate reference systems and timestamp offsets are validated.
- Missing, unknown, not-applicable and zero values remain distinct.
- Duplicate generation is deterministic for a fixed seed and assumption-set version.
- Cross-domain joins preserve the provenance of both sides of the join.
- A mixed real/synthetic risk result is visibly marked as mixed evidence.
- Real-source coverage, freshness and model-performance reports exclude synthetic rows unless explicitly reporting a separate synthetic test.
- Scenario labels are not leaked into a real-world evaluation split.
- The system can reject impossible or contradictory scenario records and explain the validation failure.

## 9. Impact on the D3 gap register

Synthetic augmentation changes the **prototype response** to several gaps, but it does not remove the underlying real-evidence gap:

| D3 gap | Synthetic response allowed | Gap status after this addendum |
|---|---|---|
| G-01 Freight-specific road movement | Synthetic truck speeds, incidents and HGV rules | Real freight evidence still open |
| G-02 Port gate/terminal geometry | Synthetic asset and gate geometry for join tests | Authoritative geometry still open |
| G-03 India-specific material dependency | Synthetic imports, partners and supplier concentration | Real India trade evidence still open |
| G-05 Airport operations/cargo status | Synthetic flight and cargo operations | Real aviation operations feed still open |
| G-06 Hazard footprint and local corroboration | Synthetic hazard geometry and impact scenarios | Real hazard impact evidence still open |
| G-07 Location identity and coordinate quality | Synthetic asset registry and alias crosswalk | Authoritative asset crosswalk and UN/LOCODE terms still open |
| G-09 Material-level cargo identity | Synthetic material-to-port/shipment records | Real material-level port/trade data still open |
| G-10 Ground truth and predictive validation | Synthetic scenario labels for functional tests | Independent real outcome labels still open |
| G-14 Cross-source spatial joins | Synthetic geometry fixtures and expected intersections | Real geometry join confidence still open |

This is a change in how the prototype can proceed, **not a change in the factual status of the gaps**.

## 10. D3 conclusion and handoff to D4

D3 now records two legitimate paths for each weakly covered domain: use the real signals that have actually been tested, and use clearly isolated synthetic datasets to exercise missing data contracts and end-to-end scenarios. This avoids blocking all prototype design on unavailable providers while preserving research integrity.

D4 must still choose the smallest viable real-source portfolio and state which operational capabilities will be demonstrated with synthetic inputs. It must not count a synthetic dataset as a source, as verified coverage, or as evidence that a provider integration is feasible.

Stage C remains formally open. Provider authorization, rights, Ministry alternate-layout diagnostics, source-report synchronization and the formal Stage C closure decision remain separate items. No production connector, database schema, agent or model implementation is authorized by this D3 addendum. D5 remains deferred.
