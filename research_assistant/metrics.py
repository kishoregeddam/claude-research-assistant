"""Append-only usage ledger and cost estimates."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

def usage_snapshot(usage: Any) -> dict[str,int]:
    get=lambda key:int(getattr(usage,key,0) or 0)
    return {k:get(k) for k in ("input_tokens","output_tokens","cache_creation_input_tokens","cache_read_input_tokens")}

def estimate_cost_usd(usage: dict[str,int], prices: dict[str,float]) -> float:
    total=(usage["input_tokens"]*prices["input"]+usage["output_tokens"]*prices["output"]+
           usage["cache_creation_input_tokens"]*prices["cache_write"]+
           usage["cache_read_input_tokens"]*prices["cache_read"])/1_000_000
    return round(total,8)

def append_metric(path: Path, record: dict[str,Any]) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a",encoding="utf-8") as handle: handle.write(json.dumps(record,ensure_ascii=False)+"\\n")

def aggregate_metrics(path: Path) -> dict[str,Any]:
    records=[]
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try: records.append(json.loads(line))
            except json.JSONDecodeError: continue
    totals={k:0 for k in ("input_tokens","output_tokens","cache_creation_input_tokens","cache_read_input_tokens")}
    for record in records:
        for key in totals: totals[key]+=int(record.get("usage",{}).get(key,0))
    written,read=totals["cache_creation_input_tokens"],totals["cache_read_input_tokens"]
    denom=written+read
    return {"requests":len(records),"usage_totals":totals,"cache_hit_rate":round(read/denom,4) if denom else 0.0,
            "tokens_cached":read,"estimated_cost_usd":round(sum(float(r.get("estimated_cost_usd",0)) for r in records),8),
            "cache_rate_definition":"cache_read_input_tokens / (cache_read_input_tokens + cache_creation_input_tokens)"}
