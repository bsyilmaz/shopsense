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
        # Starting point (pseudocode):
        # 1. self.ids = products["product_id"].tolist()
        # 2. tokenized = [tokenize(t) for t in products["text"]]   # tokenize(): lowercase + re.findall(r"\w+", ...)
        # 3. self.bm25 = BM25Okapi(tokenized, k1=..., b=...)       # from rank_bm25 import BM25Okapi
        # 4. return self
        raise NotImplementedError("Enes: implement BM25 fit")

    def search(self, query: str, k: int = 10) -> list[Result]:
        # Starting point (pseudocode):
        # 1. scores = self.bm25.get_scores(tokenize(query))       # one score per product
        # 2. top = indices of the k highest scores (np.argsort(-scores)[:k])
        # 3. return [Result(self.ids[i], float(scores[i])) for i in top]
        # Tip: tfidf.py follows the same pattern.
        raise NotImplementedError("Enes: implement BM25 search")
