"""Builds every available retriever. Used by both app.py and run_eval.py.

When you finish a method it appears automatically in the app and in the results table.
"""
from __future__ import annotations

import pandas as pd

from .base import Retriever
from .bm25 import BM25Retriever
from .dense import DenseRetriever
from .hybrid import HybridRetriever
from .rerank import RerankRetriever
from .tfidf import TfidfRetriever


def _candidates() -> dict[str, callable]:
    return {
        "TF-IDF": lambda: TfidfRetriever(sublinear_tf=True),
        "BM25": lambda: BM25Retriever(),
        "Dense": lambda: DenseRetriever(),
        "Hybrid (BM25 + Dense)": lambda: HybridRetriever([BM25Retriever(), DenseRetriever()]),
        "Hybrid + reranker": lambda: RerankRetriever(HybridRetriever([BM25Retriever(), DenseRetriever()])),
    }


def build_all(products: pd.DataFrame) -> dict[str, Retriever]:
    built = {}
    for name, make in _candidates().items():
        try:
            r = make().fit(products)
            r.search("test", k=1)
            built[name] = r
        except NotImplementedError as e:
            print(f"[skip] {name}: {e}")
    return built
