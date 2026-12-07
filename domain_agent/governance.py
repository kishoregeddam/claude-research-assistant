"""Fail-closed user, model, and tool policy checks."""
from __future__ import annotations

from .config import Settings


class PolicyError(PermissionError):
    """Raised when a request violates configured governance policy."""


def authorize(user_id: str, model: str, settings: Settings) -> None:
    if not user_id or user_id not in settings.allowed_users:
        raise PolicyError("User is not on the approved user allow-list.")
    if model not in settings.allowed_models:
        raise PolicyError(f"Model '{model}' is not approved by policy.")


def authorize_tool(tool_name: str) -> None:
    allowed = {"search_research_sources", "summarize_research_findings"}
    if tool_name not in allowed:
        raise PolicyError(f"Tool '{tool_name}' is not approved by policy.")
