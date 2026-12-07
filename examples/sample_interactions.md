# Sample Interactions

The examples use the synthetic fixture in `data/knowledge/sample_retrieval_notes.md`. Outputs below are illustrative; model wording may vary. The fixture is not a published study or benchmark.

## 1. Multi-tool research request
**User:** Compare sparse, dense, and hybrid retrieval in the local research notes.

**Agent workflow:** `search_research_sources(query="sparse dense hybrid retrieval")` → `summarize_research_findings(topic=..., findings=[...], caveats=[...])` → answer with source filename and line references.

**Illustrative output:**

> **Sparse retrieval** matches exact terms and may work well when query wording overlaps with corpus vocabulary. **Dense retrieval** uses embeddings to find semantically related passages even when wording differs. **Hybrid retrieval** combines both candidate sets, but ranking and fusion must be evaluated for the target corpus. The fixture recommends using held-out queries and task-relevant metrics such as Recall@k and nDCG@k. **Caveat:** this synthetic fixture does not establish that one method universally outperforms another. [Source: `sample_retrieval_notes.md`, lines 5–9]

## 2. Multi-turn session
**Turn 1:** In session `retrieval-review`, summarize the main retrieval approaches.

**Turn 2:** In the same session, compare hybrid retrieval with the sparse approach you just described.

The CLI resumes the same SDK session ID from SQLite, preserving conversation context across process restarts.

## 3. Governance denial
**User:** Run with `--user external-user` when `external-user` is not in `ALLOWED_USERS`.

**Expected output:**

```text
PolicyError: User is not on the approved user allow-list.
```

The SDK is not invoked.

## 4. Spend and token denial
After persisted session spend reaches `SESSION_BUDGET_USD`, or cumulative token use reaches `MAX_SESSION_TOKENS`, a further invocation is rejected before the SDK call.
