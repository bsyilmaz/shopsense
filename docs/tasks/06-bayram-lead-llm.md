# Task 06 – Team Leader & LLM Explanations · Bayram Selim Yılmaz

**Role:** Team Leader / Project Manager + AI/LLM Engineer · **Branch:** `feature/llm`
**Files you own:** `src/explain/llm_explainer.py`, `src/retrieval/registry.py`, `src/retrieval/base.py` (frozen)
**Report:** Section 1 – Problem & Scope, Section 6 – Gain & Value · **Presentation:** opening (problem, user) + explanations and gain
**Deadline:** explainer merged by **Mon 30 Nov**

## Part A – LLM match explanations
1. The draft in `llm_explainer.py` already calls the API, returns JSON and logs tokens/latency/cost.
2. Fill `PRICE_PER_1M_INPUT/OUTPUT` from the provider's **official pricing page** (save the URL + date in a comment and in the report).
3. Prompt quality check: run 20 (query, product) pairs from the dev split, judge each explanation by hand
   (correct / partly / wrong, and "invented a feature?" yes/no). Save as `results/explanation_check.csv`.
   Report: % correct, % hallucinated features. Improve the prompt once, re-run, report before/after.
4. Return latency and cost with the explanation so Fares can show them in the UI.
5. Safety: truncate product text, `temperature=0`, handle API errors (return a fallback, never crash the app).

## Part B – Gain & Value (Section 6) – all numbers from our runs
- **Quality gain:** Recall@10 / MRR of final system vs BM25 baseline (relative %), from `results/results.csv`.
- **Cost per query:** mean LLM cost from `results/llm_log.csv` × 5 explanations; local retrieval cost ≈ 0.
- **Latency:** median end-to-end (retrieval + rerank + LLM).
- **Time saved (optional):** a small user test – 3 teammates find a target product for 5 queries with BM25 vs ShopSense; time it with a stopwatch. Explain exactly how each number was computed.

## Part C – Team leader checklist
- [ ] **Today:** add collaborators (see below); pin `docs/WORKFLOW.md` link in the group chat; give the API key privately (never in git or the group chat history if avoidable).
- [ ] **Branch protection** (GitHub → Settings → Branches → Add rule for `main`): ✔ Require a pull request before merging, ✔ Require status checks to pass (`test`). Or ask Claude to set it up if a tool is available.
- [ ] Review PRs within the same day. Check: tests green, only owned files changed, AI usage logged, numbers have pasted output.
- [ ] Merge order: data → BM25 → dense → eval → hybrid/rerank → explainer → UI.
- [ ] Register new methods in `registry.py` when Kutay/Abdulkader add variants.
- [ ] Wed 2 Dec: run `python -m src.eval.run_eval` on a clean clone, freeze `results/`.
- [ ] Choose 3 demo queries with Fares; rehearse the live demo twice; record a backup video.
- [ ] Assemble the report in heading order (1–9), check the first page (title, Group 9, techstars, T10, names + IDs, repo link, video link).
- [ ] Before 6 Dec: make the repo **public** or add the instructor as collaborator; remind **all 6 members to submit individually**.

### Adding collaborators (PowerShell)
```powershell
gh api -X PUT repos/bsyilmaz/shopsense/collaborators/mehmeteminakkaya
gh api -X PUT repos/bsyilmaz/shopsense/collaborators/<github-username>
```

## Report section 1 – Problem & Scope (~0.5 page)
Problem (keyword search misses intent), target user (online shoppers + shop owners), scope (English ESCI subset, top-10 ranking with explanations), success criteria (e.g. Recall@10 and MRR above BM25, explanation correctness, < X s per query).

## Example AI prompt
```
Here is my LLM explanation module for a product search app:
<paste src/explain/llm_explainer.py>
Improve the prompt so the model never invents product features that are not in the text,
and so 'matched'/'missing' are short phrases taken from the user's query. Also make explain()
return {"matched", "missing", "summary", "latency_ms", "cost_usd"} and catch API errors with a
fallback dict. Return the full file.
```
Log it in `docs/ai_usage.md`.
