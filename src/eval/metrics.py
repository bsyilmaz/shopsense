"""Ranking metrics. Owner: Mehmet Emin.

`ranked` is the list of product_ids returned by a retriever, best first.
`relevance` maps product_id -> graded label (3=Exact, 2=Substitute, 1=Complement, 0=Irrelevant).
A product counts as relevant for Recall/MRR when its label >= REL_THRESHOLD.
"""
from __future__ import annotations

import math

REL_THRESHOLD = 3  # only Exact matches; state this choice in the report


def recall_at_k(ranked: list[str], relevance: dict[str, int], k: int) -> float:
    relevant = {p for p, r in relevance.items() if r >= REL_THRESHOLD}
    if not relevant:
        return float("nan")
    return len(relevant.intersection(ranked[:k])) / len(relevant)


def mrr(ranked: list[str], relevance: dict[str, int]) -> float:
    for i, p in enumerate(ranked, start=1):
        if relevance.get(p, 0) >= REL_THRESHOLD:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranked: list[str], relevance: dict[str, int], k: int) -> float:
    dcg = sum((2 ** relevance.get(p, 0) - 1) / math.log2(i + 1) for i, p in enumerate(ranked[:k], start=1))
    ideal = sorted(relevance.values(), reverse=True)[:k]
    idcg = sum((2 ** r - 1) / math.log2(i + 1) for i, r in enumerate(ideal, start=1))
    return dcg / idcg if idcg > 0 else float("nan")
