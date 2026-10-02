#!/usr/bin/env python3
"""Search the local SQLite FTS5 PDF index."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = ROOT / "catalog" / "search-index.sqlite3"
DEFAULT_AGENT_TEXT_DIR = ROOT / ".agent-readable"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search the SQLite FTS5 page index.")
    parser.add_argument("query", nargs="?", help="FTS5 query; quote phrases for exact matches")
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--literal", action="store_true", help="Search the complete query as one phrase")
    parser.add_argument("--json", action="store_true", help="Emit JSON lines")
    parser.add_argument(
        "--export-markdown",
        action="store_true",
        help="Export indexed PDF text to local Markdown for workspace text search",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_AGENT_TEXT_DIR)
    return parser


def output_path(output_dir: Path, local_path: str) -> Path:
    relative_path = PurePosixPath(local_path)
    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise ValueError(f"Unsafe catalog path: {local_path}")
    return output_dir.joinpath(*relative_path.parts).with_suffix(".md")


def render_document(document: sqlite3.Row, pages: list[sqlite3.Row]) -> str:
    lines = [
        f"# {document['title']}",
        "",
        f"- Source PDF: `{document['local_path']}`",
        f"- Original URL: {document['original_url']}",
        f"- Source page: {document['source_page']}",
        f"- SHA-256: `{document['sha256']}`",
        f"- Rights status: `{document['rights_status']}`",
        "",
    ]
    for page in pages:
        lines.extend((f"## PDF page {page['page_number']}", ""))
        if page["ocr_used"]:
            lines.extend(("OCR: yes", ""))
        lines.extend((page["text"].strip(), ""))
    return "\n".join(lines).rstrip() + "\n"


def export_index(index_path: Path, output_dir: Path) -> int:
    if not index_path.is_file():
        raise FileNotFoundError(
            f"Index not found: {index_path}. Run scripts/build_search_index.py first."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(index_path)
    connection.row_factory = sqlite3.Row
    try:
        documents = connection.execute(
            """
            SELECT local_path, title, original_url, source_page, sha256, rights_status
            FROM documents
            ORDER BY local_path
            """
        ).fetchall()
        for document in documents:
            pages = connection.execute(
                """
                SELECT page_number, ocr_used, text
                FROM pages
                WHERE local_path = ?
                ORDER BY CAST(page_number AS INTEGER)
                """,
                (document["local_path"],),
            ).fetchall()
            destination = output_path(output_dir, document["local_path"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(render_document(document, pages), encoding="utf-8")
    finally:
        connection.close()

    (output_dir / "README.md").write_text(
        "# Agent-readable local PDF text cache\n\n"
        f"Exported {len(documents)} documents from the local SQLite page index. "
        "Each Markdown file mirrors a source PDF path and contains text grouped "
        "under `PDF page N` headings. Search this directory as workspace text; "
        "include ignored files. Cite the original PDF and page. This local cache "
        "is Git-ignored and must not be committed or published.\n",
        encoding="utf-8",
    )
    return len(documents)


def main() -> int:
    args = build_parser().parse_args()
    if args.export_markdown:
        try:
            count = export_index(args.index.resolve(), args.output.resolve())
        except (OSError, sqlite3.Error, ValueError) as error:
            print(f"Agent-readable export failed: {error}", file=sys.stderr)
            return 1
        print(f"Exported {count} documents to {args.output.resolve()}")
        return 0
    if not args.query:
        build_parser().error("query is required unless --export-markdown is used")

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
