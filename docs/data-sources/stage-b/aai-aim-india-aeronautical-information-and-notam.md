# Stage B source assessment — AAI AIM India / eAIP and NOTAM information

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; public aeronautical publications verified, but no open current NOTAM API/feed or machine-readable endpoint established.  
**Source role:** India-specific aeronautical information, official NOTAM context, airport/airspace restrictions and pre-flight information.

## 1. What AAI AIM India provides

Airports Authority of India (AAI) provides India's Aeronautical Information Service (AIS). The AIM India portal publishes aeronautical information products including:
- Aeronautical Information Publication (AIP / eAIP India);
- AIP amendments (AIP AMDT);
- AIP supplements (AIP SUP);
- NOTAM and Pre-Flight Information Bulletins (PIB);
- Aeronautical Information Circulars (AIC);
- checklists/lists of valid NOTAM;
- airspace-use planning information such as Airspace Use Plan (AUP) and Updated Airspace Use Plan (UUP), which are issued as NOTAM in the described process.

NOTAMs contain information about the establishment, condition or change of aeronautical facilities, services, procedures and hazards relevant to flight operations. In India they are originated by International NOTAM Offices (NOF) in Chennai, Delhi, Kolkata and Mumbai, with series for international, limited regional, domestic-only and general information.

The AAI eAIP also describes temporary segregated areas (TSA), temporary reserved areas (TRA), airspace-use arrangements and their activation/validity. This is relevant to airspace restrictions, but AIP/eAIP reference entries are not a substitute for the live notice stream that changes operational conditions.

## 2. Official portal and evidence

- AIM India portal: https://aim-india.aai.aero.in/
- eAIP India (publicly indexed eAIP HTML/PDF content): https://aim-india.aai.aero.in/eaip/
- AAI Aeronautical Information Service contact: `gmais@aai.aero`
- Chennai International NOTAM Office: `nofvomm@aai.aero`
- Delhi International NOTAM Office: `nofvidp@aai.aero`
- Kolkata International NOTAM Office: `nofvecc@aai.aero`
- Mumbai International NOTAM Office: `nofvabb@aai.aero`
- AAI ATFM portal (AUP/UUP access described in eAIP): https://www.atfmaai.aero/portal

The public eAIP pages are served as HTML; full amendment and supplement documents are also supplied as PDF. Some AIP information is downloadable directly. The portal is browser-facing and uses JavaScript for parts of its main navigation.

A recent eAIP issue indexed by the portal uses version 2.0 with an effective date of 29 October 2026. The publicly exposed cover/archive index pages inspected during this review were not consistent enough to confirm the latest effective cycle as of 24 December 2026. Do not assume the most recently indexed file is the currently effective operational publication; always check its effective date and issue status.

## 3. Geographic coverage

The AAI eAIP states that its aeronautical information responsibility covers:
- the entire Indian territory; and
- oceanic areas over the Bay of Bengal, Indian Ocean and Arabian Sea for which India has been assigned air traffic service responsibility by ICAO.

The AAI AIS service is described as a 24-hour service. Four International NOTAM Offices (Chennai, Delhi, Kolkata and Mumbai) receive/originate, collate, format, publish/store and distribute aeronautical information for the stated area.

This is an important India-specific complement to global sources such as FAA NMS or Cirium, but it is not global coverage.

## 4. Access and authentication

**Public publication access:** eAIP HTML pages, amendment records and many AIP supplement PDFs can be accessed through the public AIM India website.

**Operational NOTAM distribution:** the eAIP's GEN 3.1 states that NOTAMs and related monthly checklists are issued via the Aeronautical Fixed Service (AFS) to the relevant distribution addresses. Daily Pre-Flight Information Bulletins (PIB) and route bulletins are made available through AIS units at Chennai, Delhi, Kolkata and Mumbai.

The same eAIP describes an Automatic Self Briefing System (ASBS) that can receive, store and retrieve information for stations and routes, including NOTAMs. The inspected public pages do not establish a self-service developer API or public credentials for this system.

No public AAI AIM India API key flow, OAuth flow, Swagger/OpenAPI reference, REST endpoint catalogue or public machine-readable NOTAM subscription procedure was found in this review. The main portal requires JavaScript and the browser-visible documentation describes distribution procedures rather than a public application interface.

For external programmatic access, the practical path is to contact AAI AIS/NOF and ask whether a university research project can receive a supported AFS/PIB/ASBS or other machine-readable NOTAM data service. Do not scrape or reverse-engineer the browser portal as a substitute.

## 5. Data formats

What is verified:
- eAIP publications: browser-rendered HTML;
- full amendment/supplement documents: PDF;
- NOTAM textual message: standard ICAO NOTAM order/phraseology, with Q-code and aviation abbreviations plus plain language where used;
- AUP/UUP: published in NOTAM format according to the eAIP;
- operational NOTAM distribution: via AFS, not a publicly documented JSON endpoint.

The public AAI material reviewed does not establish that current NOTAM messages can be downloaded as JSON, XML, CSV, GeoJSON or AIXM via a public API. Do not infer an AIXM export simply because AIXM is an international aeronautical exchange format.

## 6. Update frequency and historical availability

The AAI eAIP describes:
- AAI AIS service operating 24 hours;
- NOTAMs issued for temporary information and operational changes requiring short notice;
- current NOTAM checklists as of the first day of each month;
- a monthly checklist/summary of NOTAMs in force at month end;
- a complete summary prepared each 1 January;
- Daily Pre-Flight Information Bulletins (PIB) for route information, available through AIS units at Chennai, Delhi, Kolkata and Mumbai;
- AUP messages published daily by the Regional Airspace Management Centres, generally by 0930 UTC, for the following 24-hour period (weekend/holiday sequences may cover up to seven days);
- UUP messages replacing/amending previous AUP/UUP when airspace allocations change.

Important distinction: the monthly NOTAM checklist and eAIP AIRAC amendment cycle are not a live NOTAM update cadence. The actual operational NOTAM stream is distributed through AFS; the public pages do not provide a machine-readable polling interval or public real-time feed SLA.

For retrospective use:
- public eAIP and AIP amendment archives provide successive periodic versions;
- AIP supplements are numbered and archived;
- monthly checklists/summaries are referenced in the documentation;
- full NOTAM historical archive access and retention are not established for a general public user.

## 7. Pricing and usage limits

The public eAIP and AIM India publication pages are publicly viewable/downloadable. The reviewed AAI documentation does not publish:
- an API request price;
- a free API tier;
- a public API request quota;
- a numerical rate limit;
- a developer subscription plan.

Because there is no public developer API identified, it would be inaccurate to label the operational NOTAM feed "free API". Publicly viewable eAIP documents do not prove that an external project can automatically collect the underlying operational NOTAM distribution without approval.

Any access fees, technical limits, connection requirements or licensing terms for ASBS/AFS/PIB delivery must be confirmed with AAI.

## 8. Licensing, storage and redistribution

The material reviewed establishes AAI as the national AIS publisher and provides public aeronautical publications. It does not provide a sufficiently clear, dataset-specific licence for bulk extraction, indefinite storage or public redistribution of operational NOTAM records.

Do not infer that public browser visibility grants permission to:
- scrape the whole AIM site at high frequency;
- replicate the AFS-distributed NOTAM stream;
- store all raw notices indefinitely;
- republish raw NOTAM messages in a public dashboard or third-party API.

Obtain AAI's written conditions for academic ingestion, retention, attribution, derived display and redistribution before persistent collection.

## 9. Data quality and interpretation risks

Strengths:
- official Indian national AIS authority;
- authoritative aeronautical notices for India and assigned oceanic responsibility;
- notice types and series described in the AIP;
- airport/airspace reference and temporary restriction context;
- daily AUP/UUP and PIB process;
- public eAIP history/amendment/supplement documents.

Risks:
- public AAI eAIP is not shown to be a live API;
- live NOTAMs are distributed through AFS, with restricted distribution addresses;
- some public information is HTML/PDF and may need parsing;
- effective dates and superseded/expired versions must be tracked carefully;
- NOTAMs use aviation abbreviations, Q-codes and structured time/validity fields;
- old or superseded notices can persist in historical documents;
- public licence and automated reuse terms are unclear;
- a visible eAIP/AIP supplement does not prove a current NOTAM is still active.

## 10. Complementarity within SupplySentry2

Potential contribution:
- official India-specific airport, runway, navigation-facility and airspace restrictions;
- AUP/UUP airspace allocation changes and temporary restricted/reserved areas;
- PIB route summaries where access is made available;
- contextual confirmation for weather and flight-operations signals.

It could complement:
- AviationWeather.gov for airport weather, forecasts and SIGMETs;
- FlightAware or another permitted operations source for actual aircraft status;
- airport reference data for matching notice locations;
- disaster data where an event may create a NOTAM or temporary airspace restriction.

It does not supply airline flight status, freight/cargo identity, or evidence that a specific consignment is delayed.

## 11. Practical testing status and access question

**Completed:** reviewed AAI's official eAIP GEN 3.1 service description, responsibility area, four NOTAM office contacts, NOTAM series, distribution procedure, current monthly checklist procedure, daily PIB and AUP/UUP information; checked the publicly indexed eAIP HTML/PDF and supplement archive examples.

**Not completed:** no AAI account was created; no AFS/ASBS access was requested; no current NOTAM message stream was received; no public API was tested; no machine-readable payload was parsed.

Before a technical test, ask AAI:
1. Can a university research project receive Indian NOTAMs or PIB electronically through a supported interface?
2. Is there an authorised API, AFS connection, ASBS interface, or scheduled machine-readable download?
3. What formats are available (ICAO text, AIXM, XML, JSON, file transfer, etc.)?
4. What authentication, network allowlisting, subscription, usage limits and costs apply?
5. What historical archive can be accessed?
6. What terms govern storage, retention, attribution, public display and redistribution?

Relevant official contact for the project: AAI Aeronautical Information Services (`gmais@aai.aero`) or the NOF office responsible for the intended Indian region. These addresses are published in the eAIP; use them to ask for the current data-access procedure.

## 12. Provisional assessment

**Provisional fit: authoritative India-specific aeronautical information source, but live machine-readable access is unresolved.**

Strengths:
- national AIS authority for India and assigned oceanic areas;
- official NOTAM, PIB, eAIP, AIP SUP, AUP/UUP information;
- 24-hour AIS and daily pre-flight/airspace planning processes;
- public HTML/PDF publications and periodic archives.

Limitations:
- no public API or external developer access documented;
- operational NOTAMs/checklists distributed via AFS; PIB through AIS units;
- monthly checklist and AIRAC publications are too slow to serve as the only real-time notice feed;
- no public price, quota, technical limit or data licence for automated collection;
- HTML/PDF parsing may be fragile;
- latest effective eAIP version as of 24 December 2026 was not conclusively confirmed from the public index.

**Stage B disposition:** keep as the authoritative India-specific reference and access-request candidate. Do not count it as a usable live NOTAM API until AAI confirms an authorised programmatic feed. If access is unavailable, treat public eAIP and AIP supplement files as reference/context data only, not the real-time operational source.
