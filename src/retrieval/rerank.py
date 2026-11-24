"""Cross-encoder reranker on top of any first-stage retriever. Owner: Abdulkader.

TODO (Abdulkader):
- search(): take the top `candidates` from `first_stage`, score (query, product text) pairs
  with sentence_transformers.CrossEncoder, return the top-k by the new score.
- Measure the extra latency the reranker adds — it goes in the results table.
"""
from __future__ import annotations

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

    def fit(self, products: pd.DataFrame) -> "RerankRetriever":
        self.first_stage.fit(products)
        self.texts = dict(zip(products["product_id"], products["text"]))
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        raise NotImplementedError("Abdulkader: implement cross-encoder reranking")
