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
cp .env.example .env               # then put your own API key in .env
```

## Run

```bash
python -m src.data.toy             # tiny fake data – lets you start before the real data is ready
python -m src.data.prepare_esci    # once: builds data/products.parquet, data/queries.parquet, data/qrels.parquet
streamlit run app.py               # the application
```

Evaluation (fills the results table in the report):

```bash
python -m src.eval.run_eval
```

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
