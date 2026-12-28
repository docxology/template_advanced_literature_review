"""End-to-end reader checks with deliberately small, local records."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import bibtexparser
import pytest

from multi_phase.evidence_reader import POPULATIONS, render_edition, validate_edition


@pytest.fixture
def edition(tmp_path: Path) -> dict[str, Any]:
    data = tmp_path / "screening.json"
    data.write_text("screened", encoding="utf-8")
    study = {
        "work_id": "sample-work",
        "version_id": "doi:10.1234/sample",
        "doi": "10.1234/sample",
        "url": "https://doi.org/10.1234/sample",
        "title": "An explicit local test of CO₂ & dust",
        "authors": [{"family": "André", "given": "D."}, {"literal": "Collaboration Team"}],
        "venue": "Sample Journal",
        "online_date": "2025-01-01",
        "issue_date": "2025-02-01",
        "target": "Sample b",
        "document_type": "article",
        "decision": "included",
        "corrections": "",
    }
    preprint = dict(
        study,
        work_id="sample-preprint",
        version_id="arxiv:1234.00001v2",
        doi="",
        url="https://arxiv.org/abs/1234.00001v2",
        document_type="preprint",
        issue_date="",
    )
    claim = {
        "claim_id": "sample-claim",
        "work_id": study["work_id"],
        "version_id": study["version_id"],
        "proposition": "The local test uses a <placeholder>.",
        "locator": "Figure 1",
        "depth": "full text",
        "reviewed_by": "Test",
        "target": "Sample b",
        "url": study["url"],
        "instrument": "NIRSpec",
        "species": "CO₂",
        "result_type": "detection",
        "observation": "transit",
    }
    return {
        "mode": "reviewed-live-evidence",
        "title": "Evidence at test scale",
        "search_date": "2025-01-01",
        "coverage_note": "Small protocol",
        "scope": ["Bounded test"],
        "rights": "Test credits",
        "methods": [{"url": study["url"], "label": "Method reference"}],
        "overview": [{"claim_id": "sample-claim", "label": "What the sample tests", "summary": "A local control"}],
        "populations": dict(
            zip(
                POPULATIONS,
                [["sample-work", "sample-preprint", "pending"]] * 2
                + [["sample-work", "sample-preprint"], ["sample-work"]],
                strict=True,
            )
        ),
        "inputs": {data.name: hashlib.sha256(data.read_bytes()).hexdigest()},
        "studies": [study, preprint],
        "claims": [claim],
    }


def test_reader_exports_stable_identities_and_escaped_html(edition: dict[str, Any], tmp_path: Path) -> None:
    source = tmp_path / "edition.json"
    source.write_text(json.dumps(edition), encoding="utf-8")
    output = tmp_path / "reader"
    second_output = tmp_path / "replay"
    render_edition(source, output)
    render_edition(source, second_output)
    manifest = json.loads((output / "reader-manifest.json").read_text(encoding="utf-8"))
    assert manifest["files"] == json.loads((second_output / "reader-manifest.json").read_text())["files"]
    with (output / "studies.csv").open(encoding="utf-8") as stream:
        ids = {row["work_id"] for row in csv.DictReader(stream)}
    bib_path = output / "references.bib"
    if hasattr(bibtexparser, "parse_file"):
        bib_ids = {row.key for row in bibtexparser.parse_file(str(bib_path)).entries}
    else:
        bib_ids = {row["ID"] for row in bibtexparser.loads(bib_path.read_text(encoding="utf-8")).entries}
    csl = json.loads((output / "references.csl.json").read_text(encoding="utf-8"))
    ris = (output / "references.ris").read_text(encoding="utf-8")
    assert ids == {row["id"] for row in csl} == bib_ids
    assert ids == {line.removeprefix("ID  - ") for line in ris.splitlines() if line.startswith("ID  - ")}
    assert "André" in ris and "Collaboration Team" in ris
    with (output / "evidence.csv").open(encoding="utf-8") as stream:
        assert next(csv.DictReader(stream))["rendered_location"] == "index.html#sample-claim"
    html = (output / "index.html").read_text(encoding="utf-8")
    assert "&lt;placeholder&gt;" in html and 'href="#sample-claim"' in html and 'data-species="CO₂"' in html
    assert (output / "search-flow.png").read_bytes().startswith(b"\x89PNG")
    with pytest.raises(FileExistsError):
        render_edition(source, output)


@pytest.mark.parametrize(
    ("row", "updates", "expected"),
    [
        ("edition", {"mode": "fixture"}, "reviewed live"),
        ("study", {"work_id": "sample-preprint"}, "duplicate work_id"),
        ("study", {"doi": "10.5555/fixture"}, "mismatched DOI"),
        ("study", {"doi": "10.1234/different"}, "mismatched DOI"),
        ("study", {"corrections": "retracted"}, "ineligible"),
        ("study", {"url": "https://name:secret@example.com"}, "public HTTPS"),
        ("study", {"doi": ""}, "DOI or arXiv"),
        ("preprint", {"version_id": "doi:10.1234/sample"}, "DOI or arXiv"),
        ("study", {"version_id": "doi:10.1234/different"}, "mismatched DOI"),
        ("study", {"aliases": ["arxiv:1234.00001v1"]}, "Duplicate source identity"),
        ("study", {"aliases": ["arxiv:wrong"]}, "Invalid arXiv alias"),
        ("claim", {"url": "https://doi.org/10.1234/another"}, "Mismatched claim source"),
        ("claim", {"source_version_id": "arxiv:1234.00001v2"}, "Mismatched arXiv source"),
        ("claim", {"work_id": "other-work"}, "Unresolved claim version"),
        ("claim", {"version_id": "arxiv:1234.00001v2"}, "Unresolved claim version"),
        ("claim", {"locator": ""}, "Unreviewed claim"),
        ("claim", {"url": "javascript:alert(1)"}, "public HTTPS"),
    ],
)
def test_edition_rejects_bad_sources(
    row: str, updates: dict[str, str], expected: str, edition: dict[str, Any], tmp_path: Path
) -> None:
    studies, claims = edition["studies"], edition["claims"]
    {"edition": edition, "study": studies[0], "preprint": studies[1], "claim": claims[0]}[row].update(updates)
    with pytest.raises(ValueError, match=expected):
        validate_edition(edition, studies, claims, tmp_path)


def test_population_and_stale_artifact_controls(edition: dict[str, Any], tmp_path: Path) -> None:
    studies, claims = edition["studies"], edition["claims"]
    populations = edition["populations"]
    populations["Retrieved works"] = ["sample-work", "sample-work"]
    with pytest.raises(ValueError, match="Repeated work"):
        validate_edition(edition, studies, claims, tmp_path)
    populations["Retrieved works"] = ["sample-work"]
    with pytest.raises(ValueError, match="Inconsistent population"):
        validate_edition(edition, studies, claims, tmp_path)
    populations["Retrieved works"] = list(populations["Screened works"])
    populations["Cited works"] = []
    with pytest.raises(ValueError, match="must match"):
        validate_edition(edition, studies, claims, tmp_path)
    populations["Cited works"] = ["sample-work"]
    (tmp_path / "screening.json").write_text("edited after review", encoding="utf-8")
    with pytest.raises(ValueError, match="Stale"):
        validate_edition(edition, studies, claims, tmp_path)


def test_dangling_overview_stops_before_render(edition: dict[str, Any], tmp_path: Path) -> None:
    edition["overview"][0]["claim_id"] = "unlinked-summary"
    source = tmp_path / "edition.json"
    source.write_text(json.dumps(edition), encoding="utf-8")
    with pytest.raises(ValueError, match="Unresolved overview"):
        render_edition(source, tmp_path / "reader")


def test_claim_can_cite_the_checked_preprint_version(edition: dict[str, Any], tmp_path: Path) -> None:
    studies, claims = edition["studies"], edition["claims"]
    studies[0]["aliases"] = ["arxiv:1234.00002"]
    claims[0].update(source_version_id="arxiv:1234.00002v1", url="https://arxiv.org/html/1234.00002v1")
    assert validate_edition(edition, studies, claims, tmp_path) == (3, 3, 2, 1)
