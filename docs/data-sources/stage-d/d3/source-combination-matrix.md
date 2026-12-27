# D3 — Source-Combination Matrix

**Project:** SupplySentry2  
**Branch:** phase-2/source-feasibility  
**Evidence cut-off:** 2026-12-27  
**Scope:** D2-A through D2-D sources; D3 comparison only, not D4 selection.

## 1. Source role matrix

The “role” column describes the signal actually demonstrated or documented. It is not a production approval.

| Source | Mode / layer | Actual signal | Time character | Pilot evidence | D2 disposition | Strongest complementary relationship | Main constraint |
|---|---|---|---|---|---|---|---|
| Open-Meteo Marine | Maritime / environment | Wave, swell and current forecasts | Hourly forecast; retrieved in batches | Both pilot ports; forecast-grid offsets about 8.876 km Chennai and 4.590 km Kamarajar | Conditional | IPA and/or PortWatch; potentially IMD | Free API non-commercial restriction; forecast not observation; no accuracy validation |
| IMF PortWatch | Maritime / port activity | AIS-derived estimated calls and trade/activity measures | Daily rows, refreshed weekly | Chennai port235 and Kamarajar port534; 2,909 reported daily records each; latest sample about 7 days old at retrieval | Conditional | IPA; Ministry monthly context | Systematic reuse permission; estimate semantics; incomplete location metadata |
| IPA vessel-position reports | Maritime / operations | Dated berth and anchorage vessel counts | Dated snapshots; publication lag observed 0–4 days in sample | Five reports parsed for both ports; report arithmetic reconciled | Supporting, reuse conditional | PortWatch; Ministry monthly statistics; marine forecasts | No vessel identities/tracks; publication gaps; automated retrieval/reuse rights |
| Ministry monthly cargo | Maritime / benchmark | Monthly port-specific tonnes; all-major-port commodity totals | Monthly | November 2026 Chennai and Kamarajar rows reconciled | Supporting | PortWatch and IPA as separate context layers | Commodity table lacks port dimension and target-material detail; PDF hierarchy/layout concerns; third-party exception |
| IMD Marine Products | Maritime / official warning | Port warnings, sea-area and coastal bulletins documented | Issue/validity windows expected; not live-tested | Zero live requests; authorization gate stopped probe | Conditional, access-blocked | Open-Meteo Marine; IPA/PortWatch for context | No tested payload, access, pilot mapping, quota or reuse permission |
| OSM / Geofabrik | Road / static network | Road geometry, classes and tags | Snapshot | 288,514 pilot highway ways; all 2,388,052 way-node references resolved | Core candidate for static reference | Reclaim.city; verified port gates/facilities (missing) | HGV/access tags sparse; ODbL; no live traffic or gate proof |
| Reclaim.city | Road / observed movement context | MTC bus speed by stop-to-stop road; 7-day typical profile | Last-hour observation window plus 7-day baseline; 30-second traffic cache | 524 Chennai features, 14 Kamarajar; only 14 Kamarajar lines and none within 1 km of reference | Supporting contextual candidate | OSM static network | Bus ≠ freight; Kamarajar weak; provider road IDs not OSM IDs; police alerts separately licensed |
| Mappls World Traffic | Road / estimated traffic | Estimated speed/location samples; incident feed unavailable | Item timestamp unavailable in tested response | 25 samples per port; no segment IDs/item timestamps; no Cache-Control | Deferred | No current validated partner | Not persistable under tested terms/response headers; insufficient signal identity |
| OurAirports | Air / static reference | Airport IDs/codes/coordinates/landing-surface references | Snapshot; publisher updates nightly | Four hash-verified CSVs; six selected airport matches and surface links reconciled | Strong static-reference candidate | AviationWeather.gov | Community-maintained; not operational truth; multiple identifiers must be handled |
| AviationWeather.gov | Air / weather | METAR observation and TAF forecast | METAR/TAF updates; D2 tested freshness buckets | 12/12 requests parsed across six airports | Conditional supporting candidate | OurAirports | Weather ≠ flight/cargo operations; storage/derived/display/reuse rights unresolved |
| GDACS | Cross-mode / hazard discovery | Multi-hazard event records and model-based alerting | Near-real-time claim; bounded query sample | 200 records, two pages both at 100 cap; zero pilot-box/250 km matches | Conditional | Verified port, road and airport geometries; IMD | Query incomplete; timezone-naive timestamps; no pilot match in bounded sample; authoritative validation required |
| USGS MCS 2026 | Cross-mode / material benchmark | Annual mineral production/reserves and US salient statistics | Annual | 817 target-material rows across six groups; 320 world production/reserve rows | Supporting annual context | Authorized India trade dependency source (not currently available) | Not India supplier/import dependence or live disruption; rare-earth group-level aggregation |
| UN/LOCODE | Cross-mode / location reference | Standardized trade/transport location identifiers and functions/status | Edition/snapshot | 116,476 global rows; 1,341 India rows; incomplete coordinates; pilot caveats | Conditional supporting reference | Port/airport/terminal reference data and normalized IDs | Area-level precision; raw-file licence scope unresolved; change/status rows require care |

## 2. Pairwise relationship matrix

Legend:
- **Strong:** distinct evidence layers with a plausible useful relationship.
- **Moderate:** useful contextual alignment, but incremental value or time alignment is limited.
- **Conditional:** potentially complementary, but a key access, quality, coverage or join condition is unresolved.
- **Weak / no demonstrated join:** the relationship is conceptual or unsupported by the tested evidence.
- **Not equivalent:** sources must never be substituted for each other even when they concern a similar topic.

| Pair | Relationship | Complementarity | Join feasibility | D3 interpretation |
|---|---|---|---|---|
| PortWatch + IPA | Daily estimated port activity + dated berth/anchorage snapshot | Strong | Port identity separate; no shared metric or window proven | Different operational views; possible triangulation, not one congestion score |
| PortWatch + Ministry | AIS-derived estimated daily activity + monthly cargo tonnes | Moderate | Period aggregation possible only after definition/unit review | Ministry is a historical benchmark, not a calibration truth |
| IPA + Ministry | Vessel occupancy counts + monthly cargo throughput | Strong in meaning | Same named ports, but snapshot/month time mismatch | Different operational dimensions; retain only if both add distinct value |
| Open-Meteo + IPA | Forecast sea state + reported berth/anchorage counts | Strong | Requires port/grid/time alignment | Environmental context versus operational snapshot; no causal inference |
| Open-Meteo + PortWatch | Forecast sea state + estimated port activity | Strong | Time alignment requires weekly publication-lag handling | May support contextual analysis, not evidence that weather caused activity change |
| Open-Meteo + IMD | Numerical marine forecast + official marine warning/bulletin | Potentially strong | Not yet tested; port/sea-area mapping and validity times unknown | IMD is a possible distinct warning layer, not an available feed today |
| OSM + Reclaim.city | Static road graph + observed bus movement | Strong conceptually | Not demonstrated; IDs differ and geometry matching is unvalidated | Road-context pair only; not freight traffic |
| OSM + Mappls | Static graph + estimated speed samples | Weak | No segment IDs or item timestamps; no persistence basis | Do not promote from current evidence |
| OSM + ArcGIS Traffic | Static graph + documented regional traffic layers | Conditional | No local identify result; rights/billing gate | Do not assume Chennai/Kamarajar coverage |
| OurAirports + AviationWeather | Static airport identity + METAR/TAF weather | Strong | Selected six-airport/station linkage demonstrated; multiple code fields needed | Best tested reference-to-dynamic join in the current set; weather only |
| GDACS + port geometry | Candidate hazards + port asset location | Conditional | No pilot match in capped sample; footprint not tested | Hazard discovery only; point proximity is not exposure |
| GDACS + OSM road graph | Hazard candidate + road network | Conditional | Requires event footprints and road corridor/asset mapping | No disruption assertion from a nearby event alone |
| GDACS + OurAirports | Hazard candidate + airport reference | Conditional | Requires verified event/airport spatial overlay and authoritative confirmation | No air operations signal |
| USGS MCS + UN Comtrade | Annual production/reserves + India import partner/commodity data | Potentially strong | No Comtrade live data; permission blocks experiment | High-value conceptual combination, not currently evidence-ready |
| USGS MCS + Ministry cargo | Material annual benchmark + broad monthly port cargo | Weak | No material-to-port commodity mapping; units/time scales differ | No validated mineral flow or import-dependency join |
| USGS MCS + PortWatch | Material annual benchmark + estimated port activity | Weak | PortWatch has no material-level shipment classification | Do not infer material-specific flows |
| UN/LOCODE + OSM | Trade location codes + mapped geometry | Conditional | Area-level code, missing coordinates; requires external asset validation | Helpful possible name/alias normalization, not a terminal geocoder |
| UN/LOCODE + OurAirports | Trade/transport code + airport reference | Conditional | No complete crosswalk demonstrated; license unclear | Potential airport/transport location normalization only |
| UN/LOCODE + PortWatch | Standard location code + PortWatch port ID | Weak/conditional | PortWatch pilot LOCODE/coordinates were null in D2 sample | Do not fabricate a PortWatch-to-UN/LOCODE mapping |
| UN/LOCODE + IPA | Standard location code + port names in reports | Conditional | Text matching alone insufficient; exact facility scope unclear | Manual crosswalk requires independent port authority evidence |

## 3. Candidate bundles for D4 comparison

| Bundle ID | Components | Main purpose | D3 assessment | Must remain visible |
|---|---|---|---|---|
| M-A | PortWatch + IPA | Complementary port activity/occupancy context | High complementarity; shared theme but distinct measures | Both recurring-use/reuse gates; different temporal semantics |
| M-B | Open-Meteo + IPA and/or PortWatch | Marine environment plus port activity | High complementarity | Forecast semantics, grid offset, publication lag, no causal validation |
| M-C | IMD + Open-Meteo and/or port operational source | Official marine warning overlay | Potentially high | IMD live authorization/access/pilot mapping not tested |
| M-D | Ministry monthly cargo + PortWatch and/or IPA | Long-period throughput context | Moderate/high context value | Monthly cadence, all-port commodity scope, third-party content |
| R-A | OSM + Reclaim.city | Static roads plus bus movement context | Medium/high concept-level complementarity | No spatial join, no freight equivalence, poor Kamarajar sample |
| A-A | OurAirports + AviationWeather.gov | Airport reference plus weather context | High | Rights unresolved; no flight/cargo operations |
| X-A | GDACS + verified asset geometries | Multi-hazard discovery / asset screening | Conditional | Capped sample, no local match, hazard footprint and authority verification |
| X-B | USGS MCS + authorized India trade-flow data | Material exposure context | Conceptually high, currently blocked | No India supplier/import flow; Comtrade permission |
| X-C | UN/LOCODE + verified asset references | Cross-source location normalization | Conditional | Area-level semantics, missing pilot coordinates, terms unresolved |

## 4. Interpretation rules for any future combined analysis

1. Preserve each source as its own evidence record with provenance and its native units/semantics.
2. Do not merge PortWatch estimates, IPA counts and Ministry tonnes into one unlabelled port-activity number.
3. Do not convert MTC bus speeds into truck speeds or claim a Reclaim line is an OSM way without a validated match.
4. Do not treat a nearby GDACS event point as proof that a port, road or airport is affected.
5. Do not treat an IMD warning or marine forecast as a confirmed closure.
6. Do not infer India import dependence from USGS world production/reserve tables.
7. Do not use UN/LOCODE alone to place a terminal, berth or gate.
8. Do not treat airport weather as flight operations or cargo handling status.
9. Keep valid empty results, missing fields, unavailable feeds and blocked access as different states.
10. Store retrieval, publication, observation/event, forecast issue, valid time and reporting period separately.
11. Keep source-specific licensing and attribution obligations traceable in any combined output.
12. Clearly label synthetic augmentation and keep it out of observed-source metrics and predictive evaluation.
