"""Typed research tools exposed to Claude through an in-process MCP server."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from claude_agent_sdk import tool, create_sdk_mcp_server

KNOWLEDGE_DIR = Path("data/knowledge")


@tool(
    "search_research_sources",
    "Search the local research knowledge base for relevant passages. Use this before making claims about the supplied corpus.",
    {"type": "object", "properties": {"query": {"type": "string", "description": "Research topic or keywords"}, "limit": {"type": "integer", "minimum": 1, "maximum": 8}}, "required": ["query"], "additionalProperties": False},
)
async def search_research_sources(args: dict[str, Any]) -> dict[str, Any]:
    query = str(args["query"]).strip().lower()
    limit = max(1, min(int(args.get("limit", 5)), 8))
    if not query:
        return {"content": [{"type": "text", "text": "Query must not be empty."}], "isError": True}
    terms = set(query.split())
    matches: list[dict[str, str]] = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")) + sorted(KNOWLEDGE_DIR.glob("*.txt")):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for index, line in enumerate(lines, 1):
            if terms.intersection(set(line.lower().split())):
                matches.append({"source": path.name, "line": str(index), "text": line[:1200]})
                if len(matches) >= limit:
                    break
        if len(matches) >= limit:
            break
    return {"content": [{"type": "text", "text": json.dumps({"query": query, "matches": matches}, ensure_ascii=False)}]}


@tool(
    "summarize_research_findings",
    "Create a structured evidence brief from supplied research notes. This tool does not browse the internet or verify external facts.",
    {"type": "object", "properties": {"topic": {"type": "string"}, "findings": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 12}, "caveats": {"type": "array", "items": {"type": "string"}, "maxItems": 8}}, "required": ["topic", "findings"], "additionalProperties": False},
)
async def summarize_research_findings(args: dict[str, Any]) -> dict[str, Any]:
    topic = str(args["topic"]).strip()
    findings = [str(x).strip() for x in args["findings"] if str(x).strip()]
    caveats = [str(x).strip() for x in args.get("caveats", []) if str(x).strip()]
    payload = {"topic": topic, "evidence_points": findings, "caveats": caveats, "evidence_count": len(findings)}
    return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}


def build_mcp_server():
    return create_sdk_mcp_server(
        name="research-tools",
        version="1.0.0",
        tools=[search_research_sources, summarize_research_findings],
    )
