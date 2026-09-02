"""Chunk Python, Markdown, and text files for indexing."""

import tree_sitter_python as ts_python
from tree_sitter import Language, Parser, Node

from .modele import Chunk


DEFAULT_MAX_CHUNK_SIZE = 2000
MAX_CHUNK_SIZE = 2000

PYTHON_LANGUAGE = Language(ts_python.language())
PYTHON_PARSER = Parser(PYTHON_LANGUAGE)


def _validate_options(max_chunk_size: int) -> None:
    """Require an integer chunk size between 1 and 2,000 characters.

    Args:
        max_chunk_size: Maximum characters allowed in one chunk.

    Raises:
        ValueError: If the size is a boolean, non-integer, or out of range.
    """
    if (
        isinstance(max_chunk_size, bool)
        or not isinstance(max_chunk_size, int)
        or not 1 <= max_chunk_size <= MAX_CHUNK_SIZE
    ):
        raise ValueError(
            f"max_chunk_size must be an integer between 1 and "
            f"{MAX_CHUNK_SIZE}; got {max_chunk_size!r}"
        )


def _make_chunk(
    text: str, file_path: str, start: int, end: int, offset: int = 0
) -> Chunk:
    """Create a chunk from a character range in the original text.

    Args:
        text: Source text or a substring of the original file.
        file_path: Path associated with the source.
        start: Included character offset.
        end: Excluded character offset.
        offset: Original-file character offset of the supplied text.

    Returns:
        A chunk containing ``text[start:end]``.
    """
    return Chunk(
        file_path=file_path,
        first_character_index=start + offset,
        last_character_index=end + offset,
        text=text[start:end],
    )


def chunk_text(
    text: str,
    file_path: str,
    max_chunk_size: int = DEFAULT_MAX_CHUNK_SIZE,
    offset: int = 0,
) -> list[Chunk]:
    """Split text into bounded, overlapping character windows.

    Adjacent windows overlap by min(200, max_chunk_size // 5) characters.

    Args:
        text: File contents to split.
        file_path: Path stored with each chunk.
        max_chunk_size: Maximum characters per chunk, from 1 to 2,000.
        offset: Original-file character offset of the supplied text.

    Returns:
        Chunks in source order, or an empty list for empty text.

    Raises:
        ValueError: If max_chunk_size is not an integer from 1 to 2,000.
    """
    _validate_options(max_chunk_size)
    if not text:
        return []

    chunks: list[Chunk] = []
    start = 0

    while start < len(text):
        end = min(start + max_chunk_size, len(text))
        chunks.append(_make_chunk(text, file_path, start, end, offset))

        if end == len(text):
            break

        start = end - min(200, max_chunk_size // 5)

    return chunks


def give_byte_to_len(raw: bytes, node: Node) -> tuple[int, int]:
