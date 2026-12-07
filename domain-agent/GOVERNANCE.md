# Governance and spend controls

## Identity and user checks
`APPROVED_USERS` is a demo allow-list. Each run checks the supplied user ID before API access;
session IDs are bound to their creator in SQLite. Production must replace caller-supplied IDs
with verified SSO subject/group claims.

## Model and tool restrictions
- `ITOPS_MODEL` must exactly match `ALLOWED_MODELS`.
- `tools=[]` removes the SDK's built-in toolset from this agent.
- The only tools exposed are the two in-process MCP tools registered by `mcp_servers`.
- `ALLOWED_TOOLS` names the exact MCP tools that may run without a permission prompt.
- `DISALLOWED_TOOLS` explicitly denies shell, filesystem and public web tools as defense in depth.
- `strict_mcp_config=True` ignores other project/user MCP servers.
- `PreToolUse` independently denies any unexpected tool name; `PostToolUse` audits successful tool-result lifecycle events.
- Both custom tools are read-only; no production remediation capability exists.

Important SDK distinction: `allowed_tools` pre-approves listed tools; it is not itself the tool-discovery filter. The agent sets `tools=[]` to avoid loading built-in tools and only registers the named MCP server. Review SDK permission semantics on upgrades.

## Spend controls

| Setting | Default | Enforcement |
|---|---:|---|
| `MAX_TURNS_PER_RUN` | 8 | SDK turn ceiling |
| `MAX_BUDGET_USD_PER_RUN` | $0.10 | SDK `max_budget_usd` run ceiling |
| `MAX_SESSION_SPEND_USD` | $0.50 | Application checks cumulative spend before resumed run |
| `THINKING_EFFORT` | medium | Reasoning effort setting |
| `ITOPS_MODEL` | sonnet | Model allow-list check |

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
