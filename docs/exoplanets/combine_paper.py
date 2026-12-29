"""Combine four graphical pages with the continuously numbered manuscript."""

from __future__ import annotations

import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject

TITLES = (
    "Cover and graphical abstract",
    "What entered the review",
    "Four ways to read a planet",
    "When papers share photons",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("front", type=Path)
    parser.add_argument("body", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    front, body = (PdfReader(path, strict=True) for path in (args.front, args.body))
    if len(front.pages) != len(TITLES) or not body.pages:
        raise ValueError("The paper requires exactly four graphical pages and a manuscript")
    writer = PdfWriter()
    writer.append(front, import_outline=False)
    for i, title in enumerate(TITLES):
        writer.add_outline_item(title, i)
    writer.append(body, outline_item="Manuscript and bibliography", import_outline=True)
    writer.add_metadata({
        "/Title": "What exoplanet spectra can establish",
        "/Subject": "Observational evidence across atmospheric regimes and instruments",
        "/Lang": "en-US",
    })
    writer.root_object[NameObject("/Lang")] = TextStringObject("en-US")
    with args.out.open("wb") as target:
        writer.write(target)
    merged = PdfReader(args.out, strict=True)
    if len(merged.pages) != len(front.pages) + len(body.pages):
        raise ValueError("Page coverage changed during the merge")
    if "What exoplanet" not in merged.pages[0].extract_text():
        raise ValueError("The graphical cover must be the first page")


if __name__ == "__main__":
    main()
