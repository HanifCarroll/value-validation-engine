# Value Validation Engine

A staged GTM research and value validation engine.

This repository is currently at project setup stage. The v0 implementation will add a
deterministic local pipeline for account ingest, fixture-backed research signals, ICP scoring,
VVP suggestions, artifact gating, evals, and CSV export.

## Setup

Install dependencies:

```bash
uv sync
```

Run the CLI shell:

```bash
uv run gtm --help
```

Run the current v0 slice:

```bash
uv run gtm run --input data/sample_accounts.csv --icp icp/job-search.yaml
```

Run checks:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

## Project Layout

```text
gtm/        Python package and CLI entrypoint
icp/        ICP configuration
data/       Local sample inputs and outputs
evals/      Evaluation datasets and checks
tests/      Test suite
docs/       Planning and design notes
```
