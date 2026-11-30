"""Cross-encoder reranker on top of any first-stage retriever. Owner: Abdulkader.

Two-stage retrieval:
  1. the first stage (fast, e.g. hybrid BM25 + dense) picks `candidates` products from the whole catalogue;
  2. a cross-encoder reads (query, product text) TOGETHER and re-scores only those candidates.

Why only the top candidates? A cross-encoder needs one full Transformer pass per
(query, product) pair and cannot pre-compute product vectors like a bi-encoder can.
Running it on all ~10,000 products for every query would be far too slow.
"""
from __future__ import annotations

import time

import pandas as pd

from .base import Result, Retriever


class RerankRetriever(Retriever):
    def __init__(self, first_stage: Retriever,
                 model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
                 candidates: int = 50):
        self.first_stage = first_stage
        self.model_name = model_name
        self.candidates = candidates
        self.name = f"{first_stage.name} + reranker"
        self.last_rerank_seconds = 0.0  # time spent in the cross-encoder during the last search()

    def fit(self, products: pd.DataFrame) -> "RerankRetriever":
        # Imported here so that importing this module stays cheap (PyTorch is heavy).
        from sentence_transformers import CrossEncoder

        self.first_stage.fit(products)
        self.texts = dict(zip(products["product_id"], products["text"]))
        from .device import pick_device
        # model_name may also be a local folder; GPU if available, otherwise CPU
        self.model = CrossEncoder(self.model_name, device=pick_device())
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        # Never fetch fewer than k candidates, otherwise we could return fewer than k results.
        depth = max(self.candidates, k)
        cands = self.first_stage.search(query, k=depth)
        if not cands:
            return []

        # Truncate very long product texts to keep the cross-encoder input small.
        pairs = [(query, self.texts[c.product_id][:2000]) for c in cands]

        start = time.perf_counter()
        scores = self.model.predict(pairs, batch_size=32, show_progress_bar=False)
        self.last_rerank_seconds = time.perf_counter() - start

        # sorted() is stable, so ties keep the first-stage order.
        ranked = sorted(zip(cands, scores), key=lambda pair: float(pair[1]), reverse=True)
        return [Result(c.product_id, float(s)) for c, s in ranked[:k]]