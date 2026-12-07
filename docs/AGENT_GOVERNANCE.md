# Agent Governance and Spend Controls

## Identity and model policy
- `ALLOWED_USERS` is a comma-separated allow-list; requests fail closed when the caller is absent.
- `ALLOWED_MODELS` is a comma-separated allow-list; `CLAUDE_MODEL` must match exactly.
- Defaults permit only the local demo user and one configured model. Replace these values with authenticated identities in a deployed service; a CLI-supplied user ID is a demo boundary, not production authentication.

## Tool policy
Only `search_research_sources` and `summarize_research_findings` are exposed through the in-process MCP server and SDK `allowed_tools`. Bash, file mutation, generic file read, and built-in web tools are disallowed. A `PreToolUse` hook independently denies tool names outside the application allow-list; `PostToolUse` is registered for audit extension.

## Spend and token controls
- `RUN_BUDGET_USD`: SDK `max_budget_usd` for each invocation.
- `SESSION_BUDGET_USD`: application preflight cap across resumed turns, based on persisted SDK-reported cost.
- `MAX_TURNS`: caps agent turns.
- `MAX_OUTPUT_TOKENS`: documented policy target for output sizing; SDK Agent options do not expose a universal hard output-token cap across all model/runtime configurations, so enforce a provider-supported output cap if required for your deployment. The SDK budget and turn caps remain the hard spend controls here.
- Input/output token counts and SDK-reported `total_cost_usd` are appended to `data/usage.jsonl` and aggregated in SQLite.

The SDK may stop at its budget boundary; usage is finalized from the result message. Costs are estimates/provider-reported values and should be reconciled with Anthropic Console billing. Never set pricing to invented values.

## User checks and production hardening
The sample CLI uses `--user` and an environment allow-list to demonstrate authorization. In production, derive user identity from a trusted authenticated principal, isolate session keys by tenant, protect SQLite, encrypt backups, apply retention, and emit audit logs to a protected sink.

## Demonstration
```bash
# Allowed
ALLOWED_USERS=local-demo python -m domain_agent.cli "Summarize the evidence on retrieval augmented generation" --session demo

# Blocked user (expected PolicyError)
python -m domain_agent.cli "Run a research query" --user unapproved-user

# Blocked model (set CLAUDE_MODEL to a model not in ALLOWED_MODELS)
CLAUDE_MODEL=unapproved-model ALLOWED_MODELS=claude-sonnet-4-5 python -m domain_agent.cli "Test model policy"
```
