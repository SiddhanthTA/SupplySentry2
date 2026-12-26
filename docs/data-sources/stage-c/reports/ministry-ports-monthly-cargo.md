# Stage C — Ministry of Ports Monthly Cargo Statistics for Major Ports

**Research date:** 2026-12-25  
**Branch:** `phase-2/source-feasibility`  
**Source role:** Monthly port-level cargo throughput benchmark and aggregate commodity context  
**Transport mode:** Maritime  
**Pilot:** Chennai Port and Kamarajar Port, assessed separately  
**Status:** **USER-RUN RETEST RECORDED; CONFIGURED QUALITY GATE PASSED; ALTERNATIVE-LAYOUT DUPLICATE-LABEL DIAGNOSTIC STILL OPEN; RIGHTS REVIEW OPEN**

## 1. Purpose and project fit

The Ministry of Ports, Shipping and Waterways publishes monthly Cargo Handling Status reports for Major Ports through its Transport Research Wing (TRW). TRW says it collects monthly information from the 12 Major Ports, scrutinises and validates the collected data for consistency and comparability, and disseminates monthly cargo-handling publications.

For SupplySentry2, this is a **monthly aggregate benchmark**, not an operational alert feed. Its useful contribution is a comparable monthly cargo-throughput context for Chennai and Kamarajar. It may help describe the scale and broad cargo profile of the pilot ports and compare activity across reporting periods. It does not identify individual vessels or shipments and should not be used as a proxy for daily berth queues, live congestion or an incident.

The current report family has two distinct tables:

1. **Table 1 — Major Port-wise Monthly Cargo handled:** port-level total cargo split into Overseas, Coastal and Total, with the current reporting month and cumulative April-to-current-month financial-year values. It also contains prior-year comparison values, percentage shares and percentage changes.
2. **Table 2 — Commodity-Wise Cargo handled by Major Ports:** commodity-level totals aggregated across all Major Ports. It is not a port-by-commodity cross-tab.

This distinction is central to the source's value. Table 1 answers “how much cargo did Chennai or Kamarajar handle?” Table 2 answers “how much of each listed commodity did all Major Ports handle?” The report does **not** answer “how much lithium, nickel, cobalt, graphite or copper passed through Chennai or Kamarajar?” No port-specific commodity allocation is exposed in these tables.

## 2. Official publication route and documentation review

### Official pages

- TRW overview and publication information: `https://www.shipmin.gov.in/division/transport-research`
- TRW publication listing (selected live index): `https://shipmin.gov.in/node/2017`
- Monthly Major Ports report page: `https://www.shipmin.gov.in/transport-reseach/monthly-cargo-traffic-handled-major-ports`

The TRW overview says it receives data from 12 Major Ports, validates the information for consistency/comparability, and publishes monthly cargo-handling status reports. The publication listing inspected on 25 December 2026 showed the November 2026 and October 2026 Major Ports reports as the latest two distinct monthly periods. The October description is abbreviated as “Major” in the listing rather than “Major Ports”; the probe therefore filters the Major-versus-Non-Major wording without requiring the word “Ports” to appear in every row.

The probe discovers the current direct PDF links from the official listing at run time. It does not hard-code a report-file URL and does not follow the archive or download non-major-port reports.

### Desk-reviewed report examples

The November and October 2026 reports were inspected as documentation examples before preparing the user-run probe. Their Table 1 examples show:

| Reporting period | Chennai total cargo (tonnes) | Kamarajar total cargo (tonnes) |
|---|---:|---:|
| November 2026 (A) | 5,193,672 | 4,128,541 |
| October 2026 (A) | 5,063,260 | 4,704,450 |

These are **documentation-review values**, not the outcome of the pending user-run Stage C probe. They are not interpreted here as evidence of a sustained trend. Both reports label current-period values as Advance Estimates (A) and comparison-period values as Provisional (P); preserve these status labels when comparing or reporting the figures.

### Table 1 structure and a Kolkata hierarchy rule

Table 1 provides the following eight numeric fields for each row/category:

- cargo handled in the same month of the prior year (tonnes);
- cargo handled in the current month (tonnes);
- current-month percentage share;
- percentage change in the current month over the same month of the prior year;
- cumulative April-to-current-month cargo in the prior financial year (tonnes);
- cumulative April-to-current-month cargo in the current financial year (tonnes);
- current cumulative percentage share;
- cumulative percentage change over the matching prior-year period.

The monthly percentage change is a **same-month year-over-year comparison**, not a month-on-month change. The April-to-current-month figures are cumulative financial-year values, not a single month's cargo.

A specific hierarchy must be preserved in the Kolkata section. The report displays **SMP Kolkata** as an aggregate and also shows its components, **KDS (Kolkata Dock System)** and **HDC (Haldia Dock Complex)**. Do not add SMP Kolkata, KDS and HDC together as three separate major-port authorities. The probe checks whether SMP Kolkata equals KDS + HDC for Overseas, Coastal and Total across the numeric tonnage fields. For the all-major-port reconciliation, it uses SMP Kolkata once plus the other 11 major-port authorities.

### Table 2 structure and limitations

Table 2 lists all-major-port cargo by commodity category, including POL crude/products, LPG or LNG, coal categories, iron ore pellets/fines, fertilizer categories, food grains excluding pulses, edible oil, other ores, pulses, sugar, cement, iron and steel, project cargo, other commodities and container tonnes. Container TEUs are reported separately as a count, not tonnes.

The Table 2 page does not contain a port identifier or a port dimension. Its commodity totals cannot be joined to the Chennai/Kamarajar rows in Table 1. Generic labels such as “Other Ores” do not identify a specific mineral and must not be interpreted as lithium, nickel, cobalt, graphite, copper or rare-earth cargo.

## 2A. Live publication-index and current-layout recheck — 2026-12-25

The official [TRW publication index](https://shipmin.gov.in/node/2017) was rechecked during preparation of the user-run batch. It currently lists the November 2026 Major Ports report and the October 2026 Major report as the two latest distinct Major Ports periods. The October entry omits the words “Ports” in its description, confirming why the probe must exclude Non-Major entries without requiring one exact title string.

The official [November 2026 PDF](https://shipmin.gov.in/sites/default/files/Cargo%20handled%20at%20Major%20Ports%20November%202026.pdf) has 10 pages. Its title period is on page 1, Table 1 is on page 9 and Table 2 is on page 10. The prepared probe's heading-based page detection is the primary method; its bounded ten-page fallback uses zero-based page indexes 8 and 9. The report's Table 1 contains separate Chennai and Kamarajar rows, and Table 2 keeps container tonnes and TEUs as different measures. The official PDF's text layer confirms the table labels and current-month/yield-to-date field layout used by the parser.

This was a documentation and parser-design recheck only. **No live probe request or local execution was performed as part of this recheck.** The user-run probe remains pending. The latest report periods are discovered dynamically at execution time, so the user should rely on the run's own `summary.json`, not assume November/October will still be the latest when they run it.


## 2B. First user-run result and parser correction — 2026-12-25

### User-run evidence (run 20261225T112858Z)

The user's first local run successfully retrieved the official publication index and both selected PDFs:

- 3/3 allowed GET requests completed successfully: one index and two PDF downloads.
- The index yielded 21 HTML table rows, eight distinct Major Ports monthly periods, and selected November 2026 and October 2026.
- Both PDFs returned HTTP 200, passed the %PDF- signature check, and contained ten pages.
- pypdf 7.4.2 extracted text in both layout and plain modes without extraction exceptions.
- No retrieval warnings or HTTP/inspection errors were reported.

This is a successful bounded retrieval and PDF-text extraction result. It is **not** a successful initial table-parse result.

### Initial parser failure

The original probe reported 14 port rows rather than the expected 42 detail rows, and only one of the three all-major-port aggregate rows. It therefore could not populate complete Chennai/Kamarajar Overseas, Coastal and Total values. The plain-mode commodity parse also missed the Container TEUs row. The probe nevertheless printed zero warnings and zero errors because its original run status only accounted for request and PDF-inspection exceptions, not failed table-completeness checks.

Review of the user's four extracted-text files identified two different PDF text-layer layouts:

- Plain mode prints a port name on a separate line, followed by its three category rows. The port name must remain active as context for all three rows.
- Layout mode vertically merges the port-name cell and prints the label once alongside the middle category row. The three category rows must be read as a group.
- The Container TEUs values can follow the Container Tonnes values on the same plain-text line, or appear on a separate layout-mode line. They must be parsed as an independent eight-value measure.
- In layout mode, the Food Grains row can be printed as “Food Grains excluding” followed immediately by its values, with “Pulses” appearing separately as a visual continuation. That is not the separate Pulses commodity row.

### Parser v1.1.1 correction

The probe and test package have been updated on branch phase-2/source-feasibility:

1. Added stateful plain-text parsing for port names on separate lines.
2. Added layout parsing for three-row groups with vertically merged port labels, including the all-major-port aggregate.
3. Corrected commodity extraction for the Food Grains label and independently parsed Container TEUs, with TEU-specific field names and an explicit `unit: TEUs` marker so TEU counts are never labelled as tonnes.
4. Changed extraction-mode selection to prefer complete structures and successful arithmetic checks, not the raw number of regex matches.
5. Added an explicit fail-closed quality gate. It requires 42/42 port detail rows, all three aggregate rows, separately represented Chennai and Kamarajar, all 24 Table 1 hierarchy/authority arithmetic checks, all expected Table 2 labels, no duplicate labels, and a passing commodity-tonnage reconciliation.
6. A failed quality gate is now recorded in the summary and terminal output, emits a warning and makes the probe exit non-zero. An HTTP/PDF retrieval pass can no longer be mistaken for a data-quality pass.
7. Added offline regression tests for plain and layout port-table shapes, Kolkata hierarchy and total reconciliation, the joined and separate-line Container Tonnes/TEUs layouts, the split Food Grains label, TEU-specific field names, and rejection of incomplete rows.

### Offline replay against the user's supplied run

The corrected parser logic was replayed against all four extracted-text variants in the supplied ZIP: October layout, October plain, November layout and November plain. Each yielded:

| Check | Result for each of the four variants |
|---|---:|
| Table 1 port detail rows | 42 / 42 |
| Table 1 aggregate rows | 3 / 3 |
| Kolkata hierarchy + 12-authority reconciliation | 24 matches; 0 mismatches; 0 not-comparable |
| Table 2 labels, including Total and Container TEUs | 22 / 22 |
| Table 2 tonnage reconciliation | MATCH |
| Chennai and Kamarajar Total rows | Both present and separate |

The pilot-port current-month total values recovered from those text files are:

| Reporting period | Chennai (tonnes) | Kamarajar (tonnes) |
|---|---:|---:|
| October 2026 | 5,063,260 | 4,704,450 |
| November 2026 | 5,193,672 | 4,128,541 |

This replay validates the corrected parsing logic against the already downloaded files. It does **not** replace the required user-run end-to-end rerun of the committed probe v1.1.1. No additional live request was made during the code correction. The refreshed probe still uses the same maximum of three sequential GETs and writes output locally.

### Rerun commands

After pulling the latest phase-2/source-feasibility branch, run the offline regression suite first:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_ministry_ports_monthly_cargo.py
~~~

Then run the bounded live probe:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ministry_ports_monthly_cargo.py
~~~

A successful rerun should print Data quality gate: PASS and should exit with code 0. Send the complete terminal output and the new summary.json. Keep the downloaded PDFs, extracted text and summaries local and do not commit them.

## 3. Usage terms and interpretation

### Copyright

The Ministry's [Copyright Policy](https://www.shipmin.gov.in/en/footer/copyrightpolicy) states that website material may be reproduced free of charge in any format or media without specific permission when it is reproduced accurately, is not used in a derogatory or misleading context, and prominently acknowledges the source. This permission does not extend to material identified as third-party copyright; permission must be obtained from the relevant rights holder.

### Terms and conditions

The Ministry's [Terms and Conditions](https://www.shipmin.gov.in/en/footer/term-and-condition) advise users to verify ambiguities and disclaim liability for losses arising from use of website information. The pages reviewed do not spell out a request cadence or a specific blanket entitlement for recurring automated retrieval, persistent database storage, derived analysis, public dashboard display or redistribution. The copyright policy is helpful for accurate attributed reproduction, but it should not be stretched into an unqualified approval for every automated or downstream use.

For this Stage C screen, retrieve only the latest two reports using a maximum of three sequential GET requests. Keep downloaded PDFs, extracted text and summaries local and excluded from Git. Before any recurring collection or product use, review the report PDFs for third-party material and confirm the proposed automated/storage/display pattern with the Ministry where needed.

### Meaning and limitations

- The reports are monthly aggregate administrative cargo statistics supplied through the Ministry's reporting process, not live operational feeds.
- “Advance Estimates” and “Provisional” statuses may change; preserve what the PDF says rather than silently treating figures as final.
- Cargo handled is not a shipment manifest, bill of lading, vessel call record, individual vessel identity or proof of supply-chain disruption.
- A fall or rise in a monthly port total does not establish the reason for the change.
- The aggregate commodity table cannot identify commodities handled at a specific port.
- The report's stated tonne values and TEU counts are different measures and must not be combined.

## 4. Consolidated bounded experiment

The dedicated probe is:

`experiments/source-probes/stage-c/probe_ministry_ports_monthly_cargo.py`

The probe uses Python 3.12 and the pinned `pypdf` dependency. It retrieves the official publication index once, selects the latest two distinct monthly Major Ports report periods with direct download links, then downloads each PDF once. It does not paginate, browse the archive, fetch Non-Major Ports reports, use OCR, retry, or change the database.

### F1 — Official index and report-period selection

Retrieve the official TRW publication listing once. Parse its server-rendered publication table and record:

- HTTP status, content type, response size and request duration;
- number of table rows parsed;
- Major Ports monthly-report entries with parseable month/year and direct PDF links;
- duplicate reporting periods and skipped/unparsed Major Ports-looking rows;
- website last-modified metadata when present;
- the latest two distinct report periods and their listing descriptions.

The live listing contains minor wording variation (for example, “Major Ports” versus “Major”); the probe excludes Non-Major rows and does not require a fixed full title.

### F2 — Bounded PDF retrieval and integrity

For each selected period, record:

- direct URL, final URL, HTTP status, content type, response bytes and duration;
- actual `%PDF-` signature and SHA-256;
- PDF metadata and page count;
- saved local path.

Safety limits: one index GET + at most two PDF GETs (three sequential GETs total), 45-second timeout, 8 MiB index cap and 4 MiB per-PDF cap. Only HTTPS requests and redirects to `shipmin.gov.in` / `www.shipmin.gov.in` are permitted. No automatic retries. Stop after 401, 403 or 429. Do not work around an access-control or rate-limit response.

### F3 — Report period, table pages and extraction

Check the report's first-page title period against the period parsed from the listing. Record page count and PDF metadata. Extract text in both `layout` and plain modes using `pypdf`, recording errors and text lengths.

Identify the numbered Table 1 and Table 2 pages using their table headings, with the current ten-page report layout as a bounded fallback only. Record whether the expected headings and units are present. Save extracted text locally for manual review if the parser cannot recover the expected structures.

No OCR is attempted. A parse failure is an explicit result, not a reason to guess values from the PDF image.

### F4 — Table 1 port-level extraction

Parse each listed port's Overseas, Coastal and Total rows, preserving the eight source fields. Record:

- expected and parsed port/category rows;
- missing or duplicate port/category labels;
- source-period title and current-versus-prior estimate statuses;
- Chennai and Kamarajar values separately;
- raw extracted row text and selected extraction mode;
- missing, ambiguous or non-numeric values.

The parser expects the report's 14 displayed labels, including SMP Kolkata, KDS and HDC. These are not 14 independent Major Port authorities; the Kolkata hierarchy is tested separately.

### F5 — Arithmetic and hierarchy reconciliation

Perform only explicit source-table checks:

1. Verify `SMP Kolkata = KDS + HDC` separately for Overseas, Coastal and Total and for the four tonnage fields (same month prior year, current month, prior-year YTD and current-year YTD).
2. Verify the all-major-port Total row against the 12-authority set: SMP Kolkata once, plus the other 11 Major Port authorities.
3. Keep percentage shares and percentage changes as published; do not sum them as tonnage.
4. Report an uncomparable check if a required row or numeric field is missing. Never coerce a missing value to zero to force a match.

### F6 — Table 2 commodity extraction

Parse the listed commodity rows and their eight source fields. Keep Container Tonnes and Container TEUs as distinct records and distinct units. Check expected labels, duplicate labels, the Total row and tonnage reconciliation. TEUs are excluded from tonne sums.

The probe also records whether the table text explicitly contains names of selected battery/critical-mineral terms. A missing term is not proof that the commodity never passed through a port; it only means this report table did not identify it by that term.

### F7 — Cross-period and pilot usefulness

Compare the same named ports across the two latest report periods:

- Chennai and Kamarajar separately;
- monthly total cargo, Overseas and Coastal values;
- year-to-date values and the source's estimate status;
- report period versus the date the listing page was modified, where available.

Do not treat the website last-modified date as the exact publication timestamp for an individual report. Two periods are a small sample, not a complete historical coverage or revision study.

### F8 — Usage and interpretation gate

Keep the general copyright policy, third-party-material exception and terms review separate from technical retrieval. The probe cannot determine whether the Ministry considers a particular scheduled retrieval cadence or product workflow approved. No automated schedule, persistent product store, public display, redistribution or integration is created.

## 5. Run instructions

From the repository root in Windows PowerShell, first protect any uncommitted local changes and update the research branch:

```powershell
git status --short
git fetch origin
git switch phase-2/source-feasibility
git pull --ff-only origin phase-2/source-feasibility
```

Install the pinned PDF text-extraction dependency for Python 3.12:

```powershell
py -3.12 -m pip install -r .\experiments\source-probes\stage-c\requirements-ministry-ports.txt
```

Run the single-source probe:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ministry_ports_monthly_cargo.py
```

An optional output base folder can be supplied:

```powershell
py -3.12 .\experiments\source-probes\stage-c\probe_ministry_ports_monthly_cargo.py --output-dir "E:\SupplySentry2-StageC\ministry-ports-monthly-cargo"
```

Replace the example path with the actual external destination. The script creates a timestamped run folder inside it.

## 6. Expected local output and what to share

Default output:

`data/source-experiments/stage-c/ministry-ports-monthly-cargo/run_<UTC timestamp>/`

It contains:

- `summary.json`: run policy, index entries, report metadata, page/table extraction diagnostics, parsed Table 1 and Table 2 rows, pilot-port values, reconciliation checks, warnings and errors.
- `pdfs/`: the latest up to two downloaded official reports.
- `extracted-text/`: layout and plain extracted text for local manual inspection.

These are local experiment outputs and must not be committed to Git. Share the complete terminal output and `summary.json` for review. If the probe reports an extraction/table-parsing issue, also attach the affected PDF(s) so the page layout can be inspected. Do not send credentials; this probe needs no key or account.

## 7. Screening and disposition criteria

- **Technical retrieval pass:** official index and both available selected reports are retrieved within the bounded request policy, with valid PDF signatures and readable documents.
- **Period/schema pass:** each report title period matches the index period; expected Table 1 and Table 2 headings and units are identifiable.
- **Pilot coverage pass:** Chennai and Kamarajar are separately identifiable with Overseas, Coastal and Total values in both reports.
- **Quality pass:** expected port/category rows and commodity labels are assessed; Kolkata hierarchy and all-port totals are reconciled where data permit; missing or ambiguous fields remain explicit.
- **Conditional:** reports are accessible and useful but extraction/reconciliation has unresolved issues, only one period is available, rights/third-party material needs clarification, or publication/revision characteristics are insufficiently established.
- **Fail for the intended role:** the latest official reports do not contain usable separate Chennai and Kamarajar cargo figures, or the PDF structure cannot be extracted/reliably reviewed.
- **Not tested / blocked:** access, local dependency, network or a document issue prevents a valid sample. Do not bypass access restrictions.

A technical pass does not imply that this source is approved for production integration.

## 8. Official and supporting references

1. [TRW — Transport Research and publication frequency](https://www.shipmin.gov.in/division/transport-research)
2. [TRW Publications listing](https://shipmin.gov.in/node/2017)
3. [Monthly Cargo Traffic handled at Major Ports](https://www.shipmin.gov.in/transport-reseach/monthly-cargo-traffic-handled-major-ports)
4. [Cargo Handling Status for Major Ports — November 2026](https://www.shipmin.gov.in/sites/default/files/Cargo%20handled%20at%20Major%20Ports%20November%202026.pdf)
5. [Cargo Handling Status for Major Ports — October 2026](https://www.shipmin.gov.in/sites/default/files/Cargo%20handled%20at%20Major%20Ports%20October%2C%202026.pdf)
6. [Ministry Copyright Policy](https://www.shipmin.gov.in/en/footer/copyrightpolicy)
7. [Ministry Terms and Conditions](https://www.shipmin.gov.in/en/footer/term-and-condition)
8. [pypdf 7.4.2 on PyPI](https://pypi.org/project/pypdf/7.4.2/)


## 9. Final user-run retest reconciliation — 2026-12-25

The current Stage C progress matrix records the user's corrected v1.1.1 retest as run `20261225T115506Z`:

- Three bounded GET requests completed with HTTP 200: publication index and the two selected monthly report PDFs.
- Both selected PDFs were intact 10-page documents.
- The parser summary records 42 port-detail rows and 21 Table 2 rows.
- The configured data-quality gate returned **PASS**.
- An alternative-layout diagnostic still reports 13 duplicate labels. The selected-mode impact of that diagnostic has not been fully reconciled in the repository evidence, so it remains open and must not be silently treated as a confirmed data defect or as harmless noise.

This addendum synchronises the report with the latest result recorded in the Stage C progress matrix and workspace. The local PDF/text/summary artifacts were not committed, so this repository report records the supplied run summary rather than embedding the raw outputs. If D2 needs to adjudicate the 13-label diagnostic, inspect the user's local run summary and extracted-text variants; do not repeat the network retrieval solely for this documentation update.

**Reconciled Stage C interpretation:** the configured extraction quality gate passed for the selected run and the monthly dataset is a useful port-level/monthly context candidate. It remains conditional because Table 2 is all-major-port commodity aggregate, not a port-by-commodity table; monthly publication is not an operational feed; the alternative-layout diagnostic is unresolved; and intended automated retrieval, persistent storage, derived use and third-party material rights require review. This is not integration approval.
