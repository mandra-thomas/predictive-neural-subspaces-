# Notes on the provisional manuscript (6 December 2026)

These notes accompany `manuscript/main.pdf` (source `manuscript/main.tex`, sections in `manuscript/sections/`,
appendices in `manuscript/appendices/`). They are for discussion with the author; nothing here is a decision.

## (a) The provisional central thesis, in brief

The study set out to test whether long prediction horizons make lagged reduced-rank regression (RRR) subspaces of
mouse MOs activity carry the Bayes-optimal block prior. They did not. The draft's provisional reading is that this
failure is mainly informative about the *objective and the design*, not about the brain.

A temporal-prediction objective allocates its capacity by its own statistics. For linear RRR, each latent direction is
ranked by its eigenvalue, which under an idealised model (independent AR(1) latents, orthogonal loadings, isotropic
noise) is predictable variance times reliability:

$$\mu_i(h) = \sigma_i^2\rho_i^{2h}\cdot\frac{\sigma_i^2}{\sigma_i^2+\sigma_\varepsilon^2+\lambda}.$$

Here $\sigma_i^2$ is the latent's variance, $\rho_i$ its one-step autocorrelation, $h$ the horizon,
$\sigma_\varepsilon^2$ the noise variance and $\lambda$ the ridge penalty. A weak latent is therefore disadvantaged
quadratically in its variance, and lengthening the horizon favours whichever competitor is more persistent. Nothing in
this ranking refers to relevance for the animal's computation. Two further points complete the provisional thesis:
- In the recordings the prior is about 0.2% of activity variance and forgets itself in about a minute, while a
  session-scale mode carries over 20% of the variance and changes over tens of minutes. On this account no horizon
  could have isolated the prior, whether or not it is represented.
- Separately, the prior is not identifiable as a block belief in this task: about 90% of its variance is a linear
  memory of the last few stimuli, and the property that would make it a belief (an effective memory that adapts to block
  statistics) cannot be tested with one block structure.

The organising distinctions are identifiability vs recoverability, and population recoverability vs finite-sample
learnability vs downstream usefulness. The thesis "predictive relevance is not computational relevance" is presented as
a hypothesis supported, for linear RRR, by classical theory plus a pilot simulation, and as an explanation of the
empirical failure; it is explicitly *not* presented as the original hypothesis or as an established general claim.

## (b) Mapping of analysis identifiers to the manuscript

The complete table is Appendix A of the PDF (`appendices/a_idmap.tex`). Summary:

| IDs | Where |
|---|---|
| P1, P2, P3, A1 (gate), A2 to A11, D1 to D10 | Section 4 (outcomes), Section 3 (methods), Appendix C (details), Appendix G (deviations) |
| A12 to A16 (session-mode pilots, detrend refits) | Section 5.4, Section 4 (detrended P2), Appendix E |
| A17 (timescales, variance shares, long horizons) | Section 5.1, Section 4 |
| A18 A (calibrated simulation), A18 B (latent model), A19, A20 | Sections 5.1 and 5.2, Appendix F |
| A21 (confirmatory, 74 mice), notes 13 and 14 | Section 4.3, Appendix D |
| A22, note 15 | Section 5.2, Appendix D |
| A23 | Section 5.2, Appendix D |
| A24 (swap, wheel/RT), A26, A27, A28, A34 | Sections 5.2 and 5.3, Appendix D |
| A25 and addendum, A32, A44, A33 | Section 5.4, Appendix E |
| A29 stage 1, stage 2 | Section 5.1 |
| A30 (pending), A31 | Sections 5.3 and 5.2, Appendix D |
| A35 | Section 6.3, Appendix F |
| A36 to A43 (all done) | Section 6.4 (A41 also Section 5.1), Appendix F |
| Notes 1 to 12 | Appendix G |

## (c) Major structural and interpretive changes relative to the archived report

Structure:
- Chronological order (registered results, then post hoc A17 to A20, then appendices per analysis) replaced by an
  argument: framework (Section 2), setting (3), horizon results (4), four competing explanations of the failure (5),
  controlled simulation (6), implications (7), discussion (8). The history is kept in appendices C to G, largely
  verbatim from the archive with cross-references updated, and an ID map (Appendix A).
- New mathematical framework (Section 2, Appendix B): population ridge-RRR solution; per-latent eigenvalues for RRR,
  ridge-whitened CCA and PCA; entry and exit conditions in horizon (critical horizon) and rank (closed-form boundary
  variance); multi-horizon and pooled-environment objectives; a formal separation of weak from structural
  non-identifiability. All checked numerically (`scripts/verify_equations.py`).
- Literature positioning: the classical sources of each result are stated (Anderson 1951, Izenman 1975, Reinsel and
  Velu 1998, Velu et al. 1986, Hotelling 1936, Box and Tiao 1977, Akaike 1975, subspace identification, Gaussian IB,
  SFA, DCA, time-lagged ICA), with no novelty claimed for them.
- New figures built from result files and closed forms (`scripts/make_figures.py`): analytic eigenvalue rule
  (labelled hypothetical), A29 stage 1 budget scatter, A41 planting, consolidated J0 controls (A23, A24, A26, A28 with
  control power), A32 rest vs task, A44 deceleration, A35 recovery grid, A36 exact phase boundaries, A37 learning curves,
  A40 nuisance-aware objectives. Reused: registered content figure, task-kernel and simulation figures, A21/A22/A23
  figures in appendices.
- Results added overnight and integrated into the argument: A34, A36 to A44, A29 stage 2 (with its post hoc
  decodability-corrected margin), A31, A33. The A41 planting is now the main empirical support for the capacity account
  (Section 5.1); A33 weakens the recording-contribution reading of A25 (Section 5.4); A31 leaves mouse specificity
  unsupported by the pre-specified test with a small post hoc lean (Section 5.2).

Interpretation:
- The A32 reading ("the mode stops because the task stops", arguing against recording causes) is replaced by the A44
  reading: the mode decelerates minutes before the task ends and advances with time, not trials; a decelerating
  time-driven process fits, recording settling and saturating neural processes alike.
- A22's tests are no longer called "confirmatory" anywhere (the archived appendix used that word for its pre-specified
  tests on an already-analysed pool).
- The variance-budget heuristic is identified as the strong-latent limit of the exact eigenvalue; the exact form adds a
  reliability factor that makes the prior's eligibility worse by roughly an order of magnitude (stated as a model
  property, not measured).
- The swap-corrected J0 is reported on matched summaries (mouse medians: 0.0007 vs 0.023, about 3%), correcting the
  archived "about a fifth" (which compared a sequence mean with a mouse median).
- A34 (new): no slow state of the tested kinds produces J0 at the analysis's detrend; its formal verdict is empty
  because no simulated state was as weak as the real choices allow.
- The P2 failure is framed as low diagnostic value of the test (capacity and identifiability), carefully separated
  from evidence about whether a belief is represented.

## (d) Claims that remain provisional or unsupported

- That capacity competition *explains* the P2 null: A41 (planting a prior-like latent into the real sessions) now shows,
  by its pre-specified rule, that the null is "consistent" with the variance budget for a latent of the prior's size (the 30 s
  subspace needs a 1% share, 5 to 8 times the prior's, while the planted direction itself is detected at 0.05 to 0.2%).
  This indicates (for random loadings) that the registered test would not have found such a prior; it does not show that the prior is
  represented, nor that capacity competition rather than absence is the actual cause. Caveats: random loadings (the real
  prior's loading may align differently with drift), 16 sessions, exploratory, and the fit was switched to a faster
  (verified bitwise-identical on one session; used for 134 of 432 cells) code path after interim results up to 1% had been seen (recorded as an amendment). The rank-dependent quantitative form
  was not supported: A29 stage 1 and stage 2 were inconclusive, and neither the registered nor the decodability-corrected
  margin predicts the entry rank (the prior enters the 30 s subspace in only 2 of 16 sessions up to rank 20).
- That the eigenvalue rule describes recovery beyond two orthogonal latents: A39 shows it is exact for independent
  orthogonal latents (also nonstationary ones) and fails in characteristic ways for correlated, coupled and rotating
  structure; A36 shows it is exact with orthogonal loadings at any rank, noise and ridge, and conservative (recovery
  easier than predicted, by about 0.1 to 0.3 log10 units) with overlapping loadings. Near the boundary A35's RRR agreement was 0.67
  and 0.33 (T = 20k and 5k).
- That whitening, multi-horizon, nuisance adjustment or multiple environments help: A40 (one configuration) found no
  unsupervised gain that survives N = 20,000 and large gains only with privileged information; multi-horizon gave no
  matched-capacity advantage in 1,600 conditions (A38);
  environments helped only with aligned loadings and failed on held-out environments when misaligned (A43). The draft also states analytic constraints (multi-horizon cannot beat the best
  single horizon with one nuisance; pooling is coherent averaging).
- A40 and A39 rest on one base configuration each (k = 1 or 2, p = 60, unit noise); generality across configurations is
  not established.
- That conclusions extend to nonlinear self-supervised objectives (CPC, world models): hypothesis only; the A42 pilot (one untuned recipe, one data seed) found networks lost a weak latent that RRR recovered, which cannot be generalised.
- That the session-time mode is a recording artifact, or neural: unresolved (A25 leaned recording but its amplitude finding did not reproduce in the original sorting, A33;
  the mode itself reproduces across sortings; A32 and A44 fit both recording settling and saturating neural processes).
- That the J0 association reflects the animal's own history: not established (fails the pre-specified swap null in A24 and, with many donors, in A31;
  A31 shows only a small post hoc lean in 8 many-donor sequences); that it is not movement: partly (halved by A26; A30 pending); mechanism: unsupported.
- Belief vs memory: not decidable with this design (structural non-identifiability).
- The reliability-factor point about the budget heuristic: a model statement; real activity is not orthogonal/isotropic.

## (e) Pending computational results and the sections awaiting them

| Analysis | Section(s) waiting |
|---|---|
| (A29 stage 2 incorporated about 07:40) | 5.1 |
| A30 (pose / nonlinear / lagged movement) | 5.3 (pending box), Appendix D.6 |
| (A31 incorporated about 07:05) | 5.2, Appendix D |
| (A33 incorporated about 07:55) | 5.4, Appendix E.3 |
| (methods study complete; A42 incorporated about 07:45) | 6.4, 7, 8 |
| (A39, A40 incorporated about 04:40; A36 about 05:10; A37 about 05:35; A38 about 06:00; A41 about 06:25; A43 about 07:30) | 5.1, 6.4, 7, 8 |

Only A30 remains. When it arrives, the A30 pending boxes (Section 5.3, Appendix D.6) need replacing and the sentences
on movement adjustment in Sections 5.3 and 8 and in the abstract ("roughly halved by movement adjustment") need
checking. Section 6 now has figures for A35, A36, A37 and A40; A38, A39 and A43 are reported in text only, and the
section is long and should be condensed once the thesis is chosen.

## (f) Preliminary assessment of the relation to existing literature

- **Classical and not new:** the population RRR solution and eigenvector characterisation (Anderson 1951; Izenman 1975;
  Reinsel and Velu 1998; reduced-rank autoregression, Velu, Reinsel and Wichern 1986); ridge RRR (Mukherjee and Zhu
  2011); CCA and past-future canonical analysis (Hotelling 1936; Box and Tiao 1977; Akaike 1975; CVA and subspace
  identification); that most predictable components of nonstationary series are slowly wandering ones (Box and Tiao);
  whitening as the remedy for variance dominance (CCA, SFA, time-lagged ICA, DCA, Gaussian information bottleneck);
  coherent averaging across environments; random-walk drift producing apparent structure in PCA (Antognini and
  Sohl-Dickstein 2018; Shinn 2023); the leakage of stimulus history into decoded priors (implicit in Findling et al.
  2025, since the prior is a function of past stimuli); pseudo-session nulls (Harris 2020).
- **Possibly useful, not claimed as novel:** the explicit reliability-weighted form of the per-latent eigenvalue and
  the observation that a weak latent's eligibility scales with the square of its variance under RRR (linear under
  CCA); the critical-horizon formula as a statement that horizons select by persistence relative to competitors. These
  are elementary; their value is in making a neuroscience design failure quantitative. A literature search should
  check whether they are stated in the subspace-identification or slow-feature literature before any claim is made.
- **Adjacent literatures the methodological thesis must engage:** behaviourally relevant latent modelling
  (preferential subspace identification, Sani et al. 2021; DPAD, Sani et al. 2024; TNDM, Hurwitz et al. 2021),
  which already argues that unsupervised latent models can miss behaviourally relevant dynamics and proposes
  prioritised objectives; task-informed world models and denoised MDPs (Fu et al. 2021; Wang et al. 2022; Zhang et al.
  2021), which make the "predicting observations captures distractors" point empirically in RL; identifiability in
  representation learning (Hyvarinen and Morioka 2017; Locatello et al. 2019); invariant prediction (Peters et al.
  2016; Arjovsky et al. 2019). The overlap with the PSID/DPAD line is the most important for positioning: a
  methodological paper would need to say clearly what it adds beyond "use behaviour to prioritise", e.g. a
  quantitative account of when unsupervised prediction fails and how design choices move the boundary.
- **IBL literature:** Findling et al. 2025 decode the prior brain-wide with pseudo-session nulls; the present results do
  not contradict theirs (the full population carries a prior-like signal here too) and add that, in this task, the
  decoded prior is not separable from short stimulus/choice memories.
- **Added after reading the methods-theory review's reading list (`research/predictive_relevance/READING_LIST.md`,
  used only as leads; novelty framing not adopted).** Verified against Crossref and now cited in Section 2.7: Jolliffe
  1982 (variance-ranked components can discard the response-relevant direction); Van Overschee and De Moor 1995 (the
  subspace-identification algorithms differ by weighting, which matters under order reduction); Husic and Noe 2019
  (slow processes in TICA-type objectives mask coordinates of interest; deflation); Lam and Yao 2012 (factor models from
  sums of lagged autocovariances). Bao et al. 2019 (spiked CCA phase transition) is cited next to Baik et al. 2005 for
  the finite-sample threshold. Not yet verified or cited, but flagged by the review as the closest formal precedents
  and worth reading before any novelty claim: Misra et al. 2024 and Efroni et al. 2022 (RL: action-free observation data
  cannot identify decision-relevant factors; self-prediction keeps the most persistent directions); Xue et al. 2023 and
  Robinson et al. 2021 (contrastive learning: a linear encoder learns a feature only if its variance is among the top
  ones; lower self-supervised loss can mean worse downstream error); Chechik et al. 2005 Theorem 3.1 (the CCA entry
  rule as a Gaussian-IB corollary; already cited); Johansen 1988 and Bykhovskaya and Gorin (cointegration as
  reduced-rank regression with nonstationary components, relevant to random-walk nuisance); Paul 2007 and
  Benaych-Georges and Nadakuditi 2011 (eigenvector overlap above the detection threshold, relevant to A37's post hoc
  N* regularity). If these say what the review reports, much of the methodological content is already established in
  other fields, and a methods paper's contribution would be the systematic neuroscience-facing map and the empirical
  case, not new theory.

## (g) Assessment of four possible manuscript directions

The final choice is the author's; this is a reasoned assessment against the evidence as of this morning.

**(i) Empirical neuroscience investigation, with a mathematical explanation of its methodological limitations.**
This is what the current draft most closely is, and the evidence supports it best today. Its strengths: a registered
study with a clear negative primary result and two positive secondary results (one replicated on 74 fresh mice);
extensive, honestly reported controls; a mathematical account that explains the failure with classical tools. Its
weaknesses: the main hypothesis failed; the positive history finding is an association that is shared across mice and
halved by movement; the session-scale mode's origin is unresolved; and the dataset has been analysed very many times.
As a neuroscience paper, the most defensible contribution is cautionary and methodological (how such tests fail and
how to budget for them), which some neuroscience venues value, but the empirical novelty is modest.

**(ii) Methodological investigation of predictive representation learning, motivated by the empirical case study.**
Potentially the stronger paper, but not yet established: its core content (A36 to A43) is now in (A36 to A43)
, and much of the linear theory is classical. It would become viable if the simulation study yields
non-obvious, robust findings beyond the eigenvalue rule, and if positioning against PSID/DPAD, SFA/DCA and the RL
distractor literature shows a clear gap. The IBL case would then be a motivating example, with A41 as the bridge (A41 is now done and supports the capacity account on real data).

*Update after A36, A37, A39 and A40 (about 05:45).* Several results now go beyond restating the rule, all in single
base configurations and all simulation-only: recovery that falls with more data just below the boundary (A37);
estimation failure at ratio 0.01 even when the population optimum recovers the latent, with a post hoc threshold of
about 2p divided by the latent's eigenvalue that resembles a spiked random-matrix detection threshold (A37, fitted
post hoc, not derived); window-mean removal acting as a high-pass filter that changes which latent is optimal (A37);
"recovery without identifiability" when normalised recovery is high but the absolute information is negligible (A39);
contaminated nuisance proxies acting as labels (A40); differencing that helps in the population and fails at
N = 20,000 (A40); and overlapping loadings making recovery easier than the rule predicts (A36). Most are recognisable
consequences of known theory (partial covariance, prewhitening, spiked-model detection, high-pass filtering), so their
value would be as a systematic, quantitative map for neuroscientists rather than as new theory. This makes (ii) more
plausible than it was at 04:20 (and A41 now supplies the bridge to real data), but the generality across
configurations is untested (the nonlinear pilot A42 found no benefit of expressivity with one untuned recipe), and the literature check (especially subspace identification, spiked models for
cross-covariance/CCA, and the PSID/DPAD line) has not been done.

**(iii) Two manuscripts, if the methodological work becomes an independent contribution.** Reasonable only if (ii)
materialises. The empirical paper would then be shorter (registered study, A21, the history association with its
controls, the session-mode characterisation, and the budget/identifiability explanation), and the methods paper would
not depend on the IBL data. Risk: the empirical paper on its own is mostly negative and may be hard to place; splitting
also forces deciding which paper owns the mathematical framework (probably the methods paper, with the empirical paper
citing it).

**(iv) A revised neuroscience-centred manuscript, if outstanding empirical analyses reveal a substantial new result.**
The only pending empirical analysis (A30) is a control; it is not designed to produce a
new positive neuroscience finding. A31 has now reported "not detected" for a mouse-specific component (with only a small post hoc lean), and A33 found that the mode reproduces in the original sorting while the amplitude finding does not, which leaves the origin of the mode open.
None of this makes the block-belief question answerable; that needs a new experiment. On present evidence (iv) is the least
likely outcome.

**Overall:** today, (i) is the honest fit; (ii)/(iii) have become more plausible with A36 to A41 and A43 (summarised above) but depend on generality across configurations (each part used one or a few base configurations) and on a literature check
of the PSID/DPAD and SFA/DCA lines; (iv) is unlikely given what is pending.

## (h) Problems and doubts found in the underlying analyses and records

None of these was fixed in analysis code; they are reported for the author.

1. **"About a fifth" (A24 note, archived report).** The swap-corrected J0 (+0.005) is a *sequence mean*; A23's
   pseudo-corrected J0 (0.023) is a *mouse median*. On matched mouse medians the swap-corrected value is 0.0007
   (`results_a24/summary.json`, `swap.corrected_mouse_median`), about 3%, not a fifth. The manuscript reports both.
2. **A29 stage 1 margin floor.** 6 of 16 sessions have a non-positive pseudo-corrected prior variance V; the script
   floors V at 1e-6, so their margins (about -14 to -15) are set by the floor and occupy the low end of the Spearman
   correlation. The summary field `median_V_pct_of_units` (0.082) is the median of V summed over z-scored units, not
   a percentage.
3. **Budget heuristic.** The budget used for P2 and A29 is the strong-latent limit of the RRR eigenvalue; the exact
   orthogonal-model eigenvalue has an extra reliability factor (signal over signal-plus-noise-plus-ridge along the
   latent's direction), roughly 0.1 for the prior. A29 stage 2's margin uses the same heuristic, so its predicted entry
   ranks were optimistic (8 false prior entries; overstated by about 2.5 nats); adding the factor overcorrected.
4. **A34 plausibility.** For lapse states the rule used the easy-error ratio (all far outside the window), but their
   signed-error ratios (1.16 to 1.56 in `results_a34_gate/rates.csv`) are partly inside the 1.0 to 1.5 window. The
   verdict is unchanged under the rule as written, but a reader could ask why the signed ratio was not used.
5. **Multi-horizon (A38).** The "medium latent wins only under the sum" phenomenon depends on the horizon set: in a
   check here it occurs for {1,2,4,8} but was not found for {1,4,16,64} or {1,...,128} on the same variance grid.
   This agrees with the A38 pre-run analytic note (impossible with equal-variance orthogonal nuisances).
6. **A35 rule form.** The A35 rule omitted the ridge and used unit noise; A36 uses the full form. Near-boundary
   agreement for RRR (0.67 and 0.33) rests on 9 cells.
7. **Archived A22 appendix** headed its pre-specified pool results "Confirmatory results"; relabelled here.
8. **A32 interpretation** is superseded by A44 (a pointer is already in `AMENDMENTS.md`).
9. **A28's descriptive reading** (the mouse-specific centred swap score is significant only without drift removal) is
   contradicted by A31 with many donors (no-detrend score not significant; a small post hoc lean appears at the 20 min
   detrend instead). A28's no-detrend result may have rested on the few-donor sequences. The manuscript now says so in
   Sections 5.3 and 5.2.
10. **Reliability factor, found independently.** The methods-theory review (`research/predictive_relevance/`, §4.3)
   independently identified the same missing factor in the A29 margin (the decodability term a^T C_lambda^-1 a, at
   most 1). AMENDMENTS.md now specifies a post hoc corrected-margin secondary for A29 stage 2; its result: it removed some false entries but placed the two real prior entries 7 and 10 ranks too late, so neither margin is a quantitative predictor.
   Remark 1 of the manuscript states the orthogonal-model version of this factor.
11. **A41 code path.** The fit was switched to a faster code path after interim results up to the 1% share had been
   seen; verified bitwise identical, recorded as an amendment. Mentioned in Section 5.1.
