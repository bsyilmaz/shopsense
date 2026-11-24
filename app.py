"""ShopSense Streamlit app. Owner: Fares.

Working minimal version: pick a method, type a query, see ranked products.
TODO (Fares):
- Side-by-side view: TF-IDF results vs. our best method for the same query (key demo moment).
- Explanation cards: call src.explain.llm_explainer.explain() for each result, show ✓ matched / ✗ missing.
- Show latency (and LLM cost per query) under the results.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.retrieval.registry import build_all

st.set_page_config(page_title="ShopSense", layout="wide")


@st.cache_resource
def load():
    products = pd.read_parquet(Path("data/products.parquet"))
    return products.set_index("product_id")["text"].to_dict(), build_all(products)


texts, retrievers = load()

st.title("ShopSense")
st.caption("Describe what you want in your own words.")

method = st.selectbox("Method", list(retrievers))
query = st.text_input("Search", placeholder="wireless earbuds that don't fall out while running")

if query:
    for rank, r in enumerate(retrievers[method].search(query, k=10), start=1):
        with st.container(border=True):
            st.markdown(f"**{rank}.** {texts[r.product_id][:200]}")
            st.caption(f"score {r.score:.3f} · {r.product_id}")
