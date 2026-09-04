"""Persist and search a lexical BM25 index of source chunks."""

import math
import pickle
import re
from pathlib import Path
from collections import Counter, defaultdict
from typing import Any

from tqdm import tqdm

from .modele import Chunk, MinimalSource
from .stop_word import STOP_WORD

PATTERN = r"\b\w+\b"


def validate_k(k: int) -> None:
    """Reject result limits that are not nonnegative integers."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("k must be a nonnegative integer")


class Bm25:
    """Rank chunks using term frequency and document length normalization."""

    def __init__(
        self, chunks: list[Chunk], k: float = 1.5, b: float = 0.5
    ) -> None:
        """Build postings from chunks with valid BM25 parameters.

        Args:
            chunks: Source passages to index.
            k: Positive term-frequency saturation parameter.
            b: Length normalization parameter between zero and one.
        """
        if k <= 0 or not 0 <= b <= 1:
            raise ValueError("BM25 requires finite k > 0 and 0 <= b <= 1")
        self.chunks: list[Chunk] = chunks
        self.k1: float = k
        self.b: float = b
        self.N: int = len(self.chunks)
        self.corpus: list[list[str]] = [
            self.tokenize(doc.text) + self.tokenize(doc.file_path)
            for doc in tqdm(
                self.chunks, desc="Tokenizing chunks", unit="chunk"
            )
        ]
        self.avgdl: float = (
            sum(len(chunk) for chunk in self.corpus) / self.N if self.N else 0
        )
        self.doc_len: dict[int, int] = {
            i: len(doc) for i, doc in enumerate(self.corpus)
        }
        self.inverted: dict[str, dict[int, int]] = self.build_inverted_index()

    def tokenize(self, text: str) -> list[str]:
        """Extract lowercase words, excluding common English stopwords.

        Args:
            text: Source text, path, or query to analyze.

        Returns:
            Tokens in occurrence order, including repeated words.
        """
        tokens = []
        for token in re.findall(PATTERN, text):
            tokens.append(token.lower())
            expanded = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", token)
            parts = expanded.replace("_", " ").lower().split()
            if len(parts) > 1:
                tokens.extend(parts)
        new = []
        for token in tokens:
            if token in STOP_WORD:
