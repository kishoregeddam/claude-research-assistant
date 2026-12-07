from __future__ import annotations
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str
    allowed_models: frozenset[str]
    approved_users: frozenset[str]
    allowed_tools: tuple[str, ...]
    disallowed_tools: tuple[str, ...]
    max_turns: int
    max_budget_usd: float
    max_session_spend_usd: float
    thinking_effort: str
    state_db: Path
    workspace: Path
    runbook_dir: Path
    service_catalog: Path
    audit_log: Path

    @classmethod
    def from_env(cls) -> "Settings":
        csv = lambda name, default: tuple(x.strip() for x in os.getenv(name, default).split(",") if x.strip())
        return cls(
            api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            model=os.getenv("ITOPS_MODEL", "claude-sonnet-4-5"),
            allowed_models=frozenset(csv("ALLOWED_MODELS", "claude-sonnet-4-5")),
            approved_users=frozenset(x.lower() for x in csv("APPROVED_USERS", "alice,bob,helpdesk")),
            allowed_tools=csv("ALLOWED_TOOLS", "mcp__itops__search_runbooks,mcp__itops__lookup_service_status"),
            disallowed_tools=csv("DISALLOWED_TOOLS", "Bash,Read,Write,Edit,Glob,Grep,WebSearch,WebFetch"),
            max_turns=int(os.getenv("MAX_TURNS_PER_RUN", "8")),
            max_budget_usd=float(os.getenv("MAX_BUDGET_USD_PER_RUN", "0.10")),
            max_session_spend_usd=float(os.getenv("MAX_SESSION_SPEND_USD", "0.50")),
            thinking_effort=os.getenv("THINKING_EFFORT", "medium"),
            state_db=Path(os.getenv("AGENT_STATE_DB", "data/agent_state.sqlite3")),
            workspace=Path(os.getenv("AGENT_WORKSPACE", "data/sdk_sessions")),
            runbook_dir=Path(os.getenv("RUNBOOK_DIR", "data/runbooks")),
            service_catalog=Path(os.getenv("SERVICE_CATALOG", "data/services.json")),
            audit_log=Path(os.getenv("AUDIT_LOG", "data/audit.jsonl")),
        )
