# ShopSense: Explainable Semantic Product Search with Hybrid Retrieval

SWE015 Final Project · Group 9 · Team **techstars** · Topic T10 – Semantic Search and Matching

A user types what they want in their own words ("wireless cheap earbuds that don't fall out while running").
ShopSense returns a ranked list of products and explains each match.

```
query → TF-IDF / BM25  ─┐
      → dense embeddings ┴→ hybrid fusion (RRF) → cross-encoder reranker → LLM explanation → Streamlit UI
```

Result on our test set (400 queries, 10,063 products): nDCG@10 **0.7109** for hybrid + reranker against
**0.6069** for BM25 (+17.1%). Full table: [results/results.csv](results/results.csv); report: [docs/report/](docs/report/);
2-minute video: https://youtu.be/ttOLwBuVVys.

## Setup

Python 3.11 or 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
```

On Windows, clone into a short path (for example `C:\shopsense`): PyTorch contains very long file
names, and `pip install` fails in a deeply nested folder unless long paths are enabled.

Put your DeepSeek API key in `.env` (`OPENAI_API_KEY=...`). The key is only needed for the
"Explain matches" cards; search and comparison work without it.

The prepared dataset (10,063 products, 500 queries, labels) and the product embeddings of the main
model are included in `data/`, so nothing else has to be downloaded by hand.

## Run

```bash
streamlit run app.py
```

Opens in the browser at http://localhost:8501. The first start downloads two small models from the
Hugging Face Hub (about 220 MB in total) and takes about a minute; later starts are faster.

In the app: **Search** (one method), **Compare** (baseline vs. our best method, 🆕 = found only on the
right), **Explain matches** (LLM ✓/✗ cards with latency and cost), **About** (evaluation table).

Queries to try: `tv for cars`, `square neck dresses for women`, `blocked christmas words` (the
keyword baseline misses these), and `ecografo` (a failure: Spanish query, English models).

**Speed.** Everything runs on a CPU. With the full pipeline the reranker then needs a few seconds per
query; choose "Dense (bge-small-en-v1.5)" or "Hybrid (BM25 + Dense)" in the Method box for instant
answers. With an NVIDIA GPU and a CUDA build of PyTorch the app uses the GPU automatically
(about 0.6 s per query with the reranker). `SHOPSENSE_DEVICE=cpu` in `.env` forces the CPU.

**Comparison models.** `.env.example` sets `SHOPSENSE_EXTRA_DENSE=` so that the app loads only the main
embedding model. Remove that line to also load the two comparison models (their product embeddings
are computed on the first start, which takes several minutes on a CPU).

## Reproduce the results

```bash
pytest -q                                   # 46 tests; also run automatically on every Pull Request
python -m src.eval.run_eval --split dev     # tuning numbers → results/results_dev.csv
python -m src.eval.run_eval                 # final table on the test split → results/results.csv
python -m src.value.failure_examples        # results/failure_examples.md
python -m src.explain.check_explanations generate   # needs the API key
python -m src.value.explain_sample                  # needs the API key: cost and latency of explanations
python -m src.value.gain_value              # results/gain_value.md
```

To see all seven rows of the table, remove `SHOPSENSE_EXTRA_DENSE=` from `.env` first. The files in
`results/` are the output of our own final run (30 November 2026); `results/env.txt` describes the machine.

To rebuild the dataset from the original ESCI files, download them as described in
[data/README.md](data/README.md) and run `python -m src.data.prepare_esci`. A 20-product fake dataset for
quick experiments: `python -m src.data.toy` (it overwrites the files in `data/`).

## Report, slides and video

```bash
pip install markdown
python scripts/build_report.py --video <link>   # docs/report/ShopSense_Report.pdf
python scripts/build_slides.py                  # docs/presentation/ShopSense_Presentation.pdf
```

Both scripts print to PDF with an installed Chrome or Edge. Video script: [docs/video_script.md](docs/video_script.md).

## Project structure

| Path | What it is | Owner |
|---|---|---|
| `app.py` | Streamlit interface | Fares |
| `src/data/prepare_esci.py` | Dataset subset, cleaning, dev/test split | Mehmet Emin |
| `src/eval/metrics.py`, `run_eval.py` | Recall@k, MRR, nDCG, latency | Mehmet Emin |
| `src/retrieval/base.py`, `registry.py` | Common `Retriever` interface; builds all methods | Bayram |
| `src/retrieval/tfidf.py`, `bm25.py` | Baseline rankers | Enes |
| `src/retrieval/dense.py` | Embedding models + FAISS | Kutay |
| `src/retrieval/hybrid.py`, `rerank.py` | RRF fusion + cross-encoder | Abdulkader |
| `src/explain/llm_explainer.py` | LLM match explanations, cost/latency log | Bayram |
| `src/explain/check_explanations.py` | Explanation quality check (prompt v1 vs v2) | Bayram |
| `src/value/` | Gain & Value figures, failure examples, explanation cost sample | Bayram |
| `docs/report/` | The report, one file per required heading | all |
| `docs/architecture.png` | Architecture diagram (source: `architecture.drawio`) | Kutay |
| `docs/ai_usage.md` | AI usage log (report heading 9) | all |
| `results/` | Output files of the final run | – |

Team workflow: [docs/WORKFLOW.md](docs/WORKFLOW.md); per-member tasks: [docs/tasks/](docs/tasks/).

## Data and models

Amazon Shopping Queries Dataset (ESCI), Apache License 2.0 – see [data/README.md](data/README.md).
The repository contains only our small prepared subset. No model weights and no API keys are
committed; models are downloaded from the Hugging Face Hub.

## Team

| Member | Role |
|---|---|
| Bayram Selim Yılmaz | Team leader; LLM explanations, cost and latency logging |
| Fares Mahmoud Hafez Fares | Streamlit interface, integration |
| Mehmet Emin Akkaya | Data and evaluation |
| Enes Özbek | TF-IDF and BM25 baselines |
| Kutay Büyükdereci | Embedding models and vector index |
| Abdulkader Barakat | Hybrid search and reranker, literature |
