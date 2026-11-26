# 6. Gain and Value

*Author: Bayram Selim Yılmaz · Draft. Every number comes from our own run files and is produced by
`python -m src.value.gain_value` (→ `results/gain_value.md`) and
`python -m src.explain.check_explanations summarize` (→ `results/explanation_summary.csv`).
Replace each [bracket] with the value from those files; do not type numbers from anywhere else.*

## 6.1 What the user gains

| Gain for the user | Figure | Source file |
|---|---|---|
| Relevant products found in the top 10 (Recall@10) vs. keyword search | [+X.X%] relative to BM25 | `results/gain_value.md` §1 |
| First relevant product ranked higher (MRR) | [+X.X%] relative to BM25 | `results/gain_value.md` §1 |
| Overall ranking quality (nDCG@10) | [+X.X%] relative to BM25 | `results/gain_value.md` §1 |
| Product pages the shopper does not need to open to check a match | top-5 explained per search: [5] pages | design (explanations shown inline) |
| Explanations that are correct / contain an invented feature | [X%] / [X%] (prompt v2) | `results/explanation_summary.csv` |
| Improvement from prompt engineering | correct [v1 X% → v2 X%], invented [v1 X% → v2 X%] | `results/explanation_summary.csv` |
| Time to find the right product (optional user test) | [X s] saved per search ([X%] faster) | `results/gain_value.md` §3 |

## 6.2 What it costs

| Cost | Figure | Source file |
|---|---|---|
| LLM cost per explanation | [$0.0000X] | `results/gain_value.md` §2 |
| LLM cost per search (top-5 explained) | [$0.000X] | `results/gain_value.md` §2 |
| LLM cost per 1,000 searches | [$0.XX] | `results/gain_value.md` §2 |
| Retrieval + reranking cost | $0 per query – open-source models run locally on CPU | architecture (section 4) |
| Added latency: retrieval + rerank | [X ms] median vs. [X ms] for BM25 | `results/results.csv` |
| Added latency: explanations (5 in parallel) | [X ms] median wall time | `results/gain_value.md` §2 |

## 6.3 How each figure was calculated

- **Relative gain** = (system − BM25) / BM25 × 100, using the mean metric over the same test queries.
  The system is the method with the best nDCG@10 unless stated otherwise.
- **Cost per explanation** = input tokens × input price + output tokens × output price, with token
  counts returned by the API for every call (`results/llm_log.csv`) and the official price per 1M
  tokens for [gpt-4o-mini: $0.15 input / $0.60 output], OpenAI API pricing page, accessed [24 Nov 2026].
  Cost per search = 5 × mean cost per explanation.
- **Explanation correctness** = share of [20] sampled (query, product) pairs from the dev split
  (half Exact, quarter Substitute, quarter Irrelevant) whose explanation two team members judged
  fully correct; **invented feature** = share where the explanation claimed a feature absent from the
  product text. An automatic check (*grounded score*: share of claimed matches whose words appear in
  the product text) is reported alongside the human judgement.
- **Latency** = median over all test queries on [CPU model, RAM] (`results/env.txt`); explanation
  latency = median wall time of explaining the top-5 in parallel (`results/llm_batch_log.csv`).
- **Time saved (if the user test is done)** = mean seconds to find a target product with BM25 minus
  with ShopSense; [3] participants × [5] queries per method, same queries, order alternated.

## 6.4 Value in one paragraph (fill after the run)

For a shop with [10,000] searches per day, ShopSense would add about [$X] per day in LLM cost while
[raising the share of relevant products in the first ten results by X% relative to keyword search]
and showing shoppers, for each of the top five products, which parts of their request it meets – so
they do not have to open product pages to check. Retrieval and reranking run on open-source models
on ordinary hardware, so the shop keeps its catalogue and query data in-house; only the top-5 product
texts and the query are sent to the LLM API.
