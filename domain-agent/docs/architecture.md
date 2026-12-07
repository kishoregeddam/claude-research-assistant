# System architecture

```mermaid
flowchart TB
    U[Employee / Service desk] --> UI[CLI or enterprise chat UI]
    UI --> G[Governance: user + model policy]
    G --> A[IT Operations Agent]
    A <-->|Claude Agent SDK session and tool loop| C[Claude]
    A --> P[Spend policy + session registry]
    A --> H[PreToolUse audit hook]
    A --> MCP[In-process MCP tool server]
    MCP --> T1[search_runbooks]
    MCP --> T2[lookup_service_status]
    T1 --> R[(Approved IT runbooks)]
    T2 --> S[(Service catalogue)]
    P --> DB[(SQLite session + cumulative spend)]
    H --> L[(JSONL audit log)]
    A --> O[Answer + evidence summary]
    O --> U
```

## Request lifecycle
1. Gateway/CLI receives prompt, user identity and optional SDK session ID.
2. Policy validates user and model.
3. If resuming, SQLite verifies ownership and cumulative spend.
4. App creates `ClaudeSDKClient` with the custom MCP server, allow/deny lists, hook, max turns and per-run budget.
5. Claude invokes one or both domain tools; hook audits and validates each invocation.
6. SDK manages the agent/tool loop and returns ResultMessage with session ID, usage and cost.
7. App persists session spend and returns answer and usage metadata.

## Persistence
SDK transcript files live under configured `cwd`; SQLite stores SDK session ID, owner and
cumulative cost. Resumption requires the same workspace and registry. Production multi-node
deployments need durable encrypted shared transcript storage or a supported centralized session service.
