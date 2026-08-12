#!/usr/bin/env python3
"""Tests for the selectable PDF search variants."""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_search_index import create_schema
from pdf_text import normalize_text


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


if __name__ == "__main__":
    unittest.main()
