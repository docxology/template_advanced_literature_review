# What exoplanet spectra can establish

This empirical review is a separate companion to the [evidence map](exoplanet-evidence-map.md).
The demonstration pipeline and its synthetic corpus remain unchanged.
The review covers observational spectroscopy, eclipse and phase measurements,
reanalyses, sensitivity tests and models tied to reported observations.
The search ended on 28 December 2026. The extended extraction is dated 29 December.

## Read the paper

- [PDF with visual introduction and appendices](../../output/exoplanets/rendered/paper.pdf)
- [HTML manuscript](../../output/exoplanets/rendered/index.html)
- [Offline claim reader](../../output/exoplanets/reader/claims.html)
- [Source decisions](../../output/exoplanets/reader/fulltext.html) and
  [core study reader](../../output/exoplanets/reader/index.html)
- [Archive index](../../output/exoplanets/rendered/archive-index.html)
- [BibTeX](../../output/exoplanets/rendered/all-references.bib),
  [RIS](../../output/exoplanets/rendered/all-references.ris) and
  [CSL JSON](../../output/exoplanets/rendered/all-references.csl.json)

Open the HTML files from a checkout or an extracted repository archive.
GitHub shows their source. The browser needs no server. Only links to
external publications require a connection.

## Follow a claim

Start with [coverage](../../output/exoplanets/reader/coverage.csv).
Search for a source number, a molecule or an instrument. Choose a group
to compare papers and reset before switching to an unrelated target.
In the [claim table](../../output/exoplanets/reader/claims.csv),
`record` joins a screening decision to the source summary. A suffix of
`-00` marks that summary. Additional rows have positive suffixes.
Summaries can cover multiple results and overlap the detailed entries.
Keep IDs with their edition. The original screening number stays stable,
while suffixes follow extraction order within each record.

Use `citation` to look up the reference, `url` and `locator` to find the
passage, and `qualification` to check conditions. A journal DOI can be paired
with a public preprint used for verification. S0019 corrects S1092.
The temperature profile must be interpreted on the corrected altitude scale.
Two STScI citations document program and visit identities. The
[archive bibliography](../../output/exoplanets/rendered/archive-reference-index.csv)
has its own identifiers and does not supply additional independent detections.

The categories distinguish reported measurements, constraints, null results,
model interpretations, method choices and systematic effects. A retrieval
depends on its priors and opacity model. A sensitivity test can establish
which signals could have been recovered. Neither automatically establishes
a molecular identification. Locators may refer to PDF pages, section numbers,
named paragraphs, figures or tables. Preserve units, interval conventions,
comparison models and null results when quoting the review.

## Reconcile observations

Use the [relationship table](../../output/exoplanets/reader/connections.csv).
`source_groups` lists memberships for a publication. Check the target,
instrument and observing dates in the individual entry before attributing
a specific result to a group. A single paper can use several datasets.

- Version pairs belong to one publication history.
- Same data marks reused measurements in the stated comparison.
- A shared subset leaves room for additional epochs, instruments or bands.
- Likely overlap requires exposure identifiers before pooling.
- Same date can involve different instruments observing the same transit.
- Distinct visits can belong to the same program. A derived analysis can
  also reuse published parameters without reprocessing exposures.

For example, compare S1190 and S1206 for the four WASP-76 b ESPRESSO
sequences. Separate the TNG observations before interpreting the velocity
difference. For LHS 1140, compare the program numbers and dates in the
[visit table](../manuscript/exoplanets/figures/visit-log.csv) with S2645,
S2648 and S2649. A program assignment cannot prove which exposures were
loaded. An unlinked record has unknown independence.

## Boundaries and reproducibility

The main text retains the original core study denominator. The
[screening table](../../output/exoplanets/reader/screening.csv) records earlier
decisions. The source register gives the newer dispositions and
[access gaps](../../output/exoplanets/reader/source-gaps.csv).
Use the [generated counts](../../output/exoplanets/audit/claims/counts.json)
to determine coverage. Counts refer to reports and recorded statements.
The extraction is a qualitative synthesis without completeness certification
for every scientific claim in each document. Selection limits, correlated
measurements and different definitions of significance preclude a pooled
detection rate. PDF hashes bind files where available. No third-party paper
collection, private working logs or credentials are distributed.

The [manuscript source](../manuscript/exoplanets/paper.md) and
[rebuild guide](../manuscript/exoplanets/README.md) cover the frozen edition.
The [verification guide](../verification.md) documents the tests.
Rebuilding demonstrates consistency with the frozen evidence, without
rerunning discovery or independently repeating the authors' reductions.

## Technical audit

[Corrections](../../output/exoplanets/audit/claims/corrections.csv) retain
the superseded wording alongside each changed summary field. For example,
S1440 distinguishes a stellar contamination threshold from the planetary
upper limit. S1136 identifies which of the observed nights contribute to
the adopted bound. S2520 preserves conflicting methane statistics within
the same publication.

[Source bindings](../../output/exoplanets/audit/claims/source-bindings.csv)
record the attempted PDF URL, acquisition time, curl exit code, page count,
PDF and text digests where captured, and the actual URLs supporting the
additional entries. A blank digest means the automated pass did not capture
a PDF. S0266 used HTML, S1189 used the alternate arXiv full text, and S2652,
S2663 and S2664 used indexed publisher texts. The empty prior-match field
means no comparable earlier digest was available. These five alternate
access paths differ from the five unresolved records in Appendix C.
S1092 uses the linked correction for the additional entries.

[Validation results](../../output/exoplanets/audit/claims/validation.json)
bind the paper, claim table and retrieval records. [Program 7073 evidence](../../output/exoplanets/audit/claims/program7073.json)
records the relevant visit rows and source digests. Use the visit table for
the observing schedule, and the primary paper for what the analysis reports.
