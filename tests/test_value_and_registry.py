from __future__ import annotations

import pandas as pd

from src.data.toy import PRODUCTS
from src.retrieval.registry import _Prefitted, build_all
from src.retrieval.tfidf import TfidfRetriever
from src.value import gain_value as gv


def test_build_all_never_raises_and_has_tfidf():
    built = build_all(pd.DataFrame(PRODUCTS, columns=["product_id", "text"]), verbose=False)
    assert "TF-IDF" in built


def test_prefitted_does_not_refit():
    df = pd.DataFrame(PRODUCTS, columns=["product_id", "text"])
    inner = TfidfRetriever().fit(df)
    wrapped = _Prefitted(inner).fit(df.head(1))       # would shrink the index if it refitted
    assert len(wrapped.search("coffee", k=50)) == len(df)


def test_quality_gain_math():
    res = pd.DataFrame({"method": ["BM25", "Hybrid"], "Recall@10": [0.5, 0.6], "MRR": [0.4, 0.5],
                        "nDCG@10": [0.5, 0.55], "median_latency_ms": [2.0, 30.0]})
    lines, system = gv.quality_gain(res, "BM25", None)
    assert system == "Hybrid"
    assert any("+20.0%" in l for l in lines)           # Recall 0.5 -> 0.6


def test_user_test_time_saved():
    ut = pd.DataFrame({"method": ["BM25", "ShopSense"] * 2, "seconds": [40, 20, 60, 30], "found": [1, 1, 0, 1]})
    text = "\n".join(gv.user_test(ut))
    assert "25.0 s" in text and "50% faster" in text
