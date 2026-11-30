"""LLM-generated match explanations. Owner: Bayram.

For a (query, product) pair the LLM states which requirements of the query the product meets
("matched") and which it does not meet or does not mention ("missing"), plus a one-line summary.
The UI shows these as ✓ / ✗ cards.

Public API
----------
explain(query, product_text, prompt_version="v2") -> dict
explain_many(query, product_texts, prompt_version="v2", max_workers=5) -> list[dict]

Every returned dict has:
    matched, missing (list[str]), summary (str),
    grounded (float 0–1: share of 'matched' items whose words appear in the product text),
    latency_ms, cost_usd, tokens_in, tokens_out, model, prompt_version,
    ok (bool), error (str | None)
explain() never raises: without an API key or on any API/JSON error it returns ok=False
and a fallback message, so the app keeps working.

Every API call is appended to results/llm_log.csv; every explain_many() call (one user query)
to results/llm_batch_log.csv. The Gain & Value numbers are computed from these logs
(python -m src.value.gain_value).

Configuration (.env)
--------------------
OPENAI_API_KEY   required for real explanations
LLM_MODEL        default gpt-4o-mini
OPENAI_BASE_URL  optional: any OpenAI-compatible endpoint (e.g. a local Ollama server)
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
MAX_PRODUCT_CHARS = 2000
LOG_PATH = Path("results/llm_log.csv")
BATCH_LOG_PATH = Path("results/llm_batch_log.csv")

# USD per 1M tokens (input, output), standard tier.
# Source: OpenAI API pricing, https://developers.openai.com/api/docs/pricing (checked 24 Nov 2026).
# Re-check before the final run and update the date; cite the page in the report.
PRICES_PER_1M = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-5-nano": (0.05, 0.40),
    "gpt-5-mini": (0.25, 2.00),
    "gpt-6-luna": (0.10, 0.50),
    # DeepSeek-V4.1-Flash-1017. Source: https://api-docs.deepseek.com/quick_start/pricing (checked 30 Nov 2026).
    # DeepSeek bills peak / off-peak (off-peak = half) and gives a discount for cached input. We use the
    # PEAK, cache-miss price for every token, so the reported cost is an upper bound of what was billed.
    "deepseek-flash": (0.30, 1.20),
}
MAX_OUTPUT_TOKENS = 400  # the JSON answer is ~60-120 tokens; the cap keeps a runaway answer cheap

PROMPTS = {
    # v1: first version, kept as the baseline for the before/after quality check.
    "v1": """You explain search results in an online shop.
User query: "{query}"
Product: "{product}"

Return JSON only:
{{"matched": [requirements of the query this product satisfies],
  "missing": [requirements of the query this product does not satisfy or does not mention],
  "summary": "one short sentence"}}
Use only information present in the product text. Do not invent features.""",

    # v2: improved prompt – explicit requirement extraction, strict grounding, short phrases.
    "v2": """You are a careful shopping assistant. Explain how well ONE product matches a shopper's search.

Shopper's search: "{query}"

Product description (the ONLY source of truth):
\"\"\"{product}\"\"\"

Steps:
1. Split the search into its individual requirements (product type, features, use, price words, size, brand...).
2. A requirement is "matched" ONLY if the product description explicitly supports it.
3. Otherwise it is "missing" – including when the description simply does not mention it.
4. Never infer features that are not written in the description. Price words such as "cheap" are
   "missing" unless the description states a price or that it is budget/affordable.

Answer with JSON only, in this exact shape:
{{"matched": ["short phrase", ...], "missing": ["short phrase", ...], "summary": "max 20 words"}}
Each phrase must be 1-5 words taken from the shopper's search. Do not repeat a requirement in both lists.""",
}
DEFAULT_PROMPT = "v2"

_STOPWORDS = {
    "a", "an", "the", "and", "or", "for", "with", "of", "to", "in", "on", "at", "is", "are", "that",
    "this", "it", "my", "me", "i", "you", "your", "be", "not", "no", "while", "which", "from", "by", "as",
}
_cache: dict[str, dict] = {}
_log_lock = threading.Lock()


# ---------------------------------------------------------------- public API

def explain(query: str, product_text: str, prompt_version: str = DEFAULT_PROMPT) -> dict:
    """Explain one (query, product) pair. Never raises."""
    product_text = str(product_text)[:MAX_PRODUCT_CHARS]
    key = hashlib.sha1(f"{MODEL}|{prompt_version}|{query}|{product_text}".encode()).hexdigest()
    if key in _cache:
        return {**_cache[key], "cached": True}

    start = time.perf_counter()
    tokens_in = tokens_out = 0
    try:
        content, tokens_in, tokens_out = _call_llm(PROMPTS[prompt_version].format(query=query, product=product_text))
        data = _parse(content)
        result = {**data, "ok": True, "error": None}
    except Exception as e:  # missing key, network, rate limit, bad JSON ...
        result = {"matched": [], "missing": [], "summary": "Explanation unavailable right now.",
                  "ok": False, "error": f"{type(e).__name__}: {str(e)[:200]}"}
    latency_ms = (time.perf_counter() - start) * 1000

    result.update(
        grounded=grounded_ratio(result["matched"], product_text),
        latency_ms=round(latency_ms, 1),
        cost_usd=cost_usd(tokens_in, tokens_out),
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        model=MODEL,
        prompt_version=prompt_version,
        cached=False,
    )
    _log_call(query, result)
    if result["ok"]:
        _cache[key] = result
    return result


def explain_many(query: str, product_texts: list[str], prompt_version: str = DEFAULT_PROMPT,
                 max_workers: int = 5) -> list[dict]:
    """Explain several products for one query in parallel; results keep the input order."""
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        results = list(pool.map(lambda t: explain(query, t, prompt_version), product_texts))
    wall_ms = (time.perf_counter() - start) * 1000
    _log_batch(query, results, wall_ms)
    return results


def cost_usd(tokens_in: int, tokens_out: int, model: str | None = None) -> float | None:
    """Cost of one call in USD, or None if the model's price is not in PRICES_PER_1M."""
    price = PRICES_PER_1M.get(model or MODEL)
    if price is None:
        return None
    return round(tokens_in / 1e6 * price[0] + tokens_out / 1e6 * price[1], 8)


def grounded_ratio(matched: list[str], product_text: str) -> float:
    """Automatic hallucination check: share of 'matched' phrases with at least one content word
    present in the product text, after light stemming ('runs' ~ 'running').
    1.0 = every claimed match is visibly supported. Returns 1.0 when nothing is claimed."""
    if not matched:
        return 1.0
    text_stems = {_stem(w) for w in _words(product_text)}
    supported = 0
    for phrase in matched:
        words = [w for w in _words(phrase) if w not in _STOPWORDS]
        if any(_stem(w) in text_stems for w in words):
            supported += 1
    return round(supported / len(matched), 3)


# ---------------------------------------------------------------- internals

def _client():
    from openai import OpenAI
    return OpenAI()  # reads OPENAI_API_KEY and optional OPENAI_BASE_URL from the environment


def _call_llm(prompt: str) -> tuple[str, int, int]:
    client = _client()
    kwargs = dict(model=MODEL, messages=[{"role": "user", "content": prompt}],
                  response_format={"type": "json_object"}, max_tokens=MAX_OUTPUT_TOKENS)
    if MODEL.startswith("deepseek"):
        # DeepSeek models think by default (slower, more output tokens, temperature ignored).
        # A match explanation is a short extraction task, so we switch thinking off.
        # https://api-docs.deepseek.com/guides/thinking_mode/
        kwargs["extra_body"] = {"thinking": {"type": "disabled"}}
    try:
        resp = client.chat.completions.create(temperature=0, **kwargs)
    except Exception as e:
        # some (reasoning) models reject a custom temperature – retry once without it
        if "temperature" not in str(e).lower():
            raise
        resp = client.chat.completions.create(**kwargs)
    usage = resp.usage
    return resp.choices[0].message.content, usage.prompt_tokens, usage.completion_tokens


def _parse(content: str) -> dict:
    data = json.loads(content)
    clean = lambda xs: [str(x).strip() for x in (xs or []) if str(x).strip()][:8]
    matched, missing = clean(data.get("matched")), clean(data.get("missing"))
    missing = [m for m in missing if m.lower() not in {x.lower() for x in matched}]
    return {"matched": matched, "missing": missing, "summary": str(data.get("summary", "")).strip()[:200]}


def _stem(word: str) -> str:
    """Tiny suffix stripper (no extra dependency): running->run, runs->run, fitted->fit."""
    if word.endswith("ss"):
        return word
    for suffix in ("ing", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            if len(word) >= 3 and word[-1] == word[-2]:
                word = word[:-1]
            break
    return word


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", str(text).lower())


def _append(path: Path, header: list[str], row: list) -> None:
    with _log_lock:
        path.parent.mkdir(exist_ok=True)
        new = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(header)
            w.writerow(row)


def _log_call(query: str, r: dict) -> None:
    _append(LOG_PATH,
            ["timestamp", "query", "model", "prompt_version", "ok", "tokens_in", "tokens_out",
             "latency_ms", "cost_usd", "grounded"],
            [time.strftime("%Y-%m-%d %H:%M:%S"), query, r["model"], r["prompt_version"], r["ok"],
             r["tokens_in"], r["tokens_out"], r["latency_ms"], r["cost_usd"], r["grounded"]])


def _log_batch(query: str, results: list[dict], wall_ms: float) -> None:
    costs = [r["cost_usd"] for r in results if r["cost_usd"] is not None and not r.get("cached")]
    _append(BATCH_LOG_PATH,
            ["timestamp", "query", "model", "n_products", "n_ok", "wall_ms", "cost_usd"],
            [time.strftime("%Y-%m-%d %H:%M:%S"), query, MODEL, len(results),
             sum(r["ok"] for r in results), round(wall_ms, 1), round(sum(costs), 8) if costs else None])
