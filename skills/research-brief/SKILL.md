# Research Brief Skill

Reusable workflow for turning evidence notes into a concise, auditable research brief.

## Inputs
- `topic`: non-empty research question or subject
- `findings`: one or more evidence statements
- `caveats`: optional limitations, conflicting evidence, or open questions

## Workflow
1. Search the approved research corpus with `search_research_sources`.
2. Preserve source filenames and line references alongside extracted claims.
3. Separate observed evidence, interpretation, and unknowns.
4. Call `summarize_research_findings` with the topic, findings, and caveats.
5. Present a Markdown brief with findings and caveats; never invent citations.

## Reuse
The pure Python implementation is `domain_agent.skill.build_research_brief`. It has no Claude SDK dependency and can be imported by another application.
