# Task 04 – Hybrid Search, Reranker & Literature · Abdulkader Barakat

**Role:** Research & Literature · **Branch:** `feature/hybrid-rerank`
**Files you own:** `src/retrieval/hybrid.py`, `src/retrieval/rerank.py`
**Report:** Section 2 – Literature Review, Section 3 – Alternative Methods · **Presentation:** literature + alternatives table
**Deadline:** code merged by **Mon 30 Nov** (you can start today on toy data; BM25/Dense arrive 27–28 Nov)

## Part A – Hybrid search (`hybrid.py`)
Reciprocal Rank Fusion: for each retriever take the top `candidates` (default 50);
`score(p) = Σ_retrievers 1 / (rrf_k + rank(p))` with `rrf_k = 60`, ranks starting at 1. Return the top-k.
- Products found by only one retriever still get their single term.
- Tune `rrf_k` ∈ {10, 30, 60} and `candidates` ∈ {20, 50, 100} on the **dev** split only; report the grid.

## Part B – Cross-encoder reranker (`rerank.py`)
- Take the top `candidates` (default 50) from `first_stage`, score each `(query, product_text)` pair with
  `sentence_transformers.CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")`, sort, return top-k.
- Truncate product text (e.g. first 512 tokens / 2000 chars).
- Measure the extra latency per query – the reranker is the slowest step; this trade-off is a key point in section 3.
- Optional if time: try `candidates` = 20 vs 50 vs 100 (quality vs latency curve).

## Part C – Literature (Section 2, at least 5 papers – aim for 6–7)
Every paper must be **opened and checked** on Google Scholar / arXiv / ACL Anthology. A non-existent or misquoted reference gives the whole team 0.
Suggested topics (find the original paper for each, verify the authors/venue/year yourself):
- BM25 / probabilistic relevance framework (Robertson & Zaragoza)
- Sentence-BERT (Reimers & Gurevych)
- Dense Passage Retrieval (Karpukhin et al.)
- Reciprocal Rank Fusion (Cormack et al.)
- Cross-encoder reranking with BERT (Nogueira & Cho, passage re-ranking)
- The ESCI Shopping Queries dataset paper (Reddy et al.)
- An embedding benchmark (e.g. MTEB) or ColBERT as a related alternative
For each: 3–4 sentences – what it proposes, what result it reports, **how it relates to our system**.

## Part D – Alternative Methods (Section 3)
Table with ≥3 approaches × criteria (quality, latency, cost per query, privacy, implementation effort), e.g.:
TF-IDF/BM25 · dense only · hybrid · hybrid + reranker · LLM-only ranking (send candidates to GPT and ask it to rank).
Quality and latency numbers come from `results/results.csv` (our runs). Then justify the final choice and the model choice (open-source local models vs. commercial API: cost, privacy, latency).

## How to test
```bash
python -m src.data.toy && pytest -q     # Hybrid and reranker tests PASS once BM25 + Dense are merged
```
Before BM25/Dense are merged, test your fusion with `HybridRetriever([TfidfRetriever(), TfidfRetriever(ngram_range=(1,2))])`.

## Definition of done
- [ ] Tests pass for both classes.
- [ ] Dev-split grid for `rrf_k`/`candidates` pasted in the PR.
- [ ] `docs/references.md` with full verified citations + link for each paper.
- [ ] Section 2 and 3 drafts by Thu 3 Dec.

## Example AI prompts
Code:
```
Implement Reciprocal Rank Fusion and a cross-encoder reranker in Python for this interface:
<paste src/retrieval/base.py>
<paste src/retrieval/hybrid.py and src/retrieval/rerank.py>
Fill in the search() methods. RRF: score = sum over retrievers of 1/(rrf_k + rank), rank from 1,
candidates per retriever = self.candidates. Reranker: sentence_transformers CrossEncoder.predict
on (query, text[:2000]) pairs for the first-stage top self.candidates, sort descending.
Return complete files with short comments.
```
Literature (use the AI only to **find** candidates, then verify each one yourself):
```
List key academic papers on (1) hybrid lexical + dense retrieval and (2) cross-encoder reranking
for product search. For each give title, authors, year and venue. I will verify each on
Google Scholar, so only list papers you are confident exist.
```
Log both uses in `docs/ai_usage.md`, including "every paper opened and verified on Google Scholar".
