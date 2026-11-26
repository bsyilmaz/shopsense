"""TF-IDF baseline ranker. Owner: Enes.

Products and queries become TF-IDF vectors; the score is their dot product. Because
TfidfVectorizer L2-normalises every vector, that dot product is the cosine similarity.

Uses the same tokenize() as BM25 so the two baselines differ only in the scoring formula.
Settings to record in the report: ngram_range, min_df, sublinear_tf.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from .base import Result, Retriever
from .bm25 import tokenize, top_k


class TfidfRetriever(Retriever):
    name = "TF-IDF"

    def __init__(self, ngram_range: tuple[int, int] = (1, 2), min_df: int | float = 1,
                 sublinear_tf: bool = True, **vectorizer_kwargs):
        self.vectorizer = TfidfVectorizer(
            tokenizer=tokenize,
            lowercase=False,      # tokenize() already lowercases
            token_pattern=None,   # silence sklearn's warning: we pass our own tokenizer
            ngram_range=ngram_range,
            min_df=min_df,
            sublinear_tf=sublinear_tf,
            **vectorizer_kwargs,
        )

    def fit(self, products: pd.DataFrame) -> "TfidfRetriever":
        start = time.perf_counter()
        self.ids = products["product_id"].astype(str).tolist()
        self.matrix = self.vectorizer.fit_transform(products["text"].astype(str))
        self.index_seconds = time.perf_counter() - start
        print(f"[{self.name}] indexed {len(self.ids)} products in {self.index_seconds:.2f} s "
              f"(vocabulary {len(self.vectorizer.vocabulary_)} terms)")
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        q = self.vectorizer.transform([query])
        scores = (self.matrix @ q.T).toarray().ravel()
        return top_k(scores, self.ids, k)
