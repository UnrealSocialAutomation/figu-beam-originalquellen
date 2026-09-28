#!/usr/bin/env python3
"""Tests for the isolated Community Cloud bundle builder."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_community_bundle import PUBLIC_FIELDS, build_bundle, make_public_documents


class TestCommunityBundle(unittest.TestCase):
    def test_only_allowlisted_fields_are_exported(self):
        row = {
            "filename": "example.pdf",
            "title": "Example",
            "author": "Author",
            "language": "de",
            "category": "essays",
            "original_url": "https://example.org/example.pdf",
            "source_page": "https://example.org/essays",
            "source_host": "example.org",
            "rights_status": "unknown",
            "local_path": "documents/essays/example.pdf",
            "sha256": "private-hash",
            "notes": "private note",
        }

        [document] = make_public_documents([row])

        self.assertEqual(set(document), set(PUBLIC_FIELDS))
        self.assertNotIn("local_path", document)
        self.assertNotIn("sha256", document)

    def test_rejects_non_https_source_urls(self):
        row = {
            "filename": "example.pdf",
            "original_url": "http://example.org/example.pdf",
        }

        with self.assertRaisesRegex(ValueError, "valid HTTPS URL"):
            make_public_documents([row])

    def test_bundle_contains_only_app_requirements_and_catalog(self):
        fields = (*PUBLIC_FIELDS, "local_path", "sha256")
        row = {
            "filename": "example.pdf",
            "title": "Example",
            "original_url": "https://example.org/example.pdf",
            "source_page": "https://example.org/essays",
            "local_path": "documents/essays/example.pdf",
            "sha256": "private-hash",
        }

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory)
            catalog_path = temporary_root / "documents.csv"
            with catalog_path.open("w", newline="", encoding="utf-8") as file_handle:
                writer = csv.DictWriter(file_handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(row)

            output_dir = temporary_root / "bundle"
            self.assertEqual(build_bundle(catalog_path, output_dir), 1)

            bundle_files = {
                path.relative_to(output_dir).as_posix()
                for path in output_dir.rglob("*")
                if path.is_file()
            }
            self.assertEqual(
                bundle_files,
                {"app.py", "app_theme.py", "requirements.txt", "catalog/documents.json"},
            )
            exported = json.loads((output_dir / "catalog" / "documents.json").read_text(encoding="utf-8"))
            self.assertEqual(len(exported), 1)
            self.assertNotIn("local_path", exported[0])
            self.assertNotIn("sha256", exported[0])

    def test_refuses_preexisting_unexpected_files(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory)
            output_dir = temporary_root / "bundle"
            documents_dir = output_dir / "documents"
            documents_dir.mkdir(parents=True)
            (documents_dir / "private.pdf").write_bytes(b"pdf")

            with self.assertRaisesRegex(ValueError, "unexpected files"):
                build_bundle(temporary_root / "missing.csv", output_dir)


if __name__ == "__main__":
    unittest.main(verbosity=2)