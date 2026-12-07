# Cost analysis report

No live usage is included because the application has not been run with the user's Anthropic credentials.

## Formula
The application records all Claude turns' usage and estimates:
- uncached input tokens × configured input rate
- output tokens × configured output rate
- cache creation tokens × configured cache-write rate
- cache read tokens × configured cache-read rate

Rates are USD per million tokens. Configure current model-specific values in `.env`.
Zero defaults intentionally avoid presenting stale pricing as current.

## Aggregate report
Run `claude-research metrics` for request count, token totals, cache read tokens, cache-hit
ratio, and estimated cost from `data/metrics.jsonl`.

## Measurement checklist
- [ ] Set model-specific rates from current official pricing.
- [ ] Run a cold request and record cache creation tokens.
- [ ] Repeat an identical stable-prefix request within cache TTL.
- [ ] Verify cache-read tokens are non-zero.
- [ ] Run representative normal and complex research queries.
- [ ] Compare estimates against Anthropic Console billing.

The brief's 70% cache-hit target is a validation goal, not a fabricated benchmark.
