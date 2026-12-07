"""Claude Agent SDK orchestration with governance, session resume, and spend caps."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookMatcher,
    ResultMessage,
    TextBlock,
)

from .config import Settings
from .governance import authorize, authorize_tool
from .sessions import SessionStore
from .tools import build_mcp_server

SYSTEM_PROMPT = """You are a careful domain-specific research assistant. Use search_research_sources to inspect the local corpus and summarize_research_findings to structure evidence. Distinguish sourced evidence from inference, cite source filenames and line numbers when provided, state uncertainty, and never fabricate citations. Do not execute shell commands, access arbitrary files, or use tools outside the approved research MCP server."""


def _usage(result: ResultMessage) -> tuple[int, int, float]:
    usage = result.usage or {}
    input_tokens = int(usage.get("input_tokens", 0))
    output_tokens = int(usage.get("output_tokens", 0))
    cost = float(result.total_cost_usd or 0.0)
    return input_tokens, output_tokens, cost


async def run_agent(
    prompt: str,
    session_key: str,
    user_id: str = "local-demo",
    settings: Settings | None = None,
) -> dict[str, Any]:
    settings = settings or Settings.from_env()
    authorize(user_id, settings.model, settings)
    if not prompt.strip() or not session_key.strip():
        raise ValueError("Prompt and session key are required.")

    store = SessionStore(settings.database_path)
    prior = store.get(session_key)
    if prior["cost"] >= settings.session_budget_usd:
        raise PermissionError("Session spend limit reached.")
    prior_tokens = prior["input_tokens"] + prior["output_tokens"]
    remaining_tokens = settings.max_session_tokens - prior_tokens
    if remaining_tokens <= 0:
        raise PermissionError("Session token limit reached.")
    run_budget = min(settings.run_budget_usd, settings.session_budget_usd - prior["cost"])

    async def pre_tool(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
        tool_name = str(input_data.get("tool_name", ""))
        try:
            authorize_tool(tool_name.split("__")[-1])
        except PermissionError as exc:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": str(exc),
                }
            }
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}

    async def post_tool(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
        # Result messages are persisted below; this hook is an extension point for audit sinks.
        return {}

    options = ClaudeAgentOptions(
        model=settings.model,
        system_prompt=SYSTEM_PROMPT,
        tools=[],
        max_turns=settings.max_turns,
        max_budget_usd=run_budget,
        task_budget={"total": remaining_tokens},
        allowed_tools=[
            "mcp__research_tools__search_research_sources",
            "mcp__research_tools__summarize_research_findings",
        ],
        disallowed_tools=["Bash", "Write", "Edit", "Read", "WebFetch", "WebSearch"],
        permission_mode="default",
        mcp_servers={"research_tools": build_mcp_server()},
        hooks={
            "PreToolUse": [HookMatcher(matcher=None, hooks=[pre_tool])],
            "PostToolUse": [HookMatcher(matcher=None, hooks=[post_tool])],
        },
        thinking={"type": "enabled", "budget_tokens": min(settings.max_thinking_tokens, 1024)},
        resume=prior["sdk_session_id"] if prior["sdk_session_id"] else None,
    )

    answer_parts: list[str] = []
    sdk_session_id = prior["sdk_session_id"]
    input_tokens = output_tokens = 0
    run_cost = 0.0
    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        answer_parts.append(block.text)
            if isinstance(message, ResultMessage):
                sdk_session_id = message.session_id
                input_tokens, output_tokens, run_cost = _usage(message)
                if message.is_error:
                    raise RuntimeError(f"Claude Agent SDK run failed: {message.subtype}; {message.errors or []}")

    if run_cost > run_budget + 1e-9:
        raise RuntimeError("SDK-reported run cost exceeded the configured budget; inspect provider billing and telemetry.")
    store.save(session_key, sdk_session_id, run_cost, input_tokens, output_tokens)
    event = {
        "session_key": session_key,
        "sdk_session_id": sdk_session_id,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "run_cost_usd": run_cost,
        "session_cost_usd": prior["cost"] + run_cost,
        "session_tokens": prior_tokens + input_tokens + output_tokens,
        "model": settings.model,
    }
    Path("data").mkdir(exist_ok=True)
    with Path("data/usage.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event) + "\n")
    return {"answer": "\n".join(answer_parts), "metrics": event}


def run_agent_sync(prompt: str, session_key: str, user_id: str = "local-demo") -> dict[str, Any]:
    return asyncio.run(run_agent(prompt, session_key, user_id))
