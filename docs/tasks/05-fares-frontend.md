# Task 05 – Streamlit Interface & Integration · Fares Mahmoud Hafez Fares

**Role:** Frontend / UI Developer · **Branch:** `feature/ui`
**Files you own:** `app.py` (plus `README.md` run instructions, `docs/ai_usage.md` upkeep)
**Report:** Section 8 – Team & Roles, Section 9 – References & AI Usage · **Presentation:** live demo + AI usage slide
**Deadline:** UI v1 merged by **Mon 30 Nov**, polish until code freeze Tue 1 Dec

The app is what the instructor sees first. Requirement R1: it must accept **new** input typed during the demo and return a result.

## What to build (in this order)
1. **Search page (exists):** query box, method selector, top-10 results. Show product title in bold (text up to the first `.`) and a short snippet.
2. **Compare mode** – the key demo moment: two columns side by side, *TF-IDF/BM25* (left) vs *our best method* (right) for the same query. Highlight products that appear only on the right.
3. **Explanation cards:** a button "Explain matches" → call
   `src.explain.llm_explainer.explain_many(query, [texts of the top-5])` (runs the 5 calls in parallel, keeps order)
   and show ✓ `matched` / ✗ `missing` / `summary` for each. Each result also has `latency_ms`, `cost_usd`
   and `ok`; if `ok` is False show a small warning instead of the card (e.g. no API key). Use `st.spinner`.
   The explainer already caches repeated (query, product) pairs.
4. **Metrics footer:** retrieval latency (ms), LLM latency, LLM cost for this query (from the explainer's return/log).
5. **About tab:** the results table from `results/results.csv` (`st.dataframe`) so the instructor can see our evaluation in the app.
6. Robustness: empty query, no API key (show a warning instead of crashing), a method failing.

The explainer works without an API key (returns `ok=False` and a fallback message), so you can build the cards right away.

## How to test
```bash
python -m src.data.toy
streamlit run app.py
```
Try: normal query, empty query, very long query, a Turkish query, no `.env` file.

## Definition of done
- [ ] All 6 items work on the real data with all merged methods.
- [ ] App starts in < 30 s on second launch (embedding cache).
- [ ] README "Run" section is a single command after setup, tested on a fresh clone.
- [ ] 3 prepared demo queries (agree with Bayram) where compare mode shows a clear difference.

## Report sections 8 & 9
- **8 Team & Roles:** the role table – must match the Excel registration exactly (name, role, component, report section, presentation part).
- **9 References & AI Usage:** references list from Abdulkader's `docs/references.md`, and the AI Usage table built from `docs/ai_usage.md` – one row per use, with "how it was checked" filled in. Remind everyone to log their uses; this is graded hard (missing = max 50).

## Example AI prompt
```
I have a Streamlit app for product search (code below). Each retriever has
search(query, k) -> list of Result(product_id, score). `texts` maps product_id -> text.

<paste app.py>

Add:
1. a "Compare" mode with two columns: left = retrievers["BM25"], right = a selectable method;
   mark with a 🆕 badge the products that appear only on the right.
2. an "Explain matches" button that calls explain(query, text) for the top 5 results and shows
   ✓ matched and ✗ missing lists from the returned dict; cache results with st.cache_data.
3. a footer with retrieval latency in ms.
Keep the existing structure. Return the full app.py.
```
Run it, click through everything, and log the AI use.
