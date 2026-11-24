# AI Usage Log

Add a row whenever an AI tool produces or changes code, text or slides. This becomes heading 9 of the report.

| Tool | What it was used for | Part of the project | Team member(s) | How the output was checked |
|---|---|---|---|---|
| Claude | Generated the initial repository skeleton (folder structure, Retriever interface, TF-IDF baseline, metrics, Streamlit stub, README) | Whole repository | Bayram Selim Yılmaz | |
| Claude | Wrote team workflow, per-member task files with example prompts, toy dataset, contract tests, GitHub Actions CI and PR template | docs/, tests/, .github/, src/data/toy.py | Bayram Selim Yılmaz | |
| Claude | Implemented BM25 (rank_bm25, shared tokenize(), k1/b arguments, indexing-time print) and switched TF-IDF to the shared tokenizer with ngram_range/min_df options | src/retrieval/bm25.py, src/retrieval/tfidf.py | Enes Özbek | Ran pytest (BM25 and TF-IDF contract tests pass), ran run_eval on toy data (real ESCI data not available yet), read every line and checked the BM25 formula against the rank_bm25 source |
