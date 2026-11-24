"""BM25 baseline ranker. Owner: Enes.

TODO (Enes):
- Implement fit(): tokenize product texts (lowercase, split) and build `rank_bm25.BM25Okapi`.
- Implement search(): score the tokenized query, return the top-k as Result objects.
- Report the k1 / b values you use.
"""
from __future__ import annotations

import pandas as pd

from .base import Result, Retriever


class BM25Retriever(Retriever):
    name = "BM25"

    def fit(self, products: pd.DataFrame) -> "BM25Retriever":
        raise NotImplementedError("Enes: implement BM25 fit")

    def search(self, query: str, k: int = 10) -> list[Result]:
        raise NotImplementedError("Enes: implement BM25 search")
