# 7. Limitations and Future Work

*Author: Enes Özbek. Numbers come from our own final run on the test split (400 queries, 10,063
products, 30 November 2026; `results/results.csv`, `results/per_query.csv`, `results/env.txt`,
`results/failure_examples.md`).*

## 7.1 Limitations

- **English-only evaluation.** Every query and product comes from the US/English part of ESCI, so we
  have no evidence about Turkish queries. The default dense model (BAAI/bge-small-en-v1.5) and the
  cross-encoder are English models, and BM25 has no cross-language matching at all. The first failure
  example below is a Spanish query.
- **Unlabelled products count as irrelevant.** ESCI labels only some query–product pairs (20.25
  labels per query on average), and our metrics treat every unlabelled product as irrelevant. A method
  that finds good but unlabelled products is under-scored. For BM25, 1,191 of its 4,000 top-10
  results on the test queries (29.8%) had no label at all; for the final system, 797 of 4,000 (19.9%).
- **Small catalogue.** We index 10,063 products, against millions in a real shop. Rankings, latency
  and the gap between BM25 and dense retrieval may change at that scale. Our BM25 also scores every
  product for each query instead of using an inverted index, and FAISS does an exact search.
- **The hybrid does not help by itself.** In the top 10, fusing BM25 with the dense ranking was
  slightly worse than the dense ranking alone (nDCG@10 0.6646 vs. 0.6805). It only pays off together
  with the reranker.
- **The reranker needs a GPU to be interactive.** With a GPU it takes a median of 580 ms per query;
  on a CPU-only laptop we measured about 3.9 s on the development split (section 3.3).
- **LLM explanations can be wrong, cost money and leave the machine.** One of 20 checked
  explanations (5%) with the final prompt contained a claim the product text does not support
  (`results/explanation_summary.csv`). Explanations add a median of 1,190 ms and at most $0.94 per
  1,000 searches (`results/gain_value.md` §2), and the query and the explained product texts are
  sent to an external API.
- **Small, LLM-judged explanation check.** The correctness figures rest on 20 explanations per prompt
  and were judged by an LLM. The team members also read the explanations themselves, but those
  judgements were not recorded, so no human-judged figure is reported (section 6.3).
- **One machine for latency.** All timings of the final run come from one laptop (Intel Core
  i7-10750H, 31.8 GB RAM, NVIDIA RTX 3070 Laptop GPU; `results/env.txt`). They compare methods but
  are not absolute numbers.
- **Untuned baseline.** BM25 uses k1 = 1.5 and b = 0.75 with a simple regex tokenizer (no stemming
  or stop words). A tuned BM25 would be a stronger reference, so the gains over BM25 in section 6
  may be slightly overstated.

## 7.2 Failure examples

The final system (hybrid + reranker) found no Exact product in its top 10 for 24 of the 400 test
queries (6.0%). Two of them show two different causes.

**Failure 1 – a query in another language: "ecografo".**
*Ecógrafo* is Spanish for an ultrasound scanner. Twelve Exact products exist for this query, all
veterinary ultrasound scanners; 9 of the 12 product texts contain the word "ultrasound" and none
contains "ecografo". The system returned:

1. EF ECOFLOW EFDELTA 1260Wh Solar Generator with 3 110W Solar Panel …
2. EF ECOFLOW Portable Power Station EFDELTA …
3. EF ECOFLOW Portable Power Station DELTA …
4. EF ECOFLOW EFDELTA 1260Wh Solar Generator with 110W Solar Panel …
5. De'Longhi EcoDecalk Descaler …

None of the twelve Exact products appears even in the top 50 of BM25, of the dense retriever or of
the hybrid (nDCG@10 = 0 for the system and for BM25). *Why:* BM25 can only match words, and the query
shares none with the products. The embedding model is English-only, so it places the unknown word
near products that merely look similar as strings ("Eco…", "EcoFlow") instead of near its meaning.
The reranker cannot repair this, because it only reorders candidates it is given.

**Failure 2 – the reranker makes a good list worse: "costume for sheperds".**
The query has a spelling mistake ("sheperds" for "shepherds"). Eight Exact products exist, such as
"Forum Novelties Biblical Times Shepherd Costume, Child Medium". Before reranking, the hybrid had
Exact products at ranks 3, 5 and 9. After reranking, the best Exact product was at rank 27, and the
top 5 were all flapper costumes ("Goddessey Red Dazzling Flapper Costume", "Smiffy's Women's Flapper
Costume", …). nDCG@10 fell to 0, while BM25 alone reached 0.268 on this query. *Why:* the
cross-encoder appears to treat the misspelled word as an unknown word that looks more like
"flapper" than like "shepherd", and scores those costumes higher. This is one of the 94 test
queries on which the final system is worse than BM25.

## 7.3 Future work

- **Other languages.** Evaluate Turkish and Spanish queries with a multilingual embedding model and
  a multilingual reranker. The multilingual model we tried was the weakest on English data
  (nDCG@10 0.4979), so this needs a stronger model, not only a swap. *(Limitation: English-only.)*
- **Robustness to spelling mistakes.** Add a spelling-correction step before retrieval, and fall
  back to the hybrid order when the reranker disagrees strongly with both first-stage rankers.
  *(Failure 2.)*
- **A real-size catalogue.** Replace exact search with an approximate FAISS index and BM25 with an
  inverted-index engine, and measure quality and latency on the full ESCI product set.
  *(Limitation: small catalogue.)*
- **A faster reranker for CPU-only machines.** Rerank fewer candidates, or use a smaller or
  quantized cross-encoder, and measure the quality lost. *(Limitation: GPU needed.)*
- **Better evidence for the explanations.** Judge a larger sample with several people, record every
  judgement, measure their agreement, and run the timed user test in `docs/user_test_protocol.md`.
  *(Limitation: small, LLM-judged check.)*
- **Judging unlabelled results and a tuned baseline.** Label the unlabelled products in the top 10
  and tune BM25's k1 and b on the development split, to make the comparison fairer.
