#!/usr/bin/env python3
"""Validate the public source and document catalog."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG_DIR = ROOT / "catalog"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file_handle:
        return list(csv.DictReader(file_handle))


def validate_urls(rows: list[dict[str, str]], column: str) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for index, row in enumerate(rows, start=2):
        url = row.get(column, "").strip()
        if not url:
            errors.append(f"{column}: missing URL at row {index}")
            continue
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            errors.append(f"{column}: invalid URL at row {index}: {url}")
        if url in seen:
            errors.append(f"{column}: duplicate URL at row {index}: {url}")
        seen.add(url)
    return errors


def validate_documents(rows: list[dict[str, str]]) -> list[str]:
    errors: list[str] = []
    allowed_statuses = {"link-only", "permission-confirmed", "redistributable", "unknown"}
    seen_paths: set[str] = set()
    for index, row in enumerate(rows, start=2):
        filename = row.get("filename", "").strip()
        status = row.get("rights_status", "").strip()
        if not filename:
            errors.append(f"documents: missing filename at row {index}")
        if status not in allowed_statuses:
            errors.append(f"documents: invalid rights_status at row {index}: {status}")
        errors.extend(validate_urls([row], "original_url"))
        local_path = row.get("local_path", "").strip()
        if local_path in seen_paths:
            errors.append(f"documents: duplicate local_path at row {index}: {local_path}")
        seen_paths.add(local_path)
        if local_path:
            path = ROOT / local_path
            if not path.is_file():
                errors.append(f"documents: missing local file at row {index}: {local_path}")
            else:
                expected_hash = row.get("sha256", "").strip()
                if expected_hash:
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    if digest != expected_hash:
                        errors.append(f"documents: SHA-256 mismatch at row {index}: {local_path}")
    return errors


def manifest_paths() -> list[Path]:
    return sorted(CATALOG_DIR.glob("*-manifest.json"))


def main() -> int:
    errors: list[str] = []
    sources = read_csv(CATALOG_DIR / "sources.csv")
    documents = read_csv(CATALOG_DIR / "documents.csv")
    errors.extend(validate_urls(sources, "original_url"))
    errors.extend(validate_documents(documents))
    manifests = []
    for manifest_path in manifest_paths():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifests.append((manifest_path, manifest))
        failed = [item for item in manifest.get("files", []) if item.get("status") == "failed"]
        if failed:
            errors.append(f"{manifest_path.name}: contains {len(failed)} failed downloads")
        if manifest.get("pdf_count") != len(manifest.get("files", [])):
            errors.append(f"{manifest_path.name}: pdf_count differs from file entries")
    manifest_count = sum(manifest.get("pdf_count", 0) for _, manifest in manifests)
    if manifest_count != len(documents):
        errors.append("documents: catalog count differs from all manifests")
    if errors:
        print("Catalog validation failed:")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"Catalog valid: {len(sources)} sources, {len(documents)} documents, {len(manifests)} manifests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
