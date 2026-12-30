# Agent 1: OurAirports implementation guide

## What this first connector imports

It downloads the four OurAirports files used in the completed feasibility work:

- `airports.csv`
- `runways.csv`
- `countries.csv`
- `regions.csv`

The connector imports only the six researched airport records, their linked landing surfaces, India country metadata and related administrative-region rows. It does not import every worldwide airport and does not interpret static runway fields as live operating status.

## Run commands

Open PowerShell in the repository's backend folder.

List source review states:

    python -m app.ingestion.cli list

Check the source gate. This makes no network request:

    python -m app.ingestion.cli check OURAIRPORTS

A provider request is only possible after the source registry has been manually reviewed and marked APPROVED, with a review timestamp and permitted scope. The command also requires explicit local confirmation:

    python -m app.ingestion.cli run OURAIRPORTS --allow-network

The D4 research branch states that no source was granted production integration approval. Therefore the expected current result is BLOCKED until a separate review decision is recorded. Do not change the catalogue seed to make the command pass.

## Where files and records go

Original CSV files are saved under the configured source storage directory, grouped by source code and SHA-256 hash. Docker Compose uses its persistent `source_data` volume. Direct local execution defaults to `data/source-snapshots` at the repository root.

Database tables:
- `source_ingestion_runs`: overall execution outcome and counts
- `source_ingestion_attempts`: individual HTTP requests and retries
- `source_snapshots`: original source-file URL, hash, metadata and storage URI
- `source_records`: selected source rows in their original CSV field form
- `data_provenance`: STATIC_REFERENCE provenance for each stored row

A repeat run with the same file hash reuses the existing snapshot and does not insert another copy of the same selected records. A changed file creates a new append-only snapshot, preserving the previous version.

## What is not implemented yet

No provider request is authorized by this implementation alone. No other source connector, source scheduling, API endpoint, event analysis, risk score or supply-chain recommendation is included. Those are later tasks after this first path is validated.
