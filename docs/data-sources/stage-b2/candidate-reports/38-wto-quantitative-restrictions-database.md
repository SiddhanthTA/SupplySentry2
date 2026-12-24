# Stage B2 candidate 38 — WTO Quantitative Restrictions (QR) Database

**B1 inventory row:** 56  
**B1 disposition:** CONDITIONAL (POLICY CONTEXT)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for database scope; notification completeness and programmatic access not confirmed.

## 1. What this is

The WTO Quantitative Restrictions Database compiles Members' notifications concerning import/export prohibitions and other quantitative restrictions. It records legal justifications and product classifications, including HS codes.

## 2. Evidence reviewed

- The official [WTO Data Portal dataset page](https://data.wto.org/dataset/ext_qr) says the database contains notifications submitted by WTO Members about import/export prohibitions and other restrictions, with HS product classification and legal justification.
- The [WTO API Developer Portal](https://apiportal.wto.org/) offers free API keys for the WTO Timeseries API, but the reviewed public evidence does not confirm that every QR notification record is exposed through that API.
- The QR dataset is notification-based; it should not be interpreted as a complete independent inventory of all restrictions that may operate in domestic law.

## 3. Project fit and coverage

**Primary role:** product-specific import/export restriction reference.  
**Mode:** cross-mode policy context.  
**Geography:** WTO Member notifications, depending on submission and publication.  
**Time behaviour:** notification-driven; entries may be updated or clarified after submission.

The source may be useful if the project monitors policy restrictions affecting selected battery minerals or components. It is not a real-time logistics or transport disruption feed. A restriction must be matched to its country, product code, direction, legal basis, scope and effective date.

## 4. Access, cost and rights

The dataset is discoverable through the public WTO Data Portal. The exact machine-readable download/API path, query caps, licensing and display/redistribution conditions need confirmation. The general WTO Timeseries API free-key offering must not be assumed to cover the QR database.

## 5. Limitations and risks

- Notification-based data may be incomplete or delayed.
- Broad HS codes may include materials outside the project's focus.
- Legal justification and policy scope require careful reading.
- A measure's listing is not proof it affects a specific supplier or shipment.
- WTO TMDB and QR entries may overlap but cover different types of trade measures; avoid double-counting.

## 6. B2 disposition

**Retain as an optional policy-context dataset**, but defer operational integration. It merits further attention only if trade restrictions are made an explicit risk category and the project defines product codes/material mapping.

## 7. Unresolved questions

1. Can QR records be exported or queried programmatically in a reproducible way?
2. What update and verification timestamps are exposed?
3. Are the chosen battery-material HS codes sufficiently granular?
4. What licence and attribution terms apply to the downloaded records?

## Sources

- [WTO Quantitative Restrictions Database](https://data.wto.org/dataset/ext_qr)
- [WTO API Developer Portal](https://apiportal.wto.org/)
- [B1 consolidated matrix, row 56](../../source-screening-stage-b1.md)
