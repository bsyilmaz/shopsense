# 7. Limitations

*Author: Enes Özbek · Draft. Numbers come from our own run of `python -m src.eval.run_eval` on the
test split (400 queries, 10,063 products, 26 Nov 2026; `results/results.csv`, `results/per_query.csv`,
`results/env.txt`). Replace each [bracket] with the value from the named file.*

- **English-only evaluation.** Every query and product comes from the US/English part of ESCI, so we
  have no evidence about Turkish queries. The default dense model (all-MiniLM-L6-v2) is English-only,
  and BM25 has no cross-language matching at all.
- **Unlabelled products count as irrelevant.** ESCI labels only some query–product pairs (20.25
  labels per query on average), and our metrics treat every unlabelled product as irrelevant. A method
  that finds good but unlabelled products is under-scored. For BM25, 1,191 of its 4,000 top-10
  results on the test queries (29.8%) had no label at all.
- **Small catalogue.** We index 10,063 products, against millions in a real shop. Rankings, latency
  and the gap between BM25 and dense retrieval may change at that scale. Our BM25 also scores every
  product for each query instead of using an inverted index.
- **Keyword baseline misses paraphrases.** BM25 only rewards words shared by query and product, so
  "don't fall out while jogging" never matches "secure fit for running". BM25 found no Exact product
  in the top 10 for 39 of the 400 test queries.
- **LLM explanations can be wrong and cost money.** gpt-4o-mini can mark a request part as matched
  when the product text does not support it ([X%] of checked explanations contained an invented
  feature, `results/explanation_summary.csv`). Explanations add [X ms] median wall time and
  [$0.XX] per 1,000 searches (`results/gain_value.md` §2).
- **One machine for latency.** All timings come from one machine (4-thread x86 CPU, 15.7 GB RAM, no
  GPU; `results/env.txt`). For example, BM25 indexes the catalogue in 0.8 s with a median query
  latency of 9.4 ms. These figures compare methods but are not absolute numbers.
- **Untuned baseline.** BM25 uses the default k1 = 1.5 and b = 0.75 with a simple regex tokenizer (no
  stemming or stop words). A tuned BM25 would be a stronger reference, so the "X% better than BM25"
  gains in Section 6 may be slightly overstated.
