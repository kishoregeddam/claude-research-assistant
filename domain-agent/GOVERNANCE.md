# Governance and spend controls

## Identity and user checks
`APPROVED_USERS` is a demo allow-list. Each run checks the supplied user ID before API access;
session IDs are bound to their creator in SQLite. Production must replace caller-supplied IDs
with verified SSO subject/group claims.

## Model and tools
- `ITOPS_MODEL` must exactly match `ALLOWED_MODELS`.
- `ALLOWED_TOOLS` contains the only approved MCP tool names.
- `DISALLOWED_TOOLS` blocks shell, filesystem and public web tools.
- `strict_mcp_config=True` and a `PreToolUse` hook provide defense in depth.
- Both custom tools are read-only; there is no production remediation capability.

SDK `allowed_tools` pre-approves listed tools; it is not a tool-discovery filter by itself.
The application also configures `disallowed_tools`, `strict_mcp_config` and a hook.

## Spend controls

| Setting | Default | Enforcement |
|---|---:|---|
| `MAX_TURNS_PER_RUN` | 8 | SDK turn ceiling |
| `MAX_BUDGET_USD_PER_RUN` | $0.10 | SDK `max_budget_usd` run ceiling |
| `MAX_SESSION_SPEND_USD` | $0.50 | Application checks cumulative spend before resumed run |
| `THINKING_EFFORT` | medium | Reasoning effort setting |
| `ITOPS_MODEL` | claude-sonnet-4-5 | Model allow-list check |

The run budget is enforced by the SDK. The app stores each completed run's `total_cost_usd`
and checks cumulative spend before the next turn. One in-flight run may complete before cost
is recorded. For strict multi-worker enforcement, use shared atomic budget reservations or
Managed Agents session budgets.

## Audit and privacy
JSONL records timestamp, user ID, event, tool name, session ID, run/session cost, turn count
and error flag. Prompt content, tool arguments and retrieved document bodies are not logged.
Protect SQLite, SDK transcript files and audit logs with filesystem ACLs and retention rules.

## Governance demo
```bash
python -m domain_agent.cli policy-demo --user guest
```
Expected: `allowed:false` and non-zero exit, without an API call.

## Production hardening
Replace demo user IDs with SSO; replace sample data with ACL-filtered connectors; use encrypted
shared transcript storage and a transactional spend service; add quotas, rate limits, retention,
PII redaction, monitoring and evaluation. The local SQLite registry is single-host reference code.
