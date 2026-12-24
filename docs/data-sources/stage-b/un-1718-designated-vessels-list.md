# Stage B source assessment — UN Security Council 1718 Designated Vessels List

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; currentness, legal reuse and any newer version require confirmation.  
**Source role:** Maritime-only sanctions reference — vessels designated under the UN Security Council's DPRK (1718) sanctions regime.

## 1. What this source provides

The 1718 Designated Vessels List is a vessel-specific list maintained by the UN Security Council Committee established pursuant to resolution 1718 (2006). It identifies ships subject to measures under specified DPRK sanctions resolutions.

The measures described by the UN include:
- asset-freeze measures applying to designated vessels as economic resources;
- de-flagging requirements in specified cases;
- direction to a port identified by the Committee in coordination with the port State;
- prohibition on designated vessels entering Member State ports, subject to stated exceptions;
- measures for vessels linked to prohibited activities, including transport of prohibited items from the DPRK.

This is a **narrow, regime-specific vessel list**, not a global blacklist of all sanctioned ships.

## 2. Official access and version evidence

- Official 1718 Designated Vessels List page: https://main.un.org/securitycouncil/en/sanctions/1718/materials/1718-Designated-Vessels-List
- PDF exposed by the official page: https://main.un.org/securitycouncil/sites/default/files/1718_designated_vessels_list_final.pdf
- 1718 Committee and measures: https://main.un.org/securitycouncil/en/sanctions/1718
- Resolution 2371 (2017): https://main.un.org/securitycouncil/en/s/res/2371-%282017%29

The official page links a PDF named **“1718 Designated Vessels List 4 June 2020”**. The PDF is 18 pages and numbers entries **1–59**. Most individual vessel designation dates shown in the file are from 2017–2018.

The page does not state a newer revision date in the text reviewed. Therefore, the currentness of the linked PDF is **not established**. Do not assume that the list has been actively maintained through December 2026 merely because the page is still accessible.

## 3. Data fields and format

### Officially exposed format

- PDF only on the official page reviewed.
- No XML, CSV, JSON, REST endpoint or API schema was found for this vessel-specific list.
- The list is human-readable and table-based. The underlying structure includes multi-row cells and multiple alternative vessel names/identifiers, making automated PDF extraction potentially error-prone.

### Fields visible in the PDF

- entry number;
- vessel name and alternative names;
- IMO number;
- MMSI number(s), when available;
- flag;
- call sign;
- vessel type;
- date of designation;
- other information/narrative;
- separate columns indicating which specific sanctions measure/resolution applies;
- links to vessel images or third-party vessel pages in some records.

Missing fields are often shown as `na`. Some records include several vessel names or multiple MMSIs. One row explicitly records a vessel name/identifier as “Does not exist”; some other entries note vessels reported broken up. These details should be preserved as source statements and independently checked, not silently cleaned away.

## 4. Geographic and entity coverage

- The list is specific to vessels designated under the UN Security Council's 1718 (DPRK) sanctions regime.
- It is not a global vessel sanctions dataset.
- It does not contain all UN sanctions affecting companies, individuals or vessels under other regimes.
- It does not include every vessel that may be restricted under a different country's sanctions regime.

Its maritime value is nevertheless high when a tracked vessel's IMO/MMSI/name matches a listed vessel. The IMO number is a much stronger identity key than vessel name alone.

## 5. Update frequency and history

- The official page describes the list and its legal basis, but does not publish a regular update interval for this PDF.
- The linked PDF filename indicates a 4 June 2020 document, with designation dates in the data mostly from 2017–2018.
- The general UN Security Council Consolidated List has its own update register/RSS, but the 1718 vessel-specific PDF is a separate document and its update behaviour must not be assumed to match the main consolidated list.
- No current delta file, versioned machine-readable archive or formal update API was found for this separate vessel list.

Before any operational use, the UN Secretariat/1718 Committee should be asked whether the 4 June 2020 PDF is still the current official vessel list and whether a newer machine-readable version exists.

## 6. Cost, authentication and technical limits

- The PDF is publicly linked from the UN Security Council website; no subscription fee or API key is stated for accessing it.
- No account is indicated as necessary for the public PDF.
- No API is documented for the vessel list.
- No request-per-minute, daily quota or download limit is published in the material reviewed.
- No guarantee of machine-readable download, push notification or service-level availability is documented.

## 7. Licensing and reuse

The official vessel-list page and PDF reviewed do not state an explicit CC BY, CC0 or equivalent data-reuse licence. Public visibility of a sanctions document should not be treated as blanket permission to mirror or redistribute the PDF/data. Confirm current UN website/content reuse terms before publishing raw records or exposing them from a public project API.

## 8. Data-quality and interpretation risks

Strengths:
- official UN committee source;
- vessel names and IMO numbers;
- alternative names, MMSIs, flags, call signs and vessel types in some entries;
- explicit linkage to the applicable resolution/measure columns;
- useful narrative context for why a vessel was designated.

Limitations:
- the available PDF appears old (4 June 2020);
- only 59 numbered entries in the retrieved document;
- several entries describe historical activity from 2017–2018;
- some vessels have multiple names/identifiers or incomplete data;
- a few rows contain “does not exist” or broken-up statements;
- no machine-readable API or structured CSV/XML is documented;
- no update cadence, exact currentness or public reuse licence was established;
- only the DPRK 1718 regime is covered.

The PDF's measure columns are important: not all entries indicate the same set of measures. Do not flatten them into one generic “banned vessel” flag.

## 9. Complementarity within SupplySentry2

Potential combination:
- this UN vessel list: designated vessel identity and specific UN measures;
- AIS provider: live/near-real-time vessel identity and positions;
- NGA World Port Index / UN/LOCODE: port references and location matching;
- OFAC SDN list: a separate US sanctions source with its own vessel entries.

Use IMO as the primary identity join wherever possible, then confirm name/flag/MMSI details. Do not infer that a vessel's historical appearance in AIS proves a prohibited voyage or that an old PDF entry is still current without checking the current designation.

## 10. Practical testing status

**Completed:** reviewed the official 1718 vessel-list page and linked 18-page PDF, including its first-page measure columns and the final entries. Confirmed that the file is titled with a 4 June 2020 date, carries 59 numbered entries and includes vessel names/aliases, IMO, optional MMSI, flags, call signs, vessel types, designation dates, narrative information and per-measure columns.

**Not completed:** no structured download/API exists in the documentation reviewed; the PDF has not been converted into a validated dataset. Its currentness and legal reuse terms remain unresolved. No live vessel identity matching was tested.

For any later test:
1. ask the UN Secretariat/1718 Committee whether the 4 June 2020 PDF remains current;
2. ask whether updated XML/CSV data exist;
3. if only PDF is available, extract tables locally and manually compare extracted records against the rendered pages;
4. validate every IMO and MMSI value and preserve original names/aliases;
5. record the source publication/version date and each measure column separately;
6. do not treat extraction errors or missing values as proof that no designation exists.

## 11. Provisional assessment

**Provisional fit: high semantic relevance to maritime vessel sanctions, but very low operational-readiness until currentness is confirmed.**

Reasons to keep:
- official UN vessel-specific designation source;
- useful IMO/MMSI identifiers for joining to AIS tracking;
- describes specific port-entry/asset-freeze measures;
- complements general sanctions lists.

Reasons to constrain:
- limited to the 1718 DPRK regime;
- linked PDF appears to date from June 2020;
- no API or machine-readable structured download found;
- no current update cadence or version history established;
- legal measures differ by entry and must be interpreted individually;
- reuse terms need confirmation.

**Stage B disposition:** retain as a conditional maritime reference candidate only. Do not use it as a continuously updated sanctions feed unless the UN confirms a current version or provides an update channel. It may be more appropriate as a manually curated/reference dataset than an automatically polled source.
