# Stage B2 candidate 30 — Copernicus Emergency Management Service Rapid Mapping

**B1 inventory row:** 46  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for service and product access model; event-product availability remains conditional.

## 1. What this is

Copernicus EMS Rapid Mapping produces geospatial information from satellite imagery and other data during or shortly after natural and human-made disasters. Its products can include event extent and damage assessments for buildings, infrastructure and transport facilities.

## 2. Evidence reviewed

- The [CEMS Mapping overview](https://mapping.emergency.copernicus.eu/about/) says Rapid Mapping supports emergency response and can provide event extent and damage-to-infrastructure products within hours or days.
- It states that data/results are freely available for public viewing and download except for sensitive activations.
- Only authorised users can request activation of the service. The [Copernicus Data Space documentation](https://documentation.dataspace.copernicus.eu/Data/CopernicusServices/CEMS.html) explains that the service is free, but activation is controlled by designated authorised users.

## 3. Project fit and coverage

**Primary role:** event-specific satellite impact mapping and geospatial evidence.  
**Mode:** cross-mode; outputs may map affected buildings, roads, transport facilities and flood/fire extents.  
**Geography:** global, but only where an activation/product is made available.  
**Time behaviour:** event-driven; product delivery can take hours or days, not a fixed global update interval.

This is potentially valuable as an impact-verification source after a disaster, rather than as the first alert. It may confirm an affected area more directly than a general alert feed, but it is not available for every event or every location.

## 4. Access, cost and rights

Viewing and downloading published products are generally free, subject to sensitive-activation restrictions and product-specific conditions. Requesting a new rapid-mapping activation is restricted to authorised users. The project should only consume already-published public products and must preserve product identifiers, event time, mapping date, resolution and methodology.

## 5. Limitations and risks

- Products exist only when an activation has been made and data are published.
- The service is not a continuous monitoring sensor.
- Delivery may occur hours or days after an event.
- Some activations are sensitive and not public.
- Product scale and classification differ; mapped impact should not be generalized beyond its footprint.

## 6. B2 disposition

**Retain as a conditional impact-verification/data-enrichment source**, not a primary automated alert feed. Use only when a public activation overlaps the pilot or a future network region and the product provides a distinct damage/extent layer.

## 7. Unresolved questions

1. Are there historical/public activations in the intended pilot geography that can support evaluation?
2. Which product formats, resolution and damage classes are provided for road/port/airport assets?
3. What are the publication delays and version/update rules?
4. What licence/attribution applies to derived analysis and public maps?

## Sources

- [Copernicus EMS Mapping — About](https://mapping.emergency.copernicus.eu/about/)
- [Copernicus EMS documentation](https://documentation.dataspace.copernicus.eu/Data/CopernicusServices/CEMS.html)
- [B1 consolidated matrix, row 46](../../source-screening-stage-b1.md)
