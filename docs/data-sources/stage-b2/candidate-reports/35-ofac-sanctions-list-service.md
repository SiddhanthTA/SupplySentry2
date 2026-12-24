# Stage B2 candidate 35 — OFAC Sanctions List Service (SLS)

**B1 inventory row:** 53  
**B1 disposition:** CONDITIONAL (REFERENCE)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for list files and update mechanisms; legal/product relevance is not established.

## 1. What this is

OFAC's Sanctions List Service publishes US Treasury sanctions lists, including the Specially Designated Nationals (SDN) List and consolidated non-SDN lists. The SDN list includes individuals, entities, groups, vessels and aircraft designated under US sanctions programs.

## 2. Evidence reviewed

- The official [Sanctions List Service](https://ofac.treasury.gov/sanctions-list-service) provides current list downloads, custom list datasets and archived delta files.
- OFAC's [file-format FAQ](https://ofac.treasury.gov/faqs/topic/1641) says SDN data are available in XML, CSV and other machine-readable formats.
- OFAC says the online Sanctions List Search application is meant for individual manual searches, not automated continuous querying. Automated systems should use the published data files: [OFAC FAQ on automated use](https://ofac.treasury.gov/faqs/topic/1636).
- OFAC publishes list-change/delta files, but its guidance advises database administrators to periodically refresh from complete list files rather than relying solely on incremental changes: [OFAC delta-file FAQ](https://ofac.treasury.gov/faqs/90/).

## 3. Project fit and coverage

**Primary role:** sanctions and restricted-party reference data.  
**Mode:** indirect cross-mode compliance context.  
**Geography:** US sanctions jurisdiction and designated persons/entities/vessels/aircraft; not a general global risk or safety list.  
**Time behaviour:** updated when sanctions designations change; machine-readable full lists and delta files are available.

This might matter if a company, supplier, vessel, aircraft or counterparty is screened for sanctions exposure. It does not identify a physical supply-chain disruption or a transport hazard. Whether US sanctions screening belongs in this academic project's scope is a separate policy decision.

## 4. Access, cost and rights

The list files are publicly downloadable; no API key is indicated for ordinary file downloads. The Search application must not be automated as a continuous query interface. Preserve official identifiers, program/list membership, aliases, addresses and list update timestamp. Reuse and attribution should be checked against current OFAC terms and applicable law.

## 5. Limitations and risks

- OFAC is a US list and does not replace Indian, UN, EU or other applicable sanctions obligations.
- Name matching is error-prone; false positives and aliases need careful human review.
- A listed party is a compliance issue, not proof of a disruption event.
- Lists change and can remove entries; keep dated snapshots and change history.
- Do not label an entity sanctioned by all jurisdictions when it appears only on an OFAC list.

## 6. B2 disposition

**Defer from the transport-disruption source set; retain only as an optional compliance-reference dataset** if sanctions/entity screening is explicitly in scope. It should not be included in the initial operational event pipeline.

## 7. Unresolved questions

1. Is entity/supplier/vessel sanctions screening actually a stated project requirement?
2. Which jurisdictions' sanctions regimes are relevant to an India-based academic demonstration?
3. How will exact-name, alias and fuzzy matches be reviewed to avoid false accusations?
4. What list snapshots and update deltas must be retained for reproducibility?

## Sources

- [OFAC Sanctions List Service](https://ofac.treasury.gov/sanctions-list-service)
- [OFAC list file formats](https://ofac.treasury.gov/faqs/topic/1641)
- [OFAC automation FAQ](https://ofac.treasury.gov/faqs/topic/1636)
- [OFAC delta files](https://ofac.treasury.gov/faqs/90/)
- [B1 consolidated matrix, row 53](../../source-screening-stage-b1.md)
