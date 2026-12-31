"""Advanced Multi-Phase Literature Search with LLM Filtering.

Executes a multi-phase search strategy where each phase can build on
previous phases, apply both deterministic and LLM-based filters, and
maintain detailed phase metadata for analysis.

Usage:
    python 01_multi_phase_search.py [--config-path docs/manuscript/config.yaml]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import re
import tempfile
import time
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import yaml

from config_loader import _load_yaml
from literature.corpus import Corpus
from literature.models import Paper
from literature.search_runner import run_literature_search
from multi_phase.citations import normalize_reference, reference_aliases
from multi_phase.contracts import (
    build_cross_phase_conflict_report,
    validate_phase_artifact_manifest,
    validate_phase_boundaries,
)
from multi_phase.llm_filter import LLMFilterEngine
from multi_phase.models import PhasedPaper, PhaseMetadata
from multi_phase.retrieval import (
    ENGINE_NAMES,
    QueryReceipt,
    arxiv_query,
    count_query_outcomes,
    missing_engine_receipts,
    query_status,
    read_engine_receipts,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PHASE_ARTIFACT_MANIFEST_SCHEMA = "advanced-literature-review/phase-artifact-manifest/1"
CROSS_PHASE_ANALYSIS_SCHEMA = "advanced-literature-review/cross-phase-analysis/1"
PHASE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")

logger = logging.getLogger(__name__)


class MultiPhaseSearchRunner:
    """Main runner for multi-phase literature search."""

    def __init__(
        self,
        config_path: Path,
        *,
        project_root: Path = PROJECT_ROOT,
        output_dir: Path | None = None,
        config_source_bytes: bytes | None = None,
        engine_endpoints: dict[str, str] | None = None,
    ):
        """Initialize the multi-phase search runner from a config file.

        Args:
            config_path: Path to the YAML configuration file.
            project_root: Root directory of the project.
            output_dir: Directory for output data; defaults to
                ``project_root / "output" / "data"``.
            config_source_bytes: An already admitted copy of the YAML source.
            engine_endpoints: Explicit Meta client endpoint overrides for local HTTP tests.
        """
        self.config_path = config_path
        self.project_root = project_root.resolve()
        self.output_dir = output_dir.resolve() if output_dir is not None else self.project_root / "output" / "data"
        if config_source_bytes is None and not Path(config_path).is_file():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        config_bytes = config_source_bytes if config_source_bytes is not None else Path(config_path).read_bytes()
        self.config = _load_yaml(config_path, source_bytes=config_bytes)
        self.config_sha256 = hashlib.sha256(config_bytes).hexdigest()
        self.project_config = self.config.get("project_config", {})
        self.search_phases: dict[str, Any] = self.project_config.get("search_phases", {})
        self.llm_filters: dict[str, Any] = self.project_config.get("llm_filters", {})
        self.llm_phase_status: dict[str, str] = {}
        self.engine_endpoints = engine_endpoints or {}
        self.duplicate_resolution = self.project_config.get("phase_integration", {}).get(
            "duplicate_resolution", "keep_first"
        )
        if self.duplicate_resolution not in {"keep_first", "keep_last", "merge_metadata"}:
            raise ValueError("duplicate_resolution must be keep_first, keep_last, or merge_metadata")

        self.phase_metadata: dict[str, PhaseMetadata] = {}
        self.all_phased_papers: dict[str, PhasedPaper] = {}

        # Initialize LLM filter engine if filters are configured
        self.llm_engine: LLMFilterEngine | None = None
        if self.llm_filters:
            llm_config = self.project_config.get("llm_extraction", {})
            self.llm_engine = LLMFilterEngine(llm_config)

    def apply_deterministic_filters(self, papers: list[Paper], filters: dict[str, Any]) -> list[Paper]:
        """Apply deterministic filters to a list of papers."""
        filtered = list(papers)

        if "min_year" in filters:
            min_year = filters["min_year"]
            filtered = [p for p in filtered if p.year is None or p.year >= min_year]

        if "max_year" in filters:
            max_year = filters["max_year"]
            filtered = [p for p in filtered if p.year is None or p.year <= max_year]

        if "min_citation_count" in filters:
            min_citations = filters["min_citation_count"]
            filtered = [p for p in filtered if p.citation_count is None or p.citation_count >= min_citations]

        if "venue_patterns" in filters:
            venue_patterns = [p.lower() for p in filters["venue_patterns"]]

            def matches_venue(paper: Paper) -> bool:
                """Return True if the paper's venue matches any allowed pattern."""
                if not paper.venue:
                    return True  # No venue = keep (don't penalize missing data)
                venue_lower = paper.venue.lower()
                return any(pat in venue_lower for pat in venue_patterns)

            filtered = [p for p in filtered if matches_venue(p)]

        return filtered

    def apply_llm_filters(self, papers: list[Paper], phase_id: str) -> list[Paper]:
        """Apply LLM filters relevant to a specific phase."""
        if not self.llm_engine or not self.llm_filters:
            self.llm_phase_status[phase_id] = "skipped_provider_unavailable" if self.llm_filters else "not_configured"
            return papers

        filtered = []
        try:
            from tqdm import tqdm
        except ImportError:
            iterator = papers
        else:
            iterator = tqdm(papers, desc=f"LLM filtering {phase_id}")

        error_count = 0
        applied_count = 0
        for paper in iterator:
            keep_paper = True
            llm_results: dict[str, str] = {}

            for filter_id, filter_config in self.llm_filters.items():
                if phase_id not in filter_config.get("apply_to_phases", []):
                    continue

                result = self.llm_engine.apply_filter(paper, filter_config)
                llm_results[filter_id] = result
                applied_count += 1
                error_count += result == "error"

                # Check if this paper should be kept
                keep_values = filter_config.get("keep_values", [])
                keep_categories = filter_config.get("keep_categories", [])

                if keep_values and result not in keep_values:
                    keep_paper = False
                    break

                if keep_categories and result not in keep_categories:
                    keep_paper = False
                    break

            # Only retained papers may enter the cross-phase corpus.
            canonical_id = paper.canonical_id
            phased = self.all_phased_papers.get(canonical_id)
            if phased is None and keep_paper and llm_results:
                phased = PhasedPaper(paper=paper, discovered_in_phase=phase_id)
                self.all_phased_papers[canonical_id] = phased
            if phased is not None:
                phased.llm_filters_passed.update(llm_results)

            if keep_paper:
                filtered.append(paper)

        self.llm_phase_status[phase_id] = (
            "completed_with_errors" if error_count else ("completed" if applied_count else "not_applicable")
        )
        return filtered

    def _resolve_duplicate(self, first: Paper, second: Paper) -> Paper:
        """Resolve repeated canonical IDs according to the configured phase policy."""
        if first is second or self.duplicate_resolution == "keep_first":
            return first
        if self.duplicate_resolution == "keep_last":
            return second
        # Meta's record ranking uses numeric citation counts. Coerce unknown
        # values only for that comparison and keep the retrieved values intact.
        first_ranked = replace(first, citation_count=0) if first.citation_count is None else first
        second_ranked = replace(second, citation_count=0) if second.citation_count is None else second
        if Corpus(papers=[first_ranked, second_ranked]).papers[0] is first_ranked:
            preferred, other = first, second
        else:
            preferred, other = second, first
        return replace(
            preferred,
            abstract=preferred.abstract or other.abstract,
            authors=preferred.authors or other.authors,
            year=preferred.year if preferred.year is not None else other.year,
            doi=preferred.doi or other.doi,
            pmid=preferred.pmid or other.pmid,
            arxiv_id=preferred.arxiv_id or other.arxiv_id,
            s2_id=preferred.s2_id or other.s2_id,
            openalex_id=preferred.openalex_id or other.openalex_id,
            venue=preferred.venue or other.venue,
            citation_count=preferred.citation_count if preferred.citation_count is not None else other.citation_count,
            references=list(dict.fromkeys([*(preferred.references or []), *(other.references or [])])),
            publication_date=preferred.publication_date or other.publication_date,
            keywords=list(dict.fromkeys([*preferred.keywords, *other.keywords])),
        )

    def _deduplicate_papers(self, papers: list[Paper]) -> list[Paper]:
        """Preserve first-seen work order and resolve repeated canonical IDs."""
        unique_papers: dict[str, Paper] = {}
        for paper in papers:
            canonical_id = paper.canonical_id
            first = unique_papers.get(canonical_id)
            unique_papers[canonical_id] = paper if first is None else self._resolve_duplicate(first, paper)
        return list(unique_papers.values())

    def _record_phase_papers(self, papers: list[Paper], phase_id: str) -> None:
        """Merge retained papers into the cross-phase provenance registry."""
        for paper in papers:
            canonical_id = paper.canonical_id
            if canonical_id not in self.all_phased_papers:
                self.all_phased_papers[canonical_id] = PhasedPaper(
                    paper=paper,
                    discovered_in_phase=phase_id,
                )
                continue
            phased = self.all_phased_papers[canonical_id]
            phased.paper = self._resolve_duplicate(phased.paper, paper)
            if phase_id not in phased.phases_found_in:
                phased.phases_found_in.append(phase_id)

    def _execute_query(
        self,
        phase_id: str,
        index: int,
        query: str,
        max_results: int,
        planned_queries: dict[str, str],
    ) -> tuple[list[Paper], QueryReceipt]:
        """Dispatch a single query and reconcile its fresh provider reports."""
        receipt: QueryReceipt = {
            "query": query,
            "query_index": index,
            "attempted": False,
            "status": "skipped",
            "detail": "",
            "provider_report": None,
            "engines": missing_engine_receipts(planned_queries),
        }
        if not planned_queries:
            receipt["detail"] = "no engines enabled"
            return [], receipt

        destination = self.output_dir / "queries" / phase_id / str(index)
        expected_corpus = destination / "data" / "corpus.jsonl"
        report_path = expected_corpus.with_name("retrieval_report.json")
        papers: list[Paper] = []
        try:
            destination.mkdir(parents=True, exist_ok=False)
            config = deepcopy(self.config)
            config["project_config"].setdefault("search", {}).update(
                query=query,
                max_results=max_results,
                resume=False,
                clear_corpus=True,
                engines={engine: engine in planned_queries for engine in ENGINE_NAMES},
                arxiv_queries=[planned_queries["arxiv"]] if "arxiv" in planned_queries else [],
            )
            with tempfile.TemporaryDirectory(dir=destination, prefix=".query-config-") as directory:
                config_path = Path(directory) / "config.yaml"
                config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
                flags = {
                    f"skip_{'s2' if engine == 'semantic_scholar' else engine}": engine not in planned_queries
                    for engine in ENGINE_NAMES
                }
                args = argparse.Namespace(
                    config=str(config_path),
                    query=query,
                    max_results=max_results,
                    start_year=None,
                    resume=False,
                    clear_corpus=True,
                    output_dir=str(destination),
                    **flags,
                )
                receipt["attempted"] = True
                corpus_path = run_literature_search(args, project_root=self.project_root, **self.engine_endpoints)
                if corpus_path.resolve() != expected_corpus or not expected_corpus.is_file():
                    raise ValueError("Provider did not produce a fresh query corpus inside the run directory")
                papers = Corpus.load(expected_corpus).papers
                receipt["engines"] = read_engine_receipts(report_path, query, max_results, planned_queries, len(papers))
                receipt["status"] = query_status(receipt["engines"])
                if report_path.is_file():
                    receipt["provider_report"] = report_path.relative_to(self.output_dir).as_posix()
        except (OSError, RuntimeError, TypeError, ValueError, yaml.YAMLError) as exc:
            receipt["status"] = "failed"
            receipt["detail"] = type(exc).__name__
            logger.error("Phase %s query %d failed: %s", phase_id, index + 1, type(exc).__name__)
        return papers, receipt

    def execute_phase(self, phase_id: str, phase_config: dict[str, Any]) -> list[Paper]:
        """Execute a single search phase using the existing search infrastructure."""
        if not PHASE_ID.fullmatch(phase_id):
            raise ValueError("Invalid phase ID")
        logger.info(f"=== Starting phase: {phase_id} ===")

        metadata = PhaseMetadata(
            phase_id=phase_id,
            name=phase_config.get("name", phase_id),
            description=phase_config.get("description", ""),
            start_time=time.time(),
            depends_on=phase_config.get("depends_on", []),
        )

        queries = phase_config.get("queries", [])
        max_results_per_query = phase_config.get("max_results_per_query", 500)
        engines_config = phase_config.get("engines", {})

        metadata.queries_planned = list(queries)
        all_papers: list[Paper] = []
        arxiv_overrides = phase_config.get("arxiv_query_overrides", {})
        for index, query in enumerate(queries):
            planned_queries = {engine: query for engine in ENGINE_NAMES if engines_config.get(engine) is True}
            if "arxiv" in planned_queries:
                planned_queries["arxiv"] = arxiv_overrides.get(query) or arxiv_query(query)
            papers, receipt = self._execute_query(phase_id, index, query, max_results_per_query, planned_queries)
            all_papers.extend(papers)
            metadata.query_receipts.append(receipt)
            if receipt["attempted"]:
                metadata.queries_executed.append(query)
        metadata.query_outcomes = count_query_outcomes(metadata.query_receipts)
        metadata.retrieval_complete = bool(queries) and metadata.query_outcomes.keys() <= {"empty", "succeeded"}

        # Deduplicate within phase
        unique_papers = self._deduplicate_papers(all_papers)

        metadata.papers_discovered = len(unique_papers)
        logger.info(f"Phase {phase_id}: {len(unique_papers)} unique papers discovered")

        # Apply deterministic filters
        deterministic_filters = phase_config.get("deterministic_filters", {})
        if deterministic_filters:
            filtered_papers = self.apply_deterministic_filters(unique_papers, deterministic_filters)
            metadata.deterministic_filters_applied = deterministic_filters
            metadata.papers_after_deterministic_filters = len(filtered_papers)
            logger.info(f"Phase {phase_id}: {len(filtered_papers)} papers after deterministic filters")
        else:
            filtered_papers = unique_papers
            metadata.papers_after_deterministic_filters = len(filtered_papers)

        # Apply LLM filters
        llm_filtered_papers = self.apply_llm_filters(filtered_papers, phase_id)
        metadata.papers_after_llm_filters = len(llm_filtered_papers)
        metadata.llm_filter_status = self.llm_phase_status.get(phase_id, "not_configured")

        # Track papers
        self._record_phase_papers(llm_filtered_papers, phase_id)

        metadata.papers_final = len(llm_filtered_papers)
        metadata.end_time = time.time()
        self.phase_metadata[phase_id] = metadata

        logger.info(
            f"Phase {phase_id} completed: {len(llm_filtered_papers)} final papers "
            f"({metadata.end_time - metadata.start_time:.1f}s)"
        )
        return llm_filtered_papers

    def validate_cross_phase_citations(self) -> dict[str, Any]:
        """Validate citation relationships between phases."""
        validation_config = self.project_config.get("phase_integration", {}).get("citation_validation", {})
        if not validation_config.get("enabled", False):
            return {}

        min_citations = validation_config.get("min_cross_phase_citations", 2)

        phase_papers: dict[str, set[str]] = {}
        for cid, phased in self.all_phased_papers.items():
            for phase_id in phased.phases_found_in:
                if phase_id not in phase_papers:
                    phase_papers[phase_id] = set()
                phase_papers[phase_id].add(cid)

        validation_results: dict[str, Any] = {}
        aliases = reference_aliases(self.all_phased_papers)

        for phase_id in self.search_phases:
            if phase_id not in phase_papers:
                continue

            phase_config = self.search_phases[phase_id]
            depends_on = phase_config.get("depends_on", [])

            if not depends_on:
                continue

            citing_papers = 0
            total_papers = len(phase_papers[phase_id])
            papers_without_sufficient_citations: list[str] = []
            papers_missing_references: list[str] = []
            targets_by_paper: dict[str, list[str]] = {}
            unresolved_references: dict[str, list[str]] = {}
            prior_ids = set().union(*(phase_papers.get(dependency, set()) for dependency in depends_on))

            for cid in sorted(phase_papers[phase_id]):
                paper = self.all_phased_papers[cid].paper
                references = {
                    normalize_reference(reference) for reference in paper.references or [] if reference.strip()
                }
                if not references:
                    papers_missing_references.append(cid)
                unmatched = sorted(references - aliases.keys())
                if unmatched:
                    unresolved_references[cid] = unmatched
                targets = prior_ids.intersection(aliases[reference] for reference in references if reference in aliases)
                targets.discard(cid)
                targets_by_paper[cid] = sorted(targets)

                if len(targets) >= min_citations:
                    citing_papers += 1
                else:
                    papers_without_sufficient_citations.append(cid)

            validation_results[phase_id] = {
                "total_papers": total_papers,
                "papers_with_sufficient_citations": citing_papers,
                "papers_without_sufficient_citations": papers_without_sufficient_citations,
                "papers_without_recorded_references": papers_missing_references,
                "distinct_prior_targets_by_paper": targets_by_paper,
                "unresolved_or_out_of_corpus_references": unresolved_references,
                "reference_scope": "recorded reference identifiers only; absent lists leave citation coverage unknown",
                "citation_rate": citing_papers / total_papers if total_papers > 0 else 0,
                "min_required_citations": min_citations,
                "depends_on": depends_on,
            }

        return validation_results

    def build_cross_phase_analysis(self, citation_validation: dict[str, Any]) -> dict[str, Any]:
        """Build deterministic cross-phase evidence without overstating causality.

        The search stage can establish corpus membership, overlap, and configured
        citation relationships. It cannot establish that a hypothesis is true;
        claim-level scoring belongs to the knowledge-graph stage. Keeping that
        boundary explicit prevents a citation-structure diagnostic from being
        rendered as scientific support.
        """
        phase_ids = list(self.phase_metadata) or list(self.search_phases)
        phase_membership = {
            phase_id: {
                "paper_count": sum(
                    1 for phased in self.all_phased_papers.values() if phase_id in phased.phases_found_in
                ),
                "paper_ids": sorted(
                    cid for cid, phased in self.all_phased_papers.items() if phase_id in phased.phases_found_in
                ),
            }
            for phase_id in phase_ids
        }
        configured = bool(citation_validation)
        citation_status = "not_configured"
        if configured:
            citation_status = (
                "pass"
                if all(result["papers_without_sufficient_citations"] == [] for result in citation_validation.values())
                else "review"
            )
        configured_assertions = self.project_config.get("cross_phase_assertions")
        conflict_validation = build_cross_phase_conflict_report(configured_assertions, phase_ids)
        return {
            "schema_version": CROSS_PHASE_ANALYSIS_SCHEMA,
            "analysis_scope": [
                "phase membership",
                "cross-phase overlap",
                "configured citation sufficiency",
            ],
            "claim_boundary": (
                "Citation structure and phase overlap are provenance diagnostics; "
                "they do not establish scientific support, replication, or causality."
            ),
            "phase_order": phase_ids,
            "phase_membership": phase_membership,
            "phase_overlap": self._calculate_phase_overlap(),
            "citation_validation": {
                "status": citation_status,
                "results": citation_validation,
            },
            "conflict_validation": conflict_validation,
            "hypothesis_scoring": {
                "status": "pending_knowledge_graph",
                "artifact": "hypothesis_scores.json",
                "claim_boundary": (
                    "The knowledge-graph stage may attach configured hypothesis "
                    "scores after assertion extraction; no score is inferred here."
                ),
            },
        }

    def _calculate_phase_overlap(self) -> dict[str, Any]:
        """Calculate overlap statistics between phases."""
        phase_sets: dict[str, set[str]] = {}
        for cid, phased in self.all_phased_papers.items():
            for phase_id in phased.phases_found_in:
                if phase_id not in phase_sets:
                    phase_sets[phase_id] = set()
                phase_sets[phase_id].add(cid)

        overlap_matrix: dict[str, Any] = {}
        for phase1 in phase_sets:
            overlap_matrix[phase1] = {}
            for phase2 in phase_sets:
                if phase1 != phase2:
                    intersection = len(phase_sets[phase1] & phase_sets[phase2])
                    union = len(phase_sets[phase1] | phase_sets[phase2])
                    jaccard = intersection / union if union > 0 else 0
                    overlap_matrix[phase1][phase2] = {
                        "intersection": intersection,
                        "jaccard_similarity": jaccard,
                    }

        return overlap_matrix

    def validate_phase_configuration(self) -> dict[str, Any]:
        """Validate phase IDs, dependency order, queries, and year bounds."""
        phase_ids = list(self.search_phases)
        known = set(phase_ids)
        issues: list[dict[str, str]] = []
        for index, (phase_id, raw_config) in enumerate(self.search_phases.items()):
            config = raw_config if isinstance(raw_config, dict) else {}
            if not isinstance(phase_id, str) or not PHASE_ID.fullmatch(phase_id):
                issues.append(
                    {
                        "phase": str(phase_id),
                        "code": "unsafe_phase_id",
                        "message": "phase ID must be a safe path component",
                    }
                )
            if "queries" not in config:
                issues.append({"phase": phase_id, "code": "missing_queries", "message": "phase has no queries"})
            engines = config.get("engines", {})
            if not isinstance(engines, dict) or any(
                engine not in ENGINE_NAMES or type(enabled) is not bool for engine, enabled in engines.items()
            ):
                issues.append({"phase": phase_id, "code": "invalid_engines", "message": "invalid Meta engine toggles"})
            max_results = config.get("max_results_per_query", 500)
            if type(max_results) is not int or max_results < 1:
                issues.append(
                    {
                        "phase": phase_id,
                        "code": "invalid_result_limit",
                        "message": "result limit must be a positive integer",
                    }
                )
            arxiv_overrides = config.get("arxiv_query_overrides", {})
            planned_queries = config.get("queries")
            if not isinstance(arxiv_overrides, dict) or any(
                not isinstance(planned_queries, list)
                or query not in planned_queries
                or not isinstance(value, str)
                or not value.strip()
                for query, value in arxiv_overrides.items()
            ):
                issues.append(
                    {
                        "phase": phase_id,
                        "code": "invalid_arxiv_overrides",
                        "message": "override must name a planned query",
                    }
                )
            dependencies = config.get("depends_on", [])
            if not isinstance(dependencies, list):
                dependencies = [dependencies]
            for dependency in dependencies:
                if dependency not in known:
                    issues.append(
                        {
                            "phase": phase_id,
                            "code": "unknown_dependency",
                            "message": f"depends_on references unknown phase {dependency!r}",
                        }
                    )
                elif dependency == phase_id:
                    issues.append(
                        {"phase": phase_id, "code": "self_dependency", "message": "phase cannot depend on itself"}
                    )
                elif phase_ids.index(dependency) >= index:
                    issues.append(
                        {
                            "phase": phase_id,
                            "code": "dependency_order",
                            "message": f"dependency {dependency!r} must be declared before this phase",
                        }
                    )
        issues.extend(validate_phase_boundaries(self.search_phases))
        return {
            "schema_version": "advanced-literature-review/phase-validation/1",
            "status": "pass" if not issues else "fail",
            "phase_order": phase_ids,
            "issues": issues,
        }

    def _ensure_valid_phase_configuration(self) -> dict[str, Any]:
        """Return the phase validation report or fail before any search work."""
        report = self.validate_phase_configuration()
        if report["status"] != "pass":
            raise ValueError(f"Invalid phase configuration: {report['issues']}")
        return report

    def _write_phase_artifact_manifest(
        self,
        output_dir: Path,
        *,
        phase_ids: list[str],
        execution_mode: str,
    ) -> None:
        """Record which phases contributed to every phase-level artifact."""
        all_phases = list(phase_ids)
        artifacts = [
            {
                "path": f"{phase_id}_corpus.jsonl",
                "phases": [phase_id],
                "paper_count": sum(
                    1 for phased in self.all_phased_papers.values() if phase_id in phased.phases_found_in
                ),
            }
            for phase_id in phase_ids
        ]
        artifacts.extend(
            [
                {
                    "path": "combined_corpus.jsonl",
                    "phases": all_phases,
                    "paper_count": len(self.all_phased_papers),
                },
                {"path": "phase_metadata.json", "phases": all_phases},
                {"path": "phase_validation_report.json", "phases": all_phases},
                {"path": "cross_phase_analysis.json", "phases": all_phases},
            ]
        )
        if execution_mode == "live":
            for phase_id in phase_ids:
                for receipt in self.phase_metadata[phase_id].query_receipts:
                    if receipt["provider_report"] is None:
                        continue
                    report_path = Path(receipt["provider_report"])
                    for filename in ("retrieval_report.json", "retrieval_run_manifest.json", "corpus.jsonl"):
                        companion = report_path.with_name(filename)
                        if (output_dir / companion).is_file():
                            artifacts.append({"path": companion.as_posix(), "phases": [phase_id]})
        for artifact in artifacts:
            artifact_path = output_dir / str(artifact["path"])
            if not artifact_path.is_file():
                raise ValueError(f"phase artifact is missing before manifest write: {artifact_path}")
            artifact["sha256"] = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
            artifact["size_bytes"] = artifact_path.stat().st_size
        provenance: list[dict[str, str]] = []
        for artifact in artifacts:
            phases = artifact.get("phases")
            if not isinstance(phases, list):
                continue
            for phase_id in phases:
                provenance.append(
                    {
                        "phase": str(phase_id),
                        "artifact": str(artifact["path"]),
                        "producer": "MultiPhaseSearchRunner",
                        "source": execution_mode,
                        "producer_revision": "working-tree",
                    }
                )
        manifest = {
            "schema_version": PHASE_ARTIFACT_MANIFEST_SCHEMA,
            "execution_mode": execution_mode,
            "config_sha256": self.config_sha256,
            "phase_order": all_phases,
            "artifacts": artifacts,
            "provenance": provenance,
        }
        manifest_issues = validate_phase_artifact_manifest(manifest, artifact_root=output_dir)
        if manifest_issues:
            raise ValueError(f"Invalid phase artifact manifest: {manifest_issues}")
        (output_dir / "phase_artifact_manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    def run(self, specific_phase: str | None = None) -> bool:
        """Run live in a fresh directory and report retrieval status for the selection."""
        phase_validation = self._ensure_valid_phase_configuration()
        if specific_phase:
            if specific_phase not in self.search_phases:
                raise ValueError(f"Phase '{specific_phase}' not found in configuration")
            phases_to_run = [specific_phase]
        else:
            phases_to_run = list(self.search_phases.keys())

        output_dir = self.output_dir
        output_dir.mkdir(parents=True, exist_ok=False)
        self.phase_metadata.clear()
        self.all_phased_papers.clear()
        self.llm_phase_status.clear()

        for phase_id in phases_to_run:
            phase_config = self.search_phases[phase_id]
            self.execute_phase(phase_id, phase_config)

        # Validate cross-phase relationships
        citation_validation = self.validate_cross_phase_citations()
        cross_phase_analysis = self.build_cross_phase_analysis(citation_validation)

        # Save phase-specific corpora
        for phase_id in phases_to_run:
            phase_papers = [
                phased.paper for phased in self.all_phased_papers.values() if phase_id in phased.phases_found_in
            ]
            phase_corpus = Corpus(papers=phase_papers)
            phase_path = output_dir / f"{phase_id}_corpus.jsonl"
            phase_corpus.save(phase_path)
            logger.info(f"Saved {len(phase_papers)} papers to {phase_path}")

        # Save combined corpus
        all_paper_list = [phased.paper for phased in self.all_phased_papers.values()]
        combined_corpus = Corpus(papers=all_paper_list)
        combined_path = output_dir / "combined_corpus.jsonl"
        combined_corpus.save(combined_path)
        logger.info(f"Saved {len(all_paper_list)} total papers to {combined_path}")

        # Save phase metadata
        selection_complete = bool(phases_to_run) and all(
            self.phase_metadata[phase_id].retrieval_complete for phase_id in phases_to_run
        )
        metadata_summary = {
            "phase_validation": phase_validation,
            "retrieval_complete": selection_complete and phases_to_run == list(self.search_phases),
            "selected_phases_complete": selection_complete,
            "phases": {pid: asdict(meta) for pid, meta in self.phase_metadata.items()},
            "citation_validation": citation_validation,
            "conflict_validation": cross_phase_analysis["conflict_validation"],
            "total_papers": len(all_paper_list),
            "total_unique_papers": len(self.all_phased_papers),
            "phase_overlap": self._calculate_phase_overlap(),
        }

        metadata_path = output_dir / "phase_metadata.json"
        with open(metadata_path, "w") as f:
            json.dump(metadata_summary, f, indent=2)
        (output_dir / "phase_validation_report.json").write_text(
            json.dumps(phase_validation, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        (output_dir / "cross_phase_analysis.json").write_text(
            json.dumps(cross_phase_analysis, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        self._write_phase_artifact_manifest(output_dir, phase_ids=phases_to_run, execution_mode="live")
        logger.info(f"Saved phase metadata to {metadata_path}")

        # Print summary
        print("\n=== Multi-Phase Search Summary ===")
        for phase_id, meta in self.phase_metadata.items():
            print(
                f"  {phase_id}: {meta.papers_discovered} discovered → "
                f"{meta.papers_after_deterministic_filters} after deterministic → "
                f"{meta.papers_final} final"
            )
        print(f"  Total unique papers: {len(all_paper_list)}")
        print(f"  Combined corpus: {combined_path}")
        return selection_complete

    def replay_fixture(self, corpus_path: Path, specific_phase: str | None = None) -> None:
        """Build phase artifacts from the committed corpus without network access.

        The public exemplar keeps a deterministic corpus snapshot so the normal
        pipeline can exercise phase-aware provenance without depending on live
        providers.  Phase one is the broad control set; later phases retain
        papers whose title or abstract contains at least one configured query
        term.  The replay intentionally records zeroed timing fields so the
        resulting artifacts are stable across runs.
        """
        phase_validation = self._ensure_valid_phase_configuration()
        corpus = Corpus.load(corpus_path)
        self.phase_metadata.clear()
        self.all_phased_papers.clear()

        if specific_phase is not None and specific_phase not in self.search_phases:
            raise ValueError(f"Phase '{specific_phase}' not found in configuration")
        configured_phase_order = list(self.search_phases)
        phases = [
            (phase_id, phase_config)
            for phase_id, phase_config in self.search_phases.items()
            if specific_phase is None or phase_id == specific_phase
        ]
        for phase_id, phase_config in phases:
            queries = [str(query) for query in phase_config.get("queries", [])]
            if configured_phase_order.index(phase_id) == 0:
                selected = list(corpus.papers)
            else:
                terms = _fixture_terms(queries)
                selected = [
                    paper
                    for paper in corpus.papers
                    if any(term in f"{paper.title} {paper.abstract}".lower() for term in terms)
                ]
                if not selected:
                    # An empty phase is valid, but keeping the phase metadata
                    # explicit makes downstream variable extraction complete.
                    selected = []

            filtered = self.apply_deterministic_filters(selected, phase_config.get("deterministic_filters", {}))
            self._record_phase_papers(filtered, phase_id)
            self.phase_metadata[phase_id] = PhaseMetadata(
                phase_id=phase_id,
                name=phase_config.get("name", phase_id),
                description=phase_config.get("description", ""),
                start_time=0.0,
                end_time=0.0,
                queries_executed=queries,
                papers_discovered=len(selected),
                papers_after_deterministic_filters=len(filtered),
                papers_after_llm_filters=len(filtered),
                papers_final=len(filtered),
                deterministic_filters_applied=phase_config.get("deterministic_filters", {}),
                llm_filter_status="skipped_fixture_replay",
                depends_on=phase_config.get("depends_on", []),
            )

        output_dir = self.output_dir
        manifest_path = output_dir / "phase_artifact_manifest.json"
        if manifest_path.is_file():
            prior_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if prior_manifest.get("execution_mode") != "fixture":
                raise ValueError("Fixture replay cannot overwrite a run produced in a different execution mode")
        output_dir.mkdir(parents=True, exist_ok=True)
        phase_sets = {
            phase_id: [phased.paper for phased in self.all_phased_papers.values() if phase_id in phased.phases_found_in]
            for phase_id in self.phase_metadata
        }
        for phase_id, papers in phase_sets.items():
            Corpus(papers=papers).save(output_dir / f"{phase_id}_corpus.jsonl")

        combined = [phased.paper for phased in self.all_phased_papers.values()]
        Corpus(papers=combined).save(output_dir / "combined_corpus.jsonl")
        citation_validation = self.validate_cross_phase_citations()
        cross_phase_analysis = self.build_cross_phase_analysis(citation_validation)
        metadata_summary = {
            "replay_mode": "fixture",
            "source_corpus": corpus_path.name,
            "phase_validation": phase_validation,
            "phases": {phase_id: asdict(meta) for phase_id, meta in self.phase_metadata.items()},
            "citation_validation": citation_validation,
            "conflict_validation": cross_phase_analysis["conflict_validation"],
            "total_papers": len(combined),
            "total_unique_papers": len(self.all_phased_papers),
            "phase_overlap": self._calculate_phase_overlap(),
        }
        (output_dir / "phase_metadata.json").write_text(
            json.dumps(metadata_summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        (output_dir / "phase_validation_report.json").write_text(
            json.dumps(phase_validation, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        (output_dir / "cross_phase_analysis.json").write_text(
            json.dumps(cross_phase_analysis, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        self._write_phase_artifact_manifest(output_dir, phase_ids=list(self.phase_metadata), execution_mode="fixture")


def _fixture_terms(queries: list[str]) -> list[str]:
    """Extract stable, meaningful terms from configured fixture queries."""
    stop_words = {
        "and",
        "or",
        "the",
        "with",
        "from",
        "into",
        "data",
        "study",
        "studies",
        "paper",
        "papers",
    }
    terms: set[str] = set()
    for query in queries:
        normalized = query.lower().replace('"', " ").replace("(", " ").replace(")", " ")
        for token in normalized.split():
            token = token.strip(".,:;[]{}")
            if len(token) >= 4 and token not in stop_words:
                terms.add(token)
    return sorted(terms)


def main() -> None:  # pragma: no cover - exercised through the thin CLI script
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Multi-phase literature search")
    parser.add_argument(
        "--config-path",
        type=Path,
        default=PROJECT_ROOT / "docs" / "manuscript" / "config.yaml",
        help="Path to configuration file",
    )
    parser.add_argument("--phase", type=str, help="Run only a specific phase")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Output directory for results (must be a new path when using --live)",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Opt into live retrieval; the default replays the committed offline fixture",
    )
    parser.add_argument(
        "--fixture-corpus",
        type=Path,
        default=PROJECT_ROOT / "output" / "data" / "corpus.jsonl",
        help="Fixture corpus used by the offline default",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if args.live:
        if args.output_dir is None:
            parser.error("--live requires --output-dir pointing to a fresh path")
        runner = MultiPhaseSearchRunner(args.config_path, output_dir=args.output_dir)
        if not runner.run(specific_phase=args.phase):
            parser.exit(1, "Live retrieval was incomplete; inspect the phase metadata and provider reports.\n")
    else:
        if not args.fixture_corpus.is_file():
            parser.error(f"offline fixture corpus not found: {args.fixture_corpus}")
        runner = MultiPhaseSearchRunner(args.config_path, output_dir=args.output_dir)
        runner.replay_fixture(args.fixture_corpus, specific_phase=args.phase)


if __name__ == "__main__":
    main()
