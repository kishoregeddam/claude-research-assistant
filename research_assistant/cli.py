from __future__ import annotations
import argparse,json
from .agent import ClaudeResearchAssistant
from .config import Settings
from .metrics import aggregate_metrics

def main():
    parser=argparse.ArgumentParser(description="Claude-powered research assistant")
    sub=parser.add_subparsers(dest="command",required=True)
    ask=sub.add_parser("ask",help="Ask a research question")
    ask.add_argument("question",help="Research question")
    ask.add_argument("--complex",action="store_true",help="Enable extended thinking")
    sub.add_parser("metrics",help="Show aggregate token/cache/cost metrics")
    args=parser.parse_args(); settings=Settings.from_env()
    if args.command=="metrics":
        print(json.dumps(aggregate_metrics(settings.metrics_path),indent=2)); return
    result=ClaudeResearchAssistant(settings).ask(args.question,complex_query=args.complex)
    print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=="__main__": main()
