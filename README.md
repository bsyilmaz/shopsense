# ShopSense: Explainable Semantic Product Search with Hybrid Retrieval

SWE015 Final Project · Group 9 · Team **techstars** · Topic T10 – Semantic Search and Matching

A user types what they want in their own words ("wireless cheap earbuds that don't fall out while running").
ShopSense returns a ranked list of products and explains each match.

```
query → TF-IDF / BM25  ─┐
      → dense embeddings ┴→ hybrid fusion (RRF) → cross-encoder reranker → LLM explanation → Streamlit UI
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then put your own API key in .env (Windows: copy .env.example .env)
```

Data (once): download the two ESCI files into `data/` as described in [data/README.md](data/README.md), then

```bash
python -m src.data.prepare_esci    # builds data/products.parquet, data/queries.parquet, data/qrels.parquet
python -m src.eval.run_eval        # optional: results/results.csv (shown in the app's About view)
```

No real data yet? `python -m src.data.toy` writes a 20-product fake dataset instead.

## Run

```bash
streamlit run app.py
```

Opens in the browser at http://localhost:8501. The first start downloads the models from Hugging Face and
embeds the products (a few minutes); later starts use the embedding cache. For a faster start, put
`SHOPSENSE_EXTRA_DENSE=` in `.env` (skips the two comparison dense models).
The app works without an API key; only the "Explain matches" cards then show as unavailable.

In the app: **Search** (one method), **Compare** (baseline vs. our best method, 🆕 = found only on the
right), **Explain matches** (LLM ✓/✗ cards with latency and cost), **About** (evaluation table).

## Team docs

- **[docs/WORKFLOW.md](docs/WORKFLOW.md)** – branches, Pull Requests, merging, timeline
- **[docs/tasks/](docs/tasks/)** – one detailed task file per member, with example AI prompts
- **[docs/ai_usage.md](docs/ai_usage.md)** – AI usage log (report heading 9)

## Tests

```bash
pytest -q        # also runs automatically on every Pull Request
```

## Project structure

| Path | What it is | Owner |
|---|---|---|
| `app.py` | Streamlit interface | Fares |
| `src/data/prepare_esci.py` | Dataset subset, cleaning, test set | Mehmet Emin |
| `src/retrieval/base.py` | Common `Retriever` interface (everyone uses it) | Bayram |
| `src/retrieval/tfidf.py`, `bm25.py` | Baseline rankers | Enes |
| `src/retrieval/dense.py` | Embedding models + FAISS | Kutay |
| `src/retrieval/hybrid.py`, `rerank.py` | RRF fusion + cross-encoder | Abdulkader |
| `src/explain/llm_explainer.py` | LLM match explanations, cost/latency log | Bayram |
| `src/explain/check_explanations.py` | Explanation quality check (prompt v1 vs v2) | Bayram |
| `src/value/gain_value.py` | Gain & Value figures for report section 6 | Bayram |
| `src/eval/metrics.py`, `run_eval.py` | Recall@k, MRR, nDCG, latency | Mehmet Emin |

## Data

Amazon Shopping Queries Dataset (ESCI) – see `data/README.md`. Data files and model weights are **not** committed.

## Team

| Member | Role |
|---|---|
| Bayram Selim Yılmaz | Team Leader / AI & LLM |
| Fares Mahmoud Hafez Fares | Frontend / Integration |
| Mehmet Emin Akkaya | Data & Evaluation |
| Enes Özbek | Baseline rankers |
| Kutay | Embeddings & vector index |
| Abdulkader Barakat | Hybrid search & reranker, literature |
