# 9. References and AI Usage Statement

*Author: Fares Mahmoud Hafez Fares. Bibliography repeated from `docs/references.md`; 9.2 reports
`docs/ai_usage.md`.*

## 9.1 References

Sources [1]–[5] are method papers and [6] is the benchmark dataset we evaluate on. Each source was
opened and checked by a team member on the publisher's page, arXiv or ACL Anthology (title, authors,
year, venue, pages); the numbering matches the citations in section 2.

1. S. Robertson and H. Zaragoza. **The Probabilistic Relevance Framework: BM25 and Beyond.**
   *Foundations and Trends in Information Retrieval*, 4(1-2):1-174, 2009.
   https://doi.org/10.1561/1500000019

2. N. Reimers and I. Gurevych. **Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.**
   In *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the
   9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, pp. 3982-3992, 2019.
   https://aclanthology.org/D19-1410/

3. V. Karpukhin, B. Oguz, S. Min, P. Lewis, L. Wu, S. Edunov, D. Chen and W. Yih.
   **Dense Passage Retrieval for Open-Domain Question Answering.**
   In *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*,
   pp. 6769-6781, 2020.
   https://aclanthology.org/2020.emnlp-main.550/

4. G. V. Cormack, C. L. A. Clarke and S. Buettcher.
   **Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods.**
   In *Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in
   Information Retrieval (SIGIR '09)*, pp. 758-759, 2009.
   https://doi.org/10.1145/1571941.1572114

5. R. Nogueira and K. Cho. **Passage Re-ranking with BERT.**
   arXiv preprint arXiv:1901.04085, 2019.
   https://arxiv.org/abs/1901.04085

6. C. K. Reddy, L. Marquez, F. Valero, N. Rao, H. Zaragoza, S. Bandyopadhyay, A. Biswas, A. Xing and
   K. Subbian. **Shopping Queries Dataset: A Large-Scale ESCI Benchmark for Improving Product Search.**
   arXiv preprint arXiv:2206.06588, 2022.
   https://arxiv.org/abs/2206.06588

## 9.2 AI usage statement

**Principle.** We used Claude, Claude Code and ChatGPT for code, tests, documentation and report drafts.
Whenever a tool wrote or changed a file we added a row to `docs/ai_usage.md` in the same pull request,
before merge, so the log records what actually happened. Two rules bounded AI's contribution: no measured
result comes from an AI answer – every retrieval, latency and quality figure in sections 5–7 comes from
our own runs in `results/`, and the one external figure we quote (OpenAI pricing, row 15) is cited to the
official pricing page with its access date – and no bibliography entry was accepted on an AI's word
alone. AI suggested candidate papers (row 23), but a reference entered 9.1 only after a member opened the
source and checked title, authors, year, venue and pages. Each of us can explain every line they
submitted.

The table groups the log rows by member and gives each row's number. "Not recorded" means no verification
entry was written for that row – we do not describe checks that never happened.

| Member | Tool(s) | What AI produced | How it was verified |
|---|---|---|---|
| Bayram Selim Yılmaz (team leader) · rows 7, 8, 12–15, 19, 26 | Claude | Repository skeleton (`Retriever` interface, TF-IDF baseline, metrics, Streamlit stub); workflow, task files, toy data, contract tests, CI; rewritten LLM explainer (fallback, parallel `explain_many`, cache, cost/latency log, grounded score, prompt v2); quality-check and Gain & Value scripts with tests; drafts of sections 1 and 6, user-test protocol; OpenAI price lookup; shared retrievers and dense-model defaults (`registry.py`, `.env.example`); final-run and failure-example scripts, cover template, consistency fixes | Not recorded for any of the eight; only the common gate (green CI, reviewed PR) applies. |
| Mehmet Emin Akkaya · rows 9–10, 27 | Claude Code | ESCI preparation script (cleaning, queries without an Exact product dropped, dev/test split, data summary) with tests and the data README; extended evaluation script (`--split`, Recall@50, MRR on the top 10, warm-up, median and p95 latency, `per_query.csv`, `env.txt`) with tests; draft of section 5 | Rows 9–10: not recorded. Row 27: 5.1 numbers from `results/data_summary.txt` of our run; settings checked against the retriever files; results left empty until the final run. |
| Enes Özbek · rows 11, 20 | Claude | BM25 (`rank_bm25`, shared `tokenize()`, `k1`/`b`, indexing-time print) and TF-IDF on the shared tokenizer with `ngram_range`/`min_df`; BM25 slides, draft of section 7, unlabelled-results share | Row 11: pytest (contract tests pass), `run_eval` on toy data and the real test split, every line read, formula checked against the `rank_bm25` source. Row 20: numbers from our run (`results/results.csv`, `results/env.txt`); Enes reviews the text before submission. |
| Kutay Büyükdereci · rows 16–18 | ChatGPT | `DenseRetriever`, FAISS index, embedding cache, model prefixes, configurable batch size; help with model evaluation and its documentation; architecture diagram; draft of section 4 | Row 16: pytest (36 passed, 10 skipped), cache hits verified, Streamlit tested on toy data, three models compared on 100 dev queries against saved CSVs. Row 17: diagram checked against the team tasks and final PNG. Row 18: draft compared with diagram, tasks and results; final integration check pending. |
| Abdulkader Barakat · rows 21–24 | Claude | First version of the RRF hybrid code and the cross-encoder reranker, both explained; candidate papers, reference formatting, section 2 summary drafts; two uncommitted scratch scripts for tuning and for reranker quality/latency on dev | Rows 21–22: read line by line, run on toy data, tuned and measured on the dev split with his own runs, pytest passes (46 passed for the hybrid). Row 23: every paper opened and verified (publisher page, ACL Anthology, arXiv), summaries checked against the abstracts. Row 24: read line by line, dev queries only, metrics reused from `src/eval/metrics.py`, numbers from his own runs. |
| Fares Mahmoud Hafez Fares · row 25 | Claude | Streamlit app – Search, Compare (🆕 for products only the better method finds), `explain_many` cards, latency/cost footer, About tab, error handling – and the README Run section | Row 25: every view clicked through with `AppTest` and in a browser on toy data, including a crashing method, a failed LLM call and `$ * [ ]` in product text; pytest (31 passed; dense and reranker tests need a download). Still to do per the log: real ESCI data, all methods, a real key. |

The rows added at the end of the log record the final integration pass: the final evaluation run and
the section 5 numbers, the independent re-check and rewrite of section 7, drafts of sections 3 and 9,
the explanation run behind section 6, and the slide deck with the recording script. They are written in
the same fields as every other row, and they name the tool that actually produced the change.

**Limits we set for ourselves.** No API key or personal data goes into an AI tool; AI output is a draft
its owner reviews, edits and can explain, never final text; and the tests (`pytest -q`, GitHub Actions)
and pull-request review are the gate before `main`. The log is written when the change is made, not
later, so rows without a real check stay empty.

**Collaboration model.** As in `docs/WORKFLOW.md`: one branch per member and task, one pull request per
feature, CI on every pull request, and review and merge by the team leader.