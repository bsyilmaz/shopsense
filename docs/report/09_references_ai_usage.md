# 9. References and AI Usage Statement

*Author: Fares Mahmoud Hafez Fares.*

## 9.1 Academic references

All six sources were opened and checked on the publisher's page, the ACL Anthology or arXiv (title,
authors, year, venue, pages).

[1] S. Robertson and H. Zaragoza. The Probabilistic Relevance Framework: BM25 and Beyond.
*Foundations and Trends in Information Retrieval*, 4(1-2):1-174, 2009.
https://doi.org/10.1561/1500000019

[2] N. Reimers and I. Gurevych. Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.
In *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the
9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, pp. 3982-3992, 2019.
https://aclanthology.org/D19-1410/

[3] V. Karpukhin, B. Oguz, S. Min, P. Lewis, L. Wu, S. Edunov, D. Chen and W. Yih. Dense Passage
Retrieval for Open-Domain Question Answering. In *Proceedings of the 2020 Conference on Empirical
Methods in Natural Language Processing (EMNLP)*, pp. 6769-6781, 2020.
https://aclanthology.org/2020.emnlp-main.550/

[4] G. V. Cormack, C. L. A. Clarke and S. Buettcher. Reciprocal Rank Fusion outperforms Condorcet
and individual Rank Learning Methods. In *Proceedings of the 32nd International ACM SIGIR Conference
on Research and Development in Information Retrieval (SIGIR '09)*, pp. 758-759, 2009.
https://doi.org/10.1145/1571941.1572114

[5] R. Nogueira and K. Cho. Passage Re-ranking with BERT. arXiv preprint arXiv:1901.04085, 2019.
https://arxiv.org/abs/1901.04085

[6] C. K. Reddy, L. Marquez, F. Valero, N. Rao, H. Zaragoza, S. Bandyopadhyay, A. Biswas, A. Xing and
K. Subbian. Shopping Queries Dataset: A Large-Scale ESCI Benchmark for Improving Product Search.
arXiv preprint arXiv:2206.06588, 2022. https://arxiv.org/abs/2206.06588

## 9.2 Data, models and other sources

- **Dataset:** Amazon Shopping Queries Dataset (ESCI), https://github.com/amazon-science/esci-data,
  Apache License 2.0. Described in [6].
- **Embedding models (Hugging Face Hub):** `BAAI/bge-small-en-v1.5`,
  `sentence-transformers/all-MiniLM-L6-v2`,
  `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- **Reranker (Hugging Face Hub):** `cross-encoder/ms-marco-MiniLM-L-6-v2`.
- **LLM:** DeepSeek `deepseek-flash` (DeepSeek-V4.1-Flash) through the DeepSeek API. Model list,
  prices and thinking-mode switch: https://api-docs.deepseek.com/quick_start/pricing and
  https://api-docs.deepseek.com/guides/thinking_mode/ (accessed 30 November 2026).
- **Listed price of `gpt-4o-mini` quoted in section 3:** OpenAI API pricing page,
  https://developers.openai.com/api/docs/pricing (accessed 24 November 2026).
- **Libraries:** sentence-transformers, FAISS, rank-bm25, scikit-learn, pandas, PyTorch, Streamlit,
  the OpenAI Python client (`requirements.txt`).

## 9.3 AI Usage Statement

AI tools were used in every part of the project. The table lists each use, the part of the project,
the team member responsible and how the output was checked. It is kept in the repository as
`docs/ai_usage.md`; the same information is summarised on the AI Usage slide of the presentation.

All numbers in this report were measured by running our own code on our own machines; none was
taken from an AI answer. One measurement is itself made by an AI: the correctness of the LLM
explanations was judged by an LLM (Claude), and the report says so wherever that figure appears
(sections 1, 6 and 7).

<!-- AI_USAGE_TABLE: scripts/build_report.py inserts the table from docs/ai_usage.md here -->
The table is in [docs/ai_usage.md](../ai_usage.md); the report PDF contains it in full.
