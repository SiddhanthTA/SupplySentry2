# Stage B — Completion Decision and Handoff to Stage C

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Status:** `STAGE_B_DOCUMENTATION_COMPLETE — AWAITING USER REVIEW`

## 1. What Stage B had to establish

Stage B had to take the 79 possible entries found in Stage A and decide which were genuinely worth further consideration. B1 performed the quick screen. B2 then needed to investigate the KEEP and CONDITIONAL entries individually, understand what each actually provides, check geography/access/cost/usage conditions, distinguish source types and prepare a practical Stage C test proposal.

The controlling project brief dated 2026-12-23 requires three transport modes:

- Maritime
- Road
- Air

Rail candidates may remain in the research record, but rail is not mandatory under the current brief.

## 2. Completion summary

| Work item | Result |
|---|---|
| Stage A source discovery | Completed: 79 candidate entries identified |
| Stage B1 quick screening | Completed: 79 entries screened; 20 KEEP, 26 CONDITIONAL, 19 DEFER, 3 NOT A SOURCE, 10 DUPLICATE, 1 REJECT |
| B2.1 geographical coverage | Completed at documentation level |
| B2.2 pilot comparison | Five Indian logistics regions compared; Chennai–Ennore–Kamarajar remains the working pilot, Mumbai–JNPA the fallback |
| B2.3 leading provider and access review | Completed at documentation level; access and rights blockers recorded |
| B2.4 all KEEP/CONDITIONAL candidates | **Completed: all 46 candidates individually researched and dispositioned** |
| Individual reports | **46 original B1 reports; one supplementary Google News RSS report; UKMTO reassessed** |
| Consolidated reconciliation | **Created: every B1 qualifying entry has a B2 outcome and reason** |
| Stage C portfolio | Proposed by operational, reference and benchmark role; not executed |
| Integration approval | None. No source is approved for integration |

The definitive records are:
- [46 individual source reports](candidate-reports/README.md)
- [Candidate-by-candidate reconciliation matrix](candidate-reconciliation-matrix.md)
- [Stage B2 workspace overview](README.md)

## 3. What the complete reconciliation changed

The earlier B2 work had a narrow preliminary five-source shortlist. It was not sufficient to demonstrate what happened to all 46 B1 KEEP/CONDITIONAL entries. This updated pass corrects that gap.

The reconciliation shows:
- some entries are actual operational or warning feeds;
- some are observations or forecasts;
- some are reference datasets needed for entity/location matching;
- some are historical benchmarks;
- some are routing components or data-distribution mechanisms;
- some are policy/compliance context;
- some are alternatives, duplicates at the provider-family level, or outside the current scope.

Therefore, the correct outcome is **not** “46 sources become five.” It is a reasoned classification of the 46 candidates by role and usefulness. Some can advance to Stage C tests; others remain optional, alternative, permission-gated or deferred with an explicit reason.

A few important examples:
- Geofabrik distributes OSM extracts; it is not a second independent operational source.
- The IMD API catalogue and the actual IMD marine products are one provider family, not two connectors.
- WPI and UN/LOCODE provide location/port reference data, not disruption alerts.
- CPPI, UNCTAD, Comtrade, USGS MCS and Ministry cargo statistics are aggregate/historical benchmarks, not live incident feeds.
- IPA's dated daily vessel-position PDFs provide a different, more local port snapshot, but not per-vessel AIS tracking.
- TRADESTAT's page timestamp was recent, but the page inspected on 24 December 2026 stated its final data ended in March 2024 and provisional data ended in June 2024. Its observed data freshness is therefore a material limitation.
- FOIS is freight-relevant, but public API access was not established and rail is not mandatory under the current brief.

See the matrix for the full 46-row decision record.

## 3A. Supplementary reassessment requested by the user

Two additional candidates were reassessed after the original 46-row reconciliation:

- **Google News RSS:** prior project experiments showed strong technical discovery value (including a 9/9 relevant-title test and a later collection of about 822 items across 11 queries). However, the feed's own notice restricts use to a personal, non-commercial feed reader. Automated project collection, database persistence and dashboard use are not established as permitted. Supplementary disposition: **HOLD — RIGHTS / AUTOMATED-USE CLARIFICATION**.
- **UKMTO:** earlier test evidence includes 83 structured records/22 fields, but a later request to the same legacy endpoint returned HTTP 403. Current official UKMTO pages describe maritime-security warnings/advisories and free email subscriptions subject to approval, not a supported public API. Supplementary disposition: **CONDITIONAL — HIGH-VALUE SECURITY INPUT, ACCESS GATED**. UKMTO is not an ocean-current source.

These two candidates do not change the original Stage A/B1 counts or the 46-row KEEP/CONDITIONAL reconciliation. Their individual findings are in [Google News RSS report](candidate-reports/47-google-news-rss.md) and the updated [UKMTO report](candidate-reports/02-ukmto.md). Neither is approved for automated Stage C testing yet.

## 4. Working pilot

**Working pilot recommendation: Chennai–Ennore–Kamarajar logistics cluster.**  
**Fallback: Mumbai–JNPA / Navi Mumbai.**

This is a practical boundary for a first experiment, not a proven winner in live data quality. The evidence supports treating Chennai Port and Kamarajar Port as separate entities. The Ministry's August 2026 cargo report lists both separately, and IPA's sample vessel-position report dated 21 December 2026 also has separate rows for Chennai and Kamarajar.

The local coverage, response quality, update continuity and permissions of each source still need Stage C evidence. If Chennai fails minimum usability checks, the pilot region must be reconsidered rather than defended using throughput figures.

## 5. Proposed Stage C portfolio for review

The [reconciliation matrix](candidate-reconciliation-matrix.md#4-recommended-stage-c-test-portfolio) proposes **14 validation items plus one conditional USGS earthquake comparator**. This is an experiment portfolio, not a commitment to build 14 connectors.

### Core operational/context candidates

1. **IMF PortWatch** — aggregate maritime port activity.
2. **Open-Meteo Marine** — numeric model forecasts for ocean currents, waves and sea conditions, promoted to core based on prior project experiments; coastal accuracy limitations apply.
3. **IMD marine products** — official Indian port/coastal/sea-area warnings, subject to access approval.
4. **TomTom Orbis v2** — road incidents and traffic flow, using the free plan only.
5. **AviationWeather.gov** — airport METAR/TAF weather for VOMM; it does not supply flight status.
6. **GDACS** — global multi-hazard discovery and geometry.
7. **Indian Ports Association vessel-position reports** — recent local port snapshots with berth/anchorage counts; PDF continuity and parsing remain to be tested.

### Reference layers

7. **OSM via one Geofabrik extract** — road/facility geometry, one underlying data layer with ODbL compliance.
8. **UN/LOCODE** — multimodal location identifiers.
9. **NGA World Port Index** — port geometry/attributes and crosswalks, only fields not already provided by UN/LOCODE.
10. **OurAirports** — airport reference data for VOMM and other selected airports.

### Benchmarks

11. **Ministry of Ports monthly cargo statistics** — official Chennai/Kamarajar aggregate cargo history.
12. **UN Comtrade** — country/product trade dependency baseline within free limits.
13. **USGS Mineral Commodity Summaries 2026** — annual mineral production/reserves/resources context for selected materials.

### Conditional comparator

14. **USGS Earthquake Feeds** — compare a small sample with GDACS; retain only if it adds materially better earthquake detail or coverage.

The portfolio should remain small and role-based. The following are not parallel defaults:
- HERE Traffic is the alternative to TomTom.
- Open-Meteo Marine is now a core Stage C candidate based on prior successful experiments. Copernicus Marine remains a conditional comparator if a named product adds materially better resolution, observations or variables.
- FlightAware is a possible aviation flight-status gap filler but requires strict academic licensing and cost review.
- CWC/GloFAS/GFM need a defined inland-flood use case and local river/asset relevance.
- ACLED, UCDP, WTO/DGFT policy data, sanctions lists and commodity prices are optional context rather than core transport feeds.
- Rail marketplace/FOIS remain outside mandatory scope.

## 6. Key access and rights gates

The following conditions are not resolved merely by documentation:

- **PortWatch:** exact permission for systematic retrieval, persistent storage and downstream display/derived use must be confirmed.
- **IMD:** current authentication/IP-whitelisting route, permitted automated use and data reuse need confirmation.
- **TomTom:** a user-owned API key is required; stay within the free allowance, do not add paid credit or upgrade.
- **IPA:** published PDFs are publicly visible, but no documented API or broad automated-download permission was established.
- **OSM:** ODbL attribution/share-alike obligations must be designed for correctly.
- **GDACS:** preserve attribution, alert semantics and disclaimer.
- **ACLED:** terms restrict raw data exposure and potential substitute/competing platform use; do not use until ACLED confirms the specific project use is permitted.
- **FlightAware/ICAO:** account entitlement, price and academic/display restrictions need explicit review before use.
- **Open-Meteo:** free API terms are non-commercial; the exact planned hosting/demo must fit those terms.
- **World Bank and other datasets:** check each series metadata for third-party restrictions in addition to broad dataset terms.

No paid plan, user account, credential, subscription, access application or permission request was created in this B2 pass.

## 7. What was not done

This is an important boundary.

The 46 candidate reports establish **documentation-level understanding and a provisional disposition**. They do not establish:
- that an endpoint was contacted from the user's machine;
- that a response was returned or parsed;
- that the candidate's Chennai records exist or are complete;
- that local coverage is adequate;
- that data are fresh enough for the intended use;
- that all storage, display, derived-use and redistribution permissions have been granted;
- that any source is approved for integration.

No Stage C endpoint call, PowerShell probe, user-account creation, API-key request, payment, project implementation or database change was made during this reconciliation.

## 8. Stage C go/no-go and sequence

**Stage C is on hold until the user reviews the 46 reports and the proposed test portfolio and explicitly approves proceeding.**

After approval, Stage C should begin with:
1. access/terms preflight;
2. one bounded Chennai/Kamarajar pilot test per selected provider;
3. reference-data identity and geometry checks;
4. small read-only requests with timestamps and sanitized samples;
5. response parsing and data-quality inspection;
6. a report of pass, conditional, defer or reject with evidence.

If a source requires account approval or permission, the correct action is to stop and ask the provider, not bypass access controls. Any API key must remain on the user's computer and out of chat/Git. No paid plan or billable usage without separate approval.

## 9. Readiness lifecycle

`CANDIDATE_ONLY` → `DOCUMENTATION_VERIFIED` → `ENDPOINT_TESTED` → `RESPONSE_PARSED` → `DATA_QUALITY_CHECKED` → `USAGE_TERMS_REVIEWED` → `APPROVED_FOR_INTEGRATION`

The B2 reports move selected entries to documentation-level review only. **No source has reached APPROVED_FOR_INTEGRATION.**

## Handoff

**Stage B is complete at documentation/reconciliation level.** The next action is user review, not automatic testing.

- [46-report index](candidate-reports/README.md)
- [46-candidate reconciliation matrix](candidate-reconciliation-matrix.md)
- [Stage B2 overview](README.md)
- [Detailed source shortlist and Stage C plan](source-shortlist-and-stage-c-test-plan.md)

Do not start Stage C until the user explicitly approves after reviewing these materials.
