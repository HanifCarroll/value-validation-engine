# V0 Vertical Slices

V0 should be built as end-to-end slices. Each slice must leave the project in a
working state with CLI behavior, tests, and docs updated where relevant.

## Progress

- [x] Slice 1: Account Run Starts
- [ ] Slice 2: Accounts Get Cited Signals
- [ ] Slice 3: Evidence Produces ICP Scores
- [ ] Slice 4: Qualified Accounts Get VVP Suggestions
- [ ] Slice 5: Artifact Gate Controls Export
- [ ] Slice 6: Evals Guard The Demo Path
- [ ] Slice 7: V0 Demo Is Reproducible

## Slice 1: Account Run Starts

Command:

```bash
uv run gtm run --input data/sample_accounts.csv --icp icp/job-search.yaml
```

Done when the CLI can create a run, ingest accounts from CSV, dedupe by domain,
persist the run/accounts, and show a useful run ID or summary.

Status: complete. The command creates a persisted SQLite run in `.gtm/gtm.db`,
dedupes accounts by normalized domain, and prints run summary counts.

## Slice 2: Accounts Get Cited Signals

Done when each account has stored `Signal` records with `claim`, `source_url`,
`kind`, and provenance. No scoring yet.

Through line: can this engine attach evidence to an account?

## Slice 3: Evidence Produces ICP Scores

Done when the system outputs qualified/disqualified accounts with matched
criteria, disqualifiers, score, reason, and cited signal IDs.

Through line: can cited evidence drive a fit decision?

## Slice 4: Qualified Accounts Get VVP Suggestions

Command:

```bash
uv run gtm vvp suggest --run-id <run_id>
```

Done when qualified accounts produce deterministic VVP suggestions tied to cited
signals.

Through line: can this turn account evidence into a concrete project idea?

## Slice 5: Artifact Gate Controls Export

Commands:

```bash
uv run gtm artifact attach --vvp-id <vvp_id> --url <artifact_url>
uv run gtm export --run-id <run_id> --format csv
```

Done when export is blocked before artifact attachment and allowed after a
selected VVP has an artifact.

Through line: can the engine prevent premature outreach/export?

## Slice 6: Evals Guard The Demo Path

Done when the demo path proves two guarantees: every generated claim traces to a
signal, and completed-project/export language requires an attached artifact.

## Slice 7: V0 Demo Is Reproducible

Done when README has the exact v0 commands, CI runs strict mypy/lint/tests/evals,
and sample fixtures produce stable output.
