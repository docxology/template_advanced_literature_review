# Tests — Agent Directives

Exercise the advanced exemplar's project-owned phase/configuration behavior with
real data structures, temporary files, and local HTTP servers. Do not use
`unittest.mock`, `MagicMock`, `mocker.patch`, or call-count-only assertions.

Keep tests hermetic: no external search engine or LLM access. Assertions should
prove filtering boundaries, phase provenance, cross-phase relationships,
configuration validation, and output-path containment.

The project-local 90% coverage gate measures the Advanced-owned modules
(`src/multi_phase/`, `src/literature/`, `src/manuscript/`, `src/deep_research/`,
and the `src/config*.py` modules). The declared provider packages are covered by
the Meta project's own complete suite.

Provider custody tests admit the actual selected source checkout or genuine Meta
0.2.0 installed distribution separately. Installed origin, METADATA, RECORD and
public Python bytes must agree. A disposable exact provider copy must first pass
admission, then reject a real checkout-identity or installed-file tamper; no
provider API or numerical kernel is substituted. Complete standalone acceptance
still requires actual locked wheels outside the monorepo source tree.
