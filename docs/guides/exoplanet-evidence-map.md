# Exoplanet atmosphere evidence map

This opt-in lane connects a bounded search to a reviewed, source-linked
observational reader. The default project pipeline continues to replay its
committed synthetic fixture. The two workflows use separate inputs and outputs.

The [published companion review](exoplanet-claims.md) adds a separate
claim register to the source and study readers. Use its coverage and
observation tables to distinguish overlapping analyses.

## Discover and replay

Prepare the [standalone environment](../../STANDALONE.md#standalone-environment)
and read the [frozen search protocol](../../data/exoplanet_discovery.md).
From the project root, use fresh output directories outside the checkout.
Live mode contacts the free provider APIs declared in the profile. The
optional probe file is a CSV with `id` and `doi` columns.

```bash
PY=.venv/bin/python
: "${RUN:?Set RUN to a fresh absolute path outside the checkout}"
mkdir "$RUN"
"$PY" -B scripts/_run_exoplanet_discovery.py live \
  --profile data/exoplanet_discovery.json --output-dir "$RUN/discovery"
"$PY" -B scripts/_run_exoplanet_discovery.py replay \
  --frozen "$RUN/discovery" --output-dir "$RUN/replay"
```

Inspect the planned queries against the receipt table. Caps, unavailable
credentials, absent pages, and provider failures limit the discovery results.
Keep targeted DOI checks, citation chaining, and later searches identifiable
as supplements. Review relevance and evidence depth separately from retrieval.

## Build a reader

Use one new run directory for each edition. Retain a screening ledger and cite
the exact observation, instrument, source version, and passage for each claim.
A work may reuse another work's dataset. Record the same dataset identity
where those observations overlap.

The edition JSON contains a mode of `reviewed-live-evidence`, an ISO
`search_date`, a `title`, a `coverage_note`, a list of `scope` paragraphs,
a `rights` note, and `methods` links with `label` and `url`. Provide
`overview` entries with `label`, `summary`, and a linked `claim_id`. Give
`populations` four named arrays of stable identifiers in order of
increasing eligibility. Their keys are `Retrieved works`, `Screened works`,
`Included works`, and `Cited works`. Bind screening and retrieval assets
in `inputs` using their adjacent filenames and SHA-256 digests.
The column lists in [the reader module](../../src/multi_phase/evidence_reader.py)
define the fields for `studies` and `claims`. Use CSL author objects
(`family` and `given`, or `literal` for a group). Each included study should
carry one current citable version. Claims may share a version and must include
a source locator, source depth, and reviewer. If you read an arXiv version
for a study cited by DOI, register the arXiv ID in the study's `aliases` and
set the claim's `source_version_id` and link to the exact version read.

```bash
"$PY" -B scripts/_render_evidence_reader.py \
  --edition "$RUN/audit/edition.json" --output-dir "$RUN/reader"
```

Open `index.html` offline. Use the four filters to find studies by planet,
instrument, species, and result. Print the complete view to PDF from a fresh
tab using a Chromium browser. Enable background graphics for table headings
and turn off browser-generated headers and footers. The reader's CSVs and
bibliography exports preserve study keys. The figure's SVG, 300 dpi PNG and
source CSV report the four distinct work populations in the edition. Keep
credentials, restricted raw data, and full text out of the reader.

## Validate

Replay the frozen discovery with outbound networking disabled. Compare the
candidate set, memberships and normalized files. Rebuild the reader from the
same edition and compare its manifest. Review all HTML links and PDF pages
and confirm that the case-study uncertainties are readable. Run the project
suite with the existing coverage gate.

```bash
"$PY" -I -m pytest tests/ --cov=src --cov-fail-under=90
```
