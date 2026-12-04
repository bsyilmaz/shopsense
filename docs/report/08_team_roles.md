# 8. Team and Roles

*Author: Fares Mahmoud Hafez Fares. This table repeats the Members sheet of the shared registration
Excel (Group 9, team techstars).*

| Member | Student ID | Role in team | Technical component owned | Report section(s) written | Part in presentation / video |
|---|---|---|---|---|---|
| Bayram Selim Yılmaz (team leader) | 2309011053 | Team Leader / Project Manager | LLM-generated match explanations, prompt design, cost and latency logging per query (`src/explain/`, `src/value/`) | 1 Problem and Scope, 6 Gain and Value | Introduces the problem and the target user (video 0:00–0:15); explains the match explanations and the quantified gain |
| Fares Mahmoud Hafez Fares | 2309015220 | Frontend / UI Developer | Streamlit interface (query input, ranked results, compare view, explanation cards), pipeline integration, repository, README and single run command (`app.py`) | 8 Team and Roles, 9 References and AI Usage Statement | Runs the live demo; presents the AI usage slide |
| Mehmet Emin Akkaya | 2309011036 | Data Engineer | Dataset selection (ESCI subset), text cleaning and normalisation, labelled test set, evaluation pipeline: Recall@k, MRR, nDCG, latency (`src/data/`, `src/eval/`) | 5 Implementation and Results | Explains the dataset, the test set and the results table |
| Enes Özbek | 2309011083 | Model / Retrieval Engineer | TF-IDF and BM25 baseline rankers (`src/retrieval/tfidf.py`, `bm25.py`) | 7 Limitations and Future Work | Presents the TF-IDF / BM25 baseline |
| Kutay Büyükdereci | 220901560 | Model / Retrieval Engineer | Embedding models (comparison of three models), FAISS vector index, semantic search (`src/retrieval/dense.py`) | 4 Technical Architecture | Explains the architecture diagram and the retrieval pipeline |
| Abdulkader Barakat | 229913331 | Research & Literature | Hybrid search (BM25 + dense, Reciprocal Rank Fusion), cross-encoder reranker (`src/retrieval/hybrid.py`, `rerank.py`) | 2 Literature Review, 3 Alternative Methods | Presents the literature and the alternatives comparison table |

Every member owns at least one technical component. Work was done on one branch per task and merged
through pull requests, each checked by the automatic tests (`docs/WORKFLOW.md`). All members can explain every component of the architecture in section 4.
