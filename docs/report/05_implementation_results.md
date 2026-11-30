# 5. Implementation and Results

*Author: Mehmet Emin Akkaya · Values in [brackets] are filled in from the final run
(`scripts/final_run.ps1` → `results/results.csv`, `results/env.txt`). Do not type numbers from anywhere else.*

## 5.1 Data

We use the **Amazon Shopping Queries Dataset (ESCI)** (github.com/amazon-science/esci-data,
Apache License 2.0). Each row pairs a real Amazon search query with a product, labelled by human
annotators as **Exact** (the product is what was asked for), **Substitute** (it could replace it),
**Complement** (it goes with it) or **Irrelevant**. We map the labels to grades 3 / 2 / 1 / 0.

**Subset.** Indexing every product with an embedding model on a laptop CPU must take minutes, not
hours, so we build a fixed subset (`python -m src.data.prepare_esci`, seed 42):

1. Keep US (English) rows of the ESCI "small version" in its `test` split.
2. Sample 500 queries at random.
3. Keep the products that are labelled for these queries.

**Cleaning.** Product text = title + bullet points + description, with HTML tags removed, whitespace
collapsed and the text cut at 3,000 characters. Products without a title are removed, duplicate
product IDs are merged, and queries without any Exact product are dropped, because Recall and MRR are
undefined for them. Running the script twice gives byte-identical files.

| | Value |
|---|---|
| Products | 10,063 |
| Queries | 500 |
| Relevance labels | 10,125 (Exact 4,261 · Substitute 3,821 · Complement 359 · Irrelevant 1,684) |
| Labels per query (mean) | 20.25 |
| Queries dropped (no Exact product) / products removed (no title) | 0 / 0 |
| Average product text length | 1,125.6 characters |

*Source: `results/data_summary.txt`.* 24 products share their text with another product; we keep them,
because each has its own label.

Because the catalogue contains only products that are labelled for one of the sampled queries, it is
small (10,063 products) compared with a real shop. Retrieval is therefore easier than in production, and
the absolute numbers below should be read as a comparison between methods, not as expected shop
performance.

## 5.2 Test set: development and test split

The 500 queries are split at random (seed 42) into **100 development queries** and **400 test queries**.
All tuning (choice of the dense model, RRF constant and number of fused candidates) used only the
development queries; **every number in the results table comes from the 400 test queries**, which were
not used for any decision. This prevents us from choosing settings that happen to fit the test queries.

## 5.3 Implemented methods

All methods implement the same `Retriever` interface (`fit(products)`, `search(query, k)`) and are built
by one registry (`src/retrieval/registry.py`), so they run on identical inputs and are evaluated by the
same script. Section 4 describes the architecture; the settings used for the results are:

| Method | Implementation | Settings |
|---|---|---|
| TF-IDF | scikit-learn `TfidfVectorizer`, cosine similarity | word 1–2-grams, sublinear tf, min_df = 1, shared tokenizer |
| BM25 | `rank_bm25.BM25Okapi` | k1 = 1.5, b = 0.75, same tokenizer |
| Dense (main model) | `BAAI/bge-small-en-v1.5` embeddings, FAISS `IndexFlatIP` on normalised vectors (exact cosine search) | BGE query instruction prefix; model chosen on the dev split (`docs/dense_evaluation.md`) |
| Dense (comparison rows) | same pipeline with `all-MiniLM-L6-v2` and `paraphrase-multilingual-MiniLM-L12-v2` | reported for comparison only, not used inside the hybrid |
| Hybrid | Reciprocal Rank Fusion of BM25 and Dense (BGE-small) | rrf_k = 30, 100 candidates per method (tuned on dev) |
| Hybrid + reranker | cross-encoder `cross-encoder/ms-marco-MiniLM-L-6-v2` rescores the top hybrid candidates | 50 candidates |

## 5.4 Metrics

For a query *q*, let *R* be its Exact products (label 3) and *L* the ranked list returned by a method.

- **Recall@k** = |*R* ∩ top-k of *L*| / |*R*| — the share of the right products the shopper sees in the
  first k. We report k = 10 (the result page) and k = 50 (the candidates handed to the reranker).
- **MRR** (mean reciprocal rank) = 1 / rank of the first Exact product in the top 10 (0 if none),
  averaged over queries — how soon the first right product appears.
- **nDCG@10** = DCG@10 / IDCG@10, with DCG@10 = Σᵢ₌₁¹⁰ (2^relᵢ − 1) / log₂(i + 1). Unlike Recall and
  MRR, it uses all four grades, so a Substitute near the top still earns partial credit. IDCG@10 is
  the DCG of the ideal ordering of the query's labelled products.
- **Latency**: wall-clock time of one search (50 results), after one warm-up query; we report the
  median and the 95th percentile over the test queries. The LLM explanation is not included;
  section 6 reports its latency and cost.

Metrics are computed per query and averaged over the 400 test queries; the per-query values are saved
in `results/per_query.csv`, which the error analysis in section 7 uses.

**Why only Exact counts for Recall and MRR.** A Substitute is a different product than the one
requested; counting it as a hit would reward near misses. nDCG still gives Substitutes partial credit.

**Limitation of the labels.** ESCI labels only a few products per query, so a relevant product that
was never labelled counts as irrelevant. This affects all methods equally, but it lowers the absolute
values of every metric.

## 5.5 Results

Test split, 400 queries, 10,063 products (`results/results.csv`).

| Method | Recall@10 | Recall@50 | MRR | nDCG@10 | Median latency (ms) | p95 latency (ms) |
|---|---|---|---|---|---|---|
| TF-IDF | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| BM25 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Dense (bge-small-en-v1.5) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Dense (all-MiniLM-L6-v2) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Dense (paraphrase-multilingual-MiniLM-L12-v2) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hybrid (BM25 + Dense) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hybrid + reranker | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

[Two or three sentences on what the table shows, written after the final run: which method is best on
nDCG@10, how much the hybrid and the reranker add over BM25, and what the reranker costs in latency.]

**Targets from section 1.** nDCG@10 of the final system (hybrid + reranker) vs. BM25: [+X %] relative
(target [≥ 10 %]) → [met / not met]. Median retrieval + rerank latency: [X ms] (target [< 1 s]) →
[met / not met]. The explanation and cost targets are reported in section 6.

**Hardware** (`results/env.txt`): [CPU], [RAM], GPU: not used, [OS], Python [ ], torch [ ], date of
the run [ ]. Latency depends on this machine and was measured on one laptop only.

## 5.6 How to reproduce

```
python -m src.data.prepare_esci          # data subset → data/*.parquet, results/data_summary.txt
python -m pytest -q                      # tests
python -m src.eval.run_eval              # results/results.csv, per_query.csv, env.txt (test split)
python -m src.eval.run_eval --split dev  # tuning numbers (not reported as final results)
```

`scripts/final_run.ps1` runs these steps in order, followed by the failure examples and the
explanation check.
