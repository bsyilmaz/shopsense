"""LLM-generated match explanations. Owner: Bayram.

For each (query, product) pair the LLM returns which requirements of the query the product
matches and which it does not, as JSON, so the UI can show ✓ / ✗ cards.

TODO (Bayram):
- Tune the prompt; test it on ~20 pairs and check the explanations by hand.
- Fill PRICE_PER_1M_* from the provider's current pricing page (and cite it) — do not guess.
- Every call is appended to results/llm_log.csv (tokens, latency, cost) for the Gain & Value section.
"""
from __future__ import annotations

import csv
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
PRICE_PER_1M_INPUT = None   # USD, fill from the provider's pricing page
PRICE_PER_1M_OUTPUT = None  # USD
LOG_PATH = Path("results/llm_log.csv")

PROMPT = """You explain search results in an online shop.
User query: "{query}"
Product: "{product}"

Return JSON only:
{{"matched": [requirements of the query this product satisfies],
  "missing": [requirements of the query this product does not satisfy or does not mention],
  "summary": "one short sentence"}}
Use only information present in the product text. Do not invent features."""


def explain(query: str, product_text: str) -> dict:
    from openai import OpenAI

    client = OpenAI()
    start = time.perf_counter()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": PROMPT.format(query=query, product=product_text[:2000])}],
        response_format={"type": "json_object"},
        temperature=0,
    )
    latency_ms = (time.perf_counter() - start) * 1000
    usage = resp.usage
    _log(query, usage.prompt_tokens, usage.completion_tokens, latency_ms)
    try:
        return json.loads(resp.choices[0].message.content)
    except json.JSONDecodeError:
        return {"matched": [], "missing": [], "summary": "Explanation unavailable."}


def _log(query: str, tokens_in: int, tokens_out: int, latency_ms: float) -> None:
    cost = None
    if PRICE_PER_1M_INPUT is not None and PRICE_PER_1M_OUTPUT is not None:
        cost = tokens_in / 1e6 * PRICE_PER_1M_INPUT + tokens_out / 1e6 * PRICE_PER_1M_OUTPUT
    LOG_PATH.parent.mkdir(exist_ok=True)
    new = not LOG_PATH.exists()
    with LOG_PATH.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["query", "model", "tokens_in", "tokens_out", "latency_ms", "cost_usd"])
        w.writerow([query, MODEL, tokens_in, tokens_out, round(latency_ms, 1), cost])
