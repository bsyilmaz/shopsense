"""Run every retriever on the test queries and write results/results.csv. Owner: Mehmet Emin.

Methods that are not implemented yet are skipped, so this runs from day one.
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.eval.metrics import mrr, ndcg_at_k, recall_at_k
from src.retrieval.registry import build_all

DATA = Path("data")
K = 10


def main() -> None:
    products = pd.read_parquet(DATA / "products.parquet")
    queries = pd.read_parquet(DATA / "queries.parquet")
    qrels = pd.read_parquet(DATA / "qrels.parquet")
    rel = {qid: dict(zip(g["product_id"], g["relevance"])) for qid, g in qrels.groupby("query_id")}

    rows = []
    for name, retriever in build_all(products).items():
        r10, m, n10, lat = [], [], [], []
        for qid, q in zip(queries["query_id"], queries["query"]):
            t = time.perf_counter()
            ranked = [r.product_id for r in retriever.search(q, k=K)]
            lat.append((time.perf_counter() - t) * 1000)
            r10.append(recall_at_k(ranked, rel[qid], K))
            m.append(mrr(ranked, rel[qid]))
            n10.append(ndcg_at_k(ranked, rel[qid], K))
        rows.append({"method": name, f"Recall@{K}": np.nanmean(r10), "MRR": np.nanmean(m),
                     f"nDCG@{K}": np.nanmean(n10), "median_latency_ms": np.median(lat)})
        print(rows[-1])

    Path("results").mkdir(exist_ok=True)
    pd.DataFrame(rows).round(4).to_csv("results/results.csv", index=False)
    print("Saved results/results.csv")


if __name__ == "__main__":
    main()
