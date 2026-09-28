# Streamlit Community Cloud

The public Streamlit app browses every catalog entry and opens its PDF from the
original source URL. It also provides separate links to the PDF and its source page.
It does not serve the archive's local PDF copies or extracted full text; the existing
full-text app remains a local workflow.

## Build the Deployment Bundle

From the repository root, run:

```powershell
python scripts/build_community_bundle.py
```

The default output is `dist/community-cloud/`. It contains only:

- `app.py`
- `app_theme.py` (the same stylesheet used by the local app)
- `requirements.txt` with the Streamlit PDF viewer extra
- `catalog/documents.json` with allowlisted descriptive metadata, rights status,
  and original-source URLs

The builder excludes local paths, checksums, notes, PDFs, extracted text, and the
SQLite search index. It refuses to build into an output directory containing other
files, so start with an empty directory or rebuild the existing generated bundle.

## Preview Locally

Install the bundle's dependencies and start its Streamlit entry point:

```powershell
python -m pip install -r dist/community-cloud/requirements.txt
streamlit run dist/community-cloud/app.py
```

## Deploy

Streamlit Community Cloud's first deployment is configured in its web UI; the
repository does not provide a CLI deployment path for that first step.

1. Create a separate, clean GitHub repository for the generated bundle. Do not
   connect Community Cloud to this archive repository, which contains the local PDFs.
2. Copy the contents of `dist/community-cloud/` to the clean repository root and
   push them to GitHub.
3. In Streamlit Community Cloud, create an app from that repository and select
   `app.py` as the entry point.
4. Rebuild the bundle after catalog or app changes, update the clean repository, and
   let its push trigger the app update.

The in-app PDF viewer loads each `original_url`; the two link buttons open the
original PDF and, when available, its source page. The public app searches metadata
only. Rights-status values are displayed as recorded in `catalog/documents.csv`;
the app does not change those records or make a claim that an original work is
licensed for republication.