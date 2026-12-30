# Source Ingestion Foundation and Agent 1

**Implementation branch:** `phase-4/phase-2-implementation`  
**Scope:** deterministic source collection, evidence preservation and ingestion execution history  
**First connector:** OurAirports static airport reference data

## 1. Boundaries

Agent 1 is the Monitoring and Discovery Agent. It retrieves and organizes approved evidence. It does not use an LLM, classify disruptions, calculate risk scores, estimate shipment delays, claim supplier exposure, recommend procurement actions or simulate mitigation.

The initial connector registry contains only OurAirports. Other source catalogue entries remain research metadata until their own connectors and permission reviews are completed.

## 2. Source eligibility is default-deny

A provider request is allowed only when every condition below is true:

1. Portfolio disposition is SELECTED.
2. Technical state is PASSED.
3. Access state is PUBLIC.
4. Integration approval is APPROVED.
5. A review timestamp is recorded.
6. A permitted collection scope is recorded.
7. The local command includes the explicit `--allow-network` flag.

A research selection or public download URL is not, by itself, production integration approval. The D4 research handoff says no source was granted production integration approval. The registry seed intentionally leaves integration approval at NOT_REVIEWED and preserves later manual review decisions.

The initial registry therefore blocks real retrieval. This implementation does not change the source approval fields.

## 3. Current data path

Source Registry  
    -> Eligibility Gate  
    -> Connector Selection  
    -> Bounded HTTP Retrieval  
    -> CSV Schema and Crosswalk Validation  
    -> Selected Raw Source Rows  
    -> Content-Addressed File Storage  
    -> SourceSnapshot / SourceRecord  
    -> STATIC_REFERENCE Provenance  
    -> Ingestion Run and Attempt History

The existing SourceSnapshot and SourceRecord tables are reused. Every new source row points to a snapshot, and every direct external reference row receives provenance through the existing `create_data_provenance` service.

The four original CSV files are saved as files. Their SHA-256 hashes, source URLs, media types, file sizes, ETag and Last-Modified metadata are recorded in SourceSnapshot. Only selected airport rows and related landing-surface, country and region rows are written to SourceRecord. This avoids importing the entire worldwide dataset into the initial pilot while preserving the exact downloaded files for audit.

The file path is stored as a file URI in SourceSnapshot.storage_uri. Docker Compose uses the persistent `source_data` volume. When running the backend directly on Windows, the default is the repository-root `data/source-snapshots` folder. That folder is excluded from Git.

## 4. OurAirports scope

The connector downloads four official files: `airports.csv`, `runways.csv`, `countries.csv` and `regions.csv`. It does not download comments, radio frequencies or navaids because the initial research did not establish a project requirement for them.

The import selects six researched airport records: VOMM/MAA, VABB/BOM, INS Dega (source ident VEVZ, ICAO/GPS VOVZ), Bhogapuram (VOVI/VTZ), VECC/CCU and VOCI/COK. Matching checks all source code fields rather than relying on ident alone.

For landing surfaces, `airport_ref` and `airport_ident` must resolve to the same selected airport. All original CSV columns are retained in raw_payload. A runway CSV row may describe a runway, helipad or waterway. The source `closed` field is retained as a source value; it is not treated as a current operational closure signal.

The airport and runway dataset is community-maintained, public domain according to the publisher, and supplied without an accuracy or fitness guarantee. The project's own crosswalk checks do not replace official airport-authority verification.

## 5. Execution history

`source_ingestion_runs` records the outcome of each source run. Its statuses distinguish RUNNING, SUCCEEDED, SUCCEEDED_EMPTY, UNCHANGED, PARTIAL, FAILED and BLOCKED.

`source_ingestion_attempts` records each individual retrieval attempt, including retries, HTTP status, response hash/size and sanitized request URL. A failed request is never silently converted into an empty dataset.

Run and attempt rows are operational history and may be updated as a run completes. SourceSnapshot and SourceRecord remain protected by the existing append-only database triggers.

## 6. Reliability limits

The initial HTTP layer uses:
- 10-second connection timeout and 45-second read timeout;
- two retries after the first attempt for HTTP 429, selected 5xx responses and transport/timeouts;
- Retry-After when supplied, capped to 30 seconds;
- a 35 MiB maximum response size per file;
- sequential retrieval, including a short delay between source files;
- no retry for 401, 403 or other non-retryable 4xx responses.

The first execution model is a user-triggered CLI. A background queue or scheduler is deliberately not introduced.

## 7. Commands

Run from the backend directory:

- List registry states: `python -m app.ingestion.cli list`
- Check a source without making requests: `python -m app.ingestion.cli check OURAIRPORTS`
- Run a source after all registry gates are approved: `python -m app.ingestion.cli run OURAIRPORTS --allow-network`

The check command makes no provider request. The run command records BLOCKED and makes no request if any eligibility condition is unmet.

## 8. Testing

Normal tests use synthetic in-memory CSV fixtures and mocked HTTP responses. They do not contact OurAirports or any other provider. Database migration and provenance tests run against the PostGIS test database in CI. Local end-to-end provider retrieval must remain a separate, explicitly approved action.
