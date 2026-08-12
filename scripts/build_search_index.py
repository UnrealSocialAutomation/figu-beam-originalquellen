#!/usr/bin/env python3
"""Build a local SQLite FTS5 index with one searchable row per PDF page."""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

from pdf_text import extract_pdf_pages

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "catalog" / "documents.csv"
DEFAULT_INDEX = ROOT / "catalog" / "search-index.sqlite3"


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE documents (
            local_path TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            title TEXT NOT NULL,
            original_url TEXT NOT NULL,
            source_page TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            rights_status TEXT NOT NULL
        );
        CREATE VIRTUAL TABLE pages USING fts5(
            local_path UNINDEXED,
            page_number UNINDEXED,
            ocr_used UNINDEXED,
            text,
            tokenize = 'unicode61 remove_diacritics 0'
        );
        """
    )


def read_catalog(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file_handle:
        return list(csv.DictReader(file_handle))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a page-aware SQLite FTS5 PDF index.")
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--ocr", action="store_true", help="OCR pages with little extractable text")
    parser.add_argument("--ocr-language", default="deu+eng")
    parser.add_argument("--min-text-chars", type=int, default=20)
    parser.add_argument("--dpi", type=int, default=200)
    parser.add_argument("--limit", type=int, help="Index only the first N catalog rows")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    catalog_path = args.catalog.resolve()
    index_path = args.index.resolve()
    rows = read_catalog(catalog_path)
    if args.limit is not None:
        rows = rows[: args.limit]
    index_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = index_path.with_suffix(index_path.suffix + ".tmp")
    temporary_path.unlink(missing_ok=True)
    errors: list[str] = []

    try:
        connection = sqlite3.connect(temporary_path)
        try:
            create_schema(connection)
            for number, row in enumerate(rows, start=1):
                local_path = row["local_path"]
                pdf_path = ROOT / local_path
                try:
                    connection.execute(
                        "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (
                            local_path,
                            row["filename"],
                            row["title"],
                            row["original_url"],
                            row["source_page"],
                            row["sha256"],
                            row["rights_status"],
                        ),
                    )
                    for page in extract_pdf_pages(
                        pdf_path,
                        use_ocr=args.ocr,
                        ocr_language=args.ocr_language,
                        min_text_chars=args.min_text_chars,
                        dpi=args.dpi,
                    ):
                        if page.text:
                            connection.execute(
                                "INSERT INTO pages VALUES (?, ?, ?, ?)",
                                (local_path, page.page_number, int(page.ocr_used), page.text),
                            )
                    if number % 25 == 0:
                        connection.commit()
                        print(f"Indexed {number}/{len(rows)} PDFs")
                except (OSError, RuntimeError, sqlite3.Error) as error:
                    errors.append(f"{local_path}: {error}")
            connection.commit()
        finally:
            connection.close()

        if errors:
            print("Index build failed:", file=sys.stderr)
            print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
            temporary_path.unlink(missing_ok=True)
            return 1
        index_path.unlink(missing_ok=True)
        temporary_path.replace(index_path)
    except sqlite3.OperationalError as error:
        print(f"SQLite FTS5 is unavailable: {error}", file=sys.stderr)
        temporary_path.unlink(missing_ok=True)
        return 1

    print(f"Wrote SQLite FTS5 index: {index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
