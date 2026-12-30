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

First record the source-specific review. This action checks the stored source identity, selected portfolio status, public access state and passed technical-feasibility state. It records approval, the review timestamp and the permitted scope in the local source registry. It does not contact the provider:

    python -m app.ingestion.cli review-ourairports --confirm-public-domain-review

The review is based on the official OurAirports data page, which states that its data is public domain and that permission is not required. The same page states that the publisher gives no accuracy or fitness guarantee. The permitted scope is deliberately narrow:

- Manual, user-initiated retrieval of airports.csv, runways.csv, countries.csv and regions.csv.
- Preserve the complete downloaded CSV files as local raw snapshots for reproducibility.
- Create source records only for the six researched airports, their linked landing-surface rows, India country metadata and related administrative regions.
- No scheduled or unattended polling.
- No use as airport operations, live runway availability, flight status, cargo throughput or navigation/safety information.

Check the gate again. This makes no network request:

    python -m app.ingestion.cli check OURAIRPORTS

Only after the review has been recorded and the check reports eligible should a user deliberately start the first collection:

    python -m app.ingestion.cli run OURAIRPORTS --allow-network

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
