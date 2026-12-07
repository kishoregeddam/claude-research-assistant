# Custom tool catalogue

The agent registers two in-process MCP tools with `create_sdk_mcp_server(name="itops")`.

## `mcp__itops__search_runbooks`
- **Purpose:** Search approved IT operations Markdown runbooks.
- **Typed input:** `{"query": "string"}`
- **Returns:** Up to four matching runbooks, relevance score and excerpt.
- **Use:** Symptoms, troubleshooting and approved procedures.
- **Boundary:** Read-only local fixture. Production connector must enforce document ACLs before returning excerpts.

## `mcp__itops__lookup_service_status`
- **Purpose:** Retrieve authoritative service status, impact, owner, severity and escalation contact.
- **Typed input:** `{"service_name": "string"}`
- **Returns:** One matching service record or a structured not-found result.
- **Use:** Status, ownership and escalation questions.
- **Boundary:** Read-only catalogue lookup; no operational mutation.

## Tool governance
Exact names are in `ALLOWED_TOOLS`. Shell, filesystem and public web tools are explicitly disallowed.
`strict_mcp_config=True` limits the configured MCP servers. A `PreToolUse` hook independently
rejects any tool name outside the allow-list and writes an audit event.
