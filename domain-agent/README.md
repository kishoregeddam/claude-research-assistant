# IT Operations Knowledge Agent (Claude Agent SDK)

A domain-specific assistant for internal IT support and operations. It answers employee questions about approved runbooks and service health, and helps triage incidents using two custom tools. It is built with the official **Claude Agent SDK for Python** (not the lower-level Anthropic Messages client).

## Capabilities

- Search approved IT runbooks and operational knowledge.
- Look up service ownership, status, severity and escalation contacts from a local service catalogue.
- Reusable incident-triage skill module with consistent severity and evidence guidance.
- Multi-turn sessions resumed by the Claude Agent SDK session ID and persisted in a local SQLite session registry.
- Model and tool allow-lists, approved-user checks, and deterministic tool-use hooks.
- Per-run SDK budget, per-session cumulative spend ceiling, max-turn limit and usage/cost ledger.
- Sample prompts, example interactions, and a governance demo that rejects a disallowed user.

## Requirements

- Python 3.10+
- Anthropic account/API access and `ANTHROPIC_API_KEY`
- Claude Agent SDK package (bundles the Claude Code CLI; no separate CLI install required)

## Quick start

Run from this directory:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -e ".[dev]"
cp .env.example .env
# Set ANTHROPIC_API_KEY and edit approved users/model/budgets.
python -m domain_agent.cli init
python -m domain_agent.cli ask --user alice "Is the payroll portal currently degraded?"
python -m domain_agent.cli ask --user alice --session <SESSION_ID> "What should I check first?"
python -m domain_agent.cli sessions --user alice
python -m domain_agent.cli metrics
```

The SDK stores its resumable transcript under the configured working directory. The SQLite
registry maps an application user to the SDK session ID and accumulates spend. Keep both
locations on persistent, access-controlled storage in production.

## Project layout

```
domain-agent/
├── domain_agent/
│   ├── agent.py             # ClaudeSDKClient, SDK MCP tools, hooks, session flow
│   ├── cli.py               # CLI entry point
│   ├── config.py            # allow-lists and budget configuration
│   ├── governance.py        # deterministic user/model/tool policy
│   ├── sessions.py          # durable session and spend registry
│   ├── tools.py             # two custom typed tools + MCP server
│   └── skills/it_triage.py  # reusable skill prompt module
├── .claude/skills/it-incident-triage/SKILL.md
├── data/runbooks/
├── data/services.json
├── docs/
├── examples/
├── tests/
└── pyproject.toml
```

## Domain tool documentation

See [TOOL_CATALOG.md](TOOL_CATALOG.md) for schemas, purpose, examples and safety boundaries.
The agent exposes only `mcp__itops__search_runbooks` and
`mcp__itops__lookup_service_status`. No shell, filesystem-write or general-purpose web tools
are enabled.

## Reusable skill

The reusable skill is provided as:
- [Skill instructions](.claude/skills/it-incident-triage/SKILL.md)
- [Python skill module](domain_agent/skills/it_triage.py)

The skill defines a consistent incident triage workflow: gather evidence, establish impact,
check service status and runbooks, recommend only approved first-line checks, and escalate
with a concise evidence summary. It does not authorize remediation or production changes.

## Session management

Each SDK conversation returns a `session_id`. The application stores it with the owning user
and cumulative cost in `data/agent_state.sqlite3`. A later turn passes that ID through
`ClaudeAgentOptions(resume=...)`; the SDK reloads its local transcript. Sessions are user
scoped: another user cannot resume them. Transcript storage is local to the configured
working directory, so production must use durable encrypted storage and a stable session
home or provide a managed session service.

## Governance and spend controls

See [GOVERNANCE.md](GOVERNANCE.md). The implementation sets `tools=[]` to remove built-in tools, registers only its in-process MCP server, and uses `allowed_tools` to auto-approve the two named custom tools. Defaults:
- approved model must be in `ALLOWED_MODELS`;
- caller must be in `APPROVED_USERS`;
- only the two named MCP tools are allow-listed; other tools are disallowed;
- `max_turns` and `max_budget_usd` bound each run;
- PreToolUse and PostToolUse hooks audit tool decisions and results;
- SQLite registry enforces a cumulative per-session spend ceiling before a resumed turn;
- PreToolUse/PostToolUse hooks write audit events without recording prompt content.

The SDK's per-run budget is an agent-run ceiling. The application-level session ceiling is
checked before each subsequent turn; one in-flight SDK run can complete before the application
can record its final cost. For strict hard spend enforcement across multiple concurrent
workers, use a shared transactional budget service or Anthropic Managed Agents session budgets.

## Sample interactions

See [examples/sample_interactions.md](examples/sample_interactions.md). Examples are
illustrative fixtures, not live API output.

## Architecture and decisions

- [System architecture diagram](docs/architecture.md)
- [Governance and spend-control configuration](GOVERNANCE.md)
- [Implementation notes and trade-offs](docs/design-decisions.md)

## Tests and governance demo

```bash
pytest
python -m domain_agent.cli policy-demo --user guest
```

The demo should reject `guest` because the user is not in the approved-user allow-list.
Unit tests exercise the policy boundary without an API call.

## Production hardening

The sample uses local runbook files and a JSON service catalogue. Replace these with
permission-aware enterprise connectors; authenticate users with SSO; bind identity claims
to every retrieval; use a shared encrypted session store; centralize budget reservations;
add rate limits, PII redaction, retention policy, alerting and a golden-set evaluation suite.
Never put credentials or confidential production runbooks in the repository.

## References

- [Claude Agent SDK for Python](https://github.com/anthropics/claude-agent-sdk-python)
- [Claude Agent SDK docs](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Custom tools](https://platform.claude.com/docs/en/agent-sdk/custom-tools)
- [Hooks](https://platform.claude.com/docs/en/agent-sdk/hooks)
- [Sessions](https://platform.claude.com/docs/en/agent-sdk/sessions)
