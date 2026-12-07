# Sample Interactions

These are representative expected interaction patterns; outputs are illustrative and should be regenerated against your own corpus and Anthropic account before claiming a live run.

## 1. Multi-tool research request
**User:** Compare the evidence on vector and hybrid retrieval in the local research notes.

**Agent workflow:** `search_research_sources(query="vector hybrid retrieval")` → `summarize_research_findings(topic=..., findings=[...], caveats=[...])` → answer with source filenames and line references.

**Expected response shape:** a concise comparison, evidence bullets, caveats, and explicit gaps where the knowledge base has no support.

## 2. Multi-turn session
**Turn 1:** In session `retrieval-review`, summarize the main retrieval approaches.

**Turn 2:** In the same session, compare the hybrid approach with the approach you just described.

The CLI resumes the same SDK session ID from SQLite, preserving conversation context across process restarts.

## 3. Governance denial
**User:** Run this with `--user external-user` when `external-user` is not in `ALLOWED_USERS`.

**Expected:** `PolicyError: User is not on the approved user allow-list.` The model is not invoked.

## 4. Spend denial
After the persisted session reaches `SESSION_BUDGET_USD`, a further invocation is rejected before the SDK call with `PermissionError: Session spend limit reached`.
