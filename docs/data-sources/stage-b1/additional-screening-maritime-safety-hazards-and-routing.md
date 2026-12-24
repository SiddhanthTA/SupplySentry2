# Stage B1 Supplement: Maritime Safety Notices, Route Computation and Satellite Flood Extent

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Stage:** B1, quick feasibility screen of uncovered maritime/hazard/routing candidates  
**Decision type:** research disposition only; not integration approval.

## 1. UK Maritime Trade Operations (UKMTO)

**What it publishes.** UKMTO publishes maritime security warnings and incident reports for its reporting area. Official warning PDFs are available on the UKMTO website. A recently indexed 2026 warning illustrates the document structure: warning identifier/title, incident date/time, a source/verification label, narrative and a map or geographic reference.

**Access and machine readability.** The official public source found in this pass is a website/document publication, not a published developer API specification. The project's earlier observed URL, https://sccd.royalnavy.mod.uk/api/ukmto/all, remains an undocumented legacy endpoint. A prior JSON response or a reachable old path does not establish that UKMTO supports it for automated use, that it is stable, or that its use and retention are permitted.

**Data quality and limitations.** A PDF warning can be authoritative for the warning it publishes, but it may contain a drawn area rather than machine-readable coordinates. PDF map interpretation is not equivalent to a precise geofence. A report may be revised or superseded; the source's identifier, issue time, incident time, warning text, validity and original URL must be retained. Warnings advise vessel operators and do not independently prove a named shipment was affected.

**Complementarity.** UKMTO could add maritime-security event evidence not supplied by ocean weather forecasts or aggregate port metrics. It is distinct in subject matter, but automated ingestion would be fragile without a supported feed.

**B1 disposition: CONDITIONAL / MANUAL-FIRST.** Retain as a possible maritime-security evidence source. Do not integrate the legacy endpoint until UKMTO confirms an official supported API and terms. A small manually curated sample of public warnings may be suitable for research only if the document reuse terms permit it; do not build a scraper around PDFs by default.

**Official references:** [UKMTO](https://www.ukmto.org/); [UKMTO warnings and products](https://www.ukmto.org/); [example official 2026 warning PDF](https://www.ukmto.org/-/media/ukmto/products/20261031-ukmto_warning_190.pdf).

## 2. NGA Maritime Safety Information and NAVAREA warnings

**What it provides.** NGA's Maritime Safety Office compiles maritime navigation products and coordinates the worldwide navigational-warning service for NAVAREA IV and XII. Its public products include notices and selected publications in digital formats, including PDF. Navigational warnings are produced across the global NAVAREA system, with regional coordinators responsible for their areas.

**Access and limitations.** This review did not establish a stable, documented, general-purpose public API for machine-readable global warnings from NGA. Product format and publication method vary by region and coordinator. IHO explicitly cautions that not every NAVAREA coordinator publishes warnings on the web and that website availability does not replace approved navigational-warning reception because websites are not continuously updated and are not necessarily monitored for correctness.

**Project fit.** A verified navigational warning could be highly relevant to maritime route exposure. However, a PDF publication or static web page is not automatically a dependable, continuously refreshed Agent 1 feed. Text may require human interpretation and geography may be described by coordinate lists, boundaries or prose. Those forms should not be converted into a precise route intersection without parsing and validation.

**B1 disposition: CONDITIONAL / REGION-BY-REGION.** Keep the navigational-warning category as a potentially important maritime evidence gap, but do not designate NGA as a global API connector. In B2, select only the relevant NAVAREA coordinator and verify its supported distribution method, update practice, message format, access rights and whether machine-readable geometry exists.

**Official references:** [NGA Maritime Safety Products and Services](https://www.nga.mil/resources/Maritime_Safety_Products_and_Services.html); [IHO navigation warnings on the web](https://iho.int/navigation-warnings-on-the-web).

## 3. Eurostat SeaRoute: route calculation component

**What it does.** SeaRoute computes a shortest route between two geographic points using a predefined maritime network. The published implementation provides a Java library/command-line workflow and can produce GeoJSON route geometry with distance and origin/destination snapping-distance properties. It uses a graph-search method over a network of shipping lanes, based on a historical global shipping-lane network with additional AIS-derived lines in some European coastal areas. The network supports configured passages such as Suez, Panama and several other straits/channels.

**Important distinction.** SeaRoute is not a live maritime event feed and does not report vessel positions, actual route choices, navigability, weather routing, traffic density, capacity, port availability or closures. It calculates a path over its stored network. A path that avoids or uses a named passage is a model output, not a statement that the passage is currently open.

**Licence and integration.** The repository identifies EUPL-1.2. It is a Java component and could be tested locally without buying an API subscription. Its network vintage, route resolution and endpoint snapping distances must be recorded. Its use in a Python backend would require either a Java subprocess/service or a separate interop design; do not introduce that complexity until a maritime routing baseline is actually required.

**B1 disposition: KEEP AS A SEPARATE ROUTING COMPONENT, NOT A DATA SOURCE.** Include SeaRoute in the B2 routing-component comparison only if maritime alternative-route simulation remains in the chosen project scope. Do not count it among source APIs.

**Official references:** [Eurostat SeaRoute project](https://eurostat.github.io/searoute/); [source repository and licence](https://github.com/eurostat/searoute); [Maven Central artifact](https://central.sonatype.com/artifact/eu.europa.ec.eurostat/searoute).

## 4. Copernicus Global Flood Monitoring (GFM)

**What it offers.** GFM is a satellite-based flood monitoring product. Copernicus documents multiple dissemination routes: a temporal Web Map Service using OGC conventions, a web-push notification service for detected flood events, product-specific REST APIs and a web application for downloading selected products.

**Data meaning.** GFM should be treated as satellite-derived observed flood/water extent, with acquisition, processing and publication times preserved. It is distinct from GloFAS, which provides river-flood forecasts and hydrological outlooks, and from CEMS Rapid Mapping, which provides event-specific mapping activations/products. These services are complementary in principle, not interchangeable.

**Usefulness.** Flood polygons or raster products may help identify where mapped floodwater overlaps a synthetic road, railway, port approach or facility. This is stronger spatial evidence of water extent than a general flood headline, but it still does not prove that a road or railway is closed, that a bridge is damaged, or that a specific shipment is delayed. Satellite observation may miss water under canopy/buildings, be affected by acquisition gaps, and arrive after the event. Product quality layers and time stamps must be checked.

**Access and licence.** Copernicus describes the service as freely and openly accessible to users, while its data access terms and product conditions still need review. API use and bulk storage should be validated for the selected product, including whether the chosen endpoint requires registration and whether any product-specific restrictions apply.

**B1 disposition: CONDITIONAL KEEP.** It merits B2 only if flood exposure is an important cross-modal risk and a sample product can be retrieved with useful geography, timing and quality metadata. Do not add it automatically alongside every other flood service. A first comparison should ask whether GFM contributes observed flood extent that GDACS/CEMS/GloFAS do not already provide for the selected region and dates.

**Official references:** [Copernicus GFM and GloFAS data/services](https://global-flood.emergency.copernicus.eu/general-information/data-and-services/); [Copernicus Global Flood Monitoring](https://global-flood.emergency.copernicus.eu/).

## Summary decisions

| Candidate | B1 disposition | Main condition |
|---|---|---|
| UKMTO warnings | CONDITIONAL / MANUAL-FIRST | Official automated API and terms not established; legacy URL remains unverified |
| NGA MSI/NAVAREA | CONDITIONAL / REGION-BY-REGION | Identify an official coordinator and supported machine-readable distribution method |
| Eurostat SeaRoute | KEEP AS ROUTING COMPONENT | Evaluate only if a maritime route engine is required; not a live feed |
| Copernicus GFM | CONDITIONAL KEEP | Demonstrate that observed flood extent adds value and test product timing, geometry, quality and terms |

**B1 outcome:** the remaining maritime information gap is authoritative, machine-readable navigation/security notices. UKMTO/NGA are not yet reliable API dependencies. SeaRoute is a plausible open-source routing component. GFM is a promising but conditional observed-flood layer and should be compared with GloFAS/CEMS before selection.
