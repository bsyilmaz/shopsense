# 3. Alternative Methods

*Author: Abdulkader Barakat. Figures come only from `docs/dense_evaluation.md`; test results are in
section 5; unmeasured points are marked [not measured].*

Section 2 surveyed the literature; here we ask which alternatives we weighed at each stage, and why.

## 3.1 First-stage lexical: TF-IDF or BM25

Both baselines share one tokenizer (`tokenize()` in `bm25.py`: lowercase word tokens, no stemming or stop
words), so the comparison isolates the scoring formula. TF-IDF scores by cosine similarity with sublinear
term frequency and 1–2-grams; BM25 [1] tunes saturation through *k1* and length normalisation through *b*
(*k1* = 1.5, *b* = 0.75), which matters for texts averaging 1,125.6 characters (section 5.1).

We kept both as baselines, neither as the final system: neither can score a product that shares no word
with the query (section 1). BM25 is the standard strong reference [1] and TF-IDF with bigrams catches
phrases single-term scoring misses, so the gain is not tested against one weak straw man. Both score the
catalogue per query (section 7), so the second baseline costs a table row.

## 3.2 Dense encoder: three models compared, three families rejected

Three pre-trained bi-encoders [2] ran on the same 100 development queries (10,063 products, 384
dimensions, `IndexFlatIP`, CPU):

| Model | Recall@10 | MRR | nDCG@10 | Median latency (ms) |
|---|---:|---:|---:|---:|
| all-MiniLM-L6-v2 | 0.5121 | 0.6511 | 0.5977 | 5.7463 |
| **bge-small-en-v1.5** | **0.5400** | **0.7601** | **0.6529** | 8.7341 |
| paraphrase-multilingual-MiniLM-L12-v2 | 0.3579 | 0.5544 | 0.4702 | 9.4649 |

*Development split; `docs/dense_evaluation.md`.*

BGE-small won every ranking metric for about 3 ms more median latency than MiniLM (8.7341 vs 5.7463 ms),
cheap against section 1's interactive target. The multilingual model, the natural option for the Turkish
demo queries, was weakest in English and we have no labelled Turkish queries, so it is a comparison row
only.

Fine-tuning on ESCI with a contrastive or triplet loss [2, 3] was not tried: no GPU, and our ESCI labels
are the evaluation ground truth, so training would leak into the test split (section 1 excludes training);
its effect is [not measured]. Larger encoders (768 or 1024 dimensions) raise CPU cost, while BGE-small
indexes the catalogue in 14.741 MB at 384 dimensions. e5-style models are only a configuration change
(`dense.py` already adds the `"query: "`/`"passage: "` prefixes), but the grid was frozen before the code
freeze (`docs/WORKFLOW.md`); their effect is [not measured].

## 3.3 Fusion: RRF, weighted sums, CombMNZ or learning to rank

A weighted sum of normalised scores needs a common scale (min-max maps each list's best to 1 and worst to
0; z-score assumes Gaussian scores) plus a weight per retriever – a second tuning problem. CombMNZ rewards
products returned by both lists but keeps the scale problem. Learning to rank fits weights from labels;
100 development queries seemed too few, and training is outside section 1's scope.

We used Reciprocal Rank Fusion [4], score(p) = Σ 1 / (*k* + rank): rank-only, so BM25's unbounded scores
and a cosine similarity in [−1, 1] never have to be compared, and it needs no training data – decisive
with only 100 tuning queries. Tuned on development, *k* = 30 with 100 candidates (section 5.3); [4] uses
*k* = 60. Its price is that margins vanish, so a product just below the cut-off in both lists can
outrank one a single retriever ranked first; accepted for robustness to two differently scaled rankers.
A normalised-score or CombMNZ fusion is the next comparison; it is [not measured].

## 3.4 Second stage: none, a cross-encoder, late interaction, or the LLM

No reranker orders the fused list: the cheapest option, and the hybrid row of section 5.5 measures it. A
cross-encoder [5] reads query and product text together, so it can attend from query words to product
words – which a bi-encoder cannot. The price is structural: product vectors cannot be pre-computed, so
every candidate costs one model pass per query. We rescore the top 50 fused candidates (text cut at 2,000
characters) on CPU (`rerank.py`); the cost is measured under the latency definition of section 5.4 and
reported in section 5.5.

Late interaction (ColBERT-style) pre-computes product token vectors and matches query tokens by
max-similarity, avoiding a per-candidate pass, but needs a token-level index instead of one vector per
product (currently 14.741 MB in total); its quality is [not measured]. The LLM as reranker would add an
API call to the critical path, scale cost with candidates, tie ranking to a model version and send up to
50 product texts off the machine instead of the five a shopper explains (section 4); it is
[not measured].

## 3.5 Explanations: the LLM and its non-LLM alternatives

A query-term template is exact and free but only echoes the shopper's words: for "earbuds that don't fall
out while running" it highlights nothing in a product that says "secure fit". BM25 overlap highlighting
explains the lexical baseline, not the dense match that produced the result. Review snippets are
unavailable: our subset ships titles, bullets and descriptions only (`data/README.md`). The LLM can state
which requirements the text supports (✓) and which it does not meet or mention (✗).

`llm_explainer.py` calls a chat model at temperature 0 with JSON output — in our final run a small
commercial model served through an OpenAI-compatible endpoint (`minimaxai/minimax-m3.1-flash` on NVIDIA
NIM; section 6.3), keeping prompt v1 beside v2 (explicit requirement extraction, strict grounding),
caching per (model, prompt, query, product) and falling back rather than raising without a key; its
price is one API call per explained product, and section 6 reports cost and latency.

An explanation must be trustworthy, so the LLM forced a check: every call gets an automatic grounded score
– the share of ✓ items with a content word in the product text after light stemming. It tests word overlap,
not meaning, and an explanation claiming nothing scores 1.0. The quality check (`check_explanations.py`)
samples 20 development pairs (half Exact, quarter Substitute, quarter Irrelevant, fixed seed), generates
both prompts and has members judge each row correct / partial / wrong and invented or not. The score
catches invention; the judgement tells whether v2 is better (section 6).

## 3.6 Interface and data scope

**Streamlit over a REST API.** The demo needs ✓/✗ cards, a side-by-side comparison with the keyword
baseline (🆕 marks) and per-query latency and cost; one Python process renders all three, caches the
indexes via `st.cache_resource` and starts with one command. A REST API would suit a real shop;
deployment is outside section 1's scope.

**A US/English subset over the full ESCI.** From the benchmark [6] (about 130 thousand queries, 2.6
million labels, three languages) we kept 500 English queries (100 development, 400 test) and the 10,063
products labelled for them (seed 42, section 5.1). The full ESCI small version would have meant hours of
CPU embedding and labels our English encoder cannot serve; sections 5.1 and 7 record the cost.

## 3.7 Decision summary

| Pipeline stage | Alternatives considered | Chosen | Reason (one line) |
|---|---|---|---|
| Lexical first stage | TF-IDF; BM25 | BM25 (+ TF-IDF baseline) | Saturation and length normalisation suit long text [1]. |
| Dense encoder | Bi-encoders; fine-tuned, larger, e5 models | BAAI/bge-small-en-v1.5 | Best dev nDCG@10 and MRR for ~3 ms more median latency. |
| Fusion | Score sums; CombMNZ; learning to rank; RRF | RRF, *k* = 30, 100 candidates | Rank-only: no score calibration, no training data [4]. |
| Second stage | None; cross-encoder; late interaction; LLM | Cross-encoder, top 50 | Reads query and product together, unlike a bi-encoder [5]; its latency price is measured in section 5.5 and it is not cheap on a CPU. |
| Explanations | Template; BM25 highlighting; snippets; LLM | LLM, prompt v2 | Only the LLM can state what is missing, not just word overlap. |
| Interface and data | REST API; Streamlit; full ESCI | Streamlit; 500-query US subset | One process, one command; CPU embedding in minutes, labels in English [6]. |