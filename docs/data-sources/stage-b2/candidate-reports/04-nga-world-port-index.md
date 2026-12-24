# Stage B2 candidate 04 — NGA World Port Index (WPI)

**B1 inventory row:** 8  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for reference purpose; current extract, fields and reuse terms still need checking.

## 1. What this is

The World Port Index is a global reference dataset describing ports and selected physical characteristics, facilities and services. It is not a live port congestion, closure or vessel-operations feed.

## 2. Evidence reviewed

- NGA's [World Port Index field explanation](https://msi.nga.mil/api/publications/download?key=16920959%2FSFH00000%2FWPI_Explanation_of_Data_Fields.pdf&type=view) describes the modernized WPI Viewer and its downloadable data. It lists identifiers including a WPI number and UN/LOCODE, port names, country/region information and physical/facility attributes.
- The field document explains that some values can be Yes, No or Unknown. Unknown means information is not available; it must not be changed to No.
- The older printed Pub. 150 edition is not the current database interface. NGA's modernized web application supersedes the previous printed edition for current viewing and downloading: [NGA WPI Viewer information](https://fgmod.nga.mil/apps/WPI-Viewer).

## 3. Project fit and coverage

**Primary role:** global port identity and port-characteristic reference layer.  
**Mode:** maritime, with some location matching value for multimodal analysis.  
**Geography:** global port coverage, with selection criteria and completeness limitations; not every small facility or inland logistics site should be assumed present.  
**Time behaviour:** reference data updated when NGA publishes revisions; not an event stream.

For SupplySentry2, WPI can help reconcile port names, identifiers, location points and known facilities. It can complement PortWatch, but WPI should not be counted as an operational disruption feed.

## 4. Access, cost and rights

The public WPI Viewer is available online and the explanatory document describes viewing and download capabilities. The exact download format, anonymous access route, update cadence and terms for bulk storage, redistribution and derivative use need a current check. The WPI editor application has a separate access request process; edit permissions are not needed for this project.

No account or paid access has been assumed.

## 5. Limitations and risks

- Attributes may be missing or marked Unknown.
- Port-level records may not distinguish individual terminals with the precision needed for a specific exposure calculation.
- Port names and IDs need crosswalks to PortWatch and UN/LOCODE; do not match by name alone.
- A port's listed facilities do not prove current operational status or capacity.
- The older 2019 printed publication should not be mistaken for the latest data extract.

## 6. B2 disposition

**Retain as a reference candidate**, but only ingest the fields required for the pilot's port identity and spatial matching. It can be used alongside UN/LOCODE if the two datasets provide complementary identifiers/attributes; avoid duplicating the same location catalogues without a defined join need.

## 7. Unresolved questions

1. Can the current WPI Viewer export be downloaded programmatically without editor access?
2. What is the current data edition/date and update process?
3. Are Chennai Port and Kamarajar represented distinctly, with reliable coordinates and identifiers?
4. What terms permit storing and displaying a local reference extract?

## Sources

- [NGA WPI field explanation](https://msi.nga.mil/api/publications/download?key=16920959%2FSFH00000%2FWPI_Explanation_of_Data_Fields.pdf&type=view)
- [NGA WPI Viewer](https://fgmod.nga.mil/apps/WPI-Viewer)
- [NGA World Port Index publication](https://msi.nga.mil/api/publications/download?key=16694622%2FSFH00000%2FPub150bk.pdf&lang=en)
- [B1 consolidated matrix, row 8](../../source-screening-stage-b1.md)
