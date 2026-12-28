"""Run a frozen metadata discovery profile and replay its captured pages offline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import re
import subprocess
import time
from collections import Counter, defaultdict
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, cast
from xml.etree.ElementTree import ParseError

import requests
from defusedxml.common import DefusedXmlException  # type: ignore[import-untyped]

from .discovery_providers import ENDPOINTS, arxiv_base, normalize_doi, project_page, query_parameters

_PROFILE = "advanced-discovery-profile/v1"
_RUN = "advanced-discovery-run/v1"
_MAX_BYTES = 2 * 1024 * 1024
_INTERVALS = {"ads": 1.0, "arxiv": 3.0, "openalex": 1.0, "crossref": 1.0}
_TRANSIENT = {429, 500, 502, 503, 504}
_OUTPUTS = (
    "source_observations.jsonl",
    "candidates.jsonl",
    "identity_review.jsonl",
    "retrieval_receipts.jsonl",
    "probe_results.csv",
    "summary.json",
)
_PHASES = {"foundation", "jwst", "species"}
_QUERY_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,23}")
_TERMS = re.compile(r'[^"\\\r\n]+')
_FIXTURE_URL = re.compile(r"https?://(?:www\.)?example\.(?:org|com|net)(?:/|$)", re.IGNORECASE)


def _utc() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _hash(body: bytes) -> dict[str, Any]:
    return {"sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)}


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _save(path: Path, value: Any) -> None:
    with path.open("x", encoding="utf-8") as stream:
        stream.write(_json(value) + "\n")


def _save_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        stream.writelines(_json(row) + "\n" for row in rows)


def load_profile(path: Path) -> dict[str, Any]:
    """Read and validate the explicitly selected bounded search plan."""
    profile = json.loads(path.read_bytes())
    if not isinstance(profile, dict):
        raise ValueError("discovery profile must be a JSON object")
    if profile["schema"] != _PROFILE or not isinstance(profile["protocol_version"], str):
        raise ValueError("unsupported discovery profile")
    cutoff = date.fromisoformat(profile["cutoff_utc"])
    if type(profile["from_year"]) is not int or not 1900 <= profile["from_year"] <= cutoff.year:
        raise ValueError("invalid discovery date window")
    if cutoff > datetime.now(UTC).date():
        raise ValueError("discovery cutoff is in the future")
    if not profile["providers"] or not set(profile["providers"]) <= ENDPOINTS.keys():
        raise ValueError("invalid discovery provider selection")
    for provider, budget in profile["providers"].items():
        if "sort" in budget and (provider != "crossref" or budget["sort"] != "score"):
            raise ValueError("unsupported provider sort option")
        max_pages = 1 if provider == "openalex" else 3
        for key, limit in (("page_size", 25), ("pages", max_pages)):
            if type(budget[key]) is not int or not 1 <= budget[key] <= limit:
                raise ValueError(f"invalid {provider} {key} budget")
    ids = set()
    if not 1 <= len(profile["queries"]) <= 24:
        raise ValueError("invalid query count")
    for query in profile["queries"]:
        key = query["id"]
        if not _QUERY_ID.fullmatch(key) or key in ids or query["phase"] not in _PHASES:
            raise ValueError("invalid or duplicate query ID or phase")
        ids.add(key)
        for field in ("targets", "topics"):
            terms = query[field]
            if not isinstance(terms, list) or not 1 <= len(terms) <= 10:
                raise ValueError(f"invalid {field} phrase group")
            if any(
                not isinstance(term, str) or not term.strip() or len(term) > 100 or not _TERMS.fullmatch(term)
                for term in terms
            ):
                raise ValueError(f"invalid {field} phrase")
        if not isinstance(query["crossref"], str) or not 1 <= len(query["crossref"].strip()) <= 500:
            raise ValueError("invalid Crossref query")
    return cast(dict[str, Any], profile)


def _retry_delay(value: str | None, fallback: float) -> float:
    if not value:
        return fallback
    try:
        return max(0, int(value))
    except ValueError:
        try:
            instant = parsedate_to_datetime(value)
            return max(0, (instant - datetime.now(UTC)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return fallback


def _download(
    session: requests.Session, endpoint: str, parameters: dict[str, str | int], interval: float
) -> tuple[bytes | None, list[dict[str, Any]]]:
    attempts: list[dict[str, Any]] = []
    for index in range(2):
        stamp = _utc()
        try:
            with session.get(
                endpoint, params=parameters, timeout=(7, 15), stream=True, allow_redirects=False
            ) as response:
                status = response.status_code
                item: dict[str, Any] = {"time_utc": stamp, "http_status": status}
                attempts.append(item)
                if status == 200:
                    body = bytearray()
                    for chunk in response.iter_content(chunk_size=16384):
                        body.extend(chunk)
                        if len(body) > _MAX_BYTES:
                            item["reason"] = "response_byte_ceiling"
                            return None, attempts
                    return bytes(body), attempts
                item["reason"] = "http_response"
                if index or status not in _TRANSIENT:
                    return None, attempts
                interval = max(interval, _retry_delay(response.headers.get("Retry-After"), interval))
                item["retry_after_seconds"] = interval
                if interval > 12:
                    item["reason"] = "retry_after_exceeds_run_budget"
                    return None, attempts
        except requests.RequestException as error:
            attempts.append({"time_utc": stamp, "http_status": None, "reason": type(error).__name__})
            if index:
                return None, attempts
        time.sleep(interval)
    return None, attempts


def _page_name(provider: str, query_id: str, page_number: int) -> str:
    return f"pages/{provider}-{query_id}-{page_number}.json"


def _validate_records(records: list[dict[str, Any]]) -> None:
    for row in records:
        if not isinstance(row["native_id"], str) or not row["native_id"]:
            raise ValueError("missing provider-native ID")
        if (row.get("doi") or "").startswith("10.5555/") or _FIXTURE_URL.search(row.get("source_url") or ""):
            raise ValueError("fixture identifier in discovery records")


def _capture_provider(provider: str, profile: dict[str, Any], directory: Path, endpoint: str) -> None:
    budget = profile["providers"][provider]
    interval = _INTERVALS[provider]
    token = os.getenv("ADS_API_TOKEN") or os.getenv("NASA_ADS_TOKEN")
    skip_reason = "ads_token_absent" if provider == "ads" and not token else None
    consecutive_failures = 0
    with requests.Session() as session:
        session.headers["User-Agent"] = (
            "docxology-template-advanced-discovery/1.0 (+https://github.com/docxology/template_advanced_literature_review)"
        )
        if provider == "ads" and token:
            session.headers["Authorization"] = f"Bearer {token}"
        for query in profile["queries"]:
            prepared_cursor = None
            offset = 0
            for number in range(1, budget["pages"] + 1):
                params = query_parameters(provider, query, profile, number, prepared_cursor)
                page: dict[str, Any] = {
                    "provider": provider,
                    "phase": query["phase"],
                    "query_id": query["id"],
                    "page": number,
                    "params": params,
                    "rank_offset": offset,
                    "cursor_in": prepared_cursor,
                    "time_utc": _utc(),
                    "status": "skipped",
                    "reason": skip_reason,
                    "attempts": [],
                    "records": [],
                    "native_total": None,
                    "next_cursor": None,
                    "response": None,
                }
                if skip_reason is None:
                    payload, attempts = _download(session, endpoint, params, interval)
                    page["attempts"] = attempts
                    if payload is not None:
                        page["response"] = _hash(payload)
                        try:
                            result = project_page(provider, payload)
                            if (
                                type(result.total) is not int
                                or result.total < offset + len(result.records)
                                or len(result.records) > budget["page_size"]
                            ):
                                raise ValueError("provider result violates requested page bounds")
                            _validate_records(result.records)
                            offset += len(result.records)
                            page["records"] = result.records
                            page["native_total"] = result.total
                            page["next_cursor"] = result.cursor
                            if result.total > offset:
                                if not result.records or (
                                    provider == "crossref" and (not result.cursor or result.cursor == prepared_cursor)
                                ):
                                    page.update(status="failed", reason="incomplete_provider_pagination")
                                elif number == budget["pages"]:
                                    page.update(status="capped", reason="planned_page_ceiling")
                                else:
                                    page["status"] = "continue"
                            else:
                                page["status"] = "complete" if offset else "empty"
                            consecutive_failures = 0
                        except (DefusedXmlException, ParseError, KeyError, TypeError, ValueError, AttributeError):
                            page.update(status="failed", reason="malformed_provider_payload")
                    else:
                        page.update(status="failed", reason=attempts[-1]["reason"])
                        consecutive_failures += 1
                        if attempts[-1]["http_status"] in {401, 403, 429}:
                            skip_reason = f"provider_http_{attempts[-1]['http_status']}"
                        if consecutive_failures >= 3:
                            skip_reason = "provider_suspended_after_three_failed_requests"
                    time.sleep(interval)
                _save(directory / _page_name(provider, query["id"], number), page)
                if page["status"] != "continue":
                    break
                prepared_cursor = page["next_cursor"]


def _pages(directory: Path, profile: dict[str, Any]) -> Iterator[dict[str, Any]]:
    expected = set()
    for provider in profile["providers"]:
        for query in profile["queries"]:
            budget = profile["providers"][provider]
            cursor = None
            offset = 0
            for number in range(1, budget["pages"] + 1):
                name = _page_name(provider, query["id"], number)
                expected.add(name)
                full_path = directory / name
                if full_path.is_symlink() or not full_path.is_file():
                    raise ValueError(f"missing frozen page {name}")
                entry = json.loads(full_path.read_bytes())
                params = query_parameters(provider, query, profile, number, cursor)
                if (
                    (entry["provider"], entry["query_id"], entry["page"], entry["phase"])
                    != (provider, query["id"], number, query["phase"])
                    or entry["params"] != params
                    or entry["rank_offset"] != offset
                    or entry["cursor_in"] != cursor
                    or len(entry["records"]) > budget["page_size"]
                ):
                    raise ValueError(f"frozen page differs from its planned retrieval: {name}")
                _validate_records(entry["records"])
                offset += len(entry["records"])
                cursor = entry["next_cursor"]
                yield entry
                if entry["status"] in {"complete", "empty", "capped", "failed", "skipped"}:
                    break
                if entry["status"] != "continue" or number == budget["pages"]:
                    raise ValueError(f"invalid frozen page status: {name}")
    if expected != {f"pages/{path.name}" for path in (directory / "pages").iterdir()}:
        raise ValueError("unplanned page files in the frozen run")


def _title_key(value: str) -> str:
    return "".join(character for character in value.casefold() if character.isalnum())


def _candidate_rows(observations: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    anchors: dict[str, set[str]] = defaultdict(set)
    for row in observations:
        if row["provider"] != "arxiv" and row["doi"] and row["title"]:
            anchors[row["doi"]].add(_title_key(row["title"]))
    assigned: dict[str, list[dict[str, Any]]] = defaultdict(list)
    audit = {}
    for row in observations:
        title = _title_key(row["title"])
        doi = row["doi"]
        arxiv_id = arxiv_base(row["native_id"]) if row["provider"] == "arxiv" else None
        reason = "exact_doi"
        if arxiv_id and doi and title not in anchors.get(doi, ()):
            work_id = f"arxiv:{arxiv_id}"
            reason = "arxiv_reported_doi_unconfirmed"
        elif doi and len(anchors.get(doi, ())) > 1:
            work_id = f"{row['provider']}:{row['native_id']}"
            reason = "doi_title_collision"
        elif doi:
            work_id = f"doi:{doi}"
            if arxiv_id:
                reason = "arxiv_reported_doi_and_matching_title"
        else:
            work_id = f"arxiv:{arxiv_id}" if arxiv_id else f"{row['provider']}:{row['native_id']}"
            reason = "provider_native_id"
        row["work_id"] = work_id
        assigned[work_id].append(row)
        identity = (row["provider"], row["native_id"], work_id)
        audit[identity] = {
            "work_id": work_id,
            "provider": row["provider"],
            "native_id": row["native_id"],
            "observed_doi": doi,
            "reason": reason,
        }

    candidates = []
    priority = {"crossref": 0, "ads": 1, "openalex": 2, "arxiv": 3}
    for work_id, hits in sorted(assigned.items()):
        first = min(hits, key=lambda row: (priority[row["provider"]], row["query_id"], row["rank"]))
        versions = sorted({(row["provider"], row["native_id"]) for row in hits})
        candidates.append(
            {
                "work_id": work_id,
                "doi": first["doi"],
                "title": first["title"],
                "authors": first["authors"],
                "venue": first.get("venue"),
                "published": first.get("published"),
                "source_url": first.get("source_url"),
                "document_type": first["document_type"],
                "versions": [{"provider": provider, "native_id": native_id} for provider, native_id in versions],
                "memberships": [
                    {key: row[key] for key in ("provider", "phase", "query_id", "page", "rank")} for row in hits
                ],
                "screening_status": "pending",
            }
        )
    return candidates, [value for _, value in sorted(audit.items())]


def _read_probes(path: Path) -> list[tuple[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        rows = [(row["id"], normalize_doi(row["doi"])) for row in csv.DictReader(stream)]
    if not rows or len({key for key, _ in rows}) != len(rows):
        raise ValueError("diagnostic probe IDs must be unique and nonempty")
    if any(not key or doi is None for key, doi in rows):
        raise ValueError("diagnostic probe lacks an ID or valid DOI")
    return [(key, doi) for key, doi in rows if doi is not None]


def _materialize(frozen: Path, destination: Path, profile: dict[str, Any]) -> dict[str, Any]:
    observations = []
    receipts = []
    results: Counter[tuple[str, str]] = Counter()
    for page in _pages(frozen, profile):
        receipts.append(
            {key: value for key, value in page.items() if key != "records"} | {"count": len(page["records"])}
        )
        results[(page["provider"], page["status"])] += 1
        for rank, record in enumerate(page["records"], start=page["rank_offset"] + 1):
            membership = {key: page[key] for key in ("phase", "provider", "query_id", "page")}
            observations.append(record | membership | {"rank": rank})
    ordered = sorted(observations, key=lambda row: (row["phase"], row["query_id"], row["provider"], row["rank"]))
    candidates, identity_review = _candidate_rows(ordered)
    _save_rows(destination / "source_observations.jsonl", ordered)
    _save_rows(destination / "candidates.jsonl", candidates)
    _save_rows(destination / "identity_review.jsonl", identity_review)
    _save_rows(destination / "retrieval_receipts.jsonl", receipts)
    matches: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in ordered:
        if row["doi"]:
            matches[row["doi"], row["provider"]].add(row["query_id"])
    probe_path = frozen / "diagnostic_dois.csv"
    probes = _read_probes(probe_path) if probe_path.is_file() else []
    with (destination / "probe_results.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["probe_id", "doi", "matched_providers", *profile["providers"]])
        for key, doi in probes:
            providers = [provider for provider in profile["providers"] if (doi, provider) in matches]
            writer.writerow(
                [
                    key,
                    doi,
                    "|".join(providers),
                    *["|".join(sorted(matches[doi, provider])) for provider in profile["providers"]],
                ]
            )
    summary = {
        "schema": _RUN,
        "cutoff_utc": profile["cutoff_utc"],
        "planned_query_provider_pairs": len(profile["queries"]) * len(profile["providers"]),
        "status_counts": {f"{provider}/{status}": count for (provider, status), count in sorted(results.items())},
        "all_queries_uncapped_and_successful": all(
            status not in {"capped", "failed", "skipped"} for _, status in results
        ),
        "candidate_count": len(candidates),
        "record_count": len(ordered),
        "pending_screen_count": len(candidates),
        "diagnostic_dois": len(probes),
        "diagnostic_dois_with_observed_match": sum(
            any(matches[doi, provider] for provider in profile["providers"]) for _, doi in probes
        ),
    }
    _save(destination / "summary.json", summary)
    return summary


def _source() -> dict[str, Any]:
    path = Path(__file__).resolve()
    project = path.parents[2]
    try:
        git = ["git", "-C", str(project)]
        revision = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True, timeout=5)
        state = subprocess.run([*git, "status", "--porcelain"], capture_output=True, text=True, check=True, timeout=5)
        binding = {"revision": revision.stdout.strip(), "dirty": bool(state.stdout.strip())}
    except (OSError, subprocess.SubprocessError):
        binding = {"revision": None, "dirty": None}
    sources = [path, path.with_name("discovery_providers.py")]
    return binding | {
        "python": platform.python_version(),
        "requests": requests.__version__,
        "files": {item.name: _hash(item.read_bytes()) for item in sources},
        "lock": _hash((project / "uv.lock").read_bytes()) if (project / "uv.lock").is_file() else None,
    }


def _new_directory(path: Path) -> Path:
    parent = path.parent.resolve(strict=True)
    directory = parent / path.name
    directory.mkdir(mode=0o700)
    return directory


def _inventory(directory: Path) -> dict[str, Any]:
    files = list(directory.iterdir())
    pages = directory / "pages"
    if pages.is_symlink() or not pages.is_dir():
        raise ValueError("frozen run lacks its ordinary pages directory")
    files.remove(pages)
    files.extend(pages.iterdir())
    inventory = {}
    for path in sorted(files):
        if path.is_symlink() or not path.is_file():
            raise ValueError("unexpected non-regular file in discovery run")
        name = path.relative_to(directory).as_posix()
        if name != "manifest.json":
            inventory[name] = _hash(path.read_bytes())
    return inventory


def live(
    profile_path: Path, output_dir: Path, probes: Path | None = None, *, endpoints: dict[str, str] | None = None
) -> dict[str, Any]:
    """Query real providers, then freeze and materialize the result in a new directory."""
    source = _source()
    output = _new_directory(output_dir)
    frozen_profile = output / "profile.json"
    frozen_profile.write_bytes(profile_path.read_bytes())
    profile = load_profile(frozen_profile)
    (output / "pages").mkdir()
    when = _utc()
    selected = ENDPOINTS if endpoints is None else endpoints
    with ThreadPoolExecutor(max_workers=len(profile["providers"])) as workers:
        runs = [
            workers.submit(_capture_provider, provider, profile, output, selected[provider])
            for provider in profile["providers"]
        ]
        for run in runs:
            run.result()
    if probes:
        with (output / "diagnostic_dois.csv").open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("id", "doi"))
            writer.writerows(_read_probes(probes))
    summary = _materialize(output, output, profile)
    _save(
        output / "manifest.json",
        {
            "schema": _RUN,
            "mode": "live" if endpoints is None else "controlled_http",
            "started_utc": when,
            "finished_utc": _utc(),
            "source": source,
            "files": _inventory(output),
            "page_custody": "projected-metadata-only; original-response hashes are witnesses",
        },
    )
    return summary


def replay(frozen: Path, output_dir: Path) -> dict[str, Any]:
    """Verify an existing capture and regenerate its results without network access."""
    manifest_path = frozen / "manifest.json"
    if frozen.is_symlink() or manifest_path.is_symlink():
        raise ValueError("frozen runs and manifests must be ordinary paths")
    manifest = json.loads(manifest_path.read_bytes())
    if manifest["schema"] != _RUN or manifest["mode"] not in {"live", "controlled_http"}:
        raise ValueError("invalid frozen discovery manifest")
    if manifest["files"] != _inventory(frozen):
        raise ValueError("frozen artifact inventory or hash mismatch")
    profile = load_profile(frozen / "profile.json")
    destination = _new_directory(output_dir)
    summary = _materialize(frozen, destination, profile)
    matched = {name: _hash((destination / name).read_bytes()) == manifest["files"][name] for name in _OUTPUTS}
    _save(
        destination / "manifest.json",
        {
            "schema": _RUN,
            "mode": "replay",
            "parent_manifest": _hash(manifest_path.read_bytes()),
            "source": _source(),
            "matched": matched,
            "files": {name: _hash((destination / name).read_bytes()) for name in _OUTPUTS},
        },
    )
    if not all(matched.values()):
        raise ValueError("offline replay differs from frozen run")
    return summary


def main(argv: list[str] | None = None) -> int:
    """Dispatch a live search or an offline replay via explicit arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    retrieve = modes.add_parser("live")
    retrieve.add_argument("--profile", type=Path, required=True)
    retrieve.add_argument("--probes", type=Path)
    offline = modes.add_parser("replay")
    offline.add_argument("--frozen", type=Path, required=True)
    for mode in (retrieve, offline):
        mode.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.mode == "live":
            summary = live(args.profile, args.output_dir, args.probes)
        else:
            summary = replay(args.frozen, args.output_dir)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"discovery: {error}\n")
    print(_json(summary))
    return 0
