from __future__ import annotations
import argparse
import json
from .agent import run_agent_sync


def main() -> None:
    parser = argparse.ArgumentParser(description="Domain-specific Claude research agent")
    parser.add_argument("prompt", help="Research question")
    parser.add_argument("--session", default="demo-session", help="Persistent session key")
    parser.add_argument("--user", default="local-demo", help="Approved user identifier")
    args = parser.parse_args()
    result = run_agent_sync(args.prompt, args.session, args.user)
    print(result["answer"])
    print("\n--- usage metrics ---")
    print(json.dumps(result["metrics"], indent=2))

if __name__ == "__main__":
    main()
