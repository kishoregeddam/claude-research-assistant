# Sample queries

These are prompts to exercise the tools; they are not claimed live outputs.

## Public web research
```bash
claude-research ask "Compare recent advances in long-context language models using primary sources."
```
Expected: invoke `web_search`, cite URLs, return structured JSON.

## Internal knowledge lookup
```bash
claude-research ask "What do our internal notes say about retrieval evaluation?"
```
Expected: invoke `knowledge_lookup` on files in `data/knowledge/`.

## SQLite query
```bash
claude-research ask "List research sources in the local database."
```
Expected: invoke `database_query` with read-only SQL.

## Extended thinking
```bash
claude-research ask --complex "Compare graph, vector, and hybrid retrieval for a regulated enterprise system."
```
Expected: enable manual thinking and return an evidence-based JSON answer.
