# 2. Literature Review

*Author: Abdulkader Barakat. Full references are in section 9 (`docs/references.md`); numbers in
[brackets] refer to that list. Figures quoted in this section are the cited papers' own claims, not our
results – our measurements are in sections 5 and 6.*

Product search is a ranking problem: given a query, order a catalogue so that the products the
shopper wants come first. The literature offers two families of first-stage rankers (lexical and
dense), a way to combine them (rank fusion) and a second stage that reorders the best candidates
(cross-encoder reranking). ShopSense uses one method from each, and evaluates them on a public
product-search benchmark.

## 2.1 Lexical ranking: BM25

Robertson and Zaragoza [1] present the probabilistic relevance framework and derive BM25 from it.
BM25 scores a document by the query terms it contains, with two corrections over plain TF-IDF: term
frequency saturates (a word that appears ten times is not ten times as important; parameter *k1*) and
long documents are normalised (parameter *b*). It needs no training data and no GPU, which is why it
is still the standard baseline in retrieval research.

*Relation to our work.* BM25 and TF-IDF are our baselines (section 5) with the commonly used
*k1* = 1.5, *b* = 0.75. Its known weakness – it only rewards words shared by query and document – is
exactly the vocabulary-mismatch problem described in section 1.

## 2.2 Sentence embeddings: Sentence-BERT

Reimers and Gurevych [2] show that using BERT directly for similarity search is impractical, because
every pair of sentences must be passed through the network together: finding the most similar pair
among 10,000 sentences takes about 65 hours. Sentence-BERT fine-tunes BERT in a siamese / triplet
setup so that each sentence gets one fixed-size vector, and two sentences are compared with cosine
similarity. The same search then takes about 5 seconds, according to the paper.

*Relation to our work.* All three embedding models we compare are trained in this bi-encoder way and
are loaded with the authors' `sentence-transformers` library. Because each product gets one vector,
we can embed the catalogue once, cache it, and answer a query with one nearest-neighbour search (FAISS).

## 2.3 Dense retrieval: DPR

Karpukhin et al. [3] show that a dual encoder – one encoder for questions, one for passages – trained
on question–passage pairs can replace sparse retrieval as the first stage. On open-domain question
answering they report that the dense retriever outperforms a Lucene-BM25 system by 9–19% absolute in
top-20 passage retrieval accuracy.

*Relation to our work.* Our "Dense" method is the same idea applied to products: query and product
text are embedded separately and ranked by inner product. Unlike DPR we do not train an encoder; we
use pre-trained models and test whether the gain over BM25 also appears for short shopping queries
(section 5).

## 2.4 Combining rankers: Reciprocal Rank Fusion

Cormack, Clarke and Büttcher [4] propose Reciprocal Rank Fusion (RRF). Each document receives the score
Σ 1 / (*k* + rank) over the ranked lists it appears in, with the constant *k* = 60 in the paper. RRF
uses only ranks, so it needs no training and no score normalisation, and the authors report that it
outperforms Condorcet fusion and individual learning-to-rank methods in their experiments.

*Relation to our work.* BM25 scores and cosine similarities are not on the same scale, so a rank-based
fusion is the natural way to build our hybrid. We implement RRF as published and tune *k* and the
number of fused candidates on our development queries (section 3.3).

## 2.5 Reranking: cross-encoders

Nogueira and Cho [5] use BERT as a *cross-encoder*: query and passage are fed to the model together,
and it outputs one relevance score. This is too slow to score a whole collection, so it reranks the
top candidates of a fast first stage. The paper reports a 27% relative improvement in MRR@10 over the
previous state of the art on the MS MARCO passage ranking task.

*Relation to our work.* Our last stage is this retrieve-then-rerank design: the hybrid returns
candidates and a small cross-encoder trained on MS MARCO rescores them. The paper also names the
price – one model pass per candidate – which we measure as latency in section 5.

## 2.6 Benchmark: the Shopping Queries Dataset (ESCI)

Reddy et al. [6] release the Shopping Queries Dataset: around 130 thousand unique Amazon search
queries with 2.6 million manually labelled (query, product) judgements, in English, Japanese and
Spanish. Each pair is labelled Exact, Substitute, Complement or Irrelevant (ESCI), and the paper
defines three tasks: query–product ranking, multi-class product classification and substitute
identification.

*Relation to our work.* We use an English subset of this dataset as products, queries and relevance
labels (section 5.1), and our task corresponds to the paper's ranking task. The graded labels let us
report nDCG in addition to Recall and MRR.

## 2.7 Summary

| Source | What it proposes | Where it appears in ShopSense |
|---|---|---|
| [1] Robertson & Zaragoza, 2009 | BM25 from the probabilistic relevance framework | Baseline ranker; lexical half of the hybrid |
| [2] Reimers & Gurevych, 2019 | Bi-encoder sentence embeddings compared by cosine similarity | Embedding models and library of the dense retriever |
| [3] Karpukhin et al., 2020 | Dense dual-encoder retrieval as a first stage | Dense retrieval over product texts with FAISS |
| [4] Cormack et al., 2009 | Reciprocal Rank Fusion of several ranked lists | Hybrid of BM25 and dense rankings |
| [5] Nogueira & Cho, 2019 | BERT cross-encoder reranking of first-stage candidates | Reranker over the hybrid candidates |
| [6] Reddy et al., 2022 | ESCI product-search benchmark with graded labels | Data, relevance labels and task definition |

**Gap we address.** These papers evaluate ranking quality; none of them shows the shopper *why* a
product was returned. ShopSense adds an LLM step that explains each top result against the parts of
the query, and measures how often that explanation is correct (section 6).
