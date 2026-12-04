# Submission checklist — ShopSense, Group 9 (techstars)

Deadline: **Sunday 6 December 2026, 23:59**. Every member submits **individually** on Blackboard; a
member who does not submit gets 0 (see `docs/WORKFLOW.md`). Work through this list top to bottom.

## A. Blocking gaps (a human must do these)

- [ ] **Judge the explanations (≈20 min, Bayram + one more member).** Open
      `results/explanation_check.csv` (40 rows = 20 pairs × prompt v1/v2). For every row fill
      `judge_correct` with `correct` / `partial` / `wrong` and `judge_invented` with `yes` / `no`.
      Judge without looking at the `version` column first. Then run
      `python -m src.explain.check_explanations summarize` and paste the two summary rows into
      section 6.1 (rows "explanations correct / contain an invented feature" and "improvement from
      prompt engineering"). **Section 6 currently says "pending" for exactly these cells.**
- [ ] **Fix the architecture diagram labels** (`docs/architecture.drawio` → export `docs/architecture.png`).
      Three labels no longer match the code and the measured run:
      `default k=60` → `k = 30`; `50 candidates per retriever (default)` → `100 candidates per retriever`;
      `GPT-4o-mini · commercial API` → the model actually used
      (`minimaxai/minimax-m3.1-flash` on NVIDIA NIM, or whatever the team standardises on).
      Re-export the PNG and re-run the deck build if the image changes.
- [ ] **Record the video** (script: `docs/presentation_notes.md`) and upload it unlisted.
- [ ] **Paste the video link** into `docs/report/00_cover.md` (row `Video`) and replace `[December 2026]`
      in the `Date` row.

## B. Report

- [ ] Sections present in `docs/report/`: 00 cover, 01 problem, 02 literature, 03 alternatives,
      04 architecture, 05 implementation + results, 06 gain and value, 07 limitations, 08 team,
      09 references + AI usage.
- [ ] Export one PDF (all sections, headings 1–9 in order). Check the first page: title, Group 9,
      techstars, T10, six names **with student IDs**, repo link, video link.
- [ ] Page limit and formatting of the brief respected (it is on Blackboard, not in the repo — check it).
- [ ] Every `[bracket]` placeholder is either filled or explicitly marked "pending/not measured".
      `grep -rn "\[X" docs/report/` should return nothing but intentional notes.

## C. Repository

- [ ] The instructor can open the repo. It lives under the `bsyilmaz` account, so access is given;
      if it were ever moved, make it public or add the instructor as a collaborator.
- [ ] `.env` is **not** committed (it is in `.gitignore` — verify with `git status` and `git check-ignore .env`).
- [ ] `results/` is **not** committed except `.gitkeep`; the report is self-contained without it, and
      `scripts/final_run.ps1` reproduces every number.
- [ ] CI green on `main` (`pytest -q` passes locally too).
- [ ] `docs/ai_usage.md` has a row for every AI-assisted change, including the final report pass.

## D. Security

- [ ] **Rotate the API key that was pasted in the group chat.** It was shared in plain text; assume it
      is compromised. Create a new key, put it only in `.env`, and give it to members privately.
      Never commit it and never paste it into a chat.
- [ ] Remove the key from any screenshot, slide or video frame.

## E. Submit (each member, separately)

- [ ] Report PDF attached.
- [ ] Video link in the submission text field.
- [ ] Group 9 / team techstars / topic T10 selected correctly on the Blackboard page.
- [ ] Confirm the submission receipt for **each** member — six receipts, not one.

## Numbers that must match everywhere

| Number | Value | Source |
|---|---|---|
| Test queries / products | 400 / 10,063 | `results/env.txt` |
| nDCG@10 final system | 0.7109 | `results/results.csv` |
| nDCG@10 BM25 | 0.6069 | `results/results.csv` |
| Relative nDCG@10 gain | +17.1 % | `results/gain_value.md` |
| Median latency final system | 2,560.8 ms | `results/results.csv` |
| Median latency BM25 | 13.3 ms | `results/results.csv` |
| Reference cost per search (top-5) | $0.00054 | `docs/report/06_gain_value.md` §6.3 |
