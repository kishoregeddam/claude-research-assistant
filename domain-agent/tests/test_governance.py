import pytest
from domain_agent.config import Settings
from domain_agent.governance import Policy, PolicyDenied
from domain_agent.sessions import SessionStore

@pytest.fixture
def settings(tmp_path):
    return Settings(
        api_key="", model="claude-sonnet-4-5",
        allowed_models=frozenset({"claude-sonnet-4-5"}),
        approved_users=frozenset({"alice"}),
        allowed_tools=("mcp__itops__search_runbooks","mcp__itops__lookup_service_status"),
        disallowed_tools=("Bash","Write"), max_turns=8,
        max_budget_usd=0.1, max_session_spend_usd=0.5,
        thinking_effort="medium", state_db=tmp_path/"state.sqlite3",
        workspace=tmp_path/"sessions", runbook_dir=tmp_path/"runbooks",
        service_catalog=tmp_path/"services.json", audit_log=tmp_path/"audit.jsonl"
    )

def test_approved_user_allowed(settings):
    Policy(settings).authorize_user("alice")

def test_unapproved_user_blocked(settings):
    with pytest.raises(PolicyDenied):
        Policy(settings).authorize_user("guest")

def test_model_allowlist(settings):
    with pytest.raises(PolicyDenied):
        Policy(settings).authorize_model("other-model")

def test_tool_allowlist(settings):
    with pytest.raises(PolicyDenied):
        Policy(settings).authorize_tool("Bash")

def test_session_is_user_scoped(settings):
    store = SessionStore(settings.state_db)
    store.create("sdk-session-1", "alice")
    with pytest.raises(PermissionError):
        store.get("sdk-session-1", "bob")
