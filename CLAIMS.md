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
| 2 | Longer horizons carry less current-stimulus information | Registered (P3); confirmatory on fresh data (A21 H2) | Supported | P3 Holm p 0.0061 (10 of 13 mice); A21 H2, rerun with both decoder fixes: 55 of 74 mice, Holm p 0.0008 | Fails at d = 3 in the registered study |
| 3 | Longer horizons carry more block-prior information | Registered (P2); confirmatory on fresh data (A21 H1) | Not supported (P2); inconclusive, capped by its gate (A21) | P2 Holm p 0.89, 4 of 13 mice; A21 prior slope flat | The variance budget made P2's null close to predictable (claim 4), so P2 says little about the hypothesis either way |
| 4 | Variance-ranked prediction favours session drift over the prior | Descriptive and simulation (A17, A18, A20); reproduced budget calculation | Supported as a property of this estimator on these data | Prior is 0.21% of activity variance; enters the 30 s top 5 in at most 3 of 16 sessions; simulation loses a recorded-size prior to recorded-size drift | A heuristic, not a bound. A29 stage 1 could not test whether it predicts recovery across ranks (Spearman 0.12, interval -0.21 to 0.46) |
| 5 | The session-time mode is a recording artifact | Exploratory (A12 to A16, A25 and addendum) | Not established; leans towards a recording contribution | Strict stable subset below matched random in 5 of 5 sessions (gap -0.13); rate-stable units keep elapsed-time decoding and amplitude-stable units lose it; pre-specified readings "mixed" (4-of-5 rule not reached) | Amplitude can change for physiological reasons; only 4 informative sessions |
| 6 | Pre-stimulus activity carries a short memory of recent stimuli and choices | Pre-specified, exploratory (A22; pool already analysed by A21) | Supported as a null-relative decoding signal (held-out R² above the pseudo-session median; raw R² not separately established) | Stimulus memory peaks at 4 trials (median corrected R² 0.021, 59 of 74 mice); choice memory at 2 trials (0.024, 62 of 74) | Which of the correlated memories, and whether it is a belief, cannot be separated (claim 9) |
| 7 | Mice's choices follow their own recent choice history, not the ideal prior | Behaviour only (A22, A23 D3) | Supported | 160 of 161 sessions better fitted by memories than by the ideal prior; linear beats Bayesian latents in 120 of 161 | Behaviour model is stationary within a session |
| 8a | Raw predictive improvement: the choice-selected history latent predicts held-out activity better than no latent | Pre-specified, exploratory (A23) | Not supported in most pairs | Raw gain positive in 38% of pairs (median -0.014 nats per trial); best activity-selected latent positive in 27% | Typical effect is smaller than the model's own overfitting cost |
| 8b | Null-relative association: activity tracks the real choice-selected latent more than pseudo-session latents | Pre-specified, exploratory (A23; robustness A24, A26 to A28) | Supported as an association | Rank +0.097, 11 of 12 sequences, Holm p 0.002; survives wheel/RT control (+0.088, p 0.0007); survives video movement and arousal adjustment at about half size (+0.065, p 0.013; corrected 0.021 to 0.010); drift sweep cannot distinguish (A28) | Largely shared across mice on the same stimulus sequence (claim 8c) |
| 8c | The association is specific to the mouse's own choice history | Pre-specified, exploratory (A24 swap null) | Not supported by the pre-specified test | Swap rank -0.083, p 0.98. Post hoc centred check: +0.009 (p 0.37) over all sequences, +0.034 (p 0.023) in the 8 with at least 9 donors; mouse-specific part significant only without drift removal (A28) | Swap statistic biased with few donors; any mouse-specific part looks drift-related |
| 8d | The association is produced by a shared slow state (engagement, arousal) rather than history | Simulation gate (A27) | Not supported in the AR(1) form tested | A slow state rejects J0 only when it gives mice 3 to 6 times the slow choice bias real mice show; at the nearest plausible strength J0 rejects in at most 0.6% of resamples | Not tested: nonstationary trends, states acting on lapses |
| 9 | Activity carries a Bayesian block belief rather than a linear memory (or the reverse) | Pre-specified, exploratory (A22 K1, A23 J1) | Inconclusive; the tests have no power at this signal size | A23 J1 power 0.01 at the pool's size; in this task a 4-trial memory explains 87% of the ideal prior's variance and 7 memories 90% | Limit of the task design (note 15); needs block statistics that change within animals |
| 10 | Activity and choices follow different history variables | Pre-specified, exploratory (A23 J2) | Not established; the test failed its gate | J2 false positives 0.78 | Choice-side latent selection is imprecise |
| 11 | Mechanism: which computation produces the history signal | None | Not established | none | No analysis here can identify it (claims 9 and 8d) |

## What would change these readings

- **Claim 8b** would weaken to "explained by movement" if a fuller video model (pose, paw and face tracking,
  nonlinear and lagged terms) removed what remains after A26. It would strengthen to "mouse-specific" if a swap null
  with many donors per sequence, using the centred score, detected a positive effect. The post hoc check on the 8
  sequences with at least 9 donors leaned that way (p = 0.023), so a version specified in advance is worth running
  only if the question matters.
- **Claim 8d** covers only a stationary AR(1) slow state acting on choice bias. A nonstationary trend, or a state
  acting on lapses, was not simulated.
- **Claim 5** would be settled by re-sorting with drift correction, or by units tracked across days. A25 cannot settle
  it, because amplitude can change for physiological reasons.
- **Claims 9 and 11** need different data, such as the same animals under different block statistics, where a
  belief must change its effective memory length and a fixed memory need not. No further analysis of these sessions
  is expected to change them.
- **Claim 4** would become a quantitative, predictive account if A29 stage 2 (ranks 1 to 20, a higher-variance
  target) showed the budget margin predicting where recovery begins. Stage 1 was inconclusive.

## Where this leaves the project

The original hypothesis (longer horizons isolate the block prior) failed. The project now explains why: the variance
budget, the task's near-equivalence of belief and memory, and the session-time mode. Its one positive neural finding
about history (claim 8b) is an association, much of it shared across mice and about half of it explained by measured
movement. The most coherent next step is not another analysis of these sessions. It is either:
- a controlled study of when temporal-prediction objectives recover weak, behaviourally relevant latents (claim 4
  generalised); or
- a discriminating experimental design for claims 9 and 11.

## Provenance

The registered analyses (A1 to A11), every amendment and gate, and every result note are kept unchanged in
`AMENDMENTS.md`. Earlier wordings of A22 and A23 as "confirmatory" are preserved there and in the git history; the
summaries in `RESULTS.md`, `README.md`, the report and the slides were revised on 5 December.
