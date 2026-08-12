#!/usr/bin/env python3
"""Synchronize every source URL in the catalog that exposes direct PDFs."""

from __future__ import annotations

import argparse
import csv
import logging
from pathlib import Path

import requests

from sync_figu_links import download_pdf, extract_pdf_links, filename_from_url, write_manifest

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCES_PATH = ROOT / "catalog" / "sources.csv"
DEFAULT_OUTPUT_ROOT = ROOT / "documents"
DEFAULT_TIMEOUT = 60.0
LOGGER = logging.getLogger("sync_all_sources")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download direct PDFs from all catalog source pages.")
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES_PATH, help="CSV file with source URLs")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_ROOT, help="Root directory for source folders")
    parser.add_argument("--dry-run", action="store_true", help="List direct PDF counts without downloading")
    parser.add_argument("--force", action="store_true", help="Replace existing files")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds")
    return parser


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args()
    source_rows = list(csv.DictReader(args.sources.resolve().open(newline="", encoding="utf-8-sig")))
    output_root = args.output.resolve()
    failures = 0
    page_count = 0
    pdf_count = 0

    with requests.Session() as session:
        session.headers.update({"User-Agent": "figu-beam-originalquellen/1.0"})
        for row in source_rows:
            source_id = row.get("id", "").strip()
            page_url = row.get("original_url", "").strip()
            if not source_id or Path(source_id).name != source_id:
                LOGGER.error("Invalid source id: %s", source_id)
                failures += 1
                continue
            if not page_url:
                LOGGER.error("Missing URL for source %s", source_id)
                failures += 1
                continue

            try:
                response = session.get(page_url, timeout=args.timeout)
                response.raise_for_status()
                response.encoding = response.encoding or response.apparent_encoding or "utf-8"
                links = extract_pdf_links(response.text, page_url)
            except requests.RequestException as error:
                LOGGER.error("Could not read %s: %s", page_url, error)
                failures += 1
                continue

            page_count += 1
            pdf_count += len(links)
            LOGGER.info("%s: found %d direct PDF links", source_id, len(links))
            if args.dry_run or not links:
                continue

            output_dir = output_root / source_id
            output_dir.mkdir(parents=True, exist_ok=True)
            entries = []
            page_failures = 0
            for url in links:
                try:
                    entries.append(download_pdf(session, url, output_dir / filename_from_url(url), args.timeout, args.force))
                except (OSError, requests.RequestException, ValueError) as error:
                    page_failures += 1
                    LOGGER.error("%s: failed %s (%s)", source_id, url, error)
                    entries.append({"url": url, "status": "failed", "error": str(error)})
            write_manifest(output_dir, page_url, entries)
            failures += page_failures

    LOGGER.info("Scanned %d source pages and found %d direct PDF links", page_count, pdf_count)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
