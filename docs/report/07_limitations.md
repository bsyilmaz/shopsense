# 7. Limitations and Future Work

*Author: Enes Özbek · Every number in this section comes from our final run of 2026-12-04
(`results/results.csv`, `results/per_query.csv`, `results/env.txt`, `results/failure_examples.md`) and
from the explanation run described in section 6. Nothing here is estimated.*

- **English-only evaluation.** Every query and product comes from the US/English part of ESCI, so we
  have no evidence about Turkish queries. The default dense model (BAAI/bge-small-en-v1.5) is English-only,
  BM25 has no cross-language matching at all, and the multilingual encoder we compared is the weakest of
  the three on this data (nDCG@10 0.4979 against 0.6805 for BGE-small; section 5.5).
- **Unlabelled products count as irrelevant.** ESCI labels only some query–product pairs (20.25
  labels per query on average), and our metrics treat every unlabelled product as irrelevant. A method
  that finds good but unlabelled products is under-scored. For BM25, 1,191 of its 4,000 top-10
  results on the test queries (29.8%) had no label at all. This affects every method equally, but it
  also means the absolute metric values are pessimistic for all of them.
- **Small catalogue.** We index 10,063 products, against millions in a real shop. Rankings, latency
  and the gap between BM25 and dense retrieval may change at that scale. Our BM25 also scores every
  product for each query instead of using an inverted index.
- **Keyword baseline misses paraphrases.** BM25 only rewards words shared by query and product, so
  "don't fall out while jogging" never matches "secure fit for running". BM25 found no Exact product
  in the top 10 for 39 of the 400 test queries (9.8%); the final system fails on 24 (6.0%).
- **The latency target is not met on a laptop CPU.** Section 1 asked for a median search under one
  second. The final system takes **2,560.8 ms** median (p95 3,715.2 ms), almost all of it in the
  cross-encoder: the hybrid alone takes 33.9 ms. The reason is structural – a cross-encoder needs one
  full Transformer pass per candidate, and our candidates carry up to 512 tokens each – and we report
  the failure rather than hide it. Section 5.5 and the future work below discuss the fix.
- **The LLM explanations are an extra risk and an extra cost.** An LLM can mark a request part as
  matched when the product text does not support it, and every explanation is a paid API call. We report
  the measured token counts, the reference cost and the automatic lexical grounding score in section 6,
  and we state explicitly there which figure is measured and which is still pending human judging.
  The explanation step also depends on a third-party service: without a valid API key the cards degrade
  to "Explanation unavailable", which is why the search itself never depends on it.
- **One machine for latency.** All timings come from one machine (16-thread x86 CPU, 15.2 GB RAM, no
  GPU; `results/env.txt`). For example, BM25 indexes the catalogue in 0.62 s with a median query latency
  of 13.3 ms. These figures compare methods but are not absolute numbers: a different CPU, a GPU or a
  different batch size moves them by a large factor.
- **Untuned baseline.** BM25 uses the default k1 = 1.5 and b = 0.75 with a simple regex tokenizer (no
  stemming or stop words). A tuned BM25 would be a stronger reference, so the **+17.1 % nDCG@10** gain
  over BM25 reported in section 5 is a comparison against a deliberately plain baseline and may be
  slightly overstated.
- **No statistical testing.** All metrics are means over 400 test queries; we report no confidence
  intervals and no significance test, so small differences between neighbouring rows of the results
  table (for example Hybrid 0.6646 vs. Dense 0.6805 nDCG@10) should not be over-interpreted.

## Failure example

The system found no Exact product in its top 10 for 24 of the 400 test queries. The clearest case is
the query **“ecografo”** (Spanish for *ultrasound scanner*). The catalogue has 12 Exact products for it
– every one of them a veterinary or portable ultrasound scanner – and the final system returned none of
them. Its top five were ECOFLOW portable power stations, a De'Longhi descaler and similar items labelled
*unlabelled*, i.e. neither Exact nor Substitute.

The failure is a language and vocabulary mismatch, not a ranking bug: the query is Spanish, the
catalogue is English, and the only characters the two share are the substring *eco*, which the lexical
half of the hybrid matches against "**ECO**FLOW" and "**Eco**Decalk". The dense half cannot recover it
either, because BGE-small is an English model and has never seen the Spanish product word. The Exact
products do describe an ultrasound scanner, but never with a token that looks like "ecografo". BM25
returned nothing relevant for this query either (nDCG@10 0.000 for both), so this is the vocabulary
mismatch from section 1 in its purest form, and the multilingual future work below is aimed exactly at
it.

A second, different failure (query “costume for sheperds”, where BM25 scored nDCG@10 0.268 and the
system 0.000) shows the opposite risk: the reranker can move a partially correct baseline result out of
the top 10. A single query regressing is expected at this sample size, but it is the reason we report
per-query files and not only the means.

## Future work

- **Make the latency target.** Cut the reranker's cost per candidate: reduce the candidate count from
  50, truncate product text for the cross-encoder (it is trained on short passages), quantise or export
  the model to ONNX, or batch the cross-encoder across queries; on a machine with a GPU the same stage
  is one to two orders of magnitude faster. Then re-check nDCG@10 to confirm the quality is kept.
- **Cross-language search.** Evaluate Turkish and mixed-language queries with the multilingual encoder
  we already integrated, and combine it with the English model instead of choosing between them. This
  directly targets the “ecografo” failure above.
- **Judge unlabelled results.** Add a pooled relevance judgement step (human spot checks or an
  entailment model) so that relevant-but-unlabelled products stop being counted as failures, and report
  the metrics both ways.
- **Strengthen the baseline and the encoders.** Tune BM25 (k1/b, stemming, stop words) so the reference
  is fair, and fine-tune the bi-encoder on ESCI training queries – the one comparison we deliberately
  did not run (section 3).
- **Finish the explanation evaluation.** Complete the blind human judging of the 20 sampled pairs for
  both prompt versions (`results/explanation_check.csv`) and, if the result is good, replace the
  lexical grounding score with an entailment-based faithfulness check.