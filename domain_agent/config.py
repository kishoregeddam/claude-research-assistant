"""Environment-backed, fail-closed configuration."""
from __future__ import annotations
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    model: str
    allowed_models: tuple[str, ...]
    allowed_users: tuple[str, ...]
    run_budget_usd: float
    session_budget_usd: float
    max_turns: int
    max_thinking_tokens: int
    max_session_tokens: int
    database_path: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5"),
            allowed_models=tuple(x.strip() for x in os.getenv("ALLOWED_MODELS", "claude-sonnet-4-5").split(",") if x.strip()),
            allowed_users=tuple(x.strip() for x in os.getenv("ALLOWED_USERS", "local-demo").split(",") if x.strip()),
            run_budget_usd=float(os.getenv("RUN_BUDGET_USD", "0.20")),
            session_budget_usd=float(os.getenv("SESSION_BUDGET_USD", "1.00")),
            max_turns=int(os.getenv("MAX_TURNS", "8")),
            max_thinking_tokens=int(os.getenv("MAX_THINKING_TOKENS", "1024")),
            max_session_tokens=int(os.getenv("MAX_SESSION_TOKENS", "20000")),
            database_path=os.getenv("SESSION_DB", "data/agent_sessions.sqlite3"),
        )
