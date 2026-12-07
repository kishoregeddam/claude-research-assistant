# Design decisions

| Decision | Rationale | Trade-off |
|---|---|---|
| Claude Agent SDK, not raw Messages API | Lab explicitly requires Agent SDK; SDK supplies agent loop, tool dispatch, hooks and session resumption. | Requires bundled Claude Code runtime and understanding SDK permission behavior. |
| In-process MCP server | Typed Python tools, no separate server process. | Tool code runs inside agent process; isolate and restrict. |
| Empty built-in tool list (`tools=[]`) | Restricts the exposed built-in toolset to none; the agent can use only its configured in-process MCP tools. | Re-evaluate if future requirements need safe built-in tools. |
| IT operations domain | Employee support questions have defined evidence, ownership and escalation paths; safe boundaries are demonstrable. | Fixtures must be replaced by governed enterprise data. |
| Two read-only tools | Runbook search provides procedures; service lookup provides status, owner and severity. | No ticket creation or remediation; intentionally conservative. |
| Reusable triage skill | Repeats an incident workflow across prompts and agents. | Prompt guidance is not a security boundary. |
| SDK transcript + SQLite registry | SDK session ID resumes context; registry binds owner and tracks spend across process restarts. | Transcript local to workspace; SQLite is single-host reference. |
| Model/tool allow-lists + hooks | Prevent arbitrary model selection and restrict invocation with defense in depth. | Names and policy must be reviewed on SDK upgrades. |
| Run and session budgets | SDK caps each run; application checks cumulative session spend before next run. | One in-flight run may finish; shared atomic budget service needed for distributed use. |
| No automatic remediation | Avoids production-impacting changes and credential/access modifications. | Human operator follows existing change process. |
