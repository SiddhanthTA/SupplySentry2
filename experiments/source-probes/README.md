# Read-only source probes

Run these scripts from the repository root in Windows PowerShell. They perform 14 single, small GET requests and print compact response summaries. The script does not save complete source responses or make repeated calls to test limits.

## Run

```powershell
Set-Location <path-to-your-SupplySentry2-clone>
git switch phase-2/source-feasibility
powershell -NoProfile -ExecutionPolicy Bypass -File .\experiments\source-probes\probe_public_sources.ps1
```

For PowerShell 7, `pwsh -NoProfile -File ...` is also fine.

## What is tested

- GDACS recent event feed
- Open-Meteo Marine forecast at Chennai
- IMF PortWatch daily port activity service
- IMD port warning, sea-area bulletin and coastal bulletin (includes port-signal text)
- NGA World Port Index query
- AviationWeather METAR for Chennai airport (VOMM)
- USGS global earthquake daily GeoJSON feed
- Copernicus EMS first three public mapping activations
- GloFAS published flood-forecast product download API index
- Google News RSS search feed
- GDELT DOC 2.0 news search
- The historical UKMTO endpoint supplied in the project brief

The UKMTO URL is explicitly treated as an **unverified legacy endpoint**, not as a confirmed official public API.

## Safety and interpretation

- Each URL is requested once per script run. Do not loop or repeatedly rerun it to test rate limits.
- No API keys, passwords or account tokens are included.
- Do not paste any secrets in chat. The script does not need them.
- HTTP 200 proves only that a response was returned. We still need to verify whether the payload contains useful, current, correctly located records.
- HTTP 204 may be a valid no-data response for a specific query. A 403 may indicate access control or IP restrictions. A 429 means stop and respect the provider's rate limit.
- The report prints response keys and a small sample only. It does not archive whole feeds or news articles.
- If a source fails, share the source name, HTTP status/error, content type and response snippet. Remove any personal or secret values before sharing.

## Tests deliberately deferred

HERE, TomTom, NASA FIRMS and OpenSky require API keys, account access or a licensing/permission review for the intended usage. FAA NOTAM machine-to-machine access requires registration and a service agreement. Do not create credentials or accept paid terms just for this first test round.
