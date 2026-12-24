# Stage B2 candidate 36 — UN Security Council Consolidated List

**B1 inventory row:** 54  
**B1 disposition:** CONDITIONAL (REFERENCE)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for official XML publication; project relevance and entity-matching controls remain unresolved.

## 1. What this is

The UN Security Council Consolidated List contains individuals and entities subject to measures imposed by the Security Council's sanctions committees. It combines entries from multiple sanctions regimes but does not mean that every entry is subject to the same measures.

## 2. Evidence reviewed

- The official [Consolidated List page](https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list) provides current versions in XML, HTML and PDF, both alphabetically and by permanent reference number.
- The UN page explains that committee-specific regimes determine the measures applicable to each listed person/entity; the consolidated display is a convenience, not a single uniform sanctions category.
- A UN Security Council fact sheet explains that the list is maintained with additions, amendments and deletions, with XML available for automated systems and a notification service for changes: [UN sanctions list fact sheet](https://main.un.org/securitycouncil/sites/default/files/2026/2025_Fact_Sheet_digital.pdf).

## 3. Project fit and coverage

**Primary role:** international sanctions/compliance reference data.  
**Mode:** indirect cross-mode compliance context.  
**Geography:** UN Security Council sanctions regimes; global in reach but limited to the designated regimes and entries.  
**Time behaviour:** updated when committee changes are approved; change notifications are available.

This source may support optional screening of counterparties, suppliers, vessels or entities against UN measures. It does not supply transport disruptions, asset conditions or shipment status. The separate 1718 designated-vessels list is not part of the consolidated list and would need separate treatment if relevant.

## 4. Access, cost and rights

The XML is publicly downloadable from the UN website. No account or paid subscription is indicated for viewing/downloading the list. Any automated retrieval should preserve permanent reference numbers, regime identifiers, list update date, aliases and applicable measure details. The UN page directs implementation to the related committee websites and does not establish a blanket legal safe-harbour for fuzzy matching or automated sanctions decisions.

## 5. Limitations and risks

- Listing criteria and measures differ across sanctions regimes.
- Similar names and transliteration differences can produce false matches.
- A consolidated list match is not automatically a confirmed identity match.
- The list does not include every national or regional sanctions regime.
- The separate UN 1718 designated-vessel list is not included in this consolidated list.

## 6. B2 disposition

**Defer from the transport-disruption source set; retain as an optional compliance reference** only if entity screening is explicitly required. Do not count it as an operational risk-monitoring source.

## 7. Unresolved questions

1. Is sanctions screening part of the approved SupplySentry2 use case?
2. Which list fields and regime measures must be retained?
3. How will potential matches be checked by a human before any conclusion is displayed?
4. Is the 1718 designated-vessel list relevant enough to justify a separate future assessment?

## Sources

- [UN Security Council Consolidated List](https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list)
- [UN Security Council sanctions list fact sheet](https://main.un.org/securitycouncil/sites/default/files/2026/2025_Fact_Sheet_digital.pdf)
- [B1 consolidated matrix, row 54](../../source-screening-stage-b1.md)
