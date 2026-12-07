# Cost and performance summary

## Measurement status

This repository is a reference implementation. It has not been run against an enterprise workload or an Anthropic API key as part of this architecture review. Therefore, this document distinguishes implemented instrumentation from production targets; it does not report fabricated latency, cache-hit, quality or dollar-per-request results.

## Summary table

| Metric / cost driver | What to measure | Optimization / control | Status |
|---|---|---|---|
| Input tokens | Uncached input, cache-write and cache-read tokens per request | Retrieve only top-k authorized passages; deduplicate; cap context; reuse stable prompt prefix | Token usage aggregation implemented |
| Output tokens | Output tokens per answer and per tool round | Concise answer schema, max-token limits, avoid unnecessary repetition | Recorded from API usage |
| Thinking | Thinking-enabled request share and output-token delta | Enable only for complex reasoning; tune model-supported thinking mode/budget | Manual thinking path in reference app; tune per selected model |
| Prompt cache | Cache reads / (cache reads + cache writes) | Keep tools/system stable; warm repeated prefixes; check cache minimum length and TTL | Usage fields recorded; not benchmarked |
| Tool latency | P50/P95 by tool, errors and retries | Parallelize independent reads; bound result size; cache safe repeated lookups | Tool events logged; latency histograms are future work |
| End-to-end latency | P50/P95 from gateway to final answer | Stream responses, reduce tool hops, route simple requests to faster/cheaper model | Not measured |
| Answer quality | Citation validity, groundedness, retrieval recall, abstention and employee rating | Golden evaluation set, human review, regression tests | Evaluation harness is future work |
| Model cost | Input + output + cache write + cache read charges | Model routing, prompt compression, bounded thinking/output | Configurable estimator; current prices must be entered |
| Serving cost | Compute, search/index, storage, network and observability per request | Autoscale workers, right-size indexes, retention limits, quotas | Production deployment not included |

## Cost formula

For one model request, estimate:

`(input_tokens × input_rate + output_tokens × output_rate + cache_write_tokens × cache_write_rate + cache_read_tokens × cache_read_rate) / 1,000,000`

Use the rates for the exact model and cache TTL from the current [Anthropic pricing documentation](https://platform.claude.com/docs/en/about-claude/pricing). Add web-search provider, retrieval/index, storage, network and compute costs to calculate total cost per employee request.

The CLI aggregates token counts across model turns and can estimate cost after `PRICE_*_PER_MTOK` values are configured in `.env`. Defaults are zero intentionally; a zero estimate is not evidence of free usage.

## Pilot measurement plan

1. Choose representative easy, medium and complex employee questions.
2. Record at least cold and repeated-prefix runs, including model ID, prompt version, cache usage, tool calls and end-to-end latency.
3. Run load tests at expected concurrency; report P50/P95/P99 and error rate.
4. Evaluate retrieval recall, citation correctness, groundedness and permission-denial behavior.
5. Compare estimated token cost with Anthropic billing and include infrastructure/tool costs.
6. Set numeric SLOs and budget thresholds only after this baseline.
