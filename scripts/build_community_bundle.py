#!/usr/bin/env python3
"""Build a minimal Streamlit Community Cloud bundle without local documents."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "catalog" / "documents.csv"
DEFAULT_OUTPUT = ROOT / "dist" / "community-cloud"
APP_SOURCE = ROOT / "public_app.py"
REQUIREMENTS = "streamlit[pdf]>=1.61.1\n"
PUBLIC_FIELDS = (
    "filename",
    "title",
    "author",
    "language",
    "category",
    "original_url",
    "source_page",
    "source_host",
    "rights_status",
)
EXPECTED_FILES = {"app.py", "app_theme.py", "requirements.txt", "catalog/documents.json"}


def is_https_url(value: str) -> bool:
    parsed = urlsplit(value)
    return (
        parsed.scheme.lower() == "https"
        and parsed.hostname is not None
        and parsed.username is None
        and parsed.password is None
    )


def read_catalog(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file_handle:
        return list(csv.DictReader(file_handle))


def make_public_documents(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    documents = []
    for row_number, row in enumerate(rows, start=2):
        document = {field: (row.get(field) or "").strip() for field in PUBLIC_FIELDS}
        if not document["filename"]:
            raise ValueError(f"Catalog row {row_number} is missing a filename.")
        if not is_https_url(document["original_url"]):
            raise ValueError(
                f"{document['filename']}: original_url must be a valid HTTPS URL."
            )
        if document["source_page"] and not is_https_url(document["source_page"]):
            raise ValueError(
                f"{document['filename']}: source_page must be a valid HTTPS URL."
            )
        documents.append(document)
    return documents


def validate_output_directory(output_dir: Path) -> None:
    if not output_dir.exists():
        return
    if not output_dir.is_dir():
        raise ValueError(f"Bundle output is not a directory: {output_dir}")

    files = {
        path.relative_to(output_dir).as_posix()
        for path in output_dir.rglob("*")
        if path.is_file()
    }
    unexpected = files - EXPECTED_FILES
    if unexpected:
        names = ", ".join(sorted(unexpected))
        raise ValueError(f"Bundle output contains unexpected files: {names}")


def build_bundle(catalog_path: Path, output_dir: Path) -> int:
    if not APP_SOURCE.is_file():
        raise FileNotFoundError(APP_SOURCE)
    output_dir = output_dir.resolve()
    validate_output_directory(output_dir)
    documents = make_public_documents(read_catalog(catalog_path))

    (output_dir / "catalog").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(APP_SOURCE, output_dir / "app.py")
    shutil.copyfile(ROOT / "app_theme.py", output_dir / "app_theme.py")
    (output_dir / "requirements.txt").write_text(REQUIREMENTS, encoding="utf-8")
    catalog_output = output_dir / "catalog" / "documents.json"
    catalog_output.write_text(
        json.dumps(documents, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return len(documents)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build an isolated Community Cloud app bundle containing metadata and source links only."
    )
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        document_count = build_bundle(args.catalog.resolve(), args.output.resolve())
    except (OSError, ValueError) as error:
        print(f"Community Cloud bundle build failed: {error}", file=sys.stderr)
        return 1

    print(f"Wrote Community Cloud bundle with {document_count} documents: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())