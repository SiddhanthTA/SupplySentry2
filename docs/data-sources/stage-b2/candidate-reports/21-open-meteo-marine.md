# Stage B2 candidate 21 — Open-Meteo Marine API

**B1 inventory row:** 35  
**B1 disposition:** KEEP (CONDITIONAL LICENCE)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; free-service eligibility and pilot forecast quality require separate checks.

## 1. What this is

Open-Meteo Marine provides hourly model-based marine forecasts, including wave and ocean conditions. It is a forecast product, not a network of direct ocean-observation buoys and not a port-closure service.

## 2. Evidence reviewed

- The official [Marine API specification](https://github.com/open-meteo/open-meteo/blob/main/openapi/marine.yml) describes hourly marine forecast variables such as wave height, direction and period, swell, ocean currents and sea-surface temperature.
- Open-Meteo's [terms](https://open-meteo.com/en/terms) say the free API is for non-commercial use and sets service limits of 10,000 calls/day, 5,000/hour and 600/minute. The provider may block misuse. Limits and terms can change.
- The provider's [data licence page](https://open-meteo.com/en/license) states API data are offered under CC BY 4.0, with attribution and an indication of changes required. API service entitlement and data licence are separate issues.

## 3. Project fit and coverage

**Primary role:** marine forecast context for sea conditions.  
**Mode:** maritime.  
**Geography:** global model forecast grid; the returned grid point may differ from the exact requested coordinate.  
**Time behaviour:** hourly forecasts, with forecast horizon/model choice depending on the current API product.

It could complement IMD marine warnings by providing numeric forecast fields. However, it does not confirm that a port is closed or that a vessel cannot sail. Model forecasts must retain model run time, valid time, grid coordinates and units.

## 4. Access, cost and rights

The public API is available without a paid subscription for non-commercial use within the published limits. CC BY 4.0 requires clear attribution. The project must verify that its academic prototype and any public hosted demonstration fit the non-commercial service terms. Do not assume the CC BY data licence alone authorizes unlimited use of the hosted API.

## 5. Limitations and risks

- Forecasts are not direct local observations.
- Grid interpolation may move the value away from the exact port/route coordinate.
- Model source, run time, forecast horizon and units must be preserved.
- Free API usage has explicit rate and daily limits.
- A sea-state forecast is not proof of operational delay or closure.

## 6. B2 disposition

**Retain as a conditional marine-forecast comparator**, not as a confirmed core source. It is a practical option if it adds numeric wave/current fields beyond IMD's warning bulletins and the non-commercial use terms fit the intended deployment.

## 7. Unresolved questions

1. Which model/grid and forecast horizon cover the Chennai approaches?
2. How far do returned coordinates differ from the requested port/route points?
3. Does it add materially different variables or update timing compared with IMD and INCOIS?
4. Does the planned project deployment remain within the free non-commercial API terms?

## Sources

- [Open-Meteo Marine API specification](https://github.com/open-meteo/open-meteo/blob/main/openapi/marine.yml)
- [Open-Meteo Terms of Use](https://open-meteo.com/en/terms)
- [Open-Meteo Data Licence](https://open-meteo.com/en/license)
- [B1 consolidated matrix, row 35](../../source-screening-stage-b1.md)
