# 1. Problem and Scope

*Author: Bayram Selim Yılmaz.*

## The problem

Shoppers rarely type product names. They describe a need in their own words: *"earbuds that don't
fall out while running"*, *"something to keep water cold all day"*. Most shop search boxes still rank
products by keyword overlap (TF-IDF / BM25). Keyword ranking fails in two typical ways:

- **Vocabulary mismatch** – the query and the product describe the same thing with different words
  ("don't fall out" vs. "secure fit", "jogging" vs. "running"), so a relevant product scores zero.
- **No reason given** – even when the right product is ranked high, the shopper must open and read
  several product pages to check whether it really meets each part of the request.

Both cost the shopper time and the shop sales.

## Target user

1. **Online shoppers** who search in natural language and want the right product in the first few
   results, with a quick reason why it matches.
2. **Small and medium online shops** that cannot build a search team but can run open-source models
   on a single machine and pay a small per-query LLM cost.

## What ShopSense does

Given a free-text query, ShopSense returns the top-10 products from a catalogue and explains each match:

1. **Retrieval** – a lexical ranker (BM25) and a semantic ranker (sentence embeddings + FAISS) each
   return candidates; Reciprocal Rank Fusion merges them (hybrid search).
2. **Reranking** – a cross-encoder rescores the fused candidates for the final order.
3. **Explanation** – an LLM lists, for each top result, which requirements of the query the product
   meets (✓) and which it does not meet or does not mention (✗), using only the product text.
4. **Interface** – a Streamlit app shows the results, the explanations, latency and cost, and a
   side-by-side comparison with the keyword baseline.

## Scope

**In scope**
- Data: a fixed subset of the Amazon Shopping Queries Dataset (ESCI), US/English –
  10,063 products and 500 queries with human relevance labels (Exact / Substitute / Complement /
  Irrelevant), split into a development set (100 queries, tuning) and a test set (400 queries, all
  reported numbers).
- Five ranking methods compared on the same test set: TF-IDF, BM25, dense, hybrid, hybrid + reranker
  (plus two further embedding models as comparison rows).
- LLM explanations for the top-5 results, with measured correctness, cost and latency.

**Out of scope**
- Personalisation, user history, prices and stock; live catalogue updates.
- Languages other than English (section 7 shows a Spanish query as a failure example).
- Training or fine-tuning our own models – we use pre-trained open-source models and a commercial LLM API.

## What success looks like

The targets were written down in the first draft of this section (24 November), before the final
run of 30 November. Sections 5 and 6 give the details behind each result.

| Goal | Measure (test set) | Target | Result | Met? |
|---|---|---|---|---|
| Better ranking than keyword search | nDCG@10 of the final system vs. BM25 | ≥ 10% relative improvement | +17.1% (0.6069 → 0.7109) | Yes |
| Fast enough for interactive use | median latency per search (retrieval + rerank) | < 1 s | 580 ms on a laptop with a GPU | Yes, with a GPU (see below) |
| Trustworthy explanations | share of explanations judged correct / with an invented feature | ≥ 80% correct, ≤ 10% invented | 100% correct, 5% invented (20 explanations) | Yes, on a small sample |
| Affordable | LLM cost per search with top-5 explained | < $0.001 | $0.00094 | Yes |

Two honest qualifications. The latency target is met on our evaluation machine, which has a GPU; on a
CPU-only laptop the reranker alone took a median of about 3.9 s per query in our development
measurements (section 3.3), so there the target is met only without the reranker. The explanation
result comes from 20 explanations judged by an LLM (Claude) rather than by a panel of people
(section 6.3), so it is an indication, not a precise rate.
