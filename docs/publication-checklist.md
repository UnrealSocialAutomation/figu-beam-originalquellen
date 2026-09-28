# Publication Checklist

Use this checklist before making the repository public or publishing a release.

- [ ] Confirm that every included PDF may be redistributed, or change uncleared files to `link-only`.
- [ ] Confirm that `CONTENT-LICENSE.md` does not imply rights that have not been granted.
- [ ] For a Community Cloud release, build the isolated bundle and verify it contains no local PDFs, extracted text, paths, hashes, or FTS database.
- [ ] Confirm that no credentials, personal data, or local machine paths are present.
- [ ] Run `python scripts/build_catalog.py`.
- [ ] Run `python scripts/validate_catalog.py`.
- [ ] Run `python -m unittest discover -s tests -p "test_*.py"`.
- [ ] Check the README, repository description, topics, and independent-project notice.
- [ ] Review the first public release manually after GitHub renders CSV, Markdown, and issue forms.
- [ ] Add a takedown contact and monitor rights issues.
