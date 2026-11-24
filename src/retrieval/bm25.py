"""BM25 baseline ranker. Owner: Enes.

BM25 (Okapi) scores a product for a query by summing, over the query terms:

    IDF(term) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * doc_len / avg_doc_len))

- k1 (default 1.5) controls term-frequency saturation: the 5th "wireless" adds much less than the 1st.
- b (default 0.75) controls document-length normalisation: long product texts are penalised.
- IDF gives rare terms ("ipx7") more weight than common ones ("for").

`tokenize()` lives here and is reused by TF-IDF, so both baselines see exactly the same tokens.
"""
from __future__ import annotations

import re
import time

import numpy as np
import pandas as pd
from rank_bm25 import BM25Okapi

from .base import Result, Retriever

_TOKEN = re.compile(r"\w+")


def tokenize(text: str) -> list[str]:
    """Lowercase and split into word tokens (letters, digits, underscore)."""
    return _TOKEN.findall(str(text).lower())


def top_k(scores: np.ndarray, ids: list[str], k: int) -> list[Result]:
    """Top-k products by score, best first. Ties keep catalogue order, so results are reproducible."""
    order = np.argsort(-scores, kind="stable")[: max(k, 0)]
    return [Result(ids[i], float(scores[i])) for i in order]


class BM25Retriever(Retriever):
    name = "BM25"

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    def fit(self, products: pd.DataFrame) -> "BM25Retriever":
        start = time.perf_counter()
        self.ids = products["product_id"].astype(str).tolist()
        tokenized = [tokenize(t) for t in products["text"]]
        self.bm25 = BM25Okapi(tokenized, k1=self.k1, b=self.b)
        self.index_seconds = time.perf_counter() - start
        print(f"[{self.name}] indexed {len(self.ids)} products in {self.index_seconds:.2f} s "
              f"(k1={self.k1}, b={self.b})")
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        scores = np.asarray(self.bm25.get_scores(tokenize(query)))
        return top_k(scores, self.ids, k)
