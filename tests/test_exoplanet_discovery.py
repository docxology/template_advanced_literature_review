"""Metadata discovery integration controls with real HTTP and offline replay."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import pytest
from pytest_httpserver import HTTPServer

from multi_phase.discovery import _candidate_rows, live, load_profile, main, replay
from multi_phase.discovery_providers import normalize_doi, project_page, query_parameters

_PROFILE_PATH = Path(__file__).resolve().parents[1] / "data" / "exoplanet_discovery.json"
_DOI = "10.1000/target-paper"
_ATOM = """
<feed xmlns="http://www.w3.org/2005/Atom"
 xmlns:open="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom">
 <open:totalResults>1</open:totalResults>
 <entry><id>http://arxiv.org/abs/2301.00001v2</id><title>A planet's spectrum</title>
 <author><name>A. Observer</name></author><published>2023-01-05T00:00:00Z</published>
 <updated>2023-01-14T00:00:00Z</updated><arxiv:doi>10.1000/TARGET-PAPER</arxiv:doi>
 <arxiv:journal_ref>Journal 7</arxiv:journal_ref><summary>Never redistribute this field</summary></entry>
</feed>
"""


def _profile(tmp_path: Path, providers: dict[str, dict[str, int]], queries: int = 1) -> Path:
    data = json.loads(_PROFILE_PATH.read_bytes())
    data["providers"] = providers
    data["queries"] = data["queries"][:queries]
    profile = tmp_path / "profile.json"
    profile.write_text(json.dumps(data), encoding="utf-8")
    return profile


def _crossref_page(total: int, cursor: str | None, *items: dict[str, Any]) -> dict[str, Any]:
    return {"message": {"total-results": total, "next-cursor": cursor, "items": items}}


def _paper(doi: str, title: str) -> dict[str, Any]:
    return {
        "DOI": doi,
        "title": [title],
        "author": [{"given": "A.", "family": "Observer"}, {"name": "JWST Team"}],
        "type": "journal-article",
        "container-title": ["Journal"],
        "published": {"date-parts": [[2023, 3]]},
        "published-online": {"date-parts": [[2022, 11, 9]]},
        "published-print": {"date-parts": [[2023]]},
        "abstract": "Never redistribute this field",
    }


def _event_file(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_provider_queries_are_grouped_and_bounded() -> None:
    profile = load_profile(_PROFILE_PATH)
    jwst = profile["queries"][7]
    ads = query_parameters("ads", jwst, profile, 2, None)
    assert ads["start"] == 10
    assert ads["q"] == (
        '((title:"TRAPPIST-1 b" OR abs:"TRAPPIST-1 b") OR (title:"TRAPPIST-1 c" OR abs:"TRAPPIST-1 c") '
        'OR (title:"TRAPPIST-1b" OR abs:"TRAPPIST-1b") OR (title:"TRAPPIST-1c" OR abs:"TRAPPIST-1c")) '
        'AND ((title:"eclipse" OR abs:"eclipse") OR (title:"emission" OR abs:"emission") '
        'OR (title:"phase curve" OR abs:"phase curve")) AND year:[1995 TO 2026]'
    )
    arxiv = query_parameters("arxiv", jwst, profile, 2, None)
    assert arxiv["start"] == 10
    assert 'ti:"TRAPPIST-1 b" OR abs:"TRAPPIST-1 b"' in str(arxiv["search_query"])
    assert "submittedDate:[199501010000 TO 202612282359]" in str(arxiv["search_query"])
    alex = query_parameters("openalex", jwst, profile, 1, None)
    assert (
        alex["search"]
        == '("TRAPPIST-1 b" OR "TRAPPIST-1 c" OR "TRAPPIST-1b" OR "TRAPPIST-1c") AND ("eclipse" OR "emission" OR "phase curve")'
    )
    assert alex["filter"] == "from_publication_date:1995-01-01,to_publication_date:2026-12-28"
    crossref = query_parameters("crossref", jwst, profile, 2, "opaque cursor")
    assert crossref["rows"] == 10 and crossref["cursor"] == "opaque cursor"
    assert crossref["sort"] == "score" and crossref["order"] == "desc"
    assert "1995-01-01" in str(crossref["filter"])
    del profile["providers"]["crossref"]["sort"]
    assert "sort" not in query_parameters("crossref", jwst, profile, 2, "opaque cursor")


def test_capture_replay_and_duplicate_version_audit(httpserver: HTTPServer, tmp_path: Path) -> None:
    profile_path = _profile(
        tmp_path,
        {"crossref": {"page_size": 1, "pages": 2}, "arxiv": {"page_size": 1, "pages": 1}},
    )
    plan = load_profile(profile_path)
    q = plan["queries"][0]
    first = _paper(_DOI.upper(), "A planet's spectrum")
    second = _paper("10.1000/another", "Another planet's spectrum")
    crossref = httpserver.url_for("/crossref")
    arxiv = httpserver.url_for("/arxiv")
    httpserver.expect_request(
        "/crossref", query_string=urlencode(query_parameters("crossref", q, plan, 1, None))
    ).respond_with_json(_crossref_page(2, "second", first))
    httpserver.expect_request(
        "/crossref", query_string=urlencode(query_parameters("crossref", q, plan, 2, "second"))
    ).respond_with_json(_crossref_page(2, "unused", second))
    httpserver.expect_request(
        "/arxiv", query_string=urlencode(query_parameters("arxiv", q, plan, 1, None))
    ).respond_with_data(_ATOM, mimetype="application/atom+xml")
    probes = tmp_path / "diagnostics.csv"
    probes.write_text("id,doi,note\nP1,https://doi.org/10.1000/TARGET-PAPER,external\nP2,10.1000/miss,external\n")
    output = tmp_path / "live"
    summary = live(profile_path, output, probes, endpoints={"crossref": crossref, "arxiv": arxiv})
    assert summary["record_count"] == 3
    assert summary["candidate_count"] == 2
    assert summary["all_queries_uncapped_and_successful"]
    assert summary["diagnostic_dois_with_observed_match"] == 1
    assert "P1,10.1000/target-paper,crossref|arxiv,F01,F01" in (output / "probe_results.csv").read_text()
    records = _event_file(output / "source_observations.jsonl")
    assert [row["rank"] for row in records if row["provider"] == "crossref"] == [1, 2]
    identity = _event_file(output / "identity_review.jsonl")
    assert any(row["reason"] == "arxiv_reported_doi_and_matching_title" for row in identity)
    assert "Never redistribute" not in (output / "pages" / "arxiv-F01-1.json").read_text()
    assert "Never redistribute" not in (output / "pages" / "crossref-F01-1.json").read_text()
    candidates = {row["work_id"]: row for row in _event_file(output / "candidates.jsonl")}
    assert candidates[f"doi:{_DOI}"]["authors"] == ["A. Observer", "JWST Team"]
    assert len(candidates[f"doi:{_DOI}"]["versions"]) == 2
    with pytest.raises(FileExistsError):
        live(profile_path, output, endpoints={})
    replay_dir = tmp_path / "replay"
    assert replay(output, replay_dir) == summary
    assert all(json.loads((replay_dir / "manifest.json").read_bytes())["matched"].values())
    damaged = tmp_path / "copy"
    shutil.copytree(output, damaged)
    (damaged / "pages" / "crossref-F01-2.json").unlink()
    with pytest.raises(ValueError, match="inventory or hash mismatch"):
        replay(damaged, tmp_path / "damaged")
    (output / "candidates.jsonl").write_text("altered")
    with pytest.raises(SystemExit) as raised:
        main(["replay", "--frozen", str(output), "--output-dir", str(tmp_path / "rejected")])
    assert raised.value.code == 2


def test_distinguish_http_failure_no_hits_and_relevance_cap(httpserver: HTTPServer, tmp_path: Path) -> None:
    profile_path = _profile(
        tmp_path, {"crossref": {"page_size": 1, "pages": 1}, "openalex": {"page_size": 1, "pages": 1}}, queries=2
    )
    plan = load_profile(profile_path)
    first, second = plan["queries"]
    for provider, query, endpoint, response, code, headers in (
        ("crossref", first, "/crossref", _crossref_page(0, None), 200, {}),
        ("crossref", second, "/crossref", {"rate": "throttled"}, 429, {"Retry-After": "3600"}),
        (
            "openalex",
            first,
            "/openalex",
            {
                "meta": {"count": 5},
                "results": [
                    {
                        "id": "https://openalex.org/W35",
                        "title": "A real-looking test title",
                        "type": "article",
                        "is_retracted": True,
                    }
                ],
            },
            200,
            {},
        ),
        ("openalex", second, "/openalex", {"invalid": "schema"}, 200, {}),
    ):
        httpserver.expect_request(
            endpoint, query_string=urlencode(query_parameters(provider, query, plan, 1, None))
        ).respond_with_json(response, status=code, headers=headers)
    target = tmp_path / "capture"
    summary = live(
        profile_path,
        target,
        endpoints={
            "crossref": httpserver.url_for("/crossref"),
            "openalex": httpserver.url_for("/openalex"),
        },
    )
    assert summary["status_counts"] == {
        "crossref/empty": 1,
        "crossref/failed": 1,
        "openalex/capped": 1,
        "openalex/failed": 1,
    }
    assert not summary["all_queries_uncapped_and_successful"]
    receipts = _event_file(target / "retrieval_receipts.jsonl")
    throttled = next(row for row in receipts if row["reason"] == "retry_after_exceeds_run_budget")
    assert len(throttled["attempts"]) == 1
    assert throttled["attempts"][0]["retry_after_seconds"] == 3600
    assert any(row["reason"] == "malformed_provider_payload" for row in receipts)
    assert _event_file(target / "source_observations.jsonl")[0]["is_retracted"] is True


def test_identity_conflicts_are_visible() -> None:
    def observation(provider: str, native_id: str, title: str, doi: str | None = _DOI) -> dict[str, Any]:
        return {
            "provider": provider,
            "native_id": native_id,
            "title": title,
            "doi": doi,
            "authors": ["A. Observer"],
            "document_type": "article",
            "query_id": "F01",
            "phase": "foundation",
            "page": 1,
            "rank": 1,
        }

    candidates, audit = _candidate_rows(
        [
            observation("arxiv", "2301.00001v1", "A preprint"),
            observation("arxiv", "2301.00001v2", "A preprint"),
            observation("openalex", "W1", "Unrelated title"),
            observation("crossref", _DOI, "Published title"),
            observation("openalex", "W2", "No DOI", None),
        ]
    )
    assert len(candidates) == 4
    assert [entry["reason"] for entry in audit].count("doi_title_collision") == 2
    assert [entry["reason"] for entry in audit].count("arxiv_reported_doi_unconfirmed") == 2
    assert normalize_doi("doi: 10.1000/UPPER") == "10.1000/upper"
    assert normalize_doi("not a DOI") is None
    assert (
        project_page("ads", b'{"response":{"numFound":1,"docs":[{"bibcode":"example","title":["title"]}]}}').total == 1
    )


@pytest.mark.parametrize(
    "key,value",
    [
        ("schema", "unknown"),
        ("cutoff_utc", "9999-01-01"),
        ("from_year", 2027),
        ("providers", {"unknown": {"page_size": 1, "pages": 1}}),
        ("providers", {"openalex": {"page_size": 1, "pages": 2}}),
        ("queries", []),
    ],
)
def test_invalid_profiles_are_rejected(tmp_path: Path, key: str, value: Any) -> None:
    profile = json.loads(_PROFILE_PATH.read_bytes())
    profile[key] = value
    fn = tmp_path / "invalid.json"
    fn.write_text(json.dumps(profile), encoding="utf-8")
    with pytest.raises(ValueError):
        load_profile(fn)


def test_pages_reject_fixture_and_skip_later_denied_requests(httpserver: HTTPServer, tmp_path: Path) -> None:
    profile = _profile(tmp_path, {"crossref": {"page_size": 1, "pages": 1}}, queries=3)
    plan = load_profile(profile)
    first, second, _ = plan["queries"]
    httpserver.expect_request(
        "/crossref", query_string=urlencode(query_parameters("crossref", first, plan, 1, None))
    ).respond_with_json(_crossref_page(1, None, _paper("10.5555/fixture", "Synthetic example")))
    httpserver.expect_request(
        "/crossref", query_string=urlencode(query_parameters("crossref", second, plan, 1, None))
    ).respond_with_json({"message": "forbidden"}, status=403)
    capture_dir = tmp_path / "capture"
    summary = live(profile, capture_dir, endpoints={"crossref": httpserver.url_for("/crossref")})
    assert summary["record_count"] == 0
    assert summary["status_counts"] == {"crossref/failed": 2, "crossref/skipped": 1}
    malformed, forbidden, skipped = _event_file(capture_dir / "retrieval_receipts.jsonl")
    assert malformed["reason"] == "malformed_provider_payload"
    assert forbidden["attempts"][0]["http_status"] == 403
    assert skipped["reason"] == "provider_http_403" and skipped["attempts"] == []


def test_resume_page_requires_advancing_cursor(httpserver: HTTPServer, tmp_path: Path) -> None:
    profile = _profile(tmp_path, {"crossref": {"page_size": 1, "pages": 3}})
    plan = load_profile(profile)
    query = plan["queries"][0]
    for number, cursor_in, doi in ((1, None, "10.1000/one"), (2, "cursor", "10.1000/two")):
        httpserver.expect_request(
            "/crossref", query_string=urlencode(query_parameters("crossref", query, plan, number, cursor_in))
        ).respond_with_json(_crossref_page(10, "cursor", _paper(doi, "An exoplanet article")))
    capture_dir = tmp_path / "capture"
    summary = live(profile, capture_dir, endpoints={"crossref": httpserver.url_for("/crossref")})
    assert summary["record_count"] == 2
    assert summary["status_counts"] == {"crossref/continue": 1, "crossref/failed": 1}
    assert _event_file(capture_dir / "retrieval_receipts.jsonl")[1]["reason"] == "incomplete_provider_pagination"


def test_ads_without_token_uses_explicit_skip_and_cli_replays(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ADS_API_TOKEN", raising=False)
    monkeypatch.delenv("NASA_ADS_TOKEN", raising=False)
    profile = _profile(tmp_path, {"ads": {"page_size": 1, "pages": 1}})
    run = tmp_path / "capture"
    replayed = tmp_path / "replay"
    assert main(["live", "--profile", str(profile), "--output-dir", str(run)]) == 0
    receipts = _event_file(run / "retrieval_receipts.jsonl")
    assert len(receipts) == 1
    assert receipts[0]["reason"] == "ads_token_absent"
    assert receipts[0]["status"] == "skipped"
    assert main(["replay", "--frozen", str(run), "--output-dir", str(replayed)]) == 0
    marker = replayed / "manifest.json"
    manifest = json.loads(marker.read_bytes())
    assert all(manifest["matched"].values())
    (run / "extra-dir").mkdir()
    with pytest.raises(ValueError, match="non-regular"):
        replay(run, tmp_path / "refused")


@pytest.mark.parametrize(
    "field,change",
    [
        ("id", "../escape"),
        ("phase", "fiction"),
        ("targets", []),
        ("targets", ['"bad phrase']),
        ("topics", 7),
        ("crossref", ""),
    ],
)
def test_unsafe_queries_are_rejected(tmp_path: Path, field: str, change: Any) -> None:
    path = _profile(tmp_path, {"crossref": {"page_size": 1, "pages": 1}})
    data = json.loads(path.read_bytes())
    data["queries"][0][field] = change
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        load_profile(path)


def test_page_total_cannot_be_lower_than_returned_records(httpserver: HTTPServer, tmp_path: Path) -> None:
    profile = _profile(tmp_path, {"crossref": {"page_size": 1, "pages": 1}})
    plan = load_profile(profile)
    httpserver.expect_request(
        "/crossref", query_string=urlencode(query_parameters("crossref", plan["queries"][0], plan, 1, None))
    ).respond_with_json(_crossref_page(0, None, _paper(_DOI, "An exoplanet article")))
    capture = tmp_path / "capture"
    summary = live(profile, capture, endpoints={"crossref": httpserver.url_for("/crossref")})
    assert summary["status_counts"] == {"crossref/failed": 1}
    assert not summary["all_queries_uncapped_and_successful"]
