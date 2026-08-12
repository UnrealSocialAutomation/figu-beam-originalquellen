#!/usr/bin/env python3
"""Search the local SQLite FTS5 PDF index."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = ROOT / "catalog" / "search-index.sqlite3"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search the SQLite FTS5 page index.")
    parser.add_argument("query", help="FTS5 query; quote phrases for exact matches")
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--literal", action="store_true", help="Search the complete query as one phrase")
    parser.add_argument("--json", action="store_true", help="Emit JSON lines")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    index_path = args.index.resolve()
    if not index_path.is_file():
        print(f"Index not found: {index_path}. Run build_search_index.py first.", file=sys.stderr)
        return 1
    query = args.query
    if args.literal:
        query = '"' + query.replace('"', '""') + '"'

    connection = sqlite3.connect(index_path)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            """
            SELECT p.local_path, p.page_number, p.ocr_used,
                   d.title, d.original_url, d.sha256, d.rights_status,
                   snippet(pages, 3, '[', ']', '...', 32) AS snippet,
                   bm25(pages) AS rank
            FROM pages AS p
            JOIN documents AS d ON d.local_path = p.local_path
            WHERE pages MATCH ?
            ORDER BY rank
            LIMIT ?
            """,
            (query, args.limit),
        ).fetchall()
    except sqlite3.OperationalError as error:
        print(f"Invalid FTS5 query: {error}", file=sys.stderr)
        return 2
    finally:
        connection.close()

    for row in rows:
        result = dict(row)
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        else:
            marker = " [OCR]" if result["ocr_used"] else ""
            print(f"{result['local_path']}:{result['page_number']}{marker}: {result['snippet']}")
            print(f"  Source: {result['original_url']}")
            print(f"  Rights: {result['rights_status']} | SHA-256: {result['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
