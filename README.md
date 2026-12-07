# Claude-Powered Research Assistant

A modular Python research assistant built on the **Anthropic Python client SDK** and the
**Claude Messages API**. It implements the tool-execution loop in application code, supports
manual extended thinking for complex queries, caches the stable prompt prefix, returns
schema-constrained JSON, and records token/cache/cost metrics.

> **SDK distinction:** The brief links the Claude Code / Claude Agent SDK documentation.
> That is a higher-level agent runtime. This implementation follows the brief's explicit
> requirement to use the Anthropic client SDK + Messages API and implement the agent loop
> yourself. The project does not require the Claude Code CLI or `claude-agent-sdk`.

## Claude Solution Architecture Review

Assessment-ready design deliverables:

- **[1–2 page design review](DESIGN_REVIEW.md)** — solution overview, Messages API flow, tools, thinking, caching, security, scale, cost and performance.
- **[Architecture diagram and request sequence](docs/architecture.md)** — enterprise assistant, Claude, tools and data sources.
- **[Decision rationale](DECISIONS.md)** — why each major architectural choice was made and its trade-offs.
- **[Cost and performance summary](COST_PERFORMANCE.md)** — measurement table, cost formula and pilot measurement plan.

The design distinguishes the current runnable reference implementation from the proposed enterprise production target. No live benchmark or cost result is claimed without workload measurements.

## Features

- Messages API with system and user/assistant/tool-result turns.
- Three tools with JSON schemas: public web search (`ddgs`), local knowledge lookup,
  and read-only SQLite query.
- Explicit tool loop: Claude `tool_use` → local dispatch → `tool_result` → Claude.
- Manual extended thinking (`thinking.type=enabled`, configurable `budget_tokens`) on
  `--complex` requests.
- Prompt caching via top-level `cache_control={"type":"ephemeral"}`.
- Structured JSON output using JSON-schema output configuration on non-thinking requests.
- Per-response usage aggregation across every model turn, JSONL metrics ledger, cache
  read/write counts, and configurable USD cost estimation.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\\Scripts\\Activate.ps1
pip install -e .
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY and current model-specific pricing.
python scripts/init_db.py
claude-research ask "Compare current approaches to retrieval-augmented generation."
claude-research ask --complex "Evaluate vector, graph, and hybrid retrieval."
claude-research metrics
```

## Architecture

```mermaid
flowchart TD
    U[CLI / User question] --> A[Research Assistant]
    A -->|Messages API + cached prefix| C[Claude]
    C -->|tool_use| L[Tool dispatcher]
    L --> W[Web search: DDGS]
    L --> K[Knowledge lookup: Markdown / TXT]
    L --> D[SQLite read-only query]
    W --> L
    K --> L
    D --> L
    L -->|tool_result| C
    C -->|JSON answer| A
    A --> M[Usage + cache + cost ledger]
```

## Tools

| Tool | Purpose | Input |
|---|---|---|
| `web_search` | Public/current web information | `query`, optional `max_results` |
| `knowledge_lookup` | Search local Markdown/TXT notes | `query`, optional `limit` |
| `database_query` | Query local SQLite research records | `sql` (SELECT/WITH only) |

## Metrics and cost

Cache hit rate is defined as
`cache_read_input_tokens / (cache_read_input_tokens + cache_creation_input_tokens)`.
Token usage is summed across all Claude turns. Configure `PRICE_*_PER_MTOK` in `.env`
using current rates for the chosen model. Defaults are zero to avoid presenting stale
pricing as current. Cost estimates are approximate; compare with Anthropic Console billing.

Run `claude-research metrics` to inspect aggregate token, cache and cost metrics.
A 70% cache-hit target is a validation goal, not a measured claim. Repeat requests with
the same stable prefix within the cache TTL and inspect actual API usage to validate.

## Operational notes

- Keep `.env` out of source control.
- Web search uses DDGS and may be rate-limited.
- SQLite is opened read-only; returned rows are capped at 100.
- Knowledge lookup is keyword-based; replace it with a permission-aware index for larger corpora.
- Add authentication, quotas, retries, telemetry, PII controls, and a secret manager before
  exposing this as a multi-user service.
- Review current Anthropic model availability, API features, and pricing before deployment.

## References

- [Anthropic Messages API](https://docs.anthropic.com/en/api/messages)
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- [Claude Agent SDK / Claude Code SDK](https://docs.claude.com/en/docs/claude-code/sdk)
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
