# Sample Retrieval Notes (Synthetic Fixture)

This is a synthetic fixture for demonstrating the research agent. It is not a published study or benchmark result.

- Sparse retrieval matches exact terms and may perform well when query wording overlaps with document vocabulary.
- Dense retrieval uses embeddings to retrieve semantically related passages even when wording differs.
- Hybrid retrieval combines sparse and dense candidate sets; ranking and fusion choices should be evaluated on the target corpus.
- Retrieval quality should be measured with a held-out query set and task-relevant metrics such as Recall@k and nDCG@k.
- The best retrieval configuration depends on corpus characteristics, latency constraints, and the cost of missed relevant evidence.
