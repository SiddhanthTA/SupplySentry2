"""D4 source catalogue and idempotent source-registry seeding.

This is a metadata catalogue only. It never contacts a provider or downloads
source data. Dynamic review states are initialized on insert and deliberately
preserved on later seed runs.
"""

from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    IntegrationApprovalStatus,
    PortfolioDisposition,
    SourceAccessState,
    SourceCategory,
    SourceTechnicalState,
    SourceType,
)
from app.models.sources import SourceRegistry


@dataclass(frozen=True, slots=True)
class SourceCatalogueEntry:
    code: str
    publisher: str
    name: str
    official_url: str
    source_category: SourceCategory
    source_type: SourceType
    portfolio_disposition: PortfolioDisposition
    access_state: SourceAccessState
    technical_state: SourceTechnicalState
    permitted_scope: str
    restrictions: str
    source_metadata: dict[str, Any]
    licence_name: str | None = None
    licence_url: str | None = None
    terms_url: str | None = None
    attribution_text: str | None = None


@dataclass(frozen=True, slots=True)
class SourceSeedSummary:
    inserted: int
    updated: int
    unchanged: int
    source_codes: tuple[str, ...]


PILOT_CONTEXT = {
    "primary": "Chennai–Ennore–Kamarajar, Tamil Nadu, India",
    "fallback": "Mumbai–JNPA / Navi Mumbai, India",
}
EVIDENCE_CUTOFF = "2026-12-27"


def _metadata(
    *,
    role: str,
    modes: list[str],
    evidence: str,
    limitations: list[str],
    approval_gates: list[str],
    identifiers: dict[str, str] | None = None,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "catalogue_version": "phase-1-d4-v1",
        "research_stage": "D4",
        "evidence_cutoff": EVIDENCE_CUTOFF,
        "role": role,
        "transport_modes": modes,
        "pilot_context": PILOT_CONTEXT,
        "stage_c_evidence": evidence,
        "known_limitations": limitations,
        "approval_gates": approval_gates,
    }
    if identifiers:
        result["pilot_identifiers"] = identifiers
    return result


SOURCE_CATALOGUE: tuple[SourceCatalogueEntry, ...] = (
    SourceCatalogueEntry(
        code="IMF_PORTWATCH",
        publisher="International Monetary Fund",
        name="IMF PortWatch",
        official_url="https://portwatch-imf-dataviz.hub.arcgis.com/",
        source_category=SourceCategory.PORT_ACTIVITY,
        source_type=SourceType.API,
        portfolio_disposition=PortfolioDisposition.CONDITIONAL,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Weekly-updated daily AIS-derived port activity and estimated trade "
            "context as an aggregate historical/operational benchmark, only after "
            "the systematic-use rights gate is resolved."
        ),
        restrictions=(
            "Not individual vessel or shipment telemetry. Stage C screened 2,909 "
            "daily rows per pilot port; the latest sampled date was about seven "
            "days old at retrieval. Do not schedule recurring retrieval or persist "
            "derived public displays until written IMF clarification covers this "
            "dataset and intended use."
        ),
        terms_url="https://www.imf.org/en/About/copyright-and-terms",
        source_metadata=_metadata(
            role="Aggregate daily port activity and estimated trade context",
            modes=["MARITIME"],
            evidence=(
                "Stage C bounded screen: 9/9 HTTP 200 JSON requests; 2,909 rows "
                "per port; 200/200 sampled metric values numeric and non-negative. "
                "Conditional technical pass only."
            ),
            limitations=[
                "Weekly update cadence and approximately seven-day sample lag.",
                "AIS-derived estimates are not individual vessel or shipment status.",
                "Chennai LOCODE was null; Kamarajar IN ENR is an area cross-reference.",
                "Full history continuity was not exhaustively enumerated.",
            ],
            approval_gates=[
                "Written permission for systematic/bulk retrieval.",
                "Written permission for persistence, derivatives and display.",
            ],
            identifiers={
                "chennai_portwatch_id": "port235",
                "kamarajar_portwatch_id": "port534",
            },
        ),
    ),
    SourceCatalogueEntry(
        code="OPEN_METEO_MARINE",
        publisher="Open-Meteo",
        name="Open-Meteo Marine API",
        official_url="https://open-meteo.com/en/docs/marine-weather-api",
        source_category=SourceCategory.MARINE_WEATHER,
        source_type=SourceType.API,
        portfolio_disposition=PortfolioDisposition.SELECTED,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Hourly wave, swell and current forecast context for the non-commercial "
            "academic/educational prototype, within current API terms and request "
            "limits, with CC BY 4.0 attribution."
        ),
        restrictions=(
            "Forecast only: not an observation, port closure, vessel delay or "
            "navigation-safety guarantee. Free API use is non-commercial. The "
            "cross-run forecast-value refresh comparison remains pending; commercial "
            "deployment needs an appropriate commercial arrangement."
        ),
        licence_name="Creative Commons Attribution 4.0 International (CC BY 4.0)",
        licence_url="https://creativecommons.org/licenses/by/4.0/",
        terms_url="https://open-meteo.com/en/terms",
        attribution_text=(
            "Attribute Open-Meteo, link the CC BY 4.0 licence and indicate "
            "modifications where applicable."
        ),
        source_metadata=_metadata(
            role="Hourly marine environmental forecast context",
            modes=["MARITIME"],
            evidence=(
                "Two bounded v1.1.0 batches completed. Each batch had four HTTP 200 "
                "responses; 72 ordered/unique timestamps and eight complete hourly "
                "variables per location; immediate repeats matched across common "
                "timestamps."
            ),
            limitations=[
                "Forecast grid offsets were approximately 8.876 km for Chennai and "
                "4.590 km for Kamarajar.",
                "Model-run time was not exposed by the tested response.",
                "Cross-run values for overlapping valid timestamps were not compared.",
            ],
            approval_gates=[
                "Confirm the intended academic/demo use fits current non-commercial terms.",
                "Retain attribution, licence link and modification indication.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="IMD_MARINE_PRODUCTS",
        publisher="India Meteorological Department",
        name="IMD Marine Products API",
        official_url="https://api.imd.gov.in/public/api_reference.html",
        source_category=SourceCategory.MARITIME_ENVIRONMENT,
        source_type=SourceType.API,
        portfolio_disposition=PortfolioDisposition.CONDITIONAL,
        access_state=SourceAccessState.PROVIDER_APPROVAL_REQUIRED,
        technical_state=SourceTechnicalState.BLOCKED,
        permitted_scope=(
            "Potential official Indian port warning, sea-area bulletin and coastal "
            "bulletin context, only after explicit provider authorization for the "
            "current v1 endpoints and intended test/use."
        ),
        restrictions=(
            "No live v1 endpoint request was made. Offline tests and plan mode "
            "verified the authorization safeguard only. Do not probe anonymously, "
            "create an account, submit an IP address or make live requests until "
            "the provider confirms the exact endpoints, test volume and permitted use."
        ),
        terms_url="https://api.imd.gov.in/public/api_reference.html",
        source_metadata=_metadata(
            role="Official Indian marine warning and bulletin layer",
            modes=["MARITIME"],
            evidence=(
                "26/26 offline tests passed; plan mode made zero requests; user-run "
                "probe correctly stopped at the provider-authorization gate with "
                "zero live requests."
            ),
            limitations=[
                "Live v1 access, Chennai/Kamarajar coverage, response schema and freshness "
                "remain untested.",
                "Legacy IP-whitelist guidance must not be generalized to current v1 routes.",
            ],
            approval_gates=[
                "Explicit provider confirmation for current v1 endpoints.",
                "Clarification of permitted bounded testing, temporary analysis, storage "
                "and display.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="OSM_GEOFABRIK_SOUTHERN_ZONE",
        publisher="OpenStreetMap contributors, distributed by Geofabrik",
        name="OpenStreetMap Southern Zone extract via Geofabrik",
        official_url="https://download.geofabrik.de/asia/india/south-zone.html",
        source_category=SourceCategory.ROAD_NETWORK,
        source_type=SourceType.STATIC_DOWNLOAD,
        portfolio_disposition=PortfolioDisposition.SELECTED,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Static road-network geometry, road classes and mapped attributes as "
            "a reference layer, subject to ODbL attribution and project-specific "
            "share-alike review."
        ),
        restrictions=(
            "Not live traffic, road closure or proof of legal truck access. HGV/access "
            "tags were extremely sparse; a missing tag means unknown, not unrestricted. "
            "Road proximity does not establish a port gate connection. Review ODbL "
            "obligations before distributing an adapted database."
        ),
        licence_name="Open Database License (ODbL) 1.0",
        licence_url="https://www.openstreetmap.org/copyright",
        terms_url="https://download.geofabrik.de/",
        attribution_text="© OpenStreetMap contributors",
        source_metadata=_metadata(
            role="Static mapped road-network reference",
            modes=["ROAD"],
            evidence=(
                "Southern Zone PBF integrity matched the provider MD5; 288,514 pilot "
                "highway ways were parsed and all 2,388,052 way-node references resolved."
            ),
            limitations=[
                "Only two ways in the tested extract carried an HGV tag.",
                "No authoritative terminal gate, berth or approach geometry was established.",
                "Static network data is not a traffic or closure feed.",
            ],
            approval_gates=[
                "Assess ODbL attribution and share-alike treatment for the actual product "
                "database before distribution.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="RECLAIM_CITY_BUS_SPEED",
        publisher="Reclaim.city",
        name="Reclaim.city Traffic API (MTC bus-speed context)",
        official_url="https://api.reclaim.city/docs/",
        source_category=SourceCategory.TRAFFIC_CONTEXT,
        source_type=SourceType.API,
        portfolio_disposition=PortfolioDisposition.SELECTED,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Optional Chennai MTC bus-speed context on mapped stop-to-stop bus roads, "
            "clearly labelled as bus observations and never used as freight-truck "
            "speed or HGV legality evidence."
        ),
        restrictions=(
            "Chennai sample reached the 250-feature cap; Kamarajar coverage was weak "
            "(13 features near the outer query radius). Bus speed is not truck speed. "
            "Do not reuse police-alert content under the bus-speed data licence; "
            "police-alert rights remain separately gated."
        ),
        licence_name="Creative Commons Attribution 4.0 International (CC BY 4.0)",
        licence_url="https://creativecommons.org/licenses/by/4.0/",
        terms_url="https://api.reclaim.city/docs/",
        attribution_text=(
            "Attribute Reclaim.city bus-speed measurements under CC BY 4.0; verify "
            "the provider's current prescribed credit text before display."
        ),
        source_metadata=_metadata(
            role="Optional MTC bus-speed context, not a freight feed",
            modes=["ROAD"],
            evidence=(
                "Eight live requests returned HTTP 200; 263 distinct bus-speed road "
                "IDs were parsed (250 Chennai, 13 Kamarajar). Corrected offline suite "
                "passed 36/36."
            ),
            limitations=[
                "The Chennai response reached the 250-feature cap.",
                "Kamarajar had only 13 features, near the outer 5 km query radius.",
                "MTC bus movements do not represent truck speeds, freight routes or HGV rules.",
            ],
            approval_gates=[
                "Keep police-alert rights separate from bus-speed measurement rights.",
                "Recheck current provider terms and attribution at integration time.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="AVIATIONWEATHER_GOV",
        publisher="NOAA Aviation Weather Center",
        name="AviationWeather.gov Data API",
        official_url="https://aviationweather.gov/data/api/",
        source_category=SourceCategory.AIR_WEATHER,
        source_type=SourceType.API,
        portfolio_disposition=PortfolioDisposition.CONDITIONAL,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "METAR observations and TAF forecasts as aviation weather context only, "
            "after source-origin and intended persistence/derivative/display rights "
            "are documented."
        ),
        restrictions=(
            "Weather is not evidence of flight delay, cancellation, diversion, airport "
            "closure or cargo handling failure. Stage C bounded tests covered six "
            "airports; data-origin and intended reuse rights remain open before recurring "
            "storage or public display."
        ),
        terms_url="https://www.weather.gov/disclaimer",
        source_metadata=_metadata(
            role="Aviation weather observations and forecasts",
            modes=["AIR"],
            evidence=(
                "12/12 bounded METAR/TAF requests parsed across six target/fallback "
                "airports; selected observation, issue and validity fields were inspected."
            ),
            limitations=[
                "Weather context does not establish flight or cargo operations.",
                "No full operational coverage or forecast-accuracy evaluation was performed.",
                "Mixed international report origins need use-rights review.",
            ],
            approval_gates=[
                "Document source-origin treatment and permitted persistent storage, "
                "derivatives and display.",
                "Use a responsible User-Agent and respect the published request ceiling.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="GDACS",
        publisher="Global Disaster Alert and Coordination System",
        name="GDACS multi-hazard alert API",
        official_url="https://www.gdacs.org/",
        source_category=SourceCategory.HAZARD_ALERT,
        source_type=SourceType.API,
        portfolio_disposition=PortfolioDisposition.CONDITIONAL,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Candidate multi-hazard event discovery for analyst review and subsequent "
            "corroboration with national/local authorities, preserving GDACS uncertainty "
            "and attribution statements."
        ),
        restrictions=(
            "Both tested pages reached the 100-record cap, so query completeness is "
            "unknown. The bounded sample had no events in the pilot proximity. A GDACS "
            "event point is not an impact footprint or confirmed local impact. Timestamp "
            "timezone interpretation and rights for persistence, derivatives and display "
            "remain open."
        ),
        terms_url="https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf",
        attribution_text=(
            "GDACS requests attribution in its API quick-start; confirm the exact "
            "current credit wording before display."
        ),
        source_metadata=_metadata(
            role="Multi-hazard discovery and candidate alert layer",
            modes=["MARITIME", "ROAD", "AIR"],
            evidence=(
                "Two bounded pages returned 200 records; all 200 IDs were unique, "
                "required properties were present, geometries valid and pagination "
                "overlap zero. Both pages reached the 100-record cap."
            ),
            limitations=[
                "No sampled event was within the pilot box or 250 km of either port.",
                "The nearest sampled event was about 1,692 km from Kamarajar.",
                "The sampled point geometry is not an authoritative impact boundary.",
                (
                    "All tested timestamps were timezone-naive; "
                    "timezone convention remains unresolved."
                ),
            ],
            approval_gates=[
                "Preserve model uncertainty/disclaimer and required attribution.",
                "Clarify persistent storage, derivative, display and redistribution rights.",
                "Corroborate candidate events with national/local authorities.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="IPA_VESSEL_POSITION_REPORTS",
        publisher="Indian Ports Association",
        name="IPA dated vessel-position reports (berth/anchorage aggregates)",
        official_url="https://ipa.org.in/reports-statistics",
        source_category=SourceCategory.PORT_ACTIVITY,
        source_type=SourceType.REPORT,
        portfolio_disposition=PortfolioDisposition.CONDITIONAL,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Dated port berth/anchorage aggregate snapshots and operational remarks, "
            "only after recurring retrieval, retention and display permissions are clarified."
        ),
        restrictions=(
            "Aggregate counts and remarks only; not vessel names, identities, positions "
            "or tracks. Five reports reconciled Chennai and Kamarajar separately. "
            "Recurring automated retrieval, retention, display/republication and "
            "third-party content remain permission gates."
        ),
        terms_url="https://ipa.org.in/copyright-policy",
        attribution_text=(
            "Prominently acknowledge the Indian Ports Association; exclude third-party "
            "copyrighted material and confirm recurring-use permissions."
        ),
        source_metadata=_metadata(
            role="Dated port berth/anchorage aggregate snapshot",
            modes=["MARITIME"],
            evidence=(
                "Five selected daily PDFs passed signature/date/header/13-row parsing; "
                "Chennai and Kamarajar were separately reconciled in all five reports; "
                "berth and anchorage sums matched published totals."
            ),
            limitations=[
                "Publication is not guaranteed daily; two dates were missing in the sample.",
                "Counts are berth/anchorage aggregates, not vessel-level tracking.",
                "Both the report as-on date and listing/publication date must be retained.",
            ],
            approval_gates=[
                "Clarify recurring automated retrieval and retention.",
                (
                    "Clarify derived summaries, dashboard display, republication "
                    "and third-party content."
                ),
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="MINISTRY_PORTS_MONTHLY_CARGO",
        publisher="Ministry of Ports, Shipping and Waterways, Government of India",
        name="Ministry of Ports monthly cargo reports",
        official_url="https://shipmin.gov.in/en/monthly-cargo-traffic",
        source_category=SourceCategory.PORT_ACTIVITY,
        source_type=SourceType.REPORT,
        portfolio_disposition=PortfolioDisposition.SELECTED,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Periodic port-level monthly cargo baseline from validated first-party "
            "source tables, with prominent acknowledgement and exclusion of third-party "
            "copyrighted material."
        ),
        restrictions=(
            "Monthly aggregate benchmark, not real-time activity or shipment tracking. "
            "Do not infer a Chennai/Kamarajar port-by-material cross-tab from all-port "
            "commodity totals. Reconcile the 13-label alternate-layout parser diagnostic "
            "before using that extraction path."
        ),
        terms_url="https://shipmin.gov.in/en/footer/copyrightpolicy",
        attribution_text=(
            "Prominently acknowledge the Ministry of Ports, Shipping and Waterways; "
            "reproduce accurately and exclude third-party copyrighted material."
        ),
        source_metadata=_metadata(
            role="Monthly port-level cargo baseline",
            modes=["MARITIME"],
            evidence=(
                "User-run November 2026 test passed its configured quality gate; "
                "three resources were retrieved, two 10-page PDFs parsed, 42 port-detail "
                "rows and 21 all-port commodity rows were extracted."
            ),
            limitations=[
                "Monthly aggregate values are not real-time port activity or manifests.",
                "Commodity table totals cover all major ports, not a Chennai/Kamarajar "
                "port-by-material cross-tab.",
                (
                    "A 13-label duplicate diagnostic remains unresolved for "
                    "alternate-layout extraction."
                ),
            ],
            approval_gates=[
                "Reconcile the alternate-layout 13-label diagnostic before relying on that path.",
                "Document the intended recurring workflow and exclude third-party material.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="OURAIRPORTS",
        publisher="OurAirports",
        name="OurAirports airport and landing-surface datasets",
        official_url="https://ourairports.com/data/",
        source_category=SourceCategory.AIRPORT_REFERENCE,
        source_type=SourceType.STATIC_DOWNLOAD,
        portfolio_disposition=PortfolioDisposition.SELECTED,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Manual, user-initiated retrieval of the four published public-domain CSV "
            "files (airports.csv, runways.csv, countries.csv and regions.csv). Preserve "
            "the complete downloaded files as local raw snapshots for reproducibility; "
            "create source records only for the six researched airports (Chennai, Mumbai, "
            "INS Dega, Bhogapuram, Kolkata and Cochin), their linked landing-surface rows, "
            "India country metadata and related administrative regions. No scheduled or "
            "unattended polling is approved. This is static reference data only, not "
            "airport operations, live runway availability, flight status, cargo throughput "
            "or navigation/safety information."
        ),
        restrictions=(
            "Not airport operations, runway availability, flight status or cargo throughput. "
            "Publisher provides no accuracy/fitness guarantee; retain the source snapshot "
            "and validate safety-critical details independently."
        ),
        licence_name="Public domain (publisher statement)",
        terms_url="https://ourairports.com/data/",
        source_metadata=_metadata(
            role="Static airport and landing-surface reference",
            modes=["AIR"],
            evidence=(
                "Four CSV resources were hash-verified and parsed; six target/fallback "
                "airports were reconciled, including distinct VOVZ and VOVI records."
            ),
            limitations=[
                "Community-maintained reference data with no accuracy/fitness warranty.",
                "Not an airport operations or flight/cargo status feed.",
                "INS Dega (VOVZ) and Bhogapuram (VOVI) must remain separate facilities.",
            ],
            approval_gates=[
                "Verify operationally important details against relevant airport authority data.",
            ],
        ),
    ),
    SourceCatalogueEntry(
        code="USGS_MCS_2026",
        publisher="U.S. Geological Survey",
        name="USGS Mineral Commodity Summaries 2026 CSV data release",
        official_url="https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release",
        source_category=SourceCategory.MINERAL_BENCHMARK,
        source_type=SourceType.DATASET,
        portfolio_disposition=PortfolioDisposition.SELECTED,
        access_state=SourceAccessState.PUBLIC,
        technical_state=SourceTechnicalState.PASSED,
        permitted_scope=(
            "Annual production and reserve benchmark for lithium, nickel, cobalt, "
            "natural graphite, copper and rare-earth groups. Preserve the source dataset "
            "version and DOI."
        ),
        restrictions=(
            "Annual structural benchmark, not a live disruption feed or India-specific "
            "supplier/import dependency dataset. Preserve W, NA, dash and blank values "
            "as distinct states rather than converting them to zero. Rare-earth rows "
            "are group-level and must not be represented as complete element-level data."
        ),
        licence_name="CC0 1.0 Universal",
        licence_url="https://creativecommons.org/publicdomain/zero/1.0/",
        terms_url="https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release",
        source_metadata=_metadata(
            role="Annual production and reserve benchmark for selected EV material groups",
            modes=["MARITIME", "ROAD", "AIR"],
            evidence=(
                "CSV integrity hash matched the Stage C manifest; 8,886 rows and "
                "12 columns parsed, including 817 selected rows for six material groups."
            ),
            limitations=[
                "Does not establish India's supplier-specific import dependency.",
                "Annual benchmark is not a live supply-chain disruption feed.",
                "W, NA, dash and blank values have distinct meanings.",
                "Rare-earth data remain group-level in the selected release.",
            ],
            approval_gates=[
                "Preserve the exact dataset version/hash and DOI.",
                "Do not infer India import dependency from this dataset alone.",
            ],
            identifiers={"doi": "10.5066/P1WKQ63T"},
        ),
    ),
)


_STATIC_FIELDS = (
    "publisher",
    "name",
    "official_url",
    "source_category",
    "source_type",
    "licence_name",
    "licence_url",
    "terms_url",
    "permitted_scope",
    "restrictions",
    "attribution_text",
    "source_metadata",
)


def seed_source_registry(session: Session) -> SourceSeedSummary:
    """Insert/update the D4 catalogue without resetting manual review decisions.

    This function makes no network calls. On repeat runs it updates descriptive
    catalogue metadata only. Portfolio disposition, access state, technical
    state, integration approval and last-reviewed timestamp are deliberately
    left untouched for existing rows.
    """
    inserted = 0
    updated = 0
    unchanged = 0

    for definition in SOURCE_CATALOGUE:
        existing = session.scalar(
            select(SourceRegistry).where(SourceRegistry.code == definition.code)
        )

        if existing is None:
            session.add(
                SourceRegistry(
                    id=uuid4(),
                    code=definition.code,
                    publisher=definition.publisher,
                    name=definition.name,
                    official_url=definition.official_url,
                    source_category=definition.source_category,
                    source_type=definition.source_type,
                    licence_name=definition.licence_name,
                    licence_url=definition.licence_url,
                    terms_url=definition.terms_url,
                    portfolio_disposition=definition.portfolio_disposition,
                    access_state=definition.access_state,
                    technical_state=definition.technical_state,
                    integration_approval=IntegrationApprovalStatus.NOT_REVIEWED,
                    permitted_scope=definition.permitted_scope,
                    restrictions=definition.restrictions,
                    attribution_text=definition.attribution_text,
                    source_metadata=definition.source_metadata,
                )
            )
            inserted += 1
            continue

        changed = False
        values = {
            "publisher": definition.publisher,
            "name": definition.name,
            "official_url": definition.official_url,
            "source_category": definition.source_category,
            "source_type": definition.source_type,
            "licence_name": definition.licence_name,
            "licence_url": definition.licence_url,
            "terms_url": definition.terms_url,
            "permitted_scope": definition.permitted_scope,
            "restrictions": definition.restrictions,
            "attribution_text": definition.attribution_text,
            "source_metadata": definition.source_metadata,
        }
        for field_name in _STATIC_FIELDS:
            value = values[field_name]
            if getattr(existing, field_name) != value:
                setattr(existing, field_name, value)
                changed = True

        if changed:
            updated += 1
        else:
            unchanged += 1

    return SourceSeedSummary(
        inserted=inserted,
        updated=updated,
        unchanged=unchanged,
        source_codes=tuple(item.code for item in SOURCE_CATALOGUE),
    )
