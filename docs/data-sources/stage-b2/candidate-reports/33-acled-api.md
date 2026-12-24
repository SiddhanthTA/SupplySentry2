# Stage B2 candidate 33 — ACLED API

**B1 inventory row:** 50  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for data and access model; account registration, scope entitlement and permitted product use not tested.

## 1. What this is

ACLED (Armed Conflict Location & Event Data) records reported political violence, demonstrations and selected strategic developments. It is an event dataset compiled by researchers from local, national and international sources, not an official transport operations feed.

## 2. Evidence reviewed

- ACLED's [API getting-started guide](https://acleddata.com/api-documentation/getting-started) requires a myACLED account. API calls use authentication, including OAuth token-based access for programmatic requests.
- The [ACLED codebook](https://acleddata.com/methodology/acled-codebook) says data are coded in real time and published weekly after internal review. Access is through the export tool, curated files or API.
- ACLED's [methodology and quality explanation](https://acleddata.com/methodology/how-does-acled-code-and-review-data-ensure-quality) describes trained regional researchers, consistent event coding, event IDs and precision scores for location/time.
- The current [Terms of Use](https://acleddata.com/terms-use) and [attribution policy](https://acleddata.com/sites/default/files/wp-content-archive/uploads/dlm_uploads/2023/11/ACLED-Terms-of-Use-Attribution-Policy_Oct2023.pdf) impose important restrictions. The policy requires prominent attribution and access-date/methodology disclosure. A published terms version prohibits exposing raw data to other users and use to build a competing or functional-substitute platform. Confirm current wording with ACLED before designing a product around the data.

## 3. Project fit and coverage

**Primary role:** georeferenced political-violence/disorder context.  
**Mode:** cross-mode context for risk to ports, road corridors and airports.  
**Geography:** worldwide collection after geographic expansion, but coverage and source density vary by country and time.  
**Time behaviour:** event coding with weekly publication; the dataset is living and may be revised.

It could add a conflict-risk layer where disruptions are plausibly related to unrest or violence. It is not a universal strike, road-closure or port-closure monitor. An event's location/time precision must be retained; no exposure should be inferred from a country-level or low-precision record.

## 4. Access, cost and rights

A myACLED account and API authentication are required. The existence of a free account/API route does not establish unrestricted use in a hosted dashboard or public platform. Current terms, attribution, raw-data access, redistribution, storage and derivative-work rules are material project constraints. Academic analysis may be allowed under the terms, but a functional supply-chain risk platform must be reviewed carefully because of the stated substitute/redistribution restrictions.

## 5. Limitations and risks

- Source reporting varies by geography, language and event type.
- Weekly publication does not mean every event is known immediately.
- Location/time precision scores and source notes are essential.
- Political-violence data can be sensitive; avoid stigmatizing or overgeneralizing locations and groups.
- A conflict event is not proof that transport infrastructure is closed or a shipment is affected.
- Terms may limit public raw-data exposure and platform-like use.

## 6. B2 disposition

**Defer from the default Stage C operational shortlist; retain as a conditional research/context candidate.** Only reconsider if conflict exposure is an explicit requirement and ACLED confirms the proposed academic use, storage, derived analysis and dashboard display are permitted. Do not build around an assumption that free API access permits a public product.

## 7. Unresolved questions

1. Do current access terms permit the intended SupplySentry2 research prototype and its public demo/paper?
2. Can results be retained as derived risk features without exposing raw ACLED records?
3. What geographic precision and weekly update coverage exist for the intended regions?
4. Does this add value beyond GDACS and official country-specific sources?

## Sources

- [ACLED API getting started](https://acleddata.com/api-documentation/getting-started)
- [ACLED codebook](https://acleddata.com/methodology/acled-codebook)
- [ACLED data quality methodology](https://acleddata.com/methodology/how-does-acled-code-and-review-data-ensure-quality)
- [ACLED Terms of Use](https://acleddata.com/terms-use)
- [ACLED Attribution Policy](https://acleddata.com/sites/default/files/wp-content-archive/uploads/dlm_uploads/2023/11/ACLED-Terms-of-Use-Attribution-Policy_Oct2023.pdf)
- [B1 consolidated matrix, row 50](../../source-screening-stage-b1.md)
