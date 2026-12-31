# Changelog

All notable changes to `template_advanced_literature_review` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Published an [observational review and companion evidence tables](docs/guides/exoplanet-claims.md)
  with source-level and claim-level views, shared observation comparisons,
  a combined bibliography, offline rendering inputs and integrity checks.

- Bounded exoplanet discovery profile, provider-page receipts, DOI probe
  diagnostics, and offline replay.
- Offline evidence reader with linked study and claim tables, searchable study
  filters, bibliography exports, and a population-bound search-flow figure.

### Fixed

- Ship `deep_research/fixtures/recorded_report.json` as package data so the
  default offline deep-research replay works from an installed wheel outside
  the source checkout.
- Retain LLM verdicts on first discovery without admitting rejected papers.
- Fail publication validation when the required figure registry is absent.
- Resolve contributor and backlog links from standalone checkouts.

- Count distinct citation targets across dependency phases and report reference
  coverage explicitly.
- Account for planned retrieval, retain partial query results, and require a
  fresh output directory for legacy live phase execution.
- Scope grouped instrument, hydrogen sulfide, and alkali queries to exoplanets.

## [0.2.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
