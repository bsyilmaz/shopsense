
"""Dense embedding ranker with FAISS indexing and embedding cache."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from .base import Result, Retriever
from .device import pick_device


class DenseRetriever(Retriever):

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        query_prefix: str | None = None,
        passage_prefix: str | None = None,
        batch_size: int = 64,
    ):
        self.model_name = model_name
        self.batch_size = batch_size
        self.name = f"Dense ({model_name.split('/')[-1]})"

        is_e5 = "e5-" in model_name.lower()
        is_bge = "bge-" in model_name.lower()

        default_query = ""
        if is_e5:
            default_query = "query: "
        elif is_bge:
            default_query = (
                "Represent this sentence for searching relevant passages: "
            )

        self.query_prefix = (
            default_query if query_prefix is None else query_prefix
        )
        self.passage_prefix = (
            ("passage: " if is_e5 else "")
            if passage_prefix is None else passage_prefix
        )

        self.model = None
        self.index = None
        self.ids = []

    def fit(self, products: pd.DataFrame) -> "DenseRetriever":

        start = time.perf_counter()

        self.ids = products["product_id"].astype(str).tolist()
        texts = products["text"].fillna("").astype(str).tolist()

        if not self.ids:
            raise ValueError("Product dataset is empty.")

        self.model = SentenceTransformer(
            self.model_name,
            device=pick_device(),
        )

        # Generate a unique cache key for the dataset.
        cache_data = json.dumps(
            {
                "ids": self.ids,
                "texts": texts,
                "model": self.model_name,
                "passage_prefix": self.passage_prefix,
            },
            ensure_ascii=False,
        )

        cache_hash = hashlib.sha256(
            cache_data.encode("utf-8")
        ).hexdigest()[:16]

        cache_dir = Path(__file__).resolve().parents[2] / "data"
        cache_dir.mkdir(parents=True, exist_ok=True)

        safe_name = self.model_name.replace("/", "_")
        cache_path = cache_dir / f"emb_{safe_name}_{cache_hash}.npy"

        dimension = self.model.get_sentence_embedding_dimension()
        embeddings = None

        # Load existing embeddings when available.
        if cache_path.exists():
            try:
                cached = np.load(cache_path, allow_pickle=False)

                if (
                    cached.shape == (len(self.ids), dimension)
                    and np.isfinite(cached).all()
                ):
                    embeddings = cached
                    print(f"[Dense] Cache hit: {cache_path.name}")

            except (ValueError, OSError):
                print("[Dense] Invalid cache. Rebuilding.")

        # Generate embeddings when no valid cache exists.
        if embeddings is None:

            print("[Dense] Cache miss. Encoding products...")

            passages = [
                self.passage_prefix + text for text in texts
            ]

            embeddings = self.model.encode(
                passages,
                normalize_embeddings=True,
                batch_size=self.batch_size,
                show_progress_bar=True,
                convert_to_numpy=True,
            )

            embeddings = np.ascontiguousarray(
                embeddings, dtype=np.float32
            )

            np.save(cache_path, embeddings)

        embeddings = np.ascontiguousarray(
            embeddings, dtype=np.float32
        )

        # Build the FAISS inner-product index.
        self.index = faiss.IndexFlatIP(embeddings.shape[1])
        self.index.add(embeddings)

        indexing_time = time.perf_counter() - start
        index_size = faiss.serialize_index(self.index).nbytes / (1024 ** 2)

        print(f"[Dense] Model: {self.model_name}")
        print(f"[Dense] Dimension: {embeddings.shape[1]}")
        print(f"[Dense] Products: {self.index.ntotal}")
        print(f"[Dense] Indexing time: {indexing_time:.3f} s")
        print(f"[Dense] Index size: {index_size:.3f} MB")

        return self

    def search(self, query: str, k: int = 10) -> list[Result]:

        if self.index is None or self.model is None:
            raise RuntimeError("Call fit() before search().")

        if k <= 0:
            return []

        query_embedding = self.model.encode(
            [self.query_prefix + query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        query_embedding = np.ascontiguousarray(
            query_embedding, dtype=np.float32
        )

        scores, indices = self.index.search(
            query_embedding,
            min(k, len(self.ids)),
        )

        return [
            Result(
                product_id=self.ids[int(idx)],
                score=float(score),
            )
            for score, idx in zip(scores[0], indices[0])
            if idx >= 0
        ]

