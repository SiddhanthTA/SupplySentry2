# Stage B source assessment — Indian Railways FOIS

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; no public developer API or unaffiliated access has been established.  
**Source role:** Rail freight operations — freight train, rake, wagon and consignment activity.

## 1. What FOIS is and what it can provide

FOIS means **Freight Operations Information System**. It is an Indian Railways / Centre for Railway Information Systems (CRIS) platform for managing railway freight operations. The official CRIS page describes two principal modules:
- Rake Management System (RMS), which captures operating information.
- Terminal Management System (TMS), which captures terminal and commercial information.

The official page states that FOIS is intended to monitor the fleet of wagons, freight trains and locomotives, including movement across stations and freight-loading points. It aims to provide freight customers with continuous cargo visibility and information on consignments while in transit.

The official description identifies the following information/capabilities:
- freight train, rake and wagon movement;
- consignment tracking and status in transit;
- wagon/rake supply and availability;
- indent/demand, allotment and rake allocation;
- loading and unloading activity;
- terminal handling and freight operations;
- commercial information such as freight charges, railway receipts and related freight processes;
- commodity and weight information for import-container movements through an established electronic data exchange;
- B2B information exchange with other logistics partners and integrations with other railway information systems.

The exact fields exposed to an external consumer are not established by the public overview. The list above describes capabilities and information handled by the system, not a promise that every field is downloadable by an external application.

## 2. Official access points and documentation

- CRIS FOIS overview: https://cris.org.in/loadpage?page=proFOIS
- FOIS web portal: https://fois.indianrail.gov.in/FOISWebPortal/index.jsp
- RailSAHAY portal: https://fois.indianrail.gov.in/RailSAHAY/
- Indian Railways freight information description: https://scor.indianrailways.gov.in/offerings/schemes-and-services/preview/857
- Railway Board FOIS access / private siding weighbridge reference: https://rb.indianrailways.gov.in/public/cms/public/pdf/Integration%20of%20weighbridge%20with%20FOIS-Read%20only%20access%20to%20Private%20sidings_1755847686184.pdf

The official CRIS page describes B2B integration with logistics partners, but the public material reviewed does **not** provide:
- a public REST/JSON API reference for external project developers;
- a public OpenAPI/Swagger specification;
- a documented public bulk-download endpoint;
- a public developer registration procedure or API-key workflow;
- published request limits or an external API pricing schedule.

The Railway Board document on private siding weighbridge integration says a siding owner/party may be given user-ID/password access to view weighment data in digital form, with read-only restrictions. This is evidence of controlled, role-specific access, not a public FOIS API entitlement.

## 3. Accessibility and authentication

**Public access status:** FOIS has official web portals and public explanatory information, but no open unauthenticated operational API was established in this review.

**Customer access:** official FOIS material describes IT access for freight customers, including online demand/indent functions and information concerning consignments. The precise registration eligibility and fields available to different customer classes need confirmation from the portal/operator.

**Partner access:** CRIS describes B2B integration with logistics partners. No public sign-up or self-service credential flow for third-party software developers was found.

**Authentication / protocol:** the public sources reviewed do not specify an external API protocol, credential format, OAuth/API-key scheme or endpoint. Do not assume the customer web portal's session endpoints are a supported integration API.

**Practical implication:** this source may be highly valuable for an Indian rail-freight use case, but its operational data may require a freight-customer relationship, formal approval, or a CRIS/Indian Railways integration arrangement.

## 4. Data formats

The reviewed public FOIS overview is descriptive HTML. It does not publish the payload format of a third-party data interface.

- Public portal pages: HTML.
- Customer reports/exports: actual download formats and availability were not established.
- External B2B integration: data schema and transport format not published in the public material reviewed.
- Public API response: unknown; no supported public endpoint identified.

Do not infer JSON or XML merely because other CRIS services use those formats.

## 5. Geographic coverage

FOIS is described as a comprehensive Indian Railways freight information platform across the Indian network. Its geographic scope is therefore **India**, not global.

The official pages discuss the Indian broad-gauge network and operations at stations, freight terminals and loading points. Exact coverage of private sidings, ports, industrial terminals and specific freight operators must be confirmed for the proposed access arrangement.

## 6. Timeliness and historical depth

The official CRIS description uses language such as:
- online real-time system;
- continuous cargo visibility;
- instant access to status information for consignments in transit;
- timely freight-operation information.

This supports the system's intended operational role. It does not establish the refresh interval or latency of any external interface.

Historical data depth, customer-visible history, API query windows and bulk historical downloads are not specified in the reviewed public overview.

Therefore:
- operational timeliness: described as real-time/continuous within FOIS;
- external feed update cadence: unknown;
- external history/archive depth: unknown.

## 7. Pricing and usage limits

No public developer API pricing, free tier, monthly request allowance, QPS limit or external data tariff was found in the reviewed public sources.

The existence of freight-customer functions does not prove an independent research project can consume the operational feed for free. Commercial freight services and B2B partnerships are different from public data API access.

**Current status:** access cost and usage limits are unknown; obtain written confirmation from CRIS/Indian Railways for the intended use before planning an integration.

## 8. Licensing, retention and redistribution

The CRIS website policy says material on its website may be reproduced free of charge only after obtaining permission, with accurate reproduction and prominent source acknowledgement. Third-party copyrighted material is excluded from that permission and requires authorisation from its rights holder.

This is the website's content-reproduction policy; it is not a complete licence for FOIS operational data.

No public licence for external FOIS data extraction, persistent storage, academic use, redistribution or public display was identified. These rights require explicit confirmation from CRIS/Indian Railways and any relevant data owner.

Do not scrape the customer portal or reuse data simply because a screen is visible after login.

## 9. Complementarity within SupplySentry2

If authorised access were available, FOIS could be unusually valuable for the rail-freight part of SupplySentry2:
- it can contribute actual rail-freight movement and consignment-status context;
- it could help connect an upstream road/port/warehouse disruption to a freight terminal or rake;
- its wagon/rake/consignment concepts could provide more direct freight relevance than a passenger-train status feed.

It would complement, rather than duplicate, sources such as:
- a road traffic incident feed (road-side delays before or after a rail terminal);
- weather and disaster feeds (possible environmental factors);
- port activity or shipping information (for multimodal cargo handoff);
- geographic reference datasets (locations of terminals, stations and industrial areas).

However, FOIS is a railway business/operations platform. It is not a general source of road or airport conditions, and no claim is made that it gives a user's full end-to-end multimodal shipment visibility.

## 10. Practical testing status and what would be needed

**Completed:** reviewed current official CRIS FOIS overview and Indian Railways material describing freight monitoring, customer access, B2B integrations and data-sharing context.

**Not completed:** no FOIS account was created, no credentials were requested, no operational portal was accessed, no endpoint was called and no sample payload was obtained.

Before attempting any technical probe, obtain a legitimate test account or written approval that specifies:
1. whether an external student/research application may access the data;
2. which freight fields may be queried (train/rake/wagon/consignment status, movement events, terminal times, etc.);
3. whether a supported API, file export or partner integration exists;
4. authentication, endpoint, schemas and rate limits;
5. permitted refresh frequency and historical query window;
6. cost and terms for storing/using data in a university project;
7. permission for derived display, retention and redistribution.

Do not reverse-engineer private browser endpoints or bypass portal access controls.

## 11. Provisional assessment

**Provisional fit: potentially excellent Indian rail-freight data, but currently access-gated / unproven for an independent project.**

Strengths:
- directly about freight, not merely passenger timetables;
- intended to track freight trains, rakes, wagons and consignments;
- India-wide railway freight platform;
- potentially supports cargo visibility and terminal operations.

Blockers:
- no public external API documentation found;
- no self-service developer credentials identified;
- no confirmed public free tier, rate limits or pricing;
- no external data schema, update cadence or history depth confirmed;
- rights to store and redistribute operational data are not established.

**Stage B disposition:** retain as a high-value India-specific rail-freight candidate, but do not rely on it in the project architecture unless authorised programmatic access can be secured. This is a key source to ask about formally, not a source to scrape.
