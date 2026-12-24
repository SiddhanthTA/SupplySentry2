# Stage B source assessment — Network Rail Open Data Feeds (TRUST Train Movements)

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; account access and live sample parsing pending.  
**Source role:** Rail operations — real-time train movement events, train cancellations, activation/reinstatement and delay-related context.

## 1. What the source provides

Network Rail publishes operational open data feeds for the UK rail network. The relevant feed is **Train Movements**, based on the TRUST (Train Running System TOPS) operational reporting system.

The feed reports train progress at timetabled calling and passing points. The documented message types are:
- 0001 — Train Activation;
- 0002 — Train Cancellation;
- 0003 — Train Movement;
- 0004 — Unidentified Train (not used in production, per the feed documentation);
- 0005 — Train Reinstatement;
- 0006 — Change of Origin;
- 0007 — Change of Identity;
- 0008 — Change of Location.

The documentation describes a current single topic named `TRAIN_MVT_ALL_TOC`. Older per-operator and freight-specific topic names are retained in the wiki for historical reference. Do not configure a new integration against the legacy `TRAIN_MVT_FREIGHT` name. The current all-operator feed is the candidate to examine; the actual presence and identification of freight services must be verified from sample events and current reference data.

### Freight relevance

This feed is especially interesting because the railway delay-attribution code family includes:
- freight terminal operations causes;
- freight operating causes;
- infrastructure causes;
- mechanical/fleet causes;
- Network Rail operating causes;
- external events and reactionary delays.

That provides a way to associate a train movement/cancellation with a recorded operational cause in some cases. However, not every train movement event includes a full cause code and not every delay is attributed immediately.

## 2. Official access and technical documentation

- Network Rail public open-data description: https://www.networkrail.co.uk/who-we-are/transparency-and-ethics/transparency/open-data-feeds
- Network Rail Open Rail Data Wiki — feed overview: https://wiki.openraildata.com/index.php/About_the_feeds
- Train Movements feed description: https://wiki.openraildata.com/index.php/Train_Movements
- Delay Attribution Guide: https://wiki.openraildata.com/index.php/Delay_Attribution_Guide
- Public feed access portal: https://publicdatafeeds.networkrail.co.uk/
- Network Rail Data Feeds Licence information: https://www.networkrail.co.uk/who-we-are/transparency-and-ethics/transparency/
- Technical account registration is required; Network Rail says the public can apply, first come/first served, with access currently restricted to 1,000 users.

Network Rail describes these as operational feeds made available to the public for developers and the rail industry. The account must be activated before feed access.

## 3. Authentication and access model

- Create an account at `publicdatafeeds.networkrail.co.uk`.
- Wait for account activation.
- Connect with the issued feed credentials.
- Realtime feeds use a message broker, not ordinary REST polling.
- Supported transport/client protocols documented by the Open Rail Data Wiki:
  - STOMP;
  - OpenWire;
  - AMQP (for Network Rail feeds on TCP port 61612).
- Static feeds are available through authenticated HTTP GET.

The documentation recommends maintaining one account, connecting once and consuming multiple relevant feeds from the same connection. It also recommends exponential backoff on reconnection, use of heartbeats and durable subscription where short-term message buffering during a disconnect is needed.

No separate API key or public OAuth app flow is documented; access is account/credentials based.

## 4. Data format and event structure

The Train Movements feed is documented as JSON messages.

Each event has a two-part structure:
- `header`;
- `body`.

Messages are sent in a JSON list, normally every five seconds or when 32 messages have accumulated. Empty arrays are valid.

The feed wiki provides JSON schemas and examples. Actual payload inspection is needed to identify the useful field names and nullability for the project. Event content is based on TRUST movement and status reports rather than a single flat train-status snapshot.

Documented timestamp convention: timestamp values are milliseconds since the Unix epoch. The wiki warns of a known British Summer Time issue in which several timestamp fields may appear one hour in the future; it lists affected fields including `gbtt_timestamp`, `planned_timestamp`, `actual_timestamp`, `canx_timestamp`, `dep_timestamp`, `orig_dep_timestamp` and `original_loc_timestamp`. This is a serious normalisation issue that must be handled with timezone-aware tests rather than a blind global timestamp correction.

## 5. Coverage

- Geographic coverage: Network Rail-managed rail infrastructure in **Great Britain**.
- This is not a global rail feed and does not cover Indian Railways.
- The feed covers movement reporting across the Network Rail system; actual feed completeness may vary by train and reporting point.
- The Train Movements feed is based on timetabled calling/passing points; it is not a continuously sampled GPS track for every train.

The Network Rail site describes multiple other feeds that complement Train Movements:
- TD — train-describer berth data at signalling level;
- RTPPM — public train punctuality/performance measure;
- SCHEDULE — daily schedules in CIF or JSON;
- VSTP — late-notice schedules;
- TSR — weekly temporary speed restrictions;
- reference data including locations and codes.

Do not bundle these all into the project just because they exist. Each would require a separate usefulness and integration assessment. The Train Movements feed is the first candidate.

## 6. Timeliness, volume and historical availability

Network Rail's feed overview reports:
- Train Movements: real-time; up to 600 messages per minute;
- TD: real-time; up to 6,000 messages per minute;
- RTPPM: one message per minute;
- Schedule extracts: daily;
- temporary speed restrictions: weekly.

Important distinction: "up to 600 per minute" is the documented message throughput of the Train Movements feed, **not a per-user REST request quota**. This is a push stream; the client subscribes and receives events.

The Train Movements wiki says TRUST reports at roughly 30-second intervals and rounds reported values to whole minutes. This is operational reporting, not a precise GPS trace. It also states that TRUST does not provide predictions and only reports events that have happened.

TRUST can be updated after the fact: manually entered delay reports may overwrite or amend previous automatic reports, sometimes several days later. The wiki says TRUST should be historically correct, but this also means the same event history can be revised after initial receipt.

The wiki documents a short weekly planned outage in the early hours of Sunday, usually around 02:00–02:15 UK time, lasting about five minutes; missed messages are sent after the feed resumes.

Durable subscriptions can buffer messages during short subscriber disconnections, but the documentation warns that message retention is limited and intended for short-term subscriber failure, not long-term history. Long-term historical query/archive availability is not established for this feed.

## 7. Pricing, usage limits and account limits

Network Rail describes the specific open feeds as freely released for developer/research use under its Data Feeds Licence and says that the licence uses the Open Government Licence (OGL) terms.

Access constraints:
- account registration and activation required;
- first-come, first-served;
- public feed access currently restricted to 1,000 users;
- no numeric per-account request rate applies in the same way as a REST API because this is a subscription stream;
- no universal per-user throughput quota or cost was found in the public docs.

The "up to 600 messages per minute" figure is feed output throughput, not the account limit. Use a single subscriber connection and follow the feed usage guidelines.

Network Rail's public page does not promise a complete uptime SLA; it says the service is monitored and users may be notified of problems, but no guarantee of availability or total uptime is made.

## 8. Licensing, storage and redistribution

Network Rail describes its specific open feeds as reusable by developers and researchers under the Network Rail Infrastructure Limited Data Feeds Licence, which refers to the Open Government Licence terms. The Open Government Licence generally permits free re-use subject to its conditions, including attribution and exclusions. Confirm the current full OGL text and any applicable feed-specific restrictions before public release.

Network Rail also states:
- the feeds belong to Network Rail Infrastructure Limited;
- users must not use Network Rail, National Rail or train-company brands/logos in a misleading way;
- an application using the feed must not be described as "official".

The public source material does not provide a numerical raw-data retention cap for this feed. The OGL licence is the most promising reuse basis among the rail candidates examined so far, but attribution, database rights, third-party information and current feed-specific conditions should still be checked.

## 9. Data quality and limitations

Strengths:
- operational event types, including activation, movement, cancellation and reinstatement;
- event timestamps and timetable-related context;
- current movement topic includes all train operating companies according to the wiki;
- delay-attribution categories include freight-terminal and freight-operating causes;
- machine-readable JSON and published schemas;
- near-real-time stream.

Risks:
- not every location produces a TRUST movement report;
- TRUST can be entered/updated after the event; changes may arrive late;
- the wiki says Darwin generally captures more/better quality and ad-hoc passenger information than TRUST for customer-facing service predictions;
- no predicted arrival/departure times from TRUST itself;
- times are rounded to whole minutes;
- known British Summer Time timestamp issue;
- it is not a GPS feed;
- the stream can be high-volume and requires database/state reconstruction;
- freight identification and coverage in the current combined feed need sample validation.

## 10. Complementarity within SupplySentry2

This is one of the more relevant rail candidates for freight-disruption monitoring because it can contribute train-movement and cancellation events and has freight-related delay-attribution categories.

Possible combined interpretation:
- a weather or disaster source reports a hazard;
- Network Rail movement events show train movement/cancellation changes nearby;
- a delay-attribution code may provide a railway-recorded reason;
- a road or port data source may show a multimodal consequence near an interchange.

This does **not** show a named shipment, commodity, wagon load or consignment status by default. It can show that rail operations were affected, not which company's goods were delayed.

## 11. Practical testing status and next test

**Completed:** reviewed Network Rail's official public data-feed terms and access page, the Open Rail Data Wiki feed overview, Train Movements description and delay-attribution reference.

**Not completed:** no account was created; no subscription credentials were received; no STOMP/AMQP connection was opened; no message stream was captured or parsed.

When testing is authorised:
1. register once at the official feed portal;
2. request only the Train Movements feed first;
3. subscribe using one STOMP connection and a conservative client heartbeat;
4. capture a short, controlled sample;
5. verify message topics, JSON headers/body, event type distribution, train identifier, location codes, timestamps and freight-service identification;
6. inspect late amendments/duplicate event behaviour and the documented DST issue;
7. confirm that delay codes and freight operator indicators appear in the sample;
8. stop the client cleanly and do not leave reconnect loops running.

The test should not subscribe to the high-volume TD feed until there is a clear need.

## 12. Provisional assessment

**Provisional fit: strong UK rail operations candidate with potential freight relevance; not a global or India rail source.**

Strengths:
- public registration open to interested users subject to 1,000-user cap;
- free open-data feed under OGL conditions;
- real-time movement events;
- JSON messages over a subscription stream;
- freight delay-attribution categories;
- other reference/schedule feeds exist if later needed.

Limitations:
- GB-only;
- no guaranteed uptime;
- complex event stream and state reconstruction required;
- no predictions and no continuous GPS trace;
- feed may be amended retrospectively;
- historical message retention is short-term in durable subscriber queues;
- freight coverage/identification must be validated in a sample.

**Stage B disposition:** high-priority rail candidate for UK rail operational disruption and freight movement context. It is a more promising open freight-relevant candidate than passenger-only status services, but it does not solve Indian or global rail coverage. Do not select it without considering the project's chosen geography and the data-processing effort.
