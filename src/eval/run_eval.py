"""Run every retriever and write the main results table. Owner: Mehmet Emin.

    python -m src.eval.run_eval                # final table: test queries only
    python -m src.eval.run_eval --split dev    # tuning; writes results/*_dev.*

Recall and MRR count only Exact products (label 3) as relevant; see metrics.REL_THRESHOLD.
Substitutes are only "good enough", so counting them would reward near misses; nDCG still
gives them partial credit. MRR looks at the top 10, the list a user sees.
Every search asks for 50 results so that Recall@50 can be computed. Latency is the time of
that search, measured after one warm-up query.
Methods that are not implemented yet are skipped.
"""
from __future__ import annotations

import argparse
import ctypes
import os
import platform
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from src.eval.metrics import mrr, ndcg_at_k, recall_at_k

DATA = Path("data")
RESULTS = Path("results")
K = 10
DEPTH = 50


def load_data(split: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    products = pd.read_parquet(DATA / "products.parquet")
    queries = pd.read_parquet(DATA / "queries.parquet")
    qrels = pd.read_parquet(DATA / "qrels.parquet")
    if "split" not in queries.columns:
        print("[warning] queries.parquet has no split column (toy data?): using all queries. "
              "Do not report these numbers.")
    elif split != "all":
        queries = queries[queries["split"] == split]
    rel = {qid: dict(zip(g["product_id"], g["relevance"])) for qid, g in qrels.groupby("query_id")}
    return products, queries, rel


def evaluate(retriever, queries: pd.DataFrame, rel: dict) -> pd.DataFrame:
    """One row of metrics per query."""
    retriever.search("warm up query", k=DEPTH)
    rows = []
    for qid, q in zip(queries["query_id"], queries["query"]):
        t = time.perf_counter()
        results = retriever.search(q, k=DEPTH)
        ms = (time.perf_counter() - t) * 1000
        ranked = [r.product_id for r in results]
        rows.append({"query_id": qid,
                     f"Recall@{K}": recall_at_k(ranked, rel[qid], K),
                     f"Recall@{DEPTH}": recall_at_k(ranked, rel[qid], DEPTH),
                     "MRR": mrr(ranked[:K], rel[qid]),
                     f"nDCG@{K}": ndcg_at_k(ranked, rel[qid], K),
                     "latency_ms": ms})
    return pd.DataFrame(rows)


def summarize(per_query: pd.DataFrame) -> dict:
    out = per_query.drop(columns=["query_id", "latency_ms"]).mean().to_dict()  # mean() skips NaN
    out["median_latency_ms"] = float(np.median(per_query["latency_ms"]))
    out["p95_latency_ms"] = float(np.percentile(per_query["latency_ms"], 95))
    return out


def ram_gb() -> str:
    try:
        if os.name == "nt":
            class Mem(ctypes.Structure):  # Windows MEMORYSTATUSEX
                _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                    (n, ctypes.c_ulonglong) for n in ("total", "avail", "tp", "ap", "tv", "av", "ae")]
            m = Mem()
            m.length = ctypes.sizeof(m)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            total = m.total
        else:
            total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        return f"{total / 1024 ** 3:.1f} GB"
    except (AttributeError, OSError, ValueError):
        return "unknown"


def environment(split: str, n_queries: int, n_products: int) -> str:
    try:
        import torch
        gpu = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "not used"
        torch_version = torch.__version__
    except ImportError:
        gpu, torch_version = "not used", "not installed"
    return (f"date: {datetime.now():%Y-%m-%d %H:%M}\n"
            f"CPU: {platform.processor()} ({os.cpu_count()} threads)\n"
            f"RAM: {ram_gb()}\nGPU: {gpu}\nOS: {platform.platform()}\n"
            f"Python: {platform.python_version()}\ntorch: {torch_version}\n"
            f"split: {split}, queries: {n_queries}, products: {n_products}\n")


def main() -> None:
    from src.retrieval.registry import build_all

    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["test", "dev", "all"], default="test")
    split = ap.parse_args().split
    products, queries, rel = load_data(split)

    rows, details = [], []
    for name, retriever in build_all(products).items():
        pq = evaluate(retriever, queries, rel)
        rows.append({"method": name, **summarize(pq)})
        pq.insert(0, "method", name)
        details.append(pq)
        print(rows[-1])

    RESULTS.mkdir(exist_ok=True)
    suffix = "" if split == "test" else f"_{split}"
    pd.DataFrame(rows).round(4).to_csv(RESULTS / f"results{suffix}.csv", index=False)
    pd.concat(details).round(4).to_csv(RESULTS / f"per_query{suffix}.csv", index=False)
    (RESULTS / f"env{suffix}.txt").write_text(
        environment(split, len(queries), len(products)), encoding="utf-8")
    print(f"Saved results/results{suffix}.csv, per_query{suffix}.csv, env{suffix}.txt")


if __name__ == "__main__":
    main()
