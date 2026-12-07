# Architecture decision rationale

| Decision | Rationale | Trade-off / control |
|---|---|---|
| Direct Messages API via Anthropic Python client | Gives the team control of the tool loop, identity checks, routing, retries, observability and user experience. Fits the assessment's explicit Messages API focus. | More orchestration code to own than a managed agent runtime. The linked Claude Code/Agent SDK is a higher-level alternative and can be evaluated for long-running coding/agent workflows. |
| Application-owned tool execution | Keeps business access deterministic and auditable; Claude proposes a tool call but the service validates and executes it. | Every tool needs a schema, handler, timeout, tests and permission checks. |
| Hybrid internal retrieval | Lexical search handles exact policy terms and identifiers; vector retrieval improves semantic recall. Metadata/ACL filtering preserves source permissions. | Requires indexing, freshness pipelines, evaluation and ACL synchronization. |
| Narrow internal APIs and read-only views | Return authoritative facts with minimal exposure; avoid giving the model broad database/network privileges. | More connector work; schemas and contracts must be versioned. |
| Optional controlled web search | Useful for external context without mixing it silently with internal truth. | Adds latency and untrusted prompt-injection surface; domain policy and source labelling required. |
| Thinking escalation | Reserves higher reasoning effort for complex synthesis, ambiguity and multi-step analysis. | More output-token use and latency; monitor quality uplift against incremental cost. |
| Stable-prefix prompt caching | Reuses common system instructions and tool definitions across similar requests. | Only identical, sufficiently long prefixes cache; TTL and model-specific minimums apply. Verify usage fields. |
| JSON-schema final responses | Makes the response predictable for UI rendering, analytics and downstream workflows. | Schema changes can affect grammar compilation/cache behavior; version and test schemas. |
| Stateless workers + shared state | Enables horizontal scaling and simple replacement of failed workers. | Conversation state, quotas, indexes and telemetry must live in shared services. |
| SSO + policy-enforced retrieval | Prevents unauthorized documents from reaching the model context; authorization is independent of model behavior. | Requires identity integration and continuous ACL synchronization. |
| Token/cost/latency telemetry | Makes model selection, cache tuning and cost controls evidence-based. | Telemetry has storage/privacy costs; minimize and redact content. |
