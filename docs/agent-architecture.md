# Claude Agent SDK Architecture

```mermaid
flowchart TD
    U[Caller / CLI] --> G[Governance preflight\nuser + model allow-list]
    G --> S[SQLite session + spend lookup]
    S --> A[Claude Agent SDK runtime\nresume SDK session ID\nmax turns + max budget]
    A <--> C[Claude model]
    A --> H[PreToolUse policy hook]
    H --> M[MCP tool server: research_tools]
    M --> T1[search_research_sources\nTyped JSON schema]
    M --> T2[summarize_research_findings\nTyped JSON schema]
    T1 --> K[(Approved Markdown / TXT corpus)]
    T2 --> R[Structured evidence brief]
    K --> M
    R --> M
    A --> O[Result message + SDK usage]
    O --> P[SQLite cumulative tokens / spend]
    O --> J[data/usage.jsonl]
    P --> S
```

## Request sequence

1. The caller supplies a prompt, stable session key, and demo user ID.
2. Governance rejects unknown users or models before invoking Claude.
3. SQLite retrieves the SDK session ID, cumulative token totals, and spend; requests at a configured session cap are rejected.
4. The Agent SDK runs with a restricted tool list, explicit disallowed built-ins, `max_turns`, `max_budget_usd`, and a thinking-token budget.
5. `PreToolUse` independently checks tool names. Only the two research MCP tools are allowed.
6. The SDK returns a result message and usage/cost metadata. The application persists the SDK session ID and adds usage to SQLite and JSONL.

The diagram describes the implemented local reference application. Production deployment should add authenticated identity, tenant isolation, encrypted storage, retention, and centralized audit telemetry.
