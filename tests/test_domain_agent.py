from domain_agent.config import Settings
from domain_agent.governance import PolicyError, authorize, authorize_tool
from domain_agent.skill import build_research_brief
from domain_agent.sessions import SessionStore
import pytest


def settings(tmp_path):
    return Settings(model="claude-sonnet-4-5", allowed_models=("claude-sonnet-4-5",), allowed_users=("local-demo",), run_budget_usd=0.2, session_budget_usd=1.0, max_turns=4, max_thinking_tokens=512, max_session_tokens=1000, database_path=str(tmp_path / "sessions.sqlite3"))


def test_governance_allows_approved_identity_and_model(tmp_path):
    authorize("local-demo", "claude-sonnet-4-5", settings(tmp_path))


def test_governance_blocks_unapproved_user_and_model(tmp_path):
    with pytest.raises(PolicyError):
        authorize("intruder", "claude-sonnet-4-5", settings(tmp_path))
    with pytest.raises(PolicyError):
        authorize("local-demo", "unapproved-model", settings(tmp_path))


def test_tool_allowlist_blocks_unapproved_tool():
    authorize_tool("search_research_sources")
    with pytest.raises(PolicyError):
        authorize_tool("Bash")


def test_reusable_skill_renders_brief():
    brief = build_research_brief("RAG", ["Hybrid retrieval combines sparse and dense search."], ["Corpus is limited."])
    assert "# Research brief: RAG" in brief.render_markdown()
    assert "Corpus is limited." in brief.render_markdown()


def test_session_store_persists_session_and_accumulates_usage(tmp_path):
    store = SessionStore(str(tmp_path / "sessions.sqlite3"))
    store.save("s1", "sdk-123", 0.05, 100, 40)
    store.save("s1", "sdk-123", 0.03, 50, 20)
    row = store.get("s1")
    assert row["sdk_session_id"] == "sdk-123"
    assert row["cost"] == pytest.approx(0.08)
    assert row["input_tokens"] == 150
    assert row["output_tokens"] == 60
