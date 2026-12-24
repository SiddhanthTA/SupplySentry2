# Stage B2 candidate 32 — Copernicus Global Flood Monitoring (GFM)

**B1 inventory row:** 48  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for satellite flood-observation product/access model; local coverage and latency need checking.

## 1. What this is

Copernicus Global Flood Monitoring (GFM) is a satellite-based flood-observation product that maps flood extent using Sentinel-1 radar data. It is different from GloFAS, which forecasts river flooding.

## 2. Evidence reviewed

- The official [GloFAS/GFM data and services page](https://global-flood.emergency.copernicus.eu/general-information/data-and-services/) lists GFM access through a temporal Web Map Service, a Web Push Notification Service and product-specific REST APIs.
- The GloFAS/GFM overview describes GFM as near-real-time satellite-based monitoring using Sentinel-1 imagery and multiple flood-detection algorithms.
- Availability depends on the satellite acquisition and processing rather than a continuous sensor reading for every location.

## 3. Project fit and coverage

**Primary role:** satellite-observed flood extent.  
**Mode:** road, maritime and air asset exposure context where flood polygons intersect transport infrastructure.  
**Geography:** global, subject to satellite acquisition and product availability.  
**Time behaviour:** near-real-time after new Sentinel-1 imagery is acquired and processed; not a fixed minute-by-minute update.

GFM can complement GloFAS: GloFAS provides forecast signals, while GFM can provide observed flood extent. This is a meaningful distinction, but it does not automatically establish road closures or airport/port shutdowns.

## 4. Access, cost and rights

The official Copernicus pages describe open access channels, including REST API and temporal WMS. Product terms and conditions still apply. The exact REST endpoint, required credentials, data formats, spatial/temporal query limits and reuse/attribution requirements need verification for the selected product.

## 5. Limitations and risks

- Flood observations arrive only after satellite acquisition and processing.
- Radar-derived flood extent can be affected by urban structure, vegetation, water-body context and classification uncertainty.
- A flood polygon may overlap an asset without proving it is inaccessible or damaged.
- Coverage and time series can be discontinuous.
- GFM is not the same as a flood forecast or a transport-authority closure feed.

## 6. B2 disposition

**Retain as a conditional impact-observation supplement**, particularly if the project wants to distinguish forecast flood risk from satellite-observed inundation. Do not automatically add both GloFAS and GFM unless the system explicitly uses both forecast and observation stages.

## 7. Unresolved questions

1. Is there a public GFM REST/API product covering the Chennai pilot and relevant dates?
2. What are the observation timestamp, processing timestamp, pixel resolution and quality fields?
3. Can road, port and airport features be intersected reliably with the flood masks?
4. What storage, display and attribution conditions apply?

## Sources

- [Copernicus GloFAS/GFM data and services](https://global-flood.emergency.copernicus.eu/general-information/data-and-services/)
- [GloFAS overview and flood-monitoring component](https://global-flood.emergency.copernicus.eu/general-information/about-glofas/)
- [B1 consolidated matrix, row 48](../../source-screening-stage-b1.md)
