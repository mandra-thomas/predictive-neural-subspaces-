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
| 1 | In MOs, subspaces fitted at 0.5 s and 30 s horizons differ more than chance | Registered (P1) | Supported, but thin | +12.7° over the 0.5 s floor, +3.6° over the 30 s floor; Holm p 0.0026; 11 of 13 mice | Mostly reflects short-lag subspaces reproducing across halves and long-lag ones not |
| 2 | Longer horizons carry less early post-stimulus task information, largely related to choice and movement | Registered (P3); confirmatory on fresh data (A21 H2, which measures side information beyond a choice-only model) | Supported for the registered measure; the registered measure is not a stimulus measure | P3 Holm p 0.0061 (10 of 13 mice). Audit (7 Dec, post hoc, real scores only): movement starts inside the 0 to 0.5 s window on 90% of decoded trials and 90% are correct; choice decodes as well as side and falls as much (AUC 0.74 to 0.65, p 0.005); side beyond choice is small (0.019) and its fall not significant (p 0.064); on error trials the side decoder is at chance (median AUC 0.51). A21 H2, confirmatory run: median slope −0.0005, 52 of 74 mice, Holm p 0.002 (post hoc rerun −0.0006, 55 of 74, Holm 0.0008) | Fails at d = 3 and after the quadratic detrend in the registered study; A21's choice-controlled effect is tiny (about −0.004 AUC) and brain-wide, not MOs; A21's gate could not show that H2 can fail |
| 3 | Longer horizons carry more block-prior information | Registered (P2); confirmatory on fresh data (A21 H1) | Not supported (P2); inconclusive, capped by its gate (A21) | P2 Holm p 0.89, 4 of 13 mice. A21 H1, confirmatory run: median slope +0.0002, 38 of 74 mice, Holm p 0.91, capped at inconclusive because the pre-data gate showed false rises with a six-trial stimulus memory plus calibrated drift (worst-case rate 0.69 for the selected decoder D1, 0.89 to 0.99 for the others); its power (0.64) was also below the 0.8 an informative null required. Audit reading of the same gate (post hoc): every no-prior condition contained drift; a real prior without drift gave a never-significant, negative slope under the confirmatory objective (rejection 0 for every decoder), rising only with drift added, and rising without drift only under raw RRR; so H1's sign was set by drift and nuisance removal, and H1 was not a valid test of the hypothesis. The post hoc rerun's negative interval (−0.0060 to −0.0016) comes with a different selected decoder (coding-direction capture) and is not a confirmatory result; its fall is not interpreted (a history target without a prior falls the same way, and median-corrected pool tests for this decoder reject a fall 13% to 18% of the time under the null; design review, 7 Dec). No fall is claimed for P2 either (the residual interval below zero is in an unregistered direction and decoder-dependent) | A41 shows the real prior's median prior-associated variance is below what any tested five-dimensional subspace detects in these recordings (claim 4), so P2 says little about the hypothesis either way. FU-B (6 Dec, pre-specified exploratory) shows the P2 contrast itself is not insensitive by construction: it detects a slow planted latent, and distinguishes it from a temporally shuffled one, from a planted share of 0.5% (median P2 0.26, 10 of 13 mice, p 0.002), several times the prior's share |
| 4 | Variance-ranked prediction favours session drift over the prior | Descriptive and simulation (A17, A18, A20); planting into real activity (A41, pre-specified exploratory); rank sweep (A29 stage 2) | Supported as a statement about absolute sensitivity at the median estimate, with wide uncertainty; not as a predictive account, and not specific to temporal prediction | The pseudo-corrected variance associated with the decoded prior is 0.19% to 0.21% of activity variance (an estimate of prior-associated variance, not of the strength of an explicitly represented belief, which is unknown). It is poorly determined: 7 of 16 session values are below zero, the session-bootstrap 95% interval of the median is −0.03% to 0.55%, and with nothing planted the estimator's SD is 0.51% (audit, 7 Dec; chance alignment with drift dominates single sessions). A41: the registered 30 s subspace detects a planted latent in most sessions only from about 1% planted share (1.55% in budget units), about 8 times the median prior (about 3 times the interval's upper end; interpolated about 5 and 2 times); a prior-sized plant is detected at the null rate (0 to 1 of 16). The 0.5 s subspace and PCA detect plants about as often (73%, 67%, 60% at 1%). A29 stage 2: the prior enters the 30 s subspace in 2 of 16 sessions even at rank 20 | A41's plants use random loadings and its planted-direction reference has a 10.4% null rate; FU-B (half-sessions) gives the same "consistent" reading along the real prior's own estimated loading (a grid bound 4.4 times the median, about 3 times interpolated; half-sessions are one grid step more sensitive than full sessions for the 30 s subspace, and at rank 10 majority detection comes at about twice the median), and FU-A finds that a 2.5 s history-window encoder does not change the reading for the real prior (primary test inconclusive, p 0.20). Neither form of the budget margin predicts entry rank: the registered one predicts 8 prior entries that never happen, and the decodability-corrected one (post hoc) places the 2 real entries 7 and 10 ranks late (A29 stage 2, reading inconclusive, Spearman 0.21; the corrected margin formally meets its rule only through censoring). A29 is a weak test of the rule because its input V is noise-dominated. The A39 simulations show the scalar rule fails when loadings overlap or latents interact |
| 5 | The session-time mode is a recording artifact | Exploratory (A12 to A16, A25 and addendum, A32, A33, A44) | Not established; origin open | A25: amplitude-stable units lose elapsed-time decoding (readings "mixed"). A33: the mode reproduces in the original spike sorting (median correlation 0.976, 15 sessions), but the amplitude finding does not (3 of 5 informative sessions, p 0.5). A32: the mode does not continue into post-task spontaneous activity (positive slope in 3 of 14). A44 (post hoc): it decelerates a median 6.75 min before the task ends (3 of 14 breakpoints at the search limit, so censored); movement does not track it. A44's "time, not trials" test is uninformative (its time term is positive by construction); per-trial and per-minute models each fit better in 7 of 14 sessions, so time and trials cannot be separated (audit, 7 Dec). A33's cross-sorting correlation is nearly guaranteed once both sortings track time | Recording settling and a slow neural process both fit; a drift-corrected re-sort (raw data, GPU) or a cross-probe comparison would discriminate |
| 6 | Pre-stimulus activity carries a short memory of recent stimuli and choices | Pre-specified, exploratory (A22; pool already analysed by A21) | Supported as a null-relative decoding signal (held-out R² above the pseudo-session median; raw R² not separately established) | Stimulus memory peaks at 4 trials (median corrected R² 0.021, 59 of 74 mice); choice memory at 2 trials (0.024, 62 of 74) | Which of the correlated memories, and whether it is a belief, cannot be separated (claim 9) |
| 7 | Mice's choices follow their own recent choice history more than the ideal prior | Behaviour only (A22, A23 D3) | Supported for choice history; "do not use the ideal prior" not established | 160 of 161 sessions better fitted by stimulus-and-choice memories than by the ideal prior alone; but the ideal prior was never combined with a choice memory, and like for like a stimulus memory beats the ideal prior in 132 of 161 sessions by only 0.006 nats per trial (audit, 7 Dec); linear beats Bayesian latents in 120 of 161 (same asymmetry) | Behaviour model is stationary within a session; an ideal-prior-plus-choice-memory model is untested |
| 8a | Raw predictive improvement: the choice-selected history latent predicts held-out activity better than no latent | Pre-specified, exploratory (A23) | Not supported in most pairs | Raw gain positive in 38% of pairs (median -0.014 nats per trial); best activity-selected latent positive in 27% | Typical effect is smaller than the model's own overfitting cost |
| 8b | Null-relative association: activity tracks the real choice-selected latent more than pseudo-session latents | Pre-specified, exploratory (A23; robustness A24, A26 to A28) | Supported as an association | Rank +0.097, 11 of 12 sequences, Holm p 0.002; survives wheel/RT control (+0.088, p 0.0007); survives video movement and arousal adjustment at about half size (+0.065, p 0.013; corrected 0.021 to 0.010); drift sweep cannot distinguish (A28; its profile weakly suggests a drift-aligned part). FU-D1 (previous-trial covariates, +0.071, p 0.011) is not interpreted: its adjustment uses the real session's covariates for real and pseudo latents alike and raised the rank by about +0.04 on activity with no history signal in a partial audit check; A26 may carry a weaker version of the same bias (untested). A30: the registered fuller movement model is numerically invalid (squared covariates extrapolate; 53 of 456 pairs beyond ±5 nats) and is not interpreted; a post hoc version without squares (pose, lagged movement) adds nothing beyond A26 (+0.048, p 0.036, all pairs; +0.043, p 0.074, pose-complete pairs) | Largely shared across mice on the same stimulus sequence (claim 8c); a regularised nonlinear movement model is untested |
| 8c | The association is specific to the mouse's own choice history | Pre-specified, exploratory (A24 swap null; A31 many-donor swap null) | Not supported by either pre-specified test | A24: swap rank −0.083, p 0.98. A31 (median 79 donors, centred score): −0.001, p 0.51 with the 20 min detrend; +0.030, p 0.099 without; −0.015, p 0.62 with movement covariates. Post hoc, 8 sequences with many donors: +0.053, 7 of 8, p 0.008 with detrend; +0.017, p 0.016 with movement; −0.004 without detrend (same restriction and target mice as A24's post hoc check, so not independent) | The post hoc lean reverses A28's pattern (it appears with detrend, not without); 4 sequences still have 2 to 6 donors; a mouse-specific part would not be history-specific, since a mouse's own slow state is also mouse-specific |
| 8d | The association is produced by a shared slow state (engagement, arousal) rather than history | Simulation gates (A27, A34) | Not supported for the forms tested; not excluded at realistic strengths | A27: a stationary AR(1) bias state rejects J0 only at 3 to 6 times the slow choice bias real mice show (at most 0.6% at the nearest plausible strength). A34: ramping or stepped bias, AR(1) lapse states and lapse ramps produce no rejection at A23's 20 min detrend; without detrend a bias step rejects in 100% of resamples | A34's plausibility check was empty (every simulated state changed behaviour 2.4 to 7.8 times more than real mice), so realistic-strength states were not tested; one unexplained anomaly at the 5 min detrend |
| 9 | Activity carries a Bayesian block belief rather than a linear memory (or the reverse) | Pre-specified, exploratory (A22 K1, A23 J1) | Inconclusive; the tests have no power at this signal size | A23 J1 power 0.01 at the pool's size; in this task a 4-trial memory explains 87% of the ideal prior's variance and 7 memories 90% | Limit of the task design (note 15); needs block statistics that change within animals |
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
  belief must change its effective memory length and a fixed memory need not. No further analysis of these sessions
  is expected to change them.
- **Claim 4** would become specific to temporal prediction only if a horizon-sensitive comparison (for example
  plants along realistic loadings, or history-window encoders, as in the A42 pilot) showed the 30 s subspace losing
  signals that other subspaces keep. As it stands, A41 shows absolute insensitivity common to the 30 s, 0.5 s and PCA
  subspaces. It would become predictive only with a margin that accounts for overlap with drift directions; both
  forms tested in A29 stage 2 fail.

## Where this leaves the project

The original hypothesis (longer horizons isolate the block prior) was not supported: P2 failed and A21's
confirmatory test of it was inconclusive, capped by its own gate, which also shows (read post hoc) that H1's sign was
set by drift and nuisance removal rather than by the prior. The project can say why the null is weak evidence of
absence: at the median estimate, planting shows the prior several times below what any of the tested five-dimensional
subspaces detects in these recordings (A41), though that estimate is poorly determined and at its upper end the margin
is about a factor of two; and the task makes belief and short memory nearly indistinguishable (claim 9). The
registered "current stimulus" result (claim 2) is mostly choice and movement information. It cannot say that temporal prediction specifically is to blame, and the quantitative predictor of
recovery it proposed (A29) does not work. The simulation study (claim 12) explains when a variance-and-persistence
ranking describes a predictive subspace and when it does not; it is a framework for interpreting the null, not a new
theory. The one positive neural finding about history (claim 8b) is an association, much of it shared across mice,
about half of it explained by measured movement, and not shown to be mouse-specific. The session-time mode tracks
elapsed time or trials (not separable) and decelerates, of open origin.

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
history.
