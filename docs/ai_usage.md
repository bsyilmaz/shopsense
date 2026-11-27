# AI Usage Log

Add a row whenever an AI tool produces or changes code, text or slides. This becomes heading 9 of the report.

| Tool | What it was used for | Part of the project | Team member(s) | How the output was checked |
|---|---|---|---|---|
| Claude | Generated the initial repository skeleton (folder structure, Retriever interface, TF-IDF baseline, metrics, Streamlit stub, README) | Whole repository | Bayram Selim Yılmaz | |
| Claude | Wrote team workflow, per-member task files with example prompts, toy dataset, contract tests, GitHub Actions CI and PR template | docs/, tests/, .github/, src/data/toy.py | Bayram Selim Yılmaz | |
| Claude Code | Improved the ESCI preparation script (cleaning, drop queries without an Exact product, dev/test split, data summary), wrote its tests and updated the data README | src/data/prepare_esci.py, tests/test_data.py, data/README.md | Mehmet Emin Akkaya | |
| Claude Code | Extended the evaluation script (--split, Recall@50, MRR on the top 10, warm-up, median and p95 latency, per_query.csv, env.txt) and wrote its tests | src/eval/run_eval.py, tests/test_run_eval.py | Mehmet Emin Akkaya | |
| Claude | Implemented BM25 (rank_bm25, shared tokenize(), k1/b arguments, indexing-time print) and switched TF-IDF to the shared tokenizer with ngram_range/min_df options | src/retrieval/bm25.py, src/retrieval/tfidf.py | Enes Özbek | Ran pytest (BM25 and TF-IDF contract tests pass), ran run_eval on toy data and on the real ESCI test split (26 Nov), read every line and checked the BM25 formula against the rank_bm25 source |
| Claude | Rewrote the LLM explainer (fallback without key, parallel explain_many, cache, cost/latency logs, grounded score, prompt v2) and shared retriever instances in registry.py | src/explain/llm_explainer.py, src/retrieval/registry.py | Bayram Selim Yılmaz | |
| Claude | Wrote the explanation quality-check script and the Gain & Value script, with tests (LLM faked, no API calls) | src/explain/check_explanations.py, src/value/gain_value.py, tests/ | Bayram Selim Yılmaz | |
| Claude | Drafted report sections 1 (Problem & Scope) and 6 (Gain & Value) with placeholders for measured values, and the user-test protocol | docs/report/, docs/user_test_protocol.md | Bayram Selim Yılmaz | |
| Claude | Looked up current OpenAI API prices on the official pricing page (developers.openai.com/api/docs/pricing, 24 Nov 2026) | src/explain/llm_explainer.py | Bayram Selim Yılmaz | |
| ChatGPT | Implemented DenseRetriever, FAISS indexing, embedding cache, model prefixes and configurable batch size. Assisted with model evaluation and evaluation documentation. | src/retrieval/dense.py, docs/dense_evaluation.md | Kutay Buyukdereci | Ran pytest (36 passed, 10 skipped), verified cache hits, tested Streamlit on toy data and compared three models on 100 real ESCI development queries. Checked results against saved CSV files. |
| ChatGPT | Designed the system architecture diagram. | docs/architecture.drawio, docs/architecture.png | Kutay Buyukdereci | Checked the diagram against team tasks and reviewed the final PNG. |
| ChatGPT | Drafted Section 4 - Technical Architecture. | docs/report/04_technical_architecture.md | Kutay Buyukdereci | Compared the report with the diagram, task descriptions and measured results. Final integration verification is pending. |
| Claude | Set BGE-small as the default dense model and added the two other compared models as extra rows in registry.py (after Kutay's dev-split comparison) | src/retrieval/registry.py, .env.example | Bayram Selim Yılmaz | |
| Claude | Drafted the BM25 presentation notes and report Section 7 (Limitations), and computed the unlabelled-results share for BM25 | Report Section 7, presentation | Enes Özbek | Every number comes from our own run (results/results.csv, results/env.txt); Enes reviews and edits the text before submission |
