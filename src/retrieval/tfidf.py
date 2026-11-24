"""TF-IDF baseline ranker. Owner: Enes.

Working minimal version so the app and evaluation run from day one.
TODO (Enes): tune the vectorizer (ngram_range, min_df, sublinear_tf) and record the settings in the report.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from .base import Result, Retriever


class TfidfRetriever(Retriever):
    name = "TF-IDF"

    def __init__(self, **vectorizer_kwargs):
        self.vectorizer = TfidfVectorizer(**vectorizer_kwargs)

    def fit(self, products: pd.DataFrame) -> "TfidfRetriever":
        self.ids = products["product_id"].tolist()
        self.matrix = self.vectorizer.fit_transform(products["text"])
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        q = self.vectorizer.transform([query])
        scores = (self.matrix @ q.T).toarray().ravel()
        top = np.argsort(-scores)[:k]
        return [Result(self.ids[i], float(scores[i])) for i in top]
