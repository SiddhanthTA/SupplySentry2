# Stage C — Indian Ports Association Daily Vessel-Position Reports

**Research date:** 2026-12-25  
**Branch:** `phase-2/source-feasibility`  
**Source role:** Dated operational port snapshot / vessel queue context  
**Transport mode:** Maritime  
**Pilot:** Chennai Port and Kamarajar Port, assessed separately  
**Status:** **PROBE PREPARED; USER-RUN TEST PENDING**

## 1. Purpose and project fit

The Indian Ports Association (IPA) publishes operational reports for Indian major ports, including dated "Daily Vessels Position All Ports" documents. These are one-page PDF snapshots, not a public vessel AIS API.

The table gives two aggregate counts for each listed port:

- **At Berth:** the report labels this as "working vessels waiting for sailing".
- **At Anchorage:** the report labels this as "waiting for berthing".
- **Remark:** short free-text operational notes, commonly describing waiting/berthing readiness or other constraints.

These fields describe a snapshot at the report's stated "as on" date. They do not provide vessel names/identifiers, AIS tracks, arrival/departure timestamps, individual ETAs, cargo manifests or shipment status. The remarks are not a controlled event taxonomy.

For SupplySentry2, the potential contribution is local operational queue context for Chennai and Kamarajar. This is meaningfully different from IMF PortWatch's AIS-derived daily aggregate port-call and estimated trade measures. IPA may add more direct berth/anchorage context, but neither source should be treated as vessel-level tracking.

## 2. Official publication route and desk review

The official [IPA Reports and Statistics page](https://ipa.org.in/reports-statistics) presents a table of operational reports with a title, a publication/listing date and a direct Download link. The latest daily vessel-position items visible during this review were:

| Report "as on" date | Date shown in listing | Chennai: at berth / anchorage | Kamarajar: at berth / anchorage |
|---|---|---:|---:|
| 24-Dec-2026 | 24-Dec-2026 | 8 / 4 | 6 / 1 |
| 23-Dec-2026 | 24-Dec-2026 | 10 / 4 | 5 / 1 |
| 22-Dec-2026 | 24-Dec-2026 | 9 / 5 | 4 / 3 |
| 18-Dec-2026 | 22-Dec-2026 | 13 / 3 | 6 / 3 |

These values were checked in the publicly linked one-page PDFs during documentation research. They are **desk-review examples only**, not the user's Stage C run results. Chennai and Kamarajar appear as separate rows in each of these examples.

The latest five distinct dated items shown by the live listing when inspected were 24, 23, 22, 21 and 18 December 2026. The sequence includes a gap between 21 and 18 December. Several reports were listed on the same publication date (for example, the 24, 23 and 22 December snapshots all appeared with a 24 December listing date). This shows why the report's "as on" date must be kept separate from the index's publication/listing date, and why "Daily" must not be assumed to mean a complete uninterrupted daily series.

The reports page appears to expose direct PDF links; no documented machine-readable API, RSS feed or structured data export was identified in the reviewed official material.

## 3. Access, format and tooling

### Official URL

- Reports index: `https://ipa.org.in/reports-statistics`
- Report files are linked from the index's Download action. The probe discovers these links from the official page rather than constructing file URLs or guessing page IDs.

### File characteristics

The desk-reviewed sample files were one-page PDFs with table structure and extractable text. Some search/catalogue representations append an unexpected `.xls` label to a PDF result, so the probe checks both the HTTP headers and the actual `%PDF-` file signature. It does not trust the filename extension alone.

The probe uses Python 3.12 and the pure-Python `pypdf` library to read the PDF text layer and metadata. PyPI's current `pypdf 7.4.2` release requires Python 3.10 or newer and publishes a platform-independent wheel. The dependency is pinned in `experiments/source-probes/stage-c/requirements-ipa.txt`. No OCR is performed. If the PDF has no usable text layer or the table layout cannot be parsed reliably, the result is reported for manual review rather than silently accepted.

## 4. Usage terms and reliability

### Copyright / reproduction

IPA's [Copyright Policy](https://ipa.org.in/copyright-policy) states that material on the site may be reproduced free of charge in any format or media without specific permission, provided it is reproduced accurately, is not used in a derogatory or misleading context, and the source is prominently acknowledged. It expressly excludes material identified as third-party copyright, for which permission must be obtained from the relevant rights holder.

This is a helpful reuse statement for IPA-owned report content. However, the policy does not expressly specify an automated request frequency, scheduled crawling allowance or API entitlement. The probe therefore makes only one bounded index request and up to five sequential document requests. It does not create a recurring downloader or fetch the report archive.

### Terms and reliability

IPA's [Terms and Conditions](https://ipa.org.in/term-condition) say website documents and information are for reference purposes and do not purport to be legal documents. IPA does not warrant the accuracy or completeness of website content and may update or correct it without notice. Its [Disclaimer](https://ipa.org.in/disclaimer) also disclaims liability arising from use of website data.

For the project, retain the original report date, listing date, source URL and file hash. Preserve remarks verbatim. Do not transform a free-text remark into a confirmed incident classification without separate corroboration. Before continuous automated retrieval or operational/public use, confirm whether any specific report contains third-party material and whether IPA has an applicable automated-access policy beyond the general copyright statement.

## 5. Consolidated bounded experiment

The dedicated probe is:

`experiments/source-probes/stage-c/probe_ipa_vessel_position.py`

It performs at most six sequential GET requests: one reports-index request plus up to five selected PDF downloads. It reads only the latest five unique "as on" dates discoverable from the first official report listing page. It does not paginate, construct guessed URLs, retry, download the archive, or alter the project database.

### F1 — Reports index and publication metadata

Retrieve the official Reports and Statistics page once. Parse the server-rendered report table and identify rows whose titles describe daily vessel-position reports.

Record:

- index HTTP status, content type, response bytes and duration;
- number of HTML table rows parsed;
- number of daily vessel-position entries with a parseable "as on" date and direct PDF link;
- title date separately from the listing/publication date;
- duplicate dates, unparseable daily-looking rows and missing direct download links.

Deduplicate by "as on" date and select the latest five unique snapshots. No pagination or broad historical archive traversal is attempted.

### F2 — Bounded PDF download and file integrity

For each selected report, make one GET request and record:

- final URL, HTTP status, Content-Type, Content-Length and downloaded bytes;
- actual `%PDF-` signature;
- file SHA-256;
- PDF metadata and page count.

The per-document safety cap is 1.5 MB and timeout is 35 seconds. A content-type/extension mismatch is recorded rather than assumed to be a different file format. Stop after HTTP 401, 403 or 429; do not retry or bypass access controls.

The original sample PDFs are saved locally under the run folder for audit. They must not be committed to Git.

### F3 — Report-date and schema validation

Use the PDF text layer to check:

- the embedded "as on" date against the title date from the index;
- expected table headings: Name of Port, At Berth, At Anchorage and Remark;
- page count and extracted text length;
- whether the expected Indian major-port rows can be identified.

No OCR is attempted. Layout-mode and plain text extraction are compared. The selection score prioritizes whether Chennai and Kamarajar both have their two counts, then header completeness, other complete port rows and total row count. If neither mode produces enough rows or required headers, the parse is explicitly flagged for manual review.

### F4 — Chennai and Kamarajar coverage

Parse the two pilot rows independently in every selected PDF. Preserve:

- exact source port label;
- At Berth count;
- At Anchorage count;
- free-text Remark, including wrapped lines;
- raw row line and extraction status.

Do not merge Chennai with Kamarajar or interpret a missing/blank count as zero. If the PDF layout makes a single count ambiguous, leave it unassigned and flag the row rather than guessing which column it belongs to.

### F5 — Whole-table quality and arithmetic checks

Where extraction permits, inspect all expected port rows and the TOTAL row. Report:

- missing or duplicate port labels;
- missing, ambiguous, non-numeric or negative counts;
- missing remarks separately from missing counts;
- whether the sum of parsed port counts reconciles with the published total for At Berth and At Anchorage.

If any port count is blank or could not be parsed, mark the total comparison as partial/uncomparable. Do not coerce missing values to zero to force the total to match.

### F6 — Continuity and freshness

Across the latest five unique snapshots, compare:

- report "as on" dates and date gaps;
- listing/publication date versus report date;
- whether both pilot ports appear with the same fields in each report;
- count changes and remarks across snapshots.

This is a small recent sample, not a claim that the provider publishes every calendar day. The report date is the snapshot date; the index date is the date shown by IPA for the listing. Both are retained separately.

### F7 — Use and interpretation gate

Assess the actual report against IPA's copyright policy, terms and disclaimer. Copyright policy supports accurate reproduction with prominent IPA acknowledgement except identified third-party material. The automated-access cadence and any third-party material remain separate checks.

## 6. Run instructions

From the repository root in Windows PowerShell, first protect any uncommitted work and update the research branch:

```powershell
git status --short
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility
```

Install the one pinned PDF text-extraction dependency for the Python 3.12 interpreter:

```powershell
py -3.12 -m pip install -r .\experiments\source-probes\stage-c\requirements-ipa.txt
```

Run the single-source probe:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ipa_vessel_position.py
```

An optional output base folder can be supplied:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ipa_vessel_position.py --output-dir "E:\SupplySentry2-StageC\ipa-vessel-position"
```

Replace the example path with the actual external destination. The script creates a timestamped run folder inside it.

## 7. Expected local output and what to share

Default output:

`data/source-experiments/stage-c/ipa-vessel-position/run_<UTC timestamp>/`

It contains:

- `summary.json`: request logs, listing entries, report metadata, parsed port rows, table-quality checks, total reconciliations, report-date gaps and warnings.
- `pdfs/`: the up to five downloaded original PDF samples, saved locally for audit.

The data directory is excluded from Git. Do not commit the PDFs or summary.

Please share the complete terminal output and `summary.json`. If the script reports that PDF text extraction or table parsing is incomplete, also share the specific PDF file(s) named in the warning so the layout can be checked manually.

## 8. Screening and disposition criteria

- **Technical retrieval pass:** the official index and at least three selected PDF files are retrievable under the bounded policy, have a valid PDF signature and can be opened.
- **Repeatable pilot coverage:** both Chennai and Kamarajar rows are present and separately identifiable in each successfully parsed report.
- **Parsing pass:** table headers, report dates, counts and remarks can be extracted with no material ambiguity; PDF page count and the source's TOTAL row are recorded.
- **Conditional:** PDFs are accessible but some dates, rows, counts, remarks or totals require manual review; or automated-access terms remain unclear.
- **Fail for the pilot role:** no useful direct PDF route exists, or the latest sample lacks the Chennai/Kamarajar rows needed for the intended context role.
- **Not tested / blocked:** access, local dependency, network or parsing prevents a valid sample.

The source is only a dated aggregate port snapshot. It is not vessel-level tracking, confirmed berth occupancy in real time, a delay/ETA feed, a cargo manifest or proof of abnormal congestion. A count at anchorage alone is not a disruption classification. No production integration decision is made in this report.

## 9. Official and supporting references

1. [IPA Reports and Statistics](https://ipa.org.in/reports-statistics)
2. [IPA Copyright Policy](https://ipa.org.in/copyright-policy)
3. [IPA Terms and Conditions](https://ipa.org.in/term-condition)
4. [IPA Disclaimer](https://ipa.org.in/disclaimer)
5. [IPA daily vessel position PDF — as on 24 December 2026](https://ipa.org.in/upload/page-pdf-file20261224174730603163411798114651.pdf)
6. [IPA daily vessel position PDF — as on 23 December 2026](https://ipa.org.in/upload/page-pdf-file20261224174702170285801798114622.pdf)
8. [IPA daily vessel position PDF — as on 18 December 2026](https://ipa.org.in/upload/page-pdf-file20261222113639393763661797919600.pdf)
9. [pypdf 7.4.2 on PyPI](https://pypi.org/project/pypdf/7.4.2/)
10. [Stage B2 IPA candidate report](../../stage-b2/candidate-reports/44-indian-ports-association.md)
9. [pypdf 7.4.2 on PyPI](https://pypi.org/project/pypdf/7.4.2/)
10. [Stage B2 IPA candidate report](../../stage-b2/candidate-reports/44-indian-ports-association.md)

## 10. User-run results and final disposition

Pending. Do not record endpoint, download, extraction or data-quality results until the user has run the dedicated probe and shared the terminal output and `summary.json`.
