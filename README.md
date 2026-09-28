# FIGU/BEAM Originalquellen

A public, independent index and archive of German-language FIGU and BEAM source material.

**Deutsch:** Dieses Repository sammelt auffindbare Originalquellen von FIGU und dem BEAM-Portal: Weblinks, RSS-Feeds, Metadaten, Prüfsummen und die aktuell archivierte Sammlung direkt verlinkter PDFs. Es ist kein offizielles FIGU- oder BEAM-Projekt.

![Screenshot der lokalen FIGU/BEAM-Suche](docs/streamlit-search-ui.png)

Die lokale Streamlit-Oberfläche durchsucht den SQLite-FTS5-Index seitenweise und bietet Ordnerfilter, Trefferbegrenzung sowie direkten Zugriff auf lokale PDFs und Originalquellen.

## Contents

- `catalog/sources.csv` - curated source pages and feeds
- `catalog/documents.csv` - generated inventory of the included PDFs
- `catalog/*-manifest.json` - download metadata and SHA-256 hashes for each source collection
- `documents/` - PDFs downloaded from official FIGU source pages, grouped by source
- `scripts/` - source synchronization and catalog validation tools
- `CONTRIBUTING.md` - how to add links, documents, corrections, and metadata

## Start Here

- [Source catalog](catalog/sources.csv)
- [Document catalog](catalog/documents.csv)
- [Contribution guide](CONTRIBUTING.md)
- [Content and rights notice](CONTENT-LICENSE.md)
- [FIGU/BEAM source notes](docs/source-notes.md)
- [Search workflows](docs/search-workflows.md)

## Scope

The archive focuses on German-language material published at official FIGU domains and the BEAM portal, especially:

- BEAM Portal articles, quotations, and RSS feeds
- FIGU topic pages and publication indexes
- Gratisschriften, Kontaktberichte, Leserfragen, Bulletins, and reading samples
- Provenance information such as source page, original URL, retrieval date, and file hash

## Process Per File

The batch runner repeats the per-file path below for every direct PDF URL found on
the source pages. A failed transfer is removed from its temporary `.part` file and
is recorded as a failed manifest entry instead of being presented as a valid PDF.

```mermaid
flowchart TD
	sources["catalog/sources.csv"] --> batch["scripts/sync_all_sources.py"]
	batch --> page["Request source page"]
	page --> parser["Extract direct .pdf links"]
	parser --> each{"For each PDF URL"}

	subgraph perFile["Per-file processing"]
		each --> existing{"PDF already exists?"}
		existing -->|Yes| skip["Hash existing PDF\nstatus: skipped_existing"]
		existing -->|No| part["Stream response to\nfilename.pdf.part"]
		part --> signature{"Starts with %PDF-?"}
		signature -->|No| cleanup["Delete .part\nrecord failure"]
		signature -->|Yes| hash["Calculate SHA-256"]
		hash --> rename["Atomically rename\nto filename.pdf"]
		skip --> entry["Create manifest entry"]
		rename --> entry
		cleanup --> entry
	end

	entry --> manifest["catalog/<source>-manifest.json"]
	manifest --> build["scripts/build_catalog.py"]
	build --> csv["catalog/documents.csv"]
	csv --> validate["scripts/validate_catalog.py"]
	validate --> result["Check URLs, rights status, files, hashes, and counts"]
```

## Important rights notice

Files are preserved for source discovery and research. Downloadability from a website does **not** by itself grant permission to redistribute a file in another repository. The repository therefore records the original URL and rights status for every document. Do not assume that the MIT license for the helper scripts applies to the PDFs or to third-party text.

Before enabling public distribution, verify the rights for the specific PDF collection with the rights holder. See [CONTENT-LICENSE.md](CONTENT-LICENSE.md) and [NOTICE.md](NOTICE.md).

## Search Options

Choose the search variant that fits your workflow:

- **Fast discovery:** `rga -i -n "frieden" documents/`
- **Page-aware search:** `python scripts/search_pdfs.py "frieden" documents/`
- **Repeated searches:** `python scripts/build_search_index.py` followed by `python scripts/search_text_index.py frieden`
- **Scanned PDFs:** add `--ocr` to the page-aware search or index build after installing Tesseract
- **Small local UI:** install `requirements-search.txt`, build the index, then run `streamlit run app.py`

See [Search workflows](docs/search-workflows.md) for setup, trade-offs, JSON
output, OCR, and quote-review guidance.

## Streamlit Community Cloud

Build the isolated public catalog bundle with `python scripts/build_community_bundle.py`.
It contains the Streamlit app, a metadata-only catalog, and its dependencies; PDF
viewing and outbound links use the original source URLs. Local PDFs, extracted text,
and the FTS database are not included. Deploy the bundle from a separate clean GitHub
repository using Streamlit Community Cloud. See [the deployment guide](docs/community-cloud.md).

## Updating the catalog

From the repository root:

```powershell
python scripts/sync_all_sources.py
python scripts/build_catalog.py
python scripts/validate_catalog.py
```

The batch command scans every URL in `catalog/sources.csv`, downloads direct PDF links into a source-specific directory, preserves `.part` safety files during transfer, and writes one manifest per collection. Pages without direct PDF links are recorded in the log and skipped. Existing files are skipped unless `--force` is supplied. For one page only, use `scripts/sync_figu_links.py`.

## Search terms

`FIGU`, `BEAM`, `Billy Eduard Albert Meier`, `Billy Meier`, `German sources`, `deutsche Texte`, `Originalquellen`, `PDF archive`, `source archive`.

O
