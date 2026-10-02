#!/usr/bin/env python3
"""Build a searchable CSV document catalog from a download manifest."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "catalog" / "documents.csv"


def manifest_paths() -> list[Path]:
    return sorted((ROOT / "catalog").glob("*-manifest.json"))


def main() -> int:
    rows = []
    for manifest_path in manifest_paths():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        source_page = manifest["page_url"]
        fallback_directory = f"documents/{manifest_path.stem.removesuffix('-manifest')}"
        local_directory = manifest.get("local_directory", fallback_directory)
        for item in manifest["files"]:
            filename = item["filename"]
            rows.append(
                {
                    "filename": filename,
                    "title": item.get("title") or Path(filename).stem.replace("_", " "),
                    "author": "",
                    "language": "de",
                    "category": manifest_path.stem.removesuffix("-manifest"),
                    "original_url": item["url"],
                    "source_page": source_page,
                    "source_host": urlsplit(item["url"]).netloc,
                    "rights_status": item.get("rights_status", "unknown"),
                    "license_url": item.get("license_url", ""),
                    "local_path": f"{local_directory}/{filename}",
                    "bytes": item.get("bytes", ""),
                    "sha256": item.get("sha256", ""),
                    "retrieved_at": manifest.get("fetched_at", ""),
                    "notes": item.get(
                        "notes",
                        "Verify title page, author, publisher, and redistribution rights.",
                    ),
                }
            )

    fieldnames = list(rows[0]) if rows else []
    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file_handle:
        writer = csv.DictWriter(file_handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} documents to {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
