#!/usr/bin/env python3
"""Tests for the selectable PDF search variants."""

from __future__ import annotations

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_search_index import create_schema
from pdf_text import normalize_text
from search_text_index import export_index


class TestPdfText(unittest.TestCase):
    def test_normalize_text_joins_line_break_hyphen(self):
        self.assertEqual(normalize_text("Frie-\nden und\n\n\nFreiheit"), "Frieden und\n\nFreiheit")


class TestSearchIndex(unittest.TestCase):
    def test_sqlite_fts5_stores_page_metadata(self):
        connection = sqlite3.connect(":memory:")
        create_schema(connection)
        connection.execute(
            "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("documents/example.pdf", "example.pdf", "Example", "https://example.org/example.pdf", "https://example.org", "hash", "unknown"),
        )
        connection.execute(
            "INSERT INTO pages VALUES (?, ?, ?, ?)",
            ("documents/example.pdf", 4, 0, "Frieden und Freiheit für alle."),
        )
        row = connection.execute(
            "SELECT local_path, page_number FROM pages WHERE pages MATCH ?", ("Freiheit",)
        ).fetchone()
        self.assertEqual(row, ("documents/example.pdf", 4))
        connection.close()

    def test_export_writes_page_text_and_source_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            index_path = root / "search-index.sqlite3"
            output_dir = root / ".agent-readable"
            connection = sqlite3.connect(index_path)
            create_schema(connection)
            connection.execute(
                "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    "documents/example.pdf",
                    "example.pdf",
                    "Example title",
                    "https://example.org/example.pdf",
                    "https://example.org",
                    "test-hash",
                    "unknown",
                ),
            )
            connection.execute(
                "INSERT INTO pages VALUES (?, ?, ?, ?)",
                ("documents/example.pdf", 4, 0, "Chrononen bestimmen die Sekunde."),
            )
            connection.commit()
            connection.close()

            exported_count = export_index(index_path, output_dir)
            exported_text = (output_dir / "documents" / "example.md").read_text(encoding="utf-8")

        self.assertEqual(exported_count, 1)
        self.assertIn("Example title", exported_text)
        self.assertIn("https://example.org/example.pdf", exported_text)
        self.assertIn("## PDF page 4", exported_text)
        self.assertIn("Chrononen bestimmen die Sekunde.", exported_text)


if __name__ == "__main__":
    unittest.main()
