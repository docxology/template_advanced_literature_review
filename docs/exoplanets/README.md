# Rebuild the atmospheric evidence paper

The [review guide](../guides/exoplanet-claims.md) explains the evidence units.
This directory supplies a separate frozen manuscript, its references, original
figures and renderers. The tracked publication under `output/exoplanets`
includes the matching review data and readers. The default pipeline does not
regenerate this companion or depend on it.

Keep these sources outside the demonstration manuscript directory. Its
recursive figure registry covers the example pipeline. The companion test
checks the paper’s cross-references, print and web assets, and rendered
alternative text for every figure and introductory page.

## Offline render

Work from a clean repository root in a disposable build directory. Install
Python 3 with Matplotlib, ReportLab and pypdf, plus DejaVu fonts, fontconfig,
Pandoc, pandoc-crossref, XeLaTeX and Poppler. A Python environment containing
the rendering libraries can be selected with FRONT_MATTER_PYTHON.

```sh
set -eu
RUN=$(mktemp -d)
cp -R output/exoplanets/. "$RUN/"
cp -R docs/exoplanets "$RUN/source"
cd "$RUN"
python3 -B source/claim_figures.py
python3 -B source/claims.py
bash source/render.sh "$RUN/rendered" "$RUN/build"
pdfinfo rendered/paper.pdf
```

The build uses the supplied print vectors and SVGs. The two new plots are
generated directly from the per-window and per-visit CSVs. The original
six plots can be regenerated with `figures.py` and `comparison.py` using
the supplied tables and edition. The four introductory pages are drawn
by `graphical_frontmatter.py`. The PDF combiner shifts the internal
destinations after inserting those pages. Rendering can vary by toolchain.
Do not use byte equality of PDF metadata as a scientific validation.

## Evidence changes

Use the generated claim table as a view. The curated input rows live under
`audit/claims` in four pipe-delimited files grouped by extraction assignment.
Each line has record, locator, target, instrument, category, statement,
qualification, observation description and source URL, in that order.
`connections.psv` holds relationship, space-separated source numbers, target
and rationale. `claims.py` builds the joined view, the navigation and counts.
The 00 summaries come from the supplied full-text register. An edition
update also requires checking the manuscript, reference exports, figure
tables and documentation against the new totals. Never hand-edit the
generated publication. Preserve the previous edition when decisions change.

The command above replays the publication from frozen inputs. Network
discovery, the underlying third-party texts, intermediate screening history
and operational retrieval logs are outside this public rendering package.
Check the reference and the exact full-text location before changing a
scientific conclusion. Use the project test suite on the final export.
