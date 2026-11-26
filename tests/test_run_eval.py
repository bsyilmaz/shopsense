import pandas as pd
import pytest

from src.eval.run_eval import evaluate, summarize
from src.retrieval.base import Result


class Fake:
    def search(self, query, k=10):
        return [Result(f"p{i}", -float(i)) for i in range(50)][:k]


def test_recall50_and_mrr_uses_top10():
    queries = pd.DataFrame({"query_id": [1], "query": ["q"]})
    s = summarize(evaluate(Fake(), queries, {1: {"p20": 3}}))
    assert s["Recall@10"] == 0 and s["Recall@50"] == 1 and s["MRR"] == 0


def test_median_and_p95_latency():
    pq = pd.DataFrame({"query_id": range(101), "MRR": 1.0, "latency_ms": range(101)})
    s = summarize(pq)
    assert s["median_latency_ms"] == pytest.approx(50)
    assert s["p95_latency_ms"] == pytest.approx(95)
