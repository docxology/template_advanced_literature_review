"""Validate and render a reviewed, offline observational evidence edition."""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Any, cast
from urllib.parse import unquote, urlsplit

from matplotlib import rc_context
from matplotlib.figure import Figure

from multi_phase.discovery_providers import arxiv_base, normalize_doi

Row = dict[str, Any]
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DOI = re.compile(r"10\.\d{4,9}/\S+")
POPULATIONS = ("Retrieved works", "Screened works", "Included works", "Cited works")
FILTERS = (
    ("target", "Planet"),
    ("instrument", "Instrument"),
    ("species", "Species"),
    ("result_type", "Result"),
)
STUDY_FIELDS = (
    "work_id",
    "version_id",
    "doi",
    "title",
    "authors",
    "venue",
    "online_date",
    "issue_date",
    "revision_date",
    "aliases",
    "url",
    "document_type",
    "corrections",
    "dataset_id",
    "program_id",
    "target",
    "phases",
    "decision",
    "reason",
    "access_note",
)
CLAIM_FIELDS = (
    "claim_id",
    "work_id",
    "version_id",
    "source_version_id",
    "proposition",
    "relationship",
    "locator",
    "url",
    "target",
    "observation",
    "instrument",
    "wavelength",
    "species",
    "method",
    "result_type",
    "value",
    "unit",
    "uncertainty",
    "assumptions",
    "alternatives",
    "depth",
    "reviewed_by",
    "dataset_id",
    "program_id",
    "access_note",
)


def _digest(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def _https(value: str) -> str:
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError(f"Expected a public HTTPS source link: {value}")
    return value


def _unique(rows: list[Row], field: str) -> set[str]:
    values = {row[field] for row in rows}
    if len(values) != len(rows) or any(not ID.fullmatch(value) for value in values):
        raise ValueError(f"Invalid or duplicate {field}")
    return values


def validate_edition(
    edition: Mapping[str, Any], studies: list[Row], claims: list[Row], audit_dir: Path
) -> tuple[int, ...]:
    """Check observed work populations, source bindings, and claim-to-version relations."""
    if edition.get("mode") != "reviewed-live-evidence":
        raise ValueError("Expected a reviewed live evidence edition")
    date.fromisoformat(edition["search_date"])
    study_ids = _unique(studies, "work_id")
    _unique(claims, "claim_id")
    versions: dict[str, str] = {}
    studies_by_id = {row["work_id"]: row for row in studies}
    manifestation_owners: dict[str, str] = {}
    for study in studies:
        work, version, doi, url = (study[key] for key in ("work_id", "version_id", "doi", "url"))
        _https(url)
        if study["decision"] != "included" or study.get("corrections") in {"retracted", "withdrawn"}:
            raise ValueError(f"Reader study is ineligible: {work}")
        if doi and (
            not DOI.fullmatch(doi)
            or doi != doi.lower()
            or doi.startswith("10.5555/")
            or url != f"https://doi.org/{doi}"
            or version != f"doi:{doi}"
        ):
            raise ValueError(f"Invalid or mismatched DOI: {work}")
        arxiv_id = version.removeprefix("arxiv:")
        if not doi and (not arxiv_base(arxiv_id) or url != f"https://arxiv.org/abs/{arxiv_id}" or version == arxiv_id):
            raise ValueError(f"A study requires a DOI or arXiv version: {work}")
        for manifestation in (version, *study.get("aliases", ())):
            if manifestation.startswith("arxiv:"):
                key = arxiv_base(manifestation.removeprefix("arxiv:"))
                if not key:
                    raise ValueError(f"Invalid arXiv alias: {manifestation}")
                manifestation = f"arxiv:{key}"
            if manifestation_owners.setdefault(manifestation, work) != work:
                raise ValueError(f"Duplicate source identity: {manifestation}")
        versions[version] = work
    for claim in claims:
        if versions.get(claim["version_id"]) != claim["work_id"]:
            raise ValueError(f"Unresolved claim version: {claim['claim_id']}")
        if not all(claim.get(field) for field in ("proposition", "locator", "depth", "reviewed_by")):
            raise ValueError(f"Unreviewed claim: {claim['claim_id']}")
        study = studies_by_id[claim["work_id"]]
        source_version = claim.get("source_version_id", claim["version_id"])
        link = urlsplit(_https(claim["url"]))
        if source_version.startswith("arxiv:"):
            source_id = source_version.removeprefix("arxiv:")
            owner = manifestation_owners.get(f"arxiv:{arxiv_base(source_id)}")
            if (
                owner != study["work_id"]
                or link.hostname != "arxiv.org"
                or link.path
                not in {f"/abs/{source_id}", f"/html/{source_id}", f"/pdf/{source_id}", f"/pdf/{source_id}.pdf"}
            ):
                raise ValueError(f"Mismatched arXiv source locator: {claim['claim_id']}")
        elif source_version != claim["version_id"] or (
            link.hostname in {"doi.org", "dx.doi.org"} and normalize_doi(unquote(link.path.lstrip("/"))) != study["doi"]
        ):
            raise ValueError(f"Mismatched claim source: {claim['claim_id']}")
    for method in edition["methods"]:
        _https(method["url"])

    populations = edition["populations"]
    all_work_sets = [set(populations[label]) for label in POPULATIONS]
    if any(len(keys) != len(populations[label]) for keys, label in zip(all_work_sets, POPULATIONS, strict=True)):
        raise ValueError("Repeated work in a population")
    retrieved, screened, included, cited = all_work_sets
    if not cited <= included <= screened <= retrieved or included != study_ids:
        raise ValueError("Inconsistent population membership")
    if cited != {claim["work_id"] for claim in claims}:
        raise ValueError("Cited works must match the evidence table")
    for name, digest in edition["inputs"].items():
        input_path = audit_dir / name
        if input_path.parent != audit_dir or input_path.is_symlink() or _digest(input_path) != digest:
            raise ValueError(f"Stale or unsafe audit input: {name}")
    return tuple(map(len, all_work_sets))


def _csv(path: Path, columns: Iterable[str], rows: list[Row]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _creator(author: Row) -> str:
    return cast(str, author.get("literal") or ", ".join(filter(None, (author.get("family"), author.get("given")))))


def _export_references(out: Path, studies: list[Row]) -> None:
    csl: list[Row] = []
    bib: list[str] = []
    ris: list[str] = []
    for study in studies:
        fields = {
            "title": study["title"],
            "journal": study["venue"],
            "year": (study["issue_date"] or study["online_date"])[:4],
            "doi": study["doi"],
            "url": study["url"],
        }
        authors = study["authors"]
        key = study["work_id"]
        preprint = study["document_type"] == "preprint"
        bib_fields = dict(
            author=" and ".join("{" + _creator(a) + "}" if "literal" in a else _creator(a) for a in authors), **fields
        )
        bib_body = ",\n".join(
            f"  {name} = {{{value.replace('&', chr(92) + '&')}}}" for name, value in bib_fields.items() if value
        )
        bib_type = "misc" if preprint else "article"
        bib.append(f"@{bib_type}{{{key},\n{bib_body}\n}}\n")
        csl.append(
            {
                "id": key,
                "type": "manuscript" if preprint else "article-journal",
                "title": fields["title"],
                "author": authors,
                "container-title": fields["journal"],
                "issued": {"date-parts": [[int(fields["year"])]]},
                "DOI": fields["doi"],
                "URL": fields["url"],
            }
        )
        ris.extend(
            [
                "TY  - " + ("UNPB" if preprint else "JOUR"),
                f"ID  - {key}",
                f"TI  - {fields['title']}",
                *(f"AU  - {_creator(author)}" for author in authors),
                f"JO  - {fields['journal']}",
                f"PY  - {fields['year']}",
                f"DO  - {fields['doi']}",
                f"UR  - {fields['url']}",
                "ER  - ",
                "",
            ]
        )
    (out / "references.bib").write_text("\n".join(bib), encoding="utf-8")
    (out / "references.csl.json").write_text(json.dumps(csl, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "references.ris").write_text("\n".join(ris), encoding="utf-8")


def _flow_figure(out: Path, counts: tuple[int, ...]) -> None:
    figure = Figure(figsize=(7.2, 2.6), layout="constrained")
    axis = figure.subplots()
    bars = axis.barh(POPULATIONS, counts, color=("#17576a", "#236979", "#387d88", "#4b9294"))
    axis.bar_label(bars, padding=5, fontsize=10)
    axis.set_xlim(0, max(counts, default=1) * 1.18 or 1)
    axis.invert_yaxis()
    axis.set_xlabel("Distinct works, including supplementary lookups")
    axis.spines[["top", "right", "left"]].set_visible(False)
    with rc_context({"svg.hashsalt": "evidence-search-flow", "svg.fonttype": "none"}):
        figure.savefig(out / "search-flow.svg", metadata={"Date": None})
    figure.savefig(out / "search-flow.png", dpi=300)


def _text(value: object) -> str:
    return html.escape(str(value), quote=True)


def _source(url: str, label: object) -> str:
    return f'<a href="{_text(url)}">{_text(label)}</a>'


def _study_row(study: Row, claims: list[Row]) -> str:
    linked = [claim for claim in claims if claim["work_id"] == study["work_id"]]
    attributes = " ".join(
        f'data-{key}="{_text(" | ".join(sorted({str(claim.get(key, "")) for claim in linked})))}"' for key, _ in FILTERS
    )
    display_authors = ", ".join(_creator(author) for author in study["authors"][:3])
    if len(study["authors"]) > 3:
        display_authors += " et al."
    display_date = study.get("revision_date") or study["online_date"] or study["issue_date"]
    claim_links = ", ".join(_source("#" + claim["claim_id"], claim["result_type"]) for claim in linked)
    return (
        f'<tr id="{_text(study["work_id"])}" {attributes}><th scope="row">{_text(study["target"])}</th>'
        f"<td>{_source(study['url'], study['title'])}<br><small>{_text(display_authors)} · "
        f"{_text(study['venue'])} · {_text(display_date)} · {_text(study['document_type'])}</small></td>"
        f"<td>{claim_links}</td></tr>"
    )


def _evidence_row(claim: Row) -> str:
    version = _source("#" + claim["work_id"], claim["work_id"])
    source = _source(claim["url"], claim["locator"])
    source_version = claim.get("source_version_id", claim["version_id"])
    return (
        f'<tr id="{_text(claim["claim_id"])}"><th scope="row">{_text(claim["target"])}</th>'
        f"<td><strong>{_text(claim['proposition'])}</strong> "
        f"<small>{_text(claim.get('alternatives', ''))}</small></td>"
        f"<td>{_text(claim['instrument'])}<br>{_text(claim['observation'])}</td>"
        f"<td>{source}<br><small>{version} · {_text(claim['depth'])} · {_text(source_version)}</small></td></tr>"
    )


def _reader_html(edition: Mapping[str, Any], studies: list[Row], claims: list[Row], counts: tuple[int, ...]) -> str:
    filters = "".join(
        f'<label>{label}<input data-filter="{key}" type="search" placeholder="Any {label.lower()}"></label>'
        for key, label in FILTERS
    )
    scope = "".join(f"<p>{_text(note)}</p>" for note in edition["scope"])
    overview = "".join(
        f"<li>{_source('#' + case['claim_id'], case['label'])} · {_text(case['summary'])}</li>"
        for case in edition["overview"]
    )
    summary = " · ".join(f"{count} {label.lower()}" for label, count in zip(POPULATIONS, counts, strict=True))
    study_rows = "".join(_study_row(study, claims) for study in studies)
    evidence_rows = "".join(_evidence_row(claim) for claim in claims)
    methods = ", ".join(_source(reference["url"], reference["label"]) for reference in edition["methods"])
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_text(edition["title"])}</title>
<style>
:root {{background:#f6f8fa;color:#172c3d;font:17px/1.58 system-ui,sans-serif}}
body {{margin:0 auto;max-width:68rem;padding:2.6rem 1.4rem 4rem}} header {{border-top:5px solid #276c77}}
h1,h2 {{font-family:Georgia,serif;line-height:1.12}} h1 {{font-size:clamp(2.3rem,5vw,4rem);margin:.65em 0 .35em}}
h2 {{font-size:1.85rem}} a {{color:#075f76;text-underline-offset:.16em}} nav a {{margin-right:1.2rem}}
header p,figure {{max-width:58rem}} section {{margin-top:2.6rem}} small {{display:inline-block;color:#3b5366}}
table {{width:100%;border-collapse:collapse;background:#fff}} th,td {{text-align:left;vertical-align:top;
padding:.57rem .75rem;border-bottom:1px solid #cddce3}} thead {{background:#e7eff2}} td {{overflow-wrap:anywhere}}
tr:target {{background:#fff6cf}} .scroll {{overflow:auto}} figure {{margin-inline:0}} img {{width:100%;max-width:650px}}
fieldset {{display:flex;flex-wrap:wrap;gap:.7rem;margin:0 0 .6rem;border:1px solid #9fadb7;padding:.65rem}}
label {{display:grid;gap:.15rem}} input {{font:inherit;max-width:10rem;border:1px solid #728891;padding:.2em .45em}}
@media print {{@page {{margin:15mm; @bottom-center {{content:counter(page)}}}} :root {{background:#fff;font-size:11pt}} body {{padding:0}}
fieldset,nav,#filter-count,#downloads {{display:none}} section {{margin-top:14pt}} h2 {{break-after:avoid}}
tr,figure {{break-inside:avoid}} a {{color:#075465}} table {{font-size:9.4pt}}}}
</style>
<body><header><h1>{_text(edition["title"])}</h1>
<p><strong>Search date {_text(edition["search_date"])} UTC</strong> · Bounded observational evidence map</p>
<p>{_text(summary)}. {_text(edition["coverage_note"])}</p>
<nav aria-label="Contents"><a href="#overview">Overview</a><a href="#method">Search</a><a href="#studies">Studies</a>
<a href="#evidence">Evidence</a><a href="#downloads">Downloads</a></nav></header>
<main><section id="overview"><h2>What the observations constrain</h2><ul>{overview}</ul></section>
<section id="method"><h2>Search and screening</h2>{scope}<p>Reporting guides {methods}.</p>
<figure><img src="search-flow.svg" alt="{_text(summary)}"><figcaption>{_text(summary)}.
Every bar counts distinct work identities. Supplementary lookups are included in the retrieved total.
</figcaption></figure></section>
<section id="studies"><h2>Studies</h2><fieldset><legend>Filter the study table</legend>{filters}</fieldset>
<p id="filter-count" role="status"></p><div class="scroll"><table id="study-table"><thead><tr>
<th scope="col">Planet</th><th scope="col">Study</th><th scope="col">Evidence</th></tr></thead><tbody>{study_rows}
</tbody></table></div></section>
<section id="evidence"><h2>Evidence and source locators</h2><div class="scroll"><table><thead><tr>
<th scope="col">Planet</th><th scope="col">Claim and limits</th><th scope="col">Observation</th>
<th scope="col">Source</th></tr></thead><tbody>{evidence_rows}</tbody></table></div></section>
<section id="downloads"><h2>Downloads</h2><p>
<a href="studies.csv">Studies CSV</a> · <a href="evidence.csv">Evidence CSV</a> · <a href="references.bib">BibTeX</a>
 · <a href="references.ris">RIS</a> · <a href="references.csl.json">CSL-JSON</a> ·
<a href="search-flow.csv">Figure data</a> · <a href="search-flow.svg">SVG</a> · <a href="search-flow.png">300 dpi PNG</a>
</p><p>{_text(edition["rights"])}</p></section></main>
<script>
const filters = [...document.querySelectorAll('[data-filter]')];
const rows = [...document.querySelectorAll('#study-table tbody tr')];
function filterStudies() {{
  let shown = 0;
  for (const row of rows) {{
    row.hidden = !filters.every(input =>
      row.getAttribute('data-' + input.dataset.filter).toLowerCase()
        .includes(input.value.trim().toLowerCase()));
    if (!row.hidden) shown += 1;
  }}
  document.getElementById('filter-count').textContent = shown + ' of ' + rows.length + ' studies shown';
}}
for (const input of filters) input.addEventListener('input', filterStudies);
filterStudies();
</script></body></html>
"""


def render_edition(edition_path: Path, out: Path) -> None:
    """Render a verified edition into a fresh directory with deterministic text exports."""
    edition = json.loads(edition_path.read_text(encoding="utf-8"))
    studies, claims = edition["studies"], edition["claims"]
    counts = validate_edition(edition, studies, claims, edition_path.parent)
    if {case["claim_id"] for case in edition["overview"]} - {claim["claim_id"] for claim in claims}:
        raise ValueError("Unresolved overview claim")
    out.mkdir()
    (out / "index.html").write_text(_reader_html(edition, studies, claims, counts), encoding="utf-8")
    _csv(
        out / "studies.csv",
        STUDY_FIELDS,
        [
            dict(
                study,
                authors=json.dumps(study["authors"], ensure_ascii=False),
                aliases=" | ".join(study.get("aliases", ())),
            )
            for study in studies
        ],
    )
    _csv(
        out / "evidence.csv",
        (*CLAIM_FIELDS, "rendered_location"),
        [dict(claim, rendered_location=f"index.html#{claim['claim_id']}") for claim in claims],
    )
    _csv(
        out / "search-flow.csv",
        ("population", "distinct_works"),
        [{"population": label, "distinct_works": count} for label, count in zip(POPULATIONS, counts, strict=True)],
    )
    _export_references(out, studies)
    _flow_figure(out, counts)
    (out / "reader-manifest.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "edition_sha256": _digest(edition_path),
                "files": {
                    path.name: {"bytes": path.stat().st_size, "sha256": _digest(path)} for path in sorted(out.iterdir())
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
