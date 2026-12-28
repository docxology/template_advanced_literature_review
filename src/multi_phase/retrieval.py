"""Reconcile phase query plans with the declared provider's retrieval reports."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import TypedDict

ENGINE_NAMES = {
    "arxiv": "arXiv[1]",
    "semantic_scholar": "Semantic Scholar",
    "openalex": "OpenAlex",
    "crossref": "Crossref",
    "pubmed": "PubMed",
    "sovietrxiv": "SovietRxiv",
    "chinarxiv": "ChinaRxiv",
    "europepmc": "Europe PMC",
    "biorxiv": "bioRxiv",
    "medrxiv": "medRxiv",
}
# The namespaced Meta clients other than arXiv may return partial or empty
# records after suppressing transport errors. Their aggregate receipts do not
# prove pagination succeeded.
TRANSPORT_OBSERVED = {"arxiv"}


class EngineReceipt(TypedDict):
    """One planned engine and its recorded outcome."""

    engine: str
    provider_query: str
    status: str
    fetched: int | None


class QueryReceipt(TypedDict):
    """Observed return from one phase query dispatch."""

    query: str
    query_index: int
    attempted: bool
    status: str
    detail: str
    provider_report: str | None
    engines: list[EngineReceipt]


def arxiv_query(query: str) -> str:
    """Prefix ordinary search terms with all: while retaining Boolean grouping."""
    parts = re.split(r'("[^"]*"|\(|\)|\b(?:ANDNOT|AND|OR)\b)', query)
    terms = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if part in {"AND", "ANDNOT", "OR", "(", ")"}:
            terms.append(part)
        else:
            phrase = part if part.startswith('"') else f'"{part}"'
            terms.append(f"all:{phrase}")
    return " ".join(terms)


def read_engine_receipts(
    report_path: Path,
    query: str,
    max_results: int,
    planned_queries: dict[str, str],
    corpus_records: int,
) -> list[EngineReceipt]:
    """Return one outcome per planned engine, requiring a matching fresh report."""
    if not report_path.is_file():
        return missing_engine_receipts(planned_queries)
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    if (
        not isinstance(payload, dict)
        or payload.get("schema_version") != "template-literature-retrieval-report-v1"
        or payload.get("query") != query
        or payload.get("max_results_per_engine") != max_results
        or payload.get("run_mode") != "retrieval"
        or payload.get("corpus_records") != corpus_records
        or not isinstance(payload.get("engines"), list)
    ):
        raise ValueError("Retrieval report does not match the planned query and corpus")

    observations: dict[str, list[dict[str, object]]] = {}
    for record in payload["engines"]:
        if isinstance(record, dict) and isinstance(record.get("source"), str):
            observations.setdefault(record["source"], []).append(record)

    receipts: list[EngineReceipt] = []
    for engine, provider_query in planned_queries.items():
        matches = observations.get(ENGINE_NAMES[engine], [])
        fetched: int | None = None
        status = "missing_receipt"
        if len(matches) == 1:
            outcome = matches[0].get("status")
            value = matches[0].get("fetched")
            if outcome == "ok" and type(value) is int and value >= 0:
                fetched = value
                if fetched >= max_results:
                    status = "at_result_limit"
                elif engine not in TRANSPORT_OBSERVED:
                    status = "transport_unverified"
                else:
                    status = "empty" if fetched == 0 else "succeeded"
            elif outcome == "error":
                status = "failed"
            elif outcome == "skipped":
                status = "skipped"
        elif matches:
            status = "duplicate_receipt"
        receipts.append({"engine": engine, "provider_query": provider_query, "status": status, "fetched": fetched})
    return receipts


def missing_engine_receipts(planned_queries: dict[str, str]) -> list[EngineReceipt]:
    """Preserve a plan when a provider report is unavailable."""
    return [
        {"engine": engine, "provider_query": query, "status": "missing_receipt", "fetched": None}
        for engine, query in planned_queries.items()
    ]


def query_status(engines: list[EngineReceipt]) -> str:
    """Summarize a planned query without dropping failed or capped providers."""
    outcomes = {row["status"] for row in engines}
    if not outcomes:
        return "skipped"
    if outcomes <= {"empty", "succeeded"}:
        return "empty" if outcomes == {"empty"} else "succeeded"
    if outcomes <= {"at_result_limit", "empty", "succeeded"}:
        return "at_result_limit"
    return "incomplete"


def count_query_outcomes(receipts: list[QueryReceipt]) -> dict[str, int]:
    """Count actual outcomes, retaining plans with incomplete evidence."""
    return dict(sorted(Counter(receipt["status"] for receipt in receipts).items()))
