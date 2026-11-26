"""Build a small, clean subset of ESCI. Owner: Mehmet Emin.

    python -m src.data.prepare_esci

Reads the two raw ESCI parquet files from data/ and writes products / queries / qrels, plus
results/data_summary.txt. Deterministic: fixed seed, so every run gives identical files.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

DATA = Path("data")
RESULTS = Path("results")
N_QUERIES = 500
N_DEV = 100
SEED = 42
MAX_CHARS = 3000
LABELS = {"E": 3, "S": 2, "C": 1, "I": 0}


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", str(text))
    return re.sub(r"\s+", " ", text).strip()


def build_products(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per product_id with a cleaned `text`; products without a title are removed."""
    raw = raw.drop_duplicates("product_id").copy()
    title = raw["product_title"].fillna("").map(clean)
    raw["text"] = (title + ". " + raw["product_bullet_point"].fillna("").map(clean) + " "
                   + raw["product_description"].fillna("").map(clean)).str.strip().str[:MAX_CHARS]
    raw["product_id"] = raw["product_id"].astype(str)
    return raw.loc[title != "", ["product_id", "text"]].sort_values("product_id").reset_index(drop=True)


def drop_unjudgeable(ex: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Drop queries with no Exact product: Recall and MRR are undefined for them."""
    with_exact = ex.loc[ex["esci_label"] == "E", "query_id"]
    keep = ex["query_id"].isin(with_exact)
    return ex[keep], ex.loc[~keep, "query_id"].nunique()


def add_split(queries: pd.DataFrame, n_dev: int = N_DEV, seed: int = SEED) -> pd.DataFrame:
    """Random `n_dev` queries become 'dev' (tuning), the rest 'test' (final table only)."""
    queries = queries.sort_values("query_id").reset_index(drop=True)
    dev = queries.sample(min(n_dev, len(queries)), random_state=seed).index
    queries["split"] = "test"
    queries.loc[dev, "split"] = "dev"
    return queries


def main() -> None:
    ex = pd.read_parquet(DATA / "shopping_queries_dataset_examples.parquet")
    ex = ex[(ex["product_locale"] == "us") & (ex["small_version"] == 1) & (ex["split"] == "test")]
    qids = ex["query_id"].drop_duplicates().sample(N_QUERIES, random_state=SEED)
    ex = ex[ex["query_id"].isin(qids)].copy()
    ex["product_id"] = ex["product_id"].astype(str)

    wanted = set(ex["product_id"])
    raw = pd.read_parquet(  # the filters avoid loading the whole 1.1 GB file into memory
        DATA / "shopping_queries_dataset_products.parquet",
        columns=["product_id", "product_title", "product_bullet_point", "product_description", "product_locale"],
        filters=[("product_locale", "==", "us"), ("product_id", "in", sorted(wanted))])
    products = build_products(raw)
    n_removed = len(wanted) - len(products)

    ex = ex[ex["product_id"].isin(products["product_id"])].drop_duplicates(["query_id", "product_id"])
    ex, n_dropped = drop_unjudgeable(ex)
    products = products[products["product_id"].isin(ex["product_id"])].reset_index(drop=True)
    queries = add_split(ex[["query_id", "query"]].drop_duplicates("query_id"))
    qrels = ex[["query_id", "product_id"]].assign(relevance=ex["esci_label"].map(LABELS).astype(int))
    qrels = qrels.sort_values(["query_id", "product_id"]).reset_index(drop=True)

    products.to_parquet(DATA / "products.parquet", index=False)
    queries.to_parquet(DATA / "queries.parquet", index=False)
    qrels.to_parquet(DATA / "qrels.parquet", index=False)

    counts = ex["esci_label"].value_counts()
    split = queries["split"].value_counts()
    same_text = int(products["text"].duplicated(keep=False).sum())
    per_query = len(qrels) / len(queries)
    summary = "\n".join([
        f"seed={SEED}, sampled queries={N_QUERIES}",
        f"products={len(products)}",
        f"queries={len(queries)} (dev={split.get('dev', 0)}, test={split.get('test', 0)})",
        f"qrels={len(qrels)}",
        f"dropped queries without an Exact product={n_dropped}",
        f"removed products (not found or empty title)={n_removed}",
        f"products sharing identical text with another product={same_text} (kept: each has its own labels)",
        "labels: " + ", ".join(f"{k}={counts.get(k, 0)}" for k in LABELS),
        f"labels per query: mean={per_query:.2f}",
        f"average text length (characters)={products['text'].str.len().mean():.1f}",
    ])
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "data_summary.txt").write_text(summary + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
