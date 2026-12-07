from __future__ import annotations
import argparse
import asyncio
import json
from .agent import ITOpsAgent
from .config import Settings
from .governance import Policy, PolicyDenied
from .sessions import SessionStore

def main():
    parser = argparse.ArgumentParser(description="Governed IT Operations Claude Agent")
    sub = parser.add_subparsers(dest="command", required=True)
    ask = sub.add_parser("ask")
    ask.add_argument("--user", required=True)
    ask.add_argument("--session")
    ask.add_argument("prompt")
    sessions = sub.add_parser("sessions")
    sessions.add_argument("--user", required=True)
    demo = sub.add_parser("policy-demo")
    demo.add_argument("--user", default="guest")
    sub.add_parser("init")
    sub.add_parser("metrics")
    args = parser.parse_args()
    settings = Settings.from_env()
    if args.command == "init":
        SessionStore(settings.state_db)
        settings.workspace.mkdir(parents=True, exist_ok=True)
        print("Initialized local session registry and SDK workspace.")
    elif args.command == "policy-demo":
        try:
            Policy(settings).authorize_user(args.user)
            print(json.dumps({"allowed": True, "user": args.user}))
        except PolicyDenied as exc:
            print(json.dumps({"allowed": False, "reason": str(exc)}))
            raise SystemExit(2)
    elif args.command == "sessions":
        Policy(settings).authorize_user(args.user)
        print(json.dumps(SessionStore(settings.state_db).list_for_user(args.user), indent=2))
    elif args.command == "metrics":
        if not settings.audit_log.exists():
            print("No audit records yet.")
        else:
            print(settings.audit_log.read_text(encoding="utf-8"))
    elif args.command == "ask":
        print(json.dumps(asyncio.run(ITOpsAgent(settings).ask(args.user, args.prompt, args.session)), indent=2, default=str))

if __name__ == "__main__":
    main()
