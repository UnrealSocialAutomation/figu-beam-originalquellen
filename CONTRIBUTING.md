# Contributing

Thank you for helping maintain a useful and traceable source archive.

## What belongs here

Good contributions include:

- official FIGU or BEAM source URLs
- corrections to titles, dates, authors, categories, or broken links
- new official RSS feeds or publication indexes
- documents whose redistribution status has been checked and recorded
- scripts and tests that improve catalog validation or link checking

## Before opening a pull request

1. Search the catalog for an existing URL or document.
2. Prefer the original FIGU or BEAM URL over a secondary mirror.
3. Record the source page, title, author, language, retrieval date, and rights status.
4. Do not rename or modify an original PDF unless the change is documented.
5. Do not add credentials, personal data, scraped user comments, or unrelated files.
6. Run `python scripts/validate_catalog.py`.
7. For code changes, run `python -m unittest discover -s tests -p "test_*.py"`.

## Rights and documents

A visible download link is not proof that redistribution is allowed. New PDFs must include one of these statuses in the catalog:

- `link-only` - link is recorded; file is not redistributed
- `permission-confirmed` - explicit permission is documented in the PR or a linked record
- `redistributable` - the source states a license that permits redistribution
- `unknown` - rights have not been established; do not add the file to a public release

If the rights status is `unknown`, add the original URL to `catalog/sources.csv` or the document record without committing the file.

## Pull request checklist

- [ ] The change has a clear source URL.
- [ ] No duplicate URL or filename is introduced.
- [ ] Author and title are not guessed when the source is unclear.
- [ ] Rights status and license URL are recorded.
- [ ] Hashes and retrieval dates are updated for changed files.
- [ ] Validation and tests pass.
- [ ] The pull request explains any uncertainty.

## Reporting a problem

Use the issue templates for a new source, a broken link, a duplicate, or a rights concern. For a rights complaint, include the exact repository path and source URL so it can be reviewed quickly.
