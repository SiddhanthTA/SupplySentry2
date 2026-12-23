# Data Normalisation Proposal — Draft Only

**Status:** conceptual proposal for Phase 2. No production tables, migrations or ORM models should be created from this document yet.

## 1. Design principle

Different providers describe different kinds of information. We should not force every record into a single generic “disruption” row.

The design should preserve two views:

1. **Original source record:** what the provider actually returned, along with provenance, retrieval time and the provider's native field semantics.
2. **Normalised observation:** a small common envelope that makes records searchable, comparable and mappable without inventing missing information.

A later analysis agent may create an interpreted event or exposure finding. That is a separate layer, not an edit to the original source record.

## 2. Keep four conceptual layers distinct

### Layer A — Source registry

Describes the provider and its access contract:
- Internal source identifier and human-readable source name.
- Provider/maintainer.
- Official documentation and base endpoint.
- Source category and supported transport modes.
- Native format and schema/version where known.
- Authentication type and secret reference (never store secret value in documentation).
- Licence, attribution, redistribution and commercial-use notes.
- Published update cadence, rate limit and quota.
- Geographic coverage.
- Research status and readiness lifecycle status.
- Last documentation review date.

### Layer B — Source record / raw observation

Represents one source-issued record or one fetched measurement set:
- Internal immutable record ID.
- Source registry ID.
- External provider record ID, if present.
- Provider revision/update token, if present.
- Source URL or query URL.
- Retrieved timestamp.
- Provider publication/issue/observation timestamps in native values.
- Native format and content type.
- Raw payload reference or minimal permitted payload.
- Raw payload checksum/hash for integrity/dedup support.
- Original source-specific fields preserved, not reduced to only the common fields.
- Licence/retention classification.

For large or binary content, the payload may live in object/file storage with a database reference. A JSONB field is only a possible option for small JSON payloads; it is not a universal requirement for XML, CSV, NetCDF, raster, PDF or large GeoJSON.

### Layer C — Normalised observation envelope

A common set of fields, with nulls allowed where a provider does not supply the value.

| Proposed field | Meaning | Rules |
|---|---|---|
| observation_id | Internal stable ID | Generated locally; not provider ID |
| source_id | Source registry reference | Required |
| external_record_id | Provider's own record ID | Null if not supplied |
| source_revision | Provider revision/update marker | Null if absent |
| source_url | Canonical record URL where available | Do not fabricate |
| data_kind | What the provider actually provides | Controlled vocabulary below |
| event_title | Source title/name | Null for measurements without title |
| event_description | Source description/narrative | Preserve semantics and licence |
| event_category_source | Provider's event category | Keep native value |
| transport_mode_source | Provider-supplied mode if any | Do not infer into source field |
| published_at | Provider publication time | Null if absent |
| issued_at | Official warning/bulletin issue time | Null if absent |
| event_time | Time event occurred, as source reports | Null if absent |
| observed_at | Measurement observation time | Null if absent |
| forecast_reference_at | Forecast model/run reference time | Null if absent |
| valid_from | Warning/measurement validity begins | Null if absent |
| valid_until | Warning/measurement validity ends | Null if absent |
| retrieved_at | Time SupplySentry fetched it | Required for fetched record |
| provider_updated_at | Provider-reported update time | Null if absent |
| location_name_source | Provider's original place name | Keep original wording |
| latitude | Normalised point latitude | Null unless point coordinate exists |
| longitude | Normalised point longitude | Null unless point coordinate exists |
| geometry | Normalised geometry if source has one | Preserve type and coordinate precision |
| source_crs | CRS declared or inferred from explicit provider documentation | Unknown if not stated |
| location_precision | Precision meaning, not numeric accuracy invented by us | Exact point, area, region, unknown etc. |
| severity_source_value | Provider's original severity/alert value | No cross-provider scale conversion here |
| severity_source_scheme | Provider's severity scale/version | Null if unknown |
| units | Units for measurement values | Required for numeric measurement |
| measurement_values | Source-specific variables/values, names retained | Do not coerce unlike variables |
| raw_payload_reference | Pointer to original permitted payload | Required if payload stored externally |
| provenance_type | How this record was created | External source, synthetic, derived, model-generated |
| retrieved_query | Query parameters/time window where useful | Preserve enough to reproduce |
| schema_version | Normalisation mapping version | Required for future reprocessing |

The table is a proposal for discussion, not a final database schema.

### Layer D — Analysis and derived products

Keep later generated conclusions separate:
- Classified event candidate.
- Event cluster joining multiple source records.
- Verification judgement and evidence set.
- Asset/route exposure hypothesis.
- Confirmed operational restriction (only when evidence supports it).
- Scenario/simulation result.
- Mitigation recommendation.

Each derived result should point back to supporting source observation IDs and the analysis/model version. It must not rewrite the original source payload.

## 3. Suggested data_kind vocabulary

A normalised record should declare what kind of evidence it is:

- environmental_observation
- environmental_forecast
- environmental_reanalysis
- disaster_alert
- incident_report
- official_operational_notice
- transport_restriction
- transport_activity_metric
- network_reference_feature
- news_report
- historical_benchmark_record
- synthetic_scenario_input
- model_interpretation

This is a project-level vocabulary. The source's original type should remain available separately.

Examples:
- USGS earthquake GeoJSON -> disaster_alert / seismic event record, according to exact feed semantics.
- Open-Meteo wave-height forecast -> environmental_forecast.
- AviationWeather METAR -> environmental_observation.
- AviationWeather TAF -> environmental_forecast.
- IMD sea-area bulletin -> official bulletin / environmental forecast or warning, depending on exact product.
- PortWatch daily port calls -> transport_activity_metric.
- OSM road segment -> network_reference_feature.
- A verified road-authority closure notice -> transport_restriction.
- Google News result -> news_report.
- Fictional company shipment -> synthetic_scenario_input.
- LLM classification -> model_interpretation, not source fact.

## 4. Geometry and time rules

### Geometry

- For GeoJSON in WGS84, coordinate order is longitude then latitude.
- Preserve the source geometry type and full source payload.
- Store the CRS identifier and coordinate-order assumptions.
- A point, a route line and a hazard polygon are not interchangeable.
- Do not invent a polygon around a point event.
- If the source only provides text such as a district or port name, keep it as text unless an independently sourced geocoding step is added. A geocoded location must be marked derived, with its own source and confidence.
- Preserve coordinate precision supplied by the provider; don't imply greater real-world accuracy than the source provides.

### Time

A single timestamp called event_date is insufficient. Keep publication, issue, event, observation, forecast-reference, forecast-valid, validity and retrieval times separate.

Store original timestamp strings/numbers when needed to reproduce parsing. Normalize valid instants to UTC while retaining original offset/timezone information when available.

Unix timestamps require provider-specific checks: seconds and milliseconds are both common. Do not guess the unit without provider documentation or robust value validation.

## 5. Identity and deduplication proposal

A provider ID is unique only within the relevant provider's namespace unless documentation says otherwise.

Suggested identity key:
- source_id + external_record_id + source_revision (when available).

When no stable external ID exists, use a deterministic fallback from a canonical URL or source-specific stable attributes, but mark the identity method.

Do not deduplicate different providers by deleting source observations. Instead:
- Keep every original record.
- Create a separate event-cluster candidate.
- Store match method, similarity evidence and confidence.
- Allow human/verification review to reject a proposed match.
- Preserve revisions and source-specific corrections.

## 6. Provenance and reproducibility

For every fetched item, preserve:
- Provider and endpoint.
- Canonical record URL if available.
- Query parameters and filters.
- Retrieved timestamp in UTC.
- Provider record ID and update/revision marker.
- Licence/retention policy class.
- Raw payload checksum and storage reference.
- Connector/parser version after implementation.
- Normalisation mapping version.

For historical evaluation, additionally preserve dataset edition, download date, file checksum and source publication/revision.

If a source licence does not permit storing the raw record, preserve only the minimum fields/metadata permitted and a link/reference. This must be established before implementation.

## 7. Null and unknown values

Null is not zero and not false. Unknown is not “no disruption”.

Do not fill in:
- Event date from article publication date unless explicitly marked as an inferred proxy.
- Missing latitude/longitude from a place name without a documented geocoding result.
- Missing severity from an LLM guess.
- Valid-until time from a typical warning duration.
- Transport mode merely because a record is near a road, airport or port.
- Closure status from a weather forecast.

Where it is useful to differentiate absent, withheld, not applicable and not parsed, add a separate field-status/quality indicator rather than inventing a value.

## 8. Examples of correct semantic separation

| Source data | Normalised kind | Must not be interpreted as |
|---|---|---|
| USGS earthquake event | Disaster alert/event record | Confirmed road/airport/port damage |
| Open-Meteo future wave height | Environmental forecast | Observed wave or confirmed shipping closure |
| AviationWeather METAR | Environmental observation | Cargo flight cancellation |
| AviationWeather TAF | Environmental forecast | Confirmed airport closure |
| IMF PortWatch vessel calls | Transport activity metric | Shipment-level cargo flow |
| OSM road line | Network reference feature | Road is open right now |
| News headline about port congestion | News report | Verified closure or named shipment impact |
| Human-reviewed authority closure notice | Transport restriction | Impact on a specific shipment until network matching is done |
| Generated company inventory row | Synthetic scenario input | Real company inventory |

## 9. No implementation in Phase 2

Do not create SQLAlchemy models, migrations, final PostGIS columns, production ingestion workers or agent workflows from this proposal yet.

Next step after source testing: review these concepts against the actual native schemas from the selected providers, then refine the envelope and identify genuine source-specific fields before any Phase 3 implementation.
