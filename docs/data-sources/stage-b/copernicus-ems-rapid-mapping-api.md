# Stage B source assessment — Copernicus Emergency Management Service (CEMS) Rapid Mapping API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; no separate authenticated API call or bulk product download performed in this checkpoint.  
**Source role:** Cross-modal disaster-impact mapping — satellite-derived event extent, affected infrastructure and damage/impact layers.

## 1. What the source provides

The Copernicus Emergency Management Service (CEMS) On-Demand Mapping component provides rapid mapping and risk/recovery mapping products for specific disaster events. Its mapping API exposes information about active and past activations, areas of interest (AOIs), product metadata and downloadable geospatial outputs.

For an activation, metadata can include:
- activation code and title;
- affected countries and hazard category;
- activation time and latest update;
- disaster-risk-management phase (response, recovery or preparedness);
- whether the activation is closed;
- approximate centroid and event extent;
- number of AOIs and products;
- related GDACS identifier, where available.

For each AOI/product, metadata can include:
- AOI polygon and location;
- product type (for example delineation or grading);
- event/activation time and satellite acquisition time;
- satellite/sensor, imagery and spatial resolution;
- product version and delivery time;
- affected-area statistics, including some road/transport infrastructure and building/land-cover indicators;
- product layers, maps and download URLs.

The service can provide satellite-derived event delineation and damage grading. This is more detailed than a general disaster alert: it can show the mapped extent and, depending on product, impact on roads, buildings and other infrastructure.

**Important distinction:** CEMS Rapid Mapping is an on-demand emergency mapping service, not a continuously running global sensor API that predicts every disaster. Mapping products are created after an authorised activation and satellite imagery acquisition/processing. The public API lets us discover and retrieve those outputs; it does not let an ordinary developer request a new rapid mapping activation.

## 2. Official API and access documentation

- CEMS Mapping API overview and harvest guide: https://mapping.emergency.copernicus.eu/about/how-to-harvest-cems-mapping-data/
- OpenAPI / Redoc specification: linked as "Redoc (OpenAPI)" from the API guide.
- Emergency Response data model: linked from the API guide.
- Who can request the service: https://mapping.emergency.copernicus.eu/about/who-can-request-the-service/
- Terms and Conditions: https://mapping.emergency.copernicus.eu/terms-and-conditions/
- Product/activation catalogue: https://mapping.emergency.copernicus.eu/activations/
- CEMS Mapping homepage: https://mapping.emergency.copernicus.eu/

Primary current API endpoints documented by the harvest guide:

- List activations:
  `https://mapping.emergency.copernicus.eu/activations/api/activations/`
- Single activation summary:
  `https://mapping.emergency.copernicus.eu/activations/api/activations/{code}/`

The list endpoint returns a paginated JSON response with `count`, `next`, `previous` and `results`. The API guide explains how to use the activation code to retrieve a detail record and follow product/AOI links.

The older emergency response data documentation also describes detailed activation/AOI/product structures and links. Prefer the current `mapping.emergency.copernicus.eu` endpoint family when building any future client; do not assume older `rapidmapping.emergency.copernicus.eu/backend/dashboard-api` routes are the supported long-term API without confirmation.

## 3. Authentication and access

The public API guide documents direct HTTPS access to activation-list and activation-detail endpoints and does not describe an API key or login requirement for the public activation metadata.

The service distinguishes two different permissions:
- **Discover/download public mapping results:** the general public can view all public activations except those with sensitivity restrictions.
- **Request a new mapping activation:** only authorised users can request the service. These include National Focal Points in EU Member States and countries participating in the EU Civil Protection Mechanism, European Commission services, the EEAS Situation Room and EU delegations. Other public authorities/organisations must coordinate through an authorised user. General public users cannot submit a request.

This means SupplySentry2 may be able to retrieve existing public products, but cannot initiate emergency satellite mapping for a newly detected event.

No account/key creation was performed. Restricted/sensitive activation data are not assumed accessible.

## 4. Data formats and technical structure

The API metadata itself is JSON over HTTPS REST.

Product outputs are heterogeneous and may include:
- GeoJSON;
- Shapefile;
- GeoPackage;
- Cloud Optimised GeoTIFF (COG) / GeoTIFF raster;
- vector tiles;
- zipped packages / geodatabases;
- PDF map products;
- Excel summary tables;
- ArcGIS REST MapServer or FeatureServer layers.

The current API guide says product metadata exposes download URLs for zip packages, geodatabases, GeoJSON, TIFF and other outputs. Layer metadata may identify a COG or vector-tile layer.

The June 2026 service update says vector data are supplied first, approximately two hours before maps and summary tables, and that GeoPackage has been added alongside PDF maps, Shapefiles, GeoJSON and Excel summary tables.

For SupplySentry2:
- use JSON only for activation discovery/metadata;
- use GeoJSON/GeoPackage for vector infrastructure and AOI analysis;
- use COG/GeoTIFF for raster damage/extent analysis if required;
- avoid depending on PDF maps as the primary machine-readable input;
- preserve product version and publication time because a later monitoring product may replace or extend an earlier one.

## 5. Geographic coverage

CEMS Rapid Mapping is not restricted to EU territory. Public activations can cover events in countries worldwide; the API examples include a Caribbean storm activation involving Cuba, Haiti and Jamaica.

However, this is **event-driven and demand-driven coverage**, not a continuously maintained global map. A country appears in the catalogue only when an activation and mapping product has been requested/produced. Some activations are sensitive and hidden from general users.

The service's institutional request process is rooted in the EU Civil Protection Mechanism, but products can map disasters outside Europe when the activation process supports it.

Do not interpret global event examples as universal coverage of every disaster or country.

## 6. Timeliness and historical depth

- Product delivery depends on activation, satellite acquisition and processing.
- CEMS describes rapid response mapping and states that products can be delivered within hours or days depending on the event, imagery availability and product type.
- The API catalogue includes active and past activations.
- Each activation exposes activation time and last-update time; AOIs/products expose product delivery and imagery/acquisition metadata.
- Event monitoring can generate updated products when event dynamics change.
- The June 2026 update says vector products can arrive roughly two hours ahead of map and summary table products.

No fixed API refresh cadence, maximum latency, historical retention deadline or service-wide update interval is stated. The API itself is a catalogue of mapping activations; it does not imply that every location is continuously re-imaged or refreshed.

Use activation time, imagery acquisition time, product delivery time and last-update time as separate timestamps. A map delivered today may depict an image acquired earlier.

## 7. Pricing and usage limits

The CEMS terms state that On-Demand Mapping data are available free of charge and open to access, subject to the terms and restrictions.

No public price, subscription fee or per-request charge is listed for the activation metadata API or public products.

The public API guide documents pagination using `count`, `next`, `previous`, and page-size/offset parameters in the linked older API description. The current example shows a paginated result with 20 records per page.

The reviewed public documentation does not publish:
- requests per minute or second;
- daily/monthly API quotas;
- a numerical download-volume ceiling;
- an API SLA.

The 20-record page size in the example is not a total-results limit. Follow the provided `next` URL until null, using conservative pagination and respecting server behaviour.

## 8. Licensing, storage and redistribution

The current CEMS On-Demand Mapping terms were last modified 7 June 2023. They state that users are granted free access for:
- reproduction;
- distribution;
- communication to the public;
- adaptation, modification and combination with other data;
- combinations of these uses.

The terms require source attribution when distributing or communicating the data to the public, using the official citation guidelines. Some data are restricted under Article 53 of Regulation (EU) 2021/696 and accessible only to specific registered users. Public access must therefore be checked activation by activation; do not assume every product is public.

CEMS data are supplied as-is, without warranties of accuracy, completeness, fitness or freedom from error. Data can change frequently without prior notice. The CEMS terms cover CEMS On-Demand Mapping data; links to third-party information may have separate licence terms.

This is a comparatively favourable reuse position for public products: storage, adaptation, combination and public redistribution are expressly allowed under the terms, subject to attribution and restrictions. Preserve:
- activation and product identifiers;
- version, delivery and acquisition timestamps;
- source/citation text;
- any sensitive/restricted flag;
- third-party licence notices for external assets.

## 9. Data quality and interpretation risks

Strengths:
- official Copernicus/EU emergency mapping service;
- satellite-derived event extent and damage/impact layers;
- explicit AOI polygons and metadata;
- statistics can include affected roads and infrastructure;
- product versioning and acquisition/delivery/update metadata;
- global public activation catalogue;
- JSON API with downloadable machine-readable vector/raster products;
- free reuse rights for public On-Demand Mapping data, subject to attribution/restrictions.

Risks:
- only events for which an activation is requested and mapping is produced appear;
- the general public cannot request new activations;
- restricted/sensitive activations are not publicly accessible;
- time to product depends on satellite acquisition, cloud, processing and event workflow;
- raster/vector product availability and attributes vary between activations;
- a mapped affected road or building is not automatically a confirmed operating closure;
- a satellite image acquired after an event may be stale by the time it is delivered;
- no API SLA or public rate-limit number;
- CEMS itself disclaims completeness/accuracy warranties.

## 10. Complementarity within SupplySentry2

CEMS Rapid Mapping could provide high-value event impact evidence across multiple transport modes:
- road: mapped affected road lengths and damaged road sections;
- rail: mapped rail infrastructure or surrounding damage when included in product layers;
- air: airport/airfield or access-infrastructure damage when mapped;
- maritime: port/coastal infrastructure damage when included in AOI products.

It can complement:
- GDACS for early multi-hazard alert/event discovery;
- USGS for detailed earthquake parameters;
- NASA FIRMS for satellite fire hotspots;
- Open-Meteo for weather context;
- transport-specific operational feeds for current traffic, train or flight status.

Its role is stronger for **post-event impact mapping** than for real-time early warning. This makes it a possible corroboration/impact-assessment source rather than another general hazard feed.

## 11. Practical testing status and next test

**Completed:** reviewed the current CEMS Mapping API harvest guide and OpenAPI/Redoc entry, activation list/detail examples, emergency-response product data structures, June 2026 vector/GeoPackage update, authorised-user rules and current terms.

**Not completed:** no new activation API call was made in this Stage B checkpoint; no public activation page was paginated; no AOI/product download was opened; no GeoJSON, GeoPackage or COG was parsed; no API key/account was created.

For Stage C, a small read-only test should:
1. GET the current activation list endpoint;
2. inspect status/content type, count, page size and `next`;
3. retrieve one recent public flood or storm activation by code;
4. inspect one AOI and the product list;
5. download one small GeoJSON/GeoPackage output (not the largest raster first);
6. check geometry validity, CRS, update version, imagery acquisition date, delivery timestamp, and any road/transport infrastructure fields;
7. verify public/sensitive status and attribution before storing the sample.

If the endpoint is blocked from the hosted environment, use Python `requests` or PowerShell locally. Do not request a new activation; that is not available to a general developer.

## 12. Provisional assessment

**Provisional fit: strong free, globally relevant post-disaster mapping source, but event-driven and not a live general monitoring feed.**

Strengths:
- public activation and product metadata API;
- JSON catalogue and many geospatial product formats;
- AOI/impact layers and infrastructure statistics;
- global public activations;
- no API key stated for public metadata;
- free reproduction, distribution, adaptation and combination under terms, with attribution;
- product versioning/acquisition/delivery timestamps.

Limitations:
- public cannot request a new activation;
- only disasters that receive a CEMS activation are mapped;
- sensitive products are restricted;
- delivery is hours/days and depends on imagery;
- no public rate/minute quota or API SLA;
- a mapped asset does not prove the asset is closed or operationally unusable.

**Stage B disposition:** retain as a high-value optional post-event impact-mapping source, especially for validating damage to transport infrastructure after major disasters. Do not rely on it as the system's continuous hazard discovery feed. Pair it with GDACS/other monitoring sources and a transport operations source only if its actual vector/raster products add actionable information.
