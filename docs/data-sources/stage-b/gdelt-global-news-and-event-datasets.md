# Stage B source assessment — GDELT Global News, Events and Knowledge Graph

**Research date:** 2026-12-24  
**Project branch:** phase-2/source-feasibility  
**Stage:** B — detailed source feasibility  
**Assessment status:** DOCUMENTATION_VERIFIED; current 15-minute index successfully retrieved through hosted web access; DOC search endpoint and local raw-file download/parse remain untested because this runtime cannot resolve the API host.  
**Source role:** Cross-modal early-warning context — news articles, structured event mentions, organizations, locations, themes and event/tone indicators.

## 1. What GDELT is

The Global Database of Events, Language, and Tone (GDELT) is an open project that monitors worldwide print, broadcast and online news. It converts parts of that news coverage into machine-readable event records and article-level knowledge-graph annotations.

The project website describes monitoring sources in more than 100 languages and an archive reaching back to 1 January 1979. GDELT 2.0's event and knowledge-graph feeds specifically incorporate 65 machine-translated languages and publish new data every 15 minutes.

For SupplySentry2, GDELT could help discover:
- port, airport, railway or road disruptions reported in news;
- transport-worker strikes and industrial action;
- factory shutdowns, supplier incidents and production interruptions;
- border restrictions, export bans, sanctions and geopolitical events;
- fires, floods, storms and other reported hazards;
- company/organisation names and locations mentioned in the same article as an event.

It is an **early-warning and corroboration source**, not an authoritative operational status system. A GDELT-coded event is an automated interpretation of media coverage, not proof that the reported event happened exactly as coded.

## 2. GDELT is a family of different products

Do not treat every GDELT product as one endpoint. Their data, time windows and limits are different.

### A. DOC 2.0 API — recent full-text article search

- Base endpoint: `https://api.gdeltproject.org/api/v2/doc/doc`
- Purpose: search the monitored news index using keywords, phrases and structured query operators.
- Search window: rolling three months. The documentation allows a time window from 15 minutes up to the three-month window.
- Article list: 75 records by default; `maxrecords` can increase this to 250.
- Filters: exact phrase, Boolean OR, domain/domainis, source country, source language, GKG theme, tone, proximity and repeated-word operators.
- Output modes include article list, volume timeline, raw article-count timeline, tone/language/source-country timelines and image modes.
- This API returns article metadata/links and analytical summaries, not the complete text of every publisher's article.
- It is useful for targeted searches such as "port strike", "factory shutdown", "airport closure", or a named supplier, but does not replace collecting and reading the original publisher's page.

### B. GDELT 2.0 Event Database — structured event records

The 15-minute event feed uses the CAMEO event taxonomy and identifies reported actions/events and actors. Important field families include:
- event ID;
- event date and date-added/first-seen timestamp;
- actor 1 and actor 2 names/country/type/group fields;
- event, base and root CAMEO codes;
- QuadClass and Goldstein Scale;
- number of mentions, sources and articles;
- average article tone;
- actor and action geographic locations, coordinates and country codes;
- source URL.

This structure can help identify conflict, protest, diplomatic, coercive, assistance and other event categories. It was not designed specifically for supply-chain incidents. A CAMEO event code may be too broad to tell whether a factory stopped production, a port is closed, a shipment was delayed or a supplier is affected.

### C. Event Mentions

The Mentions dataset records individual news-article mentions of coded events. It is useful to:
- trace how an event is reported over time;
- see which articles mention an event;
- examine publication timestamps and source URLs;
- compare the spread of coverage between outlets.

The Events and Mentions tables are different: one row in Events represents a coded event; Mentions records the individual article references to that event. A large number of mentions does not necessarily mean many independent confirmations because outlets may syndicate or copy the same report.

### D. Global Knowledge Graph (GKG) 2.0

GKG processes articles to extract and associate:
- people;
- organisations and companies;
- locations;
- themes;
- counts and named entities;
- tone and other machine-generated textual/context measures.

This can add context that is absent from the CAMEO Events table. For example, an article may mention a named company, industrial facility and a strike-related theme even where a discrete CAMEO event record is not produced.

GKG is high-volume. The GDELT project says the 2015 GKG alone exceeds 2.5 TB in its historical discussion. Do not attempt to download the entire historical GKG archive for SupplySentry2.

### E. GDELT 1.0 historical event archive

GDELT's older 1.0 event archive reaches back to 1979 and is updated daily. It is useful for long historical event analysis, but it is not the same schema/update stream as GDELT 2.0 and should not be concatenated without explicit schema mapping.

## 3. Official documentation and access URLs

- GDELT overview: https://gdeltproject.org/about.html
- Data/query/download page: https://gdeltproject.org/data.html
- DOC API documentation: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
- GDELT 2.0 overview: https://blog.gdeltproject.org/gdelt-2-0-our-global-world-in-realtime/
- Raw 15-minute current English index: https://data.gdeltproject.org/gdeltv2/lastupdate.txt
- Raw 15-minute current translated index: https://data.gdeltproject.org/gdeltv2/lastupdate-translation.txt
- English master file list: https://data.gdeltproject.org/gdeltv2/masterfilelist.txt
- Translated master file list: https://data.gdeltproject.org/gdeltv2/masterfilelist-translation.txt
- Event codebook/CAMEO lookup: https://data.gdeltproject.org/documentation/CAMEO.Manual.1.1b3.pdf
- GDELT terms of use: https://gdeltproject.org/about.html (Terms of Use section)

The raw update indexes list the latest compressed Events, Mentions and GKG files and their sizes/checksums. Each of the English and translated streams has a separate index.

## 4. Access, authentication and formats

### Authentication

- DOC 2.0 API: no API key or account required in the official documentation.
- Raw data indexes and compressed data files: public HTTPS downloads; no API key documented.
- No account, key or paid subscription was required for the raw index retrieved in this research pass.

### Formats

| Product | Format / delivery |
|---|---|
| DOC article API | JSON, JSONP, JSONFeed; RSS/RSSArchive for ArticleList; CSV for supported modes; HTML visualisation |
| GDELT 2.0 Events | ZIP-compressed, tab-delimited CSV-style files |
| GDELT 2.0 Mentions | ZIP-compressed, tab-delimited CSV-style files |
| GDELT 2.0 GKG | ZIP-compressed, tab-delimited CSV-style files |
| GDELT 1.0 historical events | ZIP-compressed tab-delimited files |
| GDELT analysis tools | CSV and several specialised visual/graph formats |

The raw files use CSV-style extensions, but many are tab-delimited. Parse the file according to the official codebook/header, not by assuming commas separate the fields. GDELT files are schema-specific and can be wide/nested.

### DOC article-list fields

The ArticleList API returns article metadata such as title, URL, source/domain, source country, language, publication/seen date and relevance information depending on output mode. It does not deliver the publisher's full article body.

## 5. Current 15-minute feed check

The official current-update indexes were successfully retrieved through hosted web access during this research pass on 2026-12-24.

The English index listed a batch timestamped **2026-12-24 07:15:00 UTC**:
- Events ZIP: 36,283 bytes;
- Mentions ZIP: 54,140 bytes;
- GKG ZIP: 2,792,295 bytes.

The translated index listed a batch timestamped **2026-12-24 07:30:00 UTC**:
- translated Events ZIP: 43,736 bytes;
- translated Mentions ZIP: 53,666 bytes;
- translated GKG ZIP: 8,548,000 bytes.

This confirms that the public index was publishing recent 15-minute batch links at the time inspected. It does **not** establish that every batch is always complete, that every source language is translated immediately, or that every article/event is detected in its first 15-minute period. It also does not prove that the compressed files themselves were downloaded or parsed; only the index and file metadata were retrieved.

The three files in a single batch are not equal in size. GKG is materially larger than Events/Mentions. The translated GKG is larger than the English GKG in this observed batch. A continuous collector should therefore budget for storage and decompression, and start by processing only the needed tables/fields.

## 6. Time coverage and update frequency

| Product | Time range / refresh |
|---|---|
| DOC 2.0 API | Rolling 3-month search window; minimum timespan 15 minutes |
| GDELT 2.0 Events | 15-minute updates; current file archive begins February 2015 |
| GDELT 2.0 Mentions | 15-minute updates; event-mention stream associated with GDELT 2.0 |
| GDELT 2.0 GKG | 15-minute updates; begins February 2015 |
| GDELT 1.0 Events | Daily archive from 1979 through March 2013, with daily files after April 2013; legacy data stream |

The 15-minute update interval refers to the batch publication cadence, not guaranteed event-detection latency. An incident may be reported hours after it happened, and an older incident may be newly mentioned in a fresh article. Preserve both event date and first-seen/date-added/publication timestamps where available.

## 7. Usage limits and rate limiting

### DOC API

- GDELT's own documentation confirms its hosted APIs are rate-limited to protect the underlying search infrastructure.
- The official public DOC API documentation does not provide a stable numerical monthly quota, per-key quota or guaranteed requests-per-second allowance.
- The API can return HTTP 429 when its quota is exceeded.
- A GDELT project guidance post (2022) advised users encountering DOC/Context rate limits or doing high-volume querying to use Web NGrams 3.0 downloadable data instead of repeatedly querying the search APIs.
- Recent third-party tests published in 2026 observed 429 responses even with approximately one request every five seconds. This is an external observation, not an official universal SLA. It reinforces that the endpoint can be throttled unpredictably.

Practical approach if the DOC API is tested:
- send a small number of targeted requests;
- do not parallelise queries;
- use one request every five seconds as a cautious initial ceiling, not a guaranteed allowance;
- inspect response status, content type and body; some API errors may be HTML/text rather than JSON;
- implement exponential backoff and respect any Retry-After header;
- cache results and avoid repeating identical searches.

### Raw 15-minute files

- No API request quota is documented for downloading the current index and batch files.
- Raw files are public downloads, but repeated downloads of identical files are wasteful. Use the last-update index and checksum/filename to fetch only new batches.
- The practical constraints are download bandwidth, file volume, parsing, storage and missed-batch recovery.
- If a collector misses a batch, use the master file list or a bounded time recovery process; do not redownload the entire archive.

### Google BigQuery

GDELT offers BigQuery copies of large datasets with 15-minute updates. This project should not depend on BigQuery without checking the account/billing model and the user's explicit preference; BigQuery was previously avoided because it requires billing setup. It is not necessary for a small local collector if the raw feed files are filtered locally.

## 8. Cost and licence

- GDELT describes its datasets as free and open.
- The official Terms of Use say datasets are available for unlimited and unrestricted academic, commercial or governmental use without fee.
- The same Terms explicitly allow redistribution, rehosting, republication and mirroring.
- Any use or redistribution must include citation to the GDELT Project and a link to https://www.gdeltproject.org/.

This is substantially more permissive than some commercial AIS and maritime intelligence providers. Preserve the original dataset batch timestamp, filename/checksum and attribution.

No paid API tier or subscription was found for the public DOC API or raw data files. BigQuery has a separate cloud billing model and is not needed for this assessment.

## 9. Geographic, language and publisher coverage

- GDELT's project overview describes monitoring print, broadcast and online sources from across the world, in more than 100 languages.
- GDELT 2.0's DOC, Events and GKG documentation describes 65 machine-translated languages.
- The DOC API allows source-country and source-language filters.
- The GDELT project itself cautions that countries with smaller media systems may be less represented than larger countries with extensive media output.
- Coverage is limited to publicly monitored media sources and is not a census of all media, government notices or local reports.

For SupplySentry2, India, East Asia, Europe and major trade corridors are potentially covered, but article density and language coverage must be tested for Tamil, Hindi, Chinese, Japanese, Korean and other relevant local-language reporting. The 65-language translated stream does not mean that every language or every article is translated equally or without delay.

## 10. Data quality, reliability and interpretation risks

Strengths:
- broad international media monitoring;
- event coding and article-level themes/locations/organisations;
- high update cadence in raw 2.0 feed (15-minute batches);
- multiple independent article mentions can show how a report spreads;
- search can filter language, source country, domain and topic;
- free, open and redistributable with attribution.

Risks:
- automated classification can be wrong; CAMEO codes and GKG themes are interpretations, not verified facts;
- repeated/rewritten/syndicated articles can inflate the number of mentions; they are not necessarily independent confirmations;
- article publication time, event time and GDELT first-seen time are different and must not be conflated;
- location mentions may refer to a person, company, historical example or another context, not necessarily the event location;
- a sentiment/tone score is not a measure of event severity or risk;
- GDELT monitors what the media reports; unreported factory shutdowns/transport delays will not be present;
- coverage density varies by country, publisher, language and topic;
- DOC ArticleList gives metadata/URLs, not the full article body;
- public search endpoints can be rate-limited without a stable public numeric quota;
- GKG can be large and nested, and raw archive processing is non-trivial.

A spike in coverage is a media-attention signal. It is not proof that the event is severe or that a route or shipment has been disrupted.

## 11. Complementarity within SupplySentry2

GDELT can contribute a broad, cross-modal **early signal** that operational feeds may not contain:
- reports of industrial action or factory incidents;
- official or media reports of road, rail, airport, port or border disruptions;
- geopolitical events, conflict, sanctions and trade restrictions;
- supplier and company names in news coverage;
- reported hazards and event narratives that can be cross-checked against GDACS, USGS, IMD, Open-Meteo or transport-specific data.

How it complements the current candidate set:
- transport APIs (HERE/TomTom, Network Rail/Darwin, FlightAware/AAI) provide structured operational or status observations;
- GDACS/USGS/IMD/Copernicus provide hazard or warning products;
- UN Comtrade provides aggregate country/commodity trade exposure;
- GDELT can find media-reported disruptions and context across those same modes and geographies.

It should **not** be treated as a source of confirmed facts by itself. A high-confidence workflow would retain article URL/title/source/date, identify duplicate/syndicated stories, retrieve the publisher/official source where possible, then compare the event's time/location with authoritative transport, weather or hazard observations.

Potential duplication:
- GDELT DOC and Google News RSS both return news articles. We may not need both as permanent collectors. Compare actual article coverage, language, duplication rate, relevance and rate-limit behaviour before choosing one.
- GDELT Events and GKG are generated from the same monitored media ecosystem, not independent external confirmation. Do not count their agreement as two independent sources.

## 12. Practical test status

**Completed in this research pass:**
- reviewed the official GDELT overview, DOC API announcement/documentation, data page, event/mentions/GKG update cadence and terms;
- opened the live English `lastupdate.txt` index and observed the 2026-12-24 07:15 UTC batch;
- opened the live translated `lastupdate-translation.txt` index and observed the 2026-12-24 07:30 UTC batch;
- inspected the actual file names, checksums and compressed file sizes in those index responses;
- verified official unlimited-use/redistribution terms with attribution;
- confirmed the DOC API uses a rolling three-month window and caps ArticleList at 250 records;
- checked official guidance that hosted APIs are rate-limited and users with high-volume needs should prefer downloadable datasets.

**Not completed:**
- an attempt to open the DOC API query for a small "port strike" search was blocked by the hosted web gateway;
- a direct Python requests call to `api.gdeltproject.org` failed DNS resolution in this runtime; this is an environment limitation, not evidence that the API is down;
- no raw ZIP batch was downloaded or parsed;
- no column-level schema validation, duplicate analysis or relevance test was run in this pass;
- no measurement of the actual DOC API rate limit was performed;
- no comparison against Google News RSS or project-specific news experiments was run here.

The user's earlier local experiments found GDELT rate-limit messages and download difficulties. That earlier project evidence is consistent with the documented rate-limiting risk; it does not mean the public raw indexes are currently unavailable.

### Suggested small DOC API PowerShell test for Stage C

Use one request only. This tests the article search path and does not need a key.

    $uri = "https://api.gdeltproject.org/api/v2/doc/doc?query=%22port%20strike%22&mode=artlist&format=json&maxrecords=3&timespan=24h&sort=datedesc"

    try {
        $r = Invoke-WebRequest -Uri $uri -Method Get -TimeoutSec 30
        "HTTP: $($r.StatusCode)"
        "Content-Type: $($r.Headers['Content-Type'])"
        "Body length: $($r.Content.Length)"
        try {
            $json = $r.Content | ConvertFrom-Json
            $json.articles | Select-Object title, url, domain, language, sourceCountry, seendate |
                Format-Table -AutoSize
        } catch {
            "Response was not JSON. First 1000 characters:"
            $r.Content.Substring(0, [Math]::Min(1000, $r.Content.Length))
        }
    } catch {
        "GDELT DOC request failed: $($_.Exception.Message)"
        if ($_.Exception.Response) {
            "HTTP status: $([int]$_.Exception.Response.StatusCode)"
        }
    }

### Suggested small raw-index PowerShell check for Stage C

This only downloads the three files referenced by the newest English 15-minute index. It can use several MB per batch depending on the current GKG file. Do not schedule it every minute; first validate one batch manually.

    $index = "https://data.gdeltproject.org/gdeltv2/lastupdate.txt"
    $lines = Invoke-RestMethod -Uri $index -TimeoutSec 30

    $dest = Join-Path $env:TEMP "gdelt-stage-c"
    New-Item -ItemType Directory -Force -Path $dest | Out-Null

    foreach ($line in $lines) {
        $parts = ($line -split '\s+')
        if ($parts.Count -ge 3) {
            $url = $parts[2]
            $name = [System.IO.Path]::GetFileName(([uri]$url).AbsolutePath)
            $out = Join-Path $dest $name
            Invoke-WebRequest -Uri $url -OutFile $out -TimeoutSec 120
            Get-FileHash $out -Algorithm MD5
            Get-Item $out | Select-Object Name, Length
        }
    }

    Get-ChildItem $dest

For a robust collector later, compare the downloaded checksum with the MD5 in the index and only commit a batch as complete after all required files have been fetched and validated. Preserve the index timestamp and file names to recover missed batches.

## 13. Provisional assessment

**Provisional fit: useful broad news/event early-warning source with excellent reuse terms; DOC API reliability is uncertain, while raw 15-minute feed ingestion is promising but requires controlled testing. Not approved for integration yet.**

Why it merits consideration:
- broad cross-modal news coverage and 65-language translation in GDELT 2.0;
- 15-minute Events/Mentions/GKG batch stream;
- searchable three-month DOC article index;
- article, source, actor, location and theme metadata;
- free and explicitly redistributable with attribution;
- can complement official operational and hazard sources by surfacing events not covered by their APIs.

Reasons to limit its role:
- media coverage is indirect evidence, not operational truth;
- automatic event/theme/geo coding can be wrong;
- DOC search has a short rolling window, max 250 articles per call and uncertain throttling;
- 15-minute raw data requires polling, decompression, parsing, deduplication and retention design;
- GKG can be large and nested;
- significant overlap with Google News RSS as an article-discovery source.

**Stage B disposition:** retain GDELT as a high-priority news/event candidate for Stage C, but prefer a controlled raw 15-minute feed experiment over a high-frequency DOC API polling design if the DOC endpoint remains throttled. Compare it with Google News RSS before selecting either or both. Treat all GDELT-derived records as candidate observations that require corroboration, not confirmed disruptions.
