# Stage B2 candidate 18 — OurAirports data

**B1 inventory row:** 31  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; airport-field completeness and source provenance still require local validation.

## 1. What this is

OurAirports publishes community-maintained airport, runway, frequency, navigation-aid and administrative-region CSV datasets. It is a reference dataset, not an airport operations or flight-status feed.

## 2. Evidence reviewed

- The [OurAirports open-data page](https://ourairports.com/data/) offers downloadable CSV/HXL data. It says the main CSV datasets are updated nightly and identifies airports, runways, frequencies, navaids, countries and regions.
- OurAirports explicitly releases the data into the public domain and provides no guarantee of accuracy or fitness for use.
- Its [data dictionary](https://ourairports.com/help/data-dictionary.html) defines fields such as stable internal airport IDs, identifiers, location and runway attributes.
- The data download page reports recent file-modification dates; these are dataset file dates, not proof that every underlying airport record was surveyed or updated that day.

## 3. Project fit and coverage

**Primary role:** global airport and runway reference data.  
**Mode:** air.  
**Geography:** global community-maintained data; field completeness varies by airport.  
**Time behaviour:** nightly dataset refresh, with edits made by contributors.

OurAirports can provide an accessible airport reference layer for VOMM and other airports if the selected fields are present. It may complement AviationWeather by mapping station codes and airport coordinates. It does not provide NOTAMs, runway status, airport closure, actual flight schedule or cargo movement data.

## 4. Access, cost and rights

The downloadable data are public domain according to OurAirports' terms page. The files are available as CSV and are stored in a public GitHub repository. The provider expressly disclaims accuracy/fitness guarantees, so the project's own validation remains necessary.

## 5. Limitations and risks

- Community data may be incomplete or stale.
- Airport identifiers may differ across source systems; retain both source identifiers and canonical codes.
- Runway length/surface and airport status fields should not be treated as current operating authorization.
- Public-domain status does not validate correctness.
- Do not use airport coordinates as proof that weather or flight events affect all airport operations.

## 6. B2 disposition

**Retain as a low-friction airport reference candidate.** It appears suitable for a small local data snapshot and simple joins. For operationally critical identifiers, cross-check against an official source such as ICAO if the required entitlement is available.

## 7. Unresolved questions

1. Are Chennai VOMM and any future pilot airports correctly represented with IATA/ICAO codes and coordinates?
2. Are runway and airport attributes sufficiently complete for intended analysis?
3. Which source fields need a second-source verification?
4. How will download date and source provenance be pinned?

## Sources

- [OurAirports open data](https://ourairports.com/data/)
- [OurAirports data dictionary](https://ourairports.com/help/data-dictionary.html)
- [OurAirports data repository](https://github.com/davidmegginson/ourairports-data)
- [B1 consolidated matrix, row 31](../../source-screening-stage-b1.md)
