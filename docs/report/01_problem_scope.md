# 1. Problem and Scope

*Author: Bayram Selim Yılmaz · The targets below were fixed before the final run; section 5 and section 6 report whether each one was met.*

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
  [10,063] products, [500] queries with human relevance labels (Exact / Substitute / Complement / Irrelevant),
  split into a development set (tuning) and a test set (all reported numbers).
- Five ranking methods compared on the same test set: TF-IDF, BM25, dense, hybrid, hybrid + reranker.
- LLM explanations for the top-5 results, with measured correctness, cost and latency.

**Out of scope**
- Personalisation, user history, prices and stock; live catalogue updates.
- Languages other than English for evaluation (Turkish queries are only tried in the demo).
- Training or fine-tuning our own models – we use pre-trained open-source models and a commercial LLM API.

## What success looks like

Targets were fixed **before** the final experiments; section 5 and 6 report whether they were met.

| Goal | Measure (test set) | Target |
|---|---|---|
| Better ranking than keyword search | Recall@10, MRR, nDCG@10 of the final system vs. BM25 | [≥ 10%] relative improvement in nDCG@10 |
| Fast enough for interactive use | median end-to-end latency per search (retrieval + rerank) | [< 1 s] on a laptop CPU |
| Trustworthy explanations | share of explanations judged correct; share with an invented feature | [≥ 80%] correct, [≤ 10%] invented |
| Affordable | LLM cost per search with top-5 explained | [< $0.001] |