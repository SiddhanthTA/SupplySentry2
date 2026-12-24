# Stage B source assessment — India Ministry of Ports monthly cargo traffic statistics

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; downloadable XLS workbook structure and complete history remain pending local retrieval.  
**Source role:** India maritime operations context — monthly cargo tonnage by major port, overseas/coastal split, commodity-group totals, and separate non-major-port statistics.

## 1. What the source provides

The Ministry of Ports, Shipping and Waterways (MoPSW), through its Transport Research Wing (TRW), publishes monthly and annual port/shipping/waterways statistics.

The relevant products include:
- **Cargo Traffic at Major Ports** dataset and metadata (XLS);
- monthly **Cargo Handling Status for Major Ports** reports;
- monthly **Cargo Handling Status for Non-Major Ports** reports;
- historical/basic port statistics and other separate port indicators.

The Transport Research Wing says it collects data from:
- 12 Major Ports;
- State Maritime Boards / State Directorates of Ports;
- Directorate General of Shipping;
- Shipping Corporation of India;
- Indian Oil Corporation;
- shipping companies in the private sector;
- shipbuilding/ship-repairing public and private sector entities;
- Inland Waterways Authority of India;
- National Crime Records Bureau and State Governments/Maritime Boards, among other agencies.

TRW says collected data are scrutinized and validated for consistency and comparability before compilation. It disseminates the results through annual, bi-annual and monthly publications.

## 2. Actual fields and measures visible in the monthly publication

The November 2026 Major Ports report is a 10-page PDF. It contains:
- monthly cargo handled by each of the 12 major ports;
- separation of **overseas cargo** and **coastal cargo**;
- total cargo handled;
- monthly comparison with the same month in the previous year;
- percentage change and percentage share;
- financial-year-to-date cumulative cargo (April–November 2026–27) against the prior-year equivalent period;
- commodity-group cargo totals and growth for the major-port system;
- port-level overseas and coastal cargo comparisons;
- historical trend charts.

The report labels Table 1 as major-port-wise monthly cargo handled **in tonnes**. It identifies the individual port and then provides rows for overseas, coastal and total cargo.

The November 2026 report's page 1 states that the 12 Major Ports provide monthly cargo information on the Ministry's Port Data Management Portal 2.0 (PDMP2.0). It reports November 2026 as Advance Estimates compared with provisional estimates for November 2025. It also presents April–November cumulative figures.

The report's commodity-level analysis gives totals for groups such as:
- containers (including TEU statistics in the narrative);
- coal (including coking and other coal);
- POL and crude products (including POL products, crude, LPG/LNG);
- foodgrains;
- fertilizer;
- iron ore;
- other commodities.

**Important granularity distinction:** the retrieved November report presents port-by-port cargo volumes by overseas/coastal/total, and commodity-group totals for the overall major-port system. It does not establish a full port × commodity × month matrix for every port. Do not assume the report identifies the amount of lithium, cobalt, graphite or a particular HS8 product handled at each individual port.

The Non-Major Ports publication is a separate report series. TRW describes the source agencies as State Maritime Boards/State Directorates of Ports. Exact fields and state-level breakdowns need a separate sample test before claiming the same level of detail as the Major Ports publication.

## 3. Why it might help SupplySentry2

This source can provide an official India-side reference for port cargo throughput.

Potential uses:
- understand monthly throughput trends at India's major ports;
- distinguish overseas cargo from domestic coastal cargo;
- identify ports with large cargo shares and changes in handling volumes;
- observe whether a port's total handled tonnage rises or falls compared with the previous year;
- provide context for major-port exposure and historical baselines;
- compare official monthly throughput with independent AIS-derived port activity estimates.

This source is not:
- a vessel-position or AIS feed;
- a daily congestion/queue-time feed;
- a port closure or berth availability notification;
- a shipment, container, bill-of-lading or supplier tracker;
- a live terminal operating system.

A fall in handled cargo is not by itself proof of a port disruption. It can reflect trade demand, cargo mix, seasonality, weather, policy, capacity, reporting changes or other causes.

## 4. Official access points

- Cargo Traffic at Major Ports dataset: https://www.shipmin.gov.in/en/content/cargo-traffic-major-ports
- Metadata for Cargo Traffic at Major Ports: https://www.shipmin.gov.in/en/content/metadata-cargo-traffic-major-ports
- Monthly Cargo Traffic handled at Major Ports: https://www.shipmin.gov.in/transport-reseach/monthly-cargo-traffic-handled-major-ports
- Monthly/annual/bi-annual TRW publication index: https://www.shipmin.gov.in/en/publication/trw-publication
- Transport Research Wing page: https://www.shipmin.gov.in/division/transport-research
- November 2026 Major Ports report: https://www.shipmin.gov.in/sites/default/files/Cargo%20handled%20at%20Major%20Ports%20November%202026.pdf
- Copyright policy: https://www.shipmin.gov.in/en/footer/copyrightpolicy
- Disclaimer: https://www.shipmin.gov.in/en/footer/disclaimer

The November 2026 report and downloadable datasets are published under the Ministry's official website.

## 5. Access method and API status

### Public files and reports

The Ministry website provides:
- direct downloadable XLS workbook for the historical **Cargo Traffic at Major Ports** dataset;
- separate XLS metadata workbook;
- monthly PDF publications for major and non-major ports;
- annual/bi-annual TRW publications and downloadable reports.

The TRW publication page lists monthly cargo reports for both Major and Non-Major Ports. At the time of this review it listed November 2026 reports for both series, followed by October, September and earlier 2026 monthly reports.

### API

**No public, documented REST/JSON/XML API for these Ministry port statistics was found in the official material reviewed.**

The historical dataset is published as an Excel workbook, while monthly reports are published as PDF files. The Ministry's Port Data Management Portal 2.0 is named as the collection point used by the Major Ports, but the reviewed public pages do not describe an external developer API or grant external read access to that operational portal.

Do not assume PDMP2.0 itself is a public API. Do not reverse engineer internal portal calls or attempt access to operational port systems without authorization.

## 6. Formats and data structure

Officially listed formats:
- **XLS** for the historical Cargo Traffic at Major Ports dataset;
- **XLS** for its separate metadata file;
- **PDF** for the monthly major/non-major port cargo reports;
- HTML publication index for browsing and linking to the files.

The exact sheet names, columns, row count, time coverage, missing-value conventions, unit definitions and port-code mapping in the historical XLS workbook were not inspected because the hosted research environment could not retrieve the file.

The monthly November 2026 PDF has a visible structured table with:
- serial number;
- port name;
- overseas cargo;
- coastal cargo;
- total cargo;
- comparison with previous-year period;
- percent share;
- percent change;
- cumulative current and prior financial-year cargo.

The table units are tonnes. Other report charts use MMT (million metric tonnes) and TEU for container traffic; these units should not be combined without explicit conversion.

## 7. Geographic and port coverage

### Major Ports
- The Ministry report states there are **12 Major Ports** under MoPSW.
- The November 2026 table lists port-level statistics for:
  - SMP Kolkata (including KDS and HDC sub-port sections);
  - Paradip;
  - Visakhapatnam;
  - Kamarajar;
  - Chennai;
  - V.O. Chidambaranar (V.O.C.);
  - Cochin;
  - New Mangalore;
  - Mormugao;
  - Mumbai;
  - Jawaharlal Nehru Port Authority (JNPA);
  - Deendayal.

The source includes both overseas and coastal cargo. It is India-only and does not cover foreign ports.

### Non-Major Ports
A separate monthly report series covers non-major ports. TRW describes State Maritime Boards/State Directorates of Ports as key source agencies. Do not assume that the non-major series has the same port-level granularity or completeness as the major-port series without examining a sample file.

## 8. Update frequency and historical depth

- TRW states that cargo handling status for Major Ports and Non-Major Ports is published **monthly**.
- At the time of review, the publication index listed the **November 2026** monthly reports for both major and non-major ports.
- The November 2026 Major Ports report uses Advance Estimates for November 2026 and compares them with provisional estimates for November 2025.
- The publication page includes monthly reports for prior months, at least through the visible 2026 monthly entries.
- An older monthly report contains a 10-year historical trend chart from FY 2016–17 to FY 2025–26.
- The historical Cargo Traffic at Major Ports XLS and its metadata are separately listed, but their exact temporal span could not be verified in this hosted pass.

The Ministry's Transport Research Wing describes the publication family as monthly, annual and bi-annual. The month-to-month report is the current operationally relevant release; the long historical workbook may be more useful for trend baselines but needs a local inspection.

## 9. Pricing, authentication and request limits

- The public XLS dataset, metadata XLS and monthly PDF reports are listed as downloadable files.
- No API key, account login or paid subscription is stated for public downloads.
- No public API exists in the documentation reviewed; consequently, no API requests-per-second, requests-per-day or monthly API quota is published for this source.
- The website's numeric download/request rate limit was not found in the material reviewed.
- No paid tier was identified for the public statistical files.

Do not treat the absence of a published numerical quota as permission for high-frequency automated downloads. A reasonable collector would check the monthly publication index on a modest schedule and retrieve a new report once it becomes available.

## 10. Licensing and reuse

The Ministry website's Copyright Policy says material featured on the site may be reproduced free of charge in any format or media without specific permission, provided:
- the material is reproduced accurately;
- it is not used in a derogatory or misleading context;
- where published/issued to others, the source is prominently acknowledged.

The policy explicitly excludes material identified as third-party copyright; permission for that material must be obtained from the relevant rights-holder.

This is comparatively permissive for the Ministry's own published statistical content. Still:
- check the specific XLS/PDF for any third-party content or notices;
- preserve Ministry/TRW attribution, publication title, month/year and access date;
- do not imply official endorsement of SupplySentry2;
- do not modify values while presenting them as unmodified official figures.

## 11. Data quality and interpretation risks

Strengths:
- official government statistical compilation;
- TRW says source data are scrutinized for consistency/comparability;
- port-wise monthly cargo volumes;
- overseas/coastal split;
- financial-year-to-date comparison and market-share/growth measures;
- commodity-group cargo context;
- separate major and non-major port report series;
- public XLS historical dataset and public reproduction policy.

Limitations:
- monthly, not live;
- only cargo throughput, not vessel positions, berth queues, shipment-level movements or exact port operating status;
- November 2026 is labelled Advance Estimates and compared with provisional prior-year estimates;
- the major port report's commodity analysis is not proven to be port × commodity granular;
- non-major report schema and completeness need separate testing;
- historical XLS workbook sheet/field structure and coverage are unverified;
- monthly PDF table values are not a complete high-frequency time series;
- values in tonnes, MMT and TEU have different meanings;
- port-level cargo decline is an indicator for follow-up, not a confirmed cause of disruption.

## 12. Complementarity with PortWatch and other sources

This dataset has a clear, distinct role from IMF PortWatch:

| Source | What it measures |
|---|---|
| IMF PortWatch | AIS-derived estimates of daily port activity / vessel-call indicators and shipping activity |
| MoPSW/TRW cargo statistics | Official monthly cargo tonnage handled by Indian major and non-major ports |

They can complement one another:
- PortWatch can highlight an unusual change in activity at a port on a daily basis.
- TRW cargo statistics can provide a more official monthly cargo-throughput reference.
- A large difference between the two can be investigated, but their units and methodologies differ. PortWatch vessel-call/activity estimates are not tonnes of cargo; monthly reported throughput is not individual vessel calls.

Other complementary sources:
- NGA World Port Index / UN/LOCODE: port locations and IDs;
- AIS sources: vessel positions and calls;
- weather/disaster sources: possible external context;
- DGFT/UN Comtrade/TRADESTAT: goods trade and policy context.

This dataset does not replace PortWatch or AIS. It could validate/ground the Indian port trend layer and extend coverage to non-major ports.

## 13. Practical testing status

**Completed:** reviewed the official Major Ports Cargo Traffic dataset page and metadata page, TRW publication index, Transport Research Wing data description, current November 2026 Major Ports report, and Ministry copyright policy. Read the November report's port-wise monthly table and commodity-group summaries, including the published units and estimate status. The PDF was inspected as both extracted text and rendered page images.

**Not completed:** the historical XLS workbook and metadata XLS could not be retrieved by the hosted web/runtime tools in this session. The direct official XLS link was resolved but the download failed; this is a research-environment/tool access limitation, not evidence that the file is unavailable through a normal browser or local PowerShell. The workbook sheet structure, data rows, historical coverage, missing values and update history remain unknown. No API endpoint test applies because no public API was documented.

For a later Stage C local test:
1. open the official dataset page and download the linked `Cargo Traffic at Major Ports.xls`;
2. download its separate metadata XLS;
3. record file size, sheet names, row/column counts and last date/financial year;
4. inspect port names/codes, cargo measures, tonnes/other units, overseas/coastal breakdown and any commodity columns;
5. compare one workbook month against the November 2026 monthly PDF;
6. inspect whether values are revised and whether advance/provisional/final labels are carried in the file;
7. download one Non-Major Ports monthly report and compare its fields and state/port coverage;
8. preserve the original files and metadata, while citing MoPSW/TRW.

Example PowerShell retrieval test (run locally; save only public files):
```powershell
$uri = "https://www.shipmin.gov.in/sites/default/files/Cargo%20Traffic%20at%20Major%20Ports_0.xls"
$out = Join-Path $PWD "Cargo-Traffic-at-Major-Ports.xls"
Invoke-WebRequest -Uri $uri -OutFile $out -Headers @{ "User-Agent" = "SupplySentry2 feasibility research" }
Get-Item $out | Select-Object Name, Length, LastWriteTime
Get-FileHash $out -Algorithm SHA256
```

No credential should be required for that public file. If the direct URL fails locally, download through the official dataset page and share only the sanitized HTTP status/error text, not browser cookies or private tokens.

## 14. Provisional assessment

**Provisional fit: useful official India maritime throughput baseline; supporting source, not a live maritime disruption feed.**

Reasons to keep:
- official monthly port statistics;
- port-by-port cargo tonnes for all 12 major ports;
- overseas/coastal split;
- commodity-group cargo context;
- separate non-major port publications;
- public XLS dataset and Ministry reproduction policy;
- distinct methodology that complements AIS-derived PortWatch activity.

Reasons to constrain:
- monthly lag and advance/provisional estimates;
- no live vessel/queue/closure information;
- major-port commodity breakdown is not confirmed at individual-port × commodity granularity;
- non-major port coverage/schema must be checked;
- exact historical XLS schema/range is unverified;
- no documented public API.

**Stage B disposition:** retain as a medium-priority India maritime supporting/reference source. It deserves a Stage C workbook test if India port exposure matters. It is complementary to PortWatch because it reports cargo tonnage rather than AIS-derived activity, but do not count the two as interchangeable measures or use monthly cargo trends as proof of a current disruption.
