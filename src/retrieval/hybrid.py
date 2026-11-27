"""Hybrid retrieval with Reciprocal Rank Fusion (RRF). Owner: Abdulkader.

Why rank fusion and not a sum of raw scores?
BM25, TF-IDF and cosine similarity live on different scales (BM25 can be 0..30,
cosine is -1..1). Adding them lets one retriever dominate. RRF uses only the
RANK of each product, which is comparable across retrievers:

    score(p) = sum over retrievers r of  1 / (rrf_k + rank_r(p))      (rank starts at 1)

Reference: Cormack, Clarke & Buettcher, "Reciprocal Rank Fusion outperforms Condorcet
and individual rank learning methods", SIGIR 2009 (verify it before citing).
"""
from __future__ import annotations

import pandas as pd

from .base import Result, Retriever


class HybridRetriever(Retriever):
    name = "Hybrid (RRF)"

    def __init__(self, retrievers: list[Retriever], rrf_k: int = 30, candidates: int = 100):
        self.retrievers = retrievers
        self.rrf_k = rrf_k
        self.candidates = candidates

    def fit(self, products: pd.DataFrame) -> "HybridRetriever":
        for r in self.retrievers:
            r.fit(products)
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        if not self.retrievers:
            raise ValueError("HybridRetriever needs at least one retriever")

        # Never fetch fewer than k candidates, otherwise we could return fewer than k results.
        depth = max(self.candidates, k)

        fused: dict[str, float] = {}  # product_id -> RRF score
        for retriever in self.retrievers:
            for rank, res in enumerate(retriever.search(query, k=depth), start=1):
                # A product found by only one retriever simply keeps its single term.
                fused[res.product_id] = fused.get(res.product_id, 0.0) + 1.0 / (self.rrf_k + rank)

        # sorted() is stable, so ties keep the order in which products were first seen.
        ranked = sorted(fused.items(), key=lambda item: item[1], reverse=True)
        return [Result(pid, float(score)) for pid, score in ranked[:k]]