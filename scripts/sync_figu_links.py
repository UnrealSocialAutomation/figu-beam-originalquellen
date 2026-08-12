#!/usr/bin/env python3
"""Synchronize direct PDF links from an official source page."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import posixpath
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit

import requests

DEFAULT_PAGE_URL = "https://www.figu.org/gratisschriften"
DEFAULT_OUTPUT_DIR = Path("documents/gratisschriften")
DEFAULT_TIMEOUT = 60.0
LOGGER = logging.getLogger("sync_figu_links")


class PdfLinkParser(HTMLParser):
    def __init__(self, page_url: str) -> None:
        super().__init__()
        self.page_url = page_url
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        href = dict(attrs).get("href")
        if not href:
            return
        absolute_url = urljoin(self.page_url, href)
        parts = urlsplit(absolute_url)
        if parts.scheme not in {"http", "https"} or not parts.path.lower().endswith(".pdf"):
            return
        normalized_url = urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, ""))
        if normalized_url not in self.links:
            self.links.append(normalized_url)


def extract_pdf_links(html: str, page_url: str) -> list[str]:
    parser = PdfLinkParser(page_url)
    parser.feed(html)
    return parser.links


def filename_from_url(url: str) -> str:
    filename = unquote(posixpath.basename(urlsplit(url).path))
    if not filename or filename in {".", ".."}:
        raise ValueError(f"Cannot determine a filename from URL: {url}")
    return filename.replace("/", "_").replace("\\", "_")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_pdf(session: requests.Session, url: str, output_path: Path, timeout: float, force: bool) -> dict[str, Any]:
    if output_path.exists() and not force:
        return {
            "url": url,
            "filename": output_path.name,
            "status": "skipped_existing",
            "bytes": output_path.stat().st_size,
            "sha256": sha256_file(output_path),
        }

    partial_path = output_path.with_name(output_path.name + ".part")
    digest = hashlib.sha256()
    byte_count = 0
    prefix = b""
    try:
        with session.get(url, stream=True, timeout=timeout) as response:
            response.raise_for_status()
            with partial_path.open("wb") as file_handle:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if not chunk:
                        continue
                    prefix += chunk[: max(0, 5 - len(prefix))]
                    file_handle.write(chunk)
                    digest.update(chunk)
                    byte_count += len(chunk)
        if prefix != b"%PDF-":
            raise ValueError(f"Downloaded content is not a PDF: {url}")
        partial_path.replace(output_path)
    except Exception:
        partial_path.unlink(missing_ok=True)
        raise

    return {
        "url": url,
        "filename": output_path.name,
        "status": "downloaded",
        "bytes": byte_count,
        "sha256": digest.hexdigest(),
    }


def write_manifest(output_dir: Path, page_url: str, entries: list[dict[str, Any]]) -> Path:
    repository_root = Path(__file__).resolve().parents[1]
    manifest_path = repository_root / "catalog" / f"{output_dir.name}-manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        local_directory = output_dir.relative_to(repository_root).as_posix()
    except ValueError:
        local_directory = str(output_dir)
    payload = {
        "page_url": page_url,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "local_directory": local_directory,
        "pdf_count": len(entries),
        "files": entries,
    }
    manifest_path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    return manifest_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download direct PDF links from an official source page.")
    parser.add_argument("--page", default=DEFAULT_PAGE_URL, help="HTML page to scan")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_DIR, help="Directory for PDF files")
    parser.add_argument("--dry-run", action="store_true", help="List links without downloading")
    parser.add_argument("--force", action="store_true", help="Replace existing files")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds")
    return parser


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args()
    output_dir = args.output.resolve()
    with requests.Session() as session:
        session.headers.update({"User-Agent": "figu-beam-originalquellen/1.0"})
        try:
            response = session.get(args.page, timeout=args.timeout)
            response.raise_for_status()
            response.encoding = response.encoding or response.apparent_encoding or "utf-8"
            links = extract_pdf_links(response.text, args.page)
        except requests.RequestException as error:
            LOGGER.error("Could not read %s: %s", args.page, error)
            return 1

        LOGGER.info("Found %d direct PDF links", len(links))
        if args.dry_run:
            print("\n".join(links))
            return 0

        output_dir.mkdir(parents=True, exist_ok=True)
        entries: list[dict[str, Any]] = []
        failures = 0
        for index, url in enumerate(links, start=1):
            try:
                entry = download_pdf(session, url, output_dir / filename_from_url(url), args.timeout, args.force)
                entries.append(entry)
                LOGGER.info("[%d/%d] %s: %s", index, len(links), entry["status"], entry["filename"])
            except (OSError, requests.RequestException, ValueError) as error:
                failures += 1
                LOGGER.error("[%d/%d] failed: %s (%s)", index, len(links), url, error)
                entries.append({"url": url, "status": "failed", "error": str(error)})

    manifest_path = write_manifest(output_dir, args.page, entries)
    LOGGER.info("Manifest written to %s", manifest_path)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
