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
| Port/throughput evidence | Chennai Port: 54.96 MMT total cargo and 1.818m TEUs in FY 2024-25; Kamarajar is a separate port facility | JNPA is the largest of the compared container nodes in the FY 2024-25 provisional container table at 7.30m TEUs; Mumbai Port's container row is not representative of its total cargo mix | SMPK reports 63.94 MMT combined total throughput for FY 2024-25; two dock systems are separated by about 104 km |
| Road network evidence | Kamarajar lists NH4, NH5, NH45, Port Access Road, TPP Road, Inner Ring Road, Chennai Bypass and ORR; Chennai-Ennore road connectivity project completed | JNPA lists NH4B, NH4, NH17, NH3/NH8 and SH54 | Haldia access lists NH116; Kolkata/Haldia is a wider regional footprint |
| Airport reference | Chennai International Airport VOMM | Mumbai International Airport VABB | Kolkata International Airport VECC |
| Traffic API coverage documentation | TomTom: India; HERE: India - South, incidents and flow | TomTom: India; HERE: India Central/North/South entries; exact Mumbai corridor result still needs checking | TomTom: India; HERE: India - North; exact local corridor result still needs checking |
| IMD local documentation signal | Published Coastal Bulletin example is issued by ACWC Chennai for South Tamilnadu coast; this is not yet proof of north-Chennai or Kamarajar port-warning coverage | India-wide IMD product family, but no Mumbai-specific marine sample identified in this pass | Published Sea Area Bulletin example issued by ACWC Kolkata for South West Bay; not yet a port-specific Haldia warning |
| Aviation-weather source | AviationWeather.gov lists METAR/TAF/SIGMET worldwide; test VOMM | Same global products; test VABB | Same global products; test VECC |
| Global hazards and weather | GDACS/USGS/Open-Meteo can add wider context | Same | Same |
| Main unresolved issue | PortWatch row-level IDs, IMD port mapping/access, road corridor sample and VOMM sample | IMD local port/coastal applicability, local traffic sample, and accurate separation of Mumbai Port from JNPA | PortWatch rows, Haldia-specific warning mapping, local traffic samples and wider pilot boundary |
| Pilot footprint | Two ports and an airport in the Chennai/Ennore logistics cluster; corridor boundaries can be defined around actual assets and access roads | Strong port and airport ecosystem, but JNPA and Mumbai Port must be modelled separately | Good regional assets but two dock systems are geographically spread |

## 3. Container-traffic context (not a source-readiness score)

The Ministry of Ports' 2024-25 provisional table reports container traffic separately in million tonnes and million TEUs:

| Port / dock system | 2024-25 provisional container cargo (MMT) | 2024-25 provisional container traffic (million TEUs) |
|---|---:|---:|
| Chennai Port Authority | 35.09 | 1.82 |
| Kamarajar Port Ltd. | 13.15 | 0.68 |
| Jawaharlal Nehru Port Authority | 83.97 | 7.30 |
| Mumbai Port Authority | 0.01 | 0.00 |
| SMPA Kolkata (KDS) | 9.91 | 0.62 |
| SMPA Haldia (HDC) | 3.22 | 0.18 |

Source: [Ministry of Ports, Update on the Indian Ports Sector to 31 March 2025, Table 5](https://www.shipmin.gov.in/sites/default/files/Update%20on%20Indian%20Ports%20Sector%20upto%2031.03.2025_0.pdf).

Notes:
- These figures are explicitly **container traffic**, not total port cargo.
- They are provisional for 2024-25.
- JNPA is much larger as a container gateway than Chennai or Kamarajar individually.
- Mumbai Port's low container-specific figure must not be mistaken for low total cargo throughput; its cargo mix is different.
- Container volume does not tell us whether a source API exposes disruption observations for that port.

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

## 5. Why Mumbai–JNPA remains the strongest alternative

Mumbai–JNPA has the strongest container-port scale among the candidates. JNPA's 2024-25 provisional container traffic is 7.30 million TEUs. JNPA also publishes detailed road links, while Mumbai airport VABB is present in AAI's eAIP.

It may become the better pilot if:
- PortWatch confirms strong records for JNPA and Mumbai Port;
- IMD confirms usable Mumbai/JNPA port warnings or regional coastal bulletins;
- TomTom/HERE local traffic samples are stronger or easier to access there;
- the project evaluation benefits more from container-terminal scale than from the Chennai-specific IMD documentation lead.

Do not merge Mumbai Port and JNPA into one port. They are separate operational locations and should keep separate identifiers.

## 6. Why Kolkata–Haldia is not the first choice

Kolkata–Haldia has useful port and airport assets and an IMD South West Bay bulletin example issued by ACWC Kolkata. However, the two dock systems are reported to be about 104 km apart. For an initial pilot, that creates a wider geography to define and validate. It is still a valid future expansion candidate.

## 7. Proposed pilot boundary

Do not draw an arbitrary circular boundary around central Chennai.

Define the pilot as a set of registered infrastructure and corridor features:

- Chennai Port Authority port area;
- Kamarajar Port / Ennore port area;
- Chennai International Airport (VOMM);
- selected port-access road corridors documented by the port authorities;
- relevant nearby coastal/marine warning areas and hazard footprints.

The actual road geometry and buffer distances must be set after loading and checking the reference network in PostGIS. Do not infer a route closure merely because a hazard polygon intersects a large general-purpose buffer.

The region can later be expanded to other Tamil Nadu or Indian logistics clusters without changing the source architecture.

## 8. Conditions before calling the pilot final

The recommendation becomes final only after the following checks:

| Check | Required evidence | Current status |
|---|---|---|
| PortWatch | Chennai and Kamarajar/Ennore port IDs, recent daily rows, date range, missing/null rates, update date | Pending local query |
| IMD Port Warning | Access result, port names/IDs, warning fields and current update timestamps | Documentation found; access and mapping pending |
| IMD Coastal/Sea Area Bulletin | Current local layers, issuer, validity/update fields, Port Signal semantics | Documentation examples only; current payload pending |
| Road traffic | Same-corridor comparison for TomTom and HERE, including incident geometry and flow coverage | Coverage docs verified; local samples and API-key access pending |
| Aviation weather | METAR and TAF samples for VOMM, timestamps and missing-data behaviour | Documentation verified; local sample pending |
| Aviation operational restrictions | Written evidence of a permitted AAI NOTAM access path, or an explicit decision to use labelled synthetic scenarios | Public eAIP exists; live public feed not established |
| Hazard source | GDACS local event sample and geometry parsing; USGS only if it adds a distinct useful layer | Documentation reviewed; local sample pending |
| Terms | Automated retrieval, storage, display, derivatives, attribution and redistribution permissions | Not yet cleared across candidates |

If PortWatch or IMD cannot provide usable local records, do not hide that weakness. Reassess Mumbai–JNPA or choose a more limited pilot and clearly document the resulting coverage gap.

## 9. B2.2 decision

- **Leading candidate:** Chennai–Ennore–Kamarajar logistics cluster.
- **Strong alternative:** Mumbai–JNPA / Navi Mumbai.
- **Second alternative:** Kolkata–Haldia.
- **Decision state:** `PROVISIONAL_RECOMMENDATION`, not `FINAL_PILOT_APPROVED`.

The next step is B2.3: detailed investigation of the exact source products and targeted local tests, not implementation.
