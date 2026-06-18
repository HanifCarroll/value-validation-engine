# Value Validation Engine Plan

## Concept

Build a staged, resumable Python pipeline that discovers target accounts, researches them with cited public signals, scores fit against a configurable ICP, suggests value validation projects, and prepares eval-gated outbound only after the selected project artifact is ready.

The system is a GTM research and value validation engine, not an email sender. It should make it easier to find the right companies, understand why they are worth pursuing, identify a useful project to build for them, and export grounded outreach for a real sequencer or CRM.

## Positioning

The portfolio story:

> I built a GTM research engine for my own search. Given an ICP and a search theme, it discovers candidate accounts, gathers cited signals, scores fit, suggests concrete value validation projects, and only exports outreach when the claims are grounded and the project artifact is ready.

Role signals:

- Python engineering: typed models, async providers, local state, tests, CI, and clean CLI design.
- AI engineering: structured generation, groundedness checks, evals, LLM-as-judge where useful, cost and latency tracking.
- GTM engineering: account discovery, enrichment, ICP scoring, CRM/sequencer boundary, routing, and outreach workflow.
- Forward deployed engineering: configurable ICPs, provider protocols, resumable integrations, and a research-to-solution loop.

## Pipeline

```text
discover -> ingest -> enrich -> research -> score -> opportunity map -> vvp suggest -> human builds VVP -> attach artifact -> outreach draft -> evaluate -> sync
```

### 1. Discover

Find candidate accounts before ingesting a fixed list.

Good v1 sources:

- Job boards: companies hiring for AI, product, forward deployed, or founding engineer roles.
- Funding and news searches.
- Curated directories such as YC, Product Hunt, G2 categories, or AI company lists.
- GitHub organizations and public repos when relevant.
- Web search providers such as Exa, Tavily, or SerpAPI.
- Manual seed queries like "Series A AI product companies hiring forward deployed engineer".

Discovery should be account-first, not contact-first. The engine should identify companies worth pursuing before looking for people.

```python
class DiscoveryCandidate(BaseModel):
    name: str
    domain: str | None
    source_url: str
    discovery_query: str
    discovered_at: datetime
    evidence: list[str]
```

### 2. Ingest

Normalize discovered candidates, CSV rows, or manually supplied accounts into typed account records. Dedupe by domain and preserve source metadata.

### 3. Enrich

Fan out to provider integrations for firmographics and contacts after the account has enough evidence to justify more work.

Engineering requirements:

- Async HTTP with bounded concurrency.
- Content-addressed cache.
- Token-bucket rate limiting.
- Retries with backoff.
- Fallback providers.
- Mock provider for key-free local and CI runs.

### 4. Research

Gather discrete, cited signals about each account.

Examples:

- Funding or company news.
- Hiring activity.
- Tech stack.
- Product launch or positioning changes.
- Public posts, talks, or interviews from relevant team members.
- Open roles that suggest initiatives or pain.

Every downstream claim must trace to stored signals.

```python
class Signal(BaseModel):
    id: str
    account_id: str
    kind: str
    claim: str
    source_url: str
    source_title: str | None = None
    observed_at: datetime
    published_at: datetime | None = None
```

### 5. Score

Score each account against a configurable ICP.

The first dogfood ICP should be Hanif's own search:

- Series A-C AI product companies.
- Roughly 20-200 people.
- Strong US-hours overlap.
- Hiring software engineer, AI engineer, forward deployed engineer, founding engineer, or GTM engineer roles.
- Building augmentation-not-automation products.

Disqualifiers:

- Replace-humans framing.
- Agency or outsourcing model.
- No realistic timezone overlap.
- No credible technical or GTM fit.

```python
class Score(BaseModel):
    account_id: str
    score: int
    matched_criteria: list[str]
    disqualifiers: list[str]
    cited_signal_ids: list[str]
    reason: str
```

### 6. Opportunity Map

Before suggesting a value validation project, infer the likely business or technical opportunity from the account's cited signals.

The goal is to answer:

- What do they appear to care about right now?
- What role are they hiring for and why might it matter?
- What problem could Hanif credibly help with?
- What public evidence supports that hypothesis?

### 7. Value Validation Project Suggestion

Suggest 2-3 value validation projects for qualified accounts.

A value validation project is a useful deliverable for someone influential at the target company. In this system, the VVP should be tied to cited signals and should be concrete enough for Hanif to actually build before outreach.

```python
class ValueValidationProject(BaseModel):
    title: str
    target_persona: str
    problem_hypothesis: str
    cited_signal_ids: list[str]
    deliverable_type: Literal[
        "technical_audit",
        "prototype",
        "workflow_teardown",
        "data_analysis",
        "eval_suite",
        "gtm_opportunity_map",
    ]
    deliverable_summary: str
    artifact_url: str | None = None
    artifact_checklist: list[str]
    why_it_would_matter: str
    outbound_angle: str
    confidence: float
    risks: list[str]
```

Example VVPs:

- For an AI engineering role: a lightweight eval harness for a public AI workflow.
- For a forward deployed engineering role: a prototype integration between their product and a customer system they mention.
- For a software engineering role: a reliability, onboarding, or performance teardown of a public workflow.
- For a GTM engineering role: a sample account prioritization model for one of their target segments.

### 8. Human Builds VVP And Attaches Artifact

The engine can suggest projects at scale, but outbound should assume completion only after Hanif has actually built the selected project.

Required gate:

- `artifact_ready` must be true before outreach export.
- `artifact_url` should be present when the deliverable type requires a shareable artifact.
- The selected VVP should include a checklist of what was built or reviewed.

### 9. Outreach Draft

Generate outreach in completed-project language only after the artifact is attached.

The copy can say things like:

> I put together a short teardown of your onboarding flow because I noticed you are hiring around activation and your public demo has a few points where setup gets ambiguous. I included screenshots, friction points, and two implementation ideas.

It should not say or imply anything that is not backed by:

- a cited account signal, or
- the attached VVP artifact.

### 10. Evaluate

Run evals before anything is exported.

Hard gates:

- Groundedness: every account/company claim traces to stored signals.
- Artifact readiness: outreach that claims a completed project requires an attached artifact.
- Specificity: reject copy that could be sent to any company.
- Tone and safety: reject creepy, overreaching, or misleading language.
- Signal freshness: flag old signals.

Tracked metrics:

- ICP precision and recall on labeled fixtures.
- Cost per account.
- Cost per qualified account.
- Latency by stage.
- Regeneration rate.
- Parked-for-review rate.

### 11. Sync

Export to CSV, HubSpot, or a sequencer/CRM via idempotent upsert.

Deliberate boundary:

- The engine never sends email.
- Warmup, throttling, unsubscribe handling, deliverability, and sequencing belong to dedicated tools.

## Suggested Tech Stack

- Python 3.12.
- `uv` for dependency and environment management.
- `pydantic` v2 for boundary models.
- `typer` for CLI commands.
- `httpx` async for providers.
- SQLite for local state, cache, and checkpoints.
- `structlog` for structured logs.
- `pytest` for tests.
- Provider protocols for enrichment, search, LLM, and sync targets.
- Mock providers so the full pipeline runs without API keys.
- CI that runs tests and evals against fixtures.

## CLI Shape

```bash
uv run gtm discover --icp icp/job-search.yaml --query "Series A AI product companies hiring FDE"
uv run gtm run --input data/accounts.csv --icp icp/job-search.yaml
uv run gtm vvp suggest --run-id <run_id>
uv run gtm artifact attach --vvp-id <vvp_id> --url <artifact_url>
uv run gtm eval --run-id <run_id>
uv run gtm export --run-id <run_id> --format csv
```

## Repo Shape

```text
value-validation-engine/
├── README.md
├── pyproject.toml
├── gtm/
│   ├── cli.py
│   ├── pipeline.py
│   ├── models.py
│   ├── config.py
│   ├── stages/
│   │   ├── discover.py
│   │   ├── ingest.py
│   │   ├── enrich.py
│   │   ├── research.py
│   │   ├── score.py
│   │   ├── opportunity.py
│   │   ├── vvp.py
│   │   ├── outreach.py
│   │   ├── evaluate.py
│   │   └── sync.py
│   ├── providers/
│   │   ├── base.py
│   │   ├── mock.py
│   │   ├── search.py
│   │   ├── enrichment.py
│   │   └── sync.py
│   ├── llm/
│   │   ├── client.py
│   │   └── prompts/
│   └── infra/
│       ├── cache.py
│       ├── cost.py
│       ├── db.py
│       ├── ratelimit.py
│       └── telemetry.py
├── evals/
│   ├── datasets/
│   ├── checks/
│   ├── run_evals.py
│   └── report.md
├── icp/
│   └── job-search.yaml
├── data/
│   ├── sample_accounts.csv
│   └── sample_run_output.json
├── tests/
└── .github/workflows/ci.yml
```

## V0 Scope

V0 should prove the architecture without pretending to be complete:

- CSV ingest.
- Manual or mock discovery source.
- Mock enrichment provider.
- Public research signals from fixture data.
- Config-driven ICP scoring.
- VVP suggestion from scored account and signals.
- Artifact-readiness gate.
- CSV export.
- One groundedness eval.
- One artifact-readiness eval.
- Hermetic pytest suite.
- CI workflow.

## V1 Scope

Portfolio-ready version:

- Real discovery provider.
- Real research/search provider.
- Full VVP suggestion stage.
- Outreach drafting after artifact attachment.
- Full eval gate.
- Cost and latency report.
- Redacted dogfood run for Hanif's job search.
- README with architecture diagram, sample output, and eval report.

## Guardrails

- Use official APIs and public data sources where possible.
- Avoid LinkedIn scraping.
- Store source URLs, dates, and query provenance.
- Keep account discovery separate from contact enrichment.
- Do not find or store personal contact details until the account passes ICP scoring.
- Do not send email from this engine.
- Do not export outreach that claims a completed project unless an artifact has been attached.
- Keep suppression and opt-out handling in the sync/sequencer boundary.
