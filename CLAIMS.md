# Claims and the evidence for each

This file lists every substantive claim the project makes or has made, with its evidence, its status and what is
still open. `RESULTS.md` has the numbers and `AMENDMENTS.md` the full record (preregistrations, gates, result notes,
corrections); nothing there has been removed.

## How to read the status column

Every claim is labelled by the *kind* of evidence behind it, and by how the analysis stood in time:

- **Registered**: specified before the main analysis (`AMENDMENTS.md` A1 to A11; 16 MOs sessions, 13 mice).
- **Confirmatory on fresh data**: specified in advance and run on data no earlier analysis had touched. Only A21 on
  the 74-mouse pool qualifies.
- **Pre-specified, exploratory**: written before its own outcome, but run on data already analysed (A22 onwards on
  the pool), or post hoc relative to the registered study. Such results are not independent confirmation.
- **Descriptive**: no test, or a test chosen after seeing the data.

Three levels of claim about a neural signal are kept apart:

- **Raw predictive improvement**: a variable improves held-out prediction of activity over a model without it.
- **Null-relative association**: the real variable does better than matched artificial versions (pseudo-sessions,
  other mice), whether or not it beats the model without it.
- **Mechanistic identification**: evidence for *which computation* produces the signal.

## Claims

| # | Claim | Kind of evidence | Status | Key numbers | Main open issue |
|---|---|---|---|---|---|
| 1 | In MOs, subspaces fitted at 0.5 s and 30 s horizons differ more than chance | Registered (P1) | Supported as registered; not evidence of two distinct, stable subspaces | +12.7° over the 0.5 s floor, +3.6° over the 30 s floor; Holm p 0.0026; 11 of 13 mice. But the 30 s split-half angle (68.0°) equals covariance-matched chance (67.9°), the 0.5 s subspace contains 92% of the 30 s subspace's leading direction, and the registered output-basis sensitivity analysis fails (1.0° below the 30 s floor, p 0.96) | P1 is what "the 30 s fit is mostly noise" predicts on its own: short-lag subspaces reproduce across halves and long-lag ones do not |
| 2 | Longer horizons carry less early post-stimulus task information, largely related to choice and movement | Registered (P3); confirmatory on fresh data (A21 H2, which measures side information beyond a choice-only model) | Supported for the registered measure; the registered measure is not a stimulus measure | P3 Holm p 0.0061 (10 of 13 mice). Audit (7 Dec, post hoc, real scores only): movement starts inside the 0 to 0.5 s window on 90% of decoded trials and 90% are correct; choice decodes as well as side and falls as much (AUC 0.74 to 0.65, p 0.005); side beyond choice is small (0.019) and its fall not significant (p 0.064); on error trials the side decoder is at chance (median AUC 0.51). A21 H2, confirmatory run: median slope −0.0005, 52 of 74 mice, Holm p 0.002 (post hoc rerun −0.0006, 55 of 74, Holm 0.0008); dependence audit (post hoc): P3 direction in 4 of 5 stimulus sequences (sign-flip p 0.0625; 5 sequences cannot give significance unless all agree) | Fails at d = 3 and after the quadratic detrend in the registered study; A21's choice-controlled effect is tiny (about −0.004 AUC) and brain-wide, not MOs; A21's gate could not show that H2 can fail |
| 3 | Longer horizons carry more block-prior information | Registered (P2); confirmatory on fresh data (A21 H1) | Not detected (P2); A21 H1 pre-set reading inconclusive and, read post hoc, not a valid test. The null is bounded, not evidence of absence (claim 4) | P2 Holm p 0.89, 4 of 13 mice; power below 80% for rises up to 0.20, larger than the full population's own score. Every subspace at every horizon tracks session time; the drift probe flags 14 of 16 sessions for 30 s and, applied post hoc, 15 for 0.5 s, so by the proposal's rules the outcome is its "slow subspace is drift" case (report a negative result on long-lag objectives). Its "no dissociation across lags" case required Analysis 1 (P1) to show the subspaces coincide, which P1's pass does not; read post hoc, the 92% nesting, the failed output-basis P1 and the chance-level 30 s floor bring the outcome close to that case too. Registration's null-P2 note: nested (92% of the 30 s leading direction), complements do not differ (p 0.39), neither subspace significant at rank 5 (Fisher 0.15, 0.12), but at rank 10 the 0.5 s subspace is (0.044) and 30 s is not (0.19). A21 H1, confirmatory run: median slope +0.0002, 38 of 74 mice, Holm p 0.91, capped at inconclusive (six-trial memory plus drift gives false rises, 0.69 to 0.99). Post hoc: its positive control G0 used raw O-RRR (drift-free prior rises, 0.93 to 1.00); under H1's O-CCA-nr the same prior gives rejection 0 and a negative slope, so G0 under H1's objective would have stopped H1 and H3; low-rank drift makes the prior rise (0.64), per-unit drift does not (0.00 to 0.15). The rerun's CAP fall is not interpreted; no fall is claimed for P2 | The pre-specified analyses could not have detected a prior of the estimated size (claim 4); a horizon contrast cannot see a signal both subspaces share; FU-B shows P2 detects a slow plant at 0.5% (10 of 13 mice, p 0.002) |
| 4 | Low-dimensional unsupervised subspaces of these recordings are too insensitive to detect a prior-like signal of the estimated size (originally: variance-ranked prediction favours session drift over the prior) | Planting into real activity (A41, pre-specified exploratory); post hoc calibration, dose-response and like-for-like bound (scripts/91, 92); simulation (A17, A18, A20, A35 to A43); rank sweep (A29 stage 2) | Supported under the stated signal assumptions; not specific to temporal prediction; not a predictive account | A41: sessions detecting at 0.05 to 2%: 0, 0, 1, 6, 11, 15 of 16; 50% per-plant detection share 0.55% (0.38 to 0.84%) for 30 s, 0.73% for 0.5 s, 0.85% for PCA, 0.03% for the planted direction (post hoc probit); paired session bootstrap (scripts/93): 30 s lower than PCA by 0.06 to 0.55 percentage points, not distinguishable from 0.5 s; fitted per-plant detection at the prior's estimated strength near the nominal false-positive rate (the unfloored probit's 5%, 3%, 0.2% fall below the rule's 6.6% null rate and are not estimates of reduced detection); post hoc floored probit (floor fixed at 6.6%, scripts/94): 50% shares 0.63% (0.44 to 0.92%), 0.87%, 0.91%, probabilities at the cross-validated median 7.3%, 6.7%, 6.6% (at the floor by construction, not separate evidence of chance-level sensitivity); zero-share exceedance 3, 2, 1, 5 of 48 plants, consistent with the common 6.6% (binomial p >= 0.24; 30 s vs PCA Fisher p 0.62), exchangeable by construction. Upper bound (post hoc, like for like, scripts/92): the real prior's 30 s score lies below plants of 1% (11 of 13 mice, p 0.024; 5 of 5 sequences, p 0.031) and of 2% or more (13 of 13, p 0.0001), not below 0.5% (p 0.42); the earlier P2-based bound (0.5%) is superseded (driven by the real prior's fast 0.5 s component). Prior-associated variance: pre-specified 0.19% (−0.03 to 0.55%, 9 of 16 positive); cross-validated with whole-session z-scoring 0.15% (0.08 to 0.42%, 13 of 16 positive, sign p 0.011, 7 significant). Per-session calibration on plants (factors 1.65 and 1.56): planted-share equivalents 0.083% (0.041 to 0.20%) cross-validated and 0.14% (−0.01 to 0.35%) pre-specified; 50% detection share over the cross-validated equivalent 6.6 (2.1 to 17 sessions; 2.5 to 10 sequences). A29: 2 of 16 entries, chance rate 11% (p 0.52) | Plants are task-independent with dense random loadings; the prior-associated variance includes previous-trial responses; no reliable full-population planting reference. FU-B (prior's own loading) "consistent"; rank 10 at most one grid step more sensitive; history windows and PSID not more sensitive at matched false-positive rates. The scripts/91 numbers (1.29 conversion, the 0.14% equivalent of the within-half cross-validated estimator, "about four times", P2 bound at 0.5%) are superseded. Decoder blow-ups in 7 sessions count as non-detections; without them the 50% shares are 0.44%, 0.55%, 0.82% (scripts/93, sensitivity only) |
| 5 | The session-time mode is a recording artifact | Exploratory (A12 to A16, A25 and addendum, A32, A33, A44) | Not established; origin open | A25: amplitude-stable units lose elapsed-time decoding (readings "mixed"). A33: the mode reproduces in the original spike sorting (median correlation 0.976, 15 sessions), but the amplitude finding does not (3 of 5 informative sessions, p 0.5). A32: the mode does not continue into post-task spontaneous activity (positive slope in 3 of 14). A44 (post hoc): it decelerates a median 6.75 min before the task ends (3 of 14 breakpoints at the search limit, so censored); movement does not track it. A44's "time, not trials" test is uninformative (its time term is positive by construction); per-trial and per-minute models each fit better in 7 of 14 sessions, so time and trials cannot be separated (audit, 7 Dec). A33's cross-sorting correlation is nearly guaranteed once both sortings track time | Recording settling and a slow neural process both fit; a drift-corrected re-sort (raw data, GPU) or a cross-probe comparison would discriminate |
| 6 | Pre-stimulus activity carries a short memory of recent stimuli and choices | Pre-specified, exploratory (A22; pool already analysed by A21) | Supported as a null-relative decoding signal (held-out R² above the pseudo-session median; raw R² not separately established) | Stimulus memory peaks at 4 trials (median corrected R² 0.021, 59 of 74 mice); choice memory at 2 trials (0.024, 62 of 74) | Which of the correlated memories, and whether it is a belief, cannot be separated (claim 9) |
| 7 | Mice's choices follow their own recent choice history more than the ideal prior | Behaviour only (A22, A23 D3) | Supported for choice history; "do not use the ideal prior" not established | 160 of 161 sessions better fitted by stimulus-and-choice memories than by the ideal prior alone; but the ideal prior was never combined with a choice memory, and like for like a stimulus memory beats the ideal prior in 132 of 161 sessions by only 0.006 nats per trial (audit, 7 Dec); linear beats Bayesian latents in 120 of 161 (same asymmetry) | Behaviour model is stationary within a session; an ideal-prior-plus-choice-memory model is untested |
| 8a | Raw predictive improvement: the choice-selected history latent predicts held-out activity better than no latent | Pre-specified, exploratory (A23) | Not supported in most pairs | Raw gain positive in 38% of pairs (median -0.014 nats per trial); best activity-selected latent positive in 27% | Typical effect is smaller than the model's own overfitting cost |
| 8b | Null-relative association: activity tracks the real choice-selected latent more than pseudo-session latents | Pre-specified, exploratory (A23; controls A24, A26 to A28) | Supported as an association | Rank +0.097, 11 of 12 sequences, Holm p 0.002; survives wheel/RT control (+0.088, p 0.0007); survives video movement and arousal adjustment at about half size (+0.065, p 0.013; corrected 0.021 to 0.010); drift sweep cannot distinguish (A28; its profile weakly suggests a drift-aligned part). FU-D1 (previous-trial covariates, +0.071, p 0.011) is not interpreted: its adjustment uses the real session's covariates for real and pseudo latents alike and raised the rank by about +0.04 on activity with no history signal in a partial audit check; A26 may carry a weaker version of the same bias (untested). A30: the registered fuller movement model is numerically invalid (squared covariates extrapolate; 53 of 456 pairs beyond ±5 nats) and is not interpreted; a post hoc version without squares (pose, lagged movement) adds nothing beyond A26 (+0.048, p 0.036, all pairs; +0.043, p 0.074, pose-complete pairs) | Largely shared across mice on the same stimulus sequence (claim 8c); a regularised nonlinear movement model is untested |
| 8c | The association is specific to the mouse's own choice history | Pre-specified, exploratory (A24 swap null; A31 many-donor swap null) | Not supported by either pre-specified test | A24: swap rank −0.083, p 0.98. A31 (median 79 donors, centred score): −0.001, p 0.51 with the 20 min detrend; +0.030, p 0.099 without; −0.015, p 0.62 with movement covariates. Post hoc, 8 sequences with many donors: +0.053, 7 of 8, p 0.008 with detrend; +0.017, p 0.016 with movement; −0.004 without detrend (same restriction and target mice as A24's post hoc check, so not independent) | The post hoc lean reverses A28's pattern (it appears with detrend, not without); 4 sequences still have 2 to 6 donors; a mouse-specific part would not be history-specific, since a mouse's own slow state is also mouse-specific |
| 8d | The association is produced by a shared slow state (engagement, arousal) rather than history | Simulation gates (A27, A34) | Not supported for the forms tested; not excluded at realistic strengths | A27: a stationary AR(1) bias state rejects J0 only at 3 to 6 times the slow choice bias real mice show (at most 0.6% at the nearest plausible strength). A34: ramping or stepped bias, AR(1) lapse states and lapse ramps produce no rejection at A23's 20 min detrend; without detrend a bias step rejects in 100% of resamples | A34's plausibility check was empty (every simulated state changed behaviour 2.4 to 7.8 times more than real mice), so realistic-strength states were not tested; one unexplained anomaly at the 5 min detrend |
| 9 | Activity carries a Bayesian block belief rather than a linear memory (or the reverse) | Pre-specified, exploratory (A22 K1, A23 J1) | Inconclusive; the tests have no power at this signal size | A23 J1 power 0.01 at the pool's size; in this task a 4-trial memory explains 87% of the ideal prior's variance and 7 memories 90%; FU-PSID2 (pre-specified): supervised PSID detects both the prior (0.46, 9 of 13, p 0.024; raw held-out R² positive in only 4 of 16 sessions) and a 4-trial stimulus memory sharing 87% of its variance (0.59, 12 of 13 mice, p 0.0006), not the previous side (p 0.14) and nothing beyond memory (p 0.85, little power); null percentiles 0.93 vs 0.97, paired two-sided p 0.055 (2 higher, 7 lower, 4 tied; scripts/94). Because the targets are so correlated, the analysis cannot distinguish them. A21 gate (scripts/94, alpha 0.05, 10,000 resamples): a rising prior slope never appears without drift (0), and with low-rank drift appears for a prior (0.83) and for stimulus memory without a prior (0.66 to 0.69), against 0.08 for drift alone: an analysis-level specificity failure, not evidence that memory reproduces a belief representation | Limit of the task design (note 15); most directly tested with block statistics that change within animals |
| 10 | Activity and choices follow different history variables | Pre-specified, exploratory (A23 J2) | Not established; the test failed its gate | J2 false positives 0.78 | Choice-side latent selection is imprecise |
| 11 | Mechanism: which computation produces the history signal | None | Not established | none | No analysis here can identify it (claims 9 and 8d) |
| 12 | The scalar ranking rule (keep the latents with the largest per-latent predictive eigenvalue) describes the population RRR/CCA solution, and therefore which latents a predictive subspace recovers | Simulation, pre-specified exploratory (`METHODS_STUDY.md` A35 to A43) | Exact only for independent latents with orthogonal loadings (a property of the block structure, not a discovery); fails otherwise | Overlapping loadings: exact boundary below the rule's in 83% to 88% of cells (by a recovery-0.5 criterion without the chance condition, which random subspaces also meet in about a quarter of these cells), by up to 1.13 (RRR) and 1.71 (CCA) log10 units; a rotating nuisance loading makes the rule optimistic by up to 2.3; a latent driving a strong observable makes it pessimistic by more than 2. Finite samples: the population can recover a latent the estimate misses at 200,000 samples (A37 case 1); where crossings occur, the 50% point lies near c·p/μ_z with c about 1 to 3.3, measured only where the rank covered every latent (post hoc; an analogy to spiked-model thresholds, not a derived result). Multi-horizon sums never beat the best single horizon at matched rank in the A38 grid; an analytic construction where they do was verified (FU-C). FU-C traces every rule failure in two-latent families to loading overlap or latent correlation, all in the latent's favour; with three nuisances overlap also makes the rule optimistic in some cells (up to 0.57 log10 units for CCA) | Not a new theory; each failure follows from the covariance structure. Normalised recovery can be high at negligible absolute R², so recovery claims need absolute R² beside them |

## What would change these readings

- **Claim 8b** would weaken to "explained by movement" if a regularised (for example winsorised or penalised)
  nonlinear movement model, specified in advance, removed what remains after A26. A30's registered fuller model could
  not answer this because it was numerically invalid; its post hoc linear version without squares changed nothing.
- **Claim 8c** now rests on A31's pre-specified test with adequate donors where the data allow, which detected
  nothing. The post hoc lean in the 8 well-donated sequences would need an independent set of target mice to become a
  claim, and even then it would not separate history from a mouse-specific slow state.
- **Claim 8d** is not excluded at realistic strengths. A34's simulated states were all far stronger than real
  behaviour allows; a state calibrated to real behaviour statistics is the missing test.
- **Claim 5** would be settled by a drift-corrected re-sort from raw data, by units tracked across days, or by
  comparing the mode across simultaneously recorded probes (a recording process need not be shared across probes; a
  brain state should be). A33 used the original sorting, which is not a drift-corrected re-sort.
- **Claims 9 and 11** need different data, such as the same animals under different block statistics, where a
  belief must change its effective memory length and a fixed memory need not.
- **Claim 4** would become specific to temporal prediction only if a horizon-sensitive comparison (for example
  plants along realistic loadings, or history-window encoders, as in the A42 pilot) showed the 30 s subspace losing
  signals that other subspaces keep. As it stands, A41 shows absolute insensitivity common to the 30 s, 0.5 s and PCA
  subspaces. It would become predictive only with a margin that accounts for overlap with drift directions, tested
  with an entry criterion whose chance rate is well below A29's 11%; A29 stage 2 could not decide.

## Where this leaves the project

The original hypothesis (longer horizons isolate the block prior) was not supported: the pre-specified test did not
detect the predicted horizon advantage, every subspace decoded elapsed session time (raw cross-validated R², interleaved chunks, no null; random subspaces 0.64), and A21's
confirmatory test could not test the prior (pre-set reading inconclusive; post hoc, its positive control used another
objective). The null is bounded rather than uninformative (claim 4): under the stated signal assumptions single slow,
task-independent injected signals were detected half the time at about 0.55% planted share and in a majority of sessions
from 1%; across mice, the real prior's 30 s score was lower than that of injected signals of 1% or more (a group-level
exclusion under the injection model, not a detection probability); the prior's own signal is estimated at about 0.08% on
that scale (post hoc; 0.04 to 0.20%), where recovery was not demonstrated. Specificity is also limited (claim 9): a stimulus memory reproduces much of the prior's score in
simulation, stimulus memory with drift produces A21's rising-slope signature, supervised PSID cannot distinguish the
prior from a correlated stimulus memory, and within one block structure a belief cannot be told from a fixed
memory; that is a limit of the design, not a demonstration of non-identifiability. The registered "current stimulus"
result (claim 2) is mostly choice and movement information. The simulation study (claim 12) explains when a
variance-and-persistence ranking describes a predictive subspace; A29's session-by-session test of it was uninformative.
The one positive neural finding about history (claim 8b) is an association relative to null histories, reduced by
measured movement, and not shown to be mouse-specific. The session-time mode tracks elapsed time or trials (not
separable) and decelerates, of open origin.

The course report (`course_report/` on branch `redesign-a21`) states these claims at these strengths. The
comprehensive technical report (`manuscript/` on branch `manuscript-rewrite`) was deliberately left unchanged and
predates the 7 December audit; where they differ, this file and the course report take precedence.

## Provenance

The registered analyses (A1 to A11), every amendment and gate, and every result note are kept unchanged in
`AMENDMENTS.md`. Earlier wordings of A22 and A23 as "confirmatory" are preserved there and in the git history; the
summaries in `RESULTS.md`, `README.md`, the report and the slides were revised on 5 December. On 6 December claims
2 to 5 and 8b to 8d were updated with the overnight analyses (and claims 3, 4 and 12 later the same day with the
follow-ups in `FOLLOWUPS_2026-12-06.md`) (A29 stage 2, A30 to A34, A41, A44), claims 2 and 3 were
corrected to report A21's confirmatory run rather than its post hoc rerun, and claim 12 (the simulation study) was
added; the previous wording is in the git history.

On 7 December an adversarial audit (`reports/audit_2026-12-07.md`; checks in `scripts/90_audit_checks.py`, outputs in
`results/audit_2026-12-07/`) led to corrections of claims 2, 3, 4, 5, 7, 8b and 12 and of the summary above: what P3
measures, the reading of the A21 gate, the uncertainty of the prior-associated variance, the A44 time-versus-trials
test, the behavioural comparison, FU-D1's null and the A36 recovery criterion. The previous wording is in the git
history. The same day a design and interpretation review (`reports/design_review_2026-12-07.md`; checks the report
cites in `scripts/91_design_review_checks.py`, outputs in `results/design_review_2026-12-07/`) led to the reframing of
claims 1, 3 and 4 and of the summary: the registered outcome read by the proposal's pre-specified rules, A21 H1's
positive control, the bound P2 sets, the cross-validated prior-associated variance with a dose-response threshold, and
A29's chance entry rate. A second review of that draft found errors in it, corrected on the same day with
`scripts/92_restructure_checks.py` (outputs in `results/restructure_2026-12-07/`): the conversion between measured
variance and planted share is now calibrated per session, the cross-validated estimate uses whole-session z-scoring, the
upper bound comes from the 30 s score compared like for like (about 1%, not 0.5% from P2), and the drift flag is reported for both
subspaces. The course report was restructured around sensitivity and specificity; the earlier version is
preserved at tag `course-report-pre-restructure-2026-12-07`. A dependence audit (shared stimulus sequences, repeated sessions; `scripts/93_dependence_audit.py`,
outputs in `results/dependence_audit_2026-12-07/`) calibrated the Fisher-combined gate under sequence sharing
(false-positive rate 0.04 at nominal 0.05; observed statistic above all 200 replicates), repeated the registered tests at
sequence level (P1 5 of 5 sequences, P3 4 of 5, p 0.0625; P2 1 of 5), and recorded decoder blow-ups in the A41 plants.

Final checks (`scripts/94_final_checks.py`, outputs in `results/final_checks_2026-12-07/`) recount the confirmatory
pool's sessions on registered sequences over the 161 analysed sessions (121, not 122), recompute the A21 gate rates
for every condition at both alpha levels with 10,000 resamples (the gate's own decisions used its saved run), save the
PSID null-percentile comparisons, fit the floored detection curve, test the zero-share exceedance rates, apply the
mouse-level test to the registered prior scores, and save the A31 eight-sequence rows and the follow-up values quoted
in the report.

A last pre-submission review (7 December) led to further corrections in the report, with new checks in
`scripts/95_review_checks.py` (outputs in `results/review_checks_2026-12-07/`). The confirmatory pool contains no MOs
recordings (456 pairs in 118 other regions), so A21 tested the predictions in other regions rather than repeating the
MOs test; the report now says so wherever the 74 mice appear. The detection probability at the prior's estimated
strength is near the false-positive rate only at the cross-validated estimate (4.7% unfloored); at the in-sample
estimate it is 11.5% (9.8% floored; `results/final_checks_2026-12-07/summary.json`). The detection rule's
false-positive rate is 6.6% for normal or exponential scores and 3.45/51 (6.8%) for uniform scores. The FU-A horizon
contrast for the prior was positive at rank 10 for past-future CCA (one-sided p 0.0068, uncorrected;
`results_fu/history/summary.json`), and the registered 0.5 s subspace detects the prior across mice (p 0.040) while
the 30 s subspace does not (p 0.73). The comparison of the prior's estimated size with the detection thresholds is now
stated as bounding a slow, plant-like prior signal.

A third pre-submission review (7 December) led to factual corrections, with checks in `scripts/96_round3_checks.py`
(output `results/review_checks_2026-12-07/round3.json`). The A22 residual target K1 is the prior beyond seven stimulus
and seven choice memories, not fourteen stimulus memories. On null percentiles, supervised PSID detected the previous
trial's side (median 0.84, 11 of 13 mice, one-sided p 0.002), although not on corrected R^2 (p 0.14). The in-sample
prior-associated variance was first computed post hoc (A17); only its comparison with the detection share was
pre-specified (A41). On the main A41 injections the group P2 test is positive at 0.5% (11 of 13 mice, p 0.0006) but
not at 0.2% (8 of 13, p 0.21). The A38 search size (181,170) is now counted from the code's grid. The A34 behaviour
ratios (2.4 to 7.8) are relative to each mouse's stationary behaviour model (real mice 1.03 and 0.62). Post hoc is
defined by when an analysis was designed, not when it was written down. H2 is labelled as side information beyond choice.
The abstract's ranking statement names its conditions (independent latents, orthogonal loadings, isotropic noise).

An errata revision (8 December) followed a further review; new checks are in `scripts/97_errata_checks.py` (output
`results/review_checks_2026-12-07/errata_2026-12-08.json`). The version submitted on 7 December is preserved at tag
`course-report-final-2026-12-07`. At the upper ends of the prior-associated variance intervals (0.20% cross-validated,
0.35% in-sample) the 30 s subspace's fitted per-plant detection probability is 18% and 35% unfloored, 14% and 27%
floored. As a group test over mice the 30 s subspace's corrected injection score is not significant at 0.5% (10 of 13,
p 0.25) or below and is from 1% (11 of 13, p 0.020). In the three sessions with the largest cross-validated estimates,
two (0.44%, 0.36%) detected most 0.5% plants but not the real prior, and one (0.61%) detected the real prior and its 1%
but not its 0.5% plants: the calibration assumption holds unevenly. H2's median slope (-0.0005 AUC per doubling)
implies about -0.004 over 0.5 to 60 s. The A34 behaviour ratios are 2.4 to 7.8 for bias states (signed errors) and 2.7
to 6.5 for lapse states (easy errors), each on the measure the state targets. The conditional exclusion is stated as
holding under the injection model only, not as a general upper bound. K5 (activity follows the mouse's fitted prior no
better than the Bayes-optimal prior; power 0.54 to 0.99) is reported in the Discussion.

An editorial compression (8 December) shortened the main text by about 22% without new analyses or claims. Details
removed from the main text were moved to the supplements where they were not already there: the per-method detection
probabilities, the 30 s group detection test and the three-session calibration check (Supplement E), and the raw
held-out R^2, complement test, rank-10 Fisher test and elapsed-time scores (Supplement C). The uncompressed version is
preserved at tag `course-report-final-2026-12-08`.

Wording fixes after the review of `course-report-final-v3-2026-12-08` (8 December; no new analyses). The 90% is what a
linear function of past stimuli explains of the prior. Stimulus memory with drift reproduces the confirmatory signature
only in simulation. PSID detects both the prior and a correlated four-trial memory (two-sided paired p 0.055 on null
percentiles, post hoc) without showing that either is carried better, equally or by the same computation. The drift
probe also flags 15 of 16 sessions for the 0.5 s subspace (post hoc), so it is not specific to long horizons. The
injection thresholds are post hoc fits; P2 on the main injections is post hoc, and its slow-versus-shuffled
discrimination comes mostly from the 30 s subspace losing the shuffled plant. The behavioural memories' time constants
are selected on the same cross-validated likelihood used to compare them with the parameter-free prior, so their
0.006-nat advantage may partly be selection. The A27 bias-state ratios were 1.54 to 5.82 (real 0.99).
