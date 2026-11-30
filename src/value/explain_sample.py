"""Measure cost and latency of explaining the top-5 results, as a user search would. Owner: Bayram.

    python -m src.value.explain_sample [-n 30] [--k 5]

Takes N test queries (fixed seed), runs the best system from results/results.csv, and explains its
top-k results with explain_many() – exactly what the app does when the user clicks "Explain matches".
Every call is logged by the explainer (results/llm_log.csv, results/llm_batch_log.csv);
python -m src.value.gain_value then reports cost per search and the median wall time.
Needs the API key in .env. Cost: N × k short LLM calls.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

SEED = 42


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=30)
    ap.add_argument("--k", type=int, default=5)
    args = ap.parse_args()

    os.environ.setdefault("SHOPSENSE_EXTRA_DENSE", "")  # the comparison models are not needed here
    from src.explain.llm_explainer import explain_many
    from src.retrieval.registry import build_all

    products = pd.read_parquet("data/products.parquet")
    queries = pd.read_parquet("data/queries.parquet")
    queries = queries[queries["split"] == "test"].sample(args.n, random_state=SEED)
    texts = dict(zip(products["product_id"], products["text"]))
    res = pd.read_csv(Path("results/results.csv"))
    system = res.sort_values("nDCG@10", ascending=False)["method"].iloc[0]
    retriever = build_all(products, verbose=False)[system]

    ok = total = 0
    for i, q in enumerate(queries["query"], start=1):
        hits = retriever.search(q, k=args.k)
        out = explain_many(q, [texts[h.product_id] for h in hits])
        ok += sum(r["ok"] for r in out)
        total += len(out)
        print(f"{i}/{len(queries)} {q!r}: {sum(r['ok'] for r in out)}/{len(out)} ok")
    print(f"System: {system}. Explanations ok: {ok}/{total}.")


if __name__ == "__main__":
    main()
