# Amendments to the proposal (pre-registered)

## Index (added 2026-11-22; navigation only, no entry below was changed)

The table lists every entry in this file with the date and commit that first recorded it (from `git log`), its
status, the section of `RESULTS.md` that reports it, and the code that implements it. Times are US Eastern.

**Terminology.** *Pre-registered* means the entry was committed before the data it concerns were analysed; this
applies to D1 to D9, A1 to A11 (all in the first commit, before any real-data fit) and A12. *Prospectively documented
exploratory* applies to A13, A14 and A15. Their designs and reading rules were likewise committed before the relevant
data were analysed, and their headings below say "pre-registered", but they were written on 21 and 22 November, after
the 20 November analysis freeze in the proposal, so the report and `RESULTS.md` use the narrower label. *Post hoc*
means designed after the relevant results were seen: D10 (a bug fix), P1h, the two A14 post hoc additions, A16,
A17 (A17 executes extensions listed in the proposal, with post hoc specifics), A18, A19 and A20. *AI-agent review*
means a review by Claude subagents, not by a person; no independent human review of the analysis has taken place.

| # | First recorded | Status | RESULTS.md section | Code |
|---|---|---|---|---|
| D1 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design | `02_preprocess.py`, `pns.pipeline` |
| D2 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design | `01_census.py`, `02_preprocess.py` |
| D3 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design | `pns.prior` |
| D4 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design; Secondary results (penalties) | `04_fit_subspaces.py`, `pns.rrr` |
| D5 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P3 | `05_decode.py`, `pns.pipeline` |
| D6 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results | `06_stats.py`, `pns.stats` |
| D7 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P1 | `06_stats.py`, `pns.analysis` |
| D8 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P1 | `04_fit_subspaces.py`, `pns.pipeline` |
| D9 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design | `02_preprocess.py`, `pns.pipeline` |
| A1 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design (prior gate) | `03_prior_gate.py` |
| A2 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P1; Secondary results (estimator check) | `04_fit_subspaces.py`, `pns.geometry` |
| A3 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P1; Secondary results (nesting) | `04_fit_subspaces.py`, `pns.geometry` |
| A4 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P2; Secondary results (other measures) | `05_decode.py`, `06_stats.py` |
| A5 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Primary results, P3 | `05_decode.py`, `pns.analysis` |
| A6 | 2026-11-16 07:25 (`98a0033`) | pre-registered | How to read this file; Primary results | `05_decode.py`, `pns.analysis` |
| A7 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Secondary results | `06_stats.py`, `pns.stats` |
| A8 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Data and design | `pns.lagged` |
| A9 | 2026-11-16 07:25 (`98a0033`) | pre-registered | not reported separately (report appendix decoding table) | `05_decode.py`, `pns.pipeline` |
| A10 | 2026-11-16 07:25 (`98a0033`) | pre-registered | Secondary results (session-time mode) | `06_stats.py`, `pns.analysis` |
| A11 | 2026-11-16 07:25 (`98a0033`) | pre-registered (sensitivity) | Primary results; Secondary results; Robustness | `04_fit_subspaces.py` and `05_decode.py` with `--residual`, `pns.pipeline.residualize_session` |
| D10 | 2026-11-16 10:46 (`c6893b1`) | post hoc (bug fix) | What changed after the first run | `pns.transform` (`SD_FLOOR`) |
| P1h | 2026-11-16 10:46 (`c6893b1`) | post hoc | Robustness | `08_robustness.py` |
| A12 | 2026-11-17 03:02 (`e965b42`) | pre-registered, exploratory | Pilot (A12) | `09_fetch_state_signals.py`, `10_stable_units.py`, `11_pilot_state.py`, `slurm/pilot_A12.sbatch` |
| A13 | 2026-11-21 17:05 (`fd5f3d4`) | prospectively documented exploratory | Second pilot (A13) | `12_fetch_A13.py`, `13_build_A13.py`, `14_pilot_A13.py`, `slurm/pilot_A13.sbatch` |
| A14 | 2026-11-22 10:16 (`f3008e7`); post hoc additions 10:25 (`7d0172d`) | prospectively documented exploratory; two post hoc checks | Third pilot (A14) | `15_build_A14.py`, `16_pilot_A14.py`, `pns.ampcorr`, `slurm/pilot_A14.sbatch` |
| A15 | 2026-11-22 10:49 (`30d2c3f`) | prospectively documented exploratory | Fourth pilot (A15) | `17_build_region2.py`, `18_pilot_A15.py` |
| A16 | 2026-11-22 17:29 (`246fddb`); part 3 addendum 17:32 (`73ffa82`) | post hoc | Post hoc follow-ups (A16) | `21_build_detrend.py`, `22_pilot_A16.py` |
| A17 | 2026-11-23 (`0dbca28`); part 1 addendum later the same day; review note 2026-11-24 | post hoc | Timescale follow-ups (A17) | `pns.timescales`, `23_timescales_A17.py` to `25_longlag_A17.py` (part 6, `28_switch_A17.py`, never written; dropped 2026-11-25) |
| A18 part A | 2026-11-24 (`3a81ba1`), before any calibration or simulation outcome; addendum `2f7611d` after calibration, before the sweep; notes after the results | post hoc | Calibrated simulation (A18 part A) | `pns.sim_a18`, `pns.synth` task/rate/history/evoked options, `26_sim_A18.py` |
| A18 part B | 2026-11-24 (`1a233eb`), before any latent-model result; result note `371a43c` | post hoc | Calibrated simulation (A18 part B) | `pns.sim_a18.lds_readout`, `pns.lds`, `27_lds_sim_A18.py` |
| A19 | 2026-11-25 (`9cd4a62`), before any A19 number; results `97b272b` | post hoc (sensitivity, one session) | Sensitivity to one session (A19) | `28_sensitivity_A19.py` |
| Notes | 2026-11-25 | record-keeping and corrections after AI-agent reviews | (throughout) | none |
| A20 | 2026-12-01 (`9cdd449`), before any A20 outcome; result note 2026-12-01 | post hoc | Long horizons and open checks (A20) | `29_A20.py`, `pns.sim_a18` opt-in options |
| Note 11 | 2026-12-03 (`7c2f722`) | corrections after an independent AI-agent audit | (throughout) | none |
| Note 12 | 2026-12-03 | corrections from the A19/A20/script 30 part of the same audit | (throughout) | none |
| A21 | 2026-12-03, before any A21 outcome on simulated or real data | post hoc relative to the registered study; prospectively documented; confirmatory only on a new pool of sessions | Redesigned horizon test (A21) | `pns.a21`, `31_census_pool.py` to `35_confirm_A21.py` |
| A21 result note | 2026-12-04 (after all A21 stages) | records the A21 readings, deviations and what did not run | Redesigned horizon test (A21) | `results_a21_sim/`, `results_a21_dev/`, `results_a21_pool/` |
| Note 13 | 2026-12-04 (after the A21 confirmatory run) | post hoc fix of the D1 in-fold detrend and its measured effect; S1 recomputed | Redesigned horizon test (A21) | `pns.a21._detrend_fold`, `39_fix_check_A21.py`, `results_a21_fix/` |
| A22 | 2026-12-04, before any A22 outcome on pool data | post hoc relative to the registered study; prospectively documented; gate on rotated pool activity, confirmatory on the A21 pool | History kernel of pre-stimulus activity (A22) | `pns.a22`, `40_run_A22.py` to `42_confirm_A22.py` |
| Note 14 | 2026-12-04 (after the A21 confirmatory run) | post hoc fix of per-fold feature scaling in the A21 decoders; cause of the outlier session | Redesigned horizon test (A21) | `pns.a21._scale_fold`, `run_A21_fixed_overnight.sh` |
| Note 15 | 2026-12-04 (after the A22 pool outcome) | post hoc: task-only calculation of how far the ideal prior differs from linear memories across task statistics; supplementary A22 power at the pool's own signal size | History kernel of pre-stimulus activity (A22) | `44_task_identifiability.py`, `45_gate_A22_matched.py`, `results_task_kernel/`, `results_a22_gate/power_matched.json` |
| A23 | 2026-12-05 (`6c6ffcc`), before any A23 outcome on unrotated activity; gate note `b6a7767` after the gate, before the pool run; result note after the pool run | post hoc relative to the registered study; prospectively documented; gate on rotated pool activity, confirmatory on the A21 pool | Joint latent model of choices and activity (A23) | `pns.a23`, `46_gate_A23.py` to `48_confirm_A23.py` |
| A24 | 2026-12-05, after the A23 outcome and two outside reviews, before any A24 outcome | exploratory | Robustness of A23 (A24) | `pns.a24`, `49_robust_A23.py` |
| A25 | 2026-12-05, before any A25 outcome | exploratory | Session-time mode (A25) | `pns.a25`, `50_stability_A25.py` |
| A25 addendum, A26, A27, A28 | 2026-12-05, before any of their outcomes (A24, A25 still running) | exploratory | Robustness of A23; session-time mode | `pns.j0fast`, scripts 50 to 54 |
| A29 (specification) | 2026-12-05, before any A29 computation | exploratory | P2 variance budget and rank | (stage 1: existing results) |
| A29 stage 2, A30 to A35 | 2026-12-06, before any of their outcomes | exploratory | Robustness of A23; session-time mode; P2 variance budget; simulation pilot | `pns.followups`, scripts 56 to 63 |

The figure scripts `19_talk_figures.py` and `20_slide_figures.py` read existing results only and implement no
amendment (the `timescales` option of script 20 plots A17 part 0 results). The entries below are the original dated record and are left exactly as written.

---

Committed on 2026-11-16, **before any real-data fit**. This file lists every departure from the proposal
("Prediction Horizon and the Content of Neural Population Subspaces", Oct 8 2026) and every addition, each
with its reason. Later changes are appended with a date and logged in `ANALYSIS_LOG.md`.

## Why amendments were needed

An adversarial review of the analysis plan (library source, literature, numerical checks) found:

1. **Nesting.** Slow modes are the most predictable signal at every lag (Pérez-Hernández et al. 2013), so
   the 0.5 s subspace is expected to contain the slow, prior-carrying mode. A simulation of the planned
   setup gave equal prior decoding at 0.5 s and 30 s. The primary test "prior rises with lag" can then be
   null even when the 30 s subspace is purely slow.
2. **λ confound.** The ridge penalty changes the readout subspace (CCA-like as it goes to 0, PLS-like as
   it grows). Choosing λ separately per lag would let λ alone make long-lag subspaces differ.
3. **Statistical power.** The exact two-sided Wilcoxon p-value cannot go below 2/2ⁿ. With fewer than
   8 animals, no contrast can survive Holm correction over 4 tests.
4. **Confounded side variables.** Current and previous stimulus side follow the block, so they carry
   prior information that the pseudo-session null does not remove.

## Deviations from the proposal

| # | Proposal | Implemented | Reason |
|---|---|---|---|
| D1 | Bins over the whole session | Bins over the task epoch (first trial start to last trial end) | Excludes passive and spontaneous periods |
| D2 | ≥ 400 trials | ≥ 400 trials **after** the BWM trial mask | Unambiguous; stricter |
| D3 | Bayes-optimal prior (Findling et al.) | Same model, numpy port, but no-go trials are **not** skipped | The prior then depends only on earlier stimuli, as the proposal states; no-go trials are rare after the mask |
| D4 | λ by cross-validation | **One CV-selected λ per session, shared by all lags**: λ = α·tr(XᵀX)/p, with α maximizing mean held-out rank-d R² across the four lags | Same procedure at every lag, without the λ confound; per-lag λ is kept as a sensitivity analysis |
| D5 | Current stimulus side decoded on all trials | On **nonzero-contrast** trials only | On zero-contrast trials the side carries only block information |
| D6 | Two-sided paired Wilcoxon | **One-sided**, in the predicted direction | The hypotheses are directional |
| D7 | Geometry: cross > same at both lags | An intersection–union test (p = max of the two); Holm over **3** primary tests | The proposal already requires both; IUT needs no extra correction |
| D8 | (unspecified) | Geometry halves use whole-session z-score parameters and the session α | Keeps both halves in the same coordinates; unsupervised, so it leaks nothing |
| D9 | (unspecified) | Units with < 0.1 Hz over the task epoch are dropped | Prevents near-zero variance blowing up z-scores |

## Additions

| # | Addition | Status |
|---|---|---|
| A1 | Findling-style full-population prior gate (Lasso, nested interleaved CV, pseudo-session null, Fisher-combined) as a go/no-go check before analyses 1–3 | gate |
| A2 | Covariance-matched random subspace baseline (Elsayed & Cunningham 2017) for the estimator check and the angle chance level | secondary |
| A3 | All d principal angles, plus an asymmetric **nesting index** (how much of one lag's leading direction lies in the other lag's subspace) | secondary (pre-registered) |
| A4 | Decoding from **orthogonal complements** (the 0.5 s subspace minus the 30 s subspace, and the reverse) and from single dimensions | secondary (pre-registered) |
| A5 | Side variables also scored as AUC gained over a prior-only model | secondary |
| A6 | Pseudo-session null shared across all lags and feature sets, so lag contrasts use a **paired-difference null**; summarized as real − null **median** (as Findling), plus percentile and z-score | primary method |
| A7 | Bootstrap CIs over animals; Fisher-combined session p-values; Spearman trend across lags | secondary |
| A8 | Purge plus a 10-bin embargo around test blocks; a 60-bin gap between halves | hygiene |
| A9 | Probe windows for choice ([−0.5, 0] s from first movement) and feedback ([0, 0.5] s from feedback) | unspecified in the proposal |
| A10 | Drift flag coded explicitly: elapsed time decoded above both the PCA and random baselines, while the prior is not significant | the proposal's rule, made explicit |
| A11 | Trial-locked residual rerun (event-locked GLM, then refit on the residuals): the **first add-on** after the 10-session checkpoint | sensitivity |

## Primary tests (frozen)

All are one-sided paired Wilcoxon tests across animals, with sessions averaged within each animal first, and Holm correction over the three:

- **P1 Geometry.** The mean principal angle across lags (0.5 s vs 30 s, fits on opposite halves) is larger than the same-lag angle at 0.5 s **and** at 30 s.
- **P2 Prior.** [R²(30 s) − R²(0.5 s)], corrected by the paired-difference null, is greater than 0.
- **P3 Current side.** [AUC(0.5 s) − AUC(30 s)], corrected by the paired-difference null on nonzero-contrast trials, is greater than 0.

**Expected-outcome note.** If there is one shared slow mode, the expected result is nesting, and P2 may be null. The secondary measures A3 and A4 distinguish "nested" from "no slow content".

## Post-registration amendments (after the first full run)

These were made after results were seen. Each is a bug fix or a clearly labelled post hoc check, and the
results from before the change are kept and reported alongside the corrected ones.

| # | When | Change | Why |
|---|---|---|---|
| D10 | 2026-11-16, after the d=3/5/10 and residual runs | z-score SD floor raised from 1e-3 to 0.218, the SD of sqrt(Poisson counts) for a unit at the 0.1 Hz inclusion rate in 0.5 s bins | **Bug.** Found while diagnosing two sessions (CSHL049, ZM_2245) with held-out R² ≈ 0 for *every* method, full-rank ridge included. A unit that is silent across a training fold but fires in the test fold got a 1e-3 SD, so its held-out z-variance reached ~10⁵ and made up > 99% of the pooled test variance. That corrupted the CV R² and, through it, the session α. Whole-session z-scoring (which defines the geometry and decoding subspaces) is unaffected, since every session's smallest whole-session SD is already ≥ 0.22. The fix changes fold-wise and half-wise z-scoring only. Pre-fix outputs are kept in `results/prefix_D10/` and `results_residual/prefix_D10/`. |
| P1h | 2026-11-16 | `scripts/08_robustness.py`: leave-one-animal-out refits of the three primary tests, and removal of flagged sessions | **Post hoc**, not pre-registered. Reported as a robustness check only. |

## A12: pilot "drift or brain state?" (pre-registered 2026-11-17, before any probe-motion or pupil data was downloaded)

**Question.** The longest-lag subspace's dominant direction (the "slow mode") tracks elapsed time in 14 of 16 sessions.
Is it driven by recording instability (units drifting in and out, probe motion) or by a slow brain state such as
arousal? This is exploratory. It informs the report discussion and a possible follow-up, and it does not alter the
primary tests above.

**Slow mode.** For each session, take the first basis column of the full-session 30 s-lag readout subspace (the
same "leading direction" used by the nesting index). Its time course is the z-scored sqrt-count activity projected
onto that direction, on valid bins, averaged in non-overlapping 30 s windows (windows with fewer than half their bins
valid are dropped). Its sign is fixed so that it correlates positively with elapsed time.

**Test 1: stable units only.**
- A unit is "stable" if its mean rate is at least 0.1 Hz in each of five equal fifths of the session's valid
  task-epoch bins.
- Stable-unit copies of the interim data are refit with scripts 04 to 06 at d = 5 (raw, not residualized), with no
  other change. Sessions left with fewer than 20 stable units are excluded, and the count is reported.
- Outcomes: the animal-mean elapsed-time R-squared of the 30 s subspace (originally 0.84), the number of
  drift-flagged sessions (originally 14 of 16), and the three primary tests.
- Reading:
  - "turnover-driven" if that R-squared falls below 0.42 (half the original) and the drift flag fires in at most
    25% of included sessions;
  - "survives" if the R-squared stays at or above 0.63 (three quarters of the original);
  - "intermediate" otherwise.
- Caveat stated in advance: the stability criterion also removes units that genuinely fall silent for a
  state-related reason, so it can only bias toward "turnover-driven".

**Test 2: probe motion.**
- Signal: IBL pykilosort drift registration (`drift.um`, `drift.times`; spike-sorting revision 2024-05-06, the one
  used for the spikes), averaged over depth points, giving one motion trace per probe.
- For two-probe sessions, the two traces are averaged with weights equal to each probe's number of good MOs units.
- The trace is averaged in the same 30 s windows. The statistic is the absolute Pearson correlation with the slow
  mode.
- Null: session permutation (Harris 2020). Session i's slow mode is correlated with every other session's motion
  trace, aligned from task start and truncated to the shorter length.
- Corrected score: the real absolute correlation minus the median of the cross-session absolute correlations.
- Test: one-sided Wilcoxon across animals (sessions averaged within animal) that the corrected score is above 0.
- Secondary: the same after removing a linear trend in time from both series.

**Test 3: pupil.**
- Signal: `pupilDiameter_smooth` from `_ibl_leftCamera.features.pqt` (latest revision, recorded at download),
  averaged in the same 30 s windows.
- Sessions with more than 50% missing pupil values in the task epoch are excluded.
- Statistic, null, test and secondary: identical to Test 2.

**Overall reading.**
- "Drift": Test 1 is turnover-driven, or Test 2 is significant (p < 0.05) while Test 3 is not.
- "Brain state": Test 1 survives, Test 3 is significant and Test 2 is not.
- "Mixed or undetermined": anything else.

No correction is applied across the three pilot tests; they are reported as exploratory. Probe motion and arousal
can co-vary (movement can shift the brain), and that limitation is stated in advance.

**Compute.** Runs as a Slurm job on PACE ICE. Data downloads that need the IBL login are done locally, and only the
derived arrays are copied to ICE.

## A13: second pilot, separating causes of the slow mode (pre-registered 2026-11-21, before the engagement table or the full spike files were downloaded)

**Why.** The first pilot (A12) showed the slow mode survives removal of drifting units, and is not specifically tied
to the session's probe-motion estimate or pupil. But it is close to a straight ramp in most sessions, so correlations
with other slowly trending signals cannot discriminate. This pilot uses three kinds of evidence that do not rely on
matching one ramp to another. Everything here is exploratory and does not touch the primary tests.

**Slow mode.** Defined exactly as in A12: the first basis column of the full-session 30 s-lag readout subspace from the
original fits, projected activity averaged in 30 s windows, sign fixed to increase with elapsed time.

**Part 1: engagement and satiety beyond the ramp.**
- Engagement: per-trial posterior probability of the engaged state, `p_state1`, from IBL's public GLM-HMM output
  (`int-brain-lab/engage`, file `merged_behavioral_and_states.pqt`; Schartner's adaptation of Ashwood et al. 2022).
  The window value is the mean over trials whose stimulus onset falls in the window.
- Alignment: rows are matched to our trial table by session and order. A session is used only if `contrastLeft`,
  `contrastRight` and reward agree on at least 99% of trials; otherwise it is excluded and reported.
- Satiety proxy: cumulative number of rewarded trials up to the end of each window.
- Statistic: regress the slow mode, engagement and cumulative reward each on a quadratic in window index (removing
  the ramp and simple curvature), then take the absolute correlation between residuals. This is done separately for
  engagement and for satiety.
- Null and test: session permutation, as in A12, with other sessions' residualized signal aligned from task start.
  Corrected score = real minus median cross-session value. One-sided Wilcoxon across animals.
- Secondary:
  - sign consistency of the signed residual correlation (two-sided Wilcoxon);
  - the same test restricted to sessions whose engagement varies beyond the trend (residual SD at least 0.1).

**Part 2: spike-amplitude signature of recording artifact.**
- For each analysed unit: median spike amplitude per 30 s window (windows with fewer than 5 spikes are NaN), using
  the cached `passingSpikes` table. Amplitude trend = Spearman correlation of window amplitude with time.
- 2a: within each session, Spearman correlation across units between the unit's slow-mode loading (same sign
  convention) and its amplitude trend. A recording artifact (units shrinking toward the detection threshold lose
  detected spikes) predicts a positive correlation. Test: Fisher z averaged within animal, one-sided Wilcoxon > 0.
- 2b: an amplitude-stable copy of the data keeps units that pass the A12 rate-stability rule and whose absolute
  amplitude trend is below 0.5. Scripts 04 to 06 are refit unchanged (at least 20 units per session). The reading
  rules are those of A12 test 1:
  - "survives" if the 30 s subspace still decodes elapsed time with at least 75% of the original R-squared (0.63);
  - "turnover-driven" if it falls below 50% (0.42) and the drift flag fires in at most 25% of sessions;
  - "intermediate" otherwise.

**Part 3: sorting-independent multi-unit activity.**
- Every detected spike (`spikes.times` and `spikes.depths`, spike-sorting revision 2024-05-06), whatever its cluster
  or quality label, at depths within the span of that probe's MOs channels.
- These spikes are binned into 50 µm depth bins, which act as "channels"; channels below 0.1 Hz are dropped, and
  sessions with fewer than 10 channels are excluded. The original session's bins and trial windows are reused, and
  scripts 04 to 06 run unchanged at d = 5.
- 3a, the multi-unit slow mode: the 30 s subspace's elapsed-time R-squared (animal mean), and "match", the absolute
  correlation between the multi-unit slow mode and the unit-based slow mode in the same windows (median over
  sessions).
- 3b, the probe-motion signature: within each session, Spearman correlation between the multi-unit slow-mode
  loadings and the depth derivative of the mean multi-unit rate profile. A physical shift of the probe moves the
  whole profile, which predicts loadings that follow the profile's slope. Null: loadings shuffled across channels
  2,000 times, giving a per-session p; sessions are combined with Fisher's method.

**Overall reading.**
- "Sorting artifact": the multi-unit elapsed-time R-squared is below 0.42, or the amplitude-stable reading is not
  "survives" while 2a is significant.
- "Probe motion": the multi-unit mode reproduces the unit mode (R-squared at least 0.63 and median match at least
  0.7) and the depth-gradient test is significant (combined p below 0.05).
- "Brain state": the multi-unit mode reproduces the unit mode, the depth-gradient test is not significant, 2a is not
  significant, the amplitude-stable copy survives, and the engagement or satiety test is significant (p below 0.05).
- "Mixed or undetermined": anything else.

There is no multiplicity correction (exploratory); all statistics are reported.

**Caveats stated in advance:**
- Amplitude can fall for biological reasons, such as adaptation at high rates.
- `spikes.depths` may be in drift-registered coordinates, which would weaken the depth-gradient test. That is checked
  from the IBL documentation and reported.
- Engagement is itself a slow behavioural variable, so residual correlations carry only the part not shared with a
  quadratic trend.

**Compute.** Downloads (engagement table from GitHub, full spike files about 12.8 GB) run locally, where the IBL
login is. Only compact derived arrays (MOs-depth spike times and depth bins, per-unit spike times and amplitudes) go
to PACE ICE, where all binning, fitting and testing runs.

## A14: third pilot, does amplitude loss account for the slow mode? (pre-registered 2026-11-22, before any amplitude-rate coupling or corrected refit was computed)

**Why.** A13 found that the slow mode reappears in sorting-free multi-unit activity, has no rigid-shift signature, and
is carried by units whose spike amplitudes shrink (2a, p = 0.029). That points to spikes being lost at the detection
threshold. A13 cannot say whether amplitude loss is *enough* to produce the mode. A naive correction (regress each
unit's rate on its amplitude trajectory) cannot answer this either. Both amplitude and rate are near-ramps, so such a
regression removes any ramp in any unit whose amplitude drifts, whatever the cause. This pilot therefore estimates the
amplitude-rate coupling only from fluctuations around the time trend, and brackets the answer between a conservative
and a maximal correction. Everything is exploratory and does not touch the primary tests. Inputs are the cached A13
per-unit spike times and amplitudes (`data/interim/a13`); no new downloads.

**Common definitions.**
- Windows: the A13 30 s windows. Per unit and window: spike count over valid bins, exposure (number of valid bins
  times 0.5 s; windows with fewer than 30 valid bins dropped), and median spike amplitude (NaN with fewer than 5
  spikes).
- Relative amplitude: window median amplitude divided by the unit's median over windows, minus 1.
- Smoothed amplitude trajectory: relative amplitude with NaN windows filled by linear interpolation (nearest value at
  the ends), then a centred running median over 5 windows.
- Coupling model: a Poisson GLM (log link, log exposure offset) of window spike count on relative amplitude, fit per
  unit by iteratively reweighted least squares. Units need at least 20 windows with a finite amplitude.
  - Fluctuation coupling: the amplitude coefficient with a quadratic in scaled window time as nuisance terms.
  - Total coupling: the amplitude coefficient with no time terms.
- Spike detection loss predicts a positive coefficient: a unit's detected rate falls when its spikes get smaller.
  Adaptation, where spikes shrink at high rates, predicts a negative one.

**Part 1: is there amplitude-rate coupling beyond the trend?**
- Session statistic: the median fluctuation coupling over units. Animal means. One-sided Wilcoxon greater than 0.
- Secondary: the same with a degree-5 polynomial time nuisance, which is more stringent about slow co-trends. Also the
  fraction of units with a positive coefficient.

**Part 2: amplitude-corrected refits (bracketing).**
Each unit's binned counts are multiplied, window by window, by the factor below, clipped to the range 0.5 to 2:

$$ f_u(t) = \exp\!\left(-\beta\,\tilde x_u(t)\right), $$

where $\tilde x_u(t)$ is the unit's smoothed amplitude trajectory and $\beta$ is a coupling coefficient. Trial-window
counts get the factor of the window containing their alignment event. Units without an estimate keep a factor of 1.
Scripts 04 to 06 are refit unchanged at d = 5 on each corrected copy.
- Conservative correction (`data_ampcorr_low`): $\beta$ is the session median of the fluctuation coupling, shared by
  all units. It under-corrects if detection loss is real, because measurement noise in window amplitudes attenuates
  the estimate and the time nuisance absorbs any amplitude-driven ramp.
- Maximal correction (`data_ampcorr_high`): $\beta$ is each unit's own total coupling. It removes every part of each
  unit's log-rate that is collinear with its amplitude trajectory, so it over-corrects when amplitude and rate
  co-trend for unrelated reasons.
- Reading of each copy, by the elapsed-time R-squared of the 30 s subspace relative to the original (0.84):
  - "survives" if at least 75%;
  - "removed" if below 50%;
  - "intermediate" otherwise.
- Secondary, with no refit: project the corrected data onto the *original* slow direction, using the original
  z-scoring. Report the ratio of the projection's linear slope over time to the uncorrected slope ("residual ramp
  fraction", session median).

**Part 3: is amplitude change concentrated early in the session?**
- Tissue settling after an acute insertion is a relaxation, so it should be fastest early. Satiety or disengagement
  build late.
- For units with absolute amplitude trend at least 0.5 (A13 definition), the session's windows are split into thirds.
  In each third, the change is the Theil-Sen slope of relative amplitude times the number of windows, signed in the
  direction of the unit's overall trend.
- Early-concentration index: first-third change minus last-third change, divided by the sum of their absolute values.
  It ranges from -1 to 1, with positive meaning early. Units need at least 5 finite windows in each third.
- Session median, animal means, one-sided Wilcoxon greater than 0.
- Secondary: the same index on the slow-mode window series itself.

**Overall reading (evaluated in this order).**
1. "Amplitude cannot account for the mode": the maximal correction reads "survives".
2. "Detection loss sufficient": Part 1 significant (p < 0.05) and the conservative correction reads "removed".
3. "Detection loss contributes": Part 1 significant and the conservative correction reads "intermediate".
4. "Coupling without sufficiency": Part 1 significant and the conservative correction reads "survives".
5. "Undetermined": anything else. This includes no fluctuation coupling with a maximal correction that removes the
   mode, which is the collinear case that cannot be separated.

Part 3 is reported alongside and does not enter the rule. There is no multiplicity correction; all statistics are
reported.

**Caveats stated in advance.**
- Kilosort amplitudes are template-scaling amplitudes, not raw voltages, and the detection threshold acts on whitened
  data. The coupling is therefore an empirical relation, not a calibrated detection curve.
- Positive coupling can also arise if a brain-state change raises rates and amplitudes together. No known mechanism
  makes this large; it is named as an alternative.
- The task starts some minutes after insertion, and that delay is not in the cached data. Settling that finished
  before the task began would not show as early concentration.

**Compute.** PACE ICE (coc-cpu), from the A13 arrays already there. A unit test checks that the GLM recovers a known
coupling in simulated detection loss before the job runs.

### A14 post hoc additions (written 2026-11-22 after a local smoke run of the build, before the ICE run)

The smoke run computed the A14 build on all 16 sessions. Two numbers in it exposed design weaknesses, so two checks
are added. They are labelled post hoc, do not enter the pre-registered overall reading, and are reported alongside it.
The two numbers were:
- The Part 1 fluctuation coupling came out negative in 15 of 16 sessions.
- Without any refit, the maximal correction removed only about 15% of the slow-mode ramp along the original
  direction.

- **Post hoc 1b, coupling from isolated spikes.** Spike amplitude is known to fall within bursts, so windows with more
  firing have smaller median amplitudes. This is an effect of rate on amplitude, and it can mask detection coupling.
  The check repeats the Part 1 fluctuation coupling (quadratic nuisance), with window amplitude computed only from
  spikes at least 50 ms after the same unit's previous spike. Same test: one-sided Wilcoxon greater than 0 across
  animals.
- **Post hoc slow-maximal correction (`data_ampcorr_slow`).** The pre-registered total coupling is fitted on raw window
  amplitudes, so measurement noise and the negative fast coupling bias it toward 0, and the "maximal" correction is
  not fully maximal. This variant fits each unit's coupling, with no time terms, on a heavily smoothed amplitude
  trajectory (filled as above, then a centred running median over 11 windows, about 5.5 min). It applies the factor
  with that same trajectory, clipped to the range 0.5 to 2, and refits scripts 04 to 06. It is read with the same
  survives / intermediate / removed rule, and its residual ramp fraction is also reported.

## A15: does it generalise beyond MOs, and does the slow mode relate to behaviour? (pre-registered 2026-11-22, before any non-MOs population was binned or fitted, and before any behavioural comparison)

**Why.** These tests ask whether scaling the project up is a sensible next step. A15 uses only data already cached
locally: the good-unit spike files for the 20 MOs probes in the 16 frozen sessions, which cover every region those
probes pass through, plus the cached trial tables. It runs locally. A census of the cached cluster tables (unit
counts per Beryl region only, no activity) found 15 sessions from 12 mice with at least one non-MOs region holding
20 or more good units.

**Second-region population.** In each session, the non-MOs Beryl region (excluding root, void and fiber tracts) with
the most good units over the session's MOs probes is chosen. Ties go alphabetically.
- Preprocessing is identical to the primary analysis (same bins, rate filter, trial mask and windows), written to
  `data_region2/`.
- The primary inclusion rules apply (at least 20 units after the rate filter, at least 400 masked trials). Sessions
  that fail are excluded and reported.
- The chosen region per session is recorded in `data_region2/meta/frozen.json`.

**Part 1: does the pattern replicate in another region?** Scripts 03 to 06 run unchanged on `data_region2/` at
d = 5. These criteria are fixed in advance:
- Prior in the population (gate): Fisher-combined p of the session-level pseudo-session tests is below 0.05.
- Core pattern replicates if all of the following hold:
  - P1 (geometry) Holm p < 0.05;
  - P3 (current side, short beats long) Holm p < 0.05;
  - P2 (prior, long beats short) is not significant (Holm p ≥ 0.05);
  - the 30 s subspace decodes elapsed time with R-squared at least 0.5.
- "Partial" if 2 or 3 of the four hold; "does not replicate" otherwise.
- Nesting, drift flags and the other secondary outputs are reported as produced by 06.

**Part 2: is the slow mode shared across regions beyond the trend?**
- The second region's slow mode is defined exactly as in A12 and A13, from its own 30 s fit. It is computed on the
  MOs 30 s windows so both series share time bins.
- Statistic: the signed correlation between the two slow modes after each is residualised on a quadratic in window
  index. Both are already sign-aligned to increase with time.
- Null: other sessions' residualised second-region series aligned from task start. Corrected score = real minus the
  median cross-session value. One-sided Wilcoxon greater than 0 across animals.
- Secondary: the raw (non-detrended) correlation, reported only to show how trivially two ramps correlate. Also
  whether the second region was recorded on the same probe as the MOs units (descriptive).
- Caveat: regions on the same probe share any probe-level recording factor, so shared fluctuations here are
  necessary but not sufficient for a brain-wide state.

**Part 3: does the MOs slow mode track behaviour beyond the trend?**
- Two window-level signals, each the mean over trials whose stimulus onset falls in the window:
  - log reaction time (first movement minus stimulus onset, trials with values between 0.05 and 30 s);
  - accuracy (rewarded or not, all trials).
- Method as A13 Part 1: residualise the slow mode and each signal on a quadratic, take the absolute residual
  correlation, and correct by the cross-session median. One-sided Wilcoxon across animals.
- Secondary: sign consistency (two-sided Wilcoxon on the signed residual correlation).

**Overall.** No multiplicity correction; exploratory; all statistics reported. Part 1 is the main evidence for
whether scaling is worthwhile. Parts 2 and 3 indicate whether the slow mode is a candidate brain-wide, behaviourally
relevant signal.

## A16: post hoc follow-ups prompted by external review (written 2026-11-22, before any of these analyses was run)

**Why.** Two external reviews of the report and slides raised four questions the project had not tested. All four
are post hoc: designed after all primary and pilot results were known. They are reported as exploratory, do not
change any earlier reading, and have no multiplicity correction. They use only cached data and run locally.

**Part 1: remove the drift and refit ("is the prior masked by the ramp?").**
- Each unit's sqrt-transformed binned activity is detrended:
  - primary: least-squares quadratic in time, fit on valid bins;
  - secondary: a cosine basis with periods of at least 20 min, about three times the mean block duration.
- Trial-window values get the trend evaluated at their alignment time.
- The pipeline's residual hook is used: `S_resid` and `Swin_resid_*`, the same mechanism as the trial-locked
  residual rerun. Copies are `data_detrend_q/` and `data_detrend_c/`.
- Scripts 04 to 06 are refit unchanged at d = 5. The pseudo-session null remains valid because only the neural data
  change, not the targets.
- Reported:
  - P2 (prior rises with lag) and the per-lag corrected prior R²;
  - P1 and P3;
  - elapsed-time R² of the 30 s subspace, for RRR, PCA and random.
- Reading: "masked" if P2 is significant (one-sided Holm p < 0.05 within the rerun) and the 30 s corrected prior is
  above zero with its 95% CI excluding zero. Otherwise "not masked by a smooth trend".

**Part 2: a same-scale reference for the prior.** The full-population gate used a different decoder (Lasso,
interleaved nested CV), so subspace prior scores had no reference on their own scale.
- (a) Decode the prior from the full z-scored population in the pre-stimulus window with the subspace decoder: ridge
  alpha 1, contiguous folds, the same pseudo-session draws as script 05 (`session_seed(eid, seed, "null")`, 200
  draws). This gives the corrected R² of the full population on the subspace scale. Report each subspace's corrected
  prior relative to it.
- (b) Sensitivity check: decode the prior from the 0.5 s and 30 s subspaces, and from PCA, with the gate's decoder
  (Lasso, interleaved nested CV) against 200 pseudo-sessions.
- Reported: session medians and mouse means, with no new hypothesis test.

**Part 3: spatial reproducibility of the leading slow direction.** For each session, compare the leading 30 s
direction fit on the two session halves (the saved half fits) in three representations:
- the readout (filter) weights;
- the loading weights;
- the activation pattern, the half's covariance times the filter (Haufe et al. 2014).

The statistic is the absolute cosine between halves. Chance is the median absolute cosine between pairs of random
directions drawn in proportion to the session covariance (1,000 pairs). Reported: mouse means and a one-sided
Wilcoxon of (cosine minus chance) > 0 for each representation.

**Part 4: the step sessions.**
- A step session is one whose sign-aligned 30 s-window slow mode has a single window-to-window jump of at least 30%
  of its total range. The step time is that jump.
- At each step time:
  - (i) the change in IBL motion estimate (median over 2 min after minus 2 min before), as a percentile of the same
    statistic at every other window;
  - (ii) how concentrated the jump is across units: the share of the projected jump contributed by the top 3 units;
  - (iii) for those top units, the abrupt change in median spike amplitude across the step, as a percentile of their
    own window-to-window changes.
- Reading per session: "artifact-consistent" if (i) or (iii) is at the 95th percentile or above, "no recording
  signature" otherwise. Descriptive only.
- **A16 part 3 addendum.** Written after the part 3 leading-direction cosines were seen; descriptive only. Leading
  directions can swap order between halves when singular values are close. So also report the fraction of each half's
  leading 30 s readout direction that lies inside the other half's full 5-D 30 s readout subspace (the squared norm of
  its projection, averaged over both directions), against the same quantity for covariance-matched random directions.

## A17: testing the timescale account (post hoc; written 2026-11-23, after the talk, before any A17 neural-data analysis)

**Why.** After the 23 November talk, external reviews and the instructor's questions converged on one design flaw. The
registered lags (0.5 to 30 s) were chosen as if a longer horizon would select the block prior, but a variance-ranked
predictive objective keeps whichever directions carry the most predictable variance, and the session-time drift is
both larger and more persistent than the prior at every lag. A17 measures the timescales and variance shares directly,
extends the lag sweep across the prior's own timescale, and adds a descriptive block-switch alignment. A18 (to be
written separately, before its data are analysed) will cover a calibrated simulation and a latent state-space model.

**Status and honesty notes.**
- Everything in A17 is post hoc: designed after all primary, pilot and A16 results were known. It is exploratory,
  changes no earlier reading, and has no multiplicity correction across parts.
- It executes extensions the proposal itself listed ("lags of 60 to 120 s; GPFA latents ordered by learned timescale;
  a latent linear dynamical system"); the specifics below are post hoc, and the sweep here goes beyond 120 s, to 4 min.
- The 20 November freeze allowed bug fixes only. The library changes made for A17/A18 are disclosed here:
  - `pns.pipeline.fit_session` lag guard: a bug fix. Today a lag at least as long as a CV block, or a session half
    with no lagged pairs, fails silently (empty folds are skipped, the NaN curve makes argmax pick the first alpha,
    and an empty half returns an arbitrary basis). The guard raises instead. No existing run is affected.
  - `pns.pipeline.fit_session` `model.alpha_lags` and a separate random stream for lags outside it: a new feature.
    With the default (all configured lags) behaviour is unchanged.
  - `pns.timescales` and `pns.plotting.timescale_panels`: new code. A18 will add `pns.lds` and new simulator modes.
- What was seen before writing this entry. Part 0 (below) uses task data only: trial times, block probabilities and
  the Bayes-optimal prior, no neural data. Its numbers were computed while planning and in a run of script 23 before
  this commit, and the Part 2 prediction is derived from them. The A16 detrended refits are also already known
  (cosine detrend: corrected prior 0.031 at 0.5 s, 0.051 at 30 s; quadratic: the prior vanishes at every lag). Because
  the two detrends disagree, and I chose between them before, Part 2 runs both and requires agreement.

**Part 0: timescales (task data only; script `23_timescales_A17.py`).** Per session:
- session duration;
- median stimulus interval;
- durations of completed biased blocks (runs of `probabilityLeft`, excluding the opening unbiased block and the
  final, truncated block), in trials and minutes;
- the autocorrelation rho_pi of the Bayes-optimal prior per 0.5 s bin at 0.5 s to 8 min, and its integrated
  timescale tau_pi (truncated at the first zero crossing), in seconds and trials;
- the fraction of the per-bin prior's variance that lies inside the >= 20 min cosine span (what the A16 cosine
  detrend removes from the prior's own time course).

The prior for trial t is the belief before stimulus t; it is assigned to bins with centres in
(stimOn[t-1], stimOn[t]]. Already computed:
- tau_pi: median 67 s (about 17 trials); first zero crossing, median 2.2 min.
- rho_pi (median): 0.77 at 30 s, 0.52 at 60 s, 0.10 at 2 min, -0.19 at 4 min.
- Completed blocks: 215 (median 46 trials, 3.6 min).
- Prior variance inside the cosine span: median 12% (range 4 to 45%).

**Part 1: variance shares (descriptive; no reading rule).** On whole-session z-scored square-root activity (D10
floor), at the population level (sums over units of explained and total variance), with pseudo-session corrections
at the sum level (sum of real minus the median of the summed null), never by summing per-unit corrections.
- **Low-frequency share:** in-sample variance explained by the >= 20 min cosine design, and by the quadratic. It is
  called a low-frequency share, not "drift".
- **Prior share, primary:** pre-stimulus window activity (`win_pre_stim`, BWM-masked trials with a finite window, as
  the prior decoder uses) regressed on the prior. Both activity and prior are first projected off the cosine design
  evaluated at the window times. Corrected with the exact 200 pseudo priors of script 05
  (`session_seed(eid, seed, "null")`, `pseudo_sides`, `bayes_optimal_prior`).
- **Prior share, secondary (per bin):** the per-bin prior after regressing out from activity and prior the cosine
  design plus raised-cosine event kernels: unsigned (the A11 design), stimulus kernels signed by side times
  sqrt(contrast), movement kernels signed by choice, and feedback kernels signed by outcome. This removes the
  stimulus-evoked route by which the current side, which matches the block 80% of the time, leaks into a per-bin
  prior share.
- **Trial-locked share:** in-sample variance explained by the A11 GLM.
- **Entry check (descriptive; cut first if short of time).** Within one fitted model and one data root (raw with
  raw, cosine-detrended with cosine-detrended), at lags 1 and 60 bins:
  - recompute the full-rank ridge solution B_R at the session's alpha and G = B_R' X'X B_R + lambda B_R' B_R
    (`pns.rrr`);
  - estimate the prior loading b (per-unit regression coefficients of the secondary per-bin analysis);
  - compare the Rayleigh quotient b'Gb / b'b with the 5th eigenvalue of G, and correct b by the median over the
    pseudo-prior loadings.
  - Reported as a ratio per session.
- Writes `results/a17/budget_sessions.csv` and `budget.json`; script `24_budget_A17.py`.

**Part 2: lag sweep across the prior's timescale (script `25_longlag_A17.py`).**
- Config `config_a17_longlag.yaml` is `config.yaml` with `lags_bins: [1, 4, 16, 60, 120, 240, 480]` (0.5 s to 4 min)
  and `model.alpha_lags: [1, 4, 16, 60]`, so each session's alpha is the A16 one.
- Scripts 04 and 05 are refit on `data_detrend_c` and `data_detrend_q` into `results_a17_longlag_c` and
  `results_a17_longlag_q`. Scripts 06 to 08 are not run on these roots: their short/long logic takes the first and
  last lag, which would silently redefine P1 to P3.
- **Reproduction check (must pass before reading).** In each new root, per-session alpha and the real and null scores
  of `rrr_1`, `rrr_4`, `rrr_16`, `rrr_60`, `pca` and `random` equal the A16 roots.
- **Reported, per lag:** the corrected prior, corrected current side and elapsed-time R² for `rrr_{lag}`, PCA and
  random (mouse means, bootstrap CIs); and test pairs per CV fold. Lags of 240 and 480 bins are flagged as thinly
  validated (fewer test pairs). `orth_*` and nesting outputs in these roots compare lag 1 with lag 480 and are not
  reported.
- **Prediction (from Part 0):** the corrected prior at each lag is no larger than at 0.5 s and falls roughly with
  rho_pi(lag)², reaching about zero by 2 min.
- **Reading:** "band selection" only if, in both roots, the 60 s corrected prior exceeds the 0.5 s value (paired-null
  difference, one-sided Wilcoxon across mice, p < 0.05) and exceeds PCA's (paired-null difference, one-sided Wilcoxon,
  p < 0.05). Otherwise "no band selection". Descriptive: Spearman correlation between the per-lag mean corrected prior
  and the median rho_pi(lag)².
- No raw-data root: on raw data the drift's dominance at every lag is already established.

**Part 6: block-switch alignment (descriptive; script `28_switch_A17.py`, run after A18's scripts 26 and 27).**
- Out-of-fold decoded prior per trial (ridge alpha 1, five contiguous folds, BWM-masked trials) from (a) the
  full-population pre-stimulus window, and (b) the A18 latent model's instantaneous band projection, if A18 runs.
- Decoded values and the Bayes-optimal prior are aligned to completed switches between 0.2 and 0.8 blocks (trials
  -20 to +40). The opening unbiased block is excluded.
- Chance band: the same decoder output aligned to the switches of the 200 pseudo-session block sequences.
- Reported: mouse-mean trajectories and the number of trials after a switch until the decoded prior is half-way.

**Outcome table (fixed now; chooses the report's title, abstract claim and discussion lead after the results).**
- Part 2 "no band selection", the A18 simulation reads "sufficient", and the latent model does not isolate the prior
  (or is uninformative): the report leads with "a variance-ranked predictive objective cannot favour a prior with a
  one-minute timescale over drift at any horizon", backed by the simulation.
- The A18 latent model isolates the prior, with its simulation gate passed: lead with the positive methods result (an
  explicit-drift latent model recovers the prior where RRR does not).
- The A18 simulation reads "not sufficient": variance ranking is demoted as the explanation, and the alternatives
  (weak or nonlinear prior coding, unit-level nonstationarity) lead.
- Part 2 "band selection" in both roots: reported as contradicting the account, and the account is revised.
- In every case P1 to P3 stay first in the abstract, and the current title is kept until the readings are in.

**Multiplicity.** A17 has four uncorrected tests, all in Part 2: 60 s vs 0.5 s and 60 s vs PCA, in each of two roots.
Parts 0, 1 and 6 are descriptive.

**Errata recorded now.**
- `RESULTS.md` (limitations) and the talk's Q&A said that a 30 s lag leaves only about 130 independent windows, so
  long-lag fits are noisy by construction. That was wrong: RRR uses every overlapping pair of bins (a 66 min session
  has about 7,900 bins; a 240 s lag gives up 480 of them). The real limit on any slow signal is the number of blocks
  per session (about 13), and it is the same at every lag.
- The talk's answer that "horizon length wasn't the limit" was untested; Parts 0 and 2 test it.

**A17 part 1 addendum (written 2026-11-23 after seeing the entry-check output for one session, before running the
other 15; descriptive).** As specified, the entry check's Rayleigh quotient measures the *total* predicted variance
along the estimated prior-loading direction. That includes drift and any other signal sharing the direction, so it
does not measure the prior's own contribution: in the first session it ranked the prior direction second at both
lags, raw and detrended. It is still reported, labelled as such. Two quantities are added:
- **Upper bound on the prior's predictable variance:** the pseudo-corrected prior-explained sum of squares (per-bin
  secondary analysis, summed over units, real minus null median) times rho_pi(lag)² from Part 0, compared with the
  5th eigenvalue of G. Because it ignores how well current activity can predict the prior's future component, it is
  an upper bound: if it is below the 5th eigenvalue, the prior cannot be among a rank-5 fit's directions at that lag
  however decodable it is.
- **Capture:** the squared norm of the unit prior-loading direction projected onto that root's fitted `Vout_full_{lag}`
  subspace, minus the median over the pseudo-prior loadings, against isotropic chance d/p.

**A17 review note (written 2026-11-24, after Parts 0 to 2 had run, in response to an outside review of the committed
code and results; post hoc).** Four corrections and one sensitivity check. No reading rule changes.
- **The "upper bound" is not a bound; it is renamed a scale comparison.** The part 1 addendum above claimed that if
  the corrected prior sum of squares times rho_pi² is below the 5th eigenvalue of G, the prior cannot be among a
  rank-5 fit's directions. No derivation supports that, and it fails for four reasons. First, rho_pi² is the
  predictability of the prior from its own current value; past activity can carry more information about the
  future prior than that (for example about how long the current block has run), so it is not an upper limit on
  the prior's predictability. Second, the fit's directions need not be pure components: a weak prior component that
  shares a direction with a strong predictable signal can tilt the subspace even when its own share is below the
  5th eigenvalue, and cross terms are ignored. Third, G's eigenvalues describe the output (loading) side, while the
  prior is decoded from the input-side readout basis. Fourth, the pseudo-corrected sum of squares is an estimate
  with sampling error, not a decomposition into independent sources. The quantity is still reported, as a
  descriptive indicator that the prior's estimated predictable variance is small next to the dominant modes (its
  ratio to the 5th eigenvalue has a median of 0.05 to 0.66 across roots and lags, and a maximum of 2.18). The
  claim that the prior "could not have entered" a rank-5 subspace is withdrawn. Relatedly, the uncorrected Rayleigh
  quotient along the prior-loading direction exceeds the 5th eigenvalue in 8 to 14 of 16 sessions (raw and
  detrended, 0.5 s and 30 s), and the pseudo-corrected one in 2 to 7; the direction the prior loads on is often
  strongly predictable, which is a further reason the comparison cannot settle entry.
- **The variance shares are measured differently and are not one budget.** The >= 20 min share is the in-sample R²
  of the cosine design on all 0.5 s bins of z-scored activity (not null-corrected). The primary prior share is
  measured on pre-stimulus trial windows after projecting the cosine span off both sides, and is pseudo-corrected.
  Their ratio (about 100) is not an exact competition between two additive sources. The per-bin secondary prior
  share is on the same bins as the low-frequency share; per session the ratio of the two has a median of 124. The
  report says "about two orders of magnitude larger, under the respective measurements".
- **Pair counts are not independent observations.** The per-fold test-pair counts stored by the lag guard check that
  each fold has data; consecutive pairs are strongly dependent, and inference is at the mouse level.
- **No claim of a misaligned prior in the original decoder.** `prior_per_bin` (Part 0, and the per-bin prior share)
  assigns trial t's prior to the 0.5 s bins before trial t's stimulus onset. The original decoder is unaffected by
  that convention: it uses spike counts in the event-aligned window [-0.6, -0.1) s before stimulus onset
  (`binning.window_counts`), and `bayes_optimal_prior` gives trial t's prior from the sides of trials before t. No A17
  result implies that the original prior decoding was misaligned.
- **Sensitivity of the prior timescale (Part 0).** Computed on the trial-indexed prior (one value per trial with a
  valid stimulus onset, lags in trials), so it does not depend on how the prior is spread over bins: median 12.2
  trials (IQR 10.9 to 13.8; bootstrap 95% interval of the median over sessions 11.0 to 13.6), first zero crossing
  at 27 trials, autocorrelation 0.67 at 8 trials and 0.37 at 15 trials. That is shorter than the bin-based 16.9
  trials (67 s divided by the median stimulus interval); the bin-based value is lengthened by long inter-trial gaps,
  during which the prior is constant. The bin-based median is 67 s (IQR 55 to 75 s; bootstrap 95% interval of the
  median 55 to 75 s). Both versions put the prior's memory well below a block (median 46 trials, 3.6 min). Added to
  `23_timescales_A17.py` (new columns `*_trialidx` in `results/a17/timescales.csv`; earlier columns unchanged).

## A18 part A: calibrated simulation of the prior competing with drift (post hoc; written 2026-11-24, before any calibration or simulation outcome was computed)

**Why.** A17 measured that the block prior is small and short-lived next to the slow component, and that no lag up
to 4 minutes selects it. It did not show that this competition causes the original failure, and the review note of
24 November withdrew the claim that the prior was provably excluded from the rank-5 subspaces. Part A asks the causal
question in a setting where the answer is known: when a prior and a drift of the measured sizes share one simulated
population, does rank-5 lagged RRR lose the prior the way it did in the recordings, and is the drift needed for that?
It also tests a weakness of the prior score itself: the pseudo-session null redraws the block sequence, so neurons
that merely remember the last few real stimuli correlate with the real prior and not with the pseudo priors, which
would give a positive corrected score without any encoded prior. Part B (the latent state-space model and its
simulation gate) is not specified here; it gets its own addendum, committed before any latent-model fit on simulated
or real data.

**Status and honesty notes.**
- Post hoc relative to the original study: designed after all primary, pilot, A16 and A17 results (including the
  review note) were known. Exploratory; changes no earlier reading, no frozen analysis and no A17 decision rule.
- What was seen before writing. The simulator's real-task path was checked for structure only (the simulated
  session has the real session's length, prior and trial mask; unit rates match; the pre-stimulus window carries
  trial t's task latents). Timing runs of `fit_session` and of one sweep job (cell "nodrift", seed 1000, at the
  starting gains, not the calibrated ones) were made with their outputs not printed or inspected, and the summary
  and figure code were run on random placeholder numbers. No calibration statistic of a simulated session, and no
  simulated decoding score, has been looked at.
- Code added for this entry (new features after the 20 November freeze): `pns.synth` options `task`,
  `unit_rates_hz`, `history_gain`/`history_tau`/`history_k` and `evoked_gain` (all off by default; the default
  output stays bit-identical, checked by the fingerprint test); `pns.sim_a18`; `scripts/26_sim_A18.py`;
  `tests/test_sim_a18.py`. The tests check that the simulation's prior and elapsed-time scores equal
  `pipeline.decode_session` to 1e-12 and that `calibration_stats` reproduces the published real values (A16
  full-population ridge prior, A17 low-frequency, trial-locked and pre-stimulus prior shares) to 1e-10.

**Audit of the generator against the recordings.**
- *Matched exactly, per simulated session (taken from one real session, task data and unit rates only):* trial
  timing (stimulus, movement and feedback times, including the long gaps), stimulus sides and contrasts, choices,
  outcomes, block probabilities, the BWM trial mask, session length (so the number of 0.5 s bins), number of units,
  and each unit's mean firing rate. The Bayes-optimal prior is computed from the real sides, so its timescale and
  block structure are the recorded ones.
- *Matched by calibration (six gains onto six real session medians):* full-population corrected prior R² (sets the
  prior's strength); the >= 20 min share (drift strength); the 5 to 20 min share (drift's mid-band weight);
  full-population previous-side AUC from the pre-stimulus window (strength of the stimulus-history trace); the
  trial-locked share (unsigned evoked responses); full-population current-side AUC from the post-stimulus window
  (signed stimulus response).
- *Assumptions, not matched (each could change the answer):*
  - Nuisance rank and spectrum. Low-rank drift (3 processes with variances decaying by 0.3 per component, fixed
    loadings) is the primary regime; per-unit independent drift (rank about p) is the second. Real drift may lie
    between them, and A16 found the units carrying the slow mode change between session halves, which fixed
    loadings do not reproduce.
  - Mixing geometry. Loadings are independent Gaussian across units (scale 0.6); the stimulus loading shares 0.3 of
    the prior loading; the prior, history, evoked, slow-noise and drift loadings are otherwise independent.
  - The prior is encoded linearly in log rate as one latent proportional to (prior - 0.5), switching at the previous
    trial's feedback + 0.5 s.
  - Stimulus history is one latent, sum over the last 10 sides with weights exp(-(j-1)/1 trial); real history
    memory may be longer or include choices and outcomes.
  - Evoked responses: exp(-t/0.3 s) kernels at stimulus, movement and feedback onsets.
  - Other variability: an AR(1) slow noise (autocorrelation 0.99 per 0.5 s, sd 0.3, own loading), the original
    fast noise and two shared fast noise factors. Observations are Poisson (no overdispersion or refractoriness).
  - Reported, not matched (diagnostics): the leading and five leading principal components' variance fractions, the
    A17 pre-stimulus prior share, and the full-population history-controlled prior score.

**New real-data computation (stage `targets`; descriptive).** `calibration_stats` on the 16 recorded sessions, with
script 05's exact pseudo-session draws: the six calibration targets, the diagnostics above, and one new descriptive
number, the full-population *history-controlled* prior score (the prior and every pseudo prior each regressed on
their own previous 5 sides before decoding). Writes `results/a18/real_targets.csv` and `real_targets.json`. No test
is made on these numbers.

**Calibration (stage `calibrate`).** Seeds 900 to 915, seed 900 + k using real session k's task and rates (disjoint
from the sweep seeds). Starting gains: prior 1.0, drift 1.0, mid-band weight 0.5, history 0.3, evoked 0.5,
stimulus 1.5. Each iteration simulates all 16 sessions, takes the median of each statistic, and multiplies each gain
by (target / current) raised to 0.7 times the statistic's scaling exponent (0.5 for shares and R², 1 for AUC - 0.5),
the factor clipped to [0.5, 2] (2 if the current value is not positive). Stop when all six are within 10% of
target, or after 12 iterations. A target is "accepted" if within 25%; unaccepted targets are reported, not hidden.
The per-unit regime then re-fits only its drift gain and mid-band weight onto the same two drift targets, other
gains fixed. Only calibration statistics are computed during calibration; no subspace is fitted.

**Cells (stage `sweep`).** Every cell uses the same 32 seeds (1000 to 1031; seed s uses real session (s - 1000) mod
16, so each task appears twice), so trial sequences, loadings and noise draws are paired across cells; within a
regime, cells differ only in the gains named.
- `favourable`: prior gain x 3, no drift (positive control).
- `nodrift`: calibrated, drift gain 0 (matched weak prior, no drift).
- `lowrank_x0.33`, `lowrank_x1`, `lowrank_x3`: low-rank drift at 1/3, 1 and 3 times the calibrated drift gain.
- `perunit_x0.33`, `perunit_x1`, `perunit_x3`: the same for per-unit drift.
- `neg_history`: prior gain 0, everything else as `lowrank_x1` (stimulus history, evoked responses, drift present).
- `neg_pure`: prior gain 0 and history gain 0, otherwise as `lowrank_x1` (null calibration check).

**Analysis per simulated session (`pns.sim_a18.analyse_session`).** The registered pipeline: `fit_session` with
`config.yaml` (lags 0.5, 2, 8 and 30 s; d = 5; the alpha grid and contiguous purged folds), PCA and the
covariance-matched random subspace; prior decoding from the pre-stimulus window by ridge with contiguous folds and
200 pseudo sessions (seed [s, 99]), for every subspace and the full population. Recorded: corrected prior per set;
the P2-style change (30 s minus 0.5 s, corrected by the median paired pseudo difference); the history-controlled
score per set; elapsed-time R² and current-side AUC per set; and the ground-truth capture of the true prior
direction (the share of its optimal linear readout inside each subspace, and of its loading inside the 0.5 s and
30 s loading bases, against chance d/p). The cells `nodrift`, `lowrank_x1`, `perunit_x1` and `neg_history` are also
run after the in-memory cosine detrend (`timescales.detrend_pre`, identical to the A16 copy), for comparison with
the A16/A17 cosine results. Output: `results/a18/sim_seeds.csv` (one row per cell, seed and pipeline).

**Fixed metrics.** For a cell, c(set) is the mean over the 32 seeds of the corrected prior, and the capture of a set
is c(set) / c(full population) (95% interval by resampling seeds). "Positive in enough seeds" means at least 22 of
32 (one-sided binomial p < 0.05).

**Readings (stage `summary`).**
- *G1, positive control.* Passes if in `favourable` the full-population and the 30 s scores are each positive in at
  least 22 of 32 seeds. If it fails, reading A is "uninformative".
- *A, is drift needed or sufficient (primary: low-rank; secondary: per-unit)?* Let k0 be the 30 s capture in
  `nodrift`. If k0 < 0.25: "weak prior sufficient" (the calibrated prior is not captured at 30 s even without
  drift, so drift is not needed to explain the failure). Otherwise, at the calibrated drift: "drift sufficient" if
  the 30 s capture is below k0 / 2 and the median P2-style change is at most 0; "drift not sufficient" if the
  capture is at least k0 / 2 and the median change is positive; "intermediate" otherwise.
- *B, history leakage.* `neg_pure` positive (full population) in 22 or more seeds: the null is miscalibrated, and
  every simulated prior score is suspect. `neg_history` positive in 22 or more: "leakage present" (a stimulus-history
  trace of the calibrated strength produces a positive pseudo-session-corrected prior score with no prior encoded);
  its size is reported as a fraction of the real full-population target. The history-controlled score is "valid" if
  it is positive in fewer than 22 seeds in `neg_history` and in 22 or more in `nodrift`.
- *C, profile comparison (descriptive).* For `lowrank_x1` and `perunit_x1`, eight features are compared with the
  real raw-data mouse means and their 95% intervals: corrected prior at 0.5 s, 30 s, PCA and random; elapsed-time R²
  at 30 s, PCA and random; and the P2 change. The count inside the real interval is reported. A match shows the
  simulated mechanism *can* produce the recorded pattern; it does not show that it *does* in the recordings.
- *Recommendation for Part B.* Proceed to the latent state-space model on real data only if G1 passes, the
  history-controlled score is valid (otherwise the model's readout cannot be told apart from stimulus memory and the
  design must change first), and the full-population prior is positive in 22 or more seeds of `lowrank_x1` (so
  there is something to find at realistic drift). Even then, Part B's own simulation gate comes first.

**Multiplicity.** The readings are about the simulator, not tests on neural data. The one new real-data number (the
history-controlled full-population prior) is descriptive.

**Not done here.** No latent-model fit, on simulated or real data. No frozen analysis, earlier result or A17 rule is
changed. No branch is merged.

**A18 part A addendum (written 2026-11-24 after the calibration output was seen, before the sweep ran; post hoc).**
Calibration put the stimulus-history gain at 0.036 (prior gain 0.29): the encoded prior alone already makes the
previous side as decodable as in the recordings, so the specified `neg_history` cell is almost the same as
`neg_pure` and cannot test whether stimulus memory alone could mimic the prior. Also seen at calibration: the
full-population history-controlled prior score is +0.041 in the calibrated simulation (median of 16 calibration
sessions) and -0.061 in the recordings. One cell and one reading are added; nothing specified above changes.
- **Cell `neg_history_strong`:** prior gain 0, low-rank drift at the calibrated gain, every other gain as calibrated,
  and the history gain re-calibrated with the prior removed (same seeds 900 to 915 and the same fixed-point rule) so
  that history alone reproduces the real full-population previous-side AUC. Stage `calibrate_neg`; stored in
  `calibration.json` under `neg_history_strong`.
- **Reading B2 (history alone):** "history alone can mimic the prior score" if in `neg_history_strong` the
  full-population corrected prior is positive in 22 or more of 32 seeds and its mean is at least half the real
  target (0.108 / 2). Reported descriptively alongside: its history-controlled score, and how the real
  history-controlled score (-0.061) compares with every cell's.

**A18 part A notes after the results (written 2026-11-24, after the sweep and summary; post hoc).**
- **The ground-truth "capture" metric is withdrawn as uninterpretable.** It estimates the prior's loading by
  regressing activity on the true per-bin prior. With only about 13 blocks per session, drift correlates with the
  prior by chance, so the estimate picks up drift: in `neg_pure`, which encodes no prior, the 30 s subspace
  "contains" 0.53 of the estimated prior readout (chance 0.11). The values stay in `sim_seeds.csv` but are not
  reported as results. No reading depended on them; the pre-specified capture is the decoding ratio.
- **The decoding-ratio capture is unstable where the full-population score is small** (per-unit cells, drift x 3),
  so `RESULTS.md` reports the corrected scores with their intervals alongside it.
- **The figure was redrawn** for legibility (panel a now shows corrected scores, not ratios; panel d added for the
  controls). Presentation only.
- **Provenance.** Targets ran at `3a81ba1`, calibration at `3a81ba1` with only result and log files modified, the
  history-only calibration and the sweep at `2f7611d` (likewise); the figure code was edited after the summary.

**A18 audit note (written 2026-11-24, after two independent reviews of the committed code, results and text; post
hoc).** No reading changes. Corrections:
- *Wording.* RESULTS.md had overstated three things, now corrected: (1) that drift "is sufficient to reproduce the
  loss"; the pre-set low-rank reading is "intermediate", because drift removes the 30 s prior score but not the 30 s
  advantage over 0.5 s (21 of 32 seeds); (2) that stimulus history "produces most" of the recorded prior score; it is
  about half to 70% depending on the summary, and only in the extreme case where history is given all of the
  recorded previous-side decodability; (3) a claim that a variance-ranked objective has "no horizon" favouring the
  prior, which rests on the same separable-components picture the A17 review note withdrew; now labelled a heuristic.
  Also corrected: "a third of the drift halves the 30 s score" (it cuts it by a third), a missing table row (per-unit
  drift x 3), principal-component fractions, and the comparison of the recordings' history-controlled score, which had
  been made against single simulated sessions rather than medians of 16.
- *Pairing.* Seeds s and s + 16 share a task, so there are 16 independent tasks, not 32. Spike-level Poisson noise is
  not shared across cells, and `neg_pure` draws different evoked-response loadings than the other cells (the history
  loading is drawn from the same generator only when history is on). The text said "same loadings and noise draws";
  corrected. Task-level counts and task-resampled intervals are added (stage `audit`, `results/a18/audit_checks.json`);
  every pre-set reading holds at the task level, the history-alone reading only borderline (12 of 16, p = 0.038).
- *History-controlled score.* The target is regressed on its own previous sides over the whole session before
  cross-validation, which gives the real target a small negative bias when neurons encode the real sides
  (-0.01 to -0.03 in a toy model). Refitting within training folds moves the recordings' median from -0.061 to
  -0.058, so it does not explain that value. Left as specified; noted.
- *Tests.* `test_negative_control_has_no_prior_latent` uses the synthetic task path, and the decode-equivalence test
  covers only the prior and elapsed-time scores of four subspaces. Their scope is narrower than their names suggest.
  The reviewer checked the real-task path directly (prior switch timing, transients and movement against the
  pre-stimulus window, on all 16 tasks) and found no leak; the first 0.05 s of the window carries the previous trial's
  value in 4 of 8,752 trials.

## A18 part B: the latent state-space model, on simulated sessions only (post hoc; written 2026-11-24, after the A18 part A results and audit, before any latent-model fit on simulated or real data was inspected)

**Why.** Part A showed that drift of the recorded strength erases a realistic prior from the 30 s RRR subspace while
the full population still decodes it, and that a stimulus memory with no prior can produce a pseudo-corrected prior
score of comparable size. A latent model with an explicit drift term is only worth running on the recordings if, on
simulated sessions where the truth is known, it (1) keeps the prior when drift is present and (2) does not report a
comparable "prior" when only stimulus memory is present. Part B is that one bounded test, with a stopping rule. It
follows an outside review of the briefing (24 November) that recommended exactly this test and nothing more. No real
neural data is used; whether to run the model on the recordings is a separate decision after the gate.

**What was seen before writing.** All part A results and the audit. One timing run of the readout on one simulated
session (cell `lowrank_x1`, seed 1000), with its output not printed. No latent-model result has been looked at.

**Model (pns.lds, tested on synthetic data in `tests/test_lds.py`).** Trial-indexed: one observation per trial, the
square-root pre-stimulus window counts of every trial with a valid window, z-scored per unit. Known inputs: the
>= 20 min cosine basis of the window time (explicit drift term) and the previous trial's side, choice and reward. 8
latents, each with its own AR(1) timescale (q = 1 - phi²); EM with 3 restarts, at most 300 iterations, tolerance
1e-6; restart seed [s, 97]. Fixed in advance: no choice of K, inputs or settings is made from results.

**Readout.** Each trial's instantaneous latent estimate (generalised least squares on that trial's window alone, inputs
subtracted), so the model cannot build a prior by accumulating past stimuli through its dynamics. The prior is
decoded from the 8 estimates on the decoder's trials with the subspace decoder (ridge, alpha 1, five contiguous
folds) and the same 200 pseudo sessions as part A; the corrected score is the primary readout ("all latents").
Secondary, descriptive: the same from the latents whose timescale lies within a factor of 3 of the session's
trial-indexed prior timescale ("band").

**Sessions.** Cells `nodrift` (reference), `lowrank_x1`, `neg_history_strong` and `neg_pure` of part A, seeds 1000 to
1031, regenerated deterministically (checked: the full-population prior score must equal part A's). Judged at the task
level: the two seeds of each task are averaged, giving 16 tasks; "positive in enough tasks" means at least 12 of 16
(one-sided binomial p = 0.038).

**Gate.**
- *B1, prior retained under drift:* in `lowrank_x1`, the all-latent score is positive in at least 12 of 16 tasks and
  its mean is at least half the full-population mean in the same sessions.
- *B2, stimulus memory not mimicked:* in `neg_history_strong`, the all-latent score is positive in fewer than 12 of 16
  tasks and its mean is at most a quarter of the `lowrank_x1` all-latent mean.
- *Null:* in `neg_pure`, positive in fewer than 12 of 16 tasks; otherwise the readout is miscalibrated and the work
  stops.

**Reading and stopping rule.** B1 and B2 pass: "gate passed"; running the model on the recordings may then be
considered, as a separate decision with its own specification. B1 passes and B2 fails: "recovers a correlated signal
but does not separate belief from stimulus memory"; stop. B1 fails: stop. In every case no further model variants,
inputs or settings are tried. Script `scripts/27_lds_sim_A18.py`; outputs `results/a18/lds_sim_seeds.csv` and
`lds_gate.json`.

**A18 part B result note (written 2026-11-24, after the gate ran; post hoc).** The gate read "does not retain the
prior under calibrated drift: stop". B1 failed (all-latent score in `lowrank_x1`: mean -0.003, positive in 8 of 16
tasks, against a full-population mean of 0.167); B2 and the null passed. Descriptive: without drift the readout
scored 0.026 (13 of 16 tasks) against 0.170 for the full population, so the model retains little of the prior even
when nothing competes; the fitted timescales with drift were dominated by slow latents (medians 43, 31, 21 and 9
trials) and without drift by fast ones. One plausible contributor, not tested (the stopping rule forbids variants):
the inputs include the previous stimulus, which correlates 0.64 with the prior, so subtracting the input term removes
part of the prior-related activity. The regenerated sessions matched part A exactly (largest difference 1e-16); 124
of 128 fits converged within 300 iterations. Per the stopping rule, no latent model is run on real data and no
variant is tried.

## A19 (post hoc): sensitivity of reported comparisons to one session (written 2026-11-25, before any A19 number was computed)

**Why.** An AI-agent audit of the repository on 2026-11-25 (not human review) found that session `4d8c7767`
(mouse SWC_038, 128 units, 562 decoded trials) has an implausible corrected full-population prior score in the A16
same-scale reference: 1.59 (raw out-of-fold R² −0.94 against a pseudo-session median near −2.5; `results/a16/sessions_d5.csv`)
and a history-controlled score of −6.30 (`results/a18/real_targets.csv`). The corrected score (real R² minus the
median R² of 200 pseudo sessions) is not bounded above by 1 when both terms are strongly negative, so one session can
move a mean. The session was identified *because* its value is extreme, so this analysis is data-driven and post hoc.

**What is fixed now, before computing anything.**
1. *Registered P2 is not changed.* The registered result (one-sided Wilcoxon over 13 mice of the paired-null
   corrected difference R²(30 s) − R²(0.5 s), mouse means, Holm over P1–P3) stands as registered whatever this
   analysis shows. A19 only reports how much it depends on this session.
2. *Quantities, each computed with and without session `4d8c7767` (SWC_038 is then represented by its other session,
   `1e45d992`), and each under three aggregations (mouse mean, as registered; median across mice; median across
   sessions), with sign counts:*
   - **S1, registered P2** from `results/decoding` and `results/null` with `pns.analysis.paired_null_diff`; the
     with-session mouse-mean version must reproduce `results/stats/d5/primary.csv` (p = 0.892, mean −0.099) exactly,
     otherwise the script stops. Wilcoxon p, bootstrap interval (same `bootstrap_ci`, seed 0), and the Holm-adjusted
     P2 with P1 and P3 unchanged.
   - **S2, the A16 same-scale reference** (`results/a16/sessions_d5.csv`): full population, 0.5 s subspace, 30 s
     subspace and PCA, ridge and Lasso decoders, and the ratios subspace / full population.
   - **S3, the registered profile used by the A18 comparison** (`results/stats/d5/session_scores.csv`, prior and
     elapsed time for the reported feature sets) and the A18 reading C count of profile features within the
     recordings' interval, recomputed against the profile without the session (intervals for both versions
     recomputed by the same bootstrap, seed 0, so they are comparable).
   - **S4, simulation comparisons quoted in the text:** history-alone full-population mean as a fraction of the
     recordings' reference (mouse mean and session median); the recordings' session medians of the six calibration
     statistics and of the history-controlled score over 15 versus 16 sessions; and the A18 audit's median-of-16
     probability recomputed with the 15-session threshold. No simulation is re-run and the calibration is not redone;
     the shift of each target is reported instead.
   - **S5, transparency listing:** every session and quantity in `results/a16/sessions_d5.csv` and
     `results/a18/real_targets.csv` whose corrected score exceeds 1 in absolute value. Listed, not excluded; only
     `4d8c7767` is analysed.
3. *Choice of summary fixed in advance, not by significance.* From now on the documents report, for every post hoc
   descriptive quantity built on the corrected R² (the A16 reference and ratios derived from it), the session median
   alongside the mouse mean, with the session median as the primary descriptive summary (the A18 calibration
   already used session medians). For the registered P2 the registered statistic remains primary; the variants are
   reported beside it whatever their p-values.
4. *No other analysis.* No new neural-data, simulation or latent-model fit. Script `scripts/28_sensitivity_A19.py`
   (stage `sensitivity`) reads committed result files only; outputs `results/a19/sensitivity.json` and
   `results/a19/sensitivity_tables.csv`.

**Also recorded in this entry: sources for numbers previously quoted without a committed file.** Stage `sources` of
the same script computes, from task data only (no neural data), the statistics of the ideal observer's prior quoted
in the A18 notes and the walkthrough: the correlation of the prior with the previous stimulus side and the in-sample
R² of the prior on the last 1, 5 and 10 sides, per session (median over the 16 sessions), on the full trial sequence
and on the decoded trials; output `results/a19/prior_history.csv` and `.json`.

**A19 result note (written 2026-11-25, after the run; post hoc).** The with-session registered P2 was reproduced
exactly (p = 0.892, mouse mean −0.099), so the script proceeded. All values are in `results/a19/sensitivity.json`.
- *S1, registered P2 (unchanged as the registered result).* The session's own paired-null value is −0.27, the fourth
  lowest of 16, so it is not an outlier on this quantity. Without it: mouse mean −0.079 (was −0.099), median across
  mice and across sessions about −0.04 either way, 5 of 13 mice positive (was 4), one-sided Wilcoxon p = 0.793 (was
  0.892), Holm-adjusted p the same. The registered conclusion does not depend on the session.
- *S2, the A16 same-scale ridge reference (post hoc).* Full population: mouse mean 0.159 with the session, 0.101
  without; session median 0.108 with, 0.087 without. Ratios to the full population, by session median (the primary
  descriptive summary fixed in A19 before the run): 0.5 s subspace 0.62 (0.72 without), 30 s subspace 0.06 (0.17),
  PCA 0.18 (0.25). By mouse mean: 0.34, −0.29 and 0.08 with the session. The earlier statements "the 0.5 s subspace
  captures about a third, the 30 s subspace none, PCA 8%" are mouse-mean ratios driven by one session; on the
  session-median scale the 0.5 s subspace captures most of the full-population score and the 30 s subspace little.
  The Lasso (Findling) decoder values barely move (for example 30 s subspace 0.038 to 0.036).
- *S3, the registered profile and A18 reading C.* Profile means move little except the prior at 0.5 s (0.054 to
  0.036) and PCA (0.013 to 0.027). With intervals recomputed by the same bootstrap, the low-rank regime matches 6 of
  8 features with the session (as committed) and 7 of 8 without; the per-unit regime 3 of 8 with (committed: 2; the
  difference is an interval-boundary effect of recomputing the bootstrap) and 2 of 8 without.
- *S4, simulation comparisons.* The strong history-alone condition's full-population score (0.078) is 49% of the
  mouse-mean reference and 72% of the session median with the session; 77% and 89% without. The memory condition
  at the recorded strength scores −0.012 (below zero) under every reference. Dropping the session would move the
  calibration target for the full-population prior score from 0.108 to 0.087 (−19%; outside the 10% stopping
  tolerance, inside the 25% acceptance band); the other five targets move by 10% or less. The simulation was not
  re-run. The recordings' history-controlled session median is −0.061 with the session (6 of 16 positive, one-sided
  Wilcoxon p = 0.70) and −0.050 without (6 of 15, p = 0.55): indistinguishable from zero either way. The A18 audit's
  median-of-16 probabilities change little (for example `lowrank_x1` 0.003 to 0.007 under random 16-of-32
  resampling, 0 under one seed per task; `perunit_x1` 0.12 to 0.17 and 0.017 to 0.038).
- *S5.* Only this session exceeds 1 in absolute value in the listed files (three quantities).
- *Sources stage.* Prior against previous sides, median over 16 sessions on the full trial sequence: correlation
  with the previous side 0.64; in-sample R² of the prior on the last 1, 5 and 10 sides 0.41, 0.81 and 0.86 (decoded
  trials: 0.63, 0.39, 0.80, 0.85). `results/a19/prior_history.json`. The earlier "0.42" for the last side is 0.41.

## Corrections and record-keeping notes (written 2026-11-25, after AI-agent reviews of the whole repository; post hoc)

Six AI-agent reviewers (Claude subagents briefed separately, without the main session's conclusions; not independent
human review) audited code, statistics, numbers, the mathematical walkthrough, the course report and the repository
on 2026-11-25. No registered result changes. Recorded here:

1. **Who reviewed.** Every review described in this file, `RESULTS.md`, `ANALYSIS_LOG.md` and the reports as
   "independent" (the A17 review note, the A18 audit note "after two independent reviews", and the 25 November
   round) was an AI-agent review, not human review. Reviews the author pasted into the working session are recorded
   as pasted reviews; their authorship is not recorded here. No part of this project has had independent human
   review of the code or analysis.
2. **A17 part 6 was not completed.** The block-switch alignment (Part 6, script `28_switch_A17.py`) was never
   written or run. It is dropped as of this date and will not be run before the report deadline; its variant (b)
   depended on the latent model, which failed its gate (A18 part B). The script number 28 is used instead by A19.
3. **Provenance.**
   - A17 part 0 (`23_timescales_A17`, task data only) ran at 18:34 on 2026-11-23 at commit `4dee202`, five minutes
     before the A17 entry was committed (`0dbca28`, 18:39). The log row is not marked dirty because the new files
     were untracked. Part 0 has no reading rule.
   - The A17 part 1 addendum states it was written after one session and "before running the other 15". The
     16-session run is logged at 18:44 and the addendum was first committed at 19:08 (`8486770`), so the ordering is
     the author's working-session record and cannot be verified from git. The addendum governs descriptive
     quantities only.
   - A17 parts 1 and 2 ran on uncommitted code (`0dbca28-dirty`), committed unchanged in `8486770` (already noted in
     `ANALYSIS_LOG.md`); their reading rules were committed beforehand in `0dbca28`.
   - A19 ran with its script untracked (log rows at `9cd4a62`); the script was committed unchanged in `97b272b`.
4. **Numbers with no committed source.** The A18 audit note's toy-model bias ("−0.01 to −0.03"), the refitted
   history-controlled median ("−0.058") and "4 of 8,752 trials" come from AI-agent checks run outside the repository.
   They are kept above as part of the dated record but are not cited elsewhere. The prior-history statistics now have
   a source (A19 sources stage).
5. **A18 part B result note.** Its "one plausible contributor" (the previous-stimulus input absorbing prior-related
   activity) was checked by an AI-agent diagnostic outside the repository: on four simulated sessions, subtracting
   only the cosine inputs changed the readout little (`lowrank_x1` seeds 1000 and 1001: 0.017 to 0.050 and −0.048 to
   −0.060, against full-population scores of 0.25 and 0.16). It is not supported as the explanation. The conclusion
   is limited to this specification (inputs and single-trial readout); the model retained about 15% of the prior even
   without drift, no positive control was run for it, and B1's threshold (half the full-population score) exceeds
   what lagged RRR itself captures at 30 s without drift (0.41).
6. **Interpretation, corrected wherever it appears.**
   - *Stimulus memory.* The derivation shows memory raises the corrected score relative to the null baseline; it
     does not guarantee a positive score. In simulation, memory at the strength the recordings imply scored −0.012
     (16 of 32 seeds positive); only a deliberately strong memory scored +0.078 (24 of 32; 12 of 16 tasks, p =
     0.038). The no-prior, no-memory baseline is −0.043, because raw out-of-fold R² is strongly negative and the
     pseudo-session distribution is skewed. Prior decodability that could come from memory of recent stimuli is a
     known concern (the ideal observer's prior is itself a function of past stimuli, and subjective priors are often
     modelled as kernels over past events); it is not presented as a new finding.
   - *The recordings' history-controlled score* (−0.061) is indistinguishable from zero (above); its low position
     against medians of 16 simulated sessions mainly reflects that the simulator varies less across sessions than the
     recordings on this quantity (interquartile range of the history-controlled score: −0.135 to 0.125 in the recordings,
     −0.126 to 0.137 without session `4d8c7767`, against −0.04 to 0.06 in `lowrank_x1`). For the full-population
     score the difference is small once that session is excluded (SD 0.24 recorded against 0.19 simulated; 0.43 with
     it).
   - *Framing.* The A17 outcome table had no row for an "intermediate" simulation reading, which is what A18 gave.
     Any framing of the report around variance ranking and drift is therefore a post hoc choice. Drift is not
     established as the cause: without drift, longer horizons help (+0.050); at the recorded drift the 30 s
     subspace's prior score is removed while the full population keeps it, and the horizon change is near zero
     (median +0.015, positive in 9 of 16 tasks).
   - *Calibration.* Six gains fitted to six targets leave no degrees of freedom, so the match is by construction; the
     fixed settings (slow-noise timescale about 50 s, drift rank 3, decay 0.3, one-trial memory length) were not
     varied.
   - *Counts.* The drift drop "p = 0.002" was computed over 32 seeds that share 16 tasks; at the task level the 30 s
     prior score is positive in 14 of 16 tasks without drift and 8 of 16 at the recorded drift
     (`results/a18/audit_checks.json`). The two seeds of a task correlate between −0.34 and 0.92 depending on the
     condition (not 0.52 to 0.92); task-resampled intervals are 19 to 39% wider than seed-resampled ones for the
     full-population score in conditions with a prior, and narrower in some others (not "10 to 25% wider").
   - *P2.* "Not supported" rather than "failed": the interval for the mean change (−0.218 to 0.002) is wider than the
     prior reference itself, so modest rises are not excluded.
7. **Derived check added to A19's script.** Stage `derived` of `28_sensitivity_A19.py` applies A18 reading C (profile
   features inside the recordings' intervals) to every simulated condition, reading committed files only
   (`results/a19/profile_all_cells.json`; it reproduces the committed counts for the two drift regimes). The
   no-prior conditions match 6 of 8 (strong history alone) and 5 of 8 (calibrated history; no prior and no history),
   against 6 of 8 for calibrated low-rank drift.
8. **Prior timescale units.** The integrated timescale of the prior is 67 s when computed on 0.5 s bins (16.9 trials
   at the median trial interval) and 12.2 trials when computed on the trial sequence (`results/a17/timescales.json`).
   Text that wrote "67 s, about 12 trials" mixed the two; both are now given with their basis.
9. **Correction to note 6 (same day).** Note 6 calls the history conditions "memory at the strength the
   recordings imply" (−0.012) and "a deliberately strong memory" (+0.078). That labelling is wrong. The −0.012
   condition (`neg_history`) is the history gain fitted jointly with the prior (0.036), with the prior then removed.
   The +0.078 condition (`neg_history_strong`) is memory alone, at the gain (0.061) that reproduces the recorded
   previous-side decodability without any prior: it is what the recordings would require if MOs carried no prior,
   not an arbitrary extreme. So, if there is no prior, the memory the recordings require yields a corrected prior
   score of 72% of the recorded session median; the recorded score cannot by itself separate a block prior from
   memory of recent stimuli. The rest of note 6 stands.
10. **After an outside review of the rewritten report (same day, later).** The author pasted a review of the report
    and the TA deck (its authorship is not recorded here). Its factual claims were checked against the code and the
    committed results. Recorded changes; no registered result and no pre-set reading changes:
    - *P2 wording.* The report, deck, `RESULTS.md`, briefing and walkthrough said the interval for the mean change
      (−0.218 to 0.002) was too wide to exclude modest rises. That read the interval backwards: it lies almost
      entirely below zero, so there is no evidence of a rise and rises larger than a few hundredths are unlikely. The
      qualifications are that a bootstrap over 13 mice under-covers and that the upper end depends on session
      `4d8c7767` (−0.205 to 0.032 without it; `results/a19/sensitivity.json`). The residual-data interval (−0.154 to
      −0.038) lies below zero; the test was one-sided for a rise, so this is reported, not tested. No equivalence test
      was added, since any margin chosen now would be chosen after seeing the data.
    - *Note 5 corrected.* The AI-agent diagnostic changed only what the readout subtracts; the latent model's
      loadings were fitted with the previous-side input present, so that input had already absorbed the
      prior-related activity it predicts (41% of the prior's variance) before any latent was fitted. The diagnostic
      cannot detect this, so the explanation is **untested**, not "not supported". The readout also discards the
      per-latent dynamics, by design (smoothing could integrate stimulus memory into an apparent prior), so the test is
      close to factor analysis with regressors. Refitting without that input was not done (constraint: no further
      latent-model experiments).
    - *Drift wording.* "The simulation does not reproduce the recordings' horizon pattern" is replaced by "consistent
      with the recordings, not established": the recordings' horizon change is −0.099 as a mouse mean, −0.041 as a
      median and +0.001 under the Lasso decoder (A16), a range that includes the simulated median (+0.015), and the
      no-prior conditions match the recorded profile about as well (note 7). The pre-set reading stays
      "intermediate".
    - *Simulation intervals.* The report's simulation figure and table, and the `RESULTS.md` table, now use 95%
      intervals that resample the 16 tasks rather than the 32 seeds (seeds come in correlated pairs). New stage
      `task_intervals` of `scripts/26_sim_A18.py` writes `results/a18/task_intervals.csv` from `sim_seeds.csv` only
      (no simulation was run). Quoted intervals that changed: capture without drift 41% [31, 50] (was [33, 48]);
      memory alone 0.078 [0.012, 0.154] (was [0.019, 0.132]).
    - *Report Figure 2a.* Its dotted full-population line was the mouse mean (0.159), which one session inflates. It
      now shows the session median (0.108), the summary A19 fixed in advance for post hoc reference values. The median
      over mice (0.176) was also computed and not used: choosing it after seeing it would be choosing by value.
    - *Report structure.* Retitled "Long Prediction Horizons Do Not Isolate the Block Prior in Mouse Secondary Motor
      Cortex"; "pre-specified" replaces "pre-registered" in the report (the repository keeps its terms); three status
      labels (pre-specified, exploratory, post hoc); amendment codes kept to the appendix; abstract shortened; the
      sensitivity analysis and the latent model moved to the appendix with one main-text sentence each; one
      sentence relating the 20 November freeze to the 23 November tag; a band-pass objective mentioned as future work
      only (not run).

## A20 (post hoc): the timescale explanation tested at long horizons, and the open checks (written 2026-12-01, before any A20 outcome was computed)

**Why.** An audit of the repository and the working-session records on 2026-11-30 (AI-agent review, not human review)
found that the report's explanation of the failed P2, "the prior forgets within about a minute while drift stays
predictable at every horizon, so no horizon favours the prior", was never tested where it could be tested. A18
simulated only the registered lags (0.5 to 30 s), although the A17 plan called for the long-lag configuration; the
4 min sweep on the recordings (A17 part 2) ran only on the two drift-removed copies; and the stimulus-side,
elapsed-time and geometry results at long lags were computed but never summarised. The same audit listed checks that
were proposed and never run: the power of the P2 test (the "power about 0.2" quoted in working documents has no
committed source), whether the percentile bootstrap over 13 mice under-covers, a stimulus memory longer than one
trial (A18 fixed it), the latent model refitted without the trial-history inputs that may have absorbed the prior
(note 10), and subspaces fitted inside the decoder's training folds. On 2026-11-30 the author lifted the 25 November
restriction on further simulation, latent-model and neural-data runs for this amendment. Everything here is post hoc;
no registered result, A17 rule or earlier reading changes, whatever A20 shows.

**Code.** `scripts/29_A20.py` (stages listed in its docstring), and two opt-in options in `pns.sim_a18` whose
defaults leave every earlier output unchanged: `analyse_session` also records the paired-null change from the
shortest lag at every lag (`change_{lag}`), and `lds_readout`/`lds_inputs` accept `history=False` (drift inputs
only). Before this entry was committed, the stages `sim_longlag` and `lds_refit` were smoke-tested on seed 990 only
(outside the sweep seeds 1000 to 1031; outputs deleted, log rows kept), and the fold-wise decoder was checked to equal
`pns.decode.r2_cv` on random data. No A20 outcome below was computed before the commit. All outputs go to
`results/a20/` and `results_a20_longlag_raw/`.

**Part 1. The calibrated simulation at long horizons.** The A18 simulated sessions (the same calibrated parameters,
seeds 1000 to 1031, two seeds per recorded task) analysed with `config_a17_longlag.yaml` (lags 0.5, 2, 8, 30 s and 1,
2, 4 min; alpha chosen over the registered lags only). Conditions: no drift; no drift with a 3x prior (positive
control); low-rank drift at 1/3 and 1x the calibrated strength; strong stimulus memory with no prior; no prior and no
memory (null). The cosine-detrended copy is also analysed for no drift and drift 1x. Summaries are at the task level
(two seeds averaged, 16 tasks), with 10,000 task resamples (seed 0) for intervals.
- *Reproduction check (must pass before anything is read):* every quantity at the registered lags, and the
  full-population score, equals `results/a18/sim_seeds.csv` within 1e-9 (the 30 s paired-null change equals A18's
  `p2_change`).
- *R1, validity:* in the null condition, a lag is read only if fewer than 12 of 16 tasks score above zero there.
- *R2, the report's claim that no horizon up to 4 min selects the prior under drift:* at the calibrated drift, a
  long horizon (1, 2 or 4 min) "carries the prior" if at least 12 of 16 tasks score above zero and the mean is at
  least a quarter of the full-population mean. Supported if no long horizon carries it; contradicted otherwise.
- *R3, what the horizon does without drift:* for 2 and 4 min separately, the task-level difference (30 s score minus
  long-horizon score). "Prior content falls beyond the prior's timescale" if the 30 s score is higher in at least 12
  of 16 tasks at both 2 and 4 min; "contradicted" if the long horizon is higher in at least 12 of 16 tasks at either;
  otherwise "no clear change". Stated in advance: if R3 is contradicted, the report must not say that longer
  horizons cannot help because the prior forgets; it must say that, without drift, longer horizons keep selecting the
  prior because selection depends on how predictable each signal is relative to the others, not on how slow it is.
- *Descriptive, no reading:* per-lag prior, current-side and elapsed-time scores in every condition; the
  detrended copies against the recorded detrended sweep (A17 part 2); Spearman correlation of the no-drift profile
  with the prior's squared autocorrelation.

**Part 2. The recordings at long horizons, raw data.** Scripts 04 and 05 with `config_a17_longlag.yaml` on the raw
data, to the new root `results_a20_longlag_raw` (with `PNS_FIGURES=figures/a20_longlag_raw`). Reproduction check
(must pass): alpha and every registered-lag, PCA and random score, real and null, equal `results/` within 1e-9. Then,
for the raw root and both A17 drift-removed roots, per lag: corrected prior, current side and elapsed time (mouse
means, bootstrap intervals over mice), and the paired-null change of the prior from 0.5 s and from PCA (one-sided
Wilcoxon over mice; descriptive at every lag except the one reading below); geometry from the files script 04
already writes (split-half angle within each lag, angle to the 0.5 s and 30 s subspaces, readout basis, session
alpha) beside the angle expected between random 5-dimensional subspaces. *Reading:* the A17 part 2 rule applied to
the raw root: "band selection" only if the 60 s prior exceeds both the 0.5 s prior and PCA (paired-null, one-sided
Wilcoxon, p < 0.05 each); otherwise "no band selection". This does not change the A17 reading, which concerned the
detrended copies.

**Part 3. Power of P2 and a second interval method (committed results only).** The registered P2 per-mouse values
(the script stops unless they reproduce `results/stats/d5/primary.csv` exactly).
- *Power, recorded spread:* centre the 13 mouse values at their mean (primary) or median (sensitivity), add a true
  rise delta from 0 to 0.20 in steps of 0.01, resample 13 mice with replacement 10,000 times (seed 0), and record how
  often the one-sided Wilcoxon gives p < 0.05, raw and after Holm with the recorded P1 and P3 p-values. Reported: the
  smallest delta with 80% power, and power at 0.025, 0.05, 0.10 and 0.15.
- *Power, simulated:* the same test on 13 distinct simulated tasks (one seed each, 10,000 draws) using the A18
  per-session horizon changes in no drift, 3x prior, and drift 1/3 and 1x, with each condition's mean change and
  between-session spread beside the recorded spread.
- *Intervals:* beside the registered percentile bootstrap, a t interval, a BCa bootstrap (10,000, seed 0) and the
  Hodges-Lehmann interval for the median change; and the coverage of the percentile and t intervals at n = 13,
  estimated by treating the 13 recorded values as the population (2,000 outer by 2,000 inner resamples). No reading;
  these qualify the registered interval.

**Part 4. Longer stimulus memory.** The A18 memory term weights the last 10 stimuli by exp(-(j-1)/tau) with tau = 1
trial. Two new conditions, tau = 3 and tau = 6 trials with 20 stimuli kept, no prior, drift and every other setting
at the A18 low-rank calibration; the memory gain alone is re-fitted (the A18 damped iteration, calibration seeds 900
to 915) so that the full-population previous-side decodability matches the recordings' session median. Sweep seeds
1000 to 1031, registered lags. Readings, per tau:
- *M1, memory alone mimics the prior score:* at least 12 of 16 tasks positive and a mean at least half the recordings'
  session median (0.108), the A18 B2 rule.
- *M2, memory escapes the history control* (the last 5 sides regressed out of the target): the history-controlled
  score positive in at least 12 of 16 tasks. If so, the report must say the history control cannot exclude memories
  longer than about five trials. Also reported: how often a median of 16 simulated sessions is at or below the
  recordings' history-controlled median (−0.061), one seed per task, 20,000 draws.
- A condition whose calibration misses the acceptance band (25%) is reported as not calibrated, and its readings are
  not used.

**Part 5. The latent model without trial-history inputs, with a positive control.** The A18 part B model
(trial-indexed, 8 latents, instantaneous readout, same restarts and seeds) refitted with the >= 20 min cosine drift
inputs only. Conditions: 3x prior without drift (positive control), no drift, drift 1x, strong memory alone, null;
and the 3x prior condition with the original inputs (does the original specification pass a positive control?).
Rules, at the task level, as A18 part B: positive control passes if at least 12 of 16 tasks are positive and the mean
is at least half that condition's full-population score; B1, B2 and the null check unchanged. If the null check
fails, stop; if the positive control fails, stop ("the refitted model does not recover a strong prior without
drift"); if B1 and B2 pass, apply the refitted model to the 16 recorded sessions (stage `lds_real`, the script 05
pseudo draws, seed from the session id) with the reading "latent model finds prior content in the recordings" if
the one-sided Wilcoxon over 13 mice of the corrected score gives p < 0.05, otherwise "not found", reported beside
the full-population score. Otherwise stop, with the failing rule named.

**Part 6. Subspaces fitted inside the decoder's folds (recordings, registered lags).** For each session and each of
the five contiguous trial folds of the prior decoder, the RRR subspaces (lags 0.5, 2, 8 and 30 s, the session's
registered alpha) and PCA are refitted with the test fold's time span plus the 5 s embargo removed (pairs never cross
the gap; z-scoring from the training bins), and the prior is decoded from each fold's own subspace with the
registered ridge decoder and the script 05 pseudo sessions. Reproduction check (must pass): the same code with the
registered whole-session subspaces reproduces `results/decoding` prior scores within 1e-9. Reported: in-fold and
whole-session corrected scores and the paired-null 30 s minus 0.5 s change (mouse means, intervals). *Reading:* if
the in-fold change is positive (one-sided Wilcoxon over mice, p < 0.05), "contradicts: whole-session fitting hid a
rise"; otherwise "whole-session fitting does not explain the negative P2". Expected, not a reading: in-fold scores at
or below whole-session scores, because fitting on the whole session can only help the decoder.

**What A20 can and cannot change.** The registered P1 to P3 results, their tests and the A17 to A19 readings stand.
A20 can change the report's explanation, its wording of what long horizons do, its statement of power and interval
coverage, its account of stimulus memory and of the latent model, and the description of whole-session fitting. Each
reading above is reported whichever way it falls. Multiplicity: A20 adds 12 readings (R1 to R3, the raw band rule,
M1 and M2 for two kernels, the latent-model chain, the in-fold rule) to those listed in A17 to A19; none is corrected
for multiplicity.

**A20 result note (written 2026-12-01, after every A20 stage had run; post hoc).** Every reproduction check passed
before its stage was read: simulation at the registered horizons against A18 (256 rows, exact); raw long-lag refit
against `results/` (alpha equal, scores within 4e-14); in-fold code with whole-session subspaces against
`results/decoding` (4e-15); registered P2 mouse values exact. The readings, in the order committed:
- Part 1. R1 valid at every horizon (null at most 9 of 16 tasks positive). R2 "supported: no long horizon carries
  the prior under calibrated drift". R3 "supported: without drift, prior content falls from 30 s to 2 and 4 min"
  (13 of 16 tasks at each). Not foreseen: without drift the profile peaks near 8 s and the 0.5 s score is low, so its
  Spearman correlation with the squared prior autocorrelation is only 0.18.
- Part 2. Raw root: "no band selection" (60 s against 0.5 s: −0.106, p = 0.95; against PCA: −0.081, p = 0.85).
- Part 3. No reading. Power reaches 80% at a true rise of 0.19 (mean-centred), and not by 0.20 when median-centred;
  the mean-centred version rejects 15.6% of the time at zero because the recorded values are skewed, so it overstates
  power. Coverage of the registered percentile interval about 90.5%, t interval 92.3%. BCa interval −0.243 to −0.012.
- Part 4. Both memories calibrated (94% and 96% of the target). tau = 3: M1 not met (0.037, 10 tasks), M2 not met.
  tau = 6: M1 met (0.171, 13 tasks, 158% of the recorded median), M2 not met. So the history control excludes
  memories up to six trials; it is still blunt for a genuine prior.
- Part 5. Positive control passed (0.489, 16 tasks; with the original inputs 0.418, 16), null and B2 passed, B1
  failed (0.022, 10 tasks, against a full-population 0.167): "positive control passed but the prior is not retained
  under calibrated drift: stop". `lds_real` did not run on the recordings. Without drift the refit kept 0.113 of
  0.170, against 0.026 with the history inputs, so note 10's suspected mechanism was real but not sufficient.
- Part 6. "Whole-session fitting does not explain the negative P2" (in-fold change −0.212 [−0.509, −0.029], 4 of 13
  mice positive, p = 0.97; mean driven by NYU-30 at −1.83, session median −0.070).

Deviations and record-keeping:
- *Power at 0.025.* The power stage was told to report power at delta = 0.025, which is not on the committed 0.01
  grid. Its lookup crashed after the five-hour computation had written `power_curve.csv`. The lookup was changed to
  report the grid values 0.05 to 0.20 (0.02 and 0.03 are in the curve file). A `--reuse-power-curve` option finished
  the stage from the saved curve (same code and seeds; the file was checked unchanged).
- *Driver status.* The overnight driver recorded `exit=0` for every stage, whatever the stage did, because `$?` was
  read after a command substitution. Success was judged from each stage's log, and the driver is now fixed.
- *Script 30.* `scripts/30_sources_A20.py` (task data only: the timescales of the prior, the true block probability
  and the within-block prior) was written after this entry's commit, to check the report's explanation of why the
  prior's memory is short. It has no reading. It showed that the explanation was wrong (blocks alternating, not
  per-stimulus updating, set the memory), and the report was corrected.
- *Report.* The report was updated in the same commit as this note. The main text gained the raw long-horizon
  result, the simulation at long horizons, power and the second intervals, longer memories, the refit and the in-fold
  result, with details in a new appendix subsection. To stay within length, it lost two sentences on the per-unit
  drift reading and the jointly fitted memory (both remain in the appendix), the band-pass suggestion, and the freeze
  sentence of the introduction (stated in the appendix).

## Note 11 (2026-12-03): corrections after an independent AI-agent audit of every reported number (post hoc; record-keeping)

On 3 December an AI-agent audit (Claude, the main session plus six subagents briefed without the repository's earlier
review conclusions; not human review) recomputed, with its own code, the registered results and the numbers of A12 to
A18 from the per-session and per-seed files, and checked the documents against the code. The registered P1 to P3
results, the gate, and every pre-set reading of A12 to A18 reproduced. No correction below changes a registered
result or a pre-set reading. The A19, A20 and script 30 audit was still running when this note was written; its
corrections, if any, go in a later note. Corrections made in `RESULTS.md`, `README.md` and `report/main.tex`:

- **A18 wording.** "The pre-set reading is intermediate, so drift is a sufficient explanation in the model" reversed
  the rule: "drift sufficient" is a separate pre-set reading, not reached by the low-rank regime because the median
  horizon change stayed at +0.015. Now stated as such (RESULTS Summary, README, report).
- **A18 "72%".** It divided the memory-alone simulation's mean (0.078) by the recorded session median (0.108).
  Medians compared with medians give 69% (seed median 0.075) or 55% (task median 0.059). Corrected where quoted; the
  A19 table row is labelled as a mean.
- **A18 intervals and levels.** Prose intervals that were still seed-resampled replaced by the task-resampled ones
  in `task_intervals.csv` (30 s score, horizon change, per-unit x3 change, capture, per-unit capture); the horizon
  change's median stated over seeds (+0.015) and tasks (+0.007); the drop from no drift to recorded drift is also
  significant at the task level (13 of 16 tasks, one-sided Wilcoxon p = 0.003), which the text had implied it was
  not; 0.017 corrected to 0.015; the "19 to 39% wider" statement qualified.
- **A18 per-unit regime (disclosure).** Its prior gain was not refitted with its drift gains, so its full-population
  prior score was 0.240 at calibration (2.2 times the target) and 0.063 in the sweep; it does not have a prior of
  the recorded size.
- **A17 timescale in trials.** The "16.9 trials" per-bin value and its explanation (the prior constant through long
  gaps) were an artefact of converting 67 s with the median stimulus interval (3.9 s); with the mean interval
  (5.1 s) it is about 13 trials, agreeing with the trial-indexed 12.2.
- **A16/A17 "drift-removed".** The quadratic copy keeps a median 4.8% of variance in periods of 20 min or longer
  (about 50 times the prior's share), so "drift-removed" now reads "detrended", and the claim that the quadratic
  result contradicts the variance-ranking account is withdrawn. "A failed prediction" (A17) renamed "a prediction not
  confirmed at this precision".
- **Shared stimulus sequences (new disclosure).** The 16 sessions use only 5 distinct IBL pre-generated stimulus
  sequences (groups of 6, 5 and 3 sessions and two singletons), so for the prior the 13 mice are not independent
  replicates. Added to RESULTS (A17 timescales), the report (task description and limitations).
- **Noise of the corrected prior score (new disclosure).** For a single subspace the pseudo-session prior scores have
  a median interquartile range of 0.16 (0.5 s) to 0.23 (30 s) across sessions, with over 90% below zero, about three
  times the full-population prior score. Added to the report's limitations of the correction.
- **A14.** "A median 46.5% of each unit's spikes" (isolated spikes) was the value of one session repeated on every
  unit row; the median over sessions is 51% (range 40 to 67%). "Almost exactly linear (index -0.02)" replaced by the
  session range (-1 to +1; 7 of 16 with magnitude at least 0.73). "At most about 15% of the ramp" replaced by the
  session median, mouse means (18 and 21%) and the maximum (41%). Burst attenuation is no longer called "the known
  cause" of the negative coupling, since the isolated-spike check stays negative. The conservative coefficient is
  negative in 15 of 16 sessions (report).
- **A12/A13.** Mean absolute correlations 0.74 and 0.35 labelled as session means (mouse means 0.73 and 0.34); the
  15.6% amplitude change is over the 678 units with finite medians in both fifths; the pupil test removed a linear,
  not a quadratic, trend; the A13 commitment to check whether `spikes.depths` are drift-registered was never met and
  is now stated as open; the permutation tests "could not tell" rather than showing the causes "explain little".
- **Registered-analysis wording.** "All p at most 0.005" is 0.0053; the D10 penalty change also affected d = 3 and
  d = 10; the gain-over-prior row is null-corrected; the raw R^2 range in the report applies to the four RRR
  subspaces; "median 133" windows is 132; the report defines the drift flag; the pilot-table caption names the two
  tests that are not one-sided Wilcoxon tests; A12's label reads "exploratory (pre-registered)" in the report; the
  RESULTS header is dated 3 December and lists A20 as post hoc; README names the deviations D1 to D9.
- **Slides.** The presented slides are left unchanged; `slides/ERRATA.md` lists their corrections (the withdrawn
  0.159 reference and capture ratios, the speaker note on a persistent prior, labels, and the items above).

## A21: redesigned horizon test on a new pool of Brain-Wide Map sessions (written 2026-12-03, before any A21 outcome on simulated or real data; post hoc relative to the registered study, prospectively documented)

**Why.** An independent review on 3 December (`reports/overnight_plan_2026-12-03.md`, "Why this plan exists") found
that the registered design could not have detected the hypothesised effect even if it exists: (1) lagged RRR ranks
directions by predicted variance, so a small persistent signal (the prior: a median 0.27% of pre-stimulus population
variance after pseudo-session correction) cannot outrank a large slow one (a cubic elapsed-time trend: 25%) at any
horizon; (2) the Bayes-optimal prior is 81% explained by the mean of the last six sides, and blocks last about 46
trials; (3) the per-subspace prior decoder is noisier than the signal (pseudo-session interquartile range 0.16 to 0.23
against a full-population score of 0.064); (4) 13 mice and 5 shared stimulus sequences gave too few replicates, with
no power analysis in advance. A21 changes the objective, the decoder, the targets, the horizons and the sample, and
sets power in simulation before any real outcome. The registered P1 to P3 results are not re-tested and stand.

**What was done before this entry was written.** Computed, with no outcome: the pool census and its frozen list,
and downloading and preprocessing of pool sessions (scripts 31 and 32; inclusion checks only). Computed on two
synthetic sessions from the default simulator (not the A18 tasks) to time and debug the code: per-session scores of
the new metrics, whose numbers are not used for any decision here. No A21 metric has been computed on any real
session or on any A18-task simulated session.

**Data.** Development set: the 16 MOs sessions (exploratory; Stage 4 only). Confirmatory set: the frozen pool
`data_pool/meta/pool.json` (`31_census_pool.py`, seed 21): every (session, Beryl region) pair with at least 20 good
units (QC 1), at least 400 masked trials, at most 2 probes, region not root or void, and no session of the 13
development mice: 465 pairs, 162 sessions, 74 mice, 119 regions, 12 distinct stimulus sequences (identified by the
first 400 trials' sides and contrasts). Preprocessing and inclusion checks are those of `02_preprocess.py`
(`32_fetch_pool.py`). Pairs that fail download after retries or fail an inclusion check are excluded and listed; the
confirmatory analysis runs once, after every pair has a status file and every included pair is analysed
(`35_confirm_A21.py` refuses otherwise).

**Session analysis** (`pns.a21.analyse_session`, d = 5, 100 pseudo-sessions per session from
`pns.prior.pseudo_sides`, shared across objectives, horizons, targets and metrics; seed from the pair key).
- *Nuisance removal* (no labels): each unit's square-root counts regressed (ridge 1, valid bins) on a cosine basis of
  elapsed time with periods of at least 20 min plus the A11 event design (stimulus onset, first movement, feedback;
  raised cosines from -1 to 2 s); the same coefficients are applied to the trial windows at their centres.
- *Objectives* at horizons 0.5, 1, 2, 4, 8, 15, 30, 60, 120 and 240 s (`LAGS` 1 to 480 bins): O-RRR, the registered
  lagged RRR on the raw z-scored data; O-RRR-nr, the same on nuisance-removed data; O-CCA-nr, lagged ridge canonical
  correlation on nuisance-removed data (lambda = alpha tr(C)/p on each side; readout basis = orthonormalised top-d
  canonical weights of the present). One ridge multiplier per session and objective, shared by all horizons, chosen
  over the registered lags (0.5, 2, 8, 30 s) with purged contiguous folds: held-out rank-d R^2 for RRR (registered
  grid), held-out mean canonical correlation for CCA (10^-3 to 10). Baselines: PCA (raw and nuisance-removed) and a
  covariance-matched random subspace.
- *Targets*, pre-stimulus window, masked trials with finite windows and at least 6 earlier trials: `prior` (the
  Bayes-optimal prior), `hist6` (mean of the last 6 sides), `block_resid` (the block probability on trials 90 onward
  minus its least-squares fit on an intercept and the last 6 sides, fitted on those trials; pseudo versions built
  identically from pseudo blocks and sides). `side`: current side on nonzero-contrast trials with a choice,
  post-stimulus window, scored as AUC gained over a choice-only logistic model (registered C).
- *Metrics* for the r2 targets: D0, the registered decoder (ridge 1, five contiguous folds, pooled R^2); D1, 20
  contiguous chunks of trials assigned round-robin to five folds with 3 trials of embargo, the subspace features
  regressed on a cosine basis of trial time (periods at least 20 min) fitted on training trials only, ridge 1, pooled
  R^2; D2, the D1 predictions scored by the correlation between prediction and target after centring both within each
  test fold; CAP, cross-fitted coding-direction capture (per D1 fold, the unit-norm regression direction of the
  detrended trial-window activity on the target, from training trials; the squared norm of its projection onto the
  subspace, averaged over folds). Side uses the D1 folds and detrending.
- *Corrected horizon slope*: for each objective, target and metric, the least-squares slope of the score on log2 of
  the horizon over 0.5 to 60 s (8 horizons), computed for the real target and every pseudo target; corrected slope =
  real slope minus the median pseudo slope (the paired null of A6). H3 uses the paired difference of the O-CCA-nr and
  O-RRR slopes, corrected the same way.

**Primary hypotheses** (confirmatory set; Holm over three; one-sided Wilcoxon signed-rank over mouse means of the
corrected slopes of a mouse's pairs). H1: the prior slope under O-CCA-nr, with the metric selected by the gate, is
greater than 0. H2: the side slope under O-CCA-nr is less than 0. H3: the prior slope difference, O-CCA-nr minus
O-RRR, is greater than 0.

**Required robustness and readings.** Each primary test is repeated at the level of stimulus sequences (mean over
pairs within each sequence; exact sign-flip test and a bootstrap 95% interval over sequences) and with a mixed model
(intercept only; mouse groups; a sequence variance component; reported, not part of the reading). A hypothesis is
read **"supported"** if its Holm p < 0.05 and the sequence-level interval excludes 0 in the predicted direction;
otherwise **"not supported, informative"** if the gate's power for that test in the calibrated-drift condition was at
least 0.8, else **"inconclusive"**.

**Secondary, uncorrected.** S1, inverted U: under O-CCA-nr, the corrected prior score at 240 s minus its maximum over
8 to 60 s, one-sided Wilcoxon over mice (less than 0). S2: the H1 slope with `block_resid` and with `hist6` (a block
belief predicts block_resid positive; a pure stimulus memory predicts hist6 positive and block_resid flat). S3:
per-region H1 slopes for regions with at least 10 mice (descriptive). S4: rank correlation across pairs between the
feasibility budget (pseudo-corrected prior share of pre-stimulus variance over the 5th predicted-variance share of
RRR at 30 s, raw for O-RRR and nuisance-removed for O-CCA-nr) and the H1-style slope. S6, switch-aligned check, and
S7, behaviour-fitted prior, as in the plan, only if time allows; if run, they are reported with this label. (The
plan's S5, d = 10, is dropped: the runner fixes d = 5.)

**Simulation gate** (`33_sim_gate_A21.py`, run before any real-data A21 metric). The A18 simulator on the 16
recorded MOs tasks, 4 seeds per task (seeds 2100 to 2163), A18 calibrated gains, through the same session analysis.
Conditions: `nodrift` (calibrated prior, no drift); `lowrank_x1` (calibrated prior and low-rank drift); `perunit_x1`
(per-unit drift with the prior gain recalibrated, A18 rule, at most 4 updates, to the recorded full-population prior
score 0.108, fixing the A18 audit finding); `mem1_strong` (no prior, one-trial memory at the A18 B2 gain);
`mem6` (no prior, six-trial memory at the A20 gain); `null` (no prior, no memory). Rejection rates of the H1 test are
estimated from 1,000 resampled datasets of 74 pseudo-mice (one simulated session each, drawn with replacement):
power at alpha = 0.0167 in the prior conditions, false-positive rate at alpha = 0.05 in the no-prior conditions.
- G0: in `nodrift`, the O-RRR H1 rejection rate is at least 0.9 for at least one metric. If not, H1 and H3 are
  stopped (reported as such) and H2 and the secondary analyses still run.
- G1: a metric is eligible if its O-CCA-nr H1 false-positive rate is at most 0.07 in each of `mem1_strong`, `mem6` and
  `null`.
- Selection: the eligible metric with the highest O-CCA-nr H1 power in `lowrank_x1` (ties: `perunit_x1`, then the
  smaller median null interquartile range). If none is eligible, the metric with the lowest maximum false-positive
  rate is used and H1 and H3 readings are capped at "inconclusive".
The gate's power for H2 and H3 (side under O-CCA-nr; the H3 difference) in `lowrank_x1` is the power used in their
readings.

**Development set (exploratory).** The same analysis on the 16 MOs sessions, descriptive only; post hoc additions
there (the registered P2 recomputed with the selected decoder; the registered P2 at the level of the 5 sequences) are
labelled post hoc.

**What A21 can and cannot change.** It cannot change the registered P1 to P3 results. It can show whether the
horizon hypothesis holds once the objective ranks by persistence, in a sample about six times larger with no overlap
with the registered data. Every reading is reported whichever way it falls. Multiplicity: three primary tests (Holm),
the gate's rules, and the uncorrected secondary analyses.

## Note 12 (2026-12-03): corrections from the A19, A20 and script 30 part of the 3 December audit (post hoc; record-keeping)

The A19, A20 and script 30 numbers were recomputed independently (the A20 power curve was reproduced: 16.4%, 48.8% and
83.2% at a rise of 0, 0.10 and 0.19, mean-centred). No reading changes. Corrections:
- **Power headline.** "80% power only for a rise of about 0.19" quoted the mean-centred estimate, which the A20 note
  itself says overstates power (it rejects 16% at no rise). The median-centred estimate is 69% at 0.20, and centring
  at the Hodges–Lehmann estimate (5.1% at no rise) gives 68% at 0.20. The abstract, the report's registered-results
  paragraph, README and the RESULTS Summary now say power stayed below 80% up to a rise of 0.20.
- **Interval edge.** The whole-session P2 change appears as [−0.218, 0.002] (registered), [−0.217, 0.000] (A19) and
  [−0.217, −0.001] (A20 part 6) for the same 13 values: whether the upper end is above or below zero depends only on
  the bootstrap seed. Stated in RESULTS and the report.
- **Smaller items.** Effectively independent prior values per session: 30 counting all trials, about 22 over the
  decoded trials. Current-side gain range 0.14 (not 0.15) to 0.18. "The history control can exclude memories up to
  six trials" labelled a post hoc inference at the calibrated gains. RESULTS "Done already" now lists A20. The
  speaker script's 0.159 claim is added to `slides/ERRATA.md`.
- **Process facts recorded.** `logs/a20/status.txt` records `exit=0` for every stage including the one that crashed
  (the pre-fix driver bug), so it must not be trusted; each stage's own log is correct. `power_curve.csv` was written
  by the pre-fix run and finished from the saved curve (disclosed in the A20 note). Two development sessions
  (ZM_2241, ZM_2245) have identical task arrays (part of the 5-sequence disclosure of note 11).

## A21 result note (2026-12-04; written after every A21 stage had run)

**What ran.** On the `redesign-a21` branch, overnight 3 to 4 December, in the pre-registered order:
- *Stage 3, simulation gate.* Run 23:53 to 00:55; commit `3e98426`.
- *Stage 4, development set and its post hoc additions.* Run 00:55 to 00:59; commit `021149d`.
- *Stages 5 and 6, the confirmatory pool.* Downloads ran from about 22:45 to 03:54. The analysis was run on each pair
  as it arrived, with no outcome aggregated before Stage 6. Stage 6 ran once at 03:55; commit `6ebd93c`.

**Readings, in the committed order.**
- *Gate.* G0 passed: O-RRR detects a rise without drift for every decoder (rates 0.93 to 1.00). G1 failed for every
  decoder: the worst-case O-CCA-nr false-positive rates are D0 0.99, D1 0.69, D2 0.99 and CAP 0.89, all reached in
  the six-trial-memory condition. By the pre-set rule, D1 (the lowest worst case) was used and the H1 and H3
  readings are capped at "inconclusive". Gate power: H1 0.64 (D1, `lowrank_x1`), H2 1.00, H3 0.07.
- *Confirmatory pool.* 465 pairs listed, 456 included; 9 were excluded for 17 to 19 units against the minimum of 20,
  and there were no download failures. That leaves 74 mice and 12 sequences.
  - H1: median slope +0.0002, 38 of 74 mice, p = 0.45, Holm 0.91: **inconclusive** (capped).
  - H2: median −0.0005, 52 of 74, p = 0.0007, Holm 0.002, sequence interval −0.0009 to −0.0001: **supported**.
  - H3: median −0.0001, 36 of 74, p = 0.75, Holm 0.91: **inconclusive** (capped).
- *Secondaries (uncorrected).* S1 p = $6\times10^{-9}$, but uninformative by construction (see the deviations).
  S2: block_resid p = 0.12 and hist6 p = 0.59. S3: no region's interval excludes 0. S4: ρ = −0.03 and +0.04.
- *Development set (descriptive).* H1 5 of 13 mice positive, H2 10 of 13 negative (Holm 0.040), H3 8 of 13 positive.
  The registered decoder was reproduced to $2\times10^{-14}$. The registered P2 at the level of the 5 sequences is
  positive in 1 of 5 (sign-flip p = 0.78).

**Deviations and problems.**
1. *Per-unit calibration not accepted.* The per-unit-drift condition's prior gain did not reach the 10% tolerance in
   4 updates (final gain 0.227; full-population score 1.66 times the target 0.108; trace 0.240, 0.053, 0.134,
   0.165, 0.180). The sweep proceeded as the entry specifies, with the prior in that condition stronger than
   calibrated.
2. *D1 numerical fragility, found after the gate and not fixed.* D1's in-fold detrend is an unpenalised
   least-squares fit on 7 cosines. When a held-out chunk is the session's end, that fit extrapolates past the
   training trials (training condition number 1,380 against 14 for the whole session in `1e45d992`, with fitted
   values up to 190 standard deviations). The result is corrected scores of −10 to −160 in 36 of 384 simulated
   sessions (2 of the 16 tasks), 1 of 16 development sessions and 3 of 456 pool pairs. The registered code path was
   left unchanged, because changing a decoder after its gate had failed would amount to a second attempt at the
   gate. The rank-based tests that set the readings are robust to these values; means, bootstrap intervals and the
   mixed models are not.
3. *S1 is uninformative.* As specified, S1 compares the 4 min score with the maximum over four horizons (8 to 60 s).
   The maximum of four exchangeable noisy values exceeds a fifth most of the time, so a flat profile gives a
   significant "inverted U". This was noticed after the run, and S1 is reported with that caveat.
4. *Process.* Two downloaders were used (forward and reverse order), and the per-pair analysis ran in a loop while
   downloads continued; neither changes any computation. `block_resid` was residualised in-sample on the selected
   trials (task variables only), as noted in the plan. S5 was dropped before the pre-registration.
5. *Not run.* S6 (switch-aligned) and S7 (behaviour-fitted prior) were optional "if time allows" and were not run;
   CPU went to the confirmatory analysis.

**Post hoc observation from the gate (not a pre-set reading).** With a genuine prior and no drift, the O-CCA-nr prior
slope is never significantly positive and its median is negative, while O-RRR's is positive. So H1's predicted
direction does not follow from the generating model under the persistence-ranked objective. Together with G1, this
means a horizon slope cannot identify a block prior at these signal sizes.


## Note 13 (2026-12-04): the D1 detrend fix and how much it mattered (post hoc; after the A21 confirmatory run)

**Fix.** `pns.a21._detrend_fold` now fits the in-fold trend with a ridge of 1 on the cosine coefficients
(`DETREND_RIDGE = 1.0`, the nuisance-removal ridge; the intercept is unpenalised). The cause of the old failure:
the cosine basis spans the whole recording epoch, but in some sessions the decoded trials stop or thin out minutes
before the epoch ends, so the unpenalised fit is poorly constrained there and extrapolates onto the held-out final
chunk. `DETREND_RIDGE = 0.0` reproduces the committed `results_a21_*` outputs. Test:
`test_detrend_fold_does_not_extrapolate_when_trials_end_early`. The same function serves D1, D2, the side AUC gain
(H2) and CAP (training rows only, unaffected).

**How widespread** (`39_fix_check_A21.py --stage screen`, task timing only, no outcome). With pure-noise features
the old fit put a trend above 3 SD on held-out trials in 4 of 16 development pairs and 76 of 456 pool pairs (above
10 SD in 2 and 18; up to 300 SD). This is wider than the 3 visible blow-ups recorded in the A21 result note.

**How much it changed the results** (`--stage rerun --cut 10`, then `--stage summary`; `results_a21_fix/`). The 20
worst pairs (2 development, 18 pool) and 5 unaffected control pairs were re-run with the fix, same seeds. The control
pairs changed by at most 0.001 in any slope. Pool, mouse median slope / mice in the predicted direction / Holm p:

| Test | Committed | 18 worst pairs re-run with the fix | All 76 susceptible pairs dropped (65 mice) |
|---|---|---|---|
| H1 prior | +0.0002 / 38 of 74 / 0.91 | +0.0003 / 39 of 74 / 0.77 | +0.0005 / 35 of 65 / 0.70 |
| H2 current side | −0.0005 / 52 of 74 / 0.002 | −0.0006 / 52 of 74 / 0.001 | −0.0005 / 44 of 65 / 0.007 |
| H3 O-CCA-nr minus O-RRR | −0.0001 / 36 of 74 / 0.91 | +0.0000 / 37 of 74 / 0.77 | +0.0003 / 35 of 65 / 0.70 |

The H2 sequence interval excludes zero in every version (fixed: −0.0009 to −0.0001; susceptible dropped: −0.0008
to −0.00001). No reading changes. The means and mixed-model estimates move (H1 mouse mean 0.0081 committed, 0.0044
fixed), as expected from outliers. On the development set the bug drove the means entirely (H1 mouse mean −0.74
committed, +0.001 fixed) while medians and readings did not change.

**S1 corrected.** With the mean over 8 to 60 s in place of the maximum, the pool shows no inverted U: 40 of 74 mice
below zero, p = 0.40 (the registered maximum version gave p = 6e-9 from the selection bias alone). The development
set gives p = 0.03 (9 of 13; descriptive). `35_confirm_A21.py` now also reports `S1_mean_post_hoc`.

**Not covered here.** (1) The gate was not re-run with the fixed D1. Its false-positive failure is driven by the
six-trial-memory condition, where the registered decoder D0, which has no detrend, also reached 0.99, so the cap on
H1 and H3 almost certainly stands; `scripts/run_A21_fixed_overnight.sh` re-runs the gate, the development set and
the pool with the fix into `results_a21_*_fixed/` (about 1.5 to 2 h on 14 cores). (2) One session (`a7763417`,
ibl_witten_20, 5 pool pairs) keeps very large scores after the fix, and also under D0 in one region (GRN), so a
second, unidentified problem exists there; it is one mouse of 74 and does not move the rank-based tests.

## A22: which history kernel does pre-stimulus activity carry? (written 2026-12-04, before any A22 outcome on pool data; post hoc relative to the registered study, prospectively documented)

**Why.** A21 found that the prior-related signal has no horizon dependence and that horizon selection cannot separate
a block belief from a memory of recent stimuli (A21 result note; Note 13). A task-only calculation (no neural data)
shows why: in this task the Bayes-optimal block prior is itself close to a short stimulus memory. Over 20 pool
sessions its correlation with an exponential memory of past sides with time constant 4 trials has median 0.93, and a
linear combination of exponential memories with time constants 1 to 64 trials (of past sides and past choices)
leaves about 10% of its variance (median 0.099 on the development set). "Block belief or stimulus memory?" is therefore
mostly a question about the shape of the history kernel, and horizon selection is blind to it. A22 asks directly
which function of the trial history the full pre-stimulus population follows, with targets built so that the
candidate accounts make different predictions, and sets power in a simulation gate before any pool outcome.

**What was done before this entry was written.** (1) The A22 code (`pns.a22`) was run on the 16 development MOs
sessions (exploratory, as for A21): corrected R^2 of the ideal prior median 0.009 (mean 0.034); stimulus and choice
memories decode best at time constants of 1 to 4 trials and are near zero by 16; the four residual targets have
medians between -0.0004 and 0.0015; in all 16 sessions a choice model with memories of past sides and past choices
beats the ideal prior by cross-validated likelihood (median 0.021 nats per trial). (2) The decoder was debugged and
calibrated on pool activity rotated in trial order (alignment with the task destroyed): with a fixed ridge of 1 the
full-population decoder overfits (null R^2 -0.1 to -0.3), so the penalty is chosen by inner cross-validation per
target column; features are z-scored then clipped at 4 SD and the smallest penalty is 10^1.5, because two pairs gave
held-out R^2 of -12 and -108 from a few non-stationary trials otherwise; the planted amplitude was calibrated on 24
rotated pairs. (3) During that debugging one command also scored the unrotated features of one pool pair
(64977c74, CA1); its output was filtered out unseen. No other A22 target has been scored on real, unrotated pool
activity. The A21 pool results (prior and hist6 decodable from 5-dimensional subspaces at corrected R^2 about 0.02;
block_resid about 0) were known.

**Data.** Development: the 16 MOs sessions (exploratory). Confirmatory: the 456 included A21 pool pairs (74 mice, 12
stimulus sequences), unchanged.

**Session analysis** (`pns.a22.analyse_session`; seed from the pair key, salt "a22").
- *Trials*: masked trials with finite pre-stimulus windows (-0.6 to -0.1 s from stimulus onset), from trial 30 on.
- *Features*: square-root spike counts of every unit in that window, z-scored over the analysed trials, clipped at
  +-4 SD. No subspace, no nuisance regression.
- *Behaviour model* (choices only, never neural data): logistic regression of the choice on one indicator per
  nonzero signed contrast plus a history term, fitted on trials from 30 on. History families: none; ideal (logit of
  the ideal prior); stim (one exponential memory of past sides); act (one of past choices); both (one of each). Time
  constants from TAUS = 1, 2, 4, 8, 16, 32, 64 trials; families and time constants compared by 5-fold contiguous
  cross-validated log-likelihood. The best "both" model defines the behaviour prior and simulates pseudo-session
  choices.
- *Targets* (real sequence and 100 pseudo-sessions; pseudo block structure and sides from `pns.prior.pseudo_sides`,
  pseudo choices simulated from the behaviour model with the real contrast magnitudes): `prior` (ideal);
  `beh_prior`; `stim_tau` and `act_tau` for every tau in TAUS (exponential memory of trials before t);
  `bayes_resid` (prior minus its least-squares fit on all 14 memories, the nonlinear Bayesian part); `act_resid`
  (act_4 minus its fit on the 7 stimulus memories, choice memory beyond stimulus memory, driven by errors);
  `stim_resid` (stim_4 minus its fit on the 7 choice memories); `long_resid` (stim_32 minus its fit on stimulus and
  choice memories with tau <= 8). Residuals are computed per sequence, real and pseudo alike.
- *Decoder*: ridge, 20 contiguous chunks in 5 folds with a 3-trial embargo, features detrended inside each training
  fold on the slow cosine basis (`pns.a21._detrend_fold`, ridge 1), centred on the training trials; penalty chosen
  per target column from 10^1.5 to 10^5 (8 values) by 4-fold contiguous inner cross-validation. Score: pooled
  out-of-fold R^2; corrected score = real minus the median of the 100 pseudo scores.

**Simulation gate** (`41_gate_A22.py`, before the pool run). Each pool pair's real activity is rotated by a random
offset of at least 100 trials, re-z-scored and clipped, and a signal is planted along a random direction with per-unit
amplitude 0.045 (realistic: median planted corrected R^2 about 0.01 to 0.02, as the development set's prior) or 0.06
(strong). Conditions: null (nothing), short (stim_2), ideal (prior), long (stim_32), act (act_8), beh (behaviour
prior). 1,000 resamples of 74 mice with replacement; the registered mouse-level test below at alpha 0.05.
- A test is *eligible* for a positive reading if its rejection rate is at most 0.10 in every condition where its
  effect is absent by construction, at both amplitudes (K1: null, short, long, act, beh; K2: null, short, ideal,
  long; K3: null, act; K4: null, short, act; K5: null, two-sided).
- A test is *powered* if it rejects in at least 0.80 of resamples in its target condition at amplitude 0.045 (K1
  ideal, K2 act, K3 short, K4 long, K5 beh; K5 is also reported for the opposite sign under ideal).
- The gate also reports whether the median timescale profiles (stim_tau, act_tau) peak where the plant puts them.

**Confirmatory tests** (pool; `42_confirm_A22.py`). Per pair the corrected R^2; per mouse the mean over its pairs.
- K1 `bayes_resid` > 0: activity carries the Bayesian (nonlinear) part of the ideal prior beyond any linear memory
  of past sides and choices.
- K2 `act_resid` > 0: activity carries a memory of the mouse's own choices beyond the stimulus memory.
- K3 `stim_resid` > 0: activity carries a memory of past stimuli beyond the choice memory.
- K4 `long_resid` > 0: activity carries memory over more than about 8 trials beyond the short memories.
- K5 `beh_prior` minus `prior` (two-sided): which prior the activity follows better, the mouse's fitted one or the
  ideal observer's.

Mouse-level one-sided Wilcoxon signed-rank (K5 two-sided), Holm over K1 to K5. Robustness, reported with every test:
the sequence-level mean with a bootstrap 95% interval and sign-flip p, and a mixed model (pair within mouse) as in
A21. Readings: *supported* if Holm p < 0.05 and the test is eligible; *not supported* if Holm p >= 0.05 and the test is
powered; *inconclusive* otherwise (a positive result from an ineligible test, or a null result from an unpowered
one).

**Secondary (descriptive unless stated).** S1 timescale profiles: the median over mice of the corrected R^2 of
stim_tau and act_tau at every tau, with mouse-level Wilcoxon > 0 at each tau (uncorrected; descriptive). S2
behaviour: per session, the cross-validated log-likelihood of none, ideal, stim, act and both; the share of sessions
where "both" beats "ideal"; the distribution of fitted time constants. S3 neural against behavioural timescale: per
mouse, the centroid time constant of the act profile (tau weighted by the positive part of the corrected R^2) against
the mouse's median behavioural choice time constant (Spearman). S4 block-switch-aligned trajectories: the held-out
prior-decoder output, averaged over real biased-to-biased switches (-10 to +30 trials, signed towards the new block),
against the same average of the ideal prior, the behaviour prior and stimulus memories of tau 1, 4, 16 and 64:
which candidate's trajectory correlates best with the neural one over offsets 0 to 30. S5 corrected R^2 of `prior`
and `beh_prior` themselves (> 0, Wilcoxon), and by region (descriptive).

**What would change the conclusion.** If K1 is supported, activity carries a block belief that no linear memory
explains. If K1 is not supported but powered, the prior-related signal is consistent with a linear memory of recent
trials; K2 and K3 then say whether that memory is of stimuli, of the mouse's own choices or both, S1 and S3 say over
how many trials, and K5 says whether it follows the mouse's prior or the ideal observer's. If K1 is unpowered, A22
cannot tell a Bayesian block belief from a short memory at these signal sizes, and that is the finding.

**Rules.** The pool run (`40_run_A22.py --set pool`) starts only after this entry and the gate are committed; the
gate's eligibility is read from `results_a22_gate/gate.json` by `42_confirm_A22.py`; the confirmatory analysis runs
once, on every included pair.

**Addendum (2026-12-04, after the entry above was committed and before any gate or pool outcome was seen).** A check on
task data only: pseudo-session choices are simulated from a stationary behaviour model, so real choice-based targets
could carry slow structure (error streaks, same-side runs during disengagement) that the pseudo targets lack, which
would let slow neural drift inflate their corrected scores. Over 30 pool sessions the autocorrelation of every target
at lags of 5, 20 and 60 trials sits inside its pseudo distribution (median percentile of the real value 0.24 to 0.64;
act_resid 0.39, 0.39 and 0.55), so the pseudo-session null is matched for these targets. No design change.

## Note 14 (2026-12-04): a second decoder bug in A21 (per-fold feature scaling) and the cause of the outlier session (post hoc; after the A21 confirmatory run)

**What was found.** Note 13 left one unexplained outlier: session a7763417 (mouse ibl_witten_20, 5 pairs), whose
values stayed extreme after the detrend fix (GRN under D0, slope +0.76; MV under D1, +1.70 committed and +1.08
after the Note 13 fix). Two separate causes:

1. *Per-fold scaling (a bug in D1, D2 and the side AUC gain).* `r2_family` and `auc_gain_cv` standardised the
   features of each fold by their training-fold standard deviation. A canonical-correlation readout can load on
   units that are nearly silent; a subspace feature then has a tiny training-fold SD and, on held-out trials where
   the unit fires, values inflated by the ratio. In MV the held-out/training SD ratio exceeded 5 in 184 of 1,130
   fold fits (maximum 50), and D1's out-of-fold R^2 at 0.5 s was -14. Fix: centre on the training trials and scale
   by the SD over every analysed trial (unsupervised; no label information), `pns.a21.FOLD_SCALE = "all"`
   (`"train"` reproduces the committed results). With the fix the MV D1 slope is -0.055. Test:
   `test_fold_scaling_does_not_inflate_a_feature_nearly_constant_in_training`.
2. *Burst trials under the registered decoder D0 (not changed).* GRN has isolated trials with z-scored pre-stimulus
   activity up to 16 SD (typical maximum 4 to 6). D0 (the registered `pns.decode.r2_cv`: 5 contiguous folds, no
   detrend, training-fold standardisation) gives out-of-fold R^2 of -5.5 at 0.5 s rising to -0.4 at 60 s, hence the
   +0.76 "slope". Clipping z-scored features at 4 SD removes it (slope -0.04). D0 is the registered decoder, shared
   with the registered analyses, and was not the A21 decoder (D1 was selected), so it is left as registered.

**How much it matters.** Not yet measured on the pool: the full A21 rerun with both fixes
(`scripts/run_A21_fixed_overnight.sh`, results into `results_a21_*_fixed/`) was restarted on 4 December with both
fixes and its outcome is recorded below when it finishes. The A22 decoder (`pns.a22`) was written after this was
found: it centres only (features are z-scored once and clipped at 4 SD) and is not affected.

## A22 gate note (2026-12-04; after the A22 gate ran on rotated pool activity, before any A22 pool outcome)

**Gate as registered** (`results_a22_gate/gate.json`, "registered"; 456 pairs, 1,000 resamples of 74 mice; per-pair
corrected R^2, mouse means, mouse-level Wilcoxon). K1 to K4 are eligible (largest false-positive rate 0.002) but
unpowered: power at the realistic amplitude 0.000 (K1), 0.001 (K2), 0.129 (K3), 0.001 (K4); at the strong amplitude
only K3 reaches 1.0. K5 is ineligible: it rejects in 0.736 of resamples in the null condition.

**Why, and the revision.** Two problems, found in the gate library (no real outcome involved). (1) The corrected
R^2 has a long negative tail (a held-out R^2 can fall far below the pseudo median, not far above it), so mouse means
of it sit below zero under the null and the one-sided tests almost never reject, with or without a signal. (2)
Under the null, per-pair pseudo p-values are uniform (fraction below 0.05: 0.026 to 0.059 across targets), but
their means differ between the 12 stimulus sequences more than chance (Kruskal-Wallis p 0.03 to 0.24 across
targets; SD of sequence means 0.05 to 0.09 against 0.047 expected): every mouse that ran a sequence shares that
sequence's targets, so the 74 mice are not independent replicates and a mouse-level test overstates the evidence.
The revised version, fixed now and applied to the pool alongside the registered one: per pair the rank score 0.5
minus the pseudo-session p-value (symmetric about zero under the null); mean over pairs within mouse, then over mice
within each stimulus sequence; exact sign-flip test over the 12 sequence means (one-sided for K1 to K4, two-sided for
K5); Holm over K1 to K5; the same eligibility and power rules, from the same gate library.

**Gate, revised version.** Largest false-positive rate: K1 0.044, K2 0.024, K3 0.052, K4 0.000, K5 0.094: all
eligible. Power at the realistic amplitude: K1 0.009, K2 0.058, K3 0.363, K4 0.000, K5 0.988 (0.926 in the opposite
direction under the ideal plant). Only K5 is powered.

**What this means before any outcome.** At signal sizes like those in the development set, none of the residual
dissociations (Bayesian beyond linear memories, choices beyond stimuli, stimuli beyond choices, long beyond short
memory) can be detected even when planted; a null result on K1 to K4 is "inconclusive (underpowered)" under both
versions, never evidence of absence. The question the data can answer is K5: does activity follow the mouse's own
fitted prior better than the ideal observer's? Also checked and dropped before the pool run: a direct contrast of
choice memory against stimulus memory at matched time constants (suggested by the development set) rejects in 0.24
to 0.34 of null resamples under the revised version, because short choice memories have a small consistent excess
under the null (mean rank score +0.03 to +0.05 at 1 to 8 trials against about +0.01 for stimulus memories), so it is
reported only descriptively. Both versions are reported for every test; the revised one is the calibrated one.

## A22 result note (2026-12-04; after the A22 pool run)

**Run.** 456 of 456 pool pairs analysed, no errors (`results_a22_pool/`). Deviation after the run: the
block-switch-aligned trajectories (S4) first used the held-out prediction, which includes the training-fold target
mean; with contiguous folds and a blocked target that mean moves against the held-out chunk's block and dominated the
average (the "neural" trace fell after switches). S4 now uses the readout (prediction minus that mean); the pool was
rerun and every score is identical (9,120 of 9,120 rows), only S4 changed.

**Confirmatory tests.** Registered version (corrected R^2, mouse-level Wilcoxon, Holm): K1 median -0.0046 (21 of 74
mice positive), K2 -0.0008 (33), K3 -0.0001 (36), K4 +0.0003 (38), all Holm p = 1.0; K5 +0.0019 (44 of 74), Holm
0.63. Revised version (rank score, sign-flip over 12 sequences, Holm): K1 +0.019 (6 of 12 sequences), K2 -0.003 (6),
K3 +0.026 (9), K4 +0.030 (7), K5 +0.019 (7); Holm p 0.93, 0.93, 0.93, 0.62, 0.93. Readings, the same under both
versions: K1 to K4 inconclusive (not detected; underpowered by the gate); K5 not supported (powered: activity does
not follow the mouse's fitted prior detectably better than the ideal observer's).

**Secondary.** S1: memories of past stimuli and past choices are both decodable at every time constant up to 32
trials (mouse-level Wilcoxon p <= 0.003); stimulus memory peaks at 4 trials (median corrected R^2 0.021, 59 of 74
mice positive) and choice memory at 2 (0.024, 62 of 74); both fall to about a third by 16 to 32 trials. S2: the
choice model with memories of past sides and choices beats the ideal prior in 160 of 161 sessions (median 0.023
nats per trial); choice memory alone beats stimulus memory alone in 88%; fitted choice time constants are mostly 2 to
8 trials. S3: across 69 mice, the neural and behavioural choice time constants are unrelated (Spearman 0.07, p
0.57; both medians 4 trials). S4 (descriptive): after a biased-to-biased switch the readout moves towards the new
block more slowly than the ideal prior; over trials 0 to 30 the averaged trajectory correlates 0.94 with a 16-trial
stimulus memory, 0.91 with a 4-trial choice memory, 0.90 with the behaviour prior and 0.71 with the ideal prior. S5:
the ideal prior (median 0.015, 57 of 74 mice positive) and the behaviour prior (0.018, 63 of 74) are both decodable
from full populations (p < 1e-8); strongest regions with at least 9 pairs: MRN, SCm, GRN.

**Note 14 outcome (2026-12-04, after the full rerun with both fixes; `results_a21_{sim,dev,pool}_fixed/`).** Gate:
still no eligible decoder. D1's largest false-positive rate in the no-prior conditions rose from 0.688 to 0.947 and
its power under low-rank drift from 0.64 to 0.91 (the bugs had damped both); G0 passed for every decoder. By the
registered rule (no eligible decoder: the one with the lowest false-positive rate) the selected decoder changes from
D1 to CAP (0.865), and H1 and H3 stay capped at "inconclusive". Pool, selected decoder CAP: H1 median -0.0037 (24 of
74 mice in the predicted direction), Holm 1.0; H2 median -0.0006 (55 of 74), Holm 0.0008, sequence interval
[-0.0009, -0.0001], supported; H3 -0.0019 (30 of 74), Holm 1.0. With the fixed D1, for comparison with the committed
run: H1 -0.0004 (34 of 74, p 0.84), H3 -0.0001 (36 of 74, p 0.84); D2 H1 -0.0021 (29 of 74); D0 H1 +0.0009 (46 of
74, uncorrected p 0.036, from the decoder whose gate false-positive rate is 0.994). Development set: the same
readings (H2 supported, Holm 0.032). No reading changes; H2 is slightly stronger. The registered max-based S1 is still
biased by construction (Note 13).

## Note 15 (2026-12-04; after the A22 pool outcome): how far the ideal prior is from a memory in other tasks, and K5's power at the pool's own signal size (post hoc)

Written after the A22 pool results, while the report and slides were being updated. Neither part changes a reading.

**Part 1, task only (no neural or behavioural data; `scripts/44_task_identifiability.py`, already run when this was
written; output `results_task_kernel/`).** The A22 pre-registration showed that in the IBL task the ideal prior is
about 90% a linear mix of exponential memories of past sides. Would a task with other block statistics separate a
block belief from a memory better? For 15 block tasks generated like the IBL one (probability that the stimulus is on
the favoured side 0.55, 0.6, 0.7, 0.8 or 0.9; block lengths 10 to 50, 20 to 100 or 40 to 200 trials), 200 simulated
sessions each, the ideal prior was computed with the project's filter (`pns.prior`, generalised; identical output for
the IBL settings) and regressed on the seven A22 memories (time constants 1 to 64). Result: the share of the prior's
variance that no memory explains is 2% to 11% in every task (IBL: 10%); it peaks near 0.7 to 0.8 and is smaller for
both weaker and stronger evidence. The single best memory correlates 0.86 to 0.96 with the prior. What changes a lot
is that memory's time constant: from 1.5 trials (short blocks, strong evidence) to 20 (long blocks, weak evidence);
IBL 4.0. So within any one block task of this family the Bayesian-only part stays a tenth of the prior or less, and
the strong signature of a block belief is that the kernel *adapts* to the task's statistics: an observer that tracks
blocks changes its effective memory when block lengths or evidence strength change, and a fixed memory does not.
That needs data from the same animals under different block statistics, which the IBL release does not have.

**Part 2, supplementary gate (`scripts/45_gate_A22_matched.py`; specified here before it runs).** The registered
"realistic" gate amplitude, 0.045, was calibrated on 24 rotated pairs to give a median planted corrected R^2 of about
0.01 to 0.02. Over the full gate library it gave medians over mice of 0.041 for a planted ideal prior and 0.038 for a
planted behaviour prior, against 0.015 and 0.018 decoded from the real pool, so the planted signals were two to three
times the real ones and K5's power (0.988 revised, 1.0 registered) was measured on larger signals than the pool has.
Supplementary run: the behaviour prior and the ideal prior planted at amplitudes 0.025, 0.03 and 0.035 into pool
activity rotated as before (new rotations, seed salt "a22gate_matched"), every pool pair, 1,000 resamples of 74 mice,
both versions of K5. Reported: at each amplitude the median planted corrected R^2 and K5's rejection rate in the
planted direction. Use: if, at the amplitude whose planted size matches the pool's (about 0.015 to 0.02), K5's power
is below 0.80, the K5 reading stays "not supported" by the registered rule but is reported with that power, and the
statement "activity does not follow the behaviour prior better than the ideal one" is weakened to "no difference
detected; power at the pool's signal size is X". K1 to K4 are already unpowered at the larger amplitude and are not
rerun.

**Part 2 outcome (2026-12-05; `results_a22_gate/power_matched.json`; 456 of 456 pairs, no errors).** The planted
size depends very steeply on the amplitude. At 0.025, 0.03 and 0.035 the planted behaviour prior decodes at medians
over mice of -0.002, 0.002 and 0.007, and the planted ideal prior at -0.002, 0.000 and 0.004. At 0.045 they were 0.038
and 0.041. So none of the new amplitudes matches the pool (0.018 and 0.015); the matching amplitude lies between 0.035
and 0.045. K5's power to detect a planted behaviour prior, revised (calibrated) version: 0.007, 0.307 and 0.540 at the
three new amplitudes, against 0.988 at 0.045. Its power in the opposite direction under a planted ideal prior: 0.007,
0.019 and 0.605, against 0.926. The registered version (ineligible: null false-positive rate 0.736) reaches 0.957 at
0.03 and 1.0 at 0.035. Power at the pool's own signal size is therefore between about 0.54 and 0.99 for the revised
test and was not pinned down. By the use rule above, the K5 reading stays "not supported" by the registered rule, but
the statement is weakened: no difference was detected between how well activity follows the behaviour prior and the
ideal prior, and power at the pool's signal size is between 0.54 and 0.99, so a real difference of that size could
have been missed. A side finding: the 24-pair calibration of the "realistic" amplitude did not represent the full
pool. Near the detection threshold the decoder's response to amplitude is steep, so small calibration errors move
planted sizes several-fold.

## A23: a joint latent model of choices and activity (written 2026-12-05, before any A23 outcome on unrotated pool or development activity; post hoc relative to the registered study, prospectively documented)

**Why.** A22 and note 15 left one question open: would a different kind of model, rather than more data, separate a
block belief from a memory of recent trials? A22 decoded each candidate history variable with its own decoder and
spent the data once per candidate; its residual tests (K1 to K4) were unpowered. The answer given after A22 was
"mostly no, because the task, not the model, limits how far the accounts differ (about a tenth of the prior's
variance)", with two model changes that could use that tenth more efficiently: one latent history variable read out
by all neurons at once, with a parametric update rule compared across families by held-out likelihood; and the same
latent also driving the choices, so the mouse's choices constrain it trial by trial. A23 builds that model and gates
it before any outcome. Expectation stated now: J0 (below) is likely powered; J1 is likely unpowered (note 15: the
families differ in about a tenth of the prior's variance); J2 is uncertain.

**What was done before this entry was written.** The code (`pns.a23`) was written and debugged on pool activity
rotated in trial order only (alignment with the task destroyed): one pair with all conditions and 100
pseudo-sessions (timing, 55 s per pair), three pairs and then 24 and 48 pairs with 40 pseudo-sessions (null, ideal
and behlat conditions at amplitude 0.045, and the ideal and behlat conditions at 0.1 on three pairs), and the
real-session path once on one rotated pair. Two design changes came from those runs, both before this entry:
1. The choice-selected latent is selected once, on the real choices, and the same formula is then evaluated on
   every pseudo-session. Re-selecting it on simulated pseudo choices made J0 sit above its pseudo distribution with
   nothing planted (rank +0.02 to +0.30 in four of four pairs), because latents of different kinds lose different
   amounts of held-out likelihood to overfitting.
2. The readout weights are shrunk across units by empirical Bayes. With one unshrunk least-squares weight per unit,
   a latent planted at amplitude 0.045 barely moved J0: per unit it explains about 0.2% of the variance, about the
   held-out cost of fitting one free weight on about 400 trials. With shrinkage, the mean ranks over 48 rotated pairs
   with nothing planted are J0 -0.008, J1 -0.012, J2 -0.019 and size -0.024. At amplitude 0.045, J0 is +0.097 with
   the choice latent planted and +0.085 with the ideal prior planted, while J1 and J2 stay within 0.04 of zero.

No A23 statistic has been computed on unrotated pool or development activity. Every A21 and A22 pool result is
known (A22 and note 15: the prior and behaviour prior are decodable, the residual tests are unpowered, behaviour
prefers a memory of past choices and sides to the ideal prior in 160 of 161 sessions).

**Model** (`pns.a23`). On each trial t a scalar latent z_t, computed from trials before t, enters
- the choice model: logit P(choice = +1) = intercept + one weight per nonzero signed contrast + beta z_t (L2 penalty
  0.1 on every weight but the intercept, as the A22 behaviour model);
- the activity model: x_it = mu_i + w_i z_t + slow drift + noise, for every unit i (square-root spike counts in the
  pre-stimulus window -0.6 to -0.1 s, z-scored and clipped at 4 SD as in A22). The drift is removed inside each
  training fold on the slow cosine basis (`pns.a21._detrend_fold`, ridge 1), from the features and the latents
  alike. Noise is Gaussian and independent across units (variance floored at 0.05). The weights w_i are shrunk by
  empirical Bayes: a normal prior with variance tau^2 per candidate, tau^2 estimated as the mean squared
  least-squares weight minus its mean sampling variance (floored at 0), and each weight multiplied by
  tau^2 / (tau^2 + its sampling variance).

Candidate latents (352; each z-scored over the analysed trials):
- none (no latent);
- stimulus memory, time constants 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48 and 64 trials;
- choice memory (choices in stimulus coordinates), the same 13 time constants;
- mix: choice memory (tau_a) plus kappa times stimulus memory (tau_s), with tau_a and tau_s each one of 1, 2, 4, 8,
  16, 32 or 64 and kappa one of -1, -0.5, -0.25, 0.25, 0.5 or 1;
- Bayesian block belief: a two-state block filter on past stimulus sides, 2 P(left block) - 1, with switch
  probability per trial h of 0.2, 0.1, 0.05, 0.025, 0.0125 or 0.00625 and evidence gamma (probability that the
  stimulus is on the block's side) of 0.6, 0.7, 0.8, 0.9 or 0.95;
- the ideal prior (the task's exact filter, `pns.prior`).

The stimulus, choice and mix candidates form the linear class; the Bayesian and ideal candidates form the Bayesian
class.

**Fitting and scoring.** The trials, folds and pseudo-sessions are as in A22:
- *Trials:* masked trials with finite windows, from trial 30 on.
- *Folds:* 20 contiguous chunks in 5 folds, with a 3-trial embargo.
- *Pseudo-sessions:* 100 per pair. Sides come from the task generator, and choices are simulated from the session's
  A22 behaviour model with the real contrast magnitudes.

In each training fold, every candidate is fitted to the activity (closed form) and to the choices (batched Newton),
on the real sequence and every pseudo-session. Selection within a class, or over all candidates, uses
training-fold likelihood. Scoring uses the summed held-out log-likelihood, in nats per held-out trial. The
statistics are:
- **J0:** held-out activity likelihood of the latent selected by the real choices, minus that of no latent. The
  latent is selected per fold, and its formula is evaluated on each pseudo-session.
- **J1:** held-out activity likelihood of the best Bayesian-class latent minus the best linear-class latent, both
  selected on activity.
- **J2:** held-out activity likelihood of the latent selected on activity (over all candidates) minus the latent
  selected by the choices.
- **size:** held-out activity likelihood of the activity-selected latent minus no latent.
- **B1 and JB1 (descriptive):** the J1 comparison on the choices alone, and on choices plus activity.

The per-pair score is the rank 0.5 minus the pseudo-session p-value (the A22 revised version). Seed from the pair key,
salt "a23".

**Simulation gate** (`46_gate_A23.py`, on every pool pair, before the pool run). Each pair's activity is rotated as
in A22 (a new rotation, salt "a23gate") and a latent is planted along a random direction with per-unit amplitude
0.035, 0.04, 0.045, 0.06 or 0.1. The choices stay real. The conditions are:
- null (nothing planted);
- short (stim_2);
- ideal (ideal prior);
- long (stim_32);
- act (act_8);
- beh (the A22 behaviour prior);
- behlat (the latent the A23 choice model selects on all analysed trials).

The test is 1,000 resamples of 74 mice, each mouse with all its pairs: mean over pairs within mouse, then over mice
within stimulus sequence, then an exact sign-flip test over the sequence means at alpha 0.05.

| Test | Direction | False-positive conditions | Power condition |
|---|---|---|---|
| J0 | one-sided > 0 | null | behlat |
| J1, positive reading | two-sided | null, short, long, act, beh, behlat | ideal |
| J1, negative reading | two-sided | null, ideal | beh |
| J2 | one-sided > 0 | null, behlat | ideal |

A reading is *eligible* if its false-positive rate is at most 0.10 in each of its false-positive conditions at every
amplitude. It is *powered* if its power is at least 0.80 at the reference amplitude 0.04. Note 15 places the pool's
A22 signal size between the A22 gate's 0.035 and 0.045; 0.04 is the interpolated match, and the power at 0.035 and
0.045 is reported with it.

**Confirmatory tests** (`48_confirm_A23.py`; the same sequence-level sign-flip test on the pool, Holm over J0, J1
and J2).
- J0 > 0: the latent that biases the mouse's choices is carried by pre-stimulus activity.
- J1 two-sided: positive means activity follows a block belief better than any linear memory; negative means a
  linear memory better than any block belief.
- J2 > 0: activity follows a different history variable from the one that biases choices.

Readings:
- *Supported:* Holm p < 0.05 and the reading in that direction is eligible.
- *Not supported:* Holm p >= 0.05 and the test is powered; for J1, powered in both directions.
- *Inconclusive:* otherwise.

Reported with each test:
- the mouse-level Wilcoxon on the rank scores;
- the sequence-mean interval;
- the median raw and corrected statistic in nats per trial.

**Power at the pool's own signal size** (pre-specified because of note 15). The pool's J0 corrected statistic
(median over mice) is compared with the gate's planted J0 under behlat at each amplitude. The matching amplitude is
interpolated, and each test's power is read there by linear interpolation of its power curve. This is reported next
to the reading. If it differs from the reference-amplitude power across the 0.80 line, the statement is qualified as
in note 15; the reading rule itself is unchanged.

**Descriptive.**
- D1: profiles of the held-out activity gain over all candidates (median over mice), and the best candidate in each
  family.
- D2: which family the activity and the choices select, per pair and session.
- D3: the choices alone, best Bayesian against best linear latent (held-out), per session.
- D4: the time constant of the best choice-memory latent for activity against that for choices, per mouse
  (Spearman), redoing A22 S3 with likelihood-selected time constants.
- D5: the joint comparison (JB1), and size.

**What would change the conclusion.**
- *If J1 is supported in the positive direction:* activity carries a block belief that no linear memory matches, and
  the joint model found what A22's separate decoders could not.
- *If J1 is inconclusive:* the model change does not overcome the task's limit; that confirms the answer given after
  A22, now measured rather than argued.
- *If J2 is supported:* the history variable in activity is not the one that biases choices.
- *If J2 is not supported and powered:* activity and choices are consistent with one shared latent.

**Rules.** The pool run (`47_run_A23.py --set pool`) starts only after this entry and the gate outcome are
committed. The gate's eligibility is read from `results_a23_gate/gate.json`. The confirmatory analysis runs once, on
every included pair.

## A23 gate note (2026-12-05; after the A23 gate ran on rotated pool activity, before any A23 pool outcome)

**Gate as registered** (`results_a23_gate/gate.json`; 456 pairs, 0 errors; 1,000 resamples of 74 mice; rank score,
mouse means, sequence means, exact sign-flip test).

| Test | Largest false-positive rate (where) | Eligible | Power at 0.035 / 0.04 / 0.045 / 0.06 / 0.1 | Powered at 0.04 |
|---|---|---|---|---|
| J0 (> 0) | 0.002 (null) | yes | 0.342 / 0.701 / 0.851 / 0.991 / 1.000 (behlat) | no |
| J1, positive reading | 0.020 | yes | 0.000 / 0.000 / 0.001 / 0.028 / 0.201 (ideal) | no |
| J1, negative reading | 0.154 (null; ideal 0.114 at 0.035 and 0.04) | no | 0.076 / 0.072 / 0.079 / 0.138 / 0.999 (beh) | no |
| J2 (> 0) | 0.777 (behlat at 0.1; below 0.06 elsewhere) | no | 0.011 / 0.016 / 0.011 / 0.018 / 0.921 (ideal) | no |

The latent the choice model selects on all analysed trials (the behlat plant) is a mix latent in 404 of 456 pairs,
Bayesian in 29, choice memory in 12 and stimulus memory in 11.

**What the gate shows, before any outcome.**
- *J0 is the one usable test.* It is calibrated (false-positive rate 0.002) and close to powered: 0.70 at the
  reference amplitude, 0.85 at 0.045. A J0 rejection on the pool is "supported"; a non-rejection is
  "inconclusive", and the power at the pool's own signal size (pre-specified) says how much that means. J0 also
  rejects when other history latents are planted (ideal 0.59, beh 0.65, act 0.48, short 0.37 at 0.04; long 0.01),
  as expected: the choice-selected latent correlates with most of them. J0 > 0 therefore means "the choice latent
  explains activity", not "only the choice latent does".
- *J1 cannot answer the model-class question at this signal size.* With the ideal prior planted, the best
  Bayesian latent beats the best linear one in essentially no resample below amplitude 0.1 (0.20 there). The linear
  class contains mixes of choice and stimulus memories that approximate the ideal prior closely enough that, with
  one latent per session and the folds' selection noise, the held-out difference is lost. This is the expectation
  written in the A23 entry (note 15: the families differ in about a tenth of the prior's variance), now measured on
  the model built to use that tenth. The negative direction is miscalibrated: with nothing planted J1 sits slightly
  below its pseudo distribution (median rank -0.04) and the sign-flip test rejects in 0.15 of resamples. Under the
  registered readings J1 can only be "supported" in the positive direction (practically unreachable) or
  "inconclusive".
- *J2 is ineligible.* With the choice latent planted at amplitude 0.1, the activity-selected latent beats the
  choice-selected one in 0.78 of resamples. Probable reason (not separately checked): per fold, the choice model
  picks a neighbour of the planted candidate (the choices determine it only roughly), while a strong activity signal
  picks the planted candidate itself, so J2 > 0 reflects the imprecision of the choice selection rather than a
  different latent. Its power is also near zero at the realistic amplitudes. J2 is reported descriptively only.
- B1 (choices only, Bayesian minus linear) does not depend on the plant because the choices are real: its median
  rank is +0.134 in every condition. That is a behaviour (task-data) result, not a neural one, and is reported with
  the pool under D3.

**Unchanged.** The pool run, confirmatory tests, readings and descriptive analyses follow the A23 entry unchanged.
The gate profiles (`results_a23_gate/profiles/`, 34 MB, every candidate in every condition) are not committed:
no script reads them and `46_gate_A23.py --stage library` rebuilds them.

## A23 result note (2026-12-05; after the A23 pool run)

**What ran.** `47_run_A23.py --set pool` on all 456 included pairs (74 mice, 161 sessions, 12 stimulus sequences;
0 errors; 84 min on 8 workers), after the gate note was committed (`b6a7767`). `48_confirm_A23.py` once on all pairs
(`results_a23_pool/confirm.json`, `profiles.csv`, `pairs.csv`; figure `report/figures/rfig_a23.pdf`). The script
was checked beforehand on a stand-in pool built from the gate library's null condition (rotated activity, fake
choice columns), in the scratch area; that check found no bug. Median 33 units and 494 analysed trials per pair.

**Confirmatory tests** (rank score, sequence means, exact sign-flip; Holm over J0 to J2).

| Test | Sequence mean rank (95% interval) | Sequences > 0 | p | Holm p | Mice > 0; mouse Wilcoxon p | Corrected, nats per trial (mouse median) | Reading |
|---|---|---|---|---|---|---|---|
| J0 | +0.097 (+0.061 to +0.132) | 11 / 12 | 0.0007 | 0.0022 | 50 / 74; 0.0004 | +0.023 | supported |
| J1 | -0.033 (-0.094 to +0.019) | 6 / 12 | 0.320 | 0.320 | 28 / 74; 0.108 | -0.020 | inconclusive (underpowered in both directions) |
| J2 | +0.042 (-0.006 to +0.104) | 8 / 12 | 0.092 | 0.184 | 43 / 74; 0.141 | +0.038 | inconclusive (ineligible; underpowered) |

Per pair, J0's pseudo-session p is below 0.05 in 21% of pairs (5% expected under no effect).

**Power at the pool's own signal size** (pre-specified). The pool's J0 corrected median (+0.023) lies between the
planted values at amplitudes 0.045 (+0.013) and 0.06 (+0.040); the interpolated amplitude is 0.051. Power there:
J0 0.91, J1 positive 0.01, J1 negative 0.10, J2 0.01. The pool's signal is somewhat larger than A22's reference
amplitude assumed; J0 is powered at it, and J1 and J2 are not, so the J1 and J2 readings stand as inconclusive with
no qualification needed. J1's pool value (-0.033) is where the gate's null condition sits (median rank -0.042), so
it carries no evidence in either direction.

**Descriptive.**
- *D1, activity by latent* (median over mice of the corrected held-out gain, nats per trial). Stimulus memories peak
  at 2 to 3 trials (+0.036), choice memories at 1.5 to 2 trials (+0.033); both stay near +0.03 out to 8 to 12 trials
  and fall to zero by 32 to 64. The best Bayesian filter (switch probability 0.05, evidence 0.8) gives +0.037, the
  ideal prior +0.032, the best mix (stimulus memory 1 trial plus 0.5 times a 32-trial choice memory) +0.047. Every
  family's best candidate lies within about 0.015 nats per trial of every other's: the profile is flat over the
  short memories and the block filters, as the gate predicted for latents this correlated.
- *D2, selected latents.* Activity selects a mix in 385 pairs, a stimulus memory in 32, a Bayesian filter in 22, a
  choice memory in 10 and the ideal prior in 7 (largely the candidates' share: 294 of 352 are mixes). The choices
  select a mix in 152 of 161 sessions in held-out terms, and in 147 when fitted to all trials (median choice memory
  4 trials, stimulus memory 8, weight 0.25). The planned count of pairs whose selected latent has positive gain is
  uninformative (it is the maximum over candidates, so positive in every pair).
- *D3, choices alone.* The best linear latent beats the best Bayesian one, held out, in 120 of 161 sessions (median
  difference 0.009 nats per trial). Median gain over the psychometric-only choice model: mix 0.047, choice memory
  0.045 (best at 2 to 3 trials), stimulus memory 0.027, Bayesian 0.027, ideal prior 0.023. Relative to choices
  simulated from the A22 behaviour model, the real choices favour the Bayesian class somewhat more (median B1 rank
  +0.13 in the gate, where choices are real); the A22 behaviour model is itself linear, so this says the simulated
  mice are more linear than the real ones, not that the real ones are Bayesian.
- *D4, time constants.* Per mouse, the best choice-memory time constant for activity (median 6 trials) and for
  choices (median 3) are unrelated (Spearman 0.07, p 0.53, 74 mice), as in A22 S3. With the activity profile this
  flat between 1.5 and 12 trials, each mouse's activity optimum is poorly determined, so this is weak evidence.
- *D5.* Joint (choices plus activity) Bayesian minus linear: mean rank 0.000. Size (activity-selected latent against
  no latent): corrected +0.053 nats per trial, mean rank +0.067.

**Deviations.** None in the analysis. The figure's layout was changed after the first run (the grey band marking
A22's assumed signal size in panel a was replaced by a line at the matched amplitude computed by the script;
legend and tick labels moved), and the script rerun; the numbers are unchanged.

**What A23 shows.** One latent history variable, chosen by the mouse's own choices, also explains pre-stimulus
activity across the brain (J0 supported; 11 of 12 stimulus sequences; power 0.91 at the pool's signal size). This
is the first confirmatory link in this project between the variable that biases behaviour and the variable in
activity, tested as one model rather than correlated afterwards. What that variable is cannot be resolved: as
expected in the A23 entry, the joint model does not overcome the task's limit. Block filters, the ideal prior and
short linear memories explain activity about equally (D1), the class comparison sits at its null value (J1), and
the gate shows it would not have detected a Bayesian latent even at the pool's signal size. Behaviour, which has far
more signal per trial, prefers linear memories (D3, 120 of 161 sessions), consistent with A22.

## A24: robustness of A23's J0 (written 2026-12-05, after the A23 pool outcome and two outside reviews of it, before any A24 outcome; exploratory)

**Why.** Two reviews of A23 (an outside assessment and an independent AI-agent code review, both pasted into the
working session on 5 December) raised points about J0 that were checked before this entry was written:
- J0's raw held-out gain is negative in most pairs. The choice-selected latent beats "no latent" in 38% of pairs
  (median -0.014 nats per trial), and the latent selected by activity in 27% (median -0.080). J0 is positive only
  relative to the pseudo-sessions, whose latents lose more. Recomputed here from `results_a23_pool/sessions/`.
- The latents activity selects are dominated by a 64-trial choice memory (187 of 456 pairs) and by the weighting
  kappa = -1, "choice memory minus stimulus memory" (165 pairs), a slow running average of the side the mouse errs
  towards. Recomputed here from `results_a23_pool/pairs.csv`.
- The pseudo-choices come from a stationary behaviour model, and the gate rotated the activity in time. The gate
  therefore never tested a slow trend shared by real choices and activity. The in-fold detrend removes only
  periods of 20 min or more (`pns.timescales.MIN_PERIOD_MIN`), and a 64-trial memory spans about 4 min. One
  review measured that real choices drift more slowly than the behaviour model's (median ratio 1.17).
- Nothing in A21 to A23 controls for movement or arousal.
- The pool was already analysed by A21 and A22 before A23 was written, so A23 is not an independent confirmation.

A24 is exploratory: it runs on the same pool, after the A23 outcome. It does not touch J1 or J2.

**Checks** (`pns.a24`, `scripts/49_robust_A23.py`).
1. *Session-swap null.* The 161 sessions use 12 pre-generated stimulus sequences, and sessions on the same sequence
   have identical sides and contrasts trial by trial (checked for every sequence before this entry). For each pair,
   every session of another mouse on the same sequence is a donor. J0 is computed with the donor's real choices in
   place of the mouse's own, on the analysed trials both sessions have, with the same folds and the candidate the
   real choices select in each training fold. The real J0 is computed on the same trials. Per pair, the rank score
   is 0.5 minus (1 + donors at or above the real J0) / (1 + donors). Pairs are averaged within mice, then within
   sequences, and tested with A23's one-sided exact sign-flip over sequences. The swap-corrected J0 (real minus
   median donor) is reported too. Donors share the stimulus history, so this null removes everything any mouse's
   choices on that sequence would give, including stimulus memory and slow choice statistics. It asks whether
   activity follows the mouse's *own* choice history beyond that. The swap null has no gate; its power is unknown.
2. *Movement and arousal control.* Three per-trial covariates are partialled out inside each training fold, from the
   features and the latents alike, alongside A23's cosine drift: mean wheel speed over the pre-stimulus window (-0.6
   to -0.1 s), mean wheel speed over the 2 s before that window, and the previous trial's log reaction time. J0 and
   size are recomputed with and without them against A23's own 100 pseudo-sessions (A23 seed). Without the
   covariates this reproduces A23's J0 exactly (checked on one pair; the run reports the largest difference over all
   pairs). Pose, pupil and video motion energy are not in the local data; whether to fetch them is a separate decision.
3. *Raw gains* are reported for every version, next to the corrected ones.

**Readings.** For each check: "J0 survives" if the one-sided sign-flip p is below 0.05, otherwise "J0 does not
survive this check". With two checks there is no correction, and both are exploratory. Interpretation fixed now:
- If J0 fails the swap null, the A23 result cannot be attributed to the mouse's own choice history. It may come from
  stimulus history or from slow choice statistics shared across mice, and A23's wording must say so.
- If J0 fails the movement control, wheel movement or reaction-time state can account for it.
- If J0 passes both, it is an association between pre-stimulus activity and the mouse's own slow choice history.
  That is still not evidence that the latent is a belief, because video-based movement and arousal remain
  uncontrolled.

**Rules.** The run covers every included pool pair once. Results go to `results_a24/`.

## A25: matched-unit-count control for the strict stable-unit subset (written 2026-12-05, before any A25 outcome; exploratory)

**Why.** "Where the session-time mode stands" in `RESULTS.md` names one main unresolved challenge. In the 5 original
MOs sessions that keep at least 20 units stable in both firing rate (A12 rule) and spike amplitude (A13: absolute
Spearman correlation of amplitude with time below 0.5), elapsed-time decoding from the 30 s subspace falls from 0.73
to 0.49, and from PCA from 0.68 to 0.43. Fewer units, or the mode living in unstable units, would both produce that
drop. The outside assessment of 5 December put this control first.

**Design** (`pns.a25`, `scripts/50_stability_A25.py`; original MOs data, `data/interim/`; unit flags from
`results/a13/units_*.csv`). In each of the 5 sessions (n stable units = 20, 39, 29, 20, 21), the following are put
through the registered pipeline unchanged (`fit_session`, d = 5, then the registered elapsed-time decoder):
- the stable subset (this reproduces A13: 0.771 and 0.731 in session 0f77ca5d, as stored in `results_ampstable/`);
- all units;
- 40 random subsets of exactly the stable subset's size, drawn from each of three pools: all units, rate-stable
  units only (which isolates amplitude stability among rate-stable units), and units not stable in both. The last
  pool is used only where it has enough units (3 of 5 sessions).

The measures are elapsed-time R² from the 30 s RRR subspace and from PCA.

**Readings** (fixed now; 5 sessions, so descriptive with an exact one-sided sign test):
- *Unit count explains the drop* if the stable subset lies within the central 90% of the matched all-unit draws in
  at least 4 of 5 sessions, and the median gap (stable minus the draws' median) is above -0.05.
- *Stability matters* if the stable subset lies below the draws' 5th percentile in at least 4 of 5 sessions. In that
  case the mode lives disproportionately in units whose rate or amplitude changes.
- *Mixed* otherwise.

The rate-stable and unstable pools say which kind of instability carries the mode if stability matters. Results go
to `results/a25/`.

## Specifications A25 addendum, A26, A27, A28 (written 2026-12-05 ~19:45, while A24 and A25 were running and before any of their outcomes had been examined; all exploratory)

These follow written instructions from the project author after the two outside reviews. A24 and A25 continue
exactly as specified above; nothing below changes them. A fast implementation of J0 (`pns.j0fast`), which fits the
activity model only for the candidates the choices select, was checked against stored A23 results on two pairs:
real J0 and the pseudo-session median are identical to six decimals.

Throughout, three quantities are kept apart:
- *raw predictive improvement*: J0 itself, the held-out gain over the no-latent model;
- *null-relative association*: J0 minus, or ranked against, a null distribution;
- *mechanistic identification*: which computation produces the signal.

A positive null-relative score with a negative raw gain means association, not better prediction.

### A25 addendum: separate rate-stability and amplitude-stability selections

**Question.** Is a drop in elapsed-time decoding tied to amplitude stability (closer to recording instability),
rate stability, or neither? Rate-stability selection may remove genuine slow neural dynamics by construction, since a
unit whose rate drifts slowly is excluded for drifting.

**Added** (new stage `extra` of `50_stability_A25.py`, output `results/a25/extra_{eid}.csv`; the original A25
stage is untouched). In each of the 5 sessions:
- the amplitude-stable-only subset (all units passing the amplitude rule, whatever their rate);
- the rate-stable-only subset;
- 40 random subsets of the strict subset's size drawn from amplitude-stable units only.

Each session's results are shown individually.

**Competing explanations and expected outcomes.**
- *Recording instability (amplitude) carries the mode.* The amplitude-stable subsets decode elapsed time worse than
  matched random subsets.
- *Rate selection removes slow dynamics.* Rate-stable subsets are worse but amplitude-stable subsets are not.
- *Unit count explains it.* All subsets lie within the matched random range.

**Interpretation rules.** As in A25, per session: below the matched draws' 5th percentile, or within their central
90%. Overall: 4 of 5 sessions needed for either reading.

**Cannot distinguish.** A unit whose spike amplitude drifts may still carry genuine slow signal, and an
amplitude-stable unit may still be affected by sorting changes in its neighbours. With 5 sessions from 5 mice the
result is descriptive. In two sessions the amplitude-stable pool is no larger than the strict subset, so its draws
are not random there (marked).

### A26: movement- and arousal-adjusted J0 (video-derived covariates)

**Question.** Does the mouse's choice-selected history latent still explain pre-stimulus activity, relative to the
nulls, once measured movement and arousal are removed?

**Competing explanations.**
- *E1, history representation:* activity carries the mouse's choice or bias history.
- *E2, movement/arousal confound:* activity reflects movement or arousal, which co-varies with the slow choice bias.
- *E3, mediation:* an internal bias drives both anticipatory movement and activity, or activity drives movement.

**Data** (`scripts/51_fetch_movement.py`; inventory in `data_pool/meta/movement_inventory.csv`): left-camera ROI
motion energy and frame times; pupil diameter (smoothed) from the left-camera features; lick times; wheel position
and timestamps. The right camera is used only if the left camera is missing.

**Covariates** (per trial, from stimulus onset):
- motion energy, mean over the pre-stimulus window (-0.6 to -0.1 s) and over the 2 s before it (-2.6 to -0.6 s);
- pupil diameter, mean over the pre-stimulus window;
- lick counts in both windows;
- signed wheel velocity, mean over both windows;
- A24's unsigned wheel speed in both windows, and the previous trial's log reaction time.

The previous trial's movement direction is *not* included: it is the previous choice, so adjusting for it would
remove the variable being tested.

**Fitting.** All nuisance fitting happens inside training folds. Covariates are standardised with training-fold
means and SDs, and their coefficients are fitted on training trials only, jointly with A23's cosine drift basis
(ridge 1 on non-intercept columns), from the features and the latents alike.

**Missing data.**
- Camera times and motion-energy lengths differing by at most 1%: truncate to the shorter. Larger differences: that
  session's camera covariates are unavailable.
- A window mean is missing if fewer than half its frames (motion energy, pupil) are finite.
- *Identical samples:* the adjusted and unadjusted J0 are computed on the same trials, the A23 trials at which all of
  that session's available covariates are finite.
- *Primary sample:* sessions with motion energy, pupil, licks and wheel all available.
- *Secondary sample:* every session, each with its available covariates.
- The number of sessions, pairs and trials dropped is reported.

**Statistics.** J0 (raw), against A23's 100 pseudo-sessions (A23 seed; rank and corrected) and against the A24 swap
donors (on the common trials). Sequence-level one-sided sign-flip over sequences, as A23. Adjusted and unadjusted
are reported side by side, plus the per-mouse change in corrected J0.

**Expected outcomes.**
- E1: adjusted J0 close to unadjusted.
- E2: adjusted J0 falls to its null.
- E3: adjusted J0 falls too.

**Interpretation rules.** "J0 survives the movement adjustment" (separately for each null) if the adjusted
sequence-level p is below 0.05. "Substantially reduced" if the median over mice of the adjusted corrected J0 is below
half the unadjusted.

**Cannot distinguish.**
- *E2 from E3:* adjustment removes a mediated signal as well as a confound.
- *If J0 survives:* unmeasured movements (body, face outside the motion-energy region, posture), nonlinear or lagged
  movement effects, and arousal not reflected in pupil remain possible. So does a shared slow state not captured by
  these covariates (A27).
- *What survival does show:* only that J0 is not explained by these measured covariates entered linearly.

### A27: simulation gate for an animal-specific shared slow state

**Question.** Would the A23 procedure (J0 against pseudo-sessions), or the A24 session-swap procedure, reject when
activity and choices share a slowly varying latent and activity represents no choice or stimulus history? Is there a
statistic that separates the two mechanisms?

**Competing explanations.**
- *S, shared slow state:* a slow latent u_t drives both choice bias and activity.
- *H, history representation:* activity represents a function of the mouse's past choices and stimuli.

**Simulation** (`scripts/53_gate_A27.py`; one included pair per session, the session's first region in pool order,
161 pairs from 74 mice).
- *Activity:* each pair's real pre-stimulus activity, rotated in trial order by at least 100 trials (salt "a27"),
  z-scored and clipped, plus planted signals along a random direction.
- *Choices:* simulated from the session's A22 behaviour model (real sides and contrasts), plus b u_t in the logit.
- *Slow state:* u_t is AR(1) across trials with time constant tau_u, standardised.
- *Conditions:*
  - null (b = 0, nothing planted);
  - S(tau_u, a, b) with tau_u of 30, 100 or 300 trials (about 1.75, 6 and 18 min at the median 3.5 s per trial,
    spanning the 4 to 20 min band that A23's detrend leaves in), activity amplitude a of 0.05, 0.1 or 0.2 (the pool's
    J0 matched a planted history latent of about 0.05), and choice weight b of 0.5 or 1.0 (logit units);
  - H_sel(a = 0.05, 0.1): the latent the choice model selects on all trials of the simulated choices (the A23
    "behlat" plant, now a genuine representation of the simulated mouse's own history);
  - H_short(a = 0.05, 0.1): a 2-trial choice memory;
  - SH: S(100, 0.1, 0.5) plus H_sel(0.05).
- *Recording-informed plausibility:* for every b, the ratio of the variance of the 64-trial signed-error memory in
  the simulated choices to that at b = 0. The same ratio for the real choices against b = 0 simulations was 1.17 in
  an outside review, and is recomputed here.

**Statistics** (each computed at every detrend period of A28: none, 20, 10, 5 and 2.5 min):
1. J0 rank against 100 pseudo-sessions, as A23. Pseudo choices come from a behaviour model refitted to the
   simulated choices.
2. J0 rank against 20 swap donors. Donors are independent simulations from the same behaviour model, each with its
   own independent slow state (same tau_u and b): another animal with the same task and its own state.
3. *Time asymmetry* Delta = J0(past) minus J0(future). J0(future) evaluates the same selected candidate formula
   built from the trials *after* t (the rule run backwards in time). A memory can only depend on the past. A
   stationary shared state is symmetric in time.

Gate test: 1,000 resamples of 74 mice; mean within mouse, then within sequence; one-sided exact sign-flip over
sequences, alpha 0.05.

**Expected outcomes.**
- Both J0 procedures reject under S whenever b and a are large enough. The swap null is not expected to protect
  against S, because the slow state is animal-specific.
- Delta is expected near 0 under S and positive under H_short.
- Under H_sel with slow selected latents, Delta may be small, because a slow memory and its future counterpart are
  correlated.

**Interpretation rules.**
- If a J0 procedure rejects in more than 0.10 of resamples under any S condition with a at most 0.1 and b whose
  variance ratio is within 1.0 to 1.5, that procedure cannot distinguish a shared slow state from a history
  representation at recording-like strengths. A23's and A24's J0 readings must then be described as association
  only.
- Delta is *eligible* for the real data if its false-positive rate is at most 0.10 under the null and every S
  condition at the A23 detrend (20 min). It is *powered* if its power under H_sel at a = 0.05 is at least 0.80.
- If eligible (powered or not), Delta is computed on all 456 real pairs at every detrend period (A28 run). The reading
  is "activity follows past choices more than future choices" if p is below 0.05 at the A23 detrend. If not detected,
  the reading is "not separable" when unpowered, and "no detectable history-specific component" when powered.

**Cannot distinguish.**
- *A slow history representation from a slow state:* a memory with a long time constant (the 64-trial latents
  activity selected) is nearly as correlated with future choices as with past ones. Delta is expected to have little
  power against slow memories, and A27 measures how little.
- *A nonstationary state:* a state that trends over the session, rather than fluctuating stationarily, is not
  symmetric. The drift sweep (A28) addresses trends.
- *Model simplifications:* the slow state is one AR(1) process with linear effects. Real states may affect lapses
  rather than bias.

### A28: drift-removal sensitivity profile with positive and negative controls

**Question.** How does J0 depend on how much slow drift is removed? Does stronger drift removal eliminate a
confound, or the target signal itself?

**Real data** (`scripts/54_drift_A28.py`, all 456 pairs).
- *Detrend:* inside training folds, as A23, with the cosine basis cut at minimum periods of 20 min (A23), 10, 5 and
  2.5 min, plus intercept only (none).
- *At each period:* raw J0; rank and corrected against the A23 pseudo-sessions; rank against the A24 swap donors;
  and Delta.
- *Reporting:* every period is reported, with no preferred specification. The A23 period stays the reference.

**Positive and negative controls.** From the A27 gate library at the same periods:
- the history plants H_short and H_sel, whose power should survive any detrend that removes only a confound;
- the slow-state plants S, whose rejection rate a confound-removing detrend should lower.

**Competing explanations and expected outcomes.**
- *Slow confound:* real J0 falls towards its null as the period shortens, at periods where H_short keeps its power.
- *History signal:* real J0 is stable across periods while S rejection falls.
- *Slow history signal (for example a 64-trial memory):* real J0 falls at short periods, and so does the power of
  slow positive controls.

**Interpretation rules.** Per period: J0 sequence-level p (each null) and its median corrected value, side by side
with the control rejection rates at that period.
- "J0 behaves like a slow confound" if real J0 loses significance at a period where H_short and H_sel at a = 0.05
  keep power of at least 0.80.
- "J0 robust to drift removal" if it stays significant at every period where S rejection is at most 0.10.
- Otherwise "cannot distinguish".

**Cannot distinguish.** If J0 disappears only at periods where the slow positive controls also lose power, a slow
history representation and a slow confound cannot be separated by drift removal. That case is expected for 2.5 min
(about 43 trials) against latents of 64 trials. A cosine basis cut also removes some variance just above its cutoff,
so periods are approximate.

### Order

Fetch movement data (running), then implement A26 to A28. Run A27's gate and the A25 addendum when A24 and A25
finish, then A28 and A26. Interim outputs of A24 and A25 are not examined until their runs are complete.

## A29 specification: does the variance budget predict when a history signal enters a lagged-RRR subspace as its rank grows? (written 2026-12-05, before any A29 computation; exploratory)

**Question.** The variance budget (RESULTS.md, "Variance budget for the registered P2 test") explained the P2 null
after the fact. Can it predict, quantitatively and in advance, how much of a task-history signal a rank-d lagged-RRR
subspace recovers, as d and the lag vary? If so, the original failure becomes a predictable property of the
objective, and the same calculation could set the rank needed for a target.

**Audit of what exists.** The 16 original MOs sessions are in `data/interim/`, with the frozen penalties in
`results/subspaces/{eid}_d{3,5,10}.json` (d = 10 in 12 sessions only, those with more than 40 units).
Per session, lag, rank and feature set, `results/stats/d{3,5,10}/session_scores.csv` holds the decoded prior score
(cross-validated R², pseudo-session corrected) and the previous-side AUC (a 1-trial stimulus memory), for
rrr_{0.5, 2, 8, 30 s}, PCA and random subspaces. Per-dimension raw scores exist without a null. Nothing exists for
other ranks, for A22's memory targets on these sessions, or for the budget beyond the outside review's d = 5,
30 s calculation.

**Prediction.** For a target signal y (the prior; secondarily, the 4-trial stimulus memory, which carries about 87%
of the prior's variance), lag L and rank d, per session:
- V_y, the pseudo-corrected population variance y explains (as in the budget script);
- rho_y(L), its autocorrelation at the lag;
- lambda_k(L), the eigenvalues of the population ridge-RRR operator C_L^T (C_0 + lambda I)^-1 C_L, with the session's
  frozen penalty.

The predicted margin is m(d, L) = log(rho_y(L)² V_y / lambda_d(L)). The heuristic predicts that the target enters the
rank-d subspace when m > 0, and that its decoded score rises with m.

**Stage 1** (existing results only; no new fits). Across sessions x lags x d in {3, 5, 10}, the Spearman correlation
between m(d, L) and the observed corrected prior score of rrr_L at rank d. Also the share of cells with m > 0 whose
corrected score exceeds that of the matched random subspace, against cells with m < 0.

**Stage 2** (only if stage 1 is informative; new fits). d from 1 to 20 at the 30 s lag on the 16 sessions, using the
registered pipeline with each session's frozen penalty, decoding the prior and the 4-trial stimulus memory. The
predicted crossing rank d* (the first d with m > 0) is compared with the rank at which the decoded score first exceeds
its pseudo-session 95th percentile.

**Competing explanations and expected outcomes.**
- *The budget heuristic holds:* positive rank correlation in stage 1; observed recovery rank tracks d*.
- *Directions mix:* the decoded score is high even where m < 0, because the target leaks into high-variance
  directions (correlation with drift). Then the heuristic under-predicts recovery, and recovery reflects chance
  alignment rather than selection.
- *Noise:* the corrected scores are too noisy across 16 sessions to say anything. Stage 1 would show this as an
  interval spanning zero.

**Interpretation rules.**
- "The budget predicts recovery" if the stage-1 Spearman correlation is positive with a 95% bootstrap interval (over
  sessions) excluding zero.
- "Not predictive" if the interval includes zero and its upper end is below 0.3.
- Otherwise "inconclusive".
- Stage 2 runs only on "predicts" or "inconclusive".

**Cannot distinguish.**
- With one task variable per session and 16 sessions, the margin and the score share session-level confounds
  (sessions with more units have larger V and better decoding). Stage 1 is reported with and without each session's
  mean removed.
- The heuristic ignores mixing between components, so a failure could mean mixing matters rather than that variance
  ranking is wrong.
- A positive result would not show that any neural objective, as opposed to this estimator, has this property.

**Rules.** Stage 1 runs once, after this entry is committed, when the CPU is free of the A24 to A28 runs.

## A25 result note, main run (2026-12-05; after `50_stability_A25.py --stage run` and `--stage analyse`; the addendum is reported separately)

5 sessions; 40 matched random subsets per pool (`results/a25/`, `summary.json`). Elapsed-time R² from the 30 s
subspace (PCA in brackets):

| Session | Strict stable / all units | Stable subset | All units | Matched random from all units: median (5th to 95th pct) | From rate-stable units: median | From not-both-stable units: median |
|---|---|---|---|---|---|---|
| 0f77ca5d (NR_0027) | 21 / 67 | 0.771 (0.731) | 0.961 (0.927) | 0.872 (0.769 to 0.907) | 0.889 | 0.878 |
| 8207abc6 (CSH_ZAD_024) | 20 / 51 | 0.528 (0.366) | 0.895 (0.834) | 0.718 (0.563 to 0.849) | 0.672 | 0.810 |
| aad23144 (KS023) | 29 / 52 | 0.395 (0.294) | 0.680 (0.592) | 0.537 (0.472 to 0.624) | 0.534 | n/a (pool too small) |
| dfbe628d (KS046) | 20 / 48 | 0.391 (0.417) | 0.745 (0.705) | 0.526 (0.410 to 0.618) | 0.522 | 0.615 |
| ee8b36de (DY_014) | 39 / 44 | 0.381 (0.357) | 0.388 (0.367) | 0.383 (0.376 to 0.392) | 0.385 | n/a (pool too small) |

**Readings by the pre-specified rules.**
- *Stability matters* (stable subset below the matched draws' 5th percentile in at least 4 of 5 sessions): not met.
  For the 30 s subspace the stable value is numerically below the 5th-percentile value in 3 sessions (8207abc6,
  aad23144, dfbe628d), and in a fourth (0f77ca5d) it is 0.771 against 0.769, with 2 of 40 draws lower. The summary
  script counts "fewer than 5% of draws below the stable value", which gives 1 of 5; the two counts differ only by
  ties at 2 of 40 draws. For PCA: 2 of 5 numerically, 2 by the script's count.
- *Unit count explains the drop* (central 90% in at least 4 of 5 sessions and a median gap above -0.05): not met.
  The median gap is -0.134 (30 s) and -0.088 (PCA).
- The reading is therefore **mixed**.

**Descriptive.**
- The stable subset lies below its matched random median in all 5 sessions (one-sided sign test p = 0.031 for both
  measures).
- In DY_014 the strict subset is 39 of 44 units, so the comparison is empty there.
- In the other 4 sessions, unit count accounts for roughly half of the original drop (all units to matched random:
  0.96 to 0.87, 0.90 to 0.72, 0.68 to 0.54, 0.75 to 0.53). Which units are kept accounts for the other half.
- Random subsets from rate-stable units decode as well as random subsets from all units (median differences -0.05 to
  +0.02). So the extra loss comes with the amplitude criterion, which the addendum tests directly.
- In the 3 sessions where it is possible, subsets of units that are not stable in both decode better than matched
  random subsets (0.878, 0.810, 0.615 against 0.872, 0.718, 0.526).

**Interpretation, with its limits.** The session-time mode is carried disproportionately by units that are unstable
in rate or amplitude, beyond what fewer units would explain. That is consistent with a recording-related contribution.
It does not establish one: amplitude-unstable units can carry genuine slow signals. This is 4 informative sessions
from 4 mice, and the pre-specified rule did not reach either clean reading.

## A29 stage-1 result note (2026-12-05; after `55_budget_A29.py`)

Two code fixes were made on the first run, before any output existed. Each rank's own frozen penalty is used, and
the 4 sessions with 40 or fewer units, which have no rank-10 fit, are skipped at d = 10. The 176 cells are 16
sessions x 4 lags x d in {3, 5, 10}, less those 4 sessions at d = 10 (`results/a29/stage1.csv`, `stage1.json`).
- The predicted margin is positive in 36 cells.
- The Spearman correlation between margin and observed corrected prior score is 0.12 (95% session-bootstrap interval
  -0.21 to 0.46); with each session's mean removed, 0.10 (-0.15 to 0.34).
- Subspaces with a positive margin beat the matched random subspace on the prior in 56% of cells, against 45% with a
  negative margin.

**Reading: inconclusive.** The interval includes zero, so the rule's "predicts" is not met, and its upper end is
above 0.3, so "not predictive" is not met either. With 16 sessions and prior scores this noisy, the existing results
cannot test the budget heuristic. Stage 2 is permitted by the rule but is deferred: the author's instructions put the
A24 to A28 runs first, and stage 2 needs new fits. A sharper version would use a target with more variance than the
prior (the 4-trial stimulus memory), as stage 2 specifies.

## A24 result note (2026-12-05; after `49_robust_A23.py --stage run` and `--stage analyse`)

**What ran.** All 456 pairs, 0 errors. The run was restarted once, with more workers (8 to 14), after A25 freed the
cores. Finished pairs were skipped and the analysis was unchanged. Without the covariates, J0 reproduces A23's J0 in
every pair (largest absolute difference 9e-15). Outputs: `results_a24/` (`summary.json`, `swap_pairs.csv`).

**1. Session-swap null (pre-specified reading: J0 does not survive).**
- *Donors:* median 26 per pair. Four sequences have only 2 or 3 sessions, so their pairs have 1 or 2 donors.
- *Rank score:* sequence mean -0.083 (95% interval -0.158 to -0.017), 3 of 12 sequences positive, one-sided
  sign-flip p = 0.98; 35 of 74 mice positive.
- *Swap-corrected J0* (real minus median donor, secondary): +0.005 nats per trial, 8 of 12 sequences, p = 0.043.
  That is about a fifth of A23's pseudo-corrected effect (+0.023).

**A flaw in the pre-specified swap statistic, found when reading the output.** The rank score 0.5 - (1 + donors at
or above) / (1 + donors) was taken from A22/A23, where 100 pseudo-sessions make its null mean, -0.5 / (donors + 1),
negligible. With 1 or 2 donors that bias is -0.25 or -0.17, so the pre-specified test is biased towards not
rejecting. The reading above stands as specified. A post hoc check (not pre-specified) uses a centred score,
(donors below - donors above) / (2 donors), with null mean 0:
- all 12 sequences: +0.009 (95% interval -0.048 to +0.061), 7 of 12 positive, p = 0.37;
- the 8 sequences with at least 9 donors: +0.034 (+0.008 to +0.066), 6 of 8 positive, p = 0.023. The pre-specified
  rank on the same sequences is -0.011, p = 0.75.
- In the median pair the mouse's own J0 exceeds 54% of its donors; it exceeds all of them in 4.6% of pairs.

**2. Movement and arousal control (wheel speed before the stimulus and in the 2 s before that, previous log
reaction time; pre-specified reading: J0 survives).**
- *Controlled J0 rank:* +0.088 (11 of 12 sequences, p = 0.0007; 49 of 74 mice), against +0.097 uncontrolled.
- *Pseudo-corrected median:* 0.018 against 0.023, 23% lower.
- *Raw J0:* positive in 34% of pairs (median -0.018), against 38% (-0.014) uncontrolled.

**3. Raw gains.**
- *J0:* positive in 38% of pairs (median -0.014).
- *Activity-selected latent against no latent:* positive in 27% (median -0.080). With the control, 24% (-0.094).

**Interpretation, by the rules fixed in the A24 entry.**
- *Swap null:* J0 fails it. So the A23 association cannot be attributed to the mouse's own choice history. Most of it
  is reproduced by other mice's choices on the same stimulus sequence. That shared part includes stimulus history
  (decodable in A22) and choice tendencies common to mice. A small mouse-specific part appears only in the post hoc,
  bias-corrected check restricted to sequences with many donors. It is suggestive, not established.
- *Wheel and reaction-time control:* J0 survives it, so wheel movement and reaction-time state do not account for
  it. Video-based movement and arousal are A26.
- *The wording of A23 must now say:* null-relative association with a choice-history latent, largely shared across
  mice on the same stimulus sequence, not specific to the mouse's own choices by the pre-specified test, and not
  explained by wheel movement.

## A25 addendum result note (2026-12-05; after `50_stability_A25.py --stage extra` and `--stage analyse`)

Elapsed-time R² from the 30 s subspace (PCA in brackets), per session:

| Session | Strict subset (n) | All amplitude-stable units (n) | All rate-stable units (n) | All units | 40 draws of strict size from amplitude-stable units: median (5th to 95th pct) | Draws of strict size from all units: median |
|---|---|---|---|---|---|---|
| 0f77ca5d | 0.771 (21) | 0.834 (35) | 0.952 (42) | 0.961 | 0.741 (0.683 to 0.772) | 0.872 |
| 8207abc6 | 0.528 (20) | 0.532 (21) | 0.878 (48) | 0.895 | 0.528 (0.463 to 0.536)* | 0.718 |
| aad23144 | 0.395 (29) | 0.395 (29) | 0.650 (50) | 0.680 | 0.395 (no random draws: pool = strict size) | 0.537 |
| dfbe628d | 0.391 (20) | 0.508 (25) | 0.704 (39) | 0.745 | 0.435 (0.348 to 0.524) | 0.526 |
| ee8b36de | 0.381 (39) | 0.381 (39) | 0.388 (44) | 0.388 | 0.381 (no random draws) | 0.383 |

\* The amplitude-stable pool has 21 units and the strict size is 20, so these draws are nearly the same subset.

PCA follows the same pattern. Amplitude-stable draws, 30 s / PCA: 0f77ca5d 0.741 / 0.702; 8207abc6 0.528 / 0.351;
dfbe628d 0.435 / 0.410.

**Readings by the pre-specified rules.**
- *Amplitude instability carries the mode* (amplitude-stable subsets below the matched all-unit draws' 5th percentile
  in at least 4 of 5 sessions): 3 of 5 (0f77ca5d, 8207abc6, aad23144). dfbe628d is within the range, and ee8b36de is
  uninformative. Not met, so the reading is **mixed**.
- *Rate selection removes slow dynamics* (rate-stable subsets worse, amplitude-stable not): **not supported**. All
  rate-stable units decode elapsed time nearly as well as all units (differences -0.04 to -0.01), and amplitude-stable
  units are the ones that lose it.

**Descriptive.** The strict "stable in both" subset is essentially the amplitude-stable subset: in 3 of 5 sessions
nearly every amplitude-stable unit is also rate-stable. Amplitude-stable units decode elapsed time worse than random
units even when there are more of them (0f77ca5d: 35 amplitude-stable units 0.834, against 21 random units 0.872;
dfbe628d: 25 units 0.508 against 20 random units 0.526; 8207abc6: 21 units 0.532 against 0.718).

**Interpretation, with its limits.** Across A25 and its addendum, the session-time mode lives disproportionately in
units whose spike amplitude drifts. That points towards a recording contribution (electrode drift or sorting changes
alter both a unit's amplitude and its apparent rate), and away from a mode carried evenly by stable neurons. It is
not decisive. A neuron's spike amplitude can change for physiological reasons, an amplitude-unstable unit can still
carry a genuine slow signal, and the evidence is 4 informative sessions. The formal readings are "mixed", because the
4-of-5 rule was not reached.

## A27 result note (2026-12-05; after `53_gate_A27.py --stage library` and `--stage gate`)

**What ran.** 161 pairs (one per session, 74 mice), 0 errors, 26 conditions x 5 detrend periods
(`results_a27_gate/gate.json`, `rates.csv`).

**Recording-informed plausibility.** The variance of the 64-trial signed-error memory, relative to choices simulated
from the session's own behaviour model, has these medians:
- real choices: 0.99;
- simulated slow states: 1.54 (tau_u 30, b 0.5), 3.27 (30, 1.0), 1.98 (100, 0.5), 5.01 (100, 1.0), 2.12 (300, 0.5) and
  5.82 (300, 1.0).

Real mice show no slow choice bias beyond what their fitted behaviour model produces. (That model includes choice
memories of up to 64 trials, which can absorb some slow drift.) Every simulated slow state adds more, so the
pre-specified plausibility window (ratios 1.0 to 1.5) contains no condition. The nearest is tau_u 30, b 0.5.

**Rejection rates at the A23 detrend (20 min)**, J0 vs pseudo-sessions / J0 vs swap donors / Delta:

| Condition | Rates |
|---|---|
| Null | 0.001 / 0.010 / 0.133 |
| H_sel, a = 0.05 / 0.10 | 0.893 / 0.726 / 0.721; 1.000 / 1.000 / 1.000 |
| H_short, a = 0.05 / 0.10 | 0.840 / 0.650 / 0.604; 1.000 / 1.000 / 0.997 |
| S, tau_u 30, b 0.5 (nearest to plausible), a = 0.05 / 0.1 / 0.2 | 0.002 / 0 / 0; 0.006 / 0 / 0; 0.108 / 0.005 / 0 |
| S, b 1.0, a = 0.2 (tau_u 30 / 100 / 300) | J0 vs pseudo 0.729 / 0.508 / 0.690; vs swap 0.547 / 0.454 / 0.285 |
| S, a at most 0.1, any tau_u and b | J0 vs pseudo at most 0.184 (tau_u 300, b 1.0); vs swap at most 0.041 |
| S, tau_u 100 or 300, b 0.5 | Delta 0.48 to 0.55 |
| SH | 0.997 / 0.677 / 0.998 |

**Readings by the pre-specified rules.**
- *J0 procedures under a shared slow state.* The rule applies to slow states with a at most 0.1 and a variance ratio
  of 1.0 to 1.5. No simulated condition falls inside that window. At the nearest condition (ratio 1.54), J0 vs pseudo
  rejects in at most 0.006 of resamples and J0 vs swap in 0. So neither procedure is shown to be fooled by a shared
  slow state at strengths consistent with the real choices. A shared slow state can produce J0 rejections, but only
  when its effect on choices gives the mice 3 to 6 times the slow choice bias real mice show, and its effect on
  activity is large (a = 0.2).
- *Delta is ineligible:* false positives 0.133 under the null and up to 0.548 under slow states at 20 min. It is not
  interpreted on the real data (A28 reports it descriptively only). Its power under H_sel at a = 0.05 is 0.721.

**Cannot distinguish (as specified, now measured).**
- The time-asymmetry idea fails here because Delta is miscalibrated. Selecting the candidate on past choices
  advantages the past-built latent even when activity has no history representation.
- A slow state that affects choices only weakly, at plausible b, cannot produce J0 here; one that affects them
  strongly would show in the choice statistics, and does not.
- *Not covered:* a nonstationary state (a trend, not AR(1)), or a state acting on lapses rather than bias.

## A28 result note (2026-12-05; after `54_drift_A28.py --stage run` and `--stage analyse`)

**What ran.** All 456 pairs, 0 errors (`results_a28/summary.json`, with the A27 control rates per period attached).
At the 20 min period every number reproduces A23 and A24 (J0 rank +0.097, p = 0.0007; swap rank -0.083). The centred
swap score, added after the A24 note (commit `fa24890`, before this run), is reported as post hoc.

| Detrend (minimum cosine period) | Raw J0 > 0 (pairs) | J0 vs pseudo: mean rank (sequences > 0), p | Swap rank, p | Centred swap (post hoc), p | Delta (descriptive), p | Control power, H_sel / H_short at a = 0.05 (vs pseudo) | Max S rejection with a at most 0.1 (vs pseudo) |
|---|---|---|---|---|---|---|---|
| none | 22% | +0.114 (9/12), 0.003 | -0.058, 0.99 | +0.055, 0.015 | +0.036, 0.033 | 0.038 / 0.019 | 0.975 (tau_u 300, b 1) |
| 20 min (A23) | 38% | +0.097 (11/12), 0.0007 | -0.083, 0.98 | +0.009, 0.37 | +0.020, 0.014 | 0.893 / 0.840 | 0.184 |
| 10 min | 45% | +0.104 (11/12), 0.011 | -0.069, 0.93 | +0.030, 0.29 | +0.054, 0.093 | 0.749 / 0.604 | 0.252 |
| 5 min | 37% | +0.045 (7/12), 0.14 | -0.076, 0.98 | +0.029, 0.28 | +0.033, 0.17 | 0.130 / 0.088 | 0.067 |
| 2.5 min | 33% | -0.006 (6/12), 0.58 | -0.129, 1.00 | -0.042, 0.96 | +0.077, 0.097 | 0.012 / 0.015 | 0.226 |

**Readings by the pre-specified rules.**
- "J0 behaves like a slow confound" requires J0 to lose significance at a period where both history controls keep
  power of at least 0.80. Only the 20 min period meets that, and J0 is significant there. Not met.
- "J0 robust to drift removal" requires J0 significant at every period where slow-state rejection is at most 0.10.
  At 5 min, S rejection is at most 0.067 and J0 is not significant. Not met.
- The reading is therefore **cannot distinguish**. J0 disappears at 5 and 2.5 min, but the planted history controls
  lose their power there as well (0.13 and 0.01).

**Descriptive.**
- *Short detrend periods damage everything.* With a 2.5 min period the cosine basis has about 40 columns, fitted
  on training chunks and extrapolated across contiguous held-out chunks. Even a fast 2-trial memory planted at a =
  0.05 is then no longer detected. The sweep below 10 min is therefore uninformative about the target.
- *Without drift removal,* J0 is significant, but the planted controls are nearly undetectable and strong slow states
  reject. That regime is drift-dominated.
- *The mouse-specific part* (the post hoc centred swap score) is significant only without drift removal. The part
  of J0 specific to the mouse's own choices appears only when slow drift is left in, which is what a slow state or
  drift, not choice history, would produce.

## A26 result note (2026-12-05; after `51_fetch_movement.py` and `52_movement_A26.py --stage build`, `run`, `analyse`)

**Data.** 161 sessions inventoried (`data_pool/meta/movement_inventory.csv`; about 1.7 GB newly downloaded, more than
the ~1 GB estimated because the wheel files are larger than expected). Coverage (`results_a26/coverage.csv`):
- left camera motion energy and pupil: 152 sessions, plus 3 from the right camera; 6 sessions with no camera;
- licks: 154 sessions;
- wheel: 161 sessions;
- all four modalities: 154 sessions;
- IBL's left-video QC: PASS 31, WARNING 85, FAIL 35, CRITICAL 10.

No camera's frame count differed from its timestamps by more than 1%. The median pair keeps 99.7% of its A23 trials.

**Missing data.**
- 49 pairs (15 sessions) were skipped, because fewer than 200 trials remained. Their pupil files exist but contain
  almost no finite values (median 0.08% of frames). Under the pre-specified identical-sample rule, every trial
  lacking pupil is dropped from both versions.
- *Limitation:* the rule counted "pupil available" as "the dataset exists", not "the dataset is usable". These
  sessions were not rerun without pupil, to avoid a post-result change.
- 434 pairs used all 10 covariates, 18 used 5 and 4 used 8.

**Results** (identical trials in each pair; sequence-level one-sided sign-flip).

| Sample | Version | Raw J0 > 0 (pairs) | Pseudo-corrected median | J0 vs pseudo: mean rank (sequences > 0), p | J0 vs swap: rank, p | Centred swap (post hoc), p |
|---|---|---|---|---|---|---|
| Primary (385 pairs, 139 sessions, 70 mice) | unadjusted | 37% | 0.021 | +0.093 (9/12), 0.008 | -0.10, 0.99 | n/a |
| | adjusted | 29% | 0.010 | +0.065 (10/12), 0.013 | -0.10, 0.998 | -0.013, 0.58 |
| Secondary (407 pairs, 146 sessions, 73 mice) | unadjusted | 37% | 0.023 | +0.093 (10/12), 0.004 | -0.11, 0.99 | -0.027, 0.74 |
| | adjusted | 30% | 0.011 | +0.070 (10/12), 0.010 | -0.10, 0.99 | -0.009, 0.56 |

**Readings by the pre-specified rules.**
- *J0 survives the movement adjustment against the pseudo-session null* (primary p = 0.013).
- *J0 does not survive it against the swap null.* It did not survive that null unadjusted either.
- *J0 is substantially reduced:* the adjusted corrected median, 0.010, is below half the unadjusted 0.021.

A post hoc split by video QC (not pre-specified) shows the adjustment lowers the mean rank in sessions with good video
as well: PASS 0.110 to 0.068, WARNING 0.080 to 0.043, FAIL 0.130 to 0.099. Poor video is not driving the result.

**Interpretation, by the rules fixed in A26.**
- Measured movement and arousal, entered linearly, account for about half of A23's null-relative association. The
  rest survives against pseudo-sessions.
- Whether the removed half was a confound (E2) or a mediated history signal (E3) cannot be told apart.
- The surviving half is still not specific to the mouse's own choices (swap null). Unmeasured movements, nonlinear
  effects and a slow state not captured by these covariates remain possible.

## Follow-ups A30 to A35 and A29 stage 2 (written 2026-12-06, before any of their outcomes; all exploratory)

These carry out the items left open on 5 December (CLAIMS.md, "What would change these readings"), at the author's
request to run them all overnight. Nothing below changes A21 to A29 or their readings. Every analysis runs once, on
the data named, after this entry is committed. As before, three levels of claim are kept apart: raw predictive
improvement, null-relative association and mechanistic identification. All of these are exploratory: the pool and
the original 16 sessions have already been analysed many times.

Data fetched for them (`scripts/56_fetch_followups.py`, public IBL server; started before this entry, no outcome
computed): the passive-period tables of the 16 original sessions (14 have one; 2 do not); the DeepLabCut pose table of
each pool session's A26 camera; and the original, pre-2024 pykilosort output of the 16 original sessions (revision
`2024-03-12`, which resolves to the un-revisioned files; the analyses so far used the `2024-05-06` re-sort).

### A29 stage 2: rank sweep at the 30 s lag

**Question.** As in A29: does the budget margin predict the rank at which a task-history signal enters the 30 s
lagged-RRR subspace?

**Design** (`scripts/57_budget_A29_stage2.py`). For each of the 16 sessions and each d from 1 to 20 (d < p), the
registered pipeline (`pns.pipeline.fit_session`) is run unchanged; it chooses its penalty by cross-validation at
each rank, as it did at d = 3, 5 and 10 (no frozen penalty exists for other ranks). From the 30 s subspace (lag
60 bins), two targets are decoded from the pre-stimulus window with the registered ridge decoder and folds: the
Bayes-optimal prior and the 4-trial exponential stimulus memory. The null is 100 pseudo-sessions (registered
generator; the same pseudo sides for both targets and every rank). The margin at each rank is computed as in A29
stage 1 for each target (V and rho from that target), with the penalty that rank's fit chose.

**Per session and target.**
- Predicted entry rank d*: the smallest d with margin > 0 (21 if none).
- Observed entry rank d_obs: the smallest d at which the real score exceeds the pseudo 95th percentile at d, d + 1
  and d + 2 (21 if none).

**Interpretation rules** (per target; prior and stimulus memory reported separately).
- "The budget predicts the entry rank" if the Spearman correlation between d* and d_obs across sessions is positive
  with a 95% session-bootstrap interval excluding zero, and |d* - d_obs| is at most 3 in at least half the sessions.
- "Not predictive" if the interval includes zero and its upper end is below 0.3.
- Otherwise "inconclusive".

The margin and the decoded score both rise with d by construction. So correlations across ranks *within* a session
are not evidence and are not used. With d* and d_obs censored at 21, ties are frequent, so the correlation is
reported with the number of censored sessions.

**Cannot distinguish.** As A29: session-level confounds, and mixing between components that the heuristic ignores.
Also, the penalty changes with rank, so a rank effect and a penalty effect are mixed.

### A30: a fuller movement model (pose, nonlinear and lagged terms)

**Question.** Does the half of A23's association that survived A26 also survive richer movement covariates?

**Covariates** (`pns.movement` and `pns.followups`, `scripts/58_pose_A30.py`). They are A26's ten covariates plus:
- *Pose:* DeepLabCut points with likelihood ≥ 0.9 (others missing):
  - speeds of the left paw, right paw and nose tip (pixels per second, frame to frame), each over the pre (-0.6 to
    -0.1 s) and inter-trial (-2.6 to -0.6 s) windows;
  - the fraction of frames with a visible tongue (either tongue point), in both windows;
  - mean positions (x, y) of both paws and the nose tip over the pre window.
- *Nonlinear:* the square of every standardised covariate.
- *Lagged:* the previous trial's pre-window values of motion energy, pupil, licks, wheel velocity, wheel speed and the
  three pose speeds.

The same window rule applies (at least half the frames finite). Fitting is as in A26: standardised with training-fold
statistics, fitted on training trials only, jointly with the 20 min cosine basis, removed from features and latents.

**Missing data, decided now.**
- A covariate is used in a session only if it is finite on at least 90% of the A23 trials. Otherwise it is dropped
  for that session and the drop recorded. This also repairs A26's sessions with unusable pupil files, which A26's
  rule did not.
- Then, as A26, the three versions are computed on identical trials (A23 trials with every used covariate finite):
  - unadjusted;
  - A26 covariates;
  - full set.
- Pairs with fewer than 200 such trials are skipped and counted.
- *Primary sample:* sessions in which motion energy, pupil, licks, signed wheel and the three pose speeds all pass
  the 90% rule. *Secondary:* every pair.

**Statistics.** As A26: raw J0, rank and corrected J0 against A23's pseudo-sessions (A23 seed), sequence-level
one-sided sign-flip, per-mouse medians.

**Interpretation rules.**
- "J0 survives the fuller movement model" if the full-set p is below 0.05 in the primary sample.
- "Further reduced" if the full-set corrected median over mice is below half the A26-covariate corrected median on
  the same trials.

**Cannot distinguish.** A confound from a mediated history signal (A26 E2 versus E3), now with more covariates, so
removal is more likely to strip genuine signal too. With up to about 70 nuisance columns against 400 to 900 trials,
in-fold overfitting of the nuisance model removes some test-trial signal in real and null alike. Survival again
shows only that these measured covariates do not explain J0.

### A31: a many-donor session-swap test with the centred score

**Question.** Is any part of A23's association specific to the mouse's own choices? A24's pre-specified swap test
failed, and its rank score was biased when donors were few. A post hoc centred check leaned positive in sequences
with many donors (p 0.023).

**Donors** (`scripts/59_swap_A31.py`). Every Brain-Wide Map session (aggregate trials table, tag
2024_Q2_IBL_et_al_BWM) of another mouse on the same pre-generated sequence: all 459 sessions fall in the pool's 12
sequences, giving 298 sessions outside the pool. Only their choices are used. A donor is skipped if its sides
differ from the target's on the common trials, or fewer than 200 analysed trials are in common. The number of donors
ranges from about 1 to 80 per pair, with no cap.

**Statistic** (decided now). Per pair, c = (donors below real - donors above real) / (2 x donors), where real and
donor J0 are computed on the common trials as in A24. Under the null that the mouse's own choices are exchangeable
with other mice's, c has mean zero whatever the number of donors. Averaged within mouse, then within sequence,
one-sided exact sign-flip over the 12 sequences.

**Versions.**
- *Primary:* J0 as A23 (20 min detrend).
- *Secondary:* no detrend (A28 found the mouse-specific part only there), and the A26-adjusted J0 (A26 primary
  sessions).

**Interpretation rules.**
- "A mouse-specific component is detected" if the primary p is below 0.05.
- Otherwise "not detected". Its power is unknown: it has no gate.
- A detection without detrend but not at 20 min would point to slow drift, as in A28.

**Cannot distinguish, and limits.** The targets, and the pool's donors, are the same as A24's. Only the 298 new
donors are new, so this is not independent of the post hoc check that motivated it. Mouse-specific does not mean
history-specific: a mouse's own slow state would also be mouse-specific (A27).

### A32: the session-time mode in spontaneous activity

**Question.** Does the session-time mode continue through the spontaneous period recorded after the task, when the
mouse sees no stimuli and gets no rewards?

**Data** (`scripts/60_spont_A32.py`): the 14 original sessions with a passive-period table. Spontaneous periods last
5 to 10 min and start about 1 to 2 min after the task. Spikes come from the A13 full-session files of the same
analysed units, checked against the registered counts in the task bins. The spontaneous period is binned at 0.5 s,
square-root transformed and z-scored with the task's statistics. The registered d = 5 fit gives the 30 s subspace
and its slow direction (first column, signed to increase with elapsed time over the task).

**Measures.**
1. *Slope:* the slope per minute of the slow-mode projection (30 s windows) within the spontaneous period, divided by
   the SD of the task's 30 s window values.
2. *Unit consistency:* the Spearman correlation, across units, between each unit's z-activity slope within the
   spontaneous period and its slope over the whole task.
3. *Decoder carry-over:* the registered elapsed-time ridge decoder, trained on all task bins from the 30 s
   subspace, is applied to the spontaneous bins. We record the correlation between decoded and actual time within
   the spontaneous period.

Each measure is also computed on task windows of the same length as the session's spontaneous period, slid in
1-window steps across the task. Each window's own slope is the reference for measure 2. These windows give a
within-task distribution.

**Competing explanations and expected outcomes.**
- *Recording drift* (electrode or sorting): the mode continues in the same direction, with positive slope, positive
  unit consistency and positive carry-over, at a rate like the task's.
- *A task-independent slow neural state* (fatigue, arousal, satiety): the same, except that the rate may change.
- *Task engagement or learning:* the mode stops or changes direction, with no consistent slope and unit consistency
  near zero.

**Interpretation rules.**
- "The mode continues outside the task" if both the slope and the unit consistency are positive in more sessions than
  chance (one-sided sign test over the 14 sessions, p < 0.05 each).
- "It does not continue" if neither sign test is below 0.05 and the median unit consistency is below the within-task
  distribution's median in at least 10 of 14 sessions.
- Otherwise "mixed".
- Carry-over is reported descriptively.

**Cannot distinguish.** Continuation cannot separate recording drift from a task-independent neural state; only
stopping is diagnostic, and it would argue against a recording cause. The spontaneous period is short, so the slope is
estimated from 10 to 20 windows. Activity levels differ between task and rest, so the level of the projection is not
compared across the boundary.

### A33: the session-time mode in the original spike sorting

**Question.** Are the session-time mode and its concentration in amplitude-unstable units (A25 addendum) properties of
the recording, or of the 2024 re-sort used so far?

**Why not a true re-sort.** Re-sorting with another algorithm needs the raw 30 kHz data (about 44 GB per probe, 16
probes) and a GPU. That is not feasible here, and the attempt is recorded as not done. Both IBL sortings already
apply Kilosort-2.5-style drift registration, and the multi-unit refit (A13) already reproduced the mode without any
sorting. So this is a check of robustness to sorting version, not a drift-correction test.

**Design** (`scripts/61_sort0_A33.py`). In each original session, the sort-0 good units are:
- label 1 in that sorting's own metrics (revision 2024-03-12);
- located in MOs (Beryl) by their channel;
- firing at or above the registered minimum rate over the task epoch.

They are binned exactly as the registered sessions, with the same edges, validity mask, windows, trials and the
registered `fit_session` at d = 5. Measures:
1. elapsed-time R² from the 30 s subspace and from PCA, in sort 0 and in the registered sort;
2. the correlation between the two sortings' slow-mode time courses (30 s windows);
3. per-unit amplitude trends (A13 rule) in sort 0;
4. the A25 addendum's test in sort 0, in sessions with at least 20 amplitude-stable units: the amplitude-stable
   subset against 40 random subsets of the same size from all sort-0 units.

**Interpretation rules.**
- "The mode reproduces in the original sorting" if the median over sessions of the correlation in measure 2 is at
  least 0.8.
- "The amplitude finding reproduces" if, in at least 4 of 5 informative sessions (or at least 80% if more are
  informative), the amplitude-stable subset is below the random draws' median, and the sign test over sessions has
  p < 0.05.
- Otherwise "does not reproduce", or "uninformative" if fewer than 4 sessions qualify.
- *Definition added before the A33 run:* a session is informative for measure 4 if it has at least 20
  amplitude-stable units and at least 5 that are not, so that the random draws can differ from the subset.

**Cannot distinguish.** Both sortings start from the same raw data with related algorithms. Agreement shows
robustness to sorting version, not that the mode is neural. The physiological-amplitude caveat of A25 stands.

### A34: slow-state gate, nonstationary and lapse-acting states

**Question.** A27 tested only a stationary AR(1) state acting on choice bias. Would A23's J0, or the swap null, reject
under a state that trends over the session, or under one that acts on lapses (disengagement) rather than bias?

**Design** (`scripts/62_gate_A34.py`, `pns.followups.gate_pair_ext`). As A27: the same 161 pairs, rotated real
activity, the session's behaviour model, the activity amplitude a (0.05, 0.1, 0.2) along a random direction. A
separate seed salt is used. The states are:
- *ramp_bias:* a linear ramp over the session (standardised) added to the logit with weight b (0.5, 1);
- *step_bias:* a smooth step (tanh, width 25 trials) at a uniform random trial in the middle half of the session,
  weight b;
- *lapse_ar:* an AR(1) state (tau 100 trials). On each trial, with probability lambda_max x Phi(u_t), the choice is a
  fair coin. lambda_max is 0.2 or 0.4;
- *lapse_ramp:* the same with the lapse probability rising linearly from 0 to lambda_max;
- a null.

Swap donors are 20 independent simulations from the same behaviour model, each with its own state of the same kind.
Ramps are identical in shape across donors, steps and AR draws are independent. Detrend periods: none, 20 min and
5 min.

**Plausibility.**
- For bias states, A27's ratio of signed-error-memory variance.
- For lapse states, the ratio of the variance of the 64-trial memory of the easy-trial error indicator (contrast at
  least 0.5; 0 elsewhere), simulated against b = 0.
- The real ratios are computed the same way.

**Interpretation rules** (as A27). A procedure "cannot distinguish" a state of that kind from history at
recording-like strength if it rejects in more than 0.10 of 1,000 resamples (74 mice, sequence-level sign-flip) at the
20 min detrend, under a condition with a at most 0.1 whose plausibility ratio is within 1.0 to max(1.5, the real
median ratio). The centred swap score is reported next to the rank score.

**Cannot distinguish.** A state acting on both bias and lapses at once, or acting on reaction time, is not simulated.
A ramp shared by every mouse is removed by the swap null by construction, and largely by the 20 min detrend.

### A35: pilot of the controlled simulation study (when does a temporal-prediction objective recover a weak latent?)

**Question.** Can the variance budget be turned into a predictive account? The rule compares the leading population
eigenvalue each component contributes to the method's objective. Does it predict which of two latents a rank-1
predictive subspace recovers in finite samples, with overlapping loadings? How do whitening (CCA) and a noisy
nuisance proxy move the boundary? This is a pilot of the direction CLAIMS.md recommends, run on simulated data only.

**Model** (`pns.followups.phase_cell`, `scripts/63_phase_A35.py`). Population activity has p = 60 units:

$$x_t = \sigma_z z_t a + \sigma_d d_t b + \epsilon_t.$$

Here $z_t$ is the relevant latent, an AR(1) process with time constant $\tau_z$; $d_t$ is the nuisance latent, an
AR(1) process with time constant $\tau_d$; both have unit variance. The loadings $a$ and $b$ are unit-norm, with
cosine c, and $\epsilon_t$ is independent unit-variance noise.

Grid:
- relevant-to-nuisance variance ratio from 0.001 to 10 (9 log-spaced steps; nuisance variance 2);
- relevant time constant of 5, 20 and 80 bins;
- nuisance time constant of 500 bins;
- horizon of 1, 4, 16 and 60 bins;
- c of 0 and 0.5;
- T of 5,000 and 20,000 bins;
- 10 seeds.

Methods, all rank 1, fitted on the first half and scored on the second:
- ridge-RRR as `pns.rrr` (fixed small penalty);
- lagged CCA (ridge-whitened both sides);
- PCA;
- ridge-RRR after regressing out a noisy proxy of d (proxy = d + noise of equal variance).

Recovery is the held-out R² of z from the 1-dimensional projection, divided by the largest R² any single
projection can reach in the population (a^T Sigma^-1 a times the relevant variance). *Clarification added before
any A35 run:* an unnormalised R² cannot exceed 0.5 when the relevant latent is weak, even if the recovered
direction is exactly right, so the 0.5 criterion below applies to the normalised value. For the proxy method the
prediction uses half the nuisance variance (the proxy explains half of it).
*Second clarification, after a 3-cell smoke test and before the A35 run:* at the smallest variance ratios the
normalised held-out value is dominated by chance correlation between two autocorrelated series divided by a tiny
ceiling (the smoke test gave 0.34 at ratio 0.01 with the nuisance winning). The primary recovery is therefore the
learned projection's population R² for z (its value on an infinite test set, from the known covariance), over the
same ceiling; the held-out value is kept as secondary.

**Prediction.** For orthogonal loadings in the population limit, the relevant latent wins when its eigenvalue exceeds
the nuisance's. For component $i$, with $\rho_i = e^{-1/\tau_i}$ and horizon $\Delta$, the RRR eigenvalue is

$$\lambda_i^{\mathrm{RRR}} = \frac{(\sigma_i^2\rho_i^{\Delta})^2}{\sigma_i^2+1},$$

the CCA eigenvalue is $\sigma_i^2\rho_i^{\Delta}/(\sigma_i^2+1)$, and the PCA eigenvalue is $\sigma_i^2$.

**Interpretation rules.**
- "The rule predicts finite-sample recovery" for a method if recovery R² > 0.5 agrees with the predicted winner in
  at least 90% of cells at c = 0 and T = 20,000.
- Agreement at c = 0.5 and T = 5,000 is reported as the degradation.
- "The proxy moves the boundary" if the fraction of cells recovered rises by at least 0.1 with the proxy.

**Cannot distinguish.** It is a two-component linear model. Real nuisance is multi-dimensional and nonstationary, so
the pilot says nothing about the recordings directly.

### Order

The downloads (running) come first. Then A34 and A35 (simulation), A31 and A29 stage 2 (CPU), then A30 (needs DLC),
A32 and A33 (needs sort 0). Analyses are not examined until each run completes. Results notes follow in this file.

## A32 result note (2026-12-06; after `60_spont_A32.py`)

The run was clean: the A13 spikes reproduced the registered counts exactly in every session. There are 14 sessions
from 12 mice. The spontaneous period started a median of 1.2 min after the last task bin (range 0.7 to 13.3) and
lasted 10 min (5 min in 2 sessions). Values are in `results/a32/` (`sessions.csv`, `task_windows.csv`,
`summary.json`).

| Measure | Spontaneous period: median (sessions > 0 of 14), sign-test p | Task stretches of the same length: median of session medians |
|---|---|---|
| Slow-mode slope (SD of the task's window values per minute) | -0.003 (3), 0.99 | +0.030 (87% of stretches positive); whole task +0.045 |
| Unit consistency (Spearman across units) | -0.05 (5), 0.91 | +0.20 |
| Decoder carry-over (corr. of decoded and actual time) | -0.04 (5), 0.91 | +0.33 |

- The spontaneous slope falls below the median task stretch in 13 of 14 sessions. Its median percentile within the
  session's own task stretches is 0.07.
- The level of the slow mode in the spontaneous period is close to its level over the last stretch of the task:
  median difference +0.03 SD, interquartile range -0.06 to +0.07. Three sessions are lower, by 0.34 to 0.43 SD.

**Reading by the pre-specified rule: "it does not continue".** Neither sign test is below 0.05, and unit consistency
is below the within-task median in 14 of 14 sessions.

**Interpretation, with limits the specification did not anticipate.**
- The mode does not run on during rest. It holds roughly the level the task left it at and stops drifting. That is
  hard to square with a recording process that proceeds independently of behaviour, such as slow tissue relaxation
  around the probe or steady amplitude decay, which should continue at its task rate.
- *It does not rule out every recording cause.* Probe micro-motion or electrode changes driven by the task's own
  movements (wheel turning, licking) would also stop when the task stops. The specification said only that stopping
  would argue against a recording cause. The accurate statement is narrower: it argues against a recording cause
  unrelated to the animal's behaviour.
- *The within-task references are in-sample:*
  - the slow direction was fitted on the task;
  - the unit-consistency reference correlates a stretch with a whole-task slope that includes it;
  - the decoder was trained on all task bins.
  
  So the task references are inflated, and the comparison with them is not a test. The sign tests and the slope
  values themselves do not depend on them: the task slope of about +0.03 to +0.05 SD per minute would give 0.3 to 0.5
  SD over a 10 min period, and the spontaneous periods show none.
- *Other caveats:* the spontaneous periods are short (10 to 20 windows), and the animal's state at rest differs from
  its state in the task.
- Together with A25, this moves the session-time mode towards something tied to doing the task: task-driven neural
  change (fatigue, satiety, engagement), or recording change driven by task movements. A25 leaned towards a recording
  contribution; A32 says that, if it is one, it depends on the task.

## A35 result note (2026-12-06; after `63_phase_A35.py`)

There are 432 grid cells, each with 10 seeds, and four methods (`results/a35/cells.csv`, `summary.json`). Agreement is
between the population eigenvalue rule and normalised population recovery above 0.5, cell means over seeds.

| Method | c = 0, T = 20,000 | c = 0, T = 5,000 | c = 0.5, T = 20,000 | c = 0.5, T = 5,000 | Cells recovered (c = 0, T = 20,000) |
|---|---|---|---|---|---|
| RRR | 0.97 | 0.94 | 0.95 | 0.94 | 0.18 |
| CCA | 0.99 | 0.97 | 0.97 | 0.96 | 0.12 |
| PCA | 0.91 | 0.89 | 0.89 | 0.89 | 0.31 |
| RRR after noisy proxy | 0.92 | 0.92 | 0.92 | 0.92 | 0.31 |

**Readings by the pre-specified rules.**
- *"The rule predicts finite-sample recovery"* for all four methods (at least 0.90 at c = 0, T = 20,000).
- *"The proxy moves the boundary"* in 3 of 4 settings: recovered fraction +0.13, +0.13 and +0.11. At c = 0.5 with
  T = 5,000 the gain is +0.09.

**Descriptive, added after the run.** Most cells lie far from the boundary, which flatters the agreement. Among
cells whose predicted log margin is within ±1, agreement is:
- RRR: 0.67 at T = 20,000 and 0.33 at T = 5,000 (9 cells);
- CCA: 0.97 and 0.91 (33 cells);
- PCA: 0.17 and 0 (12 cells, most of them exact ties at variance ratio 1);
- proxy: 0.57 (14 cells; the half-variance approximation is conservative, since the proxy recovers z at ratios where
  the approximation says it should not).

The held-out (secondary) agreement is lower (RRR 0.86 at c = 0, T = 20,000), as the smoke test anticipated.

**Interpretation.**
- In this two-latent model the variance-ranking account is quantitatively right away from the boundary, and coarse
  near it for RRR in finite samples.
- With the nuisance more persistent than the relevant latent (every cell here), the relevant latent is never
  recovered by RRR or CCA below a variance ratio of 1. It is lost at longer horizons even at ratio 3.2: for example,
  RRR loses it at horizon 60 unless the relevant time constant is 80 bins.
- Whitening (CCA) recovers fewer cells than RRR, because it removes the variance advantage but not the persistence
  advantage. This is the outside review's point, confirmed numerically.
- A noisy measurement of the nuisance helps more than whitening does.
- At the recordings' scale (the prior is about 0.2% of activity variance), none of these objectives would recover it.
- This is a pilot. It shows that the direction is tractable and that the simple rule is a usable first-order guide.
  It is not yet a result about neural data.

**Pointer added 2026-12-06 ~04:30 to the A32 result note:** follow-up analyses (A44, `METHODS_STUDY.md`, "A44 result
note") find that the slow mode decelerates within the last part of the task, with its breakpoint a median of 6.75 min
before task end. It advances with time rather than with trials, and does not follow movement. The A32 interpretation
that the mode stops because the task stops is therefore not supported. A decelerating time-driven process, recording
or neural, fits the data. A32's description and its pre-specified reading are unchanged.

## A34 result note (2026-12-06; after `62_gate_A34.py --stage library` and `--stage gate`)

All 161 pairs from 74 mice ran without errors (`results_a34_gate/`). The null condition rejected in 0 of 1,000
resamples for every procedure at 20 min. (In `rates.csv` the condition label "null" is read as missing by pandas'
defaults; read it with `keep_default_na=False`.)

**Plausibility.**
- Real mice: the signed-error-memory ratio is 1.03 (A27 gave 0.99), and the easy-error-memory ratio is 0.62.
- Every simulated state was far outside the pre-specified window of 1.0 to 1.5:
  - bias ramps and steps: signed ratio 2.4 to 7.8;
  - lapse states: easy ratio 2.7 to 6.5.
- Real mice show *less* slow variation in easy-trial errors than their own stationary behaviour model, so lapse
  states of the simulated strength are implausible for these mice.

**Reading by the pre-specified rule:** no procedure meets the "cannot distinguish" criterion. *That verdict is
empty*: no condition was plausible, so the rule never had a qualifying case.

**What the numbers show** (maximum rejection over activity amplitudes; J0 vs pseudo / swap rank / swap centred):

| State | 20 min detrend (A23) | No detrend | 5 min detrend |
|---|---|---|---|
| ramp_bias, b 0.5 / 1 | 0 / 0 for all | 0.20, 0.04, 0.19 / 0.74, 0.00, 0.00 | 0 / ≤ 0.01 |
| step_bias, b 0.5 / 1 | 0 / ≤ 0.001 | 0.15, 0.07, 0.21 / 1.00, 0.21, 0.32 | 0.06, 0.03, 0.20 / ≤ 0.03 |
| lapse_ar, lambda 0.2 / 0.4 | ≤ 0.002 | ≤ 0.02, 0.12 / ≤ 0.03, 0.16 | 0 |
| lapse_ramp, lambda 0.2 / 0.4 | ≤ 0.03 | 0 / ≤ 0.07 | 0.04, 0.19, 0.58 / ≤ 0.02 |

**Interpretation.**
- At A23's 20 min detrend, none of these states produces a J0 rejection, even at strengths several times anything
  in the real choices. Ramps are removed by the detrend; lapses are unsigned and do not align with signed history
  latents.
- Without detrend, trending bias states fool J0 against pseudo-sessions strongly, and partly fool the swap null. This
  matches A28, where the mouse-specific centred swap score was significant only without detrend.
- *One anomaly, unexplained:* at 5 min, lapse_ramp with lambda 0.2 rejects on the centred swap score in 0.58 of
  resamples, but with lambda 0.4 in 0.02. Each condition rests on one simulated library per pair, so rejection rates
  across conditions are not independent replicates. Non-monotone values like this can come from a single realisation.
  It is recorded, not interpreted.
- *Limitation:* A34 has no history plants, so its power is A27's (0.84 to 0.89 at 20 min).

## A31 result note (2026-12-06 ~07:10; after `59_swap_A31.py --stage run` and `--stage analyse`)

**What ran.** All 456 pairs, 0 errors (`results_a31/`: `summary.json`, `donors_per_sequence.json`, one JSON per
pair in `sessions/`).
- *Donors per pair:* median 79, range 2 to 91. 0 donors were skipped for mismatched sides; 271 donor-pair
  combinations were skipped for having fewer than 200 common trials.
- *By sequence:* 8 sequences have a median of 21 to 91 donors per pair. The other 4 have 2 to 6 sessions in the
  whole Brain-Wide Map, so their pairs have 2 to 6 donors.
- *Versions:* the A26-adjusted version covers 385 pairs from 70 mice (A26 primary sessions).

| Version | Centred score, mean over 12 sequences (sequences > 0) | Sign-flip p | Mice > 0 of n (Wilcoxon p) | Rank score p |
|---|---|---|---|---|
| 20 min detrend (A23; primary) | -0.001 (8) | 0.51 | 45 of 74 (0.053) | 0.83 |
| No detrend | +0.030 (7) | 0.099 | 34 of 74 (0.82) | 0.97 |
| A26 covariates | -0.015 (8) | 0.62 | 38 of 70 (0.52) | 0.95 |

**Reading by the pre-specified rule: "not detected".** The primary p is 0.51.

**Descriptive and post hoc (not pre-specified).**
- The pre-specified test weights the 12 sequences equally. So the 4 sequences with 2 to 6 donors carry a third of
  the weight. A31 cannot fix those 4: the Brain-Wide Map holds no further mice on them. At 20 min, 3 of the 4 are
  negative (-0.13, -0.11, -0.35; one +0.17).
- Restricted to the 8 sequences with many donors:

  | Version | Mean centred score | Sequences > 0 | Exact one-sided sign-flip p |
  |---|---|---|---|
  | 20 min detrend | +0.053 | 7 of 8 | 0.008 |
  | A26 covariates | +0.017 | 7 of 8 | 0.016 |
  | No detrend | -0.004 | 3 of 8 | 0.59 |

- This restriction is the one used in the A24 post hoc check (+0.034, p 0.023, pool donors only), and the targets
  are the same 74 mice. So this is that observation repeated with 3 to 4 times more donors per pair, not an
  independent replication.
- The size is small. A centred score of +0.05 means the mouse's own choices fit its activity better than about 55%
  of other mice's choices on the same stimuli.
- *The direction contradicts A28's descriptive reading.* A28, with pool donors only, found the centred score
  significant only without detrend (+0.055, p 0.015). With many donors, the no-detrend score is not significant in
  either the 12 or the 8 sequences, and the 8-sequence pattern appears with detrend instead.
  - Without detrend, the 4 few-donor sequences are positive (+0.06, +0.11, +0.03, +0.19) and the 8 many-donor
    sequences mixed. A28's no-detrend result may therefore have rested partly on the few-donor sequences, though
    this was not tested directly.

**Does A31 resolve the donor-count problem of A24?**
- *For the statistic, yes.* The centred score has mean zero under exchangeability whatever the number of donors.
  Across pairs it is unrelated to donor count (correlation 0.03).
- *For the design, only partly.* 8 of 12 sequences now have many donors. The other 4 cannot be given more, and the
  pre-specified equal-weight test leaves them a third of the weight.

**Interpretation.**
- The pre-specified test detects no mouse-specific component.
- A small one, about 5 percentage points above exchangeability, is consistent with the many-donor sequences after
  detrend. It survives A26's movement covariates at a third of the size. It is not established, because the
  restriction is post hoc and was chosen in A24.
- If it were real it would still not be history-specific: a mouse's own slow state would also be mouse-specific
  (A27). At the 20 min detrend, A34's simulated states produced centred-swap rejections in at most 3% of resamples,
  but none of them was at a plausible strength, so that is not a bound on real slow states.
- Claim 8c in `CLAIMS.md` stays "not supported by the pre-specified test", now with many donors. The post hoc lean
  is recorded, now with the detrended direction.

## A29 stage 2, post hoc secondary: decodability-corrected margin (written 2026-12-06 ~07:20, while stage 2 was running and before any of its outputs were read)

**Why.** A separate overnight review (`research/predictive_relevance/`, `MATHEMATICAL_FRAMEWORK.md` §4.3, and
`code/a29_corrected_margin.py`, commit `a350869`) points out a missing term. An isolated rank-one signal $y_t a$
contributes

$$\rho^2\,\|a\|^2\,(a^\top C_\lambda^{-1} a)$$

to the spectrum of the ridge-whitened lagged objective, not $\rho^2\|a\|^2$. The A29 margin therefore omits the
factor $R^2_\lambda = a^\top C_\lambda^{-1} a$, which is at most 1. It is optimistic by $\log(1/R^2_\lambda)$. I
checked the algebra and agree.

**Status.** The registered stage-2 analysis and its readings are unchanged and are reported first. This is a post hoc
secondary, added because of a critique of the predictor, not because of any stage-2 outcome.

**Definition.** For each session, target (prior, 4-trial stimulus memory) and rank d:

- *The decodability term.* $R^2_\lambda$ is computed as in the review's script:

  $$R^2_\lambda = r^\top (C_z + \lambda_d I)^{-1} r,$$

  where:
  - $r$ is the cross-covariance between z-scored activity on the trial-assigned valid bins and the standardised
    target;
  - $C_z$ is the covariance of that activity;
  - $\lambda_d = \alpha_d \,\mathrm{tr}(C_z)/p$, with $\alpha_d$ the penalty stage 2's fit chose at rank d.
- *Pseudo-correction.* $R^2_\lambda$ is corrected by subtracting its mean over the same 40 pseudo targets that stage
  2 used for V (the same seed), and floored at $10^{-6}$.
- *The corrected margin.* $m^* = m + \log R^2_\lambda$, with m stage 2's registered margin.
- *Readings.* $d^*$ is recomputed from $m^*$ and compared with the unchanged $d_{\mathrm{obs}}$ under stage 2's
  rules.

**Script.** `scripts/73_a29s2_corrected.py` writes `results/a29/stage2_corrected.csv` and
`stage2_corrected.json`. It reads stage 2's per-rank files and does no refitting.

## A29 stage 2 result note (2026-12-06 ~07:30; after `57_budget_A29_stage2.py --stage run` and `--stage analyse`, then the post hoc `73_a29s2_corrected.py`)

**What ran.** All 16 sessions × ranks 1 to 20: 320 fits, 0 errors. Outputs:
- registered: `results/a29/stage2/` (one JSON per session and rank), `stage2.csv`, `stage2.json`;
- post hoc secondary: `stage2_corrected.csv`, `stage2_corrected.json`.

The run used single-threaded BLAS and lowered scheduling priority, to leave room for A33.

**Readings by the pre-specified rules: "inconclusive" for both targets.**

| Target | Spearman (d*, d_obs) | 95% bootstrap interval | Within 3 ranks | d* censored | d_obs censored |
|---|---|---|---|---|---|
| Prior | 0.21 | -0.08 to 0.56 | 0.50 | 6 | 14 |
| 4-trial stimulus memory | 0.33 | -0.13 to 0.76 | 0.56 | 6 | 11 |

(d* is the predicted entry rank; d_obs is the observed entry rank; "censored" means no entry by rank 20.)

**Descriptive: what the margin gets right and wrong.** "Entry" means the real score exceeds the pseudo 95th
percentile at three consecutive ranks.

- The prior enters in only 2 of 16 sessions by rank 20; the stimulus memory in 5 of 16.
- The registered margin predicts entry in 10 of 16 sessions for each target. Every observed entry is among them (no
  misses).
- Where entry happens, the registered margin's rank is close. The errors (d* - d_obs) are -1 and +1 for the prior,
  and -2, +1, +2, +4 and +5 for the stimulus memory.
- But it predicts entry in 8 prior sessions (5 stimulus-memory sessions) where none happens.
- The registered margin is therefore optimistic about *whether* a signal enters and roughly right about *where* when
  it does.
- The "within 3 ranks" criterion counts sessions where both d* and d_obs are censored at 21: for the prior, 6 of its 8
  within-3 agreements are such sessions. The rule did not anticipate how strongly double censoring would drive it.

**Post hoc secondary: decodability-corrected margin** (specified before these outputs were read; see the entry
above).

- The median pseudo-corrected $R^2_\lambda$ is 0.065 (prior) and 0.081 (stimulus memory). The registered margin
  overstates by a median 2.7 and 2.5 nats.
- Positive-margin cells fall from 131 to 51 (prior) and from 148 to 60 (stimulus memory).
- *Prior:* Spearman 0.35 (0.05 to 0.77), within 3 in 0.63. *Formally this meets "the budget predicts the entry
  rank".* That reading is not supported on inspection:
  - all 10 within-3 agreements are sessions where both d* and d_obs are censored;
  - in the 2 sessions where the prior enters, the corrected d* is 7 and 10 ranks too late.
  - The corrected margin predicts entry in 6 sessions (false positives fall from 8 to 4) but misplaces both real
    entries.
- *Stimulus memory:* "inconclusive" (Spearman 0.37, -0.17 to 0.80). Where it enters, the corrected d* is 3 to 15
  ranks too late, and one entry (at rank 6) is missed.

**Interpretation.**
- *Neither form of the margin is a good predictor.* The registered margin locates entry well where entry happens but
  predicts many entries that do not happen. The corrected margin removes some false entries but places the real ones
  far too late.
- One explanation fits both failures. The correction's decodability term is the single-bin $R^2$ from instantaneous
  activity. The decoder, however, uses the pre-stimulus window and the fitted subspace. The true weight of a signal in
  the objective is also altered by its overlap with other components, which the isolated-signal formula ignores (the
  A36 and A39 mixing results). This is a hypothesis, not tested.
- The registered reading "inconclusive" stands.
- *What can be said:* in these recordings, with ranks up to 20, the prior enters the 30 s subspace in at most 2 of
  16 sessions. That agrees with A41's planting result: a prior-sized latent is recovered at the null rate.
- The observed-entry criterion has its own false-positive rate under the null, which was not computed. So 2 of 16
  sessions may be at or near chance.
- Claim 4 in `CLAIMS.md` remains a heuristic, not a quantitative predictor of the entry rank.

## A33 result note (2026-12-06 ~07:55; after `56_fetch_followups.py --part sort0` and `61_sort0_A33.py`)

**What ran.** The original pykilosort output (revision 2024-03-12) was fetched for every MOs probe of the 16
sessions. Every probe passed the check of one metrics row per cluster
(`data/meta/sort0_inventory.csv`). One session (DY_014, ee8b36de) has 0 sort-0 good units in MOs above the rate
floor, so 15 sessions are analysed. Sort 0 has fewer good units: a median of 37 against 49 per session, range 21 to
123. Outputs: `results/a33/` (`sessions.csv`, `draws.csv`, `summary.json`).

The run took 2.6 h (05:07 to 07:45), slowed by machine overload. Nothing was changed in it.

**1. The mode (pre-specified reading: "the mode reproduces in the original sorting").**
- The correlation between the two sortings' slow-mode time courses (30 s windows) has a median of 0.976 (range 0.82
  to 0.995). It is at least 0.9 in 14 of 15 sessions; the exception is KS046 (0.82, with 27 against 48 units).
- Elapsed-time R² from the 30 s subspace: median 0.85 in sort 0 against 0.91 in the registered sort. Sort 0 is lower
  in 11 of 15 sessions, by a median of 0.02, consistent with fewer units. PCA: 0.80 against 0.86.

**2. The amplitude finding (pre-specified reading: "does not reproduce").**
- Sort-0 units with an amplitude trend (A13 rule): median fraction 0.61.
- 5 sessions are informative (at least 20 amplitude-stable and at least 5 unstable units).
- The amplitude-stable subset is below the median of 40 random same-size subsets in 3 of 5, and below their 5th
  percentile in 2 of 5. Sign test p = 0.5.

| Session | In A25 addendum? | Stable-subset R² | Random draws: median (5th pct) | Below median |
|---|---|---|---|---|
| fb70ebf7 (CSHL058) | no | 0.517 | 0.634 (0.527) | yes, below 5th |
| aad23144 (KS023) | yes (below 5th there) | 0.357 | 0.539 (0.454) | yes, below 5th |
| 0f77ca5d (NR_0027) | yes (below 5th there) | 0.780 | 0.826 (0.660) | yes |
| 4d8c7767 (SWC_038, 123 units) | no | 0.916 | 0.898 (0.866) | no |
| ff4187b5 (ZM_2241) | no | 0.877 | 0.780 (0.682) | no (above) |

**Interpretation.**
- *The session-time mode does not depend on the sorting version.* Both IBL sortings give the same slow time course.
  That is what A13's multi-unit refit, which used no sorting at all, already implied.
- As the specification said, agreement shows robustness to sorting version, not that the mode is neural.
- *The concentration of the mode in amplitude-unstable units is not robust.*
  - It recurs in the two sessions informative in both A25 and A33.
  - It reverses in two sessions newly informative in sort 0, one of them the largest session (123 units).
  - Its standing was "mixed" in A25 and is "does not reproduce" here.
- *The A25 argument for a recording contribution is therefore weaker than A25 alone suggested.* Together with A32
  and A44 (time-driven, decelerating, stopping before the task ends), the origin of the mode remains open.
- The sessions that are informative differ between sortings, because the amplitude-trend classification depends on
  each sorting's units. The two tests are not on the same units.

## A30: numerical failure of the full version, and a post hoc no-squares version (written 2026-12-06 ~08:00, after the A30 run and analysis, before the no-squares version was run)

**What was found on reading the output.** The pre-specified full version (A26 covariates, pose, lagged terms and the
squares of every standardised covariate; about 56 to 64 columns) gives absurd J0 values in many pairs:
- |J0| > 1 nat per trial in 127 of 456 pairs, and > 5 nats in 53;
- the 1st percentile is -9,861 nats per trial, and some values are large and positive (+62.6).

The unadjusted and A26 versions on the same trials have 4 and 2 pairs above 1 nat, and none above 5.

**Cause (diagnostic, scratch only).** The 6 worst pairs were recomputed with the same covariates without the
squares. J0 went from -9,798 to -26,082 to between -0.22 and -1.20. A26's 10 covariates with squares added also blow
up in some of them (to -17). The squared standardised covariates are heavy-tailed. They are fitted by in-fold
ordinary least squares and applied to contiguous held-out folds, where they extrapolate. The nuisance-removed
held-out features and latents become extreme.

**Consequence.** The pre-specified full-version readings in `results_a30/summary.json` are invalid. They are not
evidence that movement explains J0, and they are not used. The file is kept unchanged as the record.

**Post hoc version, decided now.** The decision follows from seeing the squares fail. Only the 6 diagnostic pairs
have been seen without squares.
- "full_nosq" uses all the same covariates, including pose and lags, without the squares. It is computed on the same
  trials as before, together with the unadjusted and A26 versions as a reproduction check.
- The same statistics and interpretation rules as A30 are applied with full_nosq in place of full.
- Outputs go to `results_a30/nosq/`. Script: `scripts/74_a30_nosq.py`.
- This is post hoc and is reported as such. The nonlinear part of the pre-specified question (squares) is not
  answered. Answering it would need a regularised or winsorised nuisance model, specified in advance.

## A30 result note (2026-12-06 ~08:20; after `58_pose_A30.py --stage build`, `run`, `analyse`, then the post hoc `74_a30_nosq.py`)

**What ran.**
- Pose (DeepLabCut) tables were available for 155 of 161 pool sessions.
- All 456 pairs ran without errors. The median fraction of A23 trials kept is 0.99.
- Covariates dropped by the 90% rule, by number of pairs: left-paw columns 66 to 72 (that paw is mostly occluded from
  this camera), pupil 67, right-paw columns 16 to 17.
- *Primary sample* (all primary covariates usable): 275 pairs, 105 sessions, 58 mice.
- *Secondary sample:* all 456 pairs, 74 mice.
- The full version has a median of 64 covariate columns.
- Outputs:
  - `results_a30/summary.json` (pre-specified, with the invalid full version, kept as the record);
  - `results_a30/sessions/`;
  - `results_a30/nosq/` (post hoc).

**The pre-specified full version is invalid** (see the entry above). Its readings ("does not survive", "further
reduced", primary rank +0.037 with p 0.23) are computed on numerically broken values, and are not interpreted.

**Results.** Unadjusted and A26 rows are identical in both runs. The full version below is the post hoc no-squares
version.

| Sample | Version | Rank vs pseudo, mean over 12 sequences (sequences > 0) | Sign-flip p | Corrected median over mice | Raw J0 > 0 (pairs) |
|---|---|---|---|---|---|
| Primary (275 pairs, 58 mice) | unadjusted | +0.079 (9) | 0.023 | +0.022 | 32% |
| | A26 covariates | +0.038 (9) | 0.080 | +0.001 | 26% |
| | full, no squares | +0.043 (8) | 0.074 | -0.002 | 14% |
| Secondary (456 pairs, 74 mice) | unadjusted | +0.065 (10) | 0.016 | +0.027 | 34% |
| | A26 covariates | +0.043 (10) | 0.044 | +0.008 | 27% |
| | full, no squares | +0.048 (8) | 0.036 | +0.003 | 17% |

**Readings by A30's rules, applied to the post hoc version.**
- *Primary:* "J0 survives the fuller movement model" is not met (p 0.074).
- *"Further reduced"* is formally met (-0.002 against half of +0.001). But it is uninformative, because the A26-adjusted
  corrected median on this sample is already about zero.
- *Secondary:* p 0.036.

**Interpretation.**
- *Pose and lagged movement add nothing beyond A26.* The rank statistic barely moves from A26 to the fuller linear
  model (+0.038 to +0.043 primary; +0.043 to +0.048 secondary). Whatever movement explains, A26's video covariates
  already capture.
- *On the A30 primary sample the association is weak even before pose is added.*
  - On these identical trials, A26 adjustment alone gives p 0.080. A26's own primary result (+0.065, p 0.013) was on
    a different, larger sample of sessions with usable pupil, motion energy and licks.
  - The primary sample here requires pose as well, so it is smaller. On it, the movement-adjusted association does not
    reach significance in either version.
- *Raw gains fall as covariates are added* (32% to 14% of pairs positive), as the specification anticipated. With
  about 60 columns against 400 to 900 trials, the in-fold nuisance fit costs held-out likelihood. The null-relative
  rank is less affected.
- *The nonlinear part of the question is not answered.* A regularised or winsorised nuisance model, specified in
  advance, would be needed.
- *Does A30 provide materially new evidence beyond A26?* No. Linear pose and lag terms neither explain the remaining
  association nor strengthen it. Claim 8b stays as in A26: an association that survives video adjustment at about
  half size, weakly; on the pose-complete sessions it is not significant after adjustment.
