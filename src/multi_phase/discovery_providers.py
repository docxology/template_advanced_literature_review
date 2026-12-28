"""Provider-specific discovery queries and metadata-only page projections."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from defusedxml.ElementTree import fromstring  # type: ignore[import-untyped]

ENDPOINTS = {
    "ads": "https://api.adsabs.harvard.edu/v1/search/query",
    "arxiv": "https://export.arxiv.org/api/query",
    "openalex": "https://api.openalex.org/works",
    "crossref": "https://api.crossref.org/works",
}
_ATOM = "{http://www.w3.org/2005/Atom}"
_OPENSEARCH = "{http://a9.com/-/spec/opensearch/1.1/}"
_ARXIV = "{http://arxiv.org/schemas/atom}"
_CROSSREF_FIELDS = (
    "DOI,title,author,type,published,published-online,published-print,container-title,"
    "relation,update-to,is-referenced-by-count"
)
_DOI = re.compile(r"10\.\d{4,9}/\S+")
_ARXIV_ID = re.compile(r"(?:\d{4}\.\d{4,5}|[a-z.-]+/\d{7})(?:v\d+)?", re.IGNORECASE)


@dataclass(frozen=True)
class Page:
    """A single ordered provider result page without abstracts or full text."""

    total: int
    cursor: str | None
    records: list[dict[str, Any]]


def normalize_doi(value: Any) -> str | None:
    """Normalize bare and resolver-form DOI identifiers with exact syntax checks."""
    if not isinstance(value, str):
        return None
    normalized = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", value.strip().casefold())
    return normalized if _DOI.fullmatch(normalized) else None


def _terms(values: list[str], prefix: str = "") -> str:
    fields = []
    for value in values:
        if prefix:
            fields.append(
                f'(title:"{value}" OR abs:"{value}")' if prefix == "ads" else f'(ti:"{value}" OR abs:"{value}")'
            )
        else:
            fields.append(f'"{value}"')
    return "(" + " OR ".join(fields) + ")"


def query_parameters(
    provider: str, query: dict[str, Any], profile: dict[str, Any], page: int, cursor: str | None
) -> dict[str, str | int]:
    """Compile one validated search specification to provider request parameters."""
    budget = profile["providers"][provider]
    size = budget["page_size"]
    start = f"{profile['from_year']:04d}-01-01"
    end = profile["cutoff_utc"]
    if provider == "crossref":
        params: dict[str, str | int] = {
            "query.bibliographic": query["crossref"],
            "filter": f"from-pub-date:{start},until-pub-date:{end}",
            "select": _CROSSREF_FIELDS,
            "cursor": cursor or "*",
            "rows": size,
        }
        if budget.get("sort") == "score":
            params.update(sort="score", order="desc")
        return params
    prefix = provider if provider in {"ads", "arxiv"} else ""
    text = f"{_terms(query['targets'], prefix)} AND {_terms(query['topics'], prefix)}"
    if provider == "openalex":
        return {
            "search": text,
            "filter": f"from_publication_date:{start},to_publication_date:{end}",
            "select": "id,doi,title,authorships,primary_location,publication_date,type,is_retracted",
            "page": page,
            "per_page": size,
        }
    offset = (page - 1) * size
    if provider == "ads":
        return {
            "q": f"{text} AND year:[{start[:4]} TO {end[:4]}]",
            "fl": "bibcode,identifier,doi,title,author,pub,pubdate,doctype",
            "sort": "score desc,bibcode asc",
            "rows": size,
            "start": offset,
        }
    date_filter = f"submittedDate:[{start.replace('-', '')}0000 TO {end.replace('-', '')}2359]"
    return {
        "search_query": f"({text}) AND cat:astro-ph* AND {date_filter}",
        "sortBy": "relevance",
        "sortOrder": "descending",
        "max_results": size,
        "start": offset,
    }


def _first(values: Any) -> Any:
    return values[0] if isinstance(values, list) and values else None


def _date(record: dict[str, Any], field: str) -> str | None:
    parts = _first(record.get(field, {}).get("date-parts"))
    if not parts:
        return None
    return "-".join(f"{value:04d}" if index == 0 else f"{value:02d}" for index, value in enumerate(parts))


def _crossref(item: dict[str, Any]) -> dict[str, Any]:
    authors = [
        author.get("name") or " ".join(filter(None, (author.get("given"), author.get("family"))))
        for author in item.get("author", [])
    ]
    return {
        "native_id": item["DOI"],
        "doi": normalize_doi(item["DOI"]),
        "title": _first(item.get("title")) or "",
        "authors": [author for author in authors if author],
        "venue": _first(item.get("container-title")),
        "published": _date(item, "published"),
        "online_date": _date(item, "published-online"),
        "issue_date": _date(item, "published-print"),
        "document_type": item.get("type"),
        "source_url": f"https://doi.org/{item['DOI']}",
        "citation_count": item.get("is-referenced-by-count"),
        "updates": item.get("update-to", []),
        "relations": item.get("relation", {}),
    }


def _openalex(item: dict[str, Any]) -> dict[str, Any]:
    location = item.get("primary_location") or {}
    return {
        "native_id": item["id"],
        "doi": normalize_doi(item.get("doi")),
        "title": item.get("title") or "",
        "authors": [
            entry["author"]["display_name"]
            for entry in item.get("authorships", [])
            if entry.get("author", {}).get("display_name")
        ],
        "venue": (location.get("source") or {}).get("display_name"),
        "published": item.get("publication_date"),
        "document_type": item.get("type"),
        "source_url": item["id"],
        "is_retracted": item.get("is_retracted"),
        "license": location.get("license"),
        "location_version": location.get("version"),
    }


def _ads(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "native_id": item["bibcode"],
        "doi": normalize_doi(_first(item.get("doi"))),
        "title": _first(item.get("title")) or "",
        "authors": item.get("author", []),
        "venue": item.get("pub"),
        "published": item.get("pubdate"),
        "document_type": item.get("doctype"),
        "source_url": f"https://ui.adsabs.harvard.edu/abs/{item['bibcode']}/abstract",
        "aliases": item.get("identifier", []),
    }


def _arxiv_page(payload: bytes) -> Page:
    root = fromstring(payload)
    total = int(root.findtext(_OPENSEARCH + "totalResults") or "")
    records = []
    for entry in root.findall(_ATOM + "entry"):
        source_url = entry.findtext(_ATOM + "id") or ""
        native_id = re.sub(r"^https?://arxiv\.org/abs/", "", source_url)
        if not _ARXIV_ID.fullmatch(native_id):
            raise ValueError("malformed arXiv identifier")
        publication_doi = normalize_doi(entry.findtext(_ARXIV + "doi"))
        records.append(
            {
                "native_id": native_id,
                "doi": publication_doi,
                "title": " ".join((entry.findtext(_ATOM + "title") or "").split()),
                "authors": [author.text for author in entry.findall(f"{_ATOM}author/{_ATOM}name") if author.text],
                "preprint_date": entry.findtext(_ATOM + "published"),
                "updated": entry.findtext(_ATOM + "updated"),
                "document_type": "preprint",
                "source_url": f"https://arxiv.org/abs/{native_id}",
                "journal_reference": entry.findtext(_ARXIV + "journal_ref"),
            }
        )
    return Page(total, None, records)


def project_page(provider: str, payload: bytes) -> Page:
    """Decode the expected response and project stable, attributable metadata."""
    if provider == "arxiv":
        return _arxiv_page(payload)
    body = json.loads(payload)
    if provider == "crossref":
        result = body["message"]
        return Page(result["total-results"], result.get("next-cursor"), [_crossref(item) for item in result["items"]])
    if provider == "openalex":
        return Page(body["meta"]["count"], None, [_openalex(item) for item in body["results"]])
    response = body["response"]
    return Page(response["numFound"], None, [_ads(item) for item in response["docs"]])


def arxiv_base(identifier: str) -> str | None:
    """Return the unversioned ID for an arXiv manifestation, when recognized."""
    if _ARXIV_ID.fullmatch(identifier):
        return re.sub(r"v\d+$", "", identifier)
    return None
