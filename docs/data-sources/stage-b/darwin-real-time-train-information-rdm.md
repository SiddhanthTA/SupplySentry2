# Stage B source assessment — Darwin Real Time Train Information (Rail Data Marketplace Pub/Sub)

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; subscription, credentials and actual Kafka payload test pending.  
**Source role:** Great Britain rail operations — live train-running information, predictions, delays and cancellations.

## 1. What the source provides

Darwin is Rail Delivery Group's real-time train running and related information service. The Rail Data Marketplace (RDM) product describes the source as providing:
- live train information and predicted arrival times;
- cancelled train information;
- reasons for train delays and cancellations;
- train schedule records and changes;
- train movements and running predictions.

The RDM Pub/Sub documentation explains that the feed contains real-time creation/change updates to train schedule records, train movements and predictions produced by Darwin. The underlying Darwin data model also includes timetable/reference updates, actual/forecast information, station messages, train alerts and other update messages.

This is potentially useful for understanding when rail services are disrupted and how long delays may last. However, Darwin is a passenger-facing National Rail information system. It should not be treated as a freight wagon, rake, commodity or consignment tracker. Freight-service coverage in this product is not established.

## 2. Current distribution route: Rail Data Marketplace

- RDM product: https://raildata.org.uk/dataProduct/P-d3bf124c-1058-4040-8a62-87181a877d59/overview
- RDM product version metadata (Darwin Real Time Train Information, v2.0): see the product page above.
- RDM Pub/Sub technical overview (Rail Delivery Group, RSPS5053): https://www.rspaccreditation.org/publicDocumentation.php#RSPS5053
- RDM example Python client: https://github.com/raildatamarketplace/rdm-darwin-kafka-client
- RDM API/data-product access guide: https://raildata.org.uk/dashboard/helpAndInformation/guides/how-to-consume-an-api-data-product
- Rail Data Marketplace: https://raildata.org.uk/

The current assessment focuses on the **RDM Pub/Sub product**, not the older National Rail Data Portal (NRDP) direct subscription route. The Open Rail Data Wiki notes the NRDP retirement has been delayed until 2027 and that new NRDP sign-ups stopped on 25 November 2026. The RDM product is therefore the more relevant path for a new feasibility evaluation.

## 3. Access, authentication and protocol

This is **not a standard REST API**. It is a Kafka publish/subscribe event stream.

Access workflow:
1. create or sign in to a Rail Data Marketplace account;
2. subscribe to the Darwin Real Time Train Information product;
3. wait until the subscription is active;
4. obtain the consumer key and consumer secret from the Pub/Sub access tab;
5. use the product's bootstrap server, SASL mechanism and security protocol;
6. configure SSL and the required CA certificate/bundle;
7. consume the appropriate topic with a Kafka client.

The consumer key and secret act as the consumer username/password. A public Python example uses the `confluent-kafka` client. Actual broker configuration values are exposed in the active product subscription and must not be guessed.

Credentials are account-specific and must remain private. Do not commit the consumer key, consumer secret, bootstrap server configuration or local certificate paths to GitHub.

## 4. Data formats and topic options

The RDM Pub/Sub documentation identifies four topic variants:
- base topic;
- JSON topic;
- Avro topic;
- XML topic.

Messages can therefore be consumed as base/string messages, JSON, Avro-serialised messages or XML, using a Kafka client.

Important schema limitation:
- the RDM product metadata warns that the JSON and Avro schema provided does not cover the inner layer of the JSON/Avro topics;
- the RDM documentation identifies XSD schemas for the XML topic;
- the public ASSIST documentation index lists current Darwin interface specifications and schemas (including Push Port v27 material, issued August 2026).

This creates a meaningful format trade-off:
- JSON may be easier to inspect but the inner payload schema may be incomplete;
- Avro may be compact, but its schema completeness limitation must be checked;
- XML is more verbose, but the XSD provides a better documented structure for parsing and validation.

For feasibility testing, the XML topic should be evaluated alongside JSON rather than assuming JSON is automatically the easiest or safest integration. A short sample will show whether the outer envelope and inner event payload are both straightforward to parse.

## 5. Geographic coverage

The RDM product metadata lists **England, Scotland and Wales** as the data's geographic coverage.

The licence metadata for the v2 product says territorial permissions are global. That is a statement about where a consumer may access/use the licensed data, not evidence that Darwin supplies global railway information.

For the project, treat data coverage as Great Britain only unless the publisher confirms additional operational coverage. It is not an Indian or worldwide rail source.

## 6. Update frequency and history

- RDM product metadata says update frequency is **Live**.
- The Pub/Sub channel is a real-time event stream, not a request-response polling API.
- The product metadata's temporal granularity is listed as Day, but this does not establish a historical archive depth.
- The current Pub/Sub documentation says timetable/reference files and snapshots are exposed as a separate RDM file product, not necessarily inside the real-time Pub/Sub subscription.
- The reviewed RDM product information does not establish how long Kafka messages are retained by the broker or provide a long-term historical incident API.

Therefore:
- current/live feed: confirmed by product metadata;
- precise end-to-end latency: not specified;
- historical query/archive depth: not established for this Pub/Sub product;
- snapshots and timetable/reference files: separate RDM file product should be investigated separately if history or schedule baselines become necessary.

## 7. Pricing, usage limits and SLA

The RDM metadata for the current Darwin Real Time Train Information product states:
- charging model: **Free**;
- subscribers can access the data free for the subscription duration;
- prepaid: No;
- fair usage limit: **No**;
- all registered users can subscribe (subject to the product subscription process);
- licence term: one year with automatic renewal;
- notice period: one week;
- service-level agreement: **No**.

The product does not publish a numeric Kafka messages-per-second allowance or broker quota in the accessible catalogue material. "No fair usage limit" is the RDM product licence metadata, not proof of unlimited technical bandwidth or guaranteed service capacity.

No separate pay-as-you-go price is published for this free product. Confirm current subscription terms and any product changes in the account before using it in a deployed service.

## 8. Licence and data reuse

The v2 RDM product is marked Open (restrictions may apply). The catalogue's licence metadata states:
- data may be made freely available or distributed to third parties;
- raw data may not be resold "as is" or in substantially unmodified form;
- commercial use is permitted only where the data is materially augmented, integrated with other data sets or otherwise enhanced to add value;
- received data may be retained;
- territorial permissions are Global;
- attribution is National Rail.

This is more useful than a strict no-retention licence for a research system, but it is not unrestricted public-domain data. The special condition against resale as-is and the requirement for material augmentation must be respected. The complete agreement accepted during subscription governs actual permitted use, especially if the project later becomes publicly accessible or commercial.

The technical RSPS5053 document carries a confidentiality/copyright notice. Its detailed contents should not be copied into public project documentation without permission; use the publisher's public product metadata, approved schemas and subscription documentation for implementation.

## 9. Data quality and reliability

The RDM product listing displays a user rating/overall score of 3/5 for one product listing, but the catalogue does not publish detailed accuracy, completeness, uniqueness or validity metrics. The RDM product also states there is no SLA.

Positive aspects:
- official industry service for train-running information;
- live event stream;
- predictions and cancellation/delay reasons;
- separate topic formats;
- published XML schema material;
- free subscription according to current catalogue terms.

Risks:
- incomplete JSON/Avro inner schema support;
- a Kafka consumer must reconstruct and interpret event updates;
- real-time event streams require robust handling of reconnects, duplicates, out-of-order messages and replay;
- no SLA or detailed field-level quality score;
- no confirmed freight train/consignment coverage;
- historic archive depth and broker retention not confirmed.

## 10. Complementarity within SupplySentry2

Darwin could provide the passenger-rail operations side:
- expected arrival/departure and train-running predictions;
- cancellation and delay reasons;
- live schedule changes and station messages.

It may complement the NationalRail Disruptions API:
- Darwin is stronger for train-level running predictions and service updates;
- NationalRail Disruptions is described as station messages, bulletins, disruptions and incidents.

There is overlap in delays and cancellations, so the two products should not both be selected automatically. We should test whether their actual payloads provide distinct additional information.

Darwin does not provide road incidents, airport/flight operations, freight consignment status or a complete end-to-end cargo tracking record.

## 11. Practical testing status and next test

**Completed:** reviewed current RDM product metadata, RDM Pub/Sub technical documentation, official documentation index, publisher-provided Python Kafka example and licence details.

**Not completed:** no RDM account was created, no subscription was requested, no consumer key/secret was issued, no Kafka connection was made and no live event was parsed.

When testing:
1. subscribe to the current Darwin Real Time Train Information product in RDM;
2. retrieve the active broker/topic/SASL/SSL values from the product access tab;
3. run the publisher's sample Python Kafka client locally with credentials held in environment variables;
4. capture a short controlled sample from XML and JSON topics;
5. compare inner payload completeness, schema validation, event types, timestamps, train IDs, delay/cancellation reasons and station codes;
6. verify how often updates arrive and how a consumer detects missed messages/reconnects;
7. identify whether freight trains appear and whether there are any freight-specific fields;
8. confirm broker retention and accepted data reuse terms in the active subscription.

No polling is needed; this is a stream. Avoid leaving an unneeded consumer subscribed continuously.

## 12. Provisional assessment

**Provisional fit: promising free real-time passenger-rail operations feed for Great Britain; moderate integration complexity; freight fit unproven.**

Strengths:
- live train running predictions and delay/cancellation context;
- RDM subscription is free with no declared fair-use limit;
- consumer credentials and Python Kafka example are documented;
- XML, JSON and Avro topic options;
- global territorial licence permission and retention of received data, subject to special reuse restrictions.

Limitations:
- actual information covers England, Scotland and Wales, not globally;
- it is passenger-service oriented, not a freight-consignment tracker;
- Kafka stream is more involved than REST polling;
- JSON/Avro schema limitation and no detailed quality metrics;
- no SLA and no numeric technical throughput ceiling;
- historical snapshots are a separate product and archive depth is not established.

**Stage B disposition:** retain as a strong GB passenger-rail service disruption candidate. Compare it with the NationalRail Disruptions API and Network Rail TRUST Train Movements; likely only one or a carefully justified pair will be needed for a GB rail context. It does not satisfy Indian rail freight coverage.
