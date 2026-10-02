#!/usr/bin/env python3
"""Tests for the catalog validator."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_catalog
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

    def test_build_catalog_preserves_explicit_rights_and_defaults_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest_path = root / "figu-corrigenda-manifest.json"
            output_path = root / "documents.csv"
            manifest_path.write_text(
                json.dumps(
                    {
                        "page_url": "https://example.org/source",
                        "local_directory": "documents/figu-corrigenda",
                        "files": [
                            {
                                "filename": "layout_1.pdf",
                                "title": "Verified title",
                                "url": "https://example.org/layout_1.pdf",
                                "rights_status": "permission-confirmed",
                                "license_url": "",
                                "notes": "Permission confirmed.",
                            },
                            {
                                "filename": "other.pdf",
                                "url": "https://example.org/other.pdf",
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )

            with patch.object(build_catalog, "manifest_paths", return_value=[manifest_path]):
                with patch.object(build_catalog, "OUTPUT_PATH", output_path):
                    build_catalog.main()

            with output_path.open(newline="", encoding="utf-8") as file_handle:
                rows = list(csv.DictReader(file_handle))

        self.assertEqual(rows[0]["title"], "Verified title")
        self.assertEqual(rows[0]["rights_status"], "permission-confirmed")
        self.assertEqual(rows[0]["notes"], "Permission confirmed.")
        self.assertEqual(rows[1]["rights_status"], "unknown")


if __name__ == "__main__":
    unittest.main(verbosity=2)
