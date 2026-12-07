from dataclasses import dataclass
from .config import Settings

class PolicyDenied(PermissionError):
    pass

@dataclass(frozen=True)
class Policy:
    settings: Settings

    def authorize_user(self, user_id: str) -> None:
        if not user_id or user_id.lower() not in self.settings.approved_users:
            raise PolicyDenied(f"User '{user_id}' is not approved for the IT Operations Agent.")

    def authorize_model(self, model: str) -> None:
        if model not in self.settings.allowed_models:
            raise PolicyDenied(f"Model '{model}' is not in ALLOWED_MODELS.")

    def authorize_tool(self, tool_name: str) -> None:
        if tool_name not in self.settings.allowed_tools or tool_name in self.settings.disallowed_tools:
            raise PolicyDenied(f"Tool '{tool_name}' is not approved by policy.")
