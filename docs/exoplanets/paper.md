---
title: "What exoplanet spectra can establish"
subtitle: "Observational evidence across atmospheric regimes and instruments"
date: "29 December 2026"
lang: en-US
papersize: letter
fontsize: 11pt
geometry:
  - margin=0.86in
colorlinks: true
linkcolor: NavyBlue
urlcolor: NavyBlue
citecolor: NavyBlue
link-citations: true
figureTitle: Figure
tableTitle: Table
figPrefix: Figure
tblPrefix: Table
eqnPrefix: Equation
secPrefix: Section
linkReferences: true
abstract: |
  Spectra can identify absorbers, constrain heat transport or test atmospheric loss, but interpretation depends on geometry, stellar contamination and data reduction. We mapped **87 claims from 85 primary studies of 37 targets** through 28 December 2026. Screening 3,064 records added 32 of those studies. A further review of 530 records linked **467 source summaries** to specific passages. We extracted **1478 additional entries from 467 of those records**, separating measurements, model comparisons and sensitivity tests. Two reductions of a single HD 189733 b transit disagreed on the sign of the inferred radius change. Two GJ 1214 b searches with eight transits each likely shared seven observing epochs. Both fell short of robust molecular detection. For HD 209458 b, adding optical and near-infrared data reduced an apparent metallicity disagreement between two retrieval approaches. We identify which conclusions persist under changes of model, wavelength and observing epoch. The selection does not support population frequencies.
---

# Introduction {#sec:introduction}

The term *atmospheric detection* can refer to a spectral band, a change in broadband brightness or a preference between fitted models. Those are different evidence objects. A resolved molecular band can identify an absorber. A wavelength-independent transit spectrum can exclude some clear-atmosphere models while leaving several atmospheric and surface scenarios open. A detected eclipse establishes that the occulted component contributed flux at the observed wavelengths. Atmospheric thermal transport requires additional information, such as a phase curve or a consistent multi-band physical model. A review should keep the observable, the inference and its alternatives visible together.

We ask three questions. **Which observations constrain an atmospheric property? Which assumptions connect those observations to the published conclusion? Which papers reuse the same observations?** The units are a versioned work, an observed dataset group and a proposition linked to a primary source passage. The selection procedure in @sec:methods makes the evidence legible from a general introduction through technical comparisons and down to individual DOI, figure or table locators.

The James Webb Space Telescope (JWST) adds near-infrared spectroscopy from NIRSpec and NIRISS and mid-infrared coverage from MIRI. The reviewed set spans optical alkalis, molecular bands in the near and mid-infrared, upper-atmosphere escape, high-resolution Doppler spectroscopy, emission and phase curves, and resolved companions. We include positive results and well-bounded nondetections, with dedicated treatment of close-in rocky planets and observational disagreements. We retain the NASA Exoplanet Archive catalogue as a bibliographic reference population with its own coverage rules. That inventory and cross-index discovery serve different purposes. The electronic evidence table provides the exact source locators.

# Observational interpretation {#sec:measurements}

![In transmission, the spectrum changes because light from the host star traverses the planet’s limb. Eclipse spectroscopy isolates the flux that disappears when the planet is occulted. A phase curve follows flux across orbital phase. A resolved spectrum separates the companion from the host in angle. Original schematics, with geometry and apparent sizes exaggerated.](figures/observing-geometries.svg){#fig:geometry width=95%}

@fig:geometry shows why a constraint derived in one geometry cannot be generalized to the whole planet. A transit primarily probes the terminator. An eclipse measures the projected dayside. A phase curve constrains longitudinal brightness contrasts through a projection that also depends on viewing geometry, and direct spectroscopy often resolves clouds and chemistry in young, self-luminous objects at much larger separations. The spectral region and instrumental sensitivity determine which opacities can enter an inference.

**Transmission.** Let \(F_{\mathrm{in}}(\lambda)\) and \(F_{\mathrm{out}}(\lambda)\) represent appropriately normalized in-transit and out-of-transit fluxes at wavelength \(\lambda\). In the uniform-disk approximation, the fractional depth is

$$
\delta_{\mathrm{tr}}(\lambda)=1-\frac{F_{\mathrm{in}}(\lambda)}{F_{\mathrm{out}}(\lambda)}
\;\simeq\;\frac{R_{\mathrm{eff}}^{2}(\lambda)}{R_{\star}^{2}}.
$$ {#eq:depth}

A real inference accounts for limb darkening, time-dependent instrument response and surface heterogeneity. The effective radius \(R_{\mathrm{eff}}(\lambda)\) absorbs the dependence of slant optical depth on wavelength. In a hydrostatic, locally isothermal gas, the pressure scale height and the approximate transit-depth contrast between two channels are

$$
H=\frac{k_{\mathrm{B}}T}{\mu m_{\mathrm{u}}g},\qquad
\Delta\delta_{\mathrm{tr}}\simeq\frac{2R_{\mathrm{p}}\,\Delta R_{\mathrm{eff}}}{R_{\star}^{2}}
\quad (|\Delta R_{\mathrm{eff}}|\ll R_{\mathrm{p}}).
$$ {#eq:scale}

Here \(\mu\) is the mean particle mass in atomic mass units, \(m_{\mathrm{u}}\) the atomic mass unit, and \(g\) the local acceleration. [@eq:scale] explains why a muted feature can indicate a small scale height, high aerosols, a low absorber abundance or an observing limit. It cannot identify which mechanism applies without broader information. Stellar contamination can alter the contrast at a similar scale to the planetary feature, as illustrated by the TRAPPIST-1 b transmission data [@work-75cbb12d384b98; @work-e6c4c7f91152d4].

**Thermal and reflected light.** Let \(F_{\mathrm{p}}\) and \(F_{\star}\) be the planetary and stellar contributions at the same wavelength. For an idealized secondary eclipse, the depth normalized to the out-of-eclipse system flux is

$$
\delta_{\mathrm{occ}}(\lambda)
=\frac{F_{\mathrm{p}}(\lambda)}{F_{\star}(\lambda)+F_{\mathrm{p}}(\lambda)}
\;\simeq\;\frac{F_{\mathrm{p}}(\lambda)}{F_{\star}(\lambda)}
\quad (F_{\mathrm{p}}\ll F_{\star}).
$$ {#eq:eclipse}

As illustrated by [@eq:eclipse], eclipse depth provides a flux ratio. A brightness temperature is the temperature of the adopted blackbody intensity corresponding to the measured flux ratio and geometry. It is wavelength dependent. It can reflect different optical depths and should not be read as a unique surface temperature. Temperature contrast across an orbit helps discriminate efficient transport from weak transport. A Bond albedo derived from thermal emission also depends on the spectral extrapolation and energy balance. For example, the GJ 1214 b phase-curve analysis assumed negligible internal luminosity relative to irradiation when inferring a relatively reflective planet [@work-d9023197f2c2af; @work-f1610a16f019ac].

# Search, screening and provenance {#sec:methods}

## Eligibility and records

Eligible science records are primary analyses or reanalyses of observed spectra, photometric phase curves or significances with explicit atmospheric relevance, together with useful upper limits and tested nondetections. Host-star studies enter only when their data affect an extrasolar atmospheric inference. We identify directly imaged planetary-mass companions separately where the formation channel or mass boundary is uncertain. An observation program description, laboratory opacity study or atmosphere-only simulation may inform interpretation without contributing another astronomical dataset. A preprint can enter after its identity, exact version and claim are checked. Within the core, a published manifestation replaces the bibliographic record for the same work when the relationship is verifiable, while the exact text used for a claim remains recorded.

Each core claim links a citable work, its studied manifestation, one or more dataset groups, a target, instrument and geometry, and a locator in the primary paper. It carries a result type, original reported value or bound when relevant, units and uncertainty, and alternatives. The timeline uses the online publication date when recorded, with the issue date as a fallback. For the preprint-only work it uses the initial submission year. Evidence reported in a publisher abstract is labeled as such. Figures and source locators use stable identifiers. The electronic bibliography retains full author order and group authorship.

## Discovery and coverage

The search window starts in 1995, before the earliest retained observational case. The original and expanded discovery runs combine complementary retrieval from Crossref, arXiv and OpenAlex. The expansion uses additional topic and date partitions and a separately queried NASA Exoplanet Archive Atmospheric Spectroscopy bibliographic inventory. We record actual pages, metadata counts, source statuses and truncation. We queried the archive service on 28 December 2026 at 19:07 UTC and bound the captured table by its retrieval timestamp and content digest [@work-45ff30287136d1]. The archive inventory covers spectra and some photometry deposited in that catalogue. It includes multiple studies of some targets and stops short of a field-wide bibliography. For example, the 2002 HD 209458 b sodium paper in the review is earlier than the first bibcode in this snapshot. Standalone DOI resolution, forward or backward citation checks, and targeted follow-up source review are distinguished from discovery. We follow reporting items from PRISMA-S and PRISMA-ScR where applicable [@work-351babd0890d51; @work-4d28ea0fd8e9b9].

The NASA catalogue census reconciled to **1,898 spectrum-file rows**, **517 distinct bibcodes** and **293 named targets** [@work-060319f3dabdd1]. The final expansion collected 2,948 metadata observations and 2,165 distinct DOI strings. Of 70 planned provider/query pairs, 53 reached their page cap, 1 completed within budget, and 16 ADS pairs were skipped because no API token was available. Across discovery runs there were exact DOI matches for 14 of 18 preselected diagnostic works. The merged scholarly candidate set contains 3,122 provisional identities after the documented identifier reconciliation, plus 18 works assessed through supplementary inputs. Of the 85 reviewed observational works, 42 have conservative archive matches. The other 43 either lacked a concordant match or required additional identifier evidence. Absence of a match is not evidence of absence from the archive. The initial ledger held 3,142 entries. We screened the 3,064 unresolved entries, including two previously flagged for follow-up. The new screen assigned 1,486 exclusions, 604 contextual records, 718 candidates for further source review, 209 uncertain records and 13 alternate identifiers. The remaining 34 entries led to 32 newly synthesized studies after two duplicate pairs were reconciled. Across the full ledger, 3,140 provisional identities now have a first-pass assessment. OpenAlex, Crossref, Europe PMC and arXiv supplied matching metadata for 3,064 incoming records and indexed abstract text for 2,177. Registry presence confirms metadata availability only. The supplement includes the complete 517-bibcode archive inventory, including direct resolver links. Archive file rows, bibcodes, scholarly identities and reviewed works are reported separately.

The coverage in @fig:coverage has two distinct denominators. We normalized DOI spelling and preserved provider keys. Explicitly supported arXiv-to-journal aliases are reconciled. Provider versions that lack enough information for a safe match remain visible in the retrieval index as provisional identities. A curated study can be present in the archive, discovery providers, both or only a documented supplement. A maximum result window, dated indexing, corrections or heterogeneous instrument terminology can prevent retrieval. Current coverage diagnostics cannot establish absolute recall. The review retains the broader candidate catalogue and its separate status classes.

![Search and screening populations through the declared UTC cutoff. The left panel reports NASA Exoplanet Archive file rows by its observation-type labels. The right panel compares provisional identities, records examined a second time, observational leads within that subset, and primary works in the synthesis. The last bar includes earlier studies. These populations overlap and cannot be summed. Named dataset groups and source claims are separate quantities. Exact definitions, overlaps and denominators are in the companion data.](figures/coverage.svg){#fig:coverage width=95%}

## Second-round screening

We retained the original record identifiers through screening. Reviewers grouped titles by subject, study design and likelihood of reporting a measurement. The screen used bibliographic fields, explicit row decisions and rules for recurring classes of unrelated records. We searched available abstract indexes for topic and review terminology. A missing title or ambiguous atmospheric application warranted further assessment. We retained the original title, decision, reason, source link, registry match and topic labels in the electronic screening table. Topic labels indicate mentions, including negations and prior work.

We prioritized studies that distinguish atmospheric absorption from stellar contamination, compare independent observations with repeated reductions, or constrain a different observable on a previously reviewed planet. For those studies we checked version-specific abstracts or article sections and preserved the source locator. This step defined the core study set. First-pass classification alone cannot support a measurement claim.

### What survives a closer look?

We re-examined the 718 candidates and 209 uncertain records using available abstracts, source summaries and publication identifiers. Of these 927 records, 503 describe possible observational studies, 227 provide context, 123 may repeat another publication and 47 fall outside scope. At that stage 27 remained uncertain.

We then examined all 503 leads and 27 uncertain records. We traced candidate results to the body of a paper, thesis, conference report or other complete research contribution. When available, we checked data descriptions, figures and tables against the authors’ interpretation. Appendix B summarizes the reports. Appendix D separates additional measurements, limits, interpretations and tests of the analysis. A qualifying result can concern an instrument, a retrieval, a simulation tied to observations or an upper limit. We retained the version used, a locator and a specific qualification. An abstract, a meeting listing or another paper citing the same finding could not independently substantiate a measurement.

The first extraction yielded **467 records with source-located findings**. A further 47 records provide context, 4 repeat other reports, 7 were excluded and 5 lacked verifiable full text. Appendix B includes a linked bibliography of findings. Its S numbers identify the incoming records throughout this paper. Appendix C identifies the source gaps. The reader preserves the earlier screening text for comparison. The new extraction preserves the outcome, tested alternative, uncertainty or threshold where reported, and a condition on interpretation. A source can report several outcomes for one visit. We grouped explicit reuses and matching program, epoch and instrument combinations. When target names agreed but nights or files could not be matched, we left the overlap uncertain. The 55 entries in the observation crosswalk can share members. We did not estimate an independent sample size by subtracting them. The record count cannot be added to the 85 core studies or used as a tally of independent experiments.

For WASP-43 b, the measured radius near the potassium doublet agreed with the adjacent continuum [S1111](https://arxiv.org/pdf/1401.3692). For TrES-3 b, variable oxygen absorption in Earth's atmosphere accounted for a potassium-like feature, leaving the broadband slope unexplained [S1114](https://arxiv.org/pdf/1510.04988). The first result constrains a spectral difference. The second identifies a terrestrial origin for an apparent difference.

For HD 189733 b, cross-correlation of Keck spectra gave a candidate dayside CO peak at the expected velocity with signal-to-noise 3.4 and bootstrap significance 2.9σ [S1644](https://arxiv.org/pdf/1303.3131). In a separate analysis of this planet, optimizing detrending at deliberately incorrect velocities produced spurious peaks of 3–4.5σ near the chosen velocity in about 30% of trials [S1659](https://arxiv.org/pdf/1811.05978). That fraction describes a specific test of the analysis procedure. It cannot be assigned as the false-positive probability of the Keck result. The comparison motivates specifying the velocity search and detrending choices before interpreting a peak.

## What the archive counts reveal

Appendix A lists every archive citation with its file counts by observing method. Of 517 identifiers, 314 occur only in transmission, 134 only in eclipse and 38 only in direct imaging. The remaining 31 appear in both transmission and eclipse. The corresponding overlap among target labels is 86 of 293. A target can acquire complementary observations across publications even when each publication covers a single geometry.

The concentration of observations also changes the apparent breadth of the evidence. HD 189733 b accounts for 68 files linked to 27 citations. WASP-39 b and GJ 1214 b have 31 and 27 files respectively, yet each has 17 citations. At the other extreme, 143 target labels occur under a single citation. Assigning one vote per file would give the most frequently archived products disproportionate weight. Assigning one vote per paper would still count some exposures repeatedly.

A single study accounts for **449 of the 802 eclipse files (56.0%)**. Deming and colleagues report 457 Spitzer eclipses of 122 planets [@work-c7a08a0dd2f154]. The archive lists 449 products under their citation (A336). These counts measure different things, so their difference cannot establish how many visits are missing. As a sensitivity check, removing A336 reduces eclipse coverage from 143 to 109 target labels and leaves 353 eclipse files. The eclipse share of all products falls from 42.3% to 24.4%. This dependence on one survey makes the file distribution a poor guide to how often a given atmosphere occurs.

Two records illustrate version reconciliation. The archive lists the WASP-39 b carbon dioxide result as A327 and the GJ 486 b eclipse study as A424 under their preprint identifiers. The linked journal versions supply the formal citations [@work-ab2c5881bc605e; @work-614a14f245593e]. Each pair represents one reviewed work. The remaining 475 archive labels without a confirmed review match contribute to the descriptive counts only.

## Dataset reuse and result classes

Let \(W\) be the set of retained works. For each \(w\in W\), let \(D_w\) be the set of identifiable groups of observations used in that work. A group's scope may be a spectroscopic visit, program segment or jointly analyzed collection of visits. The distinct count and pairwise overlap statistic are

$$
N_{\mathrm{group}}=\left|\bigcup_{w\in W}D_w\right|,
\qquad
J(w_i,w_j)=\frac{|D_{w_i}\cap D_{w_j}|}{|D_{w_i}\cup D_{w_j}|}.
$$ {#eq:overlap}

[@eq:overlap] is an accounting rule for known group identities. Values are undefined for empty unions and incomplete when group identities cannot be reconciled. Group membership records the possibility of dependence. It does not estimate a covariance or the independence of calibrated detections. Two reductions of one visit may test sensitivity to calibration without adding photons. Longitudinal coverage or a band observed on a separate date can provide a genuinely new measurement.

We distinguish a directly measured feature or flux, an attribution or abundance conditional on a model, a tested upper limit or nondetection, and an unresolved disagreement. Reported significance values retain their source's definition and remain incommensurable across reductions, null hypotheses and parameter priors. We did not combine them into a pooled significance.

# Observations by regime {#sec:results}

![Publication years and observing systems in the reviewed source set. A work can occupy more than one system row if it combines instruments. Points count reviewed works, and point areas scale with the count. Sparse years describe this evidence map and should not be interpreted as observing rates. The interval for 2026 ends at the search cutoff.](figures/timeline.svg){#fig:timeline width=95%}

@fig:timeline shows how the reviewed studies span observing systems and publication years. The figure describes this selection.

## Molecular and atomic identifications in warm giants

The optical sodium feature measured during transits of HD 209458 b established that wavelength-dependent absorption could reveal atomic species [@work-6069871b673ba2]. The same planet later yielded orbital-motion-resolved high-resolution carbon monoxide absorption [@work-023b3208429f4a]. These are different species and independent observing approaches. The ground-based method separates features partly by their velocity across transit and tests absorption against stellar, terrestrial and template structure. The sodium and potassium lines covered in this review are atomic, while CO, CO₂, CH₄, H₂O, SO₂ and H₂S are molecules.

WASP-39 b provides a well-separated, resolved CO₂ band. The science team recovered the 4.3 μm absorption feature in four reductions of a single JWST NIRSpec PRISM transit, with 26σ reported for the fitted feature in one reduction [@work-ab2c5881bc605e]. That number pertains to the feature under that analysis. The inferred atmospheric composition and metallicity depend on the forward models that fit the observed spectrum. The SO₂ interpretation of the nearby 4.05 μm band uses partially overlapping PRISM and additional G395H data. The photochemical production pathway is inferred from the shape and strength of the band together with chemistry calculations [@work-366fb03d0450ae]. Counting the papers as entirely independent would hide their shared PRISM transit.

For WASP-80 b, separate transit and eclipse spectra from NIRCam support methane in two viewing geometries, which sample different regions of the atmosphere [@work-d88f02534f72dd]. Hydrogen sulfide in the hot Jupiter HD 189733 b and geometry-dependent absorption in WASP-121 b demonstrate the value of spectral coverage and time-resolved observations [@work-596f5bb0ab8f72; @work-d2a60f6107706e]. The WASP-121 b work ties transit asymmetry to changing atmospheric regions rotating into view. It is a constraint on spatial structure, with model dependence in the assignment of contrasts to particular features.

## Testing an identification at another wavelength

WASP-39 b offers a test outside the near-infrared region where SO₂ was first assigned. Three reductions of a MIRI transit recovered bands near 7.7 and 8.5 μm [@work-54b4cd428884b6]. The distinct wavelengths test the molecular opacity prediction. Agreement between reductions tests sensitivity to analysis choices on the same transit.

High-resolution optical work on WASP-189 b assigned a pattern of lines across 460–690 nm to TiO [@work-507c07fe2946dc]. This cross-correlation tests the alignment of many transitions. The result depends on the line template and the treatment of stationary contaminants.

The spectral window also changes the meaning of a null result. Three Hubble/ACS transits of HD 189733 b gave a nearly featureless spectrum over 550–1,050 nm. Strong predicted sodium and potassium signatures were absent at that resolution, consistent with masking by high-altitude aerosols [@work-280b6d10c6cde9]. A different experiment on WASP-17 b isolated a 1.5 Å window around sodium D with Magellan/MIKE and measured 0.58 ± 0.13% excess absorption [@work-ed6f18eddceaa3]. The narrow line measurement and the broader potassium wing discussed below probe distinct opacity regimes.

## From a spectral feature to an abundance

Two ground-based studies illustrate how the observing window limits what a spectrum can establish. In one VLT/FORS2 transit of WASP-17 b, the authors reported a potassium wing at 3σ. Terrestrial oxygen obscured the line core [@work-bf10a176aca258]. Four VLT/CRIRES+ transits of HD 209458 b gave a water cross-correlation peak with a signal-to-noise ratio of 8.7. The acetylene, methane and hydrogen cyanide templates yielded no recovered planetary peak in the H band [@work-f67c218c0a726e]. These tests depend on which lines fall inside the usable wavelength range and survive removal of terrestrial absorption.

For WASP-43 b, six transits and five eclipses observed with Hubble/WFC3 constrained water through both transmission and emission. The reported 1σ range spans 0.4–3.5 times the water abundance expected for gas of solar composition at the modeled temperatures [@work-1225e2a2e9ccbc]. That interval includes the solar-composition prediction. In WASP-107 b, three reductions of a single MIRI transit recovered structure attributed to SO₂. Two retrievals favored silicate opacity and agreed on the SO₂ identification while returning substantially different abundances [@work-b88b43845ab2b3]. Agreement on the identity of an absorber can coexist with substantial uncertainty about how much is present.

## Reflected light, heat transport and escape

The first thermal measurements of HD 209458 b illustrate the distinction between a flux and a chemical assignment. At 24 μm the secondary eclipse gave a planetary flux of 55 ± 10 μJy and a brightness temperature of 1,130 ± 150 K [@work-e39d6e06cee74e]. In a later 7.5–13.2 μm spectrum, the authors proposed silicate emission for a broad peak near 9.65 μm and left a narrower 7.78 μm feature unidentified [@work-d74328de8255cf]. For HD 189733 b, a downturn below 10 μm and discrete features were attributed to water absorption [@work-77c9a43754fe9c]. These are historical interpretations of particular reductions. Neither the photometric temperature nor an individual spectral peak determines the full composition.

HD 189733 b reflects different fractions of incident light across the visible spectrum. The geometric albedo measured with STIS was 0.40 ± 0.12 at 290–450 nm and below 0.12 at 450–570 nm [@work-fbbfeb169cd6bb]. For HD 209458 b, the CHEOPS eclipse depth of 20.4 ± 3.3 ppm implied a broadband geometric albedo of 0.096 ± 0.016 under a small thermal contribution [@work-647ea8fff1148a]. The different bandpasses preclude a simple ranking by total reflected energy.

Spitzer sampled the thermal emission of HD 189733 b at 8 μm across half an orbit. Brightness temperatures ranged from 973 ± 33 K to 1,212 ± 11 K and peak flux preceded opposition by 16 ± 6 degrees [@work-c95f5263601c55]. For WASP-43 b, the phase data overlapping the water analysis also showed a hot-spot offset that varied with altitude. The inferred Bond albedo was 0.18 with lower and upper uncertainties of 0.12 and 0.07 [@work-79e512637fd9a9]. This energy-budget quantity integrates over wavelength and direction.

The eccentric orbit of HD 80606 b changes the heating rate rapidly near periastron. In six hours the 8 μm brightness temperature rose from roughly 800 to 1,500 K. The inferred radiative timescale of about 4.5 hours applies to the emitting layer sampled in that passband [@work-0bb1bcbfe39b94].

The time window matters for escaping gas. AU Mic b showed no recovered hydrogen signal in one visit and roughly 30% absorption in the blue wing of Lyman-alpha about 2.5 hours before optical transit in another [@work-3ab51b70b53ce6]. Monitoring HAT-P-32 b throughout its orbit traced helium over more than 53 planetary radii in projection [@work-74835343a93cf7]. A homogeneous SPIRou analysis recovered helium in HAT-P-11 b, HD 189733 b and WASP-69 b and gave limits for the other eight planets [@work-2ddb13e71b9dd5]. Converting an absorption limit into a mass-loss rate requires a model of excitation and outflow.

## Clouds and cooler atmospheres

Before the Hubble observations of GJ 1214 b, a nearly featureless ground-based spectrum at 780–1,000 nm already disfavored clear hydrogen-dominated models at 4.9σ. High-altitude aerosols or a denser water-rich atmosphere could explain that result [@work-4f04f0bdd5e92b].

The legacy Hubble spectrum of GJ 1214 b was flat over its measured range, narrowing clear-atmosphere explanations without returning a molecular abundance [@work-7b784494cbe0f8]. A later mid-infrared phase curve sampled the two hemispheres in thermal emission and measured average brightness temperatures of 553 ± 9 K on the dayside and 437 ± 19 K on the nightside. The authors favored water as the origin of absorption features and inferred a Bond albedo of 0.51 ± 0.06. The reflectivity follows from the source's energy-balance assumptions, including low internal luminosity [@work-d9023197f2c2af]. The two studies constrain different projections of the same planet. They are not measurements of the same property.

Reanalysis of the same GJ 1214 b MIRI phase series yielded a hotter nightside and similar dayside, shifting the inferred Bond albedo to 0.42 ± 0.11 [@work-3624f9cc6614f4]. The uncertainty ranges overlap. A weighted mean would count the shared phase series twice.

The methane inference on WASP-107 b changes with spectral coverage. The MIRI analysis above recovered no methane feature. Combining MIRI with NIRCam and Hubble/WFC3 yielded a reported 5σ methane identification and an inferred internal temperature above 345 K [@work-0a66781cc9e700]. The shared MIRI component makes this a test of added wavelength information and model choices. For GJ 436 b, an earlier multiband eclipse fit favored a methane-to-CO ratio at least five orders of magnitude below its assumed equilibrium prediction [@work-456475fcc17869]. The size of the discrepancy depends on the reference chemistry.

GJ 436 b demonstrates the difference between a muted near-infrared spectrum and an upper atmosphere. The Hubble WFC3 data left high clouds or a hydrogen-poor bulk atmosphere viable. Separate far-ultraviolet Lyman-alpha observations revealed strong, extended neutral-hydrogen absorption, attributed to escape [@work-219130ac0af188; @work-3869d4f9202501]. Neither result stands in contradiction to the other because they probe different regions, scales and opacities. Transit and eclipse data for GJ 3470 b were combined to constrain the molecular mixture and clouds [@work-baa78c98cb9fc9]. The HAT-P-11 b water-band measurement and WASP-107 b metastable helium feature supply distinct lessons about radii and lines rather than a single relationship between planet size and detectability [@work-5c62e959443ccc; @work-fbbecc82577ec0].

## Rocky targets and atmospheric limits

The original TRAPPIST-1 b 15 μm eclipse measurement was an 8.7σ detection of an eclipse from five visits. The result supports a hot dayside with limited redistribution under the study assumptions [@work-3c59f1bad55ecd]. Reanalysis of the same 15 μm visits plus five new 12.8 μm eclipses yielded ratios of 775 ± 90 and 452 ± 86 parts per million, respectively. Both a fresh, airless ultramafic surface model and an aerosol-rich CO₂ atmosphere with a temperature inversion could fit the two measurements [@work-ab69b1ee8878a4]. The near-infrared transmission analysis independently identified strong stellar contamination [@work-75cbb12d384b98].

The later 15 μm phase curves add evidence about the hemispheres across the orbit. The reported dayside brightness temperatures are 490 ± 17 K for b and 369 ± 23 K for c. b had no significant nightside emission or phase offset. In their tested model family, thick atmospheres are strongly disfavored. A reflective surface and a thin oxygen-rich atmosphere remained viable for c. Some conclusions are conditional on the tested pressures, aerosol or albedo choices. The study does not turn a brightness bound into an exclusion of every possible gas column [@work-7bd36baca47b77].

Several other rocky planets admit a similar distinction between transmission and thermal evidence. The nearly featureless LHS 475 b transit spectra constrain strong absorption in tested atmospheres, with remaining degeneracies [@work-6a232c175b8ff6]. Thermal phase observations of LHS 3844 b are consistent with inefficient redistribution and disfavor the thick atmospheres considered by the authors [@work-905a0fb549a968]. GJ 486 b produced a 2.2–3.3σ departure from flat transmission, depending on reduction. Both stellar water absorption and a water-rich planet model fit the transit data [@work-621743d349c6fc]. Separate MIRI eclipses yielded a 5–12 μm dayside brightness temperature of 865 ± 14 K. The eclipse analysis disfavors the water-rich model allowed by the transmission data; the earlier transits were reused only to constrain shared system parameters [@work-614a14f245593e].

At LHS 1140 b, a model comparison of JWST NIRISS spectra favored the tested pure N₂ atmosphere over the tested pure CO₂ atmosphere at 2.3σ, conditional on correcting stellar contamination. That statistic concerns two models; it does not identify nitrogen or an ocean. Independent NIRSpec spectra lack the strong carbon-bearing bands predicted by the modeled hydrogen-rich envelopes [@work-b644eb5029a730; @work-555efc352ef98f]. By contrast, eclipse measurements of 55 Cancri e favor volatile CO and/or CO₂ models over the tested vaporized-rock explanation. The two wavelength ranges were observed at different epochs [@work-feaa4cf032aebd].

The outer TRAPPIST-1 studies add both scope and caution. Stellar correction matters for d [@work-380861cd0b7fd3]. Two analyses of the same four e transits constrain their tested hydrogen-rich models but leave secondary-atmosphere evidence unresolved [@work-59b6d42d3050f2; @work-fc956f9db12c91]. The 2026 f analysis gives a conditional approximately 20 mbar upper limit for its modeled hydrogen/helium atmospheres after flare screening. For h, the second visit was consistent with a flat spectrum and the contaminated first visit and refraction treatment changed what could reasonably be inferred [@work-2ad495d6ca2b33; @work-495065fcc84bd8].

For LHS 3844 b, the later 5–12 μm JWST emission spectrum favored a dark surface with low silica content. The reported CO₂ and SO₂ upper limits were 100 mbar at 5σ and 10 μbar at 3σ, respectively [@work-91a65fa50b30ef]. Their different significance thresholds matter when comparing the gas constraints. The spectrum admits multiple surface materials.

The earlier 15 μm eclipse of TRAPPIST-1 c measured 421 ± 94 ppm, corresponding to 380 ± 31 K [@work-b9be8914c9b9e2]. Those eclipses also enter the later joint fit. The proximity of its temperature estimate therefore reflects shared information. For TRAPPIST-1 h, two Hubble analyses overlap in at least the September 2019 and July 2020 visits. Both disfavored clear hydrogen-helium envelopes under their tested assumptions. Heavier gas, aerosols and an airless surface remain difficult to distinguish [@work-a4843d550b8a3e; @work-70d8284bfe33be].

## GJ 1132 b and the influence of one visit

Five optical transits were consistent with constant depth and disfavored a clear ten-times-solar model at 3.7σ [@work-13becb4617b692]. In the near infrared, one analysis attributed Hubble/WFC3 structure to HCN, methane and aerosols [@work-50fbc72d0d73c1]. A reanalysis of overlapping data found no resolved features and rejected the tested cloud-free models below 300 times solar metallicity at greater than 4.8σ [@work-825ef420979d73]. These significance levels apply to different model comparisons.

Two JWST/NIRSpec transits eight days apart gave different spectra. Atmospheric water or unocculted starspots could fit the first visit. A flat spectrum fit the second, and neither supported HCN [@work-b95f5f90643f5e]. Adding two G395M visits favored a flat combined spectrum. The first visit accounted for much of the remaining compatibility with thin steam [@work-8e6ec6d86244d5]. An independent MIRI eclipse measured 140 ± 17 ppm and gave a dayside brightness temperature of 709 ± 31 K [@work-24da8920922efb]. The hot dayside constrains heat redistribution while leaving the origin of the first transit’s structure unresolved.

## K2-18 b and a disputed attribution

The early Hubble retrievals attributed spectral structure to water vapor. They reused Hubble transits and did not provide wholly independent confirmation [@work-5fd1fb5c5745c1; @work-2aaa52dc63102b]. Near-infrared observations with NIRISS and NIRSpec covered bands attributed to methane and carbon dioxide. The initial paper reported roughly 5σ and 3σ, respectively, within its retrieval, with model-dependent evidence for DMS [@work-205670aa021efa]. Those bands cannot by themselves distinguish a high-envelope-mass planet from a shallower atmosphere over a liquid reservoir.

The interpretation of the original Hubble feature also changed. Radiative-equilibrium calculations favored methane as the main source of the 1.4 μm absorption previously attributed to water [@work-e3b1b5b2101b7c]. That ambiguity motivates the use of multiple bands for each species.

A separate reanalysis of the original near-infrared visits compared 60 data treatments and more than 250 retrievals. It retained methane at approximately 4σ but found no reliable CO₂ or DMS evidence in that data set [@work-69d09f0a28bcc2]. The authors could explain the spectrum with an oxygen-poor mini-Neptune. This disagreement concerns the original visits. Later visits provide a distinct test of the carbon bands.

The archive assigns eight files to four K2-18 b citations. The mid-infrared claim appears under A468 in Appendix A. Its interpretation also depends on the subsequent reanalyses discussed here.

The subsequent MIRI low-resolution spectrum covered approximately 6–12 μm. One analysis attributed structure to dimethyl sulfide (DMS) and/or dimethyl disulfide (DMDS) at approximately 3σ under its model comparison [@work-3d92e89384aee4]. Stevenson and colleagues identified correlated-noise and binning effects in an independent reduction of the same observation, while Luque and colleagues combined overlapping near- and mid-infrared data and found insufficient support for either molecule when alternatives and reductions were varied [@work-2b37d8ecfd85b3; @work-a20d295a0f60c2]. Later retrieval work reported a modest relative preference for DMS in some models and showed that assumptions about inter-detector offsets can matter [@work-750d97d21d34d4]. A homogeneous MIRI comparison also reexamined the same K2-18 b MIRI visit [@work-8f4f9fec232f95].

The accepted arXiv v2 analysis by Hu and colleagues adds four near-infrared NIRSpec visits and reuses earlier observations. It reports strong methane and carbon dioxide features. Strong DMS support did not persist when flexible detector offsets were allowed [@work-3304b94442f772]. This literature distinguishes repeated analyses of existing data from a new exposure. No result retained here supports a conclusion about life. It also gives specific criteria for progress: independent data, model comparisons over a plausible molecule set, and sensitivity to calibration and noise treatments.

![Dataset reuse in the TRAPPIST-1 b/c, K2-18 b and GJ 1132 b evidence chains. Each mark links a paper to a named observation group. Empty cells mean no recorded use of that group in the cited analysis. Group columns can contain more than one visit, and shared cells indicate reuse. For GJ 1132 b, the two WFC3 interpretations overlap, and the four-transit analysis adds G395M visits to the G395H pair. Rows follow approximate chronology. Labels use publication or reviewed-version years.](figures/reuse.svg){#fig:reuse width=100%}

## Directly imaged and spatially or spectrally resolved cases

For β Pictoris b the CO lines carry two distinct velocity measurements. Their combined profile showed about 25 km/s of rotational broadening while the centroid lay roughly 15 km/s blueward of the star [@work-e3a5413e2f24fc]. The width constrains projected rotation and the displacement measures relative motion.

The early HR 8799 b Keck OSIRIS analysis attributed features to methane; a later analysis of partially overlapping data recovered other absorbers and did not recover a robust methane signal under its tested reductions [@work-2b2b7ae1a097c2; @work-9f0881d15e1b4a]. JWST IFU spectroscopy later characterized c, d and e. Those observations cannot adjudicate a specific methane attribution on b because they target other planets [@work-39289d3ba75f9e]. Mid-infrared spectroscopy of VHS 1256–1257 b exhibits a silicate-cloud feature. It is treated here as a planetary-mass companion with its own selection context [@work-e8d8f26da09374].

New 2026 isotope retrievals of β Pictoris b used different observing systems. CRIRES+ results report a carbon isotope ratio of 58 with asymmetric +18/−15 uncertainty, while GRAVITY+ results report 91 with +24/−17. The uncertainties and data selection remain attached to each analysis. Their intervals overlap and their retrieval models differ, leaving the comparison inappropriate as a simple test of one common ratio [@work-558d29bb07156b; @work-9552711472ca6a].

Phase spectroscopy of WASP-43 b and a later ammonia interpretation show a separate reuse pattern. The original results place model-dependent limits on nightside methane. Another analysis jointly retrieving several phases of the same MIRI visit found a preference for ammonia under its retrieval assumptions [@work-44f787648a1d72; @work-caca1296dfee39]. Excess line absorption can also vary with orbital phase during transit. High-resolution ESPRESSO and independent HARPS studies of WASP-76 b support iron absorption asymmetry. Connecting that asymmetry to condensation, temperature or dynamics requires a model [@work-4682ad69e1d908; @work-b629cb658cbc00].

# When analyses disagree {#sec:fulltext}

## One transit can produce two answers

A transit measures how much light disappears in a wavelength interval. Narrow the interval around a strong line and the continuum contributes less. Changing the interval can therefore change the measured amplitude without any change in the planet. For WASP-17 b, excess sodium absorption fell from 1.46 ± 0.17% in a 0.75 Å window to 0.49 ± 0.09% in a 3 Å window [S0017](https://arxiv.org/pdf/1011.4385v4). The same pattern appears in the Subaru measurements of HD 209458 b [S3049](https://articles.adsabs.harvard.edu/pdf/2011ASPC..450...39S). These comparisons use nested bands. Treating them as independent measurements would understate their dependence.

HD 189733 b presents a different problem. On 31 October 2006, Spitzer observed a single transit at 3.6 and 5.8 μm. Ehrenreich and colleagues reported a relative radius difference of −0.84% with statistical uncertainty of 1.00% and systematic uncertainty of 0.84% [S1454](https://arxiv.org/pdf/0709.0576). Beaulieu and colleagues inferred a 1.6 ± 0.5% larger radius at 5.8 μm [S1457](https://arxiv.org/pdf/0711.2142). Centroid estimation, the baseline for the detector response and limb darkening mattered at the size of the proposed atmospheric signal. The early water analysis [S0004](https://arxiv.org/pdf/0707.3064v1) combined these channels with a separate 8 μm measurement. We retain the authors’ published radius differences. A direct ratio of the two tabulated radius ratios in [S1454](https://arxiv.org/pdf/0709.0576), 0.1541 divided by 0.1560 minus one, gives −1.22%. It does not reproduce their quoted −0.84%. Without a common refit, this discrepancy remains unresolved.

For estimates \(x_1,x_2\) derived from shared data, the uncertainty in their difference depends on the covariance,

$$
\operatorname{Var}(x_1-x_2)=\sigma_1^2+\sigma_2^2-2\operatorname{Cov}(x_1,x_2).
$$ {#eq:covariance}

Here each \(\sigma_i\) is a marginal standard deviation for the corresponding estimator under a common error model. [@eq:covariance] explains why the displayed error bars in @fig:sensitivity do not determine a significance for the difference. We found no common covariance estimate for these reductions. We show the systematic term separately and leave the estimates unpooled.

![Three sources of sensitivity. **A** shows the sodium excess in nested passbands from a single WASP-17 b analysis [S0017](https://arxiv.org/pdf/1011.4385v4). **B** compares two reductions of one HD 189733 b transit [S1454](https://arxiv.org/pdf/0709.0576) [S1457](https://arxiv.org/pdf/0711.2142). Horizontal bars indicate the quoted uncertainties. The thin bar below S1454 shows its separate systematic term. **C** shows the metallicity ranges reported for HD 209458 b when carbon or oxygen is varied to change C/O. The lower segment summarizes the wider wavelength fit for both choices [S2512](https://arxiv.org/pdf/2505.04413). The dashed line marks solar metallicity. Ranges in C are plotted on a logarithmic scale and do not encode the errors used in A or B.](figures/sensitivity.svg){#fig:sensitivity width=99%}

Panel C isolates a choice in the model. With NIRCam alone the same equilibrium analysis gave about 2.2–10.7 times solar metallicity when changing carbon, but 0.3–0.9 times solar when changing oxygen. Bringing in STIS and WFC3 narrowed the interpretation to approximately 0.8–2.1 times solar and yielded C/O values of 0.56 and 0.54 [S2512](https://arxiv.org/pdf/2505.04413). In this case, adding a wavelength interval tested an assumption that increasing precision in one interval might have left hidden.

## How many transits are independent?

Consider two K-band searches for molecules in GJ 1214 b. Both report eight CRIRES+ transits. Matching the observation logs by program family, date within one day, integration time and relative humidity gives seven likely pairs [S0354](https://arxiv.org/html/2602.14343v1) [S1215](https://arxiv.org/html/2604.15292v1). Six pairs also have the same exposure count. For August 2023 one table lists 46 exposures and the other 44. The May 2022 and second August 2024 observations each appear in only one analysis.

![Reconciliation of CRIRES+ observing logs for GJ 1214 b. Numbers are the days of the month printed in Table 2 of [S0354](https://arxiv.org/html/2602.14343v1) and Table 1 of [S1215](https://arxiv.org/html/2604.15292v1). A connector denotes a likely match, including six pairs whose reported dates differ by one day. Squares mark unpaired visits. The underlying table retains both dates and exposure counts. File identity remains unconfirmed.](figures/epochs.svg){#fig:epochs width=99%}

Under the matching assumption in @fig:epochs, the 16 visit entries correspond to nine distinct epochs and the overlap in [@eq:overlap] is \(7/9\). This is an estimate based on logs. A comparison using the original exposure identifiers could revise it. The first study found no convincing molecular peak. The second reported CO₂ at signal-to-noise 3.6, below its threshold of 4. The two studies agree on the absence of a robust detection. Differences in the input visits and the processing leave the origin of the weaker peak open.

A similar distinction applies to the earlier GJ 1214 b color measurements. Simultaneous photometry yielded a Ks-to-J transit depth ratio of 1.072 ± 0.018 [S1507](https://arxiv.org/pdf/1104.0011). The subsequent MMIRS analysis found a flat K-band spectrum and did not recover the broadband increase [S1509](https://arxiv.org/pdf/1109.0582). Spectral flatness within a band and the offset between two bands test different properties.

## Which part of the interpretation survives?

**A feature and its carrier.** For WASP-39 b, CO sub-bands were deeper than intervening wavelengths by 264 ± 68 ppm [S0165](https://arxiv.org/pdf/2304.11994v1). The reported correlation rose from 6.6σ to 7.5σ when the template included additional CO isotopologues [S0194](https://arxiv.org/pdf/2309.00036v1). The increment tests the template. It cannot by itself measure an isotope ratio. Near 4.1 μm, the PRISM analysis reported a weaker SO₂ assignment at about 2.7σ [S1046](https://arxiv.org/pdf/2211.10487), while a G395H reduction reported 4.8σ [S3059](https://research-information.bris.ac.uk/ws/portalfiles/portal/406026041/Final_Copy_2024_06_18_Alderson_L_PhD.pdf). A joint retrieval supported SO₂ [S2576](https://arxiv.org/html/2504.18815v1). Other fits showed sensitivity to clouds [S1186](https://arxiv.org/html/2405.02656v1) or favored SiO and silicate clouds while allowing SO₂ [S2587](https://arxiv.org/html/2504.07823v1). Resolving the carrier requires fitting the broader spectrum, including the features near 7.5 and 8.8 μm.

**Geometry and abundance.** Dayside emission from WASP-121 b showed several neutral metals without a corresponding titanium or TiO signal [S0142](https://arxiv.org/pdf/2210.12847v4) [S1166](https://arxiv.org/html/2210.12847v1). These two identifiers trace versions of the same study. A later transmission analysis reported neutral titanium at approximately 19σ [S1198](https://arxiv.org/pdf/2502.12262). The comparison to vanadium still indicated titanium depletion. A significant line in the limb can coexist with low abundance relative to a reference element and weak dayside emission.

**Extra molecules in a broad search.** For TOI-270 d, methane and carbon dioxide persisted through near-infrared reanalysis [S1183](https://arxiv.org/pdf/2403.03244) [S1205](https://arxiv.org/html/2504.13039v2). Adding a 26 July 2024 MIRI transit extended the wavelength range beyond the reused near-infrared observations. In a search across 203 candidates, three to six extra absorbers reached \(\ln B\geq 2\) in the mid-infrared alone, depending on reduction. None met that threshold in both wavelength ranges [S0382](https://arxiv.org/html/2607.00950v1). The evidence for structure therefore exceeds the evidence for any one additional carrier. For K2-18 b, 12 reductions similarly retained methane more consistently than CO₂ [S0331](https://arxiv.org/html/2510.18098v1). A separate MIRI analysis found the spectrum compatible with a flat line [S2659](https://arxiv.org/html/2504.15916v1).

**Persistence and intermittency.** Three LHS 1140 b studies draw on the same NIRISS programs. One reports injected helium recovery thresholds of 350, 550, 420 and 380 ppm at odds of 100 to 1, with 500 ppm instead of 550 in its conclusion [S2645](https://arxiv.org/html/2608.13470v1). Another disfavors a persistent signal at the previously reported strength [S2648](https://arxiv.org/html/2608.19120v1). The third limits the duty cycle of randomly occurring episodes of that strength to less than 53% at 2σ [S2649](https://arxiv.org/html/2608.13473v1). The tests of sensitivity, persistence and timing overlap. One visit label requires special care. The X-ray variability reported separately [S2646](https://arxiv.org/html/2609.31859v1) does not establish that irradiation caused the helium changes.

**What a null result excludes.** Four transmission observations of LTT 1445 A b disfavored clear low-molecular-weight models at 1 and 10 bar [S2483](https://arxiv.org/pdf/2210.11809). Three MIRI eclipses gave 41 ± 9 ppm over 5–10.6 μm and disfavored the tested simple CO₂ atmospheres above 1 bar [S2506](https://arxiv.org/pdf/2410.10987). A climate-model reanalysis of those eclipses favored bare rock by a Bayes factor near 10 [S2643](https://arxiv.org/html/2605.14997v1). Thin atmospheres remain a separate question. These limits apply to different families of models, and the last two analyses share their measurements.


## Where a reported number is most fragile

The WASP-18 b TESS eclipse illustrates why optical flux alone is a weak albedo constraint. Assuming efficient heat redistribution gave a geometric albedo of 0.340 ± 0.044. Accounting for the thermal contribution using infrared measurements instead gave a 3σ upper limit of 0.045 [S1610](https://arxiv.org/pdf/2204.03327). The change arose in converting an eclipse depth to reflected light. The average albedos derived from stacked Kepler eclipses [S2424](https://arxiv.org/pdf/1708.08459) are conditional on a similar energy-budget choice.

The apparent precision of a population trend can also depend on which spectra enter the fit. A retrieval comparison found little evidence for a water–mass relation after excluding seven flat spectra and four TRAPPIST-1 planets [S1658](https://arxiv.org/pdf/1809.06894). The trend among spectra informative enough for that retrieval need not match the trend in the original target sample. The 29-planet Spitzer analysis [S0249](https://arxiv.org/pdf/2408.13308v1) [S2500](https://arxiv.org/pdf/2408.13308) provides a complementary check. Its broad irradiation trend persisted when detector models changed, even though individual phase curves shifted. The two records represent the preprint and the journal analysis.

Three tests address different failure modes. Changing the spectral window probes dilution. Reprocessing the same visits probes analysis choices. Observing another visit tests persistence only when its sensitivity would have recovered the earlier signal. In the HD 209458 b water search [S3050](https://articles.adsabs.harvard.edu/pdf/2009ASPC..420..321R), even an injected model failed that last test. The nondetection alone cannot establish a dry atmosphere.

# What changes when we follow individual claims? {#sec:individual}

## Spectral width and line depth

A wider sodium window lowers the measured excess for each of three planets in @fig:bandpasses. The size of the change differs. Widening the band from 0.75 to 3 Å reduces the reported amplitude by a factor of 3.0 in WASP-17 b, 2.7 in HD 189733 b and 2.4 in HD 209458 b. These descriptive ratios divide the published central values. The covariance of the nested measurements is unavailable, so the ratios cannot establish differences in line shape between planets. A search that begins at 10 Å [S0115](https://arxiv.org/pdf/2203.02434v1) can miss an excess concentrated in the line cores [S0017](https://arxiv.org/pdf/1011.4385v4).

![Sodium absorption as the measurement window widens. Each panel shows one analysis at three full passband widths, with the published errors. The vertical axes differ. Lines join nested measurements from the same spectra. The HD 189733 b values include the stellar correction, with the July 2007 transit excluded [S1121](https://arxiv.org/pdf/1703.07585). The other panels use the reported WASP-17 b [S0017](https://arxiv.org/pdf/1011.4385v4) and Subaru HD 209458 b [S3049](https://articles.adsabs.harvard.edu/pdf/2011ASPC..450...39S) values.](figures/bandpasses.svg){#fig:bandpasses width=99%}

An observing log can contain more nights than an upper limit uses. For K2-22 b, light from a companion contaminated the first night. The conservative 5σ bounds of 9% for sodium and 1.4% for ionized calcium use the other three nights [S1136](https://scholarlypublications.universiteitleiden.nl/download/1887/83520/1?col=81522199370002711). A related ambiguity affects KELT-9 b. One transit sufficed to resolve neutral iron, while the seven-species comparison used the combined FOCES data [S1180](https://arxiv.org/pdf/2308.05149).

## Which observation changed?

For HD 209458 b, three nights of CRIRES spectra yielded a tentative dayside CO feature [S0038](https://arxiv.org/pdf/1502.04713v1). A second analysis retained only the nodded sequences from 4 August and 5 September 2011 and weighted detectors by the recovery of artificial signals [S0050](https://arxiv.org/pdf/1612.07008v2). A peak with signal-to-noise near five after reweighting tells us how to recover more information from those exposures. It provides no new night of data. Similarly, both HD 189733 b Keck studies used 15 and 22 June 2008 [S1719](https://arxiv.org/pdf/0909.2510) [S1644](https://arxiv.org/pdf/1303.3131). Their different outcomes constrain the sensitivity to frame selection and analysis.

Independent instruments can observe the same atmosphere on the same night. On 28 April 2016 WHT and GTC observed HAT-P-18 b [S0049](https://arxiv.org/pdf/1611.06916v2) [S0173](https://arxiv.org/pdf/2305.19441v1). For the WHT analysis, a slope interpreted as Rayleigh scattering implied 798 ± 150 K in one cubic detrending fit and 2023 ± 393 K with Gaussian-process detrending. The GTC spectrum lacked a convincing feature. A physical change between seasons cannot explain a disagreement within that transit.

![Visit assignments for LHS 1140. The first column gives the observing program and, for GO 7073, the observation number from the [program description](https://www.stsci.edu/jwst/phase2-public/7073.pdf) and [visit history](https://www.stsci.edu/jwst-program-info/visits/?program=7073). The remaining columns reproduce planet labels from [S2645](https://arxiv.org/html/2608.13470v1), [S2648](https://arxiv.org/html/2608.19120v1) and [S2649](https://arxiv.org/html/2608.13473v1). Planet b is teal, c is orange. The December visit crossed midnight. The 2025 disagreement involves two separate visits.](figures/visit-log.svg){#fig:visitlog width=99%}

The program designated observation 31 for c and observations 21 and 22 for b. The visit history puts 31 on 26 July 2025 and 21 on 10 August. One paper assigns those dates in reverse [S2645](https://arxiv.org/html/2608.13470v1). Three b epochs agree across the reports in @fig:visitlog. We leave the identity of the fourth input in that analysis open until its file list is confirmed. The other two studies agree on all four epochs. Their results address persistence and duty cycle using a common series [S2648](https://arxiv.org/html/2608.19120v1) [S2649](https://arxiv.org/html/2608.13473v1).

## Which alternative was rejected?

For WASP-43 b, the preference for water plus AlO exceeded 5σ against a flat spectrum. The incremental evidence for AlO over a model already containing water was 3.4σ [S1143](https://arxiv.org/pdf/2004.13679). The second comparison answers the narrower question of whether another absorber is needed. For K2-18 b, fixing two feature centers produced a Bayes factor of 3.35 against a flat spectrum [S2659](https://arxiv.org/html/2504.15916v1). That comparison alone cannot distinguish molecules with overlapping bands.

The WASP-69 b emission spectrum supported broadly similar thermal profiles under several chemistry choices [S2582](https://arxiv.org/html/2510.27223v1). The inferred carbon-to-oxygen ratio was less stable. Clear models yielded 0.29–0.57, uniform aerosols 0.30–0.73 and patchy silicates 0.42–0.83. These intervals show how the model medians move. They are unsuitable as error bars on one composition. For WASP-39 b, a hybrid chemistry fit returned C/O of 0.69 (+0.02, −0.01) with a reduced chi-square of 7.10 for the combined data [S2576](https://arxiv.org/html/2504.18815v1). Narrow internal uncertainty can coexist with considerable model residuals.

A correction can change a physical scale while preserving a qualitative result. The HD 209458 b sodium profile retained evidence for upper-atmosphere heating [S1092](https://arxiv.org/pdf/1012.5938). The [Vidal-Madjar et al. corrigendum, S0019](https://arxiv.org/pdf/1110.5750) revised the proposed ionization pressure from about 0.00003 to 0.000007 bar after correcting the conversion from transit depth to altitude. We use the revised scale.

## Reusing a spectrum can test a physical interpretation

For WASP-76 b, two reductions of four ESPRESSO emission sequences recover neutral iron. They disagree about its velocity. The first reports a shift of −4.7 ± 0.3 km/s [S1190](https://arxiv.org/pdf/2409.13519). The reanalysis obtains −0.36 ± 0.40 km/s from a Gaussian fit and 0 ± 3 km/s from the map peak [S1206](https://arxiv.org/pdf/2507.19299). The latter estimates already differ in precision on the same map. The processing and the choice of velocity estimator both enter the wind interpretation. A difference divided by the quadrature sum of the quoted errors would ignore shared exposures.

Reanalysis can also demonstrate stability. Two reconstructions of HD 189733 b from the same 8 µm light curves place the hot region about 22 degrees east of the substellar point [S1568](https://arxiv.org/pdf/1202.1883) [S2436](https://arxiv.org/pdf/1806.05700). The agreement tests sensitivity to the reconstruction method. To test whether the offset persists through time would require a separate epoch. Conversely, the STIS and WFC3 visits in HST program 11740 sample this planet at different times and wavelengths [S1725](https://arxiv.org/pdf/1103.0026) [S1731](https://arxiv.org/pdf/1201.6573). Treating a proposal number as a unique visit would erase that distinction.

For HD 189733 b the CARMENES data of 7 September 2017 show why even the units of comparison matter. One analysis reports water cross-correlation signal-to-noise ratios of 5.4–6.1 under three detrending choices, rising to 9.7 when optimizing on the observed signal [S0159](https://arxiv.org/pdf/2303.01496v1). A model comparison for that transit favored water over a featureless model at about 20σ [S2490](https://arxiv.org/html/2402.14001v1#S7). The latter value measures a different contrast, so it cannot be read as a fourfold increase in observational sensitivity.

### Separating a stellar limit from a planetary limit

In the near-infrared search for CO in HD 209458 b, the terrestrial background left a confusion floor near 0.5% in the stacked **stellar** spectrum [S1440](https://arxiv.org/pdf/astro-ph/0412436). The planetary result concerned differential line depths in transit. For strong CO lines between 4320 and 4330 inverse centimeters the 3σ limit was 0.016% of the stellar continuum at resolving power 25000. Substituting the stellar figure for this bound would change the implied sensitivity by more than a factor of thirty. The dayside emission analyses [S0038](https://arxiv.org/pdf/1502.04713v1) [S0050](https://arxiv.org/pdf/1612.07008v2) test a different geometry.

In another application of the same distinction, the neutral oxygen depth adopted for HD 189733 b was 6.4 ± 1.8%. The 7.0 ± 2.1% value refers to a tentative ionized carbon signal [S1105](https://arxiv.org/pdf/1303.4232). A rounded summary obscures that distinction between species.

### Reading the evidence tables

The companion reader uses S numbers for source records. A suffix of 00 identifies the summary in Appendix B. Higher suffixes identify the additional entries in Appendix D. Each group in the crosswalk describes an identified relationship between records, sometimes only for one instrument or one night. A reported limit, a signal injection and a test of stellar contamination can all inform one interpretation without adding three observations. The table preserves these distinctions. It does not certify that every relevant sentence or table cell has been captured.

# Comparison and implications {#sec:discussion}

@tbl:observables organizes conclusions by what the instrument observes. @fig:reuse makes the dependence problem visible in three systems. Method choice and data reuse should both inform interpretations of agreement or disagreement. The evidence map includes strong features, nondetections and tests of atmosphere or surface models. @tbl:quantities compares specific reported quantities with their source-dependent limits.

| Geometry | Typical published observable | What strengthens inference | Important limitations |
|:--|:--|:--|:--|
| Transit transmission | Relative transit depth versus wavelength | Resolved features across multiple channels, consistent stellar treatment and independent visits | Limb opacity, stellar heterogeneity, instrumental baselines |
| Eclipse emission | Drop in system flux when the planet is occulted | Band shape, repeated eclipses and energy-consistent multi-band models | Brightness temperature depends on wavelength and emitting layer |
| Thermal phase | Planet brightness versus orbital phase | Full orbital coverage and repeatability through the faint hemisphere | Projection effects and trade-offs among surface albedo, aerosols and transport |
| High resolution | Velocity-shifted line pattern | Velocity consistency and sensitivity to template choices | Terrestrial and stellar lines, reduction and velocity-model dependence |
| Direct spectroscopy | Resolved companion spectrum | Spectral calibration and separation from host or background | Cloud and gravity degeneracy, age, selection favoring bright objects |
| Escape spectroscopy | Extended ultraviolet or helium transit absorption | Time asymmetry, velocity and resolved line information | Stellar variability and outflow models |

Table: Interpretation guide for observables used in the reviewed evidence map. A single observation can occupy more than one row; high resolution describes a technique that can be applied in more than one geometry. {#tbl:observables}

| Target and observing channel | Reported result | Evidence boundary |
|:--|:--|:--|
| WASP-39 b, NIRSpec PRISM | 4.3 μm CO₂ band; 26σ for one fitted feature | Four reductions of one transit [@work-ab2c5881bc605e] |
| GJ 1214 b, MIRI phase curve | 553 ± 9 K day; 437 ± 19 K night | Band-averaged brightness temperatures [@work-d9023197f2c2af] |
| TRAPPIST-1 b, MIRI two-band eclipses | 452 ± 86 ppm at 12.8 μm; 775 ± 90 ppm at 15 μm | Ratios of planetary to stellar flux; multiple viable models [@work-ab69b1ee8878a4] |
| GJ 486 b, MIRI eclipse | 865 ± 14 K dayside | A measured brightness temperature constrains a modeled water-rich scenario [@work-614a14f245593e] |
| TRAPPIST-1 f, NIRISS SOSS | Approx. 20 mbar upper limit at 95% | Limit belongs to tested H₂/He atmospheres and flare-screened visits [@work-2ad495d6ca2b33] |
| K2-18 b, MIRI LRS | Approx. 3σ DMS and/or DMDS in one analysis | Molecule identities and significance are disputed across models and reductions [@work-3d92e89384aee4; @work-a20d295a0f60c2] |

Table: Selected reported measurements and limits in their original units. Each number keeps its observing channel, denominator and model context. Significances and thermal quantities are not pooled. {#tbl:quantities}

Three distinctions matter when using these results. First, feature significance concerns a defined null model and statistic. A narrow band detected in one reduction and an atmospheric pressure excluded under a grid of forward models cannot be compared by a common scale. Second, signal amplitude is geometry dependent. A ppm difference in an eclipse and a ppm difference in a transit have different denominators, even when both normalize to stellar or system flux as in [@eq:depth] and [@eq:eclipse]. Third, increased spectral information reduces some ambiguities but can reveal new ones. For example, adding an eclipse band may expose a temperature inversion or albedo trade-off that remained unconstrained with one band.

The paper applies two checks to its atmospheric interpretations. Within a source, the proposition must follow from the reported measurement and assumptions. Across sources, data identity determines whether two papers provide independent confirmation or a test of analysis choices. Applying either check alone leaves the evidence chain incomplete. The comparison also requires the option to say a quantity is unmeasured.

# Limitations and future evidence {#sec:limits}

The searchable inventory is wider than the synthesized paper. Catalogue coverage, indexing dates, fixed result windows, preprint-to-journal links, and discoverability of nondetections influence the candidate set. Only the reviewed claims are scientific evidence in this edition. The core bibliography documents the original claim map and its methods. Appendix B records findings from the expanded review. The crosswalk to NASA archive labels, the timeline and the dataset group counts apply to the core only. The wider catalogue contains candidate records whose eligibility, source depth and duplicate relationships may still require review. A work's absence from the synthesis is not a finding that the work is irrelevant or absent from the literature.

Screening used one coordinating review with disjoint primary-source research assignments and targeted cross-checks. A complete duplicate human screen and a formal domain expert consensus check remain outstanding. We report exactly which papers and source versions underlie specific values or bounded claims. We do not estimate instrument performance or detection prevalence from this deliberately structured selection. Dataset groups are incomplete where archive identifiers were unavailable. Data access and planetary-mass classifications can vary across sources.

A future evidence update should retain the original search and explain changes in cutoff, retrieval source, catalogue release, eligibility or evidence depth. Independent repeat observations should enter with separate visit IDs. Reanalyses should carry forward the identifiers for the shared exposures. This is especially important for sources that publish multiple interpretations from the same visits.

# Conclusion {#sec:conclusion}

The strongest conclusions connect a well-defined observable to a source-located interpretation, retain the conditions under which it holds, and show how it relates to other observations. The reviewed literature contains strong molecular identifications, useful exclusions of some atmosphere models, and several unresolved assignments. Additional wavelength coverage, well-characterized stellar signals and genuinely independent datasets have different roles in narrowing these interpretations. The evidence table, figure data and DOI-linked bibliography can be used to follow each chain from publication to measurement.

# Data, code and evidence availability {#sec:availability}

The source-check reader links each S number to the checked version, page or section and main limitation. The combined bibliography retains separate version records for traceability. The local reader includes the study and claim tables, a decision ledger, discovery and archive receipts, citation exports, and figure data. The manuscript files and rendering recipe show how equation, figure, table and section numbers were produced from symbolic cross-references. The previously released methods demonstration and its synthetic fixture are separate from this research edition. The manuscript carries no publication or deposit identifier.



# References {.unnumbered}
