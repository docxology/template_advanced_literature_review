"""Regression tests for the standalone audit remediation issues."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from config import COMBINED_CORPUS_PATH, MANUSCRIPT_DIR
from config_loader import (
    default_config_path,
    load_kg_config,
    load_reproducibility_config,
    provider_config_root,
)
from literature.corpus import Corpus
from literature.models import Paper
from multi_phase.search import MultiPhaseSearchRunner

ROOT = Path(__file__).resolve().parents[1]


def test_canonical_manuscript_path_is_docs_manuscript():
    assert MANUSCRIPT_DIR == ROOT / "docs" / "manuscript"
    assert default_config_path() == ROOT / "docs" / "manuscript" / "config.yaml"
    assert default_config_path().is_file()


def test_local_config_loader_exports_kg_and_reproducibility_helpers(tmp_path: Path):
    path = tmp_path / "config.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "project_config": {
                    "knowledge_graph": {"max_papers": 3},
                    "llm_extraction": {"model": "m", "base_url": "http://localhost:11434"},
                    "reproducibility_assessment": {"low_score_threshold": 0.25},
                }
            }
        ),
        encoding="utf-8",
    )
    assert load_kg_config(path)["max_papers"] == 3
    assert load_kg_config(path)["llm_model"] == "m"
    assert load_reproducibility_config(path)["low_score_threshold"] == 0.25


def test_provider_config_root_shadows_docs_config_when_needed(tmp_path: Path):
    docs = tmp_path / "docs" / "manuscript"
    docs.mkdir(parents=True)
    config = docs / "config.yaml"
    config.write_text("project_config: {}\n", encoding="utf-8")
    with provider_config_root(tmp_path) as shadow:
        assert shadow != tmp_path
        assert (shadow / "manuscript" / "config.yaml").read_bytes() == config.read_bytes()
    assert not (tmp_path / "manuscript").exists()


def test_provider_config_root_keeps_top_level_layout(tmp_path: Path):
    manuscript = tmp_path / "manuscript"
    manuscript.mkdir()
    (manuscript / "config.yaml").write_text("project_config: {}\n", encoding="utf-8")
    with provider_config_root(tmp_path) as root:
        assert root == tmp_path


def test_runner_rejects_missing_config(tmp_path: Path):
    with pytest.raises(FileNotFoundError, match="Configuration file not found"):
        MultiPhaseSearchRunner(tmp_path / "missing.yaml", project_root=tmp_path)


@pytest.mark.parametrize(
    "script_name",
    [
        "02_meta_analysis_pipeline.py",
        "03_build_knowledge_graph.py",
        "06_fulltext_assessment.py",
        "07_literature_evaluation.py",
        "09_export_bibliography.py",
        "10_reproducibility_assessment.py",
    ],
)
def test_downstream_stage_defaults_use_combined_corpus(script_name: str, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(sys, "argv", [script_name])
    spec = importlib.util.spec_from_file_location(script_name.replace(".py", ""), ROOT / "scripts" / script_name)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    args = module.parse_args()
    assert Path(args.corpus) == ROOT / "output" / "data" / "combined_corpus.jsonl"
    assert COMBINED_CORPUS_PATH == ROOT / "output" / "data" / "combined_corpus.jsonl"


def test_replay_fixture_specific_non_first_phase_applies_queries(tmp_path: Path):
    config = {
        "project_config": {
            "search_phases": {
                "phase_1": {"name": "Broad", "queries": ["all papers"], "engines": {}},
                "phase_2": {
                    "name": "Focused",
                    "queries": ['"focused" AND "exoplanet"'],
                    "engines": {},
                    "deterministic_filters": {"min_year": 2020},
                },
            }
        }
    }
    config_path = tmp_path / "config.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    corpus_path = tmp_path / "corpus.jsonl"
    papers = [
        Paper(title="Focused exoplanet paper", abstract="A focused study", year=2022),
        Paper(title="Focused old paper", abstract="exoplanet context", year=2019),
        Paper(title="Unrelated paper", abstract="nothing", year=2022),
    ]
    Corpus(papers=papers).save(corpus_path)
    output_dir = tmp_path / "out"
    runner = MultiPhaseSearchRunner(config_path, output_dir=output_dir)
    runner.replay_fixture(corpus_path, specific_phase="phase_2")

    metadata = json.loads((output_dir / "phase_metadata.json").read_text(encoding="utf-8"))
    assert list(metadata["phases"]) == ["phase_2"]
    assert metadata["phases"]["phase_2"]["papers_discovered"] == 2
    assert metadata["phases"]["phase_2"]["papers_final"] == 1
    combined = [
        json.loads(line)
        for line in (output_dir / "combined_corpus.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert [row["title"] for row in combined] == ["Focused exoplanet paper"]


def test_default_metadata_analysis_total_matches_combined_corpus(tmp_path: Path):
    from template_literature_meta_analysis.analysis.pipeline_runner import run_meta_analysis_pipeline

    combined = ROOT / "output" / "data" / "combined_corpus.jsonl"
    unique_titles = {
        json.loads(line)["title"] for line in combined.read_text(encoding="utf-8").splitlines() if line.strip()
    }
    args = SimpleNamespace(
        corpus=str(combined),
        output_dir=str(tmp_path),
        n_topics=1,
        max_features=50,
        min_year=2000,
        seed=42,
    )
    with provider_config_root(ROOT) as provider_root:
        run_meta_analysis_pipeline(args, project_root=provider_root)
    stats = json.loads((tmp_path / "data" / "descriptive_stats.json").read_text(encoding="utf-8"))
    assert stats["descriptive_stats"]["total"] == len(unique_titles)


def test_injection_runs_with_docs_manuscript_layout(tmp_path: Path):
    project = tmp_path.resolve() / "templates" / "renamed_review"
    (project / "scripts").mkdir(parents=True)
    shutil.copy2(ROOT / "pyproject.toml", project / "pyproject.toml")
    for name in ("05_inject_variables.py", "_bootstrap.py"):
        shutil.copy2(ROOT / "scripts" / name, project / "scripts" / name)
    shutil.copytree(ROOT / "src", project / "src", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    docs_manuscript = project / "docs" / "manuscript"
    docs_manuscript.mkdir(parents=True)
    (docs_manuscript / "config.yaml").write_text("project_config:\n  search:\n    term: café\n", encoding="utf-8")
    section = docs_manuscript / "02e_methods_viz_injection.md"
    section.write_text("{{SEARCH_TERM}} and {{CAGR_PCT}}%.\n", encoding="utf-8")
    output = project / "output"
    data = output / "data"
    data.mkdir(parents=True)
    (data / "temporal_analysis.json").write_text(json.dumps({"cagr": 0.125}), encoding="utf-8")
    assert not (project / "manuscript").exists()

    completed = subprocess.run(
        [sys.executable, "-IB", str(project / "scripts" / "05_inject_variables.py"), "--project", project.name],
        cwd=project,
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert completed.returncode == 0, completed.stderr
    assert (output / "manuscript" / section.name).read_text(encoding="utf-8") == "café and 12.50%.\n"
    assert (data / "manuscript_variables.json").is_file()


def test_fixture_replay_and_stage_02_use_phase_filtered_defaults(tmp_path: Path):
    project = tmp_path.resolve() / "templates" / "renamed_review"
    (project / "docs" / "manuscript").mkdir(parents=True)
    for name in ("scripts", "src"):
        shutil.copytree(ROOT / name, project / name, ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    shutil.copy2(ROOT / "pyproject.toml", project / "pyproject.toml")
    (project / "docs" / "manuscript" / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "project_config": {
                    "search": {"term": "test", "engines": {}},
                    "search_phases": {
                        "phase_1": {
                            "name": "Foundation",
                            "queries": ["test"],
                            "engines": {},
                            "deterministic_filters": {"min_year": 2010},
                        }
                    },
                    "subfield_keywords": {"atmospheres": ["atmosphere"]},
                }
            }
        ),
        encoding="utf-8",
    )
    data = project / "output" / "data"
    data.mkdir(parents=True)
    Corpus(
        papers=[
            Paper(title="Old", abstract="old paper", year=2005),
            Paper(title="New one", abstract="new paper", year=2020),
            Paper(title="New two", abstract="new paper", year=2022),
        ]
    ).save(data / "corpus.jsonl")

    replay = subprocess.run(
        [sys.executable, "-IB", str(project / "scripts" / "01b_fixture_phase_replay.py")],
        cwd=project,
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert replay.returncode == 0, replay.stderr
    combined = [
        json.loads(line)
        for line in (data / "combined_corpus.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(combined) == 2

    analysis = subprocess.run(
        [sys.executable, "-IB", str(project / "scripts" / "02_meta_analysis_pipeline.py")],
        cwd=project,
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert analysis.returncode == 0, analysis.stderr
    stats = json.loads((data / "descriptive_stats.json").read_text(encoding="utf-8"))
    assert stats["descriptive_stats"]["total"] == len(combined)


@pytest.mark.parametrize(
    "script_name", ["02_meta_analysis_pipeline.py", "04_generate_figures.py", "09_export_bibliography.py"]
)
def test_separate_output_cannot_load_fixture_by_default(script_name: str, tmp_path: Path) -> None:
    output = tmp_path / "isolated"
    result = subprocess.run(
        [sys.executable, "-IB", str(ROOT / "scripts" / script_name), "--output-dir", str(output)],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 2
    assert "is required with a separate --output-dir" in result.stderr
    assert not output.exists()
