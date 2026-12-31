# AGENTS.md - template_advanced_literature_review

Advanced multi-phase literature-review pipeline exemplar with iterative search refinement, multi-phrase querying, deterministic plus optional LLM-based filtering, and cross-method validation. It demonstrates three configurable search phases (foundation, JWST-era, and molecular detection) over a tracked exoplanet-atmosphere evidence snapshot. The project is designed to be retargeted through `docs/manuscript/config.yaml`; derive corpus counts from generated evidence instead of copying them into prose.

## Ground Truth

| Surface | Source of truth |
| --- | --- |
| Search phases, terms, keywords, hypotheses, subfields | `docs/manuscript/config.yaml` under `project_config` |
| Multi-phase corpus data | `output/data/combined_corpus.jsonl` (tracked evidence snapshot) |
| Phase-aware retrieval/filtering | `src/literature/` and `src/multi_phase/` |
| Bibliometrics, text analytics, embeddings, topics | Declared provider `template_literature_meta_analysis.analysis` |
| Knowledge graph extraction and scoring | Declared provider `template_literature_meta_analysis.knowledge_graph` |
| Reproducibility assessment | Declared provider `template_literature_meta_analysis.reproducibility` |
| Figure styling and generation | Declared provider `template_literature_meta_analysis.visualization` |
| Multi-phase manuscript tokens and variables | `src/manuscript/variables/` and `scripts/05_inject_variables.py` |
| Offline deep-research replay | `src/deep_research/dispatch.py` and its tracked fixture |
| Full 11-stage pipeline orchestration | `scripts/01_multi_phase_search.py` through `scripts/11_fulltext_download.py` |
| Open follow-up scope | `TODO.md` |
| Live public roster/count facts | `../../../docs/_generated/active_projects.md` and `../../../docs/_generated/COUNTS.md` |

Generated `output/` files are regenerable; this canonical public exemplar tracks
its current evidence snapshot. Never hand-edit `output/manuscript/`,
`output/data/`, or `output/figures/`; edit `docs/manuscript/`, `src/`, `scripts/`,
or config and regenerate.

## Where To Look

| Task | Start here | Notes |
| --- | --- | --- |
| Retarget the review topic | `docs/manuscript/config.yaml` | Change phase definitions, queries, keywords, hypotheses, and subfields together. |
| Multi-phase search configuration | `src/multi_phase/AGENTS.md` | Phase-aware search with iterative refinement and filtering. |
| Literature engines | `src/literature/AGENTS.md` | Project-owned routing and sampling preserve phase policy. |
| Bibliometric or NLP metrics | [`Meta analysis`](https://github.com/docxology/template_literature_meta_analysis/blob/13745acaf0344dc5b1785dfaf5ee7415381f9652/src/analysis/AGENTS.md) | Shared implementation supplied by the declared Meta distribution. |
| Knowledge graph / LLM extraction | [`Meta knowledge graph`](https://github.com/docxology/template_literature_meta_analysis/blob/13745acaf0344dc5b1785dfaf5ee7415381f9652/src/knowledge_graph/AGENTS.md) | Optional, resumable, network/local-model gated provider. |
| Reproducibility scoring | [`Meta reproducibility`](https://github.com/docxology/template_literature_meta_analysis/blob/13745acaf0344dc5b1785dfaf5ee7415381f9652/src/reproducibility/AGENTS.md) | Shared workflow-graph assessment. |
| Figures and visualization | [`Meta visualization`](https://github.com/docxology/template_literature_meta_analysis/blob/13745acaf0344dc5b1785dfaf5ee7415381f9652/src/visualization/AGENTS.md) | Shared headless figure generation. |
| Multi-phase manuscript tokens | `src/manuscript/AGENTS.md` and `docs/manuscript/AGENTS.md` | Phase-aware variables from generated JSON outputs and config. |
| Project scripts (11-stage pipeline) | `scripts/AGENTS.md` | Orchestrators for stages 01-11; dependency order is explicit. |
| Tests | `tests/AGENTS.md` | Real data, temp files, multi-phase fixtures, no mocks. |
| Human docs | `README.md` | Project-local architecture, multi-phase specifics, testing. |

## Regeneration Order

The scripts import the namespaced `template_literature_meta_analysis` engine
declared in `pyproject.toml`. Its canonical implementation is in the sibling
Meta project's `src/`; Advanced owns its phase policy, retrieval adapters,
configuration and manuscript variables. Prepare the exact declared provider
before execution. Installed acceptance requires its admitted wheel; copying
Advanced's source tree alone does not supply that dependency. See
[`STANDALONE.md`](STANDALONE.md) for the installation boundary.

The default offline lane reads the committed synthetic corpus. For actual
exoplanet observations, follow the [evidence-map guide](docs/guides/exoplanet-evidence-map.md).
The legacy `01_multi_phase_search.py --live --output-dir PATH` requires a fresh
directory and writes its partial artifacts before returning a failed outcome.
Pass a screened corpus and an output directory explicitly to downstream stages
for any separate run. Stage 08 replays the synthetic demonstration.

Full-text download and reproducibility scoring are explicit network/LLM
enrichments. Run their dependency chain in this order, then reinject the
manuscript variables so the new evidence is visible:

```bash
PROJECT=projects/templates/template_advanced_literature_review
PYTHON="$PWD/$PROJECT/.venv/bin/python"
"$PYTHON" "$PROJECT/scripts/11_fulltext_download.py"
"$PYTHON" "$PROJECT/scripts/10_reproducibility_assessment.py"
"$PYTHON" "$PROJECT/scripts/05_inject_variables.py"
```

Stage 01 (`01_multi_phase_search.py`) replays the fixture by default; only explicit `--live` selects multi-phase network retrieval with iterative refinement. Stages 02–09 are the normal deterministic analysis path. Stages 11 and 10 are explicit network/full-text and reproducibility enrichments and must run in that order before rerunning stage 05 variable injection. Stage 01 writes per-phase corpora, `output/data/phase_metadata.json`, `output/data/cross_phase_analysis.json`, and `output/data/phase_artifact_manifest.json`. The cross-phase artifact reports membership, overlap, and configured citation sufficiency; its claim boundary explicitly excludes scientific support or causal inference. The manifest records the contributing phase set for each generated corpus/provenance artifact.

## Optional gap-filler search (Monid)

Prefer MCP connectors and direct retrieval API keys before Monid. The shared
gateway (`infrastructure/search/monid/`) fills web-search endpoint gaps with
wallet pricing — see
[`infrastructure/search/monid/PRICING.md`](https://github.com/docxology/template/blob/main/infrastructure/search/monid/PRICING.md).
This exemplar does not import Monid from `src/`; opt-in live use requires
`MONID_API_KEY`. Offline `deep_research` replay
(`scripts/08_deep_research_dispatch.py`) remains the default long-form path.

## Verification Commands

```bash
uv run python scripts/pipeline/stage_01_test.py --project templates/template_advanced_literature_review --project-only
uv run python scripts/audit/check_template_drift.py --strict --project templates/template_advanced_literature_review
uv run python scripts/docgen/exemplar_roster.py --check
uv run python scripts/audit/check_tracked_all.py
```

## Multi-Phase Architecture

The advanced template extends the single-term approach with:

- **Phase-based search strategy**: broad foundation (2010+) → JWST-focused work (2020+) → molecular-detection work (2015+), with overlaps preserved in provenance
- **Iterative filtering**: Each phase applies deterministic (year, venue, citation) and LLM-based (abstract content) filters
- **Cross-phase comparison**: Report phase membership, overlap and configured citation sufficiency; these checks do not establish scientific support or causal inference.
- **Enhanced variable extraction**: Phase-aware manuscript variables including per-phase statistics
- **Consolidated knowledge graph**: All phases contribute to unified RDF nanopublications

## Contracts

- Keep `src/` as project business logic. Scripts orchestrate I/O, config loading, logging, and stage sequencing only.
- Keep source modules standalone-friendly. Infrastructure imports are allowed only behind documented fallbacks or in script/orchestration glue.
- Keep tests real: no `unittest.mock`, `MagicMock`, `mocker.patch`, or call-count-only assertions.
- Keep stochastic analysis deterministic with explicit seeds (`42` unless a config field says otherwise).
- Treat the committed fixture as synthetic demonstration data. Do not turn fixture-derived exoplanet numbers into empirical claims.
- Link generated repo facts instead of copying counts or public rosters into prose.
- Preserve multi-phase provenance throughout the pipeline: each stage tracks which phase contributed which papers.

Decision memory and verifier hardening follow [`../../../docs/rules/memory_and_decision_records.md`](https://github.com/docxology/template/blob/main/docs/rules/memory_and_decision_records.md): use nearby `WHY:` comments only for surprising local choices, keep volatile counts generated, and add negative controls for verifier-like gates.

## Agent skill

A Hermes/agentskills.io-compatible skill for this exemplar lives at
[`.agents/skills/template-advanced-literature-review/SKILL.md`](.agents/skills/template-advanced-literature-review/SKILL.md).
Load it when working inside this template to get when-to-use guidance,
quick reference commands, and pitfalls.

# Publishing

- [Publishing guide](https://github.com/docxology/template/blob/main/docs/guides/publishing-guide.md) · [Publishing module reference](https://github.com/docxology/template/blob/main/infrastructure/publishing/README.md) · [Zenodo DOI strategy](https://github.com/docxology/template/blob/main/docs/guides/zenodo-doi-strategy.md) · [Archival targets](https://github.com/docxology/template/blob/main/docs/maintenance/archival-targets.md)
