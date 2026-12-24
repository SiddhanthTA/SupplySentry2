# Stage B2.2 — Indian Pilot-Region Comparison

**Research date:** 2026-12-24  
**Status:** `PROVISIONAL_RECOMMENDATION` — not final until local data samples are reviewed.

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
3. Kolkata–Haldia port system

### Evidence comparison

| Criterion | Chennai–Ennore–Kamarajar | Mumbai–JNPA / Navi Mumbai | Kolkata–Haldia |
|---|---|---|---|
| Multiple maritime facilities | Chennai Port + Kamarajar Port | Mumbai Port + JNPA (separate port authorities/facilities) | Kolkata Dock System + Haldia Dock Complex (same port authority, separate dock systems) |
| Port/throughput evidence | Chennai Port: 57.90 MMT; Kamarajar: 49.08 MMT; combined 107 MMT in FY 2025-26. Both are separate ports. | Mumbai Port: 75.15 MMT; JNPA: 102.01 MMT; combined 177.16 MMT in FY 2025-26. Both are separate ports. | SMPK total: 70.872 MMT in FY 2025-26; KDS 19.017 MMT and HDC 51.855 MMT; dock systems remain about 104 km apart. |
| Road network evidence | Kamarajar lists NH4, NH5, NH45, Port Access Road, TPP Road, Inner Ring Road, Chennai Bypass and ORR; Chennai-Ennore road connectivity project completed | JNPA lists NH4B, NH4, NH17, NH3/NH8 and SH54 | Haldia access lists NH116; Kolkata/Haldia is a wider regional footprint |
| Airport reference | Chennai International Airport VOMM | Mumbai International Airport VABB | Kolkata International Airport VECC |
| Traffic API coverage documentation | TomTom: India; HERE: India - South, incidents and flow | TomTom: India; HERE: India Central/North/South entries; exact Mumbai corridor result still needs checking | TomTom: India; HERE: India - North; exact local corridor result still needs checking |
| IMD local documentation signal | Published Coastal Bulletin example is issued by ACWC Chennai for South Tamilnadu coast; this is not yet proof of north-Chennai or Kamarajar port-warning coverage | India-wide IMD product family, but no Mumbai-specific marine sample identified in this pass | Published Sea Area Bulletin example issued by ACWC Kolkata for South West Bay; not yet a port-specific Haldia warning |
| Aviation-weather source | AviationWeather.gov lists METAR/TAF/SIGMET worldwide; test VOMM | Same global products; test VABB | Same global products; test VECC |
| Global hazards and weather | GDACS/USGS/Open-Meteo can add wider context | Same | Same |
| Main unresolved issue | PortWatch row-level IDs, IMD port mapping/access, road corridor sample and VOMM sample | IMD local port/coastal applicability, local traffic sample, and accurate separation of Mumbai Port from JNPA | PortWatch rows, Haldia-specific warning mapping, local traffic samples and wider pilot boundary |
| Pilot footprint | Two ports and an airport in the Chennai/Ennore logistics cluster; corridor boundaries can be defined around actual assets and access roads | Strong port and airport ecosystem, but JNPA and Mumbai Port must be modelled separately | Good regional assets but two dock systems are geographically spread |

## 3. Latest port-throughput context (not a source-readiness score)

The latest completed financial year is **FY 2025-26**. The table below compares total cargo for each candidate region. The clusters contain separately administered ports or dock systems; their totals are summed only to describe the candidate geography, not to merge their source identities.

| Candidate region | FY 2025-26 total cargo | Container context | Primary evidence |
|---|---:|---|---|
| Chennai Port + Kamarajar Port | **107.00 MMT combined** (Chennai 57.90; Kamarajar 49.08) | Chennai Port reported about 1.9 million TEUs; Kamarajar handled about 0.7 million TEUs. The two port IDs must remain separate. | [PIB combined-throughput release](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2264357&lang=2&reg=48); [Chennai Port Authority post](https://www.linkedin.com/posts/chennaiport_chennaiportauthority-containerhandling-activity-7485940873000665090-jaJx); [PIB Kamarajar factsheet](https://www.pib.gov.in/FactsheetDetails.aspx?ModuleId=16&NoteId=151228&id=151228&lang=1&reg=111) |
| Mumbai Port + JNPA | **177.16 MMT combined** (Mumbai Port 75.15; JNPA 102.01) | JNPA alone handled 8.17 million TEUs. Mumbai Port has a different cargo mix and must be assessed separately. | [Mumbai Port Authority FY 2025-26 achievement](https://www.mumbaiport.gov.in/show_content.php?lang=1&level=1&lid=1039&ls_id=1305); [JNPA operating performance profile](https://www.jnport.gov.in/page/operating-performance-profile/VlBENDQ1TFJ3anBGd3ZHNGFYWm12UT09) |
| Kolkata Dock System + Haldia Dock Complex | **70.872 MMT combined** (KDS 19.017; HDC 51.855) | Combined container traffic was 960,549 TEUs (KDS 734,171; HDC 226,378). | [SMPK March 2026 performance report](https://smportkolkata.shipping.gov.in/smpk/kol/wp-content/uploads/sites/2/2026/04/HLT_Mar26.pdf) |

Notes:
- MMT means million metric tonnes. TEU is a container-capacity/throughput unit. They are not interchangeable and must not be added.
- FY 2025-26 throughput is useful context for the scale of each logistics region, but it does **not** prove that an API supplies better or more complete disruption data.
- PortWatch daily activity estimates are not the same as the official annual cargo totals above.
- Keep each port and each dock system as a separate location/source identifier, even when comparing a wider regional cluster.

## 4. Provisional assessment: Chennai and Mumbai are co-finalists

The documentary evidence is not sufficient to lock a pilot region. The next local sample round must compare both leading candidates, with Kolkata–Haldia retained as a third candidate.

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
1. Mumbai Port and JNPA together handled 177.16 MMT in FY 2025-26, the largest combined total among these three candidate clusters.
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

## 4. Provisional recommendation: Chennai–Ennore–Kamarajar

**Recommended as the first pilot region for the next stage, subject to local source checks.**

Reasons:

1. It contains two distinct major port facilities, giving us more than one maritime node to test.
2. Kamarajar's official documentation identifies a concrete set of port-access roads and national-highway connections. This makes it possible to define road test corridors based on actual logistics access, rather than choosing arbitrary city streets.
3. Chennai International Airport is a documented Indian airport (VOMM), suitable for an AviationWeather METAR/TAF sample.
4. The official traffic-provider coverage tables include India and/or India - South, so road API tests can be made against the same defined corridors.
5. IMD's public API reference includes Port Warning, Sea Area Bulletin and Coastal Bulletin products, and includes a Chennai-issued coastal-bulletin example. This is a useful regional lead, but the example is old and refers to South Tamilnadu coast. It does **not** establish live north-Chennai or Kamarajar coverage.
6. GDACS, USGS and potentially Open-Meteo can contribute national/global hazard context without being forced to provide a city-specific operations feed.

This recommendation is based on the **documented combination of source types and local logistics assets**, not on a claim that Chennai has the largest container throughput or that every API is confirmed to work there.

## 5. Why no pilot should be locked yet

The three candidate regions have enough documented maritime, road, airport and national/global context coverage to justify a focused local comparison. The documentation does not prove which candidate returns the most useful local records.

Chennai and Mumbai are co-finalists. Chennai has a compact two-port cluster and a clear official port-road reference. Mumbai has substantially greater combined port cargo throughput and a higher container scale at JNPA. The IMD local warning evidence is not yet conclusive for either region. A source sample should decide this, not a preference for a city or the largest cargo number.

Kolkata–Haldia remains a third candidate because it provides an eastern-coast comparison and relevant port/airport/hazard references, but its wider geography makes it less compact for a first pilot.

Do not merge separate ports into a single source identity. Mumbai Port and JNPA are distinct; Chennai Port and Kamarajar are distinct; KDS and HDC are separate dock systems.

## 6. Proposed pilot boundary

Do not draw an arbitrary circular boundary around a city centre.

After one candidate is selected, define its pilot as a set of registered infrastructure and corridor features:

- its actual port areas and identifiers;
- its selected international airport and identifier;
- selected port-access road corridors documented by the port authorities;
- relevant nearby coastal/marine warning areas and hazard footprints.

The actual road geometry and buffer distances must be set after loading and checking the reference network in PostGIS. Do not infer a route closure merely because a hazard polygon intersects a large general-purpose buffer.

The pilot remains an evaluation boundary, not a permanent restriction on future India-wide coverage.

## 8. Conditions before calling the pilot final

The recommendation becomes final only after the following checks:

| Check | Required evidence | Current status |
|---|---|---|
| PortWatch | Matching port IDs and recent daily rows for Chennai/Kamarajar, Mumbai/JNPA and KDS/HDC; date range, missing/null rates, update date | Pending local query |
| IMD Port Warning | Access result, port names/IDs for all candidate regions, warning fields and current update timestamps | Documentation found; access and mapping pending |
| IMD Coastal/Sea Area Bulletin | Current Chennai, Mumbai and Kolkata/Haldia-related layers, issuer, validity/update fields, Port Signal semantics | Documentation examples only; current payload pending |
| Road traffic | Same-corridor comparison for TomTom and HERE, including incident geometry and flow coverage | Coverage docs verified; local samples and API-key access pending |
| Aviation weather | METAR and TAF samples for VOMM, VABB and VECC, timestamps and missing-data behaviour | Documentation verified; local sample pending |
| Aviation operational restrictions | Written evidence of a permitted AAI NOTAM access path, or an explicit decision to use labelled synthetic scenarios | Public eAIP exists; live public feed not established |
| Hazard source | GDACS local event sample and geometry parsing; USGS only if it adds a distinct useful layer | Documentation reviewed; local sample pending |
| Terms | Automated retrieval, storage, display, derivatives, attribution and redistribution permissions | Not yet cleared across candidates |

If PortWatch or IMD cannot provide usable local records, do not hide that weakness. Reassess Mumbai–JNPA or choose a more limited pilot and clearly document the resulting coverage gap.

## 9. B2.2 decision

- **Co-finalists:** Chennai–Ennore–Kamarajar and Mumbai–JNPA / Navi Mumbai.
- **Third candidate:** Kolkata–Haldia.
- **Decision state:** `PILOT_NOT_SELECTED`; select one only after comparative local endpoint samples and source-terms checks.

B2.3 documentation review and B2.4 shortlist/test planning are complete. The next step is Stage C: run the focused multi-region probe, review actual records, then compare the same road and airport source families across the candidates.
