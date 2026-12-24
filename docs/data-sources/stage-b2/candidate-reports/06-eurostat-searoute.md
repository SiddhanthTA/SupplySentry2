# Stage B2 candidate 06 — Eurostat SeaRoute

**B1 inventory row:** 10  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for routing-component role; licence and route validity require separate review.

## 1. What this is

SeaRoute is an open-source maritime route-computation component associated with Eurostat. It calculates a shortest route between two geographic locations over a modeled sea-lane network. It is not a source of current vessel positions, weather, closures or disruption reports.

## 2. Evidence reviewed

- The [official SeaRoute project page](https://eurostat.github.io/searoute/) says that the tool computes shortest maritime routes between two locations. It can run as a Java program or be deployed as a Java servlet/web service.
- The documented input is geographic coordinates in decimal degrees and the documented output is GeoJSON.
- The project description says its network is built from shipping-lane network data, simplified at several resolutions, with additional European coastal lines enriched using AIS-derived information.
- The [GitHub project repository](https://github.com/eurostat/searoute) provides source, releases and a licence file.

## 3. Project fit and coverage

**Primary role:** maritime routing component for spatial exposure analysis.  
**Mode:** maritime only.  
**Geography:** global sea-lane network with documented construction limitations; coastal detail and port access are not equivalent to a navigational chart or berth-to-berth route.  
**Time behaviour:** static/versioned network unless the project updates its underlying route graph.

SeaRoute could provide a modeled sea corridor between ports for intersecting with alerts or environmental observations. It should not be described as real-time route optimization or as a safety-certified navigational route.

## 4. Access, cost and rights

Source code and releases are available in the public project repository. It can be self-hosted rather than relying on a third-party API. Before packaging it with SupplySentry2, record the exact licence text from the repository and preserve attribution/notice obligations. There is no evidence here of a supported public hosted API entitlement that should be relied upon.

## 5. Limitations and risks

- A computed shortest route is not necessarily the operationally chosen route.
- The graph may not model current restrictions, draft limits, traffic separation schemes, weather routing or port approach constraints.
- Network resolution and coastal enrichment are uneven.
- Model version and source graph provenance must be pinned.
- Do not use the output as navigational advice or proof that a vessel travelled that route.

## 6. B2 disposition

**Retain as an optional routing component**, not as a data feed. It is potentially useful for route-to-event spatial matching if the project needs an illustrative maritime corridor. It should not count toward the number of operational sources in the final source set.

## 7. Unresolved questions

1. What exact licence is present in the current repository revision and what notices must be retained?
2. Does the network adequately connect Chennai and Kamarajar to the sea without unrealistic coastal shortcuts?
3. What route resolution and data vintage will be used?
4. Should the project use SeaRoute, a different routing graph or no modeled maritime route in the pilot?

## Sources

- [Eurostat SeaRoute documentation](https://eurostat.github.io/searoute/)
- [Eurostat SeaRoute GitHub repository](https://github.com/eurostat/searoute)
- [B1 consolidated matrix, row 10](../../source-screening-stage-b1.md)
