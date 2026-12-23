# Source integrity audit

Snapshot: `4.0.0a5.post12` source archive supplied for repository bootstrap.

The imported `SOURCE_SHA256SUMS.txt` contains 191 entries. A fresh SHA-256
verification against the extracted source produced:

- 182 matching entries
- 9 mismatching entries
- 0 missing entries

The mismatching paths are:

- `CHANGELOG.md`
- `README.md`
- `VALIDATION_REPORT.md`
- `disarray/__init__.py`
- `disarray/mir_cbackend.py`
- `docs/PIPELINE_V4.md`
- `docs/ROADMAP_V4.md`
- `pyproject.toml`
- `tests/test_mir_cbackend_managed_strings.py`

The original manifest is preserved as received. No replacement hashes are
silently substituted. These files must be reviewed and a fresh manifest should
be generated after the imported source provenance is reconciled.