# Search Workflows

The repository provides several interchangeable search workflows. Choose the
smallest tool that fits the task; all workflows search the same files under
`documents/` and preserve the original PDF as the source of truth.

## Choose A Workflow

| Use case | Tool | Page numbers | Setup | Best for |
| --- | --- | ---: | --- | --- |
| Fast ad-hoc search | `rga` | Adapter-dependent | Install `rga` separately | Quick topic discovery |
| One-off, reliable PDF search | `search_pdfs.py` | Yes | `requirements-search.txt` | Exact page-aware review |
| Repeated searches | SQLite FTS5 | Yes | Build a local index | Many keyword and phrase searches |
| Scanned/image PDFs | PyMuPDF + OCR | Yes | Tesseract plus search requirements | Pages without an embedded text layer |

## Option 1: rga

`rga` (ripgrep-all) is the fastest interactive option when it is installed and
available on `PATH`:

```powershell
rga -i -n "frieden" documents/
python scripts/search_with_rga.py "bewusstsein" documents/
```

The wrapper limits the search to PDFs and adds context lines. Install `rga`
separately using the instructions for your operating system at the official
[ripgrep-all project](https://github.com/phiresky/ripgrep-all). It is not a
Python dependency and is therefore not installed by `requirements.txt`.

Use this option to discover promising documents quickly. Verify the final quote
with a page-aware workflow because PDF adapter page reporting can vary.

## Option 2: Page-aware PyMuPDF search

Install the optional search dependencies once:

```powershell
python -m pip install -r requirements-search.txt
```

Search all PDFs and receive a source path and page number:

```powershell
python scripts/search_pdfs.py "Frieden" documents/
python scripts/search_pdfs.py "Mensch.*Verantwortung" documents/ --regex
python scripts/search_pdfs.py "Bewusstsein" documents/ --json --limit 100
```

This is the best default for manually reviewing quote candidates. It normalizes
line breaks and joins words split by a PDF line-break hyphen. Use `--case-sensitive`
for exact case matching.

## Option 3: SQLite FTS5 index

Build a local page-level index once:

```powershell
python scripts/build_search_index.py
```

Then run fast repeated searches:

```powershell
python scripts/search_text_index.py frieden
python scripts/search_text_index.py '"Liebe und Wahrheit"'
python scripts/search_text_index.py umwelt --literal --json
```

The index stores the local path, page number, OCR marker, original URL, SHA-256,
and rights status with every result. The generated
`catalog/search-index.sqlite3` is intentionally ignored by Git and can be
rebuilt at any time. Use `--limit` while testing or `--ocr` when indexing scans.

## Agent-readable local text cache

Some workspace agents can search ordinary text files but cannot execute the PDF
search scripts or query SQLite. Export the built index to one Markdown file per
PDF before delegating corpus research:

```powershell
python scripts/search_text_index.py --export-markdown
```

The exporter writes page headings, extracted page text, and source metadata to
`.agent-readable/`, mirroring paths from `documents/`. This directory is ignored
by Git because it contains local text extracted from source documents. Rebuild
the cache after rebuilding the SQLite index. Do not commit or publish the
generated text files. Agents should search `**/.agent-readable/**/*.md` with
ignored files included, then cite the original PDF path and page heading.

## Option 4: OCR for Scanned PDFs

OCR is optional and only needed when a PDF has no usable text layer. Install
Tesseract separately and make sure its executable is available on `PATH`. Then:

```powershell
python scripts/search_pdfs.py "Frieden" documents/ --ocr
python scripts/build_search_index.py --ocr
```

The default OCR language is `deu+eng`; change it with `--ocr-language`. OCR can
be significantly slower and may introduce recognition errors. Every result marks
whether OCR was used, so OCR-derived text should always be checked against the
original page image.

## Quote Review Workflow

1. Use `rga` for broad discovery or jump directly to `search_pdfs.py`.
2. Check the exact page in the original PDF.
3. Record the quoted text together with PDF path, page, original URL, SHA-256,
   and `rights_status` from `catalog/documents.csv`.
4. Deduplicate similar candidates before publication.
5. Keep the PDF and its provenance record unchanged; a search result is not a
   license to redistribute or publish the quote.
