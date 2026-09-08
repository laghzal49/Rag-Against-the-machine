"""Discover source files, chunk their exact text, and build a BM25 index."""

from pathlib import Path

from tqdm import tqdm

from .chunking import chunk_python_file, chunk_text, DEFAULT_MAX_CHUNK_SIZE
from .bm25 import Bm25
from .modele import Chunk
from .file_reader import read_source_file
from .chunking import _validate_options


class Indexer:
    """Build a complete index from Python, Markdown, and text files."""

    def __init__(
        self,
        path: str,
        k: float = 1.5,
        b: float = 0.5,
        max_size_chunks: int = DEFAULT_MAX_CHUNK_SIZE,
    ) -> None:
        """Validate chunk sizing and index the requested source path.

        Args:
            path: Corpus directory or source file.
            k: Positive BM25 saturation parameter.
            b: BM25 length normalization between zero and one.
            max_size_chunks: Maximum characters per chunk, from 1 to 2000.

        Raises:
            ValueError: If the path, chunk size, or BM25 settings are invalid.
        """
        _validate_options(max_size_chunks)
        self.path: str = path
        self.paths: list[Path] = self.find_files(path)
        self.max_size: int = max_size_chunks
        self.chunks: list[Chunk] = self.chunk_all_files()
        self.bm25: Bm25 = Bm25(self.chunks, k=k, b=b)

    def dfs_file(self, path: Path) -> list[Path]:
        """Walk files deterministically, skipping symbolic links.

        Args:
            path: File or directory at which traversal begins.

        Returns:
            Supported source file paths in deterministic traversal order.
        """
        data: list[Path] = []
        if path.is_dir():
            for child in sorted(path.iterdir()):
                if child.is_symlink():
                    continue
                if child.is_dir():
                    data.extend(self.dfs_file(child))
                else:
                    if self.is_useful_file(child):
                        data.append(child)
        else:
            if self.is_useful_file(path):
                data.append(path)

        return data

    def is_useful_file(self, path: Path) -> bool:
        """Return whether the file has a supported text extension.

        Args:
            path: Candidate source file path.

        Returns:
            True for Python, Markdown, and plain-text extensions.
        """
