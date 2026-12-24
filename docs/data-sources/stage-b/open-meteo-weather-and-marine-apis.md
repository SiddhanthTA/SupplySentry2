# Stage B source assessment — Open-Meteo Weather Forecast, Historical Weather and Marine APIs

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; prior project-side Marine API experiments are recorded, but this assessment did not rerun a live request.  
**Source role:** Cross-modal environmental conditions — weather forecasts/observations and marine wave/ocean forecasts.

## 1. What Open-Meteo provides

Open-Meteo is a weather-data API platform that combines forecast and historical/reanalysis models from national and international weather providers. For SupplySentry2, the relevant products are:

### Weather Forecast API
- near-term weather forecasts at a coordinate;
- temperature, humidity, dew point, precipitation/rain/snow, weather code, pressure, cloud cover;
- wind speed/direction/gusts at different heights;
- soil temperature/moisture and other model variables;
- forecasts generally up to 16 days depending on product/model;
- current conditions can be requested from selected forecast variables.

### Historical Weather API
- gap-free historical reanalysis products;
- ERA5 at 0.25° (~25 km), from 1940;
- ERA5-Land at 0.1° (~11 km), from 1950;
- ECMWF IFS historical data at 9 km, from 2017;
- hourly fields including temperature, humidity, precipitation, snow, pressure, cloud, wind and soil variables.

### Marine Weather API
- significant wave height/direction/period;
- wind-wave and swell height/direction/period, including secondary/tertiary swell where models support them;
- sea surface temperature;
- ocean current velocity/direction;
- sea-level height including tides, with coastal accuracy caveats.

These products can provide environmental signals relevant to road, rail, air and maritime transport. They do **not** report road closures, train cancellations, flight status, vessel positions, port closures or actual shipment delays.

## 2. Official documentation and endpoints

- Weather Forecast API: https://open-meteo.com/en/docs
- Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- Marine Weather API: https://open-meteo.com/en/docs/marine-weather-api
- Pricing: https://open-meteo.com/en/pricing
- Terms of Use: https://open-meteo.com/en/terms
- Licence conditions: https://open-meteo.com/en/license
- Model update schedule: https://open-meteo.com/en/docs/model-updates
- Marine OpenAPI spec: https://github.com/open-meteo/open-meteo/blob/main/openapi/marine.yml

Primary public endpoints:
- Weather forecast: `https://api.open-meteo.com/v1/forecast`
- Historical weather: `https://archive-api.open-meteo.com/v1/archive`
- Marine weather: `https://marine-api.open-meteo.com/v1/marine`

The syntax is query-string based with latitude/longitude, requested variables, dates/horizon, timezone, units and format. The customer API uses `https://customer-api.open-meteo.com` with an API key; the free public API does not require a key.

## 3. Authentication and access

### Free/open-access API
- No API key or account is required for the public free endpoints.
- The user must comply with the non-commercial-use restriction and rate limits.
- The terms explicitly include public research at public institutions and educational content as examples of non-commercial use.
- Private/non-profit websites or apps without subscriptions/advertising may qualify; commercial products, promotional activity and subscription/ad-supported apps do not.

### Paid customer API
- Subscription through the provider's customer portal.
- API key is issued after checkout.
- Requests use the customer endpoint and an `apikey` parameter.
- Commercial use is allowed under the paid API licence.
- Paid API plans use dedicated customer infrastructure.

No account or key is needed for a small non-commercial research/prototype test. This project should still confirm whether its planned deployment/demo remains non-commercial under Open-Meteo's definition.

## 4. Data formats

The API supports machine-readable responses:
- JSON (default);
- CSV;
- XLSX for supported downloads/products.

The free API and customer API use the same parameter syntax and response formats; only the host and key differ.

Typical JSON response structure includes:
- requested/selected latitude and longitude;
- elevation;
- timezone and UTC offset;
- units metadata;
- hourly/daily/current time arrays and parallel variable arrays.

The response coordinate may be the selected model grid point rather than the exact input coordinate. Preserve both the requested location and returned grid-cell coordinates. Hourly values should be joined by their time array, not assumed to be exact point observations at the requested coordinate.

## 5. Geographic coverage and spatial resolution

### Weather
Open-Meteo combines models from national meteorological agencies. The pricing/docs overview describes approximately:
- 1–2 km resolution for regional mesoscale models;
- 9–11 km for global models.

Coverage and resolution depend on model and coordinate. The `best_match` selection automatically chooses a suitable/high-resolution model for coordinates, but a best-match result can differ in underlying model between regions and model updates. For comparable multi-region research, record the model selected and its grid/elevation.

### Marine
The Marine API's current data-source table includes global products such as:
- MeteoFrance MFWAM waves: 0.08° (~8 km), 3-hourly, 10-day forecast, updated every 12 hours;
- MeteoFrance SMOC currents/tides: 0.08° (~8 km), hourly, 10-day range, updated every 24 hours;
- MeteoFrance sea-surface temperature: 0.08° (~8 km), 6-hourly, 10-day range, updated every 24 hours;
- ECMWF WAM: 9 km, hourly, global, 15-day forecast, updated every 6 hours;
- ECMWF WAM 0.25°: ~25 km, 3-hourly, global, 15 days, updated every 6 hours;
- NOAA/NCEP GFS Wave: 0.25° (~25 km), hourly, global, 16 days, updated every 6 hours;
- GFS Wave 0.16°: ~16 km, hourly, latitude 52.5°N to 15°S, 16 days, updated every 6 hours;
- ERA5-Ocean wave reanalysis: 0.5°, data from 1940 onward.

The heading on the page says hourly wave forecasts at 5 km resolution, but the actual data-source table lists different native resolutions and temporal frequencies by model. Do not represent the entire Marine API as uniformly 5 km/hourly. Model selection and returned grid must be recorded per request.

### Geographic limitations
The default "Best Match" provides the best forecast for coordinates worldwide, but data density, resolution and model availability vary. Some 15-minute current/tide values are only available in Central Europe and North America; other regions use interpolated hourly data. Coastal sea-level accuracy is explicitly limited and the provider warns the model is not suitable for coastal navigation.

## 6. Update frequency, forecast horizon and historical depth

### Weather
- Forecast horizon is commonly 7 days by default, with some endpoints/models extending up to 16 days.
- Model update intervals vary by upstream provider/model, often every few hours. Do not assume every coordinate updates simultaneously.
- Historical weather includes ERA5 from 1940, ERA5-Land from 1950 and IFS from 2017.
- ERA5/ERA5-Land are reanalysis products, not actual observed measurements at every point. They are model-based reconstructions.

### Marine
- Forecast length varies by model: the listed global wave models provide 10–16 days depending on the model.
- Model update interval varies, such as every 6 hours for ECMWF/GFS, 12 hours for MFWAM waves and 24 hours for SMOC currents/tides and SST.
- ERA5-Ocean provides historical wave reanalysis from 1940 onward (0.5°); this is a different product from current short-range forecasts.
- `past_days` on the forecast API includes recently archived forecasts, not an unlimited historical archive.
- More extensive Historical Forecast / previous model runs products are separate endpoints and plan entitlements must be checked.

Do not mix forecast, archived forecast, reanalysis and current in-situ observations as if they were the same data type. Record source model, model run/update time, forecast valid time and retrieval time.

## 7. Usage limits and pricing

### Free/open-access tier

Current official Terms and Pricing publish the following free API limits:
- **600 calls per minute**;
- **5,000 calls per hour**;
- **10,000 calls per day**;
- **300,000 calls per month**.

The Terms describe the daily limit as "less than 10,000 API calls per day"; the Pricing comparison displays 10,000/day as the maximum threshold. Treat the daily limit as up to 10,000, not a guaranteed number of successful requests. Limits apply by IP address and application, and shared hosting platforms may be rate-limited earlier. Open-Meteo may block applications/IPs that misuse the service.

### Paid plans

The current pricing page lists monthly call budgets:
- Standard: 1 million calls/month;
- Professional: 5 million calls/month;
- Enterprise: more than 50 million calls/month.

All listed plans include Marine API. Standard, Professional and Enterprise allow commercial use and advertise unlimited minutely/hourly rates; monthly budgets still apply. Paid plans use dedicated customer servers and a 99.9% uptime target.

Important plan differences:
- Historical Weather, Historical Forecast, Climate, Ensemble and Satellite Radiation API availability requires Professional or higher according to the pricing FAQ; Standard does not include these historical products.
- Paid API use is billed at a fixed monthly subscription, not surprise per-request overages.
- Current readable pricing page does not expose reliable numeric currency prices for Standard/Professional/Enterprise. Do not invent prices; use the live subscription checkout or request a quote before a purchase.

Call accounting is not always exactly one request = one call:
- typically one HTTP request is one API call;
- more than 10 weather variables for one location or periods longer than two weeks can count as multiple calls;
- fractional call counts can apply. For example, 2 weeks with 15 variables is 1.5 calls, and 4 weeks is 3 calls.

The Pricing page currently says usage alerts are sent at 80%, 90% and 100% of monthly budget; a usage dashboard is in development and monthly caps are not yet hard-enforced on the paid customer API. This is not a reason to ignore the published budget.

## 8. Licensing, storage and redistribution

The API service terms distinguish service access from the underlying weather data licence:
- free API access is restricted to non-commercial purposes;
- the API data is provided under **CC BY 4.0** according to the provider's terms;
- clear attribution must be provided to Open-Meteo and the providers/models used;
- the licence page lists each upstream data source and its licence. Some external sources may have additional conditions;
- paid customer API subscriptions include a commercial-use licence for use of the service/data under the subscription terms.

CC BY 4.0 generally allows copying, redistribution and adaptation with proper attribution and notice of changes. However, the free API service's non-commercial restriction still applies to use of the service, and individual upstream datasets may carry source-specific conditions. Do not treat CC BY 4.0 as permission to make commercial use of the free endpoint.

Open-Meteo disclaims warranty for accuracy/completeness/availability and does not guarantee uninterrupted provision. The paid plans have a stated 99.9% uptime target; the free tier has no uptime guarantee.

## 9. Data quality and interpretation risks

Strengths:
- broad cross-modal environmental coverage from one provider;
- multiple upstream model sources;
- JSON/CSV/XLSX formats;
- no-key access for non-commercial prototype use;
- explicit rate limits and monthly budgets;
- global model options and high-resolution regional models;
- long historical weather and marine reanalysis products;
- common API syntax across forecast and customer endpoints.

Risks:
- model forecast/reanalysis is not equivalent to an in-situ observation;
- selected grid point may differ from requested coordinate;
- different regions may resolve to different models and resolutions;
- model runs update at different times; data may be temporarily inconsistent immediately after an upstream model update;
- marine 15-minute current/tide detail is not global;
- sea-level output is not suitable for coastal navigation;
- no direct port closure or shipping movement field;
- 16-day forecasts have increasing uncertainty with lead time;
- upstream model licensing/attribution must be preserved;
- free API is non-commercial only, with no SLA.

## 10. Complementarity within SupplySentry2

Open-Meteo could provide one shared environmental context layer:
- road: precipitation, snow, wind, visibility-related weather and temperature context (visibility product availability must be checked separately; do not assume all parameters from METAR exist in the weather API);
- rail: rainfall, snow, temperature, wind and potential soil/flood context around rail corridors;
- air: wind/precipitation/weather context around airports, complemented by METAR/TAF/SIGMET from AviationWeather;
- maritime: waves, swell, wave period, current and SST at sea corridors/near ports.

This is complementary to operational sources:
- a traffic API tells us whether a road incident/congestion is reported;
- rail operations feeds show actual train events;
- flight-status/NOTAM feeds provide actual aeronautical operation information;
- Open-Meteo supplies environmental context that may help explain or anticipate risk.

It does not prove causal relationships or confirm that a particular train, flight, vessel or shipment is delayed.

## 11. Prior project testing and current verification status

**Prior project-side testing recorded:** earlier SupplySentry2 feasibility experiments used Open-Meteo Marine and retrieved 2,112 measurements across several batches. The user ran investigation scripts for API behaviour, geographic coverage, missing data, route coverage and temporal consistency; tests and database persistence work were also recorded in the project history. Those were earlier local experiments, not rerun as part of this Stage B documentation review.

**Current Stage B work:** reviewed current official Marine API documentation, model/source table, variable units, forecast/history description, official terms, pricing and Historical Weather API. No new live query was performed in this Stage B checkpoint.

**Local endpoint test:** already represented by earlier project test records. When moving into Stage C, refresh a small selection of locations and verify the current API endpoint, returned grid coordinates, model identifier if available, timestamp validity, null values, units, duplicate behaviour, forecast/reanalysis distinction and latest update times. Do not repeat the earlier large-scale batch unless a specific unresolved question requires it.

## 12. Provisional assessment

**Provisional fit: strong shared weather/marine supporting source for a non-commercial academic prototype; not a transport operations feed.**

Strengths:
- one provider can support general weather and marine conditions;
- global models and regional higher-resolution models;
- free non-commercial access without an API key;
- explicit 600/min, 5,000/hour, 10,000/day and 300,000/month free limits;
- JSON/CSV/XLSX formats;
- forecasts up to 16 days;
- historical weather since 1940 and marine ERA5-Ocean wave reanalysis since 1940;
- Marine API included in every listed plan;
- CC BY 4.0 data attribution model.

Limitations:
- free tier is non-commercial and no uptime guarantee;
- exact paid plan prices are not exposed in readable pricing table;
- daily/monthly limits can constrain broad multi-location polling;
- different data models have different spatial/temporal resolutions and update cycles;
- historical products require Professional or higher on paid plan;
- environmental models do not prove a transport closure or actual shipment impact;
- sea-level values are not suitable for navigation and 15-minute current/tide data are regionally limited.

**Stage B disposition:** retain as a high-priority shared environmental source. Its ability to support weather and marine context with one provider may reduce the number of sources needed. Keep source/model provenance and forecast/reanalysis distinctions. Stage C should reuse the prior measurements and focus only on any newly unresolved gaps.
