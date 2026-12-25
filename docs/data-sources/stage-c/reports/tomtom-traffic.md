# TomTom Traffic Stage C Report

**Branch:** \`phase-2/source-feasibility\`  
**Status:** Probe and offline tests prepared; user-run pending.

## Purpose and scope

Evaluate whether TomTom's Traffic API can provide useful road-risk context for the Chennai–Ennore–Kamarajar pilot. This is a bounded feasibility test, not a production connector or an integration approval.

## Important API distinction

TomTom's current documentation describes:
- **Orbis v2 Incident Details:** \`GET https://api.tomtom.com/maps/orbis/traffic/incidents/details\`, with a WGS84 bbox, \`TomTom-Api-Version: 2\`, \`TomTom-Api-Key\`, and an \`Attributes\` header.
- **Flow Segment Data:** the currently documented structured point-to-nearest-road-segment endpoint is \`/traffic/services/4/flowSegmentData/{style}/{zoom}/{format}\` under the older TomTom Maps API. It is not the Orbis v2 flow endpoint. Orbis v2's documented flow service describes vector/raster tiles, which are not the structured segment response needed here.

Therefore the experiment intentionally tests Orbis v2 incidents separately from legacy Maps v4 flow segment data. A result from the latter must not be described as Orbis v2.

## User key setup

The user created a MyTomTom key with the **Traffic API** product selected. The key is held locally as \`TOMTOM_API_KEY\`; it must never be pasted into chat, committed, printed, or written to output files. Product selection does not guarantee every endpoint is entitled, so HTTP 401/403 results are recorded as access gates, not bypassed.

## Bounded probe

Maximum three sequential GET requests:
1. One Orbis v2 Incident Details query over bbox \`80.245,13.045,80.405,13.325\` (minLon,minLat,maxLon,maxLat), current incidents only.
2. One Maps v4 Flow Segment Data query at an Ennore-approach candidate point.
3. One Maps v4 Flow Segment Data query at a Kamarajar-approach candidate point.

No retries, pagination, redirects, parallel calls, paid upgrades, or repeated sampling. Response cap 2 MiB per request; timeout 20 seconds. Stop immediately on HTTP 401, 403 or 429. Raw JSON responses and summary are local experiment outputs and must not be committed.

The two flow points are candidate coordinates for endpoint/coverage screening only. Returned nearest-segment geometry must be checked before assigning a result to a named road or claiming it represents a port approach.

## Fields to inspect

Flow: FRC, currentSpeed, freeFlowSpeed, currentTravelTime, freeFlowTravelTime, confidence, roadClosure, segment coordinates. The requested speed unit is km/h; travel times are seconds; confidence is a 0–1 indicator.

Incidents: array structure, count, geometry, iconCategory and available incident properties. An empty array is a valid observation for that query time and bbox, not proof that incidents never occur there.

For both: HTTP status, content type, response size, response Date header, JSON validity, request latency, schema completeness and errors. Retrieval time is recorded separately from provider response Date and any event-specific time fields.

## User-run commands

From the repository root in PowerShell:

\`\`\`powershell
git pull origin phase-2/source-feasibility
$env:TOMTOM_API_KEY = Get-Clipboard
py -3.12 .\experiments\source-probes\stage-c\test_tomtom_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_tomtom_traffic.py --show-plan
py -3.12 .\experiments\source-probes\stage-c\probe_tomtom_traffic.py
\`\`\`

The first environment-variable command is only needed if the terminal session was restarted. Copy the key in MyTomTom immediately before running it. It reads the clipboard without printing the key.

Send the terminal output and the generated \`summary.json\`. Do not send the API key or raw response files.

## Interpretation limits and rights

- HTTP 200 is not by itself a technical pass; inspect schema, fields and geometry.
- A point query returns the nearest road segment. The returned segment geometry may not be the road the candidate point was intended to represent.
- Two points and one incident bbox are a small pilot screen, not broad coverage or reliability validation.
- Traffic observations are a time-specific snapshot, not a historical baseline or guaranteed incident archive.
- Public/free evaluation access does not itself settle automated recurring retrieval, persistent storage, derived use, dashboard display or redistribution. Review TomTom's applicable terms before any such use.
- Do not infer transport disruption solely from a nearby incident or a speed deviation.
- Generated output remains local and must not be committed.

## Official documentation

- [Orbis v2 Incident Details](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-incidents/incident-details)
- [Orbis v2 Traffic Flow service](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/traffic-flow/traffic-flow-service)
- [Maps Flow Segment Data](https://docs.tomtom.com/traffic-api/documentation/tomtom-maps/v1/traffic-flow/flow-segment-data)
- [Orbis v2 migration guide](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/migration-guide)
- [TomTom pricing](https://docs.tomtom.com/pricing)
