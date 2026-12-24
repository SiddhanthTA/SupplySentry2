# Stage B2 candidate 05 — UN/LOCODE

**B1 inventory row:** 9  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; field completeness, pilot matching and reuse terms need review.

## 1. What this is

UN/LOCODE is a United Nations coding system for locations used in international trade and transport. It is a reference identifier catalogue, not an operational event feed.

## 2. Evidence reviewed

- UNECE describes UN/LOCODE as a location coding system used in customs, statistics, transport and manufacturing. Its overview reports more than 103,000 locations across 249 countries and territories: [UNECE UN/LOCODE overview](https://unece.org/trade/uncefact/unlocode).
- The [official publications page](https://unlocode.unece.org/publications/) distinguishes the official production publication from a continuously updated pre-release. At the time of this review, the production release shown is 2025-1 (January 2025), while the pre-release was last updated 2026-11-05.
- The [data-attributes documentation](https://unlocode.unece.org/docs/data-attributes/) explains that downloadable files carry 12 fields, including country and location code, names, subdivision, function code, status, date, IATA code where applicable, coordinates and remarks.
- UNECE's [Recommendation No. 16](https://unlocode.unece.org/recommendation16/) is the formal coding basis.

## 3. Project fit and coverage

**Primary role:** multimodal transport-location reference and cross-source identifier.  
**Mode:** maritime, road/inland locations and air-related location crosswalks where a code is available.  
**Geography:** global country/territory coverage; actual location granularity varies.  
**Time behaviour:** official biannual publication plus a changing pre-release.

This is a strong candidate for normalizing port and inland-location identities across data sources. It does not provide road conditions, airport closures, port congestion or confirmed disruption events. It may complement WPI rather than replace all local facility geometry.

## 4. Access, cost and rights

UNECE provides downloadable files in several formats, including CSV/TXT and database formats. No paid account is indicated for the public publication pages. The applicable terms for automated downloads, persistence, attribution, modifications and redistribution should still be confirmed before embedding the dataset in a public product.

For stable reproducibility, prefer a pinned production edition. Treat the pre-release as an optional refresh source and record its version/date because entries may change before formal publication.

## 5. Limitations and risks

- A location code does not guarantee a precise terminal, gate or facility coordinate.
- Coordinates and function flags may be missing or coarse.
- The official production release may lag behind the continuously updated pre-release.
- The function attribute is a compact coded field and requires the published definitions.
- Similar port names must not be treated as equivalent without country/code reconciliation.

## 6. B2 disposition

**Retain as a high-priority reference candidate.** It is likely to help join sources across modes and countries, but WPI and OSM may still be needed for richer port/road geometry. Use a versioned dataset and document attribution/licence conditions.

## 7. Unresolved questions

1. Do the selected Tamil Nadu port locations have suitable current UN/LOCODE records?
2. Which release is appropriate for the reproducible pilot: official production or pre-release?
3. What is the expected treatment for missing coordinates, inactive status and multiple facility names?
4. What attribution and redistribution obligations apply to the chosen dataset files?

## Sources

- [UNECE UN/LOCODE](https://unece.org/trade/uncefact/unlocode)
- [UN/LOCODE publications](https://unlocode.unece.org/publications/)
- [UN/LOCODE data attributes](https://unlocode.unece.org/docs/data-attributes/)
- [Recommendation No. 16](https://unlocode.unece.org/recommendation16/)
- [B1 consolidated matrix, row 9](../../source-screening-stage-b1.md)
