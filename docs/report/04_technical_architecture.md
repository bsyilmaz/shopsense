# 4. Technical Architecture

*Author: Kutay Büyükdereci.*

ShopSense combines lexical search, semantic search, hybrid ranking and LLM-based explanations in a
single product search system. Figure 1 shows every component and the data flow from the user's query
to the output; the diagram source is `docs/architecture.drawio`.

![ShopSense Technical Architecture](../architecture.png)

*Figure 1. ShopSense system architecture.*

## 4.1 Models and services

| Component | Model / library | Open-source or API | Precision | Where it runs | Code |
|---|---|---|---|---|---|
| TF-IDF baseline | scikit-learn `TfidfVectorizer` | open-source library, no neural model | – | local, CPU | `src/retrieval/tfidf.py` |
| BM25 baseline | `rank_bm25.BM25Okapi` (k1 = 1.5, b = 0.75) | open-source library, no neural model | – | local, CPU | `src/retrieval/bm25.py` |
| Dense retriever | `BAAI/bge-small-en-v1.5` (384-dimensional embeddings) via `sentence-transformers` | open-source, Hugging Face Hub | FP32 | local; GPU if PyTorch sees one, otherwise CPU | `src/retrieval/dense.py` |
| Vector index | FAISS `IndexFlatIP` (exact search on normalised vectors = cosine similarity) | open-source library | FP32 vectors | local, CPU (`faiss-cpu`) | `src/retrieval/dense.py` |
| Hybrid fusion | Reciprocal Rank Fusion, rrf_k = 30, 100 candidates per retriever | own implementation | – | local, CPU | `src/retrieval/hybrid.py` |
| Reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2`, rescores the top 50 fused candidates | open-source, Hugging Face Hub | FP32 | local; GPU if available, otherwise CPU | `src/retrieval/rerank.py` |
| Explanations | `deepseek-flash` (DeepSeek-V4.1-Flash), thinking mode off, JSON output | commercial API (DeepSeek, OpenAI-compatible endpoint) | not disclosed by the provider | external service | `src/explain/llm_explainer.py` |
| Interface | Streamlit | open-source library | – | local | `app.py` |

The only external service is the DeepSeek API. It receives the query and the text of the top products
that the user asked to explain; the catalogue, the indexes and all ranking models stay on the local
machine. No model weights are stored in the repository: the two neural models are downloaded from the
Hugging Face Hub on the first start.

## 4.2 Components

### Data preparation
The Amazon ESCI dataset is processed with Pandas (`src/data/prepare_esci.py`). The prepared dataset
contains 10,063 products and 500 queries, divided into 100 development and 400 test queries.
Products, queries and relevance labels are stored in Parquet files.

### Lexical retrieval
TF-IDF and BM25 provide keyword-based search. These methods serve as baselines for comparison with
semantic retrieval, and BM25 is also one of the two inputs of the hybrid.

### Dense retrieval
Dense retrieval converts product texts and user queries into numerical embeddings. Three embedding
models were evaluated on the development set; `BAAI/bge-small-en-v1.5` was selected because it
achieved the highest Recall@10 and MRR there (`docs/dense_evaluation.md`). It produces 384-dimensional
embeddings. FAISS `IndexFlatIP` performs exact cosine-similarity search on normalised FP32 vectors.
Product embeddings are computed once and cached in local NumPy files, so later starts are fast.

### Hybrid retrieval
Reciprocal Rank Fusion (RRF) combines the BM25 and dense rankings. It takes the top 100 candidates
from each retriever and uses an RRF constant of 30; both values were tuned on the development split.

### Reranking
The cross-encoder `cross-encoder/ms-marco-MiniLM-L-6-v2` reads the query and a product text together
and outputs a relevance score. It rescores the top 50 fused candidates and returns them in the new
order. It runs locally in FP32, on the GPU when one is available and on the CPU otherwise
(`src/retrieval/device.py`; the choice can be forced with `SHOPSENSE_DEVICE`).

### LLM explanations
On request, `deepseek-flash` is called through the DeepSeek API to explain the top results (five by
default). For each product it returns the requirements of the query that the product text supports
(*matched*), those it does not support or does not mention (*missing*) and a short summary, as JSON.
The five calls run in parallel. Results are cached per (query, product, prompt), every call is logged
with tokens, latency and cost, and if the key is missing or a call fails the app shows the results
without the explanation instead of stopping. The precision of the API model is not disclosed.

### User interface and data flow
1. The user types a query in the Streamlit app and chooses a method (or the compare view).
2. The query goes to the selected ranker. For the full pipeline: BM25 and the dense retriever each
   return 100 candidates → RRF merges them → the cross-encoder reorders the top 50 → the top 10 are shown.
3. If the user clicks "Explain matches", the query and the texts of the top products are sent to the
   LLM; the answers are shown as ✓ / ✗ cards under each product.
4. The footer shows the measured retrieval latency, and the LLM latency and cost for this query.

The compare view runs the baseline and the selected method on the same query and marks the products
that only the second method found.

### Evaluation
The evaluation pipeline (`src/eval/run_eval.py`) measures Recall@10, Recall@50, MRR, nDCG@10, median
latency and p95 latency for every method through the same interface the app uses. The development
set is used for model selection and tuning, the separate test set only for the final table (section 5).
