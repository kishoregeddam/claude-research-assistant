from research_assistant.metrics import estimate_cost_usd,aggregate_metrics,append_metric

def test_cost_estimation():
    usage={"input_tokens":100,"output_tokens":50,"cache_creation_input_tokens":20,"cache_read_input_tokens":30}
    prices={"input":1,"output":2,"cache_write":1.25,"cache_read":0.1}
    assert estimate_cost_usd(usage,prices)==0.000228

def test_aggregate_cache_rate(tmp_path):
    path=tmp_path/"metrics.jsonl"
    append_metric(path,{"usage":{"input_tokens":1,"output_tokens":2,"cache_creation_input_tokens":25,"cache_read_input_tokens":75},"estimated_cost_usd":0.01})
    result=aggregate_metrics(path)
    assert result["requests"]==1
    assert result["cache_hit_rate"]==0.75
    assert result["tokens_cached"]==75
