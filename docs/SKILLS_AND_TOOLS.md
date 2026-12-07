# Skill and Tool Reference

## Custom tools

### `search_research_sources`
Typed JSON input: `{query: string, limit?: integer (1..8)}`. Searches Markdown and text files in `data/knowledge/`, returning filename, line number, and matching passage. No arbitrary filesystem access is exposed to the model.

### `summarize_research_findings`
Typed JSON input: `{topic: string, findings: string[], caveats?: string[]}`. Returns a structured evidence brief payload. It does not browse or independently verify claims.

Both tools are registered using the Claude Agent SDK `@tool` decorator and `create_sdk_mcp_server`.

## Reusable skill
`skills/research-brief/SKILL.md` documents the evidence-to-brief workflow. `domain_agent.skill.build_research_brief` is the importable, SDK-independent Python implementation.

## Session lifecycle
A caller supplies a stable `--session` key. SQLite maps it to the Claude SDK `session_id`, then the next invocation resumes the SDK session. The same SQLite row stores cumulative token counts and spend. Use a random, tenant-scoped key in real deployments; do not expose another user's session key.
