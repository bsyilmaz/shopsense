# 6. Gain and Value

*Author: Bayram Selim Yılmaz · Ranking figures come from `results/gain_value.md` (computed from
`results/results.csv` of the 2026-12-04 run). Explanation figures come from `results/llm_log.csv` and
`results/explanation_check.csv`. Two cells are still pending a human judgement and say so; the only
non-billed figure is the reference price in 6.2, and it is labelled as such.*

## 6.1 What the user gains

| Gain for the user | Figure | Source file |
|---|---|---|
| Relevant products found in the top 10 (Recall@10) vs. keyword search | **+17.7 %** relative to BM25 (0.5198 → 0.6118) | `results/gain_value.md` §1 |
| First relevant product ranked higher (MRR) | **+18.6 %** relative to BM25 (0.6571 → 0.7793) | `results/gain_value.md` §1 |
| Overall ranking quality (nDCG@10) | **+17.1 %** relative to BM25 (0.6069 → 0.7109) | `results/gain_value.md` §1 |
| Product pages the shopper does not need to open to check a match | top-5 explained per search: 5 pages | design (explanations shown inline) |
| Explanations that are correct / contain an invented feature | **pending** – 40 explanations (20 pairs × 2 prompts) are generated and ready; the blind human judgement is not finished | `results/explanation_check.csv` |
| Improvement from prompt engineering | **pending** – the automatic score cannot compare the prompts (6.3) | `results/explanation_check.csv` |
| Time to find the right product (optional user test) | not run (the brief marks the user test optional) | – |

The ranking gain is the part of the value claim that is fully measured: every user who sees the top ten
gets 17.7 % more of the products that exactly match the request, and the first exact hit appears 18.6 %
earlier in the list, with no change to what the shop has to run (open-source models, one CPU).

## 6.2 What it costs

| Cost | Figure | Source file |
|---|---|---|
| LLM cost per explanation | **$0.00011** (reference price, see 6.3) | `results/llm_log.csv` tokens |
| LLM cost per search (top-5 explained) | **$0.00054** | 5 × mean cost per explanation |
| LLM cost per 1,000 searches | **$0.54** | × 1,000 |
| LLM cost per 10,000 searches per day | **≈ $5.41** | × 10,000 |
| Retrieval + reranking cost | $0 per query – open-source models run locally on CPU; the price is paid in latency, not money | architecture (section 4) |
| Added latency: retrieval + rerank | **2,560.8 ms** median vs. 13.3 ms for BM25 (p95 3,715.2 ms) | `results/results.csv` |
| Added latency: explanations (top-5) | free preview endpoint: **~37 s per call**, queued; a parallel batch of 5 took 26–40 s wall time and only 1–5 of 5 calls succeeded | `results/llm_log.csv`, `results/llm_batch_log.csv` |

The money is negligible; the latency is not. That asymmetry is the honest summary of our cost model:
a shop can afford the API calls but, on a laptop CPU, not the cross-encoder's search time (section 7).

## 6.3 How each figure was calculated

- **Relative gain** = (system − BM25) / BM25 × 100, using the mean metric over the same 400 test queries.
  The system is the method with the best nDCG@10 on the test split, which is "Hybrid + reranker".
- **LLM cost — reference price.** Token counts are returned by the API for every call and logged with the
  call in `results/llm_log.csv` (mean over the 20 quality-check pairs: **578 input / 36 output tokens**
  for prompt v2, 453 / 80 for v1). The endpoint we used (NVIDIA NIM, model
  `minimaxai/minimax-m3.1-flash`) is a free preview and publishes **no per-token price**, so we price the
  measured token counts at the list prices of the commercial model in our plan, gpt-4o-mini
  ($0.15 input / $0.60 output per 1M tokens, OpenAI pricing page, accessed 24 Nov 2026). The result is a
  **reference price for the same traffic, not our billed cost** — it is the number a shop would pay for
  an equivalent commercial endpoint. Cost per search = 5 × mean cost per explanation.
- **Explanation quality.** `python -m src.explain.check_explanations generate` samples 20 (query, product)
  pairs from the **development** split (half Exact, a quarter Substitute, a quarter Irrelevant, fixed
  seed) and explains each with prompt v1 and v2, giving 40 rows. Two team members then judge every row
  `correct` / `partial` / `wrong` and `invented` yes/no, blind to the prompt version. **That judgement is
  the pending step.** What is measured automatically is the *grounded score*: the share of claimed matches
  whose words actually appear in the product text. It is 0.963 for v1 and 0.767 for v2 (mean over the 20
  pairs). That drop does **not** mean v2 is worse: v2 is instructed to phrase each requirement in the
  shopper's words, so a correct semantic match ("secure fit" for "doesn't fall out") scores zero on a
  lexical test by construction. The automatic score detects invention; it cannot rank the prompts.
- **Latency** = median over all 400 test queries on the machine described in `results/env.txt`
  (16-thread CPU, 15.2 GB RAM, no GPU). The explanation latency is the wall time of one API call; the
  5-parallel figure is one row of `results/llm_batch_log.csv` per search. Because the free endpoint
  queues requests, neither explanation latency figure describes a paid API and we do not use it to judge
  a target.
- **Time saved (user test)** is not reported: the protocol exists (`docs/user_test_protocol.md`) and the
  template is in `docs/templates/user_test.csv`, but no timed test was run before the deadline.

## 6.4 Value in one paragraph

For a shop with 10,000 searches per day, ShopSense would add about **$5.41 per day** in LLM cost at
reference prices while **raising the share of exact products in the first ten results by 17.7 %** and
nDCG@10 by 17.1 % relative to keyword search, and showing shoppers, for each of the top five products,
which parts of their request it meets – so they do not have to open product pages to check. Retrieval and
reranking run on open-source models on ordinary hardware, so the shop keeps its catalogue and query data
in-house; only the query and the top-5 product texts are sent to the LLM API. Two of those claims are
qualified rather than proven: the explanation correctness is still being judged by the team, and the
search latency target of one second is **not** met on a laptop CPU (2.56 s median; section 7). The cost
figure is a reference price computed from real token counts, not a bill.