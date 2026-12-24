# Stage B2 candidate 39 — India DGFT notifications and policy updates

**B1 inventory row:** 57  
**B1 disposition:** CONDITIONAL (POLICY CONTEXT)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for official publications; no general public machine-readable feed/API identified.

## 1. What this is

The Directorate General of Foreign Trade (DGFT) publishes Foreign Trade Policy notifications, public notices, trade notices, circulars and related updates. These are official policy documents that can change import/export conditions. They are not transport incident feeds.

## 2. Evidence reviewed

- DGFT publishes policy updates through its official [website](https://www.dgft.gov.in/), including notifications, public notices and trade notices. The documents are often formal PDFs and may contain amendments, effective dates, product codes and procedural conditions.
- DGFT's published chatbot material says the portal allows users to see new notifications, trade notices, public notices and circulars, but also cautions that chatbot responses are informative and policy documents govern the legal position: [DGFT chatbot guide](https://content.dgft.gov.in/Website/DGFT%20-%20Chatbot%20for%20Website%20v1.0.pdf).
- DGFT's public notices demonstrate that product restrictions and trade measures can be changed by dated notices: [example Public Notice No. 31/2025-26](https://content.dgft.gov.in/Website/dgftprod/35691b7f-33be-45b0-859a-8e9ff6c8d4dd/PN%2031%20English%20New%20%281%29%20%281%29%20%281%29.pdf).
- A Ministry of Commerce annual report documents API modules for trade statistics, but notes that a separate TradeStat API for the Minister's dashboard was not accessible to the general public. That should not be confused with a DGFT notifications API: [Ministry annual report](https://www.commerce.gov.in/wp-content/uploads/2024/12/Annual-Report-English-Lower-Resolution-1.pdf).

## 3. Project fit and coverage

**Primary role:** India-specific import/export policy and regulatory context.  
**Mode:** cross-mode supply-chain context.  
**Geography:** India policy jurisdiction, sometimes affecting imports/exports from multiple partner countries.  
**Time behaviour:** document-driven; notices may have publication dates, effective dates, transitional periods and superseding amendments.

DGFT material could be valuable when an import/export rule changes for a monitored material or product. It requires reliable extraction of HS/ITC-HS codes and legal effective dates, and a method to identify whether later notices amend or supersede an earlier one.

## 4. Access, cost and rights

Official policy documents are publicly viewable on the DGFT website. The research has not established a general public API/RSS feed that guarantees complete notifications in a stable machine-readable format. Automated monitoring may require conservative use of the public website or an official access clarification; do not scrape behind login or infer unpublished endpoints. Public document access does not remove the need to cite and correctly interpret the legal text.

## 5. Limitations and risks

- Notifications are legal texts; incorrect interpretation can materially misstate an import/export rule.
- PDF extraction may be necessary and tables/annexures can be missed by text-only processing.
- Product coverage and HS codes may change between tariff editions.
- Publication date and effective date are not interchangeable.
- A policy change is context for supply-chain risk, not evidence of an actual shipment delay.

## 6. B2 disposition

**Retain as a high-value India-specific policy-context candidate, but not as a live operational feed.** If selected later, use official notices as document evidence, preserve the original PDF and metadata, and require human review of each extracted legal measure. Do not promise automated full coverage until a stable delivery mechanism is confirmed.

## 7. Unresolved questions

1. Is there an official RSS, API, email alert or machine-readable listing for all DGFT notices?
2. Can the portal's document listing be monitored in a way its terms permit?
3. How will amendment, rescission and effective-date relationships be tracked?
4. Which monitored materials and HS/ITC-HS codes justify including the policy source?

## Sources

- [DGFT official website](https://www.dgft.gov.in/)
- [DGFT chatbot guidance](https://content.dgft.gov.in/Website/DGFT%20-%20Chatbot%20for%20Website%20v1.0.pdf)
- [DGFT Public Notice No. 31/2025-26 example](https://content.dgft.gov.in/Website/dgftprod/35691b7f-33be-45b0-859a-8e9ff6c8d4dd/PN%2031%20English%20New%20%281%29%20%281%29%20%281%29.pdf)
- [Ministry of Commerce Annual Report](https://www.commerce.gov.in/wp-content/uploads/2024/12/Annual-Report-English-Lower-Resolution-1.pdf)
- [B1 consolidated matrix, row 57](../../source-screening-stage-b1.md)
