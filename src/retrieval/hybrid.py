"""Hybrid retrieval with Reciprocal Rank Fusion (RRF). Owner: Abdulkader.

TODO (Abdulkader):
- search(): get the top `candidates` results from each retriever, fuse them with
  RRF score = sum(1 / (rrf_k + rank)), return the top-k.
- Cite the RRF paper (Cormack et al., SIGIR 2009) in the literature review — open it and verify.
"""
from __future__ import annotations

import pandas as pd

from .base import Result, Retriever


class HybridRetriever(Retriever):
    name = "Hybrid (RRF)"

    def __init__(self, retrievers: list[Retriever], rrf_k: int = 60, candidates: int = 50):
        self.retrievers = retrievers
        self.rrf_k = rrf_k
        self.candidates = candidates

    def fit(self, products: pd.DataFrame) -> "HybridRetriever":
        for r in self.retrievers:
            r.fit(products)
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        # Starting point (pseudocode):
        # fused = {}                                    # product_id -> score
        # for r in self.retrievers:
        #     for rank, res in enumerate(r.search(query, k=self.candidates), start=1):
        #         fused[pid] = fused.get(pid, 0) + 1 / (self.rrf_k + rank)
        # sort fused by score (descending), return the top-k as Result objects
        raise NotImplementedError("Abdulkader: implement RRF fusion")
