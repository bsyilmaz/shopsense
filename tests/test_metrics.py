import math

from src.eval.metrics import mrr, ndcg_at_k, recall_at_k

REL = {"a": 3, "b": 2, "c": 0, "d": 3}


def test_recall():
    assert recall_at_k(["a", "c", "d"], REL, 3) == 1.0
    assert recall_at_k(["c", "a"], REL, 2) == 0.5


def test_mrr():
    assert mrr(["c", "b", "a"], REL) == 1 / 3
    assert mrr(["c"], REL) == 0.0


def test_ndcg_perfect_and_worse():
    assert math.isclose(ndcg_at_k(["a", "d", "b", "c"], REL, 4), 1.0)
    assert ndcg_at_k(["c", "b", "a", "d"], REL, 4) < 1.0
