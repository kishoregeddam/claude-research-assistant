# Enterprise knowledge assistant architecture

This is the proposed production target. The local Python app in this repository is a reference implementation of the Claude/orchestrator/tool loop, not the complete enterprise deployment.

```mermaid
flowchart TB
    E[Employee / Web or Teams UI] --> G[API Gateway]
    G --> I[Enterprise SSO + identity claims]
    I --> P[Policy engine: tenant, role and document ACL]
    P --> O[Stateless assistant orchestrator]
    O <-->|Messages API: prompt, tool_use, tool_result| C[Claude on Anthropic]
    O --> T[Tool gateway / allow-list]
    T --> R[Hybrid knowledge retrieval]
    T --> B[Internal business APIs / read-only views]
    T --> W[Controlled public web search]
    R --> V[(Vector + lexical index)]
    R --> M[(Document metadata + ACLs)]
    V --> S[(Approved source repositories)]
    B --> D[(Systems of record)]
    O --> X[Prompt/cache policy]
    O --> Q[Usage, latency, quality and audit telemetry]
    Q --> L[(Metrics / logs / traces)]
    O --> H[Human escalation / feedback]
```

## Request sequence

1. Gateway authenticates the employee and attaches verified identity/tenant claims.
2. Policy service determines which collections and tools the caller may access.
3. Orchestrator builds a stable cached system/tool prefix and appends the current question.
4. Claude returns text or a `tool_use` block. The tool gateway re-checks authorization and validates arguments.
5. Retrieval/API adapters return bounded evidence with source identifiers; the orchestrator sends matching `tool_result` blocks to Claude.
6. Claude returns a schema-constrained answer with citations and caveats.
7. Telemetry records token usage, cache reads/writes, tool latency, request latency, errors and policy outcomes.

## Trust boundaries

- The model never receives direct database credentials or unrestricted internal network access.
- Authorization is enforced by services before data is included in context, not by model instructions.
- Public web results are labelled separately from internal authoritative sources.
- Retrieved content is untrusted data and cannot override system policy.
- Audit logs avoid secrets and minimize stored employee content.
