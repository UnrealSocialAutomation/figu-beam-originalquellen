#!/usr/bin/env python3
"""Tests for the catalog validator."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from validate_catalog import validate_documents, validate_urls


class TestCatalogValidation(unittest.TestCase):
    def test_accepts_valid_source_url(self):
        rows = [{"original_url": "https://www.figu.org/gratisschriften"}]
        self.assertEqual(validate_urls(rows, "original_url"), [])

    def test_rejects_duplicate_source_url(self):
        rows = [
            {"original_url": "https://www.figu.org/gratisschriften"},
            {"original_url": "https://www.figu.org/gratisschriften"},
        ]
        self.assertEqual(len(validate_urls(rows, "original_url")), 1)

    def test_rejects_unknown_rights_status(self):
        rows = [{"filename": "example.pdf", "rights_status": "maybe", "original_url": "https://example.org/example.pdf"}]
        errors = validate_documents(rows)
        self.assertTrue(any("rights_status" in error for error in errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
