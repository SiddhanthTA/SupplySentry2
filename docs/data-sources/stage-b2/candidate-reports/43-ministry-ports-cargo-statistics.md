# Stage B2 candidate 43 — Ministry of Ports cargo traffic at major ports

**B1 inventory row:** 73  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for official monthly reports and PDMP2.0 reporting model; direct public API/bulk access not established.

## 1. What this is

The Ministry of Ports, Shipping and Waterways publishes monthly cargo-handling statistics for India's major ports. These provide port-level and commodity-level aggregate cargo volumes. They are not vessel-level or shipment-level records.

## 2. Evidence reviewed

- The Ministry's official [August 2026 Cargo Handling Status report](https://www.shipmin.gov.in/sites/default/files/Report%20Cargo%20handled%20at%20Major%20Ports%20August%202026.pdf) says that 12 major ports provide monthly cargo data through Port Data Management Portal 2.0 (PDMP2.0).
- The report distinguishes advance estimates from provisional values and compares monthly and financial-year totals. It provides port-wise, commodity-wise, overseas/coastal splits and historical series.
- In August 2026, the report lists Chennai (ChPA) and Kamarajar (KAM) separately, providing useful pilot-region coverage. For the April–August 2026-27 period it reports 23.23 million tonnes at Chennai and 21.41 million tonnes at Kamarajar; these are published aggregate estimates, not real-time activity records.

## 3. Project fit and coverage

**Primary role:** India major-port cargo activity baseline and evaluation benchmark.  
**Mode:** maritime.  
**Geography:** 12 Indian major ports, including Chennai and Kamarajar, at port-level granularity.  
**Time behaviour:** monthly reporting with advance/provisional/final data labels.

This source is highly relevant to India-specific historical baseline analysis. It can complement PortWatch by offering official national port and commodity categories. It cannot prove a vessel delay, a terminal closure, or a specific shipment's cargo movement.

## 4. Access, cost and rights

The public monthly reports are downloadable PDFs. The Ministry states that port data are submitted through PDMP2.0, but the reviewed public material does not confirm an anonymous public API or direct database export. The exact dataset access path, update schedule, machine-readable format and reuse terms must be checked before automated ingestion.

## 5. Limitations and risks

- Monthly lag is incompatible with real-time alerts.
- Advance estimates may later be revised.
- Major-port coverage does not include every private port or inland logistics facility.
- Commodity categories are broad and may not map precisely to EV battery materials.
- A published monthly report may be manually downloadable rather than a stable API product.

## 6. B2 disposition

**Retain as a high-value India maritime benchmark**, with unusually useful distinction between Chennai and Kamarajar. Use it for baseline/evaluation context, not as a live incident connector. A Stage C check may be limited to verifying the current file and whether an accessible machine-readable dataset exists, if the benchmark is needed.

## 7. Unresolved questions

1. Is a public machine-readable PDMP2.0 export available to researchers?
2. What is the publication calendar and latest completed month?
3. How are advance, provisional and final values revised?
4. Which commodity classes can be meaningfully mapped to the project's material taxonomy?

## Sources

- [Ministry of Ports, Shipping and Waterways — August 2026 cargo report](https://www.shipmin.gov.in/sites/default/files/Report%20Cargo%20handled%20at%20Major%20Ports%20August%202026.pdf)
- [Ministry of Ports, Shipping and Waterways](https://shipmin.gov.in/)
- [B1 consolidated matrix, row 73](../../source-screening-stage-b1.md)
