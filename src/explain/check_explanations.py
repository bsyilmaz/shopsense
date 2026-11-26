"""Explanation quality check (prompt v1 vs v2). Owner: Bayram.

Step 1 – generate (needs OPENAI_API_KEY, costs well under $0.01 with gpt-4o-mini):
    python -m src.explain.check_explanations generate
  Samples N (query, product) pairs from the dev split (mix of Exact / Substitute / Irrelevant
  labels, fixed seed), explains each with prompt v1 and v2, writes results/explanation_check.csv.

Step 2 – judge by hand: open the CSV (Excel is fine), and for every row fill
    judge_correct : correct | partial | wrong
                    (correct = every matched/missing item is right for this product)
    judge_invented: yes | no   (did it claim a feature that is NOT in the product text?)
  Judge without looking at the 'version' column first if you can (blind judging is fairer).

Step 3 – summarize:
    python -m src.explain.check_explanations summarize
  Prints and saves results/explanation_summary.csv: per prompt version % correct / partial /
  wrong, % invented, mean automatic grounded score, median latency, mean cost.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.explain.llm_explainer import MODEL, explain

DATA = Path("data")
OUT = Path("results/explanation_check.csv")
SUMMARY = Path("results/explanation_summary.csv")
SEED = 42
MIX = {3: 0.5, 2: 0.25, 0: 0.25}  # share of pairs per relevance label


def sample_pairs(n: int) -> pd.DataFrame:
    products = pd.read_parquet(DATA / "products.parquet")
    queries = pd.read_parquet(DATA / "queries.parquet")
    qrels = pd.read_parquet(DATA / "qrels.parquet")
    if "split" in queries.columns:
        queries = queries[queries["split"] == "dev"]
    pairs = (qrels.merge(queries, on="query_id").merge(products, on="product_id"))
    parts = []
    for label, share in MIX.items():
        pool = pairs[pairs["relevance"] == label]
        parts.append(pool.sample(min(len(pool), round(n * share)), random_state=SEED))
    out = pd.concat(parts).sample(frac=1, random_state=SEED).head(n).reset_index(drop=True)
    out.insert(0, "pair_id", range(1, len(out) + 1))
    return out[["pair_id", "query_id", "query", "product_id", "relevance", "text"]]


def generate(n: int) -> None:
    pairs = sample_pairs(n)
    rows = []
    for p in pairs.itertuples():
        for version in ("v1", "v2"):
            r = explain(p.query, p.text, prompt_version=version)
            if not r["ok"]:
                raise SystemExit(f"LLM call failed ({r['error']}). Check OPENAI_API_KEY in .env.")
            rows.append({
                "pair_id": p.pair_id, "version": version, "query": p.query, "relevance": p.relevance,
                "product_text": p.text[:500], "matched": "; ".join(r["matched"]),
                "missing": "; ".join(r["missing"]), "summary": r["summary"], "grounded": r["grounded"],
                "latency_ms": r["latency_ms"], "cost_usd": r["cost_usd"], "model": MODEL,
                "judge_correct": "", "judge_invented": "", "notes": "",
            })
        print(f"pair {p.pair_id}/{len(pairs)} done")
    OUT.parent.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"Wrote {OUT} ({len(rows)} rows). Now fill judge_correct and judge_invented by hand.")


def summarize() -> None:
    df = pd.read_csv(OUT)
    df["judge_correct"] = df["judge_correct"].astype(str).str.strip().str.lower()
    df["judge_invented"] = df["judge_invented"].astype(str).str.strip().str.lower()
    judged = df[df["judge_correct"].isin(["correct", "partial", "wrong"])]
    if judged.empty:
        raise SystemExit("No judged rows yet – fill judge_correct / judge_invented first.")
    if len(judged) < len(df):
        print(f"Warning: only {len(judged)}/{len(df)} rows judged; summary uses judged rows only.")

    def stats(g: pd.DataFrame) -> pd.Series:
        return pd.Series({
            "n": len(g),
            "pct_correct": 100 * (g["judge_correct"] == "correct").mean(),
            "pct_partial": 100 * (g["judge_correct"] == "partial").mean(),
            "pct_wrong": 100 * (g["judge_correct"] == "wrong").mean(),
            "pct_invented_feature": 100 * (g["judge_invented"] == "yes").mean(),
            "mean_grounded_auto": g["grounded"].mean(),
            "median_latency_ms": g["latency_ms"].median(),
            "mean_cost_usd": g["cost_usd"].mean(),
        })

    summary = judged.groupby("version").apply(stats).round(4)
    summary.to_csv(SUMMARY)
    print(summary.to_string())
    print(f"Saved {SUMMARY}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["generate", "summarize"])
    ap.add_argument("-n", type=int, default=20, help="number of (query, product) pairs")
    args = ap.parse_args()
    generate(args.n) if args.step == "generate" else summarize()


if __name__ == "__main__":
    main()
