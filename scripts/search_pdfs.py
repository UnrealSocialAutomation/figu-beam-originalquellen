#!/usr/bin/env python3
"""Search PDFs directly with page numbers using PyMuPDF."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from pdf_text import extract_pdf_pages

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PDF_ROOT = ROOT / "documents"


def make_snippet(text: str, start: int, end: int, context: int) -> str:
    left = max(0, start - context)
    right = min(len(text), end + context)
    prefix = "..." if left else ""
    suffix = "..." if right < len(text) else ""
    return f"{prefix}{text[left:start]}[{text[start:end]}]{text[end:right]}{suffix}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search PDF text with page-aware results.")
    parser.add_argument("query", help="Text to find; use --regex for a regular expression")
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT_PDF_ROOT, help="PDF file or directory")
    parser.add_argument("--regex", action="store_true", help="Interpret query as a regular expression")
    parser.add_argument("--case-sensitive", action="store_true", help="Make the search case-sensitive")
    parser.add_argument("--context", type=int, default=180, help="Characters around each match")
    parser.add_argument("--limit", type=int, default=50, help="Maximum number of results")
    parser.add_argument("--ocr", action="store_true", help="OCR pages with little extractable text")
    parser.add_argument("--ocr-language", default="deu+eng", help="Tesseract language code")
    parser.add_argument("--json", action="store_true", help="Emit JSON lines")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    paths = [args.path] if args.path.is_file() else sorted(args.path.rglob("*.pdf"))
    if not paths:
        print(f"No PDF files found: {args.path}", file=sys.stderr)
        return 1

    flags = 0 if args.case_sensitive else re.IGNORECASE
    try:
        matcher = re.compile(args.query, flags) if args.regex else None
    except re.error as error:
        print(f"Invalid regular expression: {error}", file=sys.stderr)
        return 2

    result_count = 0
    for pdf_path in paths:
        try:
            pages = extract_pdf_pages(pdf_path, use_ocr=args.ocr, ocr_language=args.ocr_language)
            for page in pages:
                match = matcher.search(page.text) if matcher else re.search(re.escape(args.query), page.text, flags)
                if not match:
                    continue
                result = {
                    "pdf": pdf_path.relative_to(ROOT).as_posix() if pdf_path.is_relative_to(ROOT) else str(pdf_path),
                    "page": page.page_number,
                    "ocr_used": page.ocr_used,
                    "snippet": make_snippet(page.text, match.start(), match.end(), args.context),
                }
                if args.json:
                    print(json.dumps(result, ensure_ascii=False))
                else:
                    ocr_marker = " [OCR]" if page.ocr_used else ""
                    print(f"{result['pdf']}:{page.page_number}{ocr_marker}: {result['snippet']}")
                result_count += 1
                if result_count >= args.limit:
                    return 0
        except (OSError, RuntimeError) as error:
            print(f"Could not read {pdf_path}: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
