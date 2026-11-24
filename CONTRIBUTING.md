# How we work

1. **Never push to `main` directly.** Create a branch for your part:
   `git checkout -b feature/bm25` (use your component name).
2. Commit small and often. Push your branch and open a Pull Request.
3. One other member reviews and merges. Bayram merges if no one else is free.
4. Before opening a PR: `streamlit run app.py` and `python -m src.eval.run_eval` must still run.
5. Every new retriever implements `src/retrieval/base.py: Retriever` (`fit` + `search`). Do not change that interface without telling the team.
6. **Never commit** `.env`, API keys, data files or model weights.
7. **AI usage:** if an AI tool wrote or changed your code, add a row to `docs/ai_usage.md` in the same PR.
   The report's AI Usage Statement is built from that file — undeclared AI use caps the grade at 50.
8. **Numbers:** every number in the report comes from `results/` files produced by our own runs.

## Deadlines

| Date | Milestone |
|---|---|
| 28 Nov | Data ready, TF-IDF/BM25 and dense search working |
| 1 Dec | Hybrid, reranker, LLM explanations, UI complete |
| 3 Dec | Final results table |
| 5 Dec | Report, slides, video ready |
| 6 Dec 23:59 | **Everyone** submits individually |
