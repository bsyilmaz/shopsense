# 6. Gain and Value

*Author: Bayram Selim Yılmaz. Every number comes from our own run files of 30 November 2026:
`results/gain_value.md` (written by `python -m src.value.gain_value`), `results/explanation_summary.csv`
(`python -m src.explain.check_explanations summarize`), `results/results.csv` and the LLM call logs
`results/llm_log.csv` and `results/llm_batch_log.csv`.*

## 6.1 What the user gains

| Gain for the user | Figure | Source file |
|---|---|---|
| Relevant products found in the top 10 (Recall@10) vs. keyword search | 0.5198 → 0.6118, **+17.7%** relative to BM25 | `results/gain_value.md` §1 |
| First relevant product ranked higher (MRR) | 0.6571 → 0.7793, **+18.6%** relative to BM25 | `results/gain_value.md` §1 |
| Overall ranking quality (nDCG@10) | 0.6069 → 0.7109, **+17.1%** relative to BM25 | `results/gain_value.md` §1 |
| Searches that show no Exact product in the top 10 | 39 of 400 → 24 of 400 (**38% fewer**) | `results/per_query.csv` |
| Product pages the shopper does not need to open to check a match | 5 per search: the top 5 are explained inline | design (section 4) |
| Explanations judged correct / containing an invented feature | **100% / 5%** (prompt v2, 20 explanations) | `results/explanation_summary.csv` |
| Improvement from prompt engineering | correct 80% → 100%, invented feature 15% → 5% (prompt v1 → v2) | `results/explanation_summary.csv` |

In words: for an average test query, keyword search shows 52% of the existing Exact products in the
first ten results and ShopSense 61%; and the first right product appears closer to the top.

## 6.2 What it costs

| Cost | Figure | Source file |
|---|---|---|
| LLM cost per explanation | $0.000188 (mean; 471 input and 39 output tokens) | `results/gain_value.md` §2 |
| LLM cost per search (top-5 explained) | **$0.00094** | `results/gain_value.md` §2 |
| LLM cost per 1,000 searches | **$0.94** | `results/gain_value.md` §2 |
| Retrieval + reranking cost | $0 per query – open-source models run locally | architecture (section 4) |
| Added latency: retrieval + rerank | 580.1 ms median vs. 14.6 ms for BM25 | `results/results.csv` |
| Added latency: explanations (5 in parallel) | 1,190 ms median wall time; 1,002 ms median for one explanation | `results/gain_value.md` §2 |

The explanations are generated only when the user clicks "Explain matches", so a search without
explanations costs nothing and takes 0.58 s; with explanations it takes about 1.8 s in total.

## 6.3 How each figure was calculated

- **Relative gain** = (system − BM25) / BM25 × 100, using the mean metric over the same 400 test
  queries. The system is hybrid + reranker, the method with the best nDCG@10.
- **Searches with no Exact product in the top 10** = number of test queries with Recall@10 = 0;
  (39 − 24) / 39 = 38%.
- **Cost per explanation** = input tokens × input price + output tokens × output price, with the
  token counts returned by the API for every call (`results/llm_log.csv`, 170 calls with prompt v2).
  Model: DeepSeek `deepseek-flash` (DeepSeek-V4.1-Flash), thinking mode off. Price: $0.30 per 1M
  input tokens and $1.20 per 1M output tokens – the provider's *peak* price for uncached input
  (api-docs.deepseek.com/quick_start/pricing, accessed 30 November 2026). Off-peak hours cost half
  and cached input costs less, so our figure is an **upper bound** on what was actually billed.
  Cost per search = 5 × mean cost per explanation.
- **Explanation latency and cost per search in real use**: we took 30 test queries (fixed seed),
  ran the final system and explained its top 5 results exactly as the app does
  (`python -m src.value.explain_sample`): 150 of 150 calls succeeded. Median wall time per search =
  median over these 30 searches (`results/llm_batch_log.csv`).
- **Explanation correctness.** 20 (query, product) pairs were sampled from the development split with
  a fixed seed (10 Exact, 5 Substitute, 5 Irrelevant), and each was explained with prompt v1 and
  prompt v2 – 40 explanations (`results/explanation_check.csv`). Each explanation was judged against
  the product text the model saw: *correct* if every matched and missing item is right for the
  product, *partial* if some are wrong; and separately whether it claims a feature that the product
  text does not contain. **The judge was an LLM (Claude), not a person**: it judged the explanations
  without seeing which prompt version produced them. The script also computes an automatic *grounded
  score* (share of matched phrases with a word that appears in the product text): 0.91 for v1 and
  0.83 for v2 on these pairs. The automatic score is lower for v2 although the judged quality is
  higher, because v2 copies the shopper's own words (for example "frisbees" for a product that says
  "flying discs"), which a word-overlap check cannot recognise.
- **Latency** = median over all 400 test queries on the machine described in section 5
  (`results/env.txt`), after one warm-up query.

**Limits of these figures.** 20 explanations per prompt is a small sample: 5% is one explanation
out of 20. The judge is an LLM, so the correctness figures are an automated estimate. All six team
members also read the explanations one by one during development, but we did not record those
judgements in a document, so we report no figures from that review. A larger sample judged by
people with recorded scores is future work (section 7). We did not run the timed user test
(`docs/user_test_protocol.md`), so we report no "seconds saved" figure.

## 6.4 Value in one paragraph

For a shop with 10,000 searches per day in which every shopper asked for explanations, ShopSense
would add at most about $9.40 per day in LLM cost (10,000 × $0.00094). In return, the share of the
right products shown in the first ten results rises by 17.7% relative to keyword search, 38% fewer
searches end with no right product on the first page, and for each of the top five products the
shopper sees which parts of the request it meets, without opening the product page. Retrieval and
reranking run on open-source models on one machine, so the shop keeps its catalogue and query data
in-house; only the query and the texts of the explained products are sent to the LLM API.
