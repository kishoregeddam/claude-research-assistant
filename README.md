# Claude Domain-Specific Research Agent

A domain-specific research assistant built with the **official Claude Agent SDK for Python**. It combines typed custom MCP tools, a reusable research-brief skill, resumable sessions, model/user/tool governance, and per-run/session spend controls. The earlier Messages API implementation remains available as a separate reference module.


## Domain-Specific Claude Agent (Lab Submission)

The primary domain-specific agent deliverable is the **IT Operations Knowledge Agent** in [domain-agent/](domain-agent/README.md). It is a self-contained Python project using the official Claude Agent SDK, two typed read-only MCP tools (runbook search and service-status lookup), a reusable IT incident-triage skill, resumable SDK sessions, user/model/tool governance, spend controls, audit logging, architecture documentation, and sample interactions. Start with [its README](domain-agent/README.md), [governance](domain-agent/GOVERNANCE.md), and [tool catalogue](domain-agent/TOOL_CATALOG.md).

The root-level `domain_agent/` package is an additional research-assistant implementation; it is separate from the IT Operations lab submission.

## Lab deliverables

- **Runnable source:** `domain_agent/` (Claude Agent SDK runtime) and `research_assistant/` (Messages API reference implementation).
- **Architecture:** [Agent architecture diagram](docs/agent-architecture.md).
- **Custom tools:** `search_research_sources` and `summarize_research_findings`, with typed JSON schemas.
- **Reusable skill:** [Research Brief Skill](skills/research-brief/SKILL.md), implemented independently in `domain_agent/skill.py`.
- **Session persistence:** SQLite maps a stable application session key to the SDK session ID and accumulates token/spend metrics.
- **Governance and spend controls:** [Governance configuration](docs/AGENT_GOVERNANCE.md).
- **Tool/skill documentation:** [Skills and tools](docs/SKILLS_AND_TOOLS.md).
- **Sample interactions:** [Examples](examples/sample_interactions.md), including multi-turn continuity and denied user/model actions.

## Quick start

Requires Python 3.10+, an Anthropic API key, and a supported Claude Code runtime environment required by the Agent SDK.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e .
cp .env.example .env
# Edit .env: add ANTHROPIC_API_KEY and verify the approved model.
python -m domain_agent.cli "Summarize the evidence on retrieval augmented generation" --session retrieval-demo
python -m domain_agent.cli "Compare hybrid retrieval with the approach you just described" --session retrieval-demo
pytest
```

The second invocation resumes the persisted Claude SDK session. Add approved Markdown/TXT notes under `data/knowledge/`; the repository intentionally ships only a placeholder rather than fabricated research evidence.

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `CLAUDE_MODEL` | Model requested by the agent | `claude-sonnet-4-5` |
| `ALLOWED_MODELS` | Exact model allow-list | `claude-sonnet-4-5` |
| `ALLOWED_USERS` | Approved caller IDs (demo identity only) | `local-demo` |
| `RUN_BUDGET_USD` | SDK max spend for one invocation | `0.20` |
| `SESSION_BUDGET_USD` | Cumulative spend cap across resumed turns | `1.00` |
| `MAX_TURNS` | Maximum agent turns per invocation | `8` |
| `MAX_THINKING_TOKENS` | SDK extended-thinking token budget | `1024` |
| `MAX_SESSION_TOKENS` | Cumulative input+output token preflight cap | `20000` |
| `SESSION_DB` | SQLite session and usage ledger | `data/agent_sessions.sqlite3` |

The SDK's `max_budget_usd`, `max_turns`, and `max_thinking_tokens` constrain an invocation. The application rejects a new turn when cumulative session tokens or spend reach their configured limits. The SDK does not provide a universal hard cap for total generated output tokens across every runtime/model combination; do not describe `MAX_SESSION_TOKENS` as a mid-generation interrupt. Review `docs/AGENT_GOVERNANCE.md` for exact enforcement semantics.

## Architecture

See [docs/agent-architecture.md](docs/agent-architecture.md). The SDK's tool loop and session IDs are managed by the Agent SDK; the application owns policy checks, tool allow-lists, persistent session accounting, and usage reporting.

## Security notes

- Never commit `.env`, API keys, or private research notes.
- The sample CLI's `--user` value is a demonstration only. A deployed service must derive identity from trusted authentication, not user-supplied input.
- Scope session keys by tenant and authorize every access. Protect SQLite files and usage logs.
- Tools only search the approved local corpus and format supplied findings; they do not provide arbitrary shell, write, or network access.
- Costs are SDK-reported estimates. Reconcile them with Anthropic Console billing and current model pricing.

## Related reference implementation

`research_assistant/` contains the earlier Anthropic Messages API implementation with a manual tool loop, web/knowledge/SQLite tools, prompt caching, structured output, and JSONL cost metrics. The new `domain_agent/` package is the Agent SDK implementation for this lab brief.

## Official references

- [Claude Agent SDK for Python](https://github.com/anthropics/claude-agent-sdk-python)
- [Claude Code SDK documentation](https://docs.claude.com/en/docs/claude-code/sdk)
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
