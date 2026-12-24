# Stage B2 candidate 22 — Copernicus Marine Service

**B1 inventory row:** 36  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; exact product selection and data processing effort need assessment.

## 1. What this is

Copernicus Marine is a catalogue of global and regional ocean datasets, including numerical model products, satellite products and in-situ observations. It is a family of products rather than one single API.

## 2. Evidence reviewed

- Copernicus Marine says account registration and data access are free: [official registration guidance](https://help.marine.copernicus.eu/en/articles/4220332-how-to-register-for-copernicus-marine-service).
- The official [data-access guide](https://help.marine.copernicus.eu/en/articles/16733110-how-to-access-and-download-copernicus-marine-data) describes three access modes: subset, original files and map services. Products are commonly delivered as NetCDF or Zarr, although individual service availability varies by product.
- The [Copernicus Marine Toolbox](https://help.marine.copernicus.eu/en/articles/7949409-copernicus-marine-toolbox-introduction) is the supported CLI/Python route for metadata discovery, subsetting and retrieving original files. It supports model, satellite and in-situ products.

## 3. Project fit and coverage

**Primary role:** ocean-state observations and model forecasts, depending on product.  
**Mode:** maritime.  
**Geography:** global and regional products; spatial and temporal coverage depends on the selected dataset.  
**Time behaviour:** product-specific; some products are near-real-time, others delayed, reanalysis or historical.

Potentially useful variables include waves, currents, sea-surface temperature and other ocean conditions. The service may add scientific depth compared with a simpler forecast API, but the catalogue is large and the project should select one product for a specific reason.

## 4. Access, cost and rights

Registration and data access are documented as free. The data access platform is programmatic through the supported Toolbox and product-specific services. Dataset licences, attribution, redistribution and any upstream third-party restrictions must be checked on each selected product. Free access does not make every product semantically suitable or every output redistributable without conditions.

## 5. Limitations and risks

- NetCDF/Zarr and multidimensional products add processing and storage complexity.
- Each product has different grid resolution, variables, update delay and valid time.
- Some products are model forecasts or reanalysis, not direct local observations.
- Product availability and access method differ; not every product supports all access modes.
- Adding Copernicus without a specific requirement could duplicate Open-Meteo/IMD/INCOIS fields.

## 6. B2 disposition

**Retain as a conditional scientific-data alternative or deeper marine-data option.** It is technically accessible without a subscription, but should only be selected if a named product adds a material variable, quality level or provenance advantage over simpler candidates.

## 7. Unresolved questions

1. Which specific ocean/wave product is relevant to Chennai and at what resolution?
2. Is the product forecast, near-real-time observation, delayed observation or reanalysis?
3. What are the actual update delay, archive depth and file sizes?
4. Do product licence and attribution conditions fit the intended dashboard and paper?

## Sources

- [Copernicus Marine registration](https://help.marine.copernicus.eu/en/articles/4220332-how-to-register-for-copernicus-marine-service)
- [Copernicus Marine data access](https://help.marine.copernicus.eu/en/articles/16733110-how-to-access-and-download-copernicus-marine-data)
- [Copernicus Marine Toolbox](https://help.marine.copernicus.eu/en/articles/7949409-copernicus-marine-toolbox-introduction)
- [B1 consolidated matrix, row 36](../../source-screening-stage-b1.md)
