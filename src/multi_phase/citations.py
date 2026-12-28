"""Resolve explicitly recorded citation identifiers within a phase corpus."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Mapping

from literature.models import normalize_doi
from multi_phase.models import PhasedPaper


def normalize_reference(reference: str) -> str:
    """Normalize textual variants of recorded literature identifiers."""
    value = reference.strip()
    scheme, separator, payload = value.partition(":")
    if scheme.lower() == "doi" and separator:
        return f"doi:{normalize_doi(payload)}"
    doi = normalize_doi(value)
    if re.match(r"^10\.\d{4,9}/\S", doi):
        return f"doi:{doi}"
    if scheme.lower() == "openalex" or re.match(r"^https?://openalex\.org/", value, re.IGNORECASE):
        identifier = payload if scheme.lower() == "openalex" else value
        return f"openalex:{identifier.strip().rsplit('/', 1)[-1].upper()}"
    if scheme.lower() == "arxiv" or re.match(r"^https?://arxiv\.org/abs/", value, re.IGNORECASE):
        identifier = payload if scheme.lower() == "arxiv" else value
        identifier = re.sub(r"^https?://arxiv\.org/abs/", "", identifier.strip(), flags=re.IGNORECASE)
        return "arxiv:" + re.sub(r"v\d+$", "", identifier, flags=re.IGNORECASE)
    if scheme.lower() in {"s2", "pmid"} and separator:
        return f"{scheme.lower()}:{payload.strip().lower()}"
    return value


def reference_aliases(papers: Mapping[str, PhasedPaper]) -> dict[str, str]:
    """Map a recorded identifier to a unique work, omitting conflicting mappings."""
    claimed: dict[str, set[str]] = defaultdict(set)
    for work_id, row in papers.items():
        paper = row.paper
        keys = {
            "doi": paper.doi,
            "openalex": paper.openalex_id,
            "s2": paper.s2_id,
            "arxiv": paper.arxiv_id,
            "pmid": paper.pmid,
        }
        claimed[normalize_reference(work_id)].add(work_id)
        for scheme, value in keys.items():
            if value:
                claimed[normalize_reference(f"{scheme}:{value}")].add(work_id)
    return {alias: next(iter(work_ids)) for alias, work_ids in claimed.items() if len(work_ids) == 1}
