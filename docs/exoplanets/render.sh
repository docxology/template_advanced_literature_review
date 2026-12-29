#!/usr/bin/env bash
# Build the illustrated paper and semantic HTML in a prepared local environment.
set -euo pipefail
cd -- "$(dirname -- "$0")"
output=${1:?Set the absolute rendered output directory}
build=${2:?Set a dedicated absolute scratch build directory}
py=${FRONT_MATTER_PYTHON:-python3}
mkdir -p "$output" "$build"
"$py" -IB graphical_frontmatter.py --output "$output/graphical-introduction.pdf"
pdftoppm -png -r 140 "$output/graphical-introduction.pdf" "$build/plate"
pdftoppm -png -r 240 -f 1 -l 1 -singlefile "$output/graphical-introduction.pdf" "$output/graphical-abstract"
"$py" -B frontmatter_html.py "$build" ../audit/paper-summary.json "$build/frontmatter.html"
"$py" -IB register.py "$build"
common=(paper.md --from=markdown+tex_math_single_backslash
  --filter=pandoc-crossref --citeproc --bibliography=references.csl.json
  --lua-filter=vector-for-print.lua --toc --number-sections)
pandoc "${common[@]}" --toc-depth=2 --standalone --embed-resources --math-method=mathml \
  --include-after-body="$build/register.html" --css=paper.css --include-before-body=paper-nav.html --include-before-body="$build/frontmatter.html" \
  -o "$output/index.html"
pandoc "${common[@]}" --toc-depth=1 --pdf-engine=xelatex --include-after-body="$build/register.tex" --include-in-header=paper-heading.tex \
  --include-in-header=paper-pagination.tex \
  -V mainfont='DejaVu Serif' -V sansfont='DejaVu Sans' -V monofont='DejaVu Sans Mono' \
  -V linkcolor=MidnightBlue -V urlcolor=MidnightBlue -V citecolor=MidnightBlue \
  -o "$build/manuscript.pdf"
"$py" -IB combine_paper.py "$output/graphical-introduction.pdf" "$build/manuscript.pdf" "$output/paper.pdf"
