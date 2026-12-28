# Exoplanet atmospheres discovery protocol

Version 1.0.0 was frozen on 28 December 2026 UTC before discovery. The companion
[profile](exoplanet_discovery.json) declares each query concept and provider
budget. This exploratory evidence map asks which atmospheric properties
observations constrain, on which targets, and why interpretations disagree.
The unit of inclusion is a work. Repeat analyses of the same exposures retain
separate work IDs and share an observation identifier where verified.

## Scope and screening

The date window begins in 1995 for every phase and ends on the frozen UTC
cutoff. This includes early sodium and carbon monoxide work. Preserve submitted,
online and issue dates separately where reported. Treat the final year as
incomplete relative to provider indexing. Retrieve any language supported by
the indexes. Screen primary observational analyses and reanalyses with explicit
extrasolar target, instrument and measured observable. A complete scientific
extraction requires human-readable source text or a source locator sufficient
for the stated claim. Keep potentially eligible works awaiting access or
review as pending. Record a decision and its reason separately from the
retrieval report. Retain program designs, simulations, reviews and conference
abstracts as context when they inform methods or reference chaining. Exclude
Solar System observations and unrelated subject areas. Keep independently
characterized planetary-mass direct companions such as VHS 1256–1257 b in a
separately labeled stratum. A shared dataset does not establish independence.
Keep the review date, access depth, and version for each included claim.

Run the foundation, JWST and species phases with the same cutoff. Separate the
illustrative DMS/DMDS question from claims about biology. Use full compound
names and scope abbreviations to the target or larger query. Treat Na and K as
atoms. Reconcile explicit identifier aliases while preserving source
manifestations and every retrieval membership. Confirm dates, author order,
venue, identifiers and correction status against publisher or Crossref records
before using a result as evidence. Track supplementary citation searches
separately. Check diagnostic DOIs only after the discovery retrieval is frozen.
Report retrieval presence or absence for each provider and avoid treating the
diagnostic examples as an estimate of recall.

## Sources and translation

- [NASA ADS](https://github.com/adsabs/adsabs-dev-api) uses grouped
  title/abstract phrases, a year range, and relevance paging. It requires an
  authorized API token and records a skip when none is supplied. ADS year is
  coarser than the cutoff; verify publication dates at screening.
- [arXiv](https://info.arxiv.org/help/api/user-manual.html) uses grouped
  phrases across title and abstract in astrophysics, submitted-date bounds and
  relevance offsets. It contributes preprint manifestations with the versioned
  arXiv ID and deposited DOI where available. Allow at least three seconds
  between requests and retain bibliographic metadata without abstract text.
- [OpenAlex](https://help.openalex.org/api/authentication/) uses grouped
  search phrases and a publication-date filter. The first page fits anonymous
  use and caps the results even if a key is available. Its cross-index metadata
  includes DOI and native OpenAlex work ID where supplied.
- [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)
  uses an explicit relevance-ranked bibliographic query for each row. The
  translated value is a keyword string with no Boolean grouping guarantee.
  Publication-date filters and cursor paging are applied. Keep only deposited
  bibliographic fields and postpublication update metadata.
- [Semantic Scholar](https://www.semanticscholar.org/product/api) is deferred
  for this protocol. Its absence limits the coverage comparison.

This is a bounded relevance sample with explicit retrieval failures and caps.
Providers overlap and differ in indexing, ranking, metadata and temporal
coverage. Query-level statuses distinguish complete pagination, empty results,
caps, skips and failures. A successful request establishes retrieval. A paper
title, count or query match is insufficient to establish an atmospheric result.
Citations and interpretations are reviewed outside this retrieval step.

Reporting is guided by [PRISMA-S](https://doi.org/10.1186/s13643-020-01542-z)
and [PRISMA-ScR](https://doi.org/10.7326/M18-0850). This protocol records
planned searches, results and source failures. Independent duplicate screening,
exhaustive coverage and systematic-review compliance are outside its demonstrated
scope.

## Amendment history

Version 1.0.0 is the initial frozen plan. Record later changes with a new profile
version, reason and the affected reruns. Provider outages are run outcomes.

Version 1.1.0 explicitly requests descending relevance score from Crossref.
The first run's S07 relevance terms yielded irrelevant medical titles under
the default cursor order. In a separate post-freeze diagnostic on
28 December, adding `sort=score&order=desc` placed the K2-18 b MIRI
paper at rank four. Crossref ranking still admits off-topic work and says
nothing about eligible coverage. This amendment affects all Crossref queries.
Replay the unchanged 1.0.0 capture with its frozen profile. Use the amended
profile for new searches, and keep affected Crossref reruns separately labeled.

## Run and audit

From a prepared standalone checkout, pass a fresh directory whose parent
exists. The optional diagnostic CSV has `id` and `doi` columns. The live run
reads it after provider retrieval is collected.

```sh
.venv/bin/python -I -B scripts/_run_exoplanet_discovery.py live \
  --profile data/exoplanet_discovery.json \
  --output-dir "$RUN"
.venv/bin/python -I -B scripts/_run_exoplanet_discovery.py replay \
  --frozen "$RUN" --output-dir "$REPLAY"
```

Replay can run under a network-denial policy. Its manifest reports byte
agreement for the ranked source observations, candidate identities, identity
review log, retrieval receipts, probe report and summary. Keep the original
run immutable. Each projected page carries UTC request attempts, rank offset,
cursor, returned records, provider totals and the response byte count and
digest. Response bodies may contain abstracts or licensed metadata. Reacquire
from the provider when raw bytes are needed, subject to access and retention
terms. The projected metadata and original-body hashes are replay inputs and
custody witnesses respectively. They cannot verify a scientific result or
guarantee a provider will return the same page in a future search.

Inspect `status_counts` and the final receipt per query/provider before using
any candidate totals. Each record remains pending at the discovery boundary.
Query matches, ranking, deposited references and citation counts support
discovery. Record full-text assessments and claims in a separately reviewed
evidence ledger.
