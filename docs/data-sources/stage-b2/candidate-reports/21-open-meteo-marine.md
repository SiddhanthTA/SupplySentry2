# Stage B2 candidate 21 — Open-Meteo Marine API (reassessed)

**B1 inventory row:** 35  
**B1 disposition:** KEEP (CONDITIONAL LICENCE)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED + PRIOR PROJECT EXPERIMENTS COMPLETED; current pilot and use-case limits remain  
**Revised B2 disposition:** **ADVANCE — CORE STAGE C**

## 1. What this is

Open-Meteo Marine provides model-based marine forecasts, including wave height/direction/period, swell, sea-surface temperature, sea-level height and ocean-current velocity/direction. It is a marine forecast source, not a direct ocean-observation buoy network, not an AIS feed and not a port-closure service.

This is relevant to SupplySentry2 because it supplies numeric marine conditions that can be checked against a route, location and time window. It complements official warning sources: a forecast of rough seas or strong currents is not itself an official warning or proof of a port closure.

## 2. Evidence from the user's earlier experiments

The user previously completed a sequence of Open-Meteo experiments, including:

- API investigation and available-variable checks;
- geographic coverage and forecast-horizon checks;
- missing-data investigation;
- route-coverage checks;
- temporal-consistency checks.

Across the recorded collection run, **2,112 marine measurements were fetched**. The project also had a working source-integration roadmap in which Open-Meteo Marine was the next marine source after UKMTO.

This is meaningful project-specific evidence that the API was reachable and could return a substantial set of usable records for the tested locations and periods. It is stronger than documentation-only evidence and justifies moving Open-Meteo from a conditional comparator into the core Stage C validation group.

Important boundary: the historical count does not, by itself, prove that every variable was complete, that all route points were covered equally, that forecasts were accurate against observations, or that the current service behaviour is unchanged. Stage C should reproduce a small representative subset and recheck quality.

## 3. Current official product and coverage details

The current official documentation lists ocean-current velocity and direction, waves, swell, sea-surface temperature and sea-level height. The API supports hourly marine data and a current-conditions response. Forecasts are continuously updated, with up to 16 forecast days documented.

The current documentation states:
- ocean currents and tides use numerical models at approximately 0.08° (about 8 km);
- coastal accuracy is limited, and the provider explicitly says these data are not suitable for coastal navigation;
- current data are available globally through the listed marine models, but the returned grid-cell coordinate can differ from the requested coordinate;
- the API returns model/grid metadata, timestamps and units that must be retained.

The documentation also distinguishes model update cycles and temporal resolutions. Do not assume all variables update at the same frequency or have the same spatial resolution.

## 4. Project fit and source complementarity

**Primary role:** numeric marine-condition forecast context, especially ocean-current velocity/direction and wave/swell conditions.

**Mode:** maritime.

**Geography:** global model coverage, subject to model-specific coverage, grid spacing and local data availability.

**Complementarity:**
- **IMD marine products:** official Indian warnings and bulletins. These communicate warnings/advisories and should retain their official status and validity periods.
- **Open-Meteo Marine:** numeric model forecasts for current, waves and other sea conditions. These can provide quantitative context along selected route points and forecast windows.
- **UKMTO:** maritime-security incident/advisory context, not a marine-weather or current source.

These sources should not be treated as substitutes for one another. Open-Meteo adds a distinct data type and therefore deserves a core validation slot if maritime route exposure is part of the project.

## 5. Access, cost and usage rights

The free API is for non-commercial use and currently documents limits of 10,000 calls/day, 5,000/hour and 600/minute. The free service has no uptime guarantee. The provider's terms explicitly list public research at public institutions and educational content as examples of non-commercial use; commercial applications require a paid plan or separate arrangement.

The API data are offered under CC BY 4.0. Attribution must credit Open-Meteo, link the licence and indicate modifications. The API service entitlement and the data licence are separate: comply with both.

For this academic prototype, the free service appears potentially suitable if the actual deployment remains non-commercial and within the published limits. Recheck the terms before a public hosted demonstration or any commercial use. No paid plan is proposed or required for the bounded Stage C test.

## 6. Limitations and risks

- Forecasts are model outputs, not direct observations.
- The provider explicitly warns that coastal current/tide accuracy is limited and not suitable for navigation.
- Approximate 8 km current resolution may be too coarse for harbour entrances, narrow channels or nearshore manoeuvring.
- The requested coordinate and returned model-grid coordinate may differ; preserve both.
- Missing values and model transitions must be checked by location, variable and time.
- Forecast issue/run time must be distinguished from the time the forecast describes.
- Strong current or wave values are risk indicators, not proof of disruption or delay.
- Free API service has rate limits and no uptime guarantee.

## 7. Revised B2 disposition

**PREVIOUS: CONDITIONAL COMPARATOR.**  
**REVISED: ADVANCE — CORE STAGE C.**

Reason: the user's prior experiments fetched 2,112 measurements and investigated geographic coverage, missingness, route coverage and temporal consistency. The API also provides marine variables that complement official IMD warning products rather than duplicating their purpose.

The source should therefore be tested in the first practical validation wave, alongside IMD marine products where access is permitted. Its use should focus on route-level forecast context, not coastal navigation or authoritative closure decisions.

This remains a Stage C recommendation, not integration approval.

## 8. Stage C validation questions

1. Can the previous Chennai–Ennore–Kamarajar and representative route-point tests be reproduced with the current API?
2. What proportion of requested points return non-null current velocity/direction and wave variables?
3. How far are returned grid coordinates from requested points, especially near the coast?
4. Are time arrays, valid times, units and model changes consistent across repeated retrievals?
5. Do Open-Meteo fields add measurable information beyond IMD warning bulletins?
6. Does the academic prototype and intended public demonstration remain within the free non-commercial terms?

## Sources

- [Official Open-Meteo Marine API documentation](https://open-meteo.com/en/docs/marine-weather-api)
- [Official Open-Meteo Terms of Use](https://open-meteo.com/en/terms)
- [Official Open-Meteo Data Licence](https://open-meteo.com/en/license)
- [Official Open-Meteo pricing and API limits](https://open-meteo.com/en/pricing)
- User's prior SupplySentry2 experiments: API investigation, geographic horizon, missing-data, route-coverage and temporal-consistency checks; 2,112 marine measurements fetched.
- [B1 consolidated matrix, row 35](../../source-screening-stage-b1.md)


## Stage C documentation recheck — 2026-12-24

The current official Marine API page contains conflicting forecast-horizon statements: the overview text says up to 16 days, while the `forecast_days` parameter definition lists 0–8 days. The effective operational maximum is unresolved from the page alone. Stage C's first reproducible probe requests three days, which is within both statements. Do not treat either maximum as settled until API validation or provider clarification resolves the discrepancy. This note records the recheck without claiming a new endpoint test.
