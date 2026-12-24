# Stage B2 candidate 46 — Indian Railways Freight Operations Information System (FOIS)

**B1 inventory row:** 78  
**B1 disposition:** CONDITIONAL / HIGH RELEVANCE  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for system capability; public API access, account entitlement and usage rights not established.

## 1. What this is

FOIS is Indian Railways' Freight Operations Information System. It supports freight booking and operational management, including wagons, rakes, freight trains, loading/unloading, train movement and consignment status.

## 2. Evidence reviewed

- The [Centre for Railway Information Systems (CRIS) project page](https://cris.org.in/loadpage?page=proFOIS) describes FOIS as a system for automating freight operations and booking, wagon/rake supply, loading, billing and monitoring freight train/wagon movement.
- An official South Coast Railway [Freight Information page](https://scor.indianrailways.gov.in/offerings/schemes-and-services/preview/857) says FOIS enables real-time tracking of freight trains, wagons, rakes and consignments and links to the FOIS portal and Rail Sahay.
- The CRIS description mentions B2B integration with logistics partners, but does not document a public self-service API for student/research use.

## 3. Project fit and coverage

**Primary role:** operational rail freight movement and consignment status.  
**Mode:** rail.  
**Geography:** Indian Railways network.  
**Time behaviour:** operational/near-real-time data in the internal freight operations system, subject to the exact customer service/product.

If rail were in the approved scope, FOIS could be highly relevant because it deals with freight rather than passenger trains. However, the controlling SupplySentry2 brief requires maritime, road and air; it does not currently require rail. FOIS therefore cannot be treated as a missing mandatory source for this phase.

## 4. Access, cost and rights

The FOIS portal is publicly discoverable, but a public API, anonymous query route, research account, documentation, rate limits and data-export rights have not been established. The mention of B2B integration does not prove an open API or grant access to wagon/consignment information. Such operational data may be restricted to authorised railway customers and partners.

No account, access request or credential has been created.

## 5. Limitations and risks

- High potential value does not equal practical public access.
- Freight consignment and wagon data may be commercially or operationally sensitive.
- No public API contract was verified.
- Rail is outside current mandatory scope.
- Rail network, terminals and intermodal transfer relationships would require their own pilot boundary and source evaluation.

## 6. B2 disposition

**Defer from the current Stage C shortlist while preserving it as the strongest optional future rail candidate.** If the user formally adds rail to project scope, revisit FOIS first and seek an official access route. Do not attempt to bypass account controls or infer private endpoints.

## 7. Unresolved questions

1. Is rail explicitly added to the project's approved transport scope?
2. What freight/customer roles can access FOIS tracking data?
3. Does CRIS offer an approved partner/research API or data-sharing route?
4. What fields, retention rights and commercial confidentiality rules apply?

## Sources

- [CRIS FOIS project description](https://cris.org.in/loadpage?page=proFOIS)
- [South Coast Railway Freight Information page](https://scor.indianrailways.gov.in/offerings/schemes-and-services/preview/857)
- [FOIS portal](https://fois.indianrail.gov.in/FOISWebPortal/index.jsp)
- [Rail Sahay portal](https://fois.indianrail.gov.in/RailSAHAY/)
- [B1 consolidated matrix, row 78](../../source-screening-stage-b1.md)
