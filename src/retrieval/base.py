"""Common interface for every ranker. Every retrieval method in the project implements this.

The app, the hybrid fusion and the evaluation only talk to `Retriever`, so each member can
build their own method independently and it plugs in without changes elsewhere.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


@dataclass
class Result:
    product_id: str
    score: float


class Retriever(ABC):
    name: str = "base"

    @abstractmethod
    def fit(self, products: pd.DataFrame) -> "Retriever":
        """Index the products. `products` has columns: product_id, text."""

    @abstractmethod
    def search(self, query: str, k: int = 10) -> list[Result]:
        """Return the top-k products, best first."""
