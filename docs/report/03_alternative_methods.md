# 3. Alternative Methods

*Author: Abdulkader Barakat. Every number in this section is from our own runs: the test-split
numbers come from `results/results.csv` (30 November, 400 test queries), the tuning numbers from the
development split (100 queries).*

## 3.1 The alternatives

We considered five ways to rank products for a free-text query. Four are implemented and measured on
the same test set through the same interface; the fifth is described only.

| # | Approach | How it works | Implemented? |
|---|---|---|---|
| A | Keyword ranking (TF-IDF, BM25) | Scores products by the query words they contain [1] | Yes – baseline |
| B | Dense retrieval | Embeds query and products with a bi-encoder and ranks by cosine similarity [2, 3] | Yes |
| C | Hybrid retrieval | Fuses the BM25 and dense rankings with Reciprocal Rank Fusion [4] | Yes |
| D | Hybrid + cross-encoder reranking | A cross-encoder rescores the top 50 hybrid candidates [5] | Yes – **chosen** |
| E | LLM as the ranker | Send the query and candidate products to an LLM and ask it to order them | No – described only |

## 3.2 Comparison

Quality and latency are measured on the 400 test queries (section 5). Cost, privacy and effort are
our assessment of each design.

| Criterion | A: BM25 | B: Dense (bge-small) | C: Hybrid (RRF) | D: Hybrid + reranker | E: LLM as ranker |
|---|---|---|---|---|---|
| nDCG@10 | 0.6069 | 0.6805 | 0.6646 | **0.7109** | not measured |
| Recall@10 | 0.5198 | 0.5821 | 0.5730 | **0.6118** | not measured |
| MRR | 0.6571 | 0.7340 | 0.7150 | **0.7793** | not measured |
| Recall@50 (candidates for a second stage) | 0.7914 | 0.8712 | **0.8743** | 0.8743 | – |
| Median latency per query | 14.6 ms | 22.3 ms | 37.7 ms | 580.1 ms | at least one LLM call per search; one explanation call alone took a median of 1.0 s (section 6) |
| Cost per query | none (local) | none (local) | none (local) | none (local) | paid per token for every search |
| Privacy | all data local | all data local | all data local | all data local | every query and candidate text leaves the machine |
| Handles different wording | No | Yes | Yes | Yes | Yes |
| Handles exact words (brands, model numbers) | Yes | Weaker | Yes | Yes | Yes |
| Implementation effort | Low | Medium (model, index, cache) | Medium | Medium–high (second model, slower) | Low to write, hard to evaluate and to keep cheap |

**What the measurements show.**

- Dense retrieval clearly beats keyword ranking (nDCG@10 0.6805 vs. 0.6069).
- The hybrid alone is *not* better than dense alone in the top 10 (0.6646 vs. 0.6805): fusing in the
  weaker BM25 ranking pulls some good dense results down. Its advantage is at depth – it has the
  highest Recall@50 (0.8743), which is what a second stage needs.
- The cross-encoder on top of the hybrid gives the best result on every quality metric
  (nDCG@10 0.7109, +17.1% relative to BM25 and +4.5% relative to dense alone), at the price of
  latency: 580 ms instead of 38 ms per query on our GPU laptop.

## 3.3 Why we chose D, and how we tuned it

We chose **hybrid + reranker** as the default method because it gives the best ranking quality while
keeping every query and the whole catalogue on the local machine, with no cost per search. Its
latency stays under one second on a machine with a GPU. Alternative E was rejected as the ranker for
three reasons: it adds a paid API call and at least a second of latency to every search, it sends
all queries to a third party, and LLM output is harder to evaluate reproducibly than a score. We
still use an LLM, but only where it adds something the rankers cannot: explaining a result.

The simpler methods stay available in the app, so a shop without a GPU can pick dense retrieval
(22 ms per query, second-best quality).

**Embedding model (development split, 100 queries).** Three open-source bi-encoders were compared
with the same pipeline (`docs/dense_evaluation.md`); the choice was confirmed on the test split.

| Model | nDCG@10 (dev) | Recall@10 (dev) | nDCG@10 (test) | Recall@10 (test) |
|---|---|---|---|---|
| `BAAI/bge-small-en-v1.5` – **chosen** | 0.6529 | 0.5400 | 0.6805 | 0.5821 |
| `all-MiniLM-L6-v2` | 0.5977 | 0.5121 | 0.6265 | 0.5244 |
| `paraphrase-multilingual-MiniLM-L12-v2` | 0.4702 | 0.3579 | 0.4979 | 0.4051 |

**Fusion settings (development split).** We searched rrf_k ∈ {10, 30, 60} and candidates per
retriever ∈ {20, 50, 100}. The rule, fixed before looking at the results, was the highest nDCG@10 on
the development split: rrf_k = 30 with 100 candidates (0.6489). The grid is flat – all nine settings
lie between 0.6429 and 0.6489 – so with 100 queries these differences may be noise; the setting is
not critical.

**Number of reranked candidates (development split, CPU-only laptop, Intel Core i7-7700HQ).**

| Candidates reranked | nDCG@10 | Recall@10 | Median latency per query |
|---|---|---|---|
| 0 (hybrid only) | 0.6489 | 0.5420 | 49.7 ms |
| 20 | 0.6675 | 0.5463 | 1,945 ms |
| **50 – chosen** | **0.6713** | **0.5650** | 3,957 ms |
| 100 | 0.6688 | 0.5628 | 6,998 ms |

Reranking 50 candidates gave the best quality; 100 was slower and not better. This table also shows
the cost of the reranker without a GPU: about four seconds per query. On our evaluation machine with
a GPU the same setting takes 543 ms (development split) and 580 ms (test split).

## 3.4 Model choice: commercial or open-source

**Ranking models: open-source, run locally.** The embedding model and the cross-encoder are small
open-source models from the Hugging Face Hub. They are free per query, fast enough on one laptop,
and the catalogue and the queries never leave the machine. A commercial embedding API would add a
cost per query and per catalogue update and would send the catalogue to a third party, with no
evidence that we need it at this catalogue size.

**Explanation model: a commercial API.** For the explanations we compared three options.

| Criterion | Small commercial API model (chosen: DeepSeek `deepseek-flash`) | Another commercial API (e.g. OpenAI `gpt-4o-mini`) | Open-source LLM run locally (e.g. through Ollama) |
|---|---|---|---|
| Cost | Measured: $0.00094 per search with top-5 explained (upper bound, section 6) | Listed at $0.15 / $0.60 per 1M input / output tokens on the provider's pricing page (24 Nov 2026); not measured by us | No API cost; needs local hardware |
| Latency | Measured: median 1.0 s per explanation, 1.2 s for five in parallel | Not measured | Not measured; would share the laptop GPU with the ranking models |
| Privacy | Query and top-5 product texts are sent to the provider | Same | Everything stays local |
| Quality | Measured: 100% of 20 explanations judged correct, 5% with an invented feature (section 6) | Not measured | Not measured |
| Effort | One API key; the standard OpenAI-compatible client | Same client, different endpoint | Model download, serving and prompt adaptation |

We chose a commercial API because the explanation needs careful reading of a product text against
several requirements, the per-search cost is below a tenth of a cent, and it needs no extra hardware.
We chose DeepSeek's `deepseek-flash` among the commercial options because it is a small, low-priced
model with JSON output, and we switched its thinking mode off, because the task is short extraction.
We measured this choice on 10 development pairs (`results/thinking_trial.csv`): with thinking on, the
mean output grew from 37 to 415 tokens, the median latency from 1.2 s to 2.6 s and the mean cost per
explanation from $0.00017 to $0.00063. The data sent is not personal: a search query and public
product descriptions. Because the explainer uses the OpenAI-compatible interface, switching to
another provider or to a local model through Ollama is a change of three lines in `.env`; we did not
measure those alternatives.

**Prompt (measured alternative).** We compared two prompt versions on the same 20 (query, product)
pairs: the first, simple prompt (v1) and a stricter prompt that tells the model to split the query
into requirements and to count a requirement as matched only if the product text supports it (v2).
With v1, 80% of the explanations were judged correct and 15% contained an invented feature; with v2,
100% and 5%. The app uses v2.
