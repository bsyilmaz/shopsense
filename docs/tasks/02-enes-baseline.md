# Task 02 – Baseline Rankers · Enes Özbek

**Role:** Model / Retrieval Engineer (baseline) · **Branch:** `feature/bm25`
**Files you own:** `src/retrieval/tfidf.py`, `src/retrieval/bm25.py`
**Report:** Section 7 – Limitations · **Presentation:** the TF-IDF/BM25 baseline
**Deadline:** merged by **Fri 27 Nov**

The baselines are the reference point of the whole project: every other method is reported as
"X% better than BM25". A clean, correct baseline is what makes our comparison fair.

## Scope (exactly this – nothing more is required)

1. **BM25** in `bm25.py`, implementing the `Retriever` interface in `src/retrieval/base.py`:
   - `fit(products)`: lowercase, tokenize (simple regex `\w+` is fine), build `rank_bm25.BM25Okapi`.
   - `search(query, k)`: tokenize the query the same way, score, return the top-k as `Result(product_id, score)`, best first.
   - Use default `k1=1.5`, `b=0.75`; make them constructor arguments.
2. **TF-IDF** in `tfidf.py` is already working. Only add: `ngram_range=(1, 2)` and `min_df=1` as options, keep `sublinear_tf=True`.
3. Use the **same tokenizer** for both (put it in a small function in `bm25.py`, import it in `tfidf.py`).

## Not in scope
Stemming, stop-word research, other BM25 variants, query expansion. Do not modify other files.

## How to test
```bash
python -m src.data.toy
pytest -q                       # the BM25 tests must now PASS instead of being skipped
python -m src.eval.run_eval     # BM25 appears in the table
```

## Definition of done (all must be true – then the PR is approved)
- [ ] `pytest -q`: all tests pass, BM25 tests are no longer skipped.
- [ ] `search()` returns exactly `min(k, number of products)` results, sorted by score, no duplicates.
- [ ] Indexing time on the real data is printed once (for the report).
- [ ] Row added to `docs/ai_usage.md` if AI helped.

## Report section 7 – Limitations (~0.5 page)
Bullet list, each with one sentence of evidence from our results (ask Mehmet Emin for `results/per_query.csv`):
- English-only data; Turkish queries not evaluated.
- ESCI labels are per query–product pair; unlabeled products count as irrelevant.
- Subset size (N products) vs. a real shop.
- LLM explanations can be wrong; cost/latency of the LLM.
- Latency measured on one laptop.

## Example AI prompt
```
Implement the BM25 retriever below in Python using the rank_bm25 package.
It must implement this interface exactly:

<paste src/retrieval/base.py>

Requirements:
- fit(products): products is a pandas DataFrame with columns product_id and text.
  Lowercase and tokenize with re.findall(r"\w+", text). Build BM25Okapi with k1 and b
  passed in the constructor (defaults 1.5 and 0.75).
- search(query, k): return the top-k as Result(product_id, score), highest score first,
  never more results than products. Use numpy argsort.
- Put the tokenizer in a function `tokenize(text)` so TF-IDF can reuse it.
Return only the complete file src/retrieval/bm25.py.
```
Then: run `pytest -q`, read the code until you can explain BM25's formula (k1, b, IDF), and log the AI use.
