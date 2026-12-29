"""Provide the visual introduction and source links in offline paper HTML."""

from __future__ import annotations

import argparse
import base64
import html
import json
from pathlib import Path

from graphical_frontmatter import SOURCES

HEADINGS = (
    "Cover and graphical abstract",
    "What entered the review",
    "Four ways to read a planet",
    "When papers share photons",
)
KEYS = (
    ("carbon", "phase", "joint"),
    ("archive", "archive_service"),
    ("carbon", "eclipse", "gj_phase", "companion"),
    ("eclipse", "two_bands", "phase", "miri", "joint", "noise", "more_visits"),
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stats = json.loads(args.summary.read_text())
    total=json.loads((args.summary.parent/"fulltext/summary.json").read_text())["all"]["verified"]
    captions = (
        f"A schematic atmospheric limb frames {stats['observational_works']} core works and {total} findings from 530 checked records. "
        f"Three examples trace a measurement, a model constraint and a reanalysis.",
        f"All {stats['scope']['distinct_reference_bibcodes']} archive bibcodes and their file counts underpin the archive analysis. "
        f"The separate scholarly screening ledger has {stats['all_work_ids']:,} identities.",
        "Transmission measures starlight filtered through the limb. Eclipse and phase measurements sample planetary flux. "
        "Direct spectroscopy separates the companion's light from the host by position.",
        "Matrices link TRAPPIST-1 and K2-18 b papers to shared groups of observations. The last K2-18 b row marks the four new NIRSpec visits.",
    )
    markup = ['<section id="visual-introduction" class="lead-visuals"><h2>Graphical introduction</h2>']
    for i,(heading,caption,keys) in enumerate(zip(HEADINGS,captions,KEYS,strict=True),1):
        data = base64.b64encode((args.images/f"plate-{i}.png").read_bytes()).decode("ascii")
        if i>1:
            markup.append(f'<details id="visual-page-{i}"><summary>Page {i} · {heading}</summary>')
        markup.append(
            f'<figure class="visual-plate"><img data-plate="{i}" src="data:image/png;base64,{data}" '
            f'alt="{html.escape(caption, quote=True)}" width="850" height="1100">'
            f"<figcaption>{html.escape(caption)}</figcaption></figure>"
        )
        anchors = " · ".join(f'<a href="{SOURCES[key][1]}">{html.escape(SOURCES[key][0])}</a>' for key in keys)
        markup.append(f'<p class="plate-sources">{anchors}</p>')
        if i>1:
            markup.append("</details>")
    markup.append('</section>')
    args.output.write_text("\n".join(markup)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
