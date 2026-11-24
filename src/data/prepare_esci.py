"""Build a small, clean subset of ESCI. Owner: Mehmet Emin.

Reads the two raw ESCI parquet files from data/ and writes products / queries / qrels.
TODO (Mehmet Emin):
- Pick the subset size (N_QUERIES) so indexing runs in minutes on a laptop.
- Improve cleaning (HTML tags, very long descriptions, duplicates).
- Split queries into a dev set (for tuning) and a test set (for the final table).
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

DATA = Path("data")
N_QUERIES = 500
SEED = 42
LABELS = {"E": 3, "S": 2, "C": 1, "I": 0}


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", str(text))
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    ex = pd.read_parquet(DATA / "shopping_queries_dataset_examples.parquet")
    pr = pd.read_parquet(DATA / "shopping_queries_dataset_products.parquet")

    ex = ex[(ex["product_locale"] == "us") & (ex["small_version"] == 1) & (ex["split"] == "test")]
    qids = ex["query_id"].drop_duplicates().sample(N_QUERIES, random_state=SEED)
    ex = ex[ex["query_id"].isin(qids)]

    pr = pr[(pr["product_locale"] == "us") & pr["product_id"].isin(ex["product_id"])].copy()
    pr["text"] = (pr["product_title"].fillna("") + ". " + pr["product_bullet_point"].fillna("")
                  + " " + pr["product_description"].fillna("")).map(clean).str[:3000]

    pr[["product_id", "text"]].drop_duplicates("product_id").to_parquet(DATA / "products.parquet", index=False)
    ex[["query_id", "query"]].drop_duplicates("query_id").to_parquet(DATA / "queries.parquet", index=False)
    qrels = ex[["query_id", "product_id"]].assign(relevance=ex["esci_label"].map(LABELS))
    qrels.to_parquet(DATA / "qrels.parquet", index=False)

    print(f"products={pr['product_id'].nunique()} queries={len(qids)} qrels={len(qrels)}")


if __name__ == "__main__":
    main()
