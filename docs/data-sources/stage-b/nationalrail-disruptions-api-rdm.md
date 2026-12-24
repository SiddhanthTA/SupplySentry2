# Stage B source assessment — NationalRail Disruptions API (Rail Data Marketplace)

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_PARTIAL`; product and licence metadata verified, API schema/sample payload and authenticated endpoint test pending.  
**Source role:** Rail passenger service disruption information — station messages, bulletins, disruptions and incidents.

## 1. What the source provides

The Rail Delivery Group (RDG) publishes a NationalRail Disruptions API product through the Rail Data Marketplace (RDM). The current catalogue exposes versions 1.0 and 1.1; version 1.1 is described as adding an endpoint.

The publisher describes the product as providing:
- station messages;
- service bulletins;
- disruption information;
- incident information.

RDM explicitly warns that this is **not a journey planner**. One endpoint is documented as `/disruptions/incidents/{incidentNumber}` (the catalogue uses the placeholder `incidentNumber`); the sample/pre-filled incident number is invalid and returns 404 until a real incident number is supplied.

This is an operational disruption feed, not a source of named cargo, freight consignment, wagon or shipment status.

## 2. Official product and access

- RDM NationalRail Disruptions API v1.1: https://raildata.org.uk/dashboard/dataProduct/P-fcf959e5-e454-4bef-a97d-83c749194f63/overview
- RDM API consumption guide: https://raildata.org.uk/dashboard/helpAndInformation/guides/how-to-consume-an-api-data-product
- RDM licence terms guide: https://raildata.org.uk/dashboard/helpAndInformation/guides/licence-terms
- RDG Developer Portal (linked from RDM product metadata): https://raildata.org.uk/

To consume an RDM API product:
1. create/sign in to an RDM account;
2. choose the API product;
3. accept the licence terms and subscribe;
4. wait until the subscription is approved/active;
5. use the product documentation and API access tab to inspect parameters and try a request;
6. use the issued API credentials via the documented API proxy header.

The RDM guide says the API key is placed in a request header using the key/value given on the API Access tab. It also warns that requests sent through the portal's "Try it" function count towards usage.

## 3. Format and API schema

Verified:
- Source type: API.
- Access is mediated by the Rail Data Marketplace API proxy.
- RDM issues API credentials for the active subscription.
- The product's API documentation tab is referenced as "ASSIST" in the catalogue metadata.

Not verified from the publicly readable product page:
- exact HTTP methods and endpoint hostnames;
- response format and schema;
- pagination or result limits;
- precise fields, timestamp conventions and geometry representation;
- version-specific differences between 1.0 and 1.1.

Do not assume the response is JSON simply because the product is labelled an API. The exact schema should be copied from the product's authenticated documentation tab after an active subscription is available.

## 4. Geographic coverage

The v1.1 product licence metadata specifies **UK** territorial permissions. The API relates to National Rail services powered by National Rail.

The RDM catalogue product page does not provide a more detailed region/country list. Do not interpret "NationalRail" as global rail coverage.

## 5. Update frequency and historical depth

- The product is intended to provide disruption and incident information, but the product metadata does not publish a numeric update interval.
- No historical date range or archive depth is specified in the product metadata.
- The product page does not establish whether incidents remain queryable after they are resolved or for how long.

Treat it as a current/operational disruption API candidate until a payload or publisher confirms update and retention behaviour.

## 6. Pricing, quota and rate limits

The v1.1 RDM product metadata states:
- charging model: **Free**;
- prepaid: No;
- fair usage limit: **No** (as declared in the product licence metadata);
- access: registered RDM users with an active subscription;
- subscribers can access the data free for the duration of the subscription.

Important qualifications:
- "No fair usage limit" is the publisher's licence metadata, not a guarantee that the API proxy has no technical throttling or abuse protection.
- The RDM guide says API requests count towards usage, but no numeric requests-per-minute or daily/monthly cap is stated for this product.
- The catalogue states there is no service-level agreement for the v1.1 product.
- If the API returns a temporary throttling response, follow the publisher's technical policy; no numerical rate limit was verified in this research pass.

## 7. Licence, storage and redistribution

For v1.1, the RDM product metadata states:
- licence type: Open (restrictions may apply);
- attribution: National Rail and Rail Delivery Group;
- retention policy: may retain any data received;
- territorial permission: UK;
- notice period: one month;
- charging model: free.

The RDM platform is a marketplace, not necessarily the data owner or licensor. The specific Data Sharing Agreement and any special conditions for the exact subscribed version govern downstream use. "Open" does not automatically mean public-domain or unrestricted resale. Confirm the complete terms accepted during subscription, especially for:
- using data in a university project;
- displaying raw or derived incidents publicly;
- redistributing raw records to third parties;
- retaining data after subscription termination;
- commercial or future commercial use.

The RDM documentation explains that publishers can choose permitted recipients, purposes, territory, duration, retention policy, attribution and pricing for each data product. Use the v1.1 product's own terms, not generic RDM examples.

## 8. Quality and service assurance

The product catalogue currently shows:
- no publisher-scored data-quality score;
- no accuracy/completeness/uniqueness/validity metrics;
- no SLA for v1.1.

The platform catalogue's broader category page displays an uptime figure, but that category-level value is not a product-specific incident-data completeness guarantee. Do not use it as an SLA for this API.

## 9. Complementarity within SupplySentry2

Potential contribution:
- rail service disruption and incident context at UK stations/routes;
- textual station messages and bulletins that could provide a reason/context behind a disruption;
- potential corroboration of transport impact when combined with weather, disaster and road information.

Limitations:
- passenger/service-disruption context, not named freight or cargo status;
- no train-level freight identity, rake, wagon or consignment fields have been established;
- UK-only territorial rights make this a regional dataset;
- it overlaps with the broader Darwin real-time train-information product, so both should not be selected without evidence that they provide distinct necessary fields.

## 10. Practical testing status and next steps

**Completed:** checked RDM catalogue metadata for v1.1, purpose, version, licensing, charging model, fair-use metadata, territory, attribution, retention, subscription workflow and API-credential process.

**Not completed:** no RDM account was created, no product subscription was requested, no credential was issued, no API request was sent and no payload was parsed. RDM page content is rendered dynamically and its authenticated API documentation was not accessible in the public search view.

Next test, if the project later chooses to pursue it:
1. create an RDM account;
2. request/subscribe to NationalRail Disruptions API v1.1;
3. inspect the API Access and Documentation tabs after activation;
4. record actual methods, endpoints, fields, response format, authentication header and any technical request limits;
5. call one low-volume incident/station query with a valid parameter;
6. save a sanitized example response and verify timestamps, stable IDs, duplicate/update behaviour and resolved incident retention;
7. confirm the exact subscription licence terms before storing or displaying the records.

## 11. Provisional assessment

**Provisional fit: accessible-looking, free UK passenger-rail disruption candidate; incomplete technical documentation pending subscription.**

Strengths:
- directly provides disruption, incident, bulletin and station-message information;
- free under the v1.1 licence metadata;
- metadata says no fair-usage limit and permits retention of received data;
- registered users can subscribe through RDM;
- UK territorial rights are clearly stated.

Limitations:
- exact schema, format, endpoints and data fields are not publicly readable without the RDM product's documentation/access view;
- numeric technical throttling limits and update frequency are not published in the accessible product metadata;
- no SLA or quality score;
- UK-only and not freight-specific;
- API subscription approval and credentials are still required.

**Stage B disposition:** keep as a candidate for UK rail-service disruption context, not as a substitute for an Indian or global rail-freight data source. Test the schema only if the project has a reason to include UK passenger-rail signals.
