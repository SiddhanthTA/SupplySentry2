# Stage B2.2 — Indian Pilot-Region Comparison

**Research date:** 2026-12-24  
**Status:** `WORKING_PILOT_RECOMMENDED — CHENNAI–ENNORE–KAMARAJAR`; local source adequacy and usage permissions remain unverified until Stage C/D.

## 1. Decision to make

Select one Indian logistics region for the first practical evaluation of SupplySentry2's required transport modes:

- maritime;
- road;
- air.

The pilot region is not the system's permanent geographical limit. It is a controlled area where source coverage, event matching and the later simulation workflow can be tested without claiming complete India-wide real-time coverage.

The current controlling project brief requires maritime, road and air. Rail is not counted as a mandatory mode in this decision.

## 2. Candidates compared

1. Chennai–Ennore–Kamarajar Port logistics cluster
2. Mumbai–JNPA / Navi Mumbai logistics corridor
3. Visakhapatnam Port and its city logistics corridor
4. Kolkata–Haldia port system
5. Cochin Port–Kochi logistics corridor

### Evidence comparison

| Candidate | Maritime / FY 2025-26 throughput | Road and logistics links | Airport / test station | Main unresolved local-data issue |
|---|---|---|---|---|
| Chennai–Ennore–Kamarajar | Chennai Port + Kamarajar Port: 107.00 MMT combined; two separate port identities | Kamarajar lists NH4, NH5, NH45, Port Access Road, TPP Road, Inner Ring Road, Chennai Bypass and ORR | Chennai International Airport, VOMM | PortWatch port IDs/rows; IMD layer/port mapping; actual road density; VOMM METAR/TAF |
| Mumbai–JNPA / Navi Mumbai | Mumbai Port + JNPA: 177.16 MMT combined; two separate port identities | JNPA lists NH4B, NH4, NH17, NH3/NH8 and SH54 | Mumbai International Airport, VABB | PortWatch identities/rows; IMD local-warning mapping; traffic density; VABB METAR/TAF |
| Visakhapatnam | Visakhapatnam Port Authority: 91.17 MMT | Port connectivity road links to NH-16; port authority describes a 12 km, four-lane Port Connectivity Road | Visakhapatnam Airport, VOVZ | PortWatch row; current IMD local warning; traffic density on NH-16/port connector; VOVZ METAR/TAF |
| Kolkata–Haldia | SMP Kolkata: 70.872 MMT combined (KDS + HDC); two dock systems about 104 km apart | Haldia access lists NH116; wider geography between KDS and HDC | Kolkata Airport, VECC | PortWatch identities/rows; Haldia-specific IMD warning; traffic density; VECC METAR/TAF |
| Cochin–Kochi | Cochin Port: 38.06 MMT | Cochin Port lists NH47, NH49 and NH17 as hinterland connections; port authority says an international airport is in proximity | Cochin International Airport, VOCI | PortWatch row; Kerala coastal/port warning mapping; traffic density; VOCI METAR/TAF |

**Common coverage note:** TomTom lists India for both incident and flow products. HERE lists India - South, Central and North for incidents and flow. These country/market tables make all five regions reasonable test candidates; they do not prove local road density. AviationWeather.gov documents worldwide METAR/TAF coverage, so each listed ICAO station is a valid candidate query. IMD documents national marine products, but the current local layer/port mapping must be established from actual responses.

## 3. Latest port-throughput context (not a source-readiness score)

The latest completed financial year is **FY 2025-26**. The table below compares total cargo for each candidate region. The clusters contain separately administered ports or dock systems; their totals are summed only to describe the candidate geography, not to merge their source identities.

| Candidate region | FY 2025-26 total cargo | Container context | Primary evidence |
|---|---:|---|---|
| Chennai Port + Kamarajar Port | **107.00 MMT combined** (Chennai 57.90; Kamarajar 49.08) | Chennai Port reported about 1.9 million TEUs; Kamarajar handled about 0.7 million TEUs. The two port IDs must remain separate. | [PIB combined-throughput release](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2264357&lang=2&reg=48); [Chennai Port Authority post](https://www.linkedin.com/posts/chennaiport_chennaiportauthority-containerhandling-activity-7485940873000665090-jaJx); [PIB Kamarajar factsheet](https://www.pib.gov.in/FactsheetDetails.aspx?ModuleId=16&NoteId=151228&id=151228&lang=1&reg=111) |
| Mumbai Port + JNPA | **177.16 MMT combined** (Mumbai Port 75.15; JNPA 102.01) | JNPA alone handled 8.17 million TEUs. Mumbai Port has a different cargo mix and must be assessed separately. | [Mumbai Port Authority FY 2025-26 achievement](https://www.mumbaiport.gov.in/show_content.php?lang=1&level=1&lid=1039&ls_id=1305); [JNPA operating performance profile](https://www.jnport.gov.in/page/operating-performance-profile/VlBENDQ1TFJ3anBGd3ZHNGFYWm12UT09) |
| Visakhapatnam Port Authority | **91.17 MMT** | Container context not compared in this regional screen. | [Visakhapatnam Port Authority FY 2025-26 report of record throughput](https://newsonair.gov.in/visakhapatnam-port-authority-records-highest-ever-cargo-throughput-of-91-17-mmts-in-fy-2025-26/) |
| Kolkata Dock System + Haldia Dock Complex | **70.872 MMT combined** (KDS 19.017; HDC 51.855) | Combined container traffic was 960,549 TEUs (KDS 734,171; HDC 226,378). | [SMPK March 2026 performance report](https://smportkolkata.shipping.gov.in/smpk/kol/wp-content/uploads/sites/2/2026/04/HLT_Mar26.pdf) |
| Cochin Port Authority | **38.06 MMT** | Container context not compared in this regional screen. | [Cochin Port Authority FY 2025-26 performance](https://cochinport.gov.in/chairmansmessage/ZW4~ZIp34I8-) |

Notes:
- MMT means million metric tonnes. TEU is a container-capacity/throughput unit. They are not interchangeable and must not be added.
- FY 2025-26 throughput is useful context for the scale of each logistics region, but it does **not** prove that an API supplies better or more complete disruption data.
- PortWatch daily activity estimates are not the same as the official annual cargo totals above.
- Keep each port and each dock system as a separate location/source identifier, even when comparing a wider regional cluster.

## 4. Candidate-by-candidate assessment

The documentary evidence is not sufficient to lock a pilot region. All five candidates remain open until the focused local sample round is reviewed.

### Chennai–Ennore–Kamarajar

Strengths:
1. Two major ports in a relatively compact northern Chennai logistics cluster.
2. Kamarajar's official documentation identifies a concrete set of port-access roads and national-highway connections, including NH4/NH5/NH45, Port Access Road, TPP Road, Inner Ring Road, Chennai Bypass and ORR.
3. Chennai International Airport is a documented Indian airport (VOMM).
4. IMD documents marine warning/bulletin products and includes an ACWC Chennai coastal-bulletin example. However, that sample refers to South Tamilnadu coast, not the Chennai/Kamarajar port area.
5. The two ports together handled 107 MMT in FY 2025-26.

Weaknesses / unknowns:
- No actual PortWatch rows for Chennai and Kamarajar have been confirmed yet.
- No current IMD port-warning or north-Chennai coastal-bulletin payload has been validated.
- Road-provider India coverage is documented, but Chennai port-corridor density is unknown.
- The actual METAR/TAF records for VOMM have not yet been checked.

### Mumbai–JNPA / Navi Mumbai

Strengths:
1. Mumbai Port and JNPA together handled 177.16 MMT in FY 2025-26, the largest combined total among these five candidate regions.
2. JNPA handled 8.17 million TEUs in FY 2025-26, giving this candidate the strongest container-port scale.
3. JNPA publishes specific road connections, including NH4B, NH4, NH17, NH3/NH8 and SH54.
4. Mumbai airport VABB is present in AAI's eAIP.
5. India-wide TomTom and HERE coverage tables include India and its southern/central/northern market areas; local Mumbai results remain untested.

Weaknesses / unknowns:
- Mumbai Port and JNPA are separate facilities and must not be merged into one operational record.
- IMD's actual Mumbai/JNPA port and coastal-bulletin coverage has not been confirmed.
- Local traffic API density and the VABB METAR/TAF sample have not been checked.

### Kolkata–Haldia

Strengths:
1. Official port data report 70.872 MMT of cargo and 960,549 TEUs in FY 2025-26.
2. Kolkata airport VECC is an identified Indian airport.
3. IMD documentation includes a Sea Area Bulletin example issued by ACWC Kolkata for the South West Bay.

Weaknesses / unknowns:
- KDS and HDC are separate dock systems about 104 km apart, so the pilot geography is wider.
- Haldia-specific PortWatch and IMD warning coverage, local road samples and VECC weather responses remain untested.

### Visakhapatnam

Strengths:
1. Visakhapatnam Port Authority reports 91.17 MMT cargo throughput for FY 2025-26.
2. The port authority describes a 12 km, four-lane Port Connectivity Road connecting the port to NH-16; the city is on the Golden Quadrilateral.
3. AAI identifies Visakhapatnam Airport as VOVZ (IATA VTZ), and its airport information describes the airport as a civil enclave serving the city.
4. AviationWeather.gov worldwide METAR/TAF products can be queried for VOVZ.
5. GDACS and IMD's India-wide hazard/marine products may add useful context, pending local checks.

Weaknesses / unknowns:
- The current PortWatch reference entry and recent daily data have not been confirmed.
- No current IMD port/coastal warning payload for Visakhapatnam has been confirmed.
- The traffic provider's actual density on NH-16 and the port connector is unknown.
- The VOVZ METAR/TAF sample is pending.

### Cochin–Kochi

Strengths:
1. Cochin Port Authority reports 38.06 MMT cargo throughput for FY 2025-26.
2. The port authority documents connections to NH47, NH49 and NH17, and says an international airport is in proximity.
3. Cochin International Airport's FY 2025-26 figures include 73,134 aircraft movements, 11.44 million passengers and 72,178 tonnes of air cargo.
4. AAI aeronautical material identifies Cochin International Airport as VOCI.
5. This gives a relatively concentrated southwest-coast port/airport setting and a useful regional contrast to the east-coast candidates.

Weaknesses / unknowns:
- PortWatch Cochin port row and daily records have not been confirmed.
- Current IMD Kerala coastal/port warning records and spatial coverage have not been validated.
- Traffic API density around port access and NH49/NH17 has not been sampled.
- The VOCI METAR/TAF sample is pending.

## 5. Why the documentation does not prove a source-coverage winner

The five candidate regions have enough documented maritime, road, airport and national/global context coverage to justify a focused local comparison. Documentation does not prove which candidate returns the most useful local records. This remains true after the working pilot recommendation in Section 9: Chennai is selected as the first test boundary for Stage C, not declared the region with the best live source coverage.

Mumbai/JNPA has the highest combined cargo throughput in this candidate set, while Chennai has a compact two-port cluster. Visakhapatnam adds a high-throughput east-coast single-port cluster with a direct NH-16 connector. Cochin adds a southwest-coast port with documented nearby international-airport access. Kolkata–Haldia adds an eastern-coast two-dock comparison but has a wider geography. None of these scale or infrastructure facts proves better API coverage.

Stage C should first test Chennai's PortWatch, IMD, road and airport-weather coverage. If necessary local records or permitted access are unavailable, use Mumbai–JNPA as the fallback and apply the same criteria. Do not select based on city preference or port throughput alone.

Do not merge separate ports into a single source identity. Mumbai Port and JNPA are distinct; Chennai Port and Kamarajar are distinct; KDS and HDC are separate dock systems. Visakhapatnam and Cochin are single-port candidate clusters in this comparison.

## 6. Proposed pilot boundary

Do not draw an arbitrary circular boundary around a city centre.

After one candidate is selected, define its pilot as a set of registered infrastructure and corridor features:

- its actual port areas and identifiers;
- its selected international airport and identifier;
- selected port-access road corridors documented by the port authorities;
- relevant nearby coastal/marine warning areas and hazard footprints.

The actual road geometry and buffer distances must be set after loading and checking the reference network in PostGIS. Do not infer a route closure merely because a hazard polygon intersects a large general-purpose buffer.

The pilot remains an evaluation boundary, not a permanent restriction on future India-wide coverage.

## 7. Conditions before calling the pilot final

The recommendation becomes final only after the following checks:

| Check | Required evidence | Current status |
|---|---|---|
| PortWatch | Matching port IDs and recent daily rows for candidate ports in Chennai/Kamarajar, Mumbai/JNPA, Visakhapatnam, KDS/HDC and Cochin; date range, missing/null rates, update date | Pending local query |
| IMD Port Warning | Access result, port names/IDs for all candidate regions, warning fields and current update timestamps | Documentation found; access and mapping pending |
| IMD Coastal/Sea Area Bulletin | Current Chennai, Mumbai, Visakhapatnam, Kolkata/Haldia and Cochin/Kerala-related layers; issuer, validity/update fields, Port Signal semantics | Documentation examples only; current payload pending |
| Road traffic | Same-corridor comparison for TomTom and HERE, including incident geometry and flow coverage | Coverage docs verified; local samples and API-key access pending |
| Aviation weather | METAR and TAF samples for VOMM, VABB, VOVZ, VECC and VOCI; timestamps and missing-data behaviour | Documentation verified; local sample pending |
| Aviation operational restrictions | Written evidence of a permitted AAI NOTAM access path, or an explicit decision to use labelled synthetic scenarios | Public eAIP exists; live public feed not established |
| Hazard source | GDACS local event sample and geometry parsing; USGS only if it adds a distinct useful layer | Documentation reviewed; local sample pending |
| Terms | Automated retrieval, storage, display, derivatives, attribution and redistribution permissions | Not yet cleared across candidates |

If PortWatch or IMD cannot provide usable local records for a candidate, do not hide that weakness. Compare the remaining regions using the same criteria. If none offers sufficient evidence across the required modes, document the gap and revise the pilot boundary rather than pretending coverage exists.

## 8. B2.2 initial decision checkpoint

At the first B2.2 draft checkpoint, the five-region candidate set was retained without choosing a working pilot because no local endpoint samples had been reviewed. That was an interim research status. Section 9 records the later documentation-only recommendation for the first Stage C test boundary. Local source adequacy and provider permissions remain unverified.


## 9. Stage B documentation decision — working pilot recommendation (24 December 2026)

The earlier status above deliberately left the pilot unselected pending endpoint samples. The completed documentation-only Stage B review now makes a **working recommendation for the first Stage C comparison**:

**Recommended working pilot: Chennai–Ennore–Kamarajar.**  
**Fallback: Mumbai–JNPA / Navi Mumbai.**

This does not claim Chennai has better live API coverage. No candidate-region PortWatch rows, current IMD local-warning payloads, local TomTom/HERE responses or airport METAR/TAF records were retrieved in this documentation-only decision. Those are Stage C questions.

Why Chennai is the preferred first test boundary:
1. It contains two distinct port facilities, Chennai Port and Kamarajar Port. They can be checked separately, preserving source IDs.
2. Kamarajar's published connectivity identifies specific access roads and national-highway links. This makes it practical to define bounded traffic corridors.
3. Chennai airport VOMM provides a documented airport-weather test point. AviationWeather.gov states that METAR and TAF products have worldwide coverage.
4. The region is a manageable multi-port / road / airport evaluation boundary, without making the whole state or the entire Indian coast the first test area.
5. Its combined FY 2025-26 throughput of 107.00 MMT is useful context, but not the reason to claim better data.

Mumbai–JNPA remains the main fallback because Mumbai Port and JNPA had the largest combined FY 2025-26 cargo among the five candidates at 177.16 MMT, and JNPA alone handled 8.17 million TEUs. That scale does not prove feed quality. Its broader geography is a reason to keep it as the backup rather than automatically making it the first test.

### What would overturn the working recommendation?

Revisit the pilot if the first Chennai checks show any of the following:
- PortWatch has no usable, separately identifiable recent rows for Chennai Port and Kamarajar, or its use terms do not permit the intended workflow.
- IMD has no accessible or geographically meaningful marine warning product for the cluster and no acceptable alternative.
- Road incidents/flow are absent or materially sparse on the documented port-access corridors.
- VOMM METAR/TAF is not returned with usable timestamps, or the airport-weather layer adds no useful aviation context.
- The combined dataset and reference layers cannot support a defensible pilot without fabricating real-world incidents.

If that occurs, compare Mumbai–JNPA next using the same criteria. Do not select a different region solely by cargo volume.

### Scope of the Stage C geography test

Start with:
- Chennai Port and Kamarajar Port as **separate** maritime identities;
- documented Kamarajar port-access road corridors;
- Chennai International Airport (VOMM);
- relevant current IMD marine/coastal layers if the API access route is permitted;
- local intersection of any GDACS geometry with the defined pilot assets, not a global sample alone.

Use other candidate regions only as a fallback/comparator when results justify it. The five-region exploratory script is not the default Stage C plan.
