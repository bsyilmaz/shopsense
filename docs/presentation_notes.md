# Presentation and video script

*Group 9 · team techstars · ShopSense. Target length **7–8 minutes**. The slide numbers below are
`docs/presentation.pptx`; every slide already carries its speaker note with the same text.*

## Recording setup (do this first)

1. Run the app from the repo root: `streamlit run app.py` (first start embeds the catalogue – wait for
   "streamlit run" URL, then open http://localhost:8501).
2. Put a key in `.env` before recording if you want the explanation cards live; without one they show
   "Explanation unavailable" and the demo is weaker. **Never show `.env` on screen.**
3. Record at 1920×1080. Close other windows. Hide the bookmarks bar and any personal tabs.
4. Have the two demo queries typed in advance: `hinatab` and `square neck dresses for women`.
5. Record the sections separately and cut them together; a 7-minute single take is not required.

## Shot list and who speaks

| Time | Slide | Who | What is on screen | Key line to say |
|---|---|---|---|---|
| 0:00–0:15 | 1 | Bayram | Title slide | "We are Group 9, techstars; ShopSense makes product search accurate *and* explainable." |
| 0:15–1:00 | 2 | Bayram | Problem slide | "Shoppers describe a need; keyword search fails on vocabulary and gives no reason." |
| 1:00–1:40 | 3 | Kutay | Pipeline strip | "Six stages, one `Retriever` interface, so app and evaluation run identical inputs." |
| 1:40–2:20 | 4 | Kutay | Architecture diagram | "Every model is named, and only the explanation leaves the machine." |
| 2:20–3:00 | 5 | Mehmet Emin | Data and protocol | "500 queries split 100 dev / 400 test; every number in the table is from the test split." |
| 3:00–3:30 | 6 | Abdulkader | Methods table | "Seven methods on one interface; settings are exactly what the code runs." |
| 3:30–4:30 | 7 | Mehmet Emin | Results table | "nDCG@10 0.7109 against 0.6069 for BM25 — plus 17.1 % relative, target was 10 %." |
| 4:30–5:00 | 8 | Mehmet Emin | Latency slide | "The price: 2.56 s median, target was one second. We report the miss." |
| 5:00–5:55 | 9 | Fares | **Live demo** | "Typo 'hinatab': BM25 gives books, ShopSense gives five Exact figures." |
| 5:55–6:35 | 10 | Bayram | Explanation slide | "Each requirement gets ✓ or ✗, and every claim is checked against the product text." |
| 6:35–7:05 | 11 | Enes | Limitations | "What we did not achieve, and what we would do next." |
| 7:05–7:20 | 12 | Fares | Team and links | "One branch, one PR per member, AI use logged per change. Repository link." |

## Live demo beats (Fares, 5:00–5:55)

1. **Search tab, query `hinatab`.** Show the top-5: all Naruto/Hinata figures (Exact). Say the BM25
   number from slide 9: nDCG@10 0.000 → 0.893.
2. **Compare tab, same query.** Point at 🆕 markers — products only the right-hand method finds.
3. **Explain matches.** Click once; show ✓/✗ cards. If the free API is slow, cut to a pre-recorded
   clip of the same cards — do **not** wait 30 s on camera.
4. **About tab.** Show the evaluation table pulled from `results/results.csv` — same numbers as the
   report, no hand-typed figures.
5. If anything fails live: say "let's look at the recorded run" and cut. Have that clip ready.

## What not to say

- Do not promise numbers that are not in the report (no "10× faster", no invented user-study results).
- Do not claim the latency target was met; slide 8 says it was not, and that honesty is part of the grade.
- Do not say the human explanation judgement is finished — it is still pending (section 6).

## Upload

YouTube **unlisted** or a Google Drive link with "anyone with the link" access. Test the link in a
private/incognito window, then put it in `docs/report/00_cover.md` and in the Blackboard submission.
