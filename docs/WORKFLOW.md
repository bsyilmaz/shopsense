# Team Workflow – how we build and merge ShopSense

Read this once before you write any code. It takes 5 minutes and saves hours of merge conflicts.

## The idea in one paragraph

Everyone works on **their own files** in **their own branch**. Every method implements the same
`Retriever` interface (`src/retrieval/base.py`), so pieces plug together without anyone touching
anyone else's code. You open a **Pull Request (PR)**; automatic tests run; **Bayram (team leader)
reviews and merges** into `main`. `main` must always run.

```
main  ──●───────────●──────────●──────────●──  (always working)
         \         / \        /          /
feature/bm25 ●──●─┘   \      /          /
                       ●──●─┘ feature/dense
                                       ●──●  feature/ui
```

## Who owns what

| Member | Branch | Files you own | Task file |
|---|---|---|---|
| Mehmet Emin | `feature/data`, `feature/eval` | `src/data/prepare_esci.py`, `src/eval/*` | [01](tasks/01-mehmet-emin-data-eval.md) |
| Enes | `feature/bm25` | `src/retrieval/tfidf.py`, `src/retrieval/bm25.py` | [02](tasks/02-enes-baseline.md) |
| Kutay | `feature/dense` | `src/retrieval/dense.py` | [03](tasks/03-kutay-dense.md) |
| Abdulkader | `feature/hybrid-rerank` | `src/retrieval/hybrid.py`, `src/retrieval/rerank.py` | [04](tasks/04-abdulkader-hybrid-rerank.md) |
| Fares | `feature/ui` | `app.py` | [05](tasks/05-fares-frontend.md) |
| Bayram | `feature/llm` | `src/explain/*`, `src/value/*`, `src/retrieval/registry.py`, `base.py` | [06](tasks/06-bayram-lead-llm.md) |

Shared files (`requirements.txt`, `README.md`, `docs/ai_usage.md`): you may add lines; do not rewrite others' lines.
**`base.py` (the interface) is frozen.** Ask Bayram in the group before changing it.

## One-time setup (everyone)

1. Accept the GitHub invitation (check your e-mail or github.com/notifications).
2. Install Python 3.10+ and Git.
3. Clone and install:
   ```bash
   git clone https://github.com/bsyilmaz/shopsense.git
   cd shopsense
   python -m venv .venv
   .venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
   pip install -r requirements.txt   # large: pulls PyTorch (can be a few GB) – let it finish
   python -m src.data.toy           # tiny fake data so you can start right now
   pytest -q                        # should pass (unfinished methods are "skipped")
   ```
   The first run of the dense model and the reranker downloads them from Hugging Face (~100 MB each) – needs internet once.
4. If you need the LLM: `copy .env.example .env` and put the key Bayram gives you in `.env`. **Never commit `.env`.**

## Daily loop

```bash
git checkout main
git pull                                   # get everyone's latest work
git checkout -b feature/bm25               # first time only; later: git checkout feature/bm25 && git merge main
# ... write code ...
pytest -q                                  # must pass
git add src/retrieval/bm25.py
git commit -m "BM25: tokenize and index products"
git push -u origin feature/bm25            # later pushes: just git push
```

Then on GitHub: **Compare & pull request** → fill the template → **Create pull request**.

### Rules for PRs
- Small PRs (one feature). A PR that touches 15 files will wait.
- The template checklist must be ticked. Paste the command + output if you report a number.
- Tests (GitHub Actions) must be green ✅. If red ❌, click "Details", fix, push again – the PR updates itself.
- Bayram reviews. If he leaves comments, fix them in the same branch and push.
- After merge: `git checkout main && git pull`.

### If you get a merge conflict
```bash
git checkout feature/yourbranch
git merge main
# open the files marked as conflicted, keep the right lines, delete the <<<< ==== >>>> markers
pytest -q
git add . && git commit -m "Merge main" && git push
```
Stuck for more than 15 minutes? Write in the group. Don't force-push, don't delete others' code.

## Using AI tools (allowed – but must be declared)

- You may use Claude/ChatGPT/Copilot for anything. Each task file has an example prompt.
- **Every time** AI writes or changes code/text, add a row to `docs/ai_usage.md` in the same PR.
  Undeclared AI use caps the whole team's grade at 50.
- You must be able to explain every line you submit. The instructor may ask anyone about any component.
- Never paste API keys or personal data into an AI tool.
- **Never copy a number or a paper reference from an AI answer.** Numbers come from our runs; papers
  must be opened and checked. Fabrication = 0 for the project.

## Timeline

| Date | What must be merged into `main` |
|---|---|
| Wed 25 Nov | Everyone cloned, `pytest` passes on your machine |
| Fri 27 Nov | Real ESCI subset (Mehmet Emin) · BM25 (Enes) |
| Sat 28 Nov | Dense search (Kutay) · evaluation on real data (Mehmet Emin) |
| Mon 30 Nov | Hybrid + reranker (Abdulkader) · LLM explanations (Bayram) · UI v1 (Fares) |
| Tue 1 Dec | **Code freeze** – only bug fixes after this |
| Wed 2 Dec | Final results table (`results/results.csv`) · error analysis |
| Thu 3 Dec | Every report section drafted (each owner writes theirs) |
| Fri 4 Dec | Slides + video recorded |
| Sat 5 Dec | Final review, PDF export |
| **Sun 6 Dec 23:59** | **Every member submits individually** – a member who does not submit gets 0 |
