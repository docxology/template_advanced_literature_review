# Verification — template_advanced_literature_review

Run these checks from a clean checkout:

```bash
python -m pytest -q
```

| Surface | Verified by |
| --- | --- |
| Tests | `python -m pytest -q` |
| Manuscript sources | files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Documentation | `docs/` pages and local links resolve |
| Versioning | version `0.2.0` is consistent across metadata files |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.

## Observational companion

Run `python -m pytest tests/test_exoplanet_edition.py -q --no-cov` for
the publication-specific consistency checks. Run the full suite with coverage
for acceptance. The [review guide](guides/exoplanet-claims.md) explains what
these checks can verify and where scientific judgment is required.
