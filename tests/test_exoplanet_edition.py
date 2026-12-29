"""Cross-format integrity for the separate, observation-based edition."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "output" / "exoplanets"
READER = ROOT / "reader"
PAPER = ROOT / "rendered"


def rows(name):
    with (READER / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def validate_links(entries, groups, sources, references):
    assert len({x["claim_id"] for x in entries}) == len(entries)
    assert len({g["group"] for g in groups}) == len(groups)
    membership = {k: set() for k in sources}
    for group in groups:
        members = group["records"].split()
        assert len(members) == len(set(members)) >= 2
        assert set(members) <= sources
        for key in members:
            membership[key].add(group["group"])
    for entry in entries:
        key = entry["record"]
        assert key in sources
        assert entry["citation"] in references
        if entry["citation"] != key:
            assert (key, entry["citation"]) == ("S1092", "S0019")
            assert entry["url"].endswith("1110.5750")
        assert entry["claim_id"].startswith(key + "-")
        assert all(entry[f].strip() for f in ("claim", "qualification", "locator"))
        assert entry["url"].startswith("https://")
        assert set(entry["source_groups"].split()) == membership[key]


def test_reviewed_edition():
    entries = rows("claims.csv")
    groups = rows("connections.csv")
    records = rows("fulltext.csv")
    sources = {r["id"] for r in records if r["status"] == "verified"}
    refs = json.loads((PAPER / "all-references.csl.json").read_text(encoding="utf-8"))
    keys = {ref["id"] for ref in refs}
    assert len(keys) == len(refs)
    ris = (PAPER / "all-references.ris").read_text(encoding="utf-8")
    bib = (PAPER / "all-references.bib").read_text(encoding="utf-8")
    assert keys == set(re.findall(r"^ID  - (.+)$", ris, re.M))
    assert keys == set(re.findall(r"^@\w+\{([^,]+),", bib, re.M))
    assert not keys.intersection(r["id"] for r in rows("source-gaps.csv"))
    validate_links(entries, groups, sources, keys)
    dois = {ref["id"]: ref.get("DOI", "") for ref in refs}
    assert all(r["doi"] == dois[r["citation"]] for r in entries)
    summaries = Counter(r["record"] for r in entries if r["claim_id"].endswith("-00"))
    assert summaries == Counter(sources)
    totals = Counter(r["record"] for r in entries)
    assert totals == {r["record"]: int(r["added"]) + 1 for r in rows("coverage.csv")}
    html = (PAPER / "index.html").read_text(encoding="utf-8")
    assert {r["claim_id"] for r in entries if not r["claim_id"].endswith("-00")} == set(
        re.findall(r'id="(S\d{4}-\d+)"', html)
    )
    assert (PAPER / "paper.pdf").read_bytes().startswith(b"%PDF")
    manifest = json.loads((READER / "reader-manifest.json").read_text(encoding="utf-8"))
    edition = (ROOT / "audit" / "edition.json").read_bytes()
    assert manifest["edition_sha256"] == hashlib.sha256(edition).hexdigest()
    for name, info in manifest["files"].items():
        assert hashlib.sha256((READER / name).read_bytes()).hexdigest() == info["sha256"]


@pytest.mark.parametrize("field", ["locator", "citation", "source_groups"])
def test_broken_trace_is_rejected(field):
    entry = dict(rows("claims.csv")[0], source_groups="G01")
    group = {"group": "G01", "records": entry["record"] + " other"}
    sources = set(group["records"].split())
    validate_links([entry], [group], sources, sources)
    with pytest.raises(AssertionError):
        validate_links([{**entry, field: "other" if field == "citation" else ""}], [group], sources, sources)


def test_companion_figures_and_accessibility():
    source = ROOT.parents[1] / "docs" / "exoplanets"
    manuscript = (source / "paper.md").read_text(encoding="utf-8")
    figures = re.findall(r"\]\((figures/[\w-]+\.svg)\)\{#(fig:[\w-]+)", manuscript)
    labels = {label for _, label in figures}
    assert len(figures) == len(labels) == 8
    assert labels == set(re.findall(r"@(fig:[\w-]+)", manuscript))
    html = (PAPER / "index.html").read_text(encoding="utf-8")
    for path, label in figures:
        assert (source / path).is_file()
        assert (source / path).with_suffix(".pdf").is_file()
        assert html.count(f'id="{label}"') == 1
    images = re.findall(r"<img\b[^>]*>", html)
    assert len(images) == len(figures) + 4
    for tag in images:
        description = re.search(r'\balt="([^"]+)"', tag)
        assert description and description[1].strip()
