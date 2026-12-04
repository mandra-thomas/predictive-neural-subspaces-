# Overnight plan: redesign and confirmatory test of the horizon hypothesis (A21)

Prepared by Claude (an AI assistant) for the author on 3 December 2026. It is written to be executed autonomously by a
Claude Code session in this repository, and to be read by the author in the morning. Everything new it produces is
post hoc with respect to the registered study and must be labelled that way. The registered P1 to P3 results stand
and are not re-tested.

## Why this plan exists

The registered test asked whether the block prior becomes more decodable from a lagged reduced-rank regression (RRR)
subspace as the prediction horizon grows from 0.5 s to 30 s. It did not. A first-principles review on 3 December, an
independent recomputation of the registered results, and an audit of all follow-ups (A12 to A20) found four problems
that together mean the registered design could not have detected the effect even if it exists. This plan fixes each
one and runs a new test on sessions never analysed so far.

**1. The objective ranks by predicted variance, not by timescale.** With the small ridge penalties chosen, lagged RRR
keeps the top eigenvectors of the predicted-future covariance

$$C_\tau^\top C_0^{-1} C_\tau ,$$

where $C_0$ is the population covariance and $C_\tau$ the covariance between activity now and $\tau$ later. A latent
signal $k$ with variance $\sigma_k^2$ and autocorrelation $\rho_k(\tau)$ contributes roughly

$$\lambda_k(\tau) \approx \sigma_k^2 \rho_k(\tau)^2 ,$$

so the ratio of drift to prior never falls below $\sigma^2_{\text{drift}}/\sigma^2_{\text{prior}}$ at any horizon. In
the 16 MOs sessions the prior explains a median 0.27% of pre-stimulus population variance (after pseudo-session
correction), a cubic elapsed-time trend explains 25%, and the weakest of the five directions kept at 30 s predicts
0.34%. The fix is an objective that ranks directions by persistence (canonical correlation between now and later)
after nuisance slow signals are removed, together with a feasibility check that compares the prior's variance share
with the spectrum of whatever objective is used.

**2. The target is mostly recent stimulus history.** The mean of the last 6 stimulus sides explains 81% of the
Bayes-optimal prior's variance; the median block is 46 trials (about 3 minutes). The fix is a target that separates
block knowledge from recent history, and horizons that span one trial to one block.

**3. Measurement noise swamps the signal.** The per-subspace prior decoder (ridge, five contiguous folds) is worse than
the training mean in over 90% of pseudo-sessions, and the interquartile range of the pseudo-session scores (0.16 to
0.23) is about three times the full-population prior score (0.064). A session holds about 15 blocks, so a slow target
aligns with drift by chance: the prior's coding direction lies about 45 to 49% inside the subspaces, against 42 to 43%
for pseudo-session priors. The fix is a decoder and content metric whose null is calibrated in simulation before use.

**4. Too few independent replicates, and no power analysis beforehand.** 13 mice; the 16 sessions use only 5 distinct
pre-generated stimulus sequences; P2 stayed below 80% power even for a rise of 0.20, about twice the whole
full-population prior score. The fix is the Brain-Wide Map pool: in the cached aggregate tables, 204 sessions from 87
mice have at least 20 good units in some region and at least 400 masked trials (600 region-session pairs). Pool them,
model mouse and stimulus sequence explicitly, and set power in simulation before touching the data.

A fifth, smaller problem: the registered current-side test (P3) used a window of 0 to 0.5 s after stimulus onset,
and in 85% of trials the first movement starts inside it, so it mostly measures choice and movement. The fix is to
score side as information gained over a choice-only model.

## Machine and budget

16 cores, 32 GB RAM, about 700 GB free disk, IBL token cached in `~/.one` (from 16 November; it may have expired).
Python: `/opt/miniconda3/envs/pns/bin/python`, run from the repository root. Target wall time about 10 hours. The
stages below are ordered so that whatever finishes is useful on its own.

## Rules for the executing session (non-negotiable)

1. **Branch.** After Stage 0, create and work on branch `redesign-a21`. Never push, never touch `master` or the
   freeze tag, never rewrite history.
2. **Frozen files.** Do not modify `config.yaml`, `config_a17_longlag.yaml`, `data/meta/frozen.json`, anything in an
   existing `results*/` folder, any existing `AMENDMENTS.md` entry, or existing `ANALYSIS_LOG.md` rows. Append only.
   New behaviour goes in new modules and scripts, or as opt-in arguments whose defaults leave existing outputs
   unchanged. New outputs go to new folders (`results_a21_*`, `data_pool/`, `logs/a21/`).
3. **Tests.** `pytest -q` must pass before every commit. Every new module gets unit tests and a synthetic
   positive/negative control in `tests/`.
4. **Pre-registration before outcomes.** The A21 entry (Stage 2) must be committed before any of: a simulation-gate
   outcome, any new metric computed on any real session, or any pool result. Census, downloads and preprocessing are
   allowed before it because they compute no outcome. Do not compute or print any prior/side decoding score on real
   data before the A21 commit, not even to debug; debug on synthetic or simulated sessions.
5. **No optional stopping.** The confirmatory statistic (Stage 6) is computed once, after every session in
   `data_pool/meta/pool.json` has either finished or failed for a pre-set reason. If the night ends first, leave it
   uncomputed and say so in the morning summary.
6. **Gates are final.** If a gate fails, follow its stop rule. Do not change thresholds, metrics or code and re-run.
   Any variant tried afterwards is a separate, later, labelled post hoc entry, run only after Stage 6 is done or
   stopped.
7. **Logging.** Every script run appends an `ANALYSIS_LOG.md` row (use `pns.runner.log_run`). After each stage, append
   a timestamped line to `logs/a21/progress.md` (what ran, wall time, pass/fail, output paths), then commit with a
   message naming the stage.
8. **Failures.** Retry a failing step once. If it fails again, record the traceback in `logs/a21/progress.md`, skip
   to the next stage that does not depend on it, and continue.
9. **Honesty.** Report every reading whichever way it falls. The numbers in this plan ("expected") are context, not
   targets. Label everything A21 as post hoc relative to the registered study. The development set (16 MOs
   sessions) is exploratory; only the pool is confirmatory.
10. **Privacy.** Do not put the author's name, email or account details in any network request beyond the IBL
    login that ONE already performs with the cached token.

## Stage 0: commit the audit corrections (5 minutes)

The working tree holds documentation corrections from the 3 December audit (RESULTS.md, README.md,
report/main.tex, slides/ERRATA.md, AMENDMENTS.md note 11, ANALYSIS_LOG row). Review `git diff`, run `pytest -q`,
commit on `pilot-timescale-fix` with message "Documentation corrections from the 3 December audit (note 11)", then
`git checkout -b redesign-a21`. Leave `reports/status_report_2026-11-25.md` (untracked) alone.

## Stage 1: new methods and tests (about 90 minutes; synthetic data only)

All in new modules under `src/pns/` with tests. Nothing here touches real decoding outcomes.

### 1a. Decoders for slow targets (`src/pns/decode_a21.py`)

Implement three decoders, each returning a real score and a pseudo-session score array computed with identical folds:

- **D0 registered.** The existing ridge with five contiguous folds (`pns.decode.r2_cv`), as a baseline.
- **D1 chunked.** Trials split into 20 contiguous chunks assigned round-robin to five folds, with 3 trials of embargo
  on each side of every test chunk. Before fitting, regress the features on a cosine basis of elapsed time (periods
  of at least 20 min; reuse `pns.timescales.cosine_design`) fitted on the training trials only, and apply that fit to
  the test trials. Ridge (alpha 1, as registered). Score: pooled out-of-fold R² with SST around the training mean.
- **D2 fold-centred correlation.** The same folds and detrending as D1, but scored as the Pearson correlation
  between prediction and target computed after centring both within each test chunk, averaged over chunks. This
  ignores chunk-level offsets, which carried most of the registered decoder's noise.

Tests: on synthetic sessions with a known linear prior code plus a large ramp, D1 and D2 must give a narrower null
(interquartile range) than D0 and a positive corrected score; with no prior code, corrected scores must centre on 0.

### 1b. Content metrics (`src/pns/content_a21.py`)

- **M-dec.** Decoding from the subspace's projected trial-window activity with the decoder chosen in Stage 3,
  corrected by the pseudo-session median.
- **M-cap (cross-fitted coding-direction capture).** In each fold, estimate the prior's coding direction from the
  training trials (regression of detrended, z-scored pre-stimulus activity on the target, normalised to unit length),
  and compute the fraction of that direction lying in the subspace (squared norm of its projection onto the
  orthonormal basis). Average over folds, and correct with the same computation on pseudo-session targets. The
  subspace is fitted without labels, so it may use the whole session.

Tests: capture equals 1 for a direction inside the subspace and about $d/p$ for a random direction; the corrected
capture is about 0 when the target is unrelated to activity.

### 1c. Objectives (`src/pns/objectives_a21.py`)

- **O-RRR.** The registered lagged RRR (`pns.rrr`), unchanged.
- **O-RRR-nr.** The same, fitted after nuisance removal: regress each unit's square-root counts on (i) a cosine basis
  of elapsed time with periods of at least 20 min and (ii) the trial-locked event design of A11
  (`pns.pipeline._event_design`), then z-score the residuals. The nuisance fit uses the whole session (no labels).
- **O-CCA-nr (primary).** Lagged ridge canonical correlation on the same nuisance-removed data: with
  $X$ = activity at $t$ and $Y$ = activity at $t+\tau$, compute the regularised covariances, form the whitened
  cross-covariance, and take the readout basis from the top $d$ left singular vectors mapped back to unit space and
  orthonormalised. Directions are ranked by canonical correlation, not variance. The ridge multiplier is chosen once
  per session by cross-validated canonical correlation averaged over the horizons (the D4 rule: one value shared by
  all horizons), using the purged contiguous folds of `pns.lagged.purged_folds`.

Horizons for all objectives: 0.5, 1, 2, 4, 8, 15, 30, 60, 120 and 240 s (`lags_bins` 1, 2, 4, 8, 16, 30, 60, 120,
240, 480; check each with `pns.pipeline.check_lags`), d = 5 (and d = 10 where at least 41 units, as a sensitivity).

Tests: on a synthetic session with a small slow latent (low variance, long timescale) and a large fast latent,
O-CCA-nr's long-horizon subspace must contain the slow latent's loading while O-RRR's does not when a large ramp is
added; with nuisance removal, the ramp must not dominate O-CCA-nr.

### 1d. Targets (`src/pns/targets_a21.py`)

- **prior**: the registered Bayes-optimal prior.
- **block_resid**: the true block probability (trials after the first 90), residualised on the last 6 stimulus
  sides by a regression fitted on training trials only. The pseudo-session version uses the pseudo block probability
  and pseudo sides, so real and null are built identically.
- **hist6**: the mean of the last 6 sides (a short-memory comparator).
- **side_given_choice**: AUC of current side gained over a choice-only logistic model, nonzero-contrast trials, in
  the registered post-stimulus window (the same construction as the registered prior gain, `_gain` in
  `pns.pipeline`), with the pseudo-session null.
- **sequence id**: a hash of each session's full side and contrast sequence, used to group sessions that share a
  pre-generated sequence.

### 1e. Session runner (`src/pns/pipeline_a21.py`)

One function that, for a preprocessed session, fits every objective at every horizon, computes every metric and
target with 100 pseudo-sessions (shared across objectives, horizons and metrics, as in A6), and returns one tidy
table. Also record per objective and horizon: the eigenvalue or canonical-correlation spectrum, and the prior's
variance share (the feasibility budget: the prior's pseudo-corrected share of trial-window variance, compared with
the d-th eigenvalue). Write one parquet per session.

Run `pytest -q`, commit "A21 stage 1: methods and tests (synthetic only)".

## Stage 1b: pool census and downloads (start in background as early as possible)

### Census (`scripts/31_census_pool.py`, offline, minutes)

From the cached tables `data/one_cache/bwm_tables/{trials,clusters}.pqt` and `brainwidemap.bwm_query()`, list every
(session, Beryl region) pair with at least 20 good units (QC = 1), at least 400 masked trials, and a region other than
root or void. **Exclude every session of the 13 development mice** (the subjects in `data/meta/frozen.json`), so the
confirmatory set shares no mouse with anything analysed so far. Record subject, lab, probes, unit count, trial count
and stimulus-sequence id (from the trials table). Write `data_pool/meta/pool.json` and `pool.csv`. Expected: roughly
180 to 190 sessions and 70 to 80 mice. This list is committed inside the A21 entry and is final.

### Downloads and preprocessing (`scripts/32_fetch_pool.py`, network, background)

For each session in the pool, resumably (skip finished files): load trials, mask and wheel once; load spikes for the
needed probes once; for each listed region, bin the region's good units and compute the trial windows exactly as
`scripts/02_preprocess.py` does (reuse `pns.io_ibl.load_session` and `pns.pipeline.preprocess_session`), and write
`data_pool/interim/{eid}__{region}.npz`. Retry network errors three times with backoff; record failures with the
reason in `data_pool/meta/failures.csv`. Pre-set exclusions: download failure after retries, fewer than 20 units
after the 0.1 Hz filter, fewer than 400 masked trials, prior not positively correlated with `probabilityLeft`. Watch
disk: if `data/one_cache` exceeds 300 GB, delete raw spike files of sessions already preprocessed. Launch with
`nohup ... > logs/a21/fetch.log 2>&1 &` using 4 parallel workers.

Also run the same preprocessing for the 16 MOs development sessions from the existing local cache into
`data_dev/interim/` (no download should be needed; if it is, allow it).

If ONE cannot authenticate (expired token), do not try to log in with credentials. Record it in
`logs/a21/progress.md`, skip the pool stages (5 and 6), and still complete Stages 2 to 4 and 7. The author can refresh
the token in the morning (`README.md`, Setup) and re-run from Stage 1b.

## Stage 2: pre-register A21 (30 minutes, before any outcome)

Append an entry "A21: redesigned horizon test on the Brain-Wide Map pool (post hoc relative to the registered study;
prospectively documented)" to `AMENDMENTS.md`, plus an index row. It must contain, verbatim and fixed:

**Question.** Does a prediction objective that ranks directions by persistence, applied after nuisance slow signals
are removed, select directions carrying the block prior more at longer horizons, as the original hypothesis
predicted, and does the variance-ranked objective fail to do so on the same data?

**Data.** Development set: the 16 MOs sessions (exploratory, used only in Stage 4). Confirmatory set:
`data_pool/meta/pool.json` with its commit hash, analysed once (rule 5).

**Primary hypotheses** (confirmatory set, Holm over three). For each region-session, the *horizon slope* of a
quantity is the least-squares slope of its corrected value on $\log_2$ of the horizon over 0.5 to 60 s (8 horizons).
Slopes are averaged within mouse, and each test is a one-sided Wilcoxon signed-rank test over mice.

- H1: the horizon slope of prior content (the Stage 3-selected metric) under O-CCA-nr is greater than 0.
- H2: the horizon slope of side_given_choice under O-CCA-nr is less than 0.
- H3: the difference in prior-content slopes, O-CCA-nr minus O-RRR, is greater than 0.

**Required robustness.** Each primary result is also tested at the level of stimulus sequences (average over mice
within each sequence, sign-flip test over sequences), and with a mixed model of the session slopes with mouse and
sequence as random effects and region as a fixed effect (statsmodels `MixedLM` with variance components). A
hypothesis is read **"supported"** only if the mouse-level Holm p < 0.05 and the sequence-level 95% interval excludes
0 in the same direction; **"not supported, informative"** if not, and Stage 3 power was at least 0.8;
**"inconclusive"** if not, and power was below 0.8.

**Secondary, pre-specified, uncorrected.** (S1) Inverted U: prior content at 240 s is below its maximum over 8 to
60 s. (S2) The same H1 slope with block_resid and with hist6 as targets; the block-belief account predicts a positive
slope for block_resid, while a pure-memory account predicts hist6 positive and block_resid flat. (S3) Per-region H1
slopes for regions with at least 10 mice. (S4) Across region-sessions, the rank correlation between the feasibility
budget (prior share divided by the d-th eigenvalue) and the H1 slope; the variance account predicts positive for
O-RRR and weaker for O-CCA-nr. (S5) d = 10 sensitivity. (S6) Switch-aligned check (Stage 7a). (S7) Behaviour-fitted
prior (Stage 7b).

**Gate and selection rule (Stage 3, simulation only).** As written in Stage 3 below, including the stop rule.

Commit "A21 pre-registration (before any A21 outcome)". Record the commit hash in `logs/a21/progress.md`.

## Stage 3: simulation gate (about 2 to 2.5 hours on 14 cores)

Use the A18 simulator (`pns.synth`, `pns.sim_a18`, settings and gains from `results/a18/calibration.json`; no
recalibration except where stated), on the 16 recorded MOs tasks with 2 seeds each (32 sessions per condition),
through the Stage 1 session runner. Conditions:

1. Calibrated prior, no drift (positive control).
2. Calibrated prior, calibrated low-rank drift (the realistic case).
3. Calibrated prior, per-unit drift, with the prior gain **recalibrated** so the full-population prior score matches
   0.108 (fixes the audit finding that the A18 per-unit regime had a prior 2.2 times too large; at most 4 calibration
   rounds, logged).
4. No prior, one-trial memory strong enough to supply the recorded previous-side decodability (A18 B2 gain 0.061).
5. No prior, six-trial memory (the A20 calibrated gain).
6. No prior, no memory (pure null).

**Power and false-positive rate.** Build synthetic datasets of the pool's size by resampling simulated sessions:
one session per pseudo-mouse, with as many pseudo-mice as the pool has mice (from `pool.json`), drawing tasks with
replacement and respecting that sessions from one task share a sequence. For each of the 9 combinations (decoders D0,
D1 or D2 for M-dec, plus M-cap with D1 and D2 folds; drop impossible pairs), apply the exact H1 test 1,000 times.
Power is the rejection rate in conditions 2 and 3; the false-positive rate is the rejection rate in conditions 4, 5
and 6.

**Gate (fixed).**
- G0: in condition 1, O-RRR's H1 rejection rate must be at least 0.9 for some combination (the pipeline can see a
  slow prior when nothing competes; A18 found this with the registered decoder).
- G1: a combination is eligible if its false-positive rate is at most 0.07 in each of conditions 4, 5 and 6.
- Selection: among eligible combinations, pick the one with the highest power in condition 2 (ties: condition 3,
  then the narrower null). That combination is the H1 metric for Stages 4 to 6.
- Stop rule: if G0 fails, stop H1 and H3 (the redesigned pipeline cannot see a slow prior even without drift) and
  report the simulation result; still run H2 and the secondary analyses. If no combination is eligible, H1 and H3
  are run with the most conservative combination (lowest maximum false-positive rate) and their readings are
  limited to "inconclusive" whatever the p-value.

Write `results_a21_sim/` (per-seed parquet, `gate.json` with every rate, the selection and the reason). Commit.

## Stage 4: development set, exploratory (about 30 to 45 minutes)

On `data_dev/` (the 16 MOs sessions): run the session runner with the selected combination and report every
quantity with mouse-level descriptive statistics only (13 mice; nothing here is confirmatory). Also, post hoc:

- **Registered P2 with the selected decoder.** Recompute the registered P2 change (30 s minus 0.5 s, registered
  O-RRR subspaces from `results/subspaces/`) with the selected decoder in place of D0, to show how much of the
  registered null was decoder noise. Label post hoc.
- **Sequence-level P2.** Re-test the registered P2 values with the 5 stimulus sequences as the unit (descriptive).
- **Feasibility budget** per session and objective (prior share against the d-th eigenvalue).

Write `results_a21_dev/`. Commit.

## Stage 5: pool processing (as long as the downloads allow)

Run the session runner on every finished `data_pool/interim/*.npz`, 14 workers, writing
`results_a21_pool/sessions/{eid}__{region}.parquet`. Skip finished files on restart. Do **not** aggregate across
sessions or print any summary of the outcomes during this stage; only count finished and failed files.

Rough compute: the A18 sweep ran 352 simulated sessions through the registered pipeline in about 50 minutes on 14
cores. With 3 objectives, 10 horizons and 100 pseudo-sessions, expect roughly 5 to 10 minutes per region-session per
core, so the 600 or so pool pairs need roughly 4 to 7 hours of 14-core time. If time is short, process sessions in
the random order fixed in `pool.json` (seeded), so that a partial run is not selected on anything.

## Stage 6: confirmatory analysis (once, only when Stage 5 is complete)

When every pool entry is either finished or listed in `failures.csv` with a pre-set reason, run
`scripts/34_confirm_A21.py`: compute H1 to H3, the required robustness, the readings by the rule above, and S1 to S5.
Write `results_a21_pool/confirm.json` and tables. If more than 20% of the pool failed, add that to the readings as a
caveat; it does not change the rule. Commit "A21 confirmatory results".

If Stage 5 is not complete by about 07:00, do not run Stage 6. Write the count of finished sessions in the morning
summary and stop.

## Stage 7: secondary analyses (pre-specified, uncorrected; run on the development set always, on the pool only after Stage 6)

**7a. Switch-aligned check (S6).** For each completed block switch, project trial-window activity onto each
subspace's directions, and compute the change in projection from the 10 trials before the switch to trials 10 to 30
after it, signed by switch direction. Compare with pseudo-switches placed at the switch points of pseudo block
sequences. This contrast is local in time, so slow drift largely cancels. Report per objective and horizon.

**7b. Behaviour-fitted prior (S7).** Per session, fit the mouse's choices with a logistic model of contrast plus an
exponentially weighted sum of past stimulus sides (stimulus kernel), and separately of past choices (action
kernel), with the decay chosen by cross-validated log-likelihood on a grid from 1 to 60 trials. Decode the fitted
prior with the selected metric. Report the fitted timescales and whether the horizon slope differs from the
Bayes-optimal prior's.

**7c. Regional picture (S3).** Per-region slopes with intervals; no correction.

## Stage 8: cleanup items left over from the audit (cheap; any time after Stage 2)

These need no new outcome on the horizon question and can fill idle cores while downloads run.

1. A17 part 2 asked for the corrected current side per lag; it is computed in `results_a17_longlag_{c,q}.csv` but
   never reported. Add it to RESULTS.md (A17 section).
2. A14: compute the isolated-spike fraction per unit (the stored column is per session) and report the per-unit
   median in RESULTS.md, in a new file `results/a14/isolated_per_unit.csv` written by a new script (do not overwrite
   the A14 outputs). The audit's rebuild gave 68.6%.
3. A13 promised to establish whether `spikes.depths` (revision 2024-05-06) are in drift-registered coordinates. Check
   the IBL documentation (ibl-docs / ibllib release notes for pykilosort) and record the answer, with the source,
   in RESULTS.md (A13 caveats).
4. Report the registered P2 at the level of the 5 stimulus sequences (Stage 4) in RESULTS.md, Limitations.
5. Any item from the A19/A20 audit section of note 11 marked "for the plan".

## Stage 9: write-up (about 45 minutes)

- `AMENDMENTS.md`: an A21 result note (after all stages), listing every reading in the committed order, every
  deviation, and anything that did not run.
- `RESULTS.md`: a new section "Redesigned horizon test (A21, post hoc, prospectively documented)" with the
  question, design, gate outcome, development-set results, confirmatory results (or "not run"), and secondary
  results, in the file's existing style (what was done, then findings, then interpretation). Update the Summary
  with two or three sentences, and the "Possible next steps" list.
- `report/`: add an appendix section with the A21 design and results and figures (horizon profiles per objective
  for the pool, the gate table, the feasibility budget against the slope). Do **not** change the abstract,
  introduction or conclusion; draft suggested replacements in `report/a21_suggested_main_text.md` for the author to
  decide on. Rebuild `report/main.pdf` with `make` if LaTeX is available; if the build fails, leave the source and
  record the error.
- `README.md`: add scripts 31 to 34 and the new folders to the tables.

## Morning summary (always, even if stages failed)

Write `logs/a21/MORNING_SUMMARY.md` for the author: what ran and for how long; the gate result with the rates; each
hypothesis's reading with its numbers (or "not run" and why); the development-set results; failures; disk used; what
is left and the exact commands to resume. Use plain language and define each quantity on first use, as the author's
instructions ask (`~/.claude/CLAUDE.md`).

## What would change the conclusions

- If G0 fails, the redesigned objective cannot see a slow prior even without drift, and the horizon question cannot
  be answered with linear predictive subspaces at these signal sizes; the honest conclusion is a feasibility result.
- If H1 is supported and H3 is supported, the original hypothesis holds once the objective ranks by persistence
  rather than variance, and the registered failure is explained by the objective (problem 1 above).
- If H1 is not supported with power of at least 0.8, horizon selection does not pick out the prior even under a
  favourable objective in a much larger sample; together with S2 this would point to the prior signal being mostly
  short stimulus memory.
- If S2 shows hist6 positive and block_resid flat, the "prior" content is recent-stimulus memory, whatever H1 says.

## Order of operations (summary)

| Order | Stage | Needs | Approximate time |
|---|---|---|---|
| 1 | 0: commit audit corrections, branch | nothing | 5 min |
| 2 | 1b census | cached tables | 10 min |
| 3 | 1b downloads (background) | census, ONE token | runs all night |
| 4 | 1: methods and tests | nothing | 90 min |
| 5 | 2: pre-register A21 | stages 1 and 1b census | 30 min |
| 6 | 3: simulation gate | stage 2 | 2 to 2.5 h |
| 7 | 4: development set | stage 3 | 30 to 45 min |
| 8 | 8: audit cleanups | stage 2 | fills idle time |
| 9 | 5: pool processing | stage 3, downloads | 4 to 7 h |
| 10 | 6: confirmatory analysis | stage 5 complete | 15 min |
| 11 | 7: secondary analyses | stage 4; pool part after 6 | 30 to 60 min |
| 12 | 9: write-up and morning summary | whatever finished | 45 min |

If everything runs at the slow end, Stages 5 and 6 will not finish in one night. That is expected and safe: rule 5
keeps the confirmatory test untouched until a second night completes it.

## Implementation notes (added during execution, 3 December, before the A21 pre-registration commit)

- The Stage 1 code lives in one module, `src/pns/a21.py`, with tests in `tests/test_a21.py`. Scripts: 31 census,
  32 fetch, 33 simulation gate, 34 session runner (`--set dev|pool`), 35 confirmatory analysis.
- The metrics compared by the gate are D0, D1, D2 and CAP (four, not nine). `block_resid` is residualised on the
  selected trials (task variables only, no neural data). S5 (d = 10) is dropped.
- There is no separate `data_dev/`: the development set reads the existing `data/interim/` files read-only.
- Stimulus sequences are identified by the first 400 trials (sessions replay pre-generated sequences truncated at
  different lengths). The pool has 465 pairs, 162 sessions, 74 mice and only 12 sequences.
- `logs/` is gitignored, so the morning summary goes to `reports/a21_morning_summary.md`.
- Downloads run at about 0.3 to 0.9 MB/s per connection; two downloaders (forward and reverse order) are used.
