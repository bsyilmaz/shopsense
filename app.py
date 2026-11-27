"""ShopSense Streamlit app. Owner: Fares.

    streamlit run app.py

Views
- Search:  one method, top-10 products, "Explain matches" adds ✓ matched / ✗ missing cards.
- Compare: baseline (left) vs. our best method (right) for the same query; 🆕 marks products
           that only the right method found. This is the key demo moment.
- About:   the evaluation table from results/results.csv (written by python -m src.eval.run_eval).

Method names are never hard-coded: everything comes from the keys of the retrievers dict built by
src.retrieval.registry.build_all(). The "best" method is read from results.csv (highest nDCG@10);
without that file the last method the registry built is used (the most advanced one).
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd
import streamlit as st

from src.retrieval.registry import build_all

try:  # the app must still search if the explainer (or the openai package) is broken
    from src.explain.llm_explainer import explain_many
except Exception as _e:  # pragma: no cover
    explain_many = None
    EXPLAINER_ERROR = f"{type(_e).__name__}: {_e}"
else:
    EXPLAINER_ERROR = None

PRODUCTS_PATH = Path("data/products.parquet")
RESULTS_PATH = Path("results/results.csv")
ENV_PATH = Path("results/env.txt")
K = 10                       # results shown per method
MAX_QUERY_CHARS = 300        # longer queries are cut (keeps the reranker and the LLM prompt small)
EXPLAIN_CHOICES = [3, 5, 10]
RANK_METRIC = "nDCG@10"      # used to pick the default "best" method

st.set_page_config(page_title="ShopSense", page_icon="🛍️", layout="wide")


# ------------------------------------------------------------------ loading

@st.cache_resource(show_spinner="Loading products and building the search indexes "
                                "(the first start can take a few minutes)…")
def load() -> tuple[dict[str, str], dict]:
    products = pd.read_parquet(PRODUCTS_PATH)
    texts = products.set_index("product_id")["text"].astype(str).to_dict()
    return texts, build_all(products)


def results_table() -> pd.DataFrame | None:
    """The evaluation table, or None if run_eval has not been run on this machine."""
    if not RESULTS_PATH.exists():
        return None
    try:
        return pd.read_csv(RESULTS_PATH)
    except Exception:
        return None


def best_method(methods: list[str], exclude: str | None = None) -> str:
    """Highest nDCG@10 in results.csv among the loaded methods (optionally not `exclude`)."""
    candidates = [m for m in methods if m != exclude] or methods
    df = results_table()
    if df is not None and {"method", RANK_METRIC} <= set(df.columns):
        df = df[df["method"].isin(candidates)]
        if not df.empty:
            return str(df.loc[df[RANK_METRIC].idxmax(), "method"])
    return candidates[-1]  # the registry builds the most advanced method last


def baseline_method(methods: list[str]) -> str:
    return "BM25" if "BM25" in methods else methods[0]


# ------------------------------------------------------------------ search

def search(method: str, query: str) -> tuple[list[tuple[str, float]] | None, float, str | None]:
    """Run one method. Returns (results, latency_ms, error). Never raises.
    Results are kept per session so that clicking a button does not re-run the reranker;
    the latency shown is the one measured when the search actually ran."""
    cache = st.session_state.setdefault("search_cache", {})
    key = (method, query)
    if key in cache:
        return cache[key]
    start = time.perf_counter()
    try:
        hits = [(r.product_id, float(r.score)) for r in retrievers[method].search(query, k=K)]
        out = (hits, (time.perf_counter() - start) * 1000, None)
        cache[key] = out
    except Exception as e:  # a failing method must not take the app down
        out = (None, (time.perf_counter() - start) * 1000, f"{type(e).__name__}: {str(e)[:200]}")
    return out


# ------------------------------------------------------------------ explanations

def explain_block(method: str, query: str, hits: list[tuple[str, float]], button_key: str) -> dict | None:
    """'Explain matches' button + the stored explanations for (method, query, n)."""
    n = st.session_state["n_explain"]
    store = st.session_state.setdefault("explanations", {})
    key = (method, query, n)

    c1, c2 = st.columns([1, 3])
    clicked = c1.button("💬 Explain matches", key=button_key, disabled=explain_many is None,
                        use_container_width=True)
    if explain_many is None:
        c2.warning(f"The explainer could not be loaded ({EXPLAINER_ERROR}). Search still works.")
    elif not os.getenv("OPENAI_API_KEY"):
        c2.caption("⚠️ No OPENAI_API_KEY in .env – explanations will show as unavailable.")
    else:
        c2.caption(f"Explains the top {n} results of **{method}** with the LLM (set the number in the sidebar).")

    if clicked and explain_many is not None:
        pids = [pid for pid, _ in hits[:n]]
        with st.spinner(f"Asking the LLM to explain {len(pids)} products…"):
            start = time.perf_counter()
            results = explain_many(query, [texts.get(pid, "") for pid in pids])
            wall_ms = (time.perf_counter() - start) * 1000
        store[key] = {"by_pid": dict(zip(pids, results)), "wall_ms": wall_ms}

    expl = store.get(key)
    if expl:
        results = list(expl["by_pid"].values())
        failed = [r for r in results if not r.get("ok")]
        if failed and len(failed) == len(results):
            st.warning(f"Explanations are unavailable: {failed[0].get('error') or 'unknown error'}. "
                       "Check OPENAI_API_KEY in your .env file.")
        elif failed:
            st.warning(f"{len(failed)} of {len(results)} explanations failed; the others are shown.")
    return expl


def show_explanation(e: dict) -> None:
    if not e.get("ok"):
        st.caption("⚠️ Explanation unavailable for this product.")
        return
    if e.get("matched"):
        st.markdown(":green[**✓ Matches:** " + " · ".join(_plain(m) for m in e["matched"]) + "]")
    if e.get("missing"):
        st.markdown(":red[**✗ Missing:** " + " · ".join(_plain(m) for m in e["missing"]) + "]")
    if e.get("summary"):
        st.caption(_md(e["summary"]))


# ------------------------------------------------------------------ rendering

def _md(text: str) -> str:
    """Escape characters that Streamlit markdown would interpret ($ starts LaTeX, * bold, …)."""
    for ch in "\\`*_[]<>#|$~":
        text = text.replace(ch, "\\" + ch)
    return text


def _plain(text: str) -> str:
    """For text inside :color[...] – brackets would end the colour block."""
    return _md(str(text).replace("[", "(").replace("]", ")"))


def title_and_snippet(text: str) -> tuple[str, str]:
    """ESCI product text is 'title. bullet points description' – the title ends at the first '. '."""
    title, _, rest = text.partition(". ")
    if len(title) > 160:
        title = title[:160].rsplit(" ", 1)[0] + "…"
    rest = rest.strip()
    if len(rest) > 220:
        rest = rest[:220].rsplit(" ", 1)[0] + "…"
    return title, rest


def show_results(hits: list[tuple[str, float]], expl: dict | None, new_pids: set[str] = frozenset()) -> None:
    by_pid = expl["by_pid"] if expl else {}
    for rank, (pid, score) in enumerate(hits, start=1):
        title, snippet = title_and_snippet(texts.get(pid, f"(no text found for product {pid})"))
        badge = " 🆕" if pid in new_pids else ""
        with st.container(border=True):
            st.markdown(f"**{rank}. {_md(title)}**{badge}")
            if snippet:
                st.caption(_md(snippet))
            st.caption(f"score {score:.3f} · {pid}")
            if pid in by_pid:
                show_explanation(by_pid[pid])


def _ms(ms: float) -> str:
    return f"{ms:.1f} ms" if ms < 10 else f"{ms:,.0f} ms"


def footer(latencies: dict[str, float], expl: dict | None) -> None:
    st.divider()
    cols = st.columns(len(latencies) + 2)
    for col, (method, ms) in zip(cols, latencies.items()):
        col.metric(f"Retrieval · {method}", _ms(ms))
    llm_ms, llm_cost = cols[-2], cols[-1]
    if not expl:
        llm_ms.metric("LLM latency", "–", help="Click 'Explain matches' to call the LLM.")
        llm_cost.metric("LLM cost (this query)", "–")
        return
    results = list(expl["by_pid"].values())
    fresh = [r for r in results if r.get("ok") and not r.get("cached")]
    cached = sum(1 for r in results if r.get("cached"))
    llm_ms.metric("LLM latency", _ms(expl["wall_ms"]),
                  help=f"Wall time of {len(results)} parallel calls"
                       + (f" ({cached} served from cache)" if cached else ""))
    costs = [r.get("cost_usd") for r in fresh]
    if not fresh:
        llm_cost.metric("LLM cost (this query)", "$0" if cached else "–",
                        help="All explanations came from the cache." if cached else "No successful LLM call.")
    elif any(c is None for c in costs):
        llm_cost.metric("LLM cost (this query)", "n/a", help="Model price not in PRICES_PER_1M.")
    else:
        llm_cost.metric("LLM cost (this query)", f"${sum(costs):.5f}",
                        help=f"{len(fresh)} new calls; cached explanations cost nothing.")


def read_query() -> str | None:
    raw = st.text_input("What are you looking for?", key="query",
                        placeholder="wireless earbuds that don't fall out while running")
    query = " ".join(raw.split())  # trims and collapses whitespace
    if not query:
        st.info("Type a query in your own words and press Enter.")
        return None
    if len(query) > MAX_QUERY_CHARS:
        query = query[:MAX_QUERY_CHARS]
        st.warning(f"Long query – only the first {MAX_QUERY_CHARS} characters are used.")
    return query


# ------------------------------------------------------------------ app

try:
    texts, retrievers = load()
except FileNotFoundError:
    st.error(f"`{PRODUCTS_PATH}` not found. Run `python -m src.data.prepare_esci` (real data) or "
             "`python -m src.data.toy` (tiny fake data), then reload this page.")
    st.stop()
except Exception as e:
    st.error(f"Could not load the products: {type(e).__name__}: {e}")
    st.stop()

methods = list(retrievers)
if not methods:
    st.error("No search method could be built – see the terminal output for the reason.")
    st.stop()

# Defaults, and keep widget values when switching views (Streamlit forgets hidden widgets otherwise).
defaults = {"query": "", "method": best_method(methods), "left": baseline_method(methods),
            "right": best_method(methods, exclude=baseline_method(methods)), "n_explain": 5}
for k, v in defaults.items():
    if k not in st.session_state or (k in ("method", "left", "right") and st.session_state[k] not in methods):
        st.session_state[k] = v
    st.session_state[k] = st.session_state[k]

with st.sidebar:
    st.header("🛍️ ShopSense")
    view = st.radio("View", ["Search", "Compare", "About"], key="view")
    st.selectbox("Products to explain", EXPLAIN_CHOICES, key="n_explain")
    st.caption(f"{len(texts):,} products · {len(methods)} methods loaded")

st.title("ShopSense")
st.caption("Explainable semantic product search – describe what you want in your own words.")

if view == "Search":
    st.selectbox("Method", methods, key="method")
    query = read_query()
    if query:
        method = st.session_state["method"]
        hits, ms, err = search(method, query)
        if err:
            st.error(f"**{method}** failed: {err}. Pick another method.")
        elif not hits:
            st.info("No results for this query.")
        else:
            expl = explain_block(method, query, hits, "explain_search")
            show_results(hits, expl)
            footer({method: ms}, expl)

elif view == "Compare":
    c1, c2 = st.columns(2)
    c1.selectbox("Baseline (left)", methods, key="left")
    c2.selectbox("Our method (right)", methods, key="right")
    query = read_query()
    if query:
        left, right = st.session_state["left"], st.session_state["right"]
        l_hits, l_ms, l_err = search(left, query)
        r_hits, r_ms, r_err = search(right, query)
        expl = explain_block(right, query, r_hits, "explain_compare") if r_hits else None

        new_pids = {pid for pid, _ in r_hits or []} - {pid for pid, _ in l_hits or []}
        if l_hits is not None and r_hits is not None:
            st.markdown(f"**{len(new_pids)} of {len(r_hits)}** products on the right are not in the "
                        f"{left} top {K} (marked 🆕).")

        col_l, col_r = st.columns(2)
        for col, name, hits, err, new in ((col_l, left, l_hits, l_err, set()),
                                          (col_r, right, r_hits, r_err, new_pids)):
            with col:
                st.subheader(name)
                if err:
                    st.error(f"Failed: {err}")
                elif not hits:
                    st.info("No results.")
                else:
                    show_results(hits, expl if name == right else None, new)
        footer({left: l_ms, right: r_ms}, expl)

else:  # About
    st.subheader("Evaluation results")
    df = results_table()
    if df is None:
        st.info(f"`{RESULTS_PATH}` not found on this machine. Run `python -m src.eval.run_eval` "
                "(after preparing the real data) and reload.")
    else:
        st.dataframe(df, hide_index=True, use_container_width=True)
        if {"method", RANK_METRIC} <= set(df.columns):
            st.caption(f"Best {RANK_METRIC}: **{_md(best_method(list(df['method'])))}**. "
                       "Recall and MRR count only Exact products as relevant; nDCG gives partial credit "
                       "to substitutes. Latency is per query, measured after a warm-up.")
        if ENV_PATH.exists():
            with st.expander("Machine the numbers were measured on"):
                st.code(ENV_PATH.read_text(encoding="utf-8"))
    st.subheader("Methods loaded in this app")
    st.write(", ".join(methods))
    st.caption("Data: Amazon Shopping Queries Dataset (ESCI), US subset. "
               "Pipeline: TF-IDF / BM25 → dense embeddings → hybrid fusion (RRF) → cross-encoder reranker "
               "→ LLM explanation.")
