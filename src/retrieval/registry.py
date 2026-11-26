"""Builds every available retriever. Used by app.py and run_eval.py. Owner: Bayram.

- A method appears automatically in the app and the results table once its code is merged.
- BM25 and Dense are fitted ONCE and shared by the hybrid and reranker variants, so the app does
  not index the products three times.
- Dense models: the main model (used alone and inside the hybrid/reranker) is BAAI/bge-small-en-v1.5,
  chosen by Kutay's dev-split comparison (docs/dense_evaluation.md). The two other compared models are
  also built as extra rows so the final table shows all three on the test split.
- Model names can be overridden in .env (a Hugging Face id or a local folder):
      SHOPSENSE_DENSE_MODEL=BAAI/bge-small-en-v1.5
      SHOPSENSE_EXTRA_DENSE=sentence-transformers/all-MiniLM-L6-v2,sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
      SHOPSENSE_EXTRA_DENSE=            (empty: skip the extra models, e.g. for a faster app start)
      SHOPSENSE_RERANK_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2
"""
from __future__ import annotations

import os
import time

import pandas as pd
from dotenv import load_dotenv

from .base import Result, Retriever
from .bm25 import BM25Retriever
from .dense import DenseRetriever
from .hybrid import HybridRetriever
from .rerank import RerankRetriever
from .tfidf import TfidfRetriever

load_dotenv()
DENSE_MODEL = os.getenv("SHOPSENSE_DENSE_MODEL", "BAAI/bge-small-en-v1.5")
EXTRA_DENSE = [m.strip() for m in os.getenv(
    "SHOPSENSE_EXTRA_DENSE",
    "sentence-transformers/all-MiniLM-L6-v2,sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
).split(",") if m.strip() and m.strip() != DENSE_MODEL]
RERANK_MODEL = os.getenv("SHOPSENSE_RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")


class _Prefitted(Retriever):
    """Wraps an already-fitted retriever so that fit() is a no-op (lets composites share it)."""

    def __init__(self, inner: Retriever):
        self.inner = inner
        self.name = inner.name

    def fit(self, products: pd.DataFrame) -> "_Prefitted":
        return self

    def search(self, query: str, k: int = 10) -> list[Result]:
        return self.inner.search(query, k)


def _candidates() -> dict[str, callable]:
    """Independent, unfitted instances of every method (used by the tests)."""
    return {
        "TF-IDF": lambda: TfidfRetriever(sublinear_tf=True),
        "BM25": lambda: BM25Retriever(),
        "Dense": lambda: DenseRetriever(DENSE_MODEL),
        "Hybrid (BM25 + Dense)": lambda: HybridRetriever([BM25Retriever(), DenseRetriever(DENSE_MODEL)]),
        "Hybrid + reranker": lambda: RerankRetriever(
            HybridRetriever([BM25Retriever(), DenseRetriever(DENSE_MODEL)]), model_name=RERANK_MODEL),
    }


def build_all(products: pd.DataFrame, verbose: bool = True) -> dict[str, Retriever]:
    """Fit every method that is implemented; skip (and report) the rest. Never raises."""
    built: dict[str, Retriever] = {}

    def add(name: str, make) -> Retriever | None:
        start = time.perf_counter()
        try:
            r = make().fit(products)
            r.search("test", k=1)
        except NotImplementedError as e:
            verbose and print(f"[skip] {name}: {e}")
            return None
        except Exception as e:  # e.g. model download failed – keep the other methods usable
            verbose and print(f"[error] {name}: {type(e).__name__}: {str(e)[:200]}")
            return None
        verbose and print(f"[ok] {name} ready in {time.perf_counter() - start:.1f}s")
        built[name] = r
        return r

    add("TF-IDF", lambda: TfidfRetriever(sublinear_tf=True))
    bm25 = add("BM25", lambda: BM25Retriever())
    dense = add(DenseRetriever(DENSE_MODEL).name, lambda: DenseRetriever(DENSE_MODEL))
    for model in EXTRA_DENSE:  # comparison rows only; not used inside the hybrid
        add(DenseRetriever(model).name, lambda m=model: DenseRetriever(m))
    if bm25 and dense:
        hybrid = add("Hybrid (BM25 + Dense)", lambda: HybridRetriever([_Prefitted(bm25), _Prefitted(dense)]))
        if hybrid:
            add("Hybrid + reranker", lambda: RerankRetriever(_Prefitted(hybrid), model_name=RERANK_MODEL))
    elif verbose:
        print("[skip] Hybrid / reranker: need both BM25 and Dense")
    return built
