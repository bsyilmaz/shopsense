"""Contract tests: every implemented retriever must follow the Retriever interface.

Run:  pytest -q
Methods that are not implemented yet are skipped, so the suite is green from day one.
These tests run automatically on every Pull Request (GitHub Actions).
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.data.toy import PRODUCTS
from src.retrieval.base import Result
from src.retrieval.registry import _candidates

PRODUCTS_DF = pd.DataFrame(PRODUCTS, columns=["product_id", "text"])
IDS = set(PRODUCTS_DF["product_id"])


@pytest.fixture(scope="module", params=list(_candidates()))
def retriever(request):
    try:
        r = _candidates()[request.param]().fit(PRODUCTS_DF)
        r.search("test", k=1)
    except NotImplementedError as e:
        pytest.skip(f"{request.param} not implemented yet: {e}")
    return r


def test_returns_results(retriever):
    out = retriever.search("wireless earbuds for running", k=5)
    assert isinstance(out, list) and len(out) == 5
    assert all(isinstance(r, Result) for r in out)


def test_ids_are_real_products(retriever):
    assert {r.product_id for r in retriever.search("coffee", k=10)} <= IDS


def test_sorted_best_first(retriever):
    scores = [r.score for r in retriever.search("water bottle cold", k=10)]
    assert scores == sorted(scores, reverse=True)


def test_no_duplicates(retriever):
    ids = [r.product_id for r in retriever.search("headphones", k=10)]
    assert len(ids) == len(set(ids))


def test_k_larger_than_corpus(retriever):
    out = retriever.search("shoes", k=100)
    assert 0 < len(out) <= len(IDS)
