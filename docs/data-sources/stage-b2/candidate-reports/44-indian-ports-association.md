# Stage B2 candidate 44 — Indian Ports Association (IPA) vessel-position reports

**B1 inventory row:** 74  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_AND_SAMPLE_DOCUMENT_REVIEWED; repeatability, full content, automated access and reuse terms remain unverified.

## 1. What this is

The Indian Ports Association publishes operational reports, including daily vessel-position snapshots for major Indian ports. It is not a public vessel AIS API, but its daily PDF reports may expose aggregate port activity and vessel waiting/berthing counts.

## 2. Evidence reviewed

- IPA describes itself as the apex body associated with the Ministry of Ports, Shipping and Waterways. Its [Reports page](https://ipa.org.in/reports-statistics) lists operational reports.
- At the time of review, the page listed a report titled **Daily_vessels_position_All_Ports_(as_on_21_Dec_2026)**, published on 22 December 2026, along with prior dated reports. The page also lists monthly traffic reports.
- The linked one-page PDF for 21 December 2026 labels its columns as vessels at berth (working vessels waiting for sailing), vessels at anchorage (waiting for berthing), and remarks. It lists both Kamarajar and Chennai separately. The sample reports Kamarajar: 5 at berth and 2 at anchorage; Chennai: 12 at berth and 2 at anchorage. These are counts/status snapshots, not per-vessel identities or movement histories.
- The list of reports shows some dates missing or published in clusters. Therefore a daily title should not be interpreted as a guaranteed uninterrupted daily feed.

## 3. Project fit and coverage

**Primary role:** operational port-activity snapshot / vessel queue context.  
**Mode:** maritime.  
**Geography:** Indian major ports; sample explicitly includes Chennai and Kamarajar.  
**Time behaviour:** report-date snapshots published as PDFs; observed publication delays and gaps vary.

This source could be more operationally relevant to the Chennai pilot than monthly cargo statistics. Counts at berth and anchorage may support port congestion/queue context when observed over time. However, it cannot identify a specific vessel, cargo, arrival/departure timestamp, or reason for every waiting vessel. Remarks are short operational notes, not a standardized event taxonomy.

## 4. Access, cost and rights

The reports are publicly viewable/downloadable as PDFs from the IPA website. A documented API, RSS feed, machine-readable export or official automated-ingestion entitlement was not identified. A small document download/parsing workflow may be feasible, but repeatability, website terms, storage, display and republication rights must be checked before automation.

## 5. Limitations and risks

- PDF layout and wording are likely to require extraction and careful validation.
- Snapshot counts are aggregate; no vessel-level identity or AIS track is present in the inspected sample.
- Report publication dates can lag the nominal “as on” date and the list contains some gaps.
- A count at anchorage does not prove abnormal congestion without baseline, vessel mix and context.
- Short remarks may be ambiguous and should be preserved verbatim.
- This could overlap PortWatch, but it supplies a more frequent local snapshot; the two are not the same measure.

## 6. B2 disposition

**Promote to a high-priority conditional Stage C candidate for the Chennai pilot.** Its local port specificity and recent dated samples justify testing whether reports are published consistently and whether key fields can be parsed accurately. Do not describe it as an API or live vessel-tracking feed. It may be a valuable supplement to PortWatch if a small reliable historical sequence can be obtained.

## 7. Unresolved questions

1. How consistently are the reports published, and how large are the gaps?
2. Do Chennai and Kamarajar consistently appear with the same fields and labels?
3. Can PDF tables and remarks be parsed with high accuracy over a useful sample period?
4. Do IPA website terms permit automated downloads, local storage, derived analysis and dashboard display?

## Sources

- [IPA reports and statistics](https://ipa.org.in/reports-statistics)
- [IPA sample report — vessels position as on 21 December 2026](https://ipa.org.in/page/394/dailyvesselspositionallportsason21dec2026)
- [Direct one-page PDF sample](https://ipa.org.in/upload/page-pdf-file20261222113709419902501797919630.pdf)
- [B1 consolidated matrix, row 74](../../source-screening-stage-b1.md)
