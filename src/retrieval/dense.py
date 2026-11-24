"""Dense embedding ranker with a FAISS index. Owner: Kutay.

TODO (Kutay):
- fit(): encode product texts with sentence-transformers (normalize_embeddings=True),
  build a faiss.IndexFlatIP, and cache embeddings to data/ so they are not recomputed every run.
- search(): encode the query, search the index, return Result objects.
- Compare 2–3 models (e.g. a small fast model vs. a larger one; a multilingual one if we
  want Turkish queries). Record model name, dimension and indexing time for the report.
"""
from __future__ import annotations

import pandas as pd

from .base import Result, Retriever


class DenseRetriever(Retriever):
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.name = f"Dense ({model_name.split('/')[-1]})"

    def fit(self, products: pd.DataFrame) -> "DenseRetriever":
        # Starting point (pseudocode):
        # 1. self.model = SentenceTransformer(self.model_name)
        # 2. if a cached .npy for this model + product ids exists in data/: load it
        #    else: emb = self.model.encode(texts, normalize_embeddings=True, batch_size=64,
        #                                  show_progress_bar=True); save it
        # 3. self.index = faiss.IndexFlatIP(emb.shape[1]); self.index.add(emb.astype("float32"))
        # 4. keep self.ids; print dimension and indexing time; return self
        raise NotImplementedError("Kutay: implement embedding + FAISS indexing")

    def search(self, query: str, k: int = 10) -> list[Result]:
        # Starting point (pseudocode):
        # 1. q = self.model.encode([query], normalize_embeddings=True)
        # 2. scores, idx = self.index.search(q, min(k, len(self.ids)))
        # 3. return Result objects for idx[0] (FAISS returns them best first)
        raise NotImplementedError("Kutay: implement dense search")
