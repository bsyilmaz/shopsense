import pandas as pd

from src.data.prepare_esci import add_split, build_products, drop_unjudgeable


def test_split_is_deterministic():
    q = pd.DataFrame({"query_id": range(30), "query": "x"})
    a, b = add_split(q, 10), add_split(q.sample(frac=1, random_state=1), 10)
    assert a.equals(b)
    assert (a["split"] == "dev").sum() == 10


def test_queries_without_exact_are_dropped():
    ex = pd.DataFrame({"query_id": [1, 1, 2], "esci_label": ["E", "I", "S"]})
    kept, n = drop_unjudgeable(ex)
    assert set(kept["query_id"]) == {1} and n == 1


def test_products_are_cleaned_and_unique():
    raw = pd.DataFrame({"product_id": ["a", "a", "b"], "product_title": ["<b>Mug</b>", "Mug", None],
                        "product_bullet_point": [None] * 3, "product_description": [None] * 3})
    out = build_products(raw)
    assert out["product_id"].tolist() == ["a"]
    assert out["text"].tolist() == ["Mug."]
