# AI Usage Log

Add a row whenever an AI tool produces or changes code, text or slides. This becomes heading 9 of the report.

| Tool | What it was used for | Part of the project | Team member(s) | How the output was checked |
|---|---|---|---|---|
| Claude | Generated the initial repository skeleton (folder structure, Retriever interface, TF-IDF baseline, metrics, Streamlit stub, README) | Whole repository | Bayram Selim Yılmaz | |
| Claude | Wrote team workflow, per-member task files with example prompts, toy dataset, contract tests, GitHub Actions CI and PR template | docs/, tests/, .github/, src/data/toy.py | Bayram Selim Yılmaz | |
| Claude | Rewrote the LLM explainer (fallback without key, parallel explain_many, cache, cost/latency logs, grounded score, prompt v2) and shared retriever instances in registry.py | src/explain/llm_explainer.py, src/retrieval/registry.py | Bayram Selim Yılmaz | |
| Claude | Wrote the explanation quality-check script and the Gain & Value script, with tests (LLM faked, no API calls) | src/explain/check_explanations.py, src/value/gain_value.py, tests/ | Bayram Selim Yılmaz | |
| Claude | Drafted report sections 1 (Problem & Scope) and 6 (Gain & Value) with placeholders for measured values, and the user-test protocol | docs/report/, docs/user_test_protocol.md | Bayram Selim Yılmaz | |
| Claude | Looked up current OpenAI API prices on the official pricing page (developers.openai.com/api/docs/pricing, 24 Nov 2026) | src/explain/llm_explainer.py | Bayram Selim Yılmaz | |
