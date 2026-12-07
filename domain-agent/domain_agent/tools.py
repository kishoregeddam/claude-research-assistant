from __future__ import annotations
import json
import os
import re
from pathlib import Path
from typing import Any
from claude_agent_sdk import tool, create_sdk_mcp_server

ROOT = Path(__file__).resolve().parents[1]

@tool("search_runbooks", "Search approved IT operations runbooks for symptoms, diagnostics and escalation guidance.", {"query": str})
async def search_runbooks(args: dict[str, Any]) -> dict[str, Any]:
    query = args["query"].lower()
    terms = [t for t in re.findall(r"\w+", query) if len(t) > 2]
    root = Path(os.getenv("RUNBOOK_DIR", str(ROOT / "data" / "runbooks")))
    hits = []
    for path in sorted(root.glob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        score = sum(text.lower().count(term) for term in terms)
        if score:
            hits.append({"runbook": path.stem, "score": score, "excerpt": text[:1800]})
    hits.sort(key=lambda item: item["score"], reverse=True)
    return {"content": [{"type": "text", "text": json.dumps({"query": query, "results": hits[:4]})}]}

@tool("lookup_service_status", "Look up a service's owner, operational status, impact and escalation contact in the approved service catalogue.", {"service_name": str})
async def lookup_service_status(args: dict[str, Any]) -> dict[str, Any]:
    catalogue = Path(os.getenv("SERVICE_CATALOG", str(ROOT / "data" / "services.json")))
    data = json.loads(catalogue.read_text(encoding="utf-8"))
    query = args["service_name"].strip().lower()
    matches = [s for s in data["services"] if query in s["name"].lower() or query in [a.lower() for a in s.get("aliases", [])]]
    result = matches[0] if matches else {"error": "Service not found in the approved catalogue.", "service_name": args["service_name"]}
    return {"content": [{"type": "text", "text": json.dumps(result)}]}

def build_tool_server():
    return create_sdk_mcp_server(name="itops", version="1.0.0", tools=[search_runbooks, lookup_service_status])
