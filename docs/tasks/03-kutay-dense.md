# Task 03 – Dense Embedding Search · Kutay

**Role:** Model / Retrieval Engineer · **Branch:** `feature/dense`
**Files you own:** `src/retrieval/dense.py`
**Report:** Section 4 – Technical Architecture (+ the architecture diagram) · **Presentation:** architecture and retrieval pipeline
**Deadline:** merged by **Sat 28 Nov**

## What to build
`DenseRetriever` implementing `src/retrieval/base.py`:
- `fit(products)`: encode product texts with `sentence_transformers.SentenceTransformer(model_name)`,
  `normalize_embeddings=True`, batch size 64, progress bar. Build `faiss.IndexFlatIP` (inner product = cosine on normalized vectors).
- **Cache**: save embeddings to `data/emb_<model>_<hash-of-product-ids>.npy`; load instead of recomputing if it exists. (Otherwise the app takes minutes to start.)
- `search(query, k)`: encode the query (same normalization), `index.search`, return `Result`s.
- Record and print: model name, embedding dimension, indexing time, index size in MB.

## Model comparison (this feeds the Alternative Methods table)
Run 3 models on the **dev** split, report Recall@10 / MRR / latency for each, pick one for the final system:

| Candidate | Why |
|---|---|
| `sentence-transformers/all-MiniLM-L6-v2` | small and fast baseline (default) |
| `BAAI/bge-small-en-v1.5` or `intfloat/e5-small-v2` | stronger retrieval-trained model of similar size |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | multilingual – lets us try Turkish queries in the demo |

Check each model card for required prefixes (e5 needs `"query: "` / `"passage: "`, bge recommends a query instruction) and implement them as options – wrong prefixes silently ruin results.

In `registry.py` ask Bayram to register the extra models as separate entries (e.g. `"Dense (bge-small)"`).

## How to test
```bash
python -m src.data.toy && pytest -q        # Dense tests must PASS
python -m src.eval.run_eval
```

## Definition of done
- [ ] Tests pass; second app start uses the cache (fast).
- [ ] Table of 3 models on dev split shared in the group (command + output in the PR).
- [ ] Architecture diagram (draw.io / Excalidraw, exported PNG in `docs/architecture.png`) showing every component, every model (name, open-source/API, precision e.g. FP32), and where each runs (laptop CPU vs. OpenAI API). **It must match the code.**

## Report section 4 – Technical Architecture (~1 page)
The diagram + one paragraph per component: data prep → BM25 / dense → RRF fusion → cross-encoder → LLM explainer → Streamlit. Include data flow from user query to screen.

## Example AI prompt
```
Implement a dense retriever in Python with sentence-transformers and faiss-cpu.
It must implement this interface exactly:

<paste src/retrieval/base.py>

Requirements:
- constructor(model_name, query_prefix="", passage_prefix="", batch_size=64)
- fit(products: DataFrame with product_id, text): encode with normalize_embeddings=True,
  cache embeddings as .npy in data/ keyed by model name and a hash of product ids,
  build faiss.IndexFlatIP. Print dimension and indexing time.
- search(query, k): return top-k Result(product_id, score) best first; k may exceed corpus size.
Return the complete file src/retrieval/dense.py with short comments.
```
Then: run the tests, make sure you can explain why normalized inner product = cosine similarity, and log the AI use.
