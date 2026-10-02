# Local PDF Corpus Access

For research across PDFs, read and search the local Markdown cache under
`.agent-readable/` instead of trying to extract PDF binaries or query SQLite.
Each file mirrors a source PDF path and contains source metadata plus text
grouped under `PDF page N` headings.

The main workspace session can generate or refresh the cache from the local
SQLite page index with:

```powershell
python scripts/search_text_index.py --export-markdown
```

If the cache is missing, ask the main workspace session to build the index and
export it before continuing; some subagents cannot run terminal commands. Cite
the original PDF path and page, and describe claims as source statements rather
than independently verified facts. The generated cache is Git-ignored and must
not be committed or published.
