# Claude Solution Architecture Review

**Assessment:** Module 2 — The Anthropic Claude Platform  
**Design:** Enterprise AI knowledge assistant  
**Status:** Architecture proposal with a runnable Python reference implementation  
**Date:** 7 December 2026

## 1. Solution overview

The proposed solution gives employees a governed natural-language interface to approved enterprise knowledge: policies, technical documentation, project records and selected internal business systems. It uses Claude for language understanding and synthesis, while deterministic services perform identity checks, retrieval, authorization and data access. Every answer should be grounded in retrieved evidence, show source links, and state when evidence is missing or conflicting.

The repository contains a small runnable reference implementation of the core Claude interaction pattern. It is not, by itself, a production multi-tenant enterprise deployment: its local Markdown/SQLite adapters demonstrate tool integration, while enterprise identity, permission-aware indexing, durable telemetry and deployment infrastructure are production extensions described below.

## 2. Claude Messages API and agent flow

A stateless application service calls the Anthropic Messages API through the official Python client. It sends the system instructions, stable tool definitions and conversation messages. Claude may return text or `tool_use` blocks. The orchestrator validates each tool request, executes the relevant adapter, appends the original assistant blocks and matching `tool_result` blocks, and calls Claude again until the model completes or a configured turn limit is reached. This explicit loop provides control over permissions, retries, timeouts, audit records and cost limits. Final answers use a JSON schema for predictable downstream rendering; extended-thinking requests use a compatible response path and validate the final payload in application code.

## 3. Tools and enterprise data

Three capabilities cover the reference use cases:

- **Knowledge retrieval:** search approved internal content. Production should use hybrid lexical/vector retrieval, document freshness metadata, source attribution and ACL filters applied before passages enter the model context.
- **Internal system lookup:** narrow, read-only APIs or database views for authoritative employee, project or operational facts. Use allow-listed operations and parameterized queries; do not expose unrestricted SQL or broad credentials to the model.
- **Web search:** optional public research for questions that require external context. Keep it separate from internal retrieval, label public sources, and apply domain allow-lists where required.

The included prototype implements web search, local Markdown/TXT lookup and a read-only SQLite adapter. Production connectors should use service identities with least privilege, enforce user-level authorization at retrieval time, and return only the minimum relevant fields.

## 4. Reasoning, caching and reliability

**Extended thinking** is an escalation path, not the default. Enable it for multi-step analysis, conflicting evidence, complex comparisons or planning; use ordinary generation for simple lookup and summarization. Select the thinking mode supported by the deployed model, keep its budget below the output-token ceiling, and return conclusions rather than private reasoning traces.

**Prompt caching** should cover the stable prefix: tool schemas, system policy and reusable examples or reference instructions. Keep dynamic user queries and retrieved documents after that prefix. The implementation marks the stable system block for ephemeral caching. Cache effectiveness depends on a sufficiently long identical prefix, model-specific minimums and the cache lifetime; verify actual cache-write/read usage rather than assuming every marked prompt is cached. The default ephemeral lifetime is five minutes, so repeated traffic and stable prompt versions matter.

For reliability, add bounded tool rounds, per-tool timeouts, retries with backoff for transient failures, circuit breakers, request IDs, graceful fallback and human escalation for low-confidence or high-impact answers. Preserve the API response content blocks unchanged when continuing a tool conversation.

## 5. Security and scale

Place an API gateway in front of stateless orchestrator workers. Authenticate employees with enterprise SSO; pass verified identity and group claims to a policy service. Enforce row/document-level permissions before retrieval, isolate tenants, encrypt data in transit and at rest, store secrets in a managed vault, and redact sensitive fields from logs. Treat retrieved text and web pages as untrusted input to mitigate prompt injection. Record tool name, user/tenant, resource identifiers, policy decision, latency and request outcome in an auditable event stream without logging secrets or unnecessary content.

Scale workers horizontally behind the gateway. Use a shared vector/search index, metadata store, distributed cache and queue for long-running work. Apply per-user quotas, concurrency limits, model routing and graceful degradation. The local SQLite and file adapters in this repository are development examples, not substitutes for these production controls.

## 6. Cost and performance summary

| Area | Design control / measurement | Current status |
|---|---|---|
| Input tokens | Retrieve top-k passages, cap context, deduplicate and cache stable prefixes; record uncached, cache-write and cache-read tokens | Token ledger implemented; no live workload measured |
| Reasoning/output | Use standard generation by default; enable thinking only for complex tasks; cap output tokens | Configurable thinking budget and max tokens; requires workload tuning |
| Tool overhead | Bound tool rounds/results, parallelize independent read-only calls, cache stable lookups; measure tool P50/P95 | Tool-round limit and per-tool event logging; latency histograms are a production addition |
| Response latency | Track end-to-end and model/tool P50/P95; stream responses for interactive use | No production latency baseline |
| Cache efficiency | Track cache reads versus cache writes for repeated stable prefixes | Usage fields recorded; cache-hit performance not yet benchmarked |
| Quality | Evaluate groundedness, citation validity, retrieval recall, abstention and user feedback | Evaluation dataset and review process required |
| Cost per request | Sum model input/output and cache token charges plus search, storage and serving costs | Configurable price estimator; set current model rates and compare with billing |

Estimated model cost is calculated from actual token counts and the current model's published rates: uncached input + cache writes + cache reads + output. Add tool and infrastructure costs for a full unit-economics view. No dollar-per-query or latency result is claimed because no production traffic, billing export or benchmark run is included. Establish a representative pilot baseline before setting numeric SLOs.

## 7. Recommendation

Proceed with a staged rollout: (1) validate the reference tool loop and schema contracts; (2) integrate SSO and permission-aware enterprise retrieval; (3) run security, prompt-injection and answer-quality evaluations; (4) load-test representative traffic and tune model routing, caching and quotas; (5) launch to a limited employee cohort with audit and feedback monitoring. Promote to broad production only after access-control tests, quality thresholds, latency SLOs and cost budgets are met.

## References

- [Messages API and conversation/tool flow](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)
- [Messages API reference: tools and thinking](https://platform.claude.com/docs/en/api/messages/create)
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
- [Claude Code / Agent SDK reference in the assessment brief](https://docs.claude.com/en/docs/claude-code/sdk)
