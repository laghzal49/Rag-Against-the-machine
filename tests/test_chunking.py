"""Regression checks for exact file provenance and bounded chunks."""

import unittest

from src.chunking import chunk_python_file, chunk_text


class ChunkingTests(unittest.TestCase):
    def test_unicode_offsets_after_crlf_and_blank_lines(self) -> None:
        lines = ['café = "🌿"', '变量 = "été"', 'total = 3']
        text = '\r\n\r\n'.join(lines) + '\r\n'
        chunks = chunk_python_file(text, "fixture.py", max_chunk_size=13)
        self.assertEqual([chunk.text for chunk in chunks], lines)
        for line, chunk in zip(lines, chunks):
            start = text.index(line)
            self.assertEqual(chunk.first_character_index, start)
            self.assertEqual(chunk.last_character_index, start + len(line))

    def test_oversized_python_node_preserves_source_ranges(self) -> None:
        text = 'café = "🌿' + 'é' * 70 + '"\r\nnext_value = 10\r\n'
        chunks = chunk_python_file(text, "fixture.py", max_chunk_size=20)
        self.assertGreater(len(chunks), 2)
        for chunk in chunks:
            start = chunk.first_character_index
            end = chunk.last_character_index
            self.assertEqual(chunk.text, text[start:end])
            self.assertLessEqual(end - start, 20)
        self.assertEqual(chunks[-1].text, "next_value = 10")

    def test_markdown_windows_keep_expected_overlap(self) -> None:
        text = 'é🌿' * 14
        chunks = chunk_text(text, "fixture.md", max_chunk_size=10)
        self.assertEqual(
            [chunk.first_character_index for chunk in chunks], [0, 8, 16, 24]
        )
        for chunk in chunks:
            start = chunk.first_character_index
            end = chunk.last_character_index
            self.assertEqual(chunk.text, text[start:end])
