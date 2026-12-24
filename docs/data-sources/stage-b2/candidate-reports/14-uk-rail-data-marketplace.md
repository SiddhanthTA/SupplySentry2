# Stage B2 candidate 14 — UK Rail Data Marketplace

**B1 inventory row:** 25  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for marketplace workflow; project-scope relevance and specific product access unresolved.

## 1. What this is

The UK Rail Data Marketplace is a catalogue and access platform through which rail data publishers make data products available. It is not one single rail disruption feed. Each product has its own publisher, coverage, schema, licence and access method.

## 2. Evidence reviewed

- The marketplace documentation describes creating API data sources from REST endpoints, OpenAPI specifications or Snowflake and supports common authentication mechanisms: [create an API data source](https://raildata.org.uk/helpAndInformation/guides/how-to-create-an-api-data-source).
- Its [API data product consumption guide](https://raildata.org.uk/helpAndInformation/guides/how-to-consume-an-api-data-product) states that users subscribe to products, obtain API credentials and make requests through the product's API access tab. Requests sent through the interactive tester count against usage, so licence limits/charges need checking first.

## 3. Project fit and coverage

**Primary role:** marketplace/discovery and access path for specific Great Britain rail products.  
**Mode:** rail.  
**Geography:** Great Britain, dependent on the individual product.  
**Time behaviour:** product-specific.

The controlling SupplySentry2 brief requires maritime, road and air; it does not make rail mandatory. UK passenger-oriented products would also be poorly aligned with an India-first pilot. Rail may be considered only if the project scope is explicitly expanded or if a clearly justified international rail scenario is later added.

## 4. Access, cost and rights

The marketplace uses subscriptions and product-specific API credentials. Product licence details may specify usage charges or limits. This candidate therefore cannot be called free merely because the marketplace is publicly browsable. No subscription or paid request should be initiated.

## 5. Limitations and risks

- A marketplace is not a data provider in itself; each product must be assessed independently.
- Geography is limited to Great Britain.
- Many products may be passenger-oriented rather than freight-supply-chain oriented.
- Licence limits and charges are product-specific.
- Rail is not a mandatory mode in the current project brief.

## 6. B2 disposition

**Defer from the current mandatory source shortlist; retain as an optional rail research path.** If the project's scope changes to include rail, choose a named freight-relevant product and assess its coverage, access, usage rights and operational semantics from scratch. Do not build a generic Rail Data Marketplace connector.

## 7. Unresolved questions

1. Is rail explicitly added to the approved project scope? It is not part of the current mandatory scope.
2. Which specific RDM product supports freight rather than passenger operations?
3. What area, time granularity, data retention and API limits apply to that product?
4. Is there an affordable, permitted academic entitlement?

## Sources

- [Rail Data Marketplace](https://raildata.org.uk/)
- [Create an API data source](https://raildata.org.uk/helpAndInformation/guides/how-to-create-an-api-data-source)
- [Consume an API data product](https://raildata.org.uk/helpAndInformation/guides/how-to-consume-an-api-data-product)
- [B1 consolidated matrix, row 25](../../source-screening-stage-b1.md)
