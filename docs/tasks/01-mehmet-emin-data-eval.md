# Task 01 – Data & Evaluation · Mehmet Emin Akkaya

**Role:** Data Engineer · **Branches:** `feature/data`, then `feature/eval`
**Files you own:** `src/data/prepare_esci.py`, `src/eval/metrics.py`, `src/eval/run_eval.py`
**Report:** Section 5 – Implementation & Results · **Presentation:** dataset, test set, results table

You are on the critical path: nobody can measure real numbers until your data is merged. **Data first (by Fri 27 Nov), evaluation second (by Sat 28 Nov).**

## Part A – Dataset (`feature/data`)

### What to build
A small, clean subset of the Amazon Shopping Queries Dataset (ESCI) in three files with fixed columns (other members depend on these names – do not rename):

| File | Columns |
|---|---|
| `data/products.parquet` | `product_id` (str), `text` (str) |
| `data/queries.parquet` | `query_id`, `query` (str) |
| `data/qrels.parquet` | `query_id`, `product_id`, `relevance` (int: E=3, S=2, C=1, I=0) |

### Steps
1. Download from github.com/amazon-science/esci-data → `shopping_queries_dataset/`:
   `shopping_queries_dataset_examples.parquet` and `shopping_queries_dataset_products.parquet` into `data/`.
   Read the dataset's LICENSE and note it for the report.
2. Run `python -m src.data.prepare_esci`. The draft already filters `us` locale, the "small version", the `test` split, and samples 500 queries.
3. Check and improve:
   - Size: indexing all products with an embedding model must take minutes on a laptop, not hours. If there are more than ~20k products, lower `N_QUERIES`.
   - Cleaning: HTML, empty titles, duplicated products, extremely long text (cut at 3000 chars).
   - Queries with **no** Exact (3) product make Recall undefined – drop them and report how many you dropped.
4. **Dev/test split:** add a column `split` to `queries.parquet` (e.g. 100 `dev`, 400 `test`, fixed seed 42). Others tune on `dev`; the final table uses only `test`.
5. Print and save a short data summary (`results/data_summary.txt`): #products, #queries, labels per query, average text length.

### Definition of done
- [ ] Running the script twice gives identical files (fixed seed).
- [ ] `pytest -q` passes; `python -m src.eval.run_eval` runs with TF-IDF on the real data.
- [ ] `data/README.md` updated with exact numbers and license.
- [ ] Data files are NOT committed (`.gitignore` handles it) – instead teammates run your script.

## Part B – Evaluation (`feature/eval`)

### What to build
`run_eval.py` produces the main table of the report: every method × Recall@10, MRR, nDCG@10, median latency.

### Steps
1. Evaluate only on `split == "test"` queries (add a `--split` argument, default `test`).
2. Add Recall@50 too (it shows whether the first stage finds candidates for the reranker).
3. Latency: measure per query; report median and p95. Run once to warm up before measuring.
4. Save `results/results.csv` **and** `results/per_query.csv` (method, query_id, metrics) – Bayram and Abdulkader need it for error analysis.
5. Write `results/env.txt`: CPU/GPU, Python version, date – so latency numbers are reproducible.

### Definition of done
- [ ] `tests/test_metrics.py` still passes; add a test for Recall@50 or p95 if you change logic.
- [ ] One command reproduces the whole table: `python -m src.eval.run_eval`.
- [ ] The relevance threshold choice (Exact only = 3) is explained in a comment and in the report.

## Report section 5 – what to write
Data source + license, preprocessing, subset size and why, test set construction, metric definitions (with formulas), the final results table (copied from `results/results.csv`), hardware. ~1.5 pages.

## Example AI prompt
```
I am building a semantic product search project in Python. I have the Amazon ESCI dataset
(shopping_queries_dataset_examples.parquet with columns query_id, query, product_id,
product_locale, esci_label, small_version, split; and shopping_queries_dataset_products.parquet
with product_id, product_title, product_description, product_bullet_point, product_locale).

Here is my current script:
<paste src/data/prepare_esci.py>

Please improve it so that:
1. it drops queries that have no product labelled 'E',
2. it adds a 'split' column to queries (100 dev / rest test, seed 42),
3. it writes a short summary (counts, avg text length) to results/data_summary.txt.
Keep the output column names exactly the same. Explain each change briefly.
```
Then: read every line, run it, check the numbers make sense, and add a row to `docs/ai_usage.md`.
