# Follow-up experiments, 6 December 2026

Written on 6 December 2026 on branch `followups-2026-12-06`, after reading `CLAIMS.md`, `METHODS_STUDY.md` (A35 to
A44 and the addenda), `AMENDMENTS.md` and `reports/overnight_report_2026-12-06.md` §2 to §9. Every experiment below
is exploratory. Its specification was committed **before** any of its outputs on the real recordings, or any
non-smoke simulation output, was computed or looked at. Only smoke tests ran before the commit: tiny inputs (the
first 2,400 bins of one session, two planted shares, 20 pseudo-sessions; a two-model, 13-point audit grid with
made-up parameters), and only their run times and output keys were inspected. Anything decided after seeing
outputs will be marked **post hoc** in the result notes. Nothing in the historical specifications in other files is
changed.

The four experiments are named by letter, with a plain description each time:

- **FU-A, history encoders on the real recordings.** Does giving the encoder access to the recent past of the
  activity lower the size at which a planted, prior-like signal becomes detectable, and does it change what we can
  say about the real block prior?
- **FU-B, realistic loadings and horizon contrasts.** Does A41's sensitivity limit depend on the *direction* along
  which a prior-like signal is embedded in the population, and can the registered P2 contrast detect a planted
  difference between horizons at all?
- **FU-C, mathematical audit.** Why does the scalar eigenvalue rule fail when loadings overlap or latents are
  correlated: is it the rule, the population objective, finite samples, or the recovery metric? Plus an analytic
  multi-horizon positive control.
- **FU-D, remaining empirical controls.** Specifications only; not run today.

Common terms. The *planted share* is the variance of the planted signal as a fraction of the total variance of the
activity (two versions are used and always named: of the square-root counts, as in A41, or of the z-scored
activity). *Majority detection* in a session means that at least 2 of its 3 independent plants are decoded better
than the 95th percentile of the pseudo-session null. The *recovery strength* of a method is the smallest planted
share at which at least half of the sessions (or half-sessions) show majority detection; this is A41's definition.
A *pseudo-session* is a synthetic block-and-stimulus sequence drawn from the task's generative process, so its prior
is independent of the recorded activity; the null distribution of a decoding score is the score obtained for such
pseudo targets with the identical features.

---

## FU-A: history-based predictive encoders on the 16 registered sessions

### Question

The registered analysis compresses each 0.5 s bin of activity, on its own, into a 5-dimensional subspace that best
predicts activity 0.5 s or 30 s later (reduced-rank regression, RRR). In the A42 simulation pilot a linear encoder
that saw the last 5 bins recovered a weak slow latent that the single-bin encoder missed. FU-A asks the same question
of the real recordings, at matched bottleneck rank:

1. *Primary.* Does a history encoder lower the planted share needed for majority detection of a prior-like latent,
   relative to instantaneous RRR at the same rank and horizon?
2. Does a history encoder change the reading for the real block prior?

### Data

The 16 registered MOs sessions (`data/interim/*.npz`, 13 mice), square-root spike counts in 0.5 s bins. All bins are
valid in these sessions (checked by the script).

### Representations (encoder inputs)

Each is computed from the activity at and before bin t only (causal), never from more than the last 60 bins (30 s):

- *instantaneous*: the current bin;
- *smoothed*: a causal exponential average of the activity with time constant 16 bins (8 s), truncated at 60 bins;
- *5-bin history window*: the current and the 4 previous bins stacked (5p inputs), as in A42;
- *multi-timescale history*: the current bin stacked with causal exponential averages at time constants 4, 16 and 48
  bins (4p inputs).

### Encoders compared, at bottleneck rank d = 5 (primary), 2 and 10

All are linear maps from the input to d dimensions, fitted on activity only (never on the target):

1. *Instantaneous RRR* (`rrr_inst`): the registered method, the current bin predicting the bin h ahead.
2. *Smoothed-input RRR* (`rrr_smooth`): the smoothed input predicting the bin h ahead.
3. *History-window RRR* (`rrr_hist5`): the 5-bin window predicting the bin h ahead. **This is the primary history
   encoder.**
4. *Multi-timescale RRR* (`rrr_basis`): the multi-timescale input predicting the bin h ahead.
5. *Past-future block RRR* (`pf_rrr`): the 5-bin past window predicting the 5-bin future block starting h ahead.
6. *Past-future CCA* (`pf_cca`): the same blocks, whitened on both sides (ridge-regularised canonical correlation).
7. *PCA* (`pca`): the top principal directions of the current bin (no horizon); a non-predictive reference.
8. *Readout control* (`inst_enc_smooth_read`): the instantaneous RRR encoder applied to the smoothed input. If this
   matches smoothed-input RRR, a history benefit comes from averaging at the readout, not from a better subspace.
9. *Supervised ceilings* (`full_inst`, `full_basis`): a ridge decoder of the target from all units of the
   instantaneous or the multi-timescale input, with its penalty chosen per target by inner cross-validation. These
   are not bottlenecked and use the target; they bound what the input contains.

Horizons h = 1 bin (0.5 s) and h = 60 bins (30 s), the registered pair. Rank 10 is used only when p > 40 units (the
registered rule), so rank-10 summaries cover fewer sessions.

### Leakage control (all encoders fitted inside training folds)

The session's bins are split into 5 contiguous blocks. For test block k, a *protected interval* runs from 60 bins +
10 bins before the block (history support plus the registered embargo) to 10 bins after it. Everything used for
training lies outside the protected interval:

- the per-unit z-scoring (mean and SD of the training bins);
- encoder training samples: an input time t is used only if its whole span, from t − 59 (history) to t + h + 4
  (the furthest output), avoids the protected interval, so the gap between training and test is at least the history
  window plus the horizon plus the embargo;
- the encoder's ridge penalty: chosen by an inner 3-fold purged cross-validation of held-out predictive R² (rank 5)
  inside the training samples, on the *unplanted* activity, from the registered 13-value grid; the same penalty is
  reused for planted copies of that session. The past-future CCA uses the penalty selected for past-future RRR.
- decoder training trials: trials whose anchor's 60-bin history window avoids the protected interval.

Test trials are those whose anchor lies inside the test block. Every encoder in a fold sees the same training
samples and the same trials, so the methods are matched. The instantaneous RRR here is therefore *not* identical to
the registered fit (which used the whole session); A41's numbers are not the comparison, FU-A's own `rrr_inst` is.

### Decoding

Each trial gets an *anchor bin*. For the prior, the stimulus memory and planted latents it is the last bin that ends
at least 0.1 s before stimulus onset (so it contains no stimulus response, as the registered pre-stimulus window
ends 0.1 s before onset). For the current stimulus side it is the bin containing stimulus onset + 0.25 s (the centre
of the registered post-stimulus window). Features are the d encoder outputs at the anchor. Decoders are the
registered ones: ridge (penalty 1, standardised features) for continuous targets, scored by R² pooled over the 5
folds; L2 logistic regression (C = 1) for the current side, scored by mean per-fold AUC. Trials are the registered
target trials (BWM mask, finite window) with an anchor at least 59 bins into the session.

### Targets and nulls

- *Planted pseudo-priors* (positive control and main readout). Exactly A41's planting: in each session, 3
  pseudo-session Bayes-optimal priors (A41's seeds), each added along its own random unit loading to the square-root
  counts, mapped to bins as in A41, at planted shares 0 (null calibration), 0.05%, 0.1%, 0.2%, 0.5%, 1%, 2% and 5% of
  the total square-root-count variance. Null: A41's 50 pseudo-priors, decoded with the same features.
- *Real block prior* (Bayes-optimal prior of the real stimulus sequence), against 200 pseudo-sessions.
- *4-trial stimulus memory* (exponential memory of past stimulus sides, time constant 4 trials), against the same 200
  pseudo-sessions' memories. It is decoded because history windows contain the previous trials' stimulus and outcome
  responses, and a 4-trial memory explains 87% of the prior's variance in this task (note 15).
- *Current stimulus side* (nonzero-contrast trials, AUC), against the same 200 pseudo-sessions' sides.

### Pre-specified readouts and decision rules

1. *Null calibration.* For every method, the share of the 48 share-0 decodings (16 sessions × 3 plant latents)
   exceeding their null 95th percentile. A method above 0.15 is flagged "miscalibrated" and its detection results are
   not interpreted.
2. *Detection against share.* For every method, horizon and rank: the number of sessions with majority detection at
   each share, and the recovery strength (smallest share with at least 8 of 16 sessions; for rank 10, half of the
   eligible sessions).
3. **Primary test.** History-window RRR against instantaneous RRR, both at 30 s and rank 5. For each session, the
   *detection count* is the number of the 7 positive shares at which the session shows majority detection. Test:
   one-sided Wilcoxon signed-rank test on the 16 per-session differences (history minus instantaneous; zero
   differences dropped).
   - "History lowers the share needed" if the history encoder's recovery strength is at least one grid step lower
     **and** p < 0.05.
   - "History does not help" if its recovery strength is not lower **and** p ≥ 0.05.
   - "Inconclusive" otherwise.
4. *Secondary comparisons* (same statistics, each against instantaneous RRR at the same horizon and rank; reported
   without multiplicity claims): smoothed, multi-timescale, past-future RRR and CCA, at both horizons and all ranks;
   instantaneous RRR at 0.5 s against 30 s; PCA; the ceilings.
5. *Readout control.* If smoothed-input RRR's recovery strength is lower than instantaneous RRR's, and the readout
   control's is equal to or lower than smoothed-input RRR's, the gain is attributed to temporal averaging at the
   readout; if the readout control's is higher, to the encoder's subspace.
6. *Real prior.* For each method (rank 5, both horizons): the corrected R² (real minus pseudo median) per session,
   averaged within mouse, one-sided Wilcoxon over the 13 mice. "History changes the reading for the real prior" if
   history-window RRR at 30 s has p < 0.05 while instantaneous RRR at 30 s has p ≥ 0.05. **Interpretation fixed now:**
   a positive prior result from a history encoder is read as "activity history carries prior-correlated
   information" (which past stimulus responses alone could provide), not as evidence that a belief is represented. If
   the same encoder's 4-trial stimulus-memory result is at least as strong (corrected R² median at least as large),
   this is reported as consistent with a stimulus-memory route.
7. *P2-style horizon contrast* for each encoder family: [R²(30 s) − R²(0.5 s)] minus the median of the same paired
   pseudo-session difference, per session, averaged within mouse, one-sided Wilcoxon (secondary).
8. *Current side*: corrected AUC per method and the P3-style contrast (0.5 s minus 30 s), secondary. A sanity check
   fixed now: if instantaneous RRR at 0.5 s, rank 5, does not decode the current side above the null at the group
   level (p ≥ 0.05), anchor-bin decoding is flagged as weaker than the registered windows.

What would count as success: the primary rule reads "history lowers the share needed". Failure: "does not help".
Either way the planted-signal result concerns sensitivity only; it says nothing about whether the real prior is
represented.

### Implementation and compute

`scripts/75_fu_history.py` (per session; `--analyse` for the summaries). Outputs in `results_fu/history/`. PACE job
script `slurm/fu_history.sbatch`: 8 array tasks, 2 sessions each, 16 cores; then a dependent analysis job.

### Deferred within FU-A

*Preferential subspace identification (PSID).* The authors' package is installable on PACE (`PSID` 1.2.6 on PyPI,
checked today), but it has not been validated in this pipeline, and supervised PSID needs a refit for every
pseudo-session target (the target enters the fit), i.e. 50 to 200 refits per fold and cell. It is deferred to a
separate, separately specified run (overnight candidate). Its unsupervised mode (n1 = 0) is close to the past-future
CCA included here.

---

## FU-B: realistic loadings, and sensitivity to a horizon difference

### Questions

A41 planted prior-like signals along *random* directions. Two weaknesses were noted by the reviews: a real signal's
direction may be aligned with the drift or concentrated in a few units, and A41 did not test whether the registered
horizon contrast (P2) can detect a planted difference between horizons at all.

- *Part 1.* Does the planted share needed for detection depend on the loading's structure, for the registered
  30 s RRR, 0.5 s RRR and PCA subspaces, at ranks 2, 5 and 10?
- *Part 2.* When a planted latent is more predictable at 30 s than a matched-variance faster latent, does the
  registered P2 statistic detect it, and does it distinguish the two?

**Fixed now: nothing in FU-B is evidence about whether the real prior is represented.** Poor sensitivity means only
that these subspaces could not have shown it.

### Part 1 design

Each of the 16 sessions is split into its two registered halves (60-bin gap). Each half is an *evaluation unit*
(32 in all); the other half of the same session is used only to estimate loadings, so estimation and evaluation never
share data. In the evaluation half, an A41 pseudo-prior (A41's seeds, restricted to the half's trials) is planted
along a loading of one of seven types. Every loading is a unit vector in the evaluation half's z-scored coordinates:

- *random*: a Gaussian direction (as A41, but in z-scored coordinates);
- *sparse*: Gaussian weights on 10% of the units (at least 3), zero elsewhere;
- *dense*: equal magnitude with random signs on every unit;
- *prior-estimated*: the real prior's loading estimated on the **other** half, as the per-unit correlation between the
  z-scored activity and the real prior mapped to bins (the budget function's vector);
- *slow-aligned*: the session-time (slow) mode estimated on the other half (the leading direction of its registered
  30 s RRR subspace);
- *slow-orthogonal*: a Gaussian direction made orthogonal to that slow mode;
- *subspace-orthogonal*: a Gaussian direction made orthogonal to the other half's whole 5-dimensional 30 s subspace.

Random, sparse, dense and the two orthogonal types get a new direction for each of the 3 plants; the prior-estimated
and slow-aligned loadings are fixed per half, so their 3 plants differ only in the planted pseudo-prior.

*Planted share* is defined on the z-scored activity (the planted latent's variance as a fraction of the total
z-scored variance, which is what the pipeline sees): 0 (calibration), 0.1%, 0.2%, 0.5%, 1%, 2% and 5%. For every
plant the amplitude, the share of the raw square-root-count variance and the budget V (A41's measure) are recorded
separately.

The registered pipeline (`fit_session_fast`, verified identical to the registered `fit_session` for these outputs in
A41) is refitted on each planted half; the 0.5 s and 30 s RRR subspaces and PCA are taken at d = 5 (registered fit),
and at d = 2 and 10 (refits at the registered penalty; d = 10 only when p > 40). The planted latent is decoded on the
registered pre-stimulus window with the registered ridge decoder against A41's 50 pseudo-priors.

### Part 1 readouts and rules

1. *Null calibration* per method (share 0, 96 decodings); above 0.15 is "miscalibrated".
2. *Recovery strength* per loading type, method and rank: smallest z-share with majority detection in at least 16 of
   the 32 halves; also expressed in budget-V share and raw share at that point.
3. *Each loading type against random*, per method and rank: per session, the number of (half, share) cells with
   majority detection; two-sided Wilcoxon over the 16 sessions. "More detectable than random" if the recovery
   strength is at least one grid step lower **and** p < 0.05 with a positive median difference; "less detectable"
   symmetrically; otherwise "no detectable difference".
4. *Consistency with the real prior, realistic loading* (A41's rule applied to the prior-estimated loading, registered
   30 s RRR, d = 5): "consistent" if the real prior's median V (0.19%, A41 part 1) is below the recovery strength in
   budget-V units; "inconsistent" otherwise.
5. *Horizon specificity* per loading (d = 5): 30 s against 0.5 s RRR on the same per-session counts, one-sided
   Wilcoxon (30 s greater). "Horizon-specific advantage" if the 30 s recovery strength is at least one step lower
   **and** p < 0.05.

### Part 2 design (full sessions, registered pipeline)

Along each of A41's 3 random loadings per session, plant either

- a *slow* latent: A41's pseudo-prior (block structure; its autocorrelation at 30 s is about 0.77 in bins), or
- a *fast* latent: the same pseudo-prior values randomly permuted across trials (same variance and distribution, no
  autocorrelation across trials),

at raw planted shares 0.5%, 1%, 2%, 5% and 10% (A41's definition). The fast latent's null uses the same 50
pseudo-priors, each permuted across trials with the same procedure. For each plant: the registered P2 statistic,
[R²(30 s) − R²(0.5 s)] minus the median of the paired pseudo difference.

### Part 2 rules

- *Construction check*: median autocorrelation at 60 bins at least 0.5 for slow plants and at most 0.1 for fast
  plants; otherwise the construction failed and part 2 is not read.
- Per share, per kind: P2 values averaged over plants within session and over sessions within mouse; one-sided
  Wilcoxon over 13 mice (greater than 0), as the registered P2.
- *Detection*: "P2 detects a planted horizon advantage at share s" if the slow plants' test has p < 0.05.
- *Discrimination*: "P2 distinguishes slow from fast at share s" if the paired mouse-level difference (slow minus fast)
  has one-sided p < 0.05.
- The smallest share at which each holds is reported; if neither holds up to 10%, the reading is "P2 is insensitive to
  a horizon difference of this kind at planted shares up to 10%".

### Implementation and compute

`scripts/76_fu_loadings.py` (`--half i`, `--session j`, `--analyse`); outputs in `results_fu/loadings/`. PACE job
script `slurm/fu_loadings.sbatch`: 8 array tasks of 2 sessions (both halves and part 2 of each), 16 cores; a
dependent analysis job.

---

## FU-C: mathematical audit of the eigenvalue rule (simulation, exact population plus small finite samples)

### Questions

Claim 12 says the scalar rule (rank latents by their own variance-and-persistence eigenvalue) is exact only for
independent latents with orthogonal loadings, and that overlap or correlation breaks it. FU-C asks, model by model,
*which* failure it is:

- *heuristic failure*: the exact population optimum recovers z and the rule says it does not, or the reverse;
- *population-objective failure*: the rule says z is recovered but the exact optimum does not recover it, although z
  is linearly present in the data;
- *finite-sample failure*: the population optimum recovers z, but the encoder learned from a session-sized sample
  does not;
- *metric artefact*: recovery is high only in the normalised metric (R² from the encoder divided by R² from all of
  the activity), with negligible absolute R².

### Design (`scripts/77_fu_audit.py`)

Two latents, a relevant z and a nuisance d (time constant 500 steps, variance 2), white noise, rank 1, RRR and CCA,
exact population moments. Factors: p = 20 or 100; noise variance 0.25, 1 or 4; ridge fraction 0 or 0.01; z time
constant 5, 20 or 80; horizon 1, 8 or 64 steps. Three families:

- *overlap*: loading cosine 0.25, 0.5 or 0.75, independent latents;
- *correlated*: orthogonal loadings, innovation correlation 0.3, 0.6 or 0.9;
- *both*: cosine 0.5 and innovation correlation 0.6.

For each model (1,512 in all) and each point of the log10 variance-ratio grid from −4 to 2 (61 points): the exact
normalised recovery of z, its absolute R² from the encoder, the ceiling R² (from all of the activity), the Gaussian
information −½ log(1 − R²), the rule's verdict, and the normalised recovery that the *nuisance-only encoder* (the
nuisance's own loading) would give. Boundaries (bisection to 1e-4): exact, rule, the *orthogonalised twin* (same
model with orthogonal loadings), the *decorrelated twin* (same marginal variances and time constants, independent
latents), and the absolute boundary (absolute R² ≥ 0.1).

### Classification of each grid point where rule and exact disagree (fixed now)

- exact recovers z (normalised ≥ 0.5) but its absolute R² < 0.05: **metric artefact**;
- otherwise, exact recovers z and the nuisance-only encoder also gives normalised recovery ≥ 0.5: **inherited via
  the nuisance** (the encoder is about d, and d's direction carries z);
- otherwise, exact recovers z where the rule says no: **heuristic failure, rule too pessimistic** (genuine
  eigenvector mixing toward z);
- rule says recovered, exact does not, and the ceiling R² < 0.05: **rule optimistic about an absent latent**;
- rule says recovered, exact does not, ceiling ≥ 0.05: **population-objective failure the rule misses** (rule too
  optimistic).

*Attribution of each model's boundary shift* (models with |exact − rule| ≥ 0.1 log10 units): "overlap explains it" if
the orthogonalised twin's boundary is within 0.05 of the rule's; "correlation explains it" if the decorrelated twin's
is; in the "both" family, neither alone restoring means both are needed.

*Finite samples.* Up to 12 RRR models (noise 1, ridge 0.01, single crossing) in which the exact boundary is at least
0.2 log10 units below the rule's, sampled with a fixed seed. At the log10 midpoint between the two boundaries (where
the population recovers z and the rule says it does not): learned encoders at N = 2,000, 8,000 and 32,000 samples,
10 seeds each, scored by the population recovery of the learned encoder. "Finite-sample failure at session size" if
the median at N = 8,000 (about one session's bins) is below 0.5. The spiked-model reference 2p/λ (λ the leading
eigenvalue of the exact whitened objective) is recorded beside it; A37's post hoc regularity predicts the 50% point
there.

### Analytic multi-horizon positive control (fixed now)

With orthonormal loadings, independent latents and no ridge, each latent's RRR eigenvalue at horizon h is

$$e_i(h) = c_i \rho_i^{2h}, \qquad c_i = \frac{\sigma_i^4}{\sigma_i^2 + \sigma_\varepsilon^2},$$

and the uniform two-horizon sum has eigenvalues $e_i(h_1) + e_i(h_2)$. Write $a_i = e_i(h_1)$ and $b_i = e_i(h_2)$.
Because $a_i \ge b_i$ for every AR(1) latent, z can lose at each single horizon but win the sum only if

$$a_{n_2} < a_z < a_{n_1}, \qquad b_{n_1} < b_z < b_{n_2}, \qquad a_z + b_z > \max(a_{n_1} + b_{n_1},\ a_{n_2} + b_{n_2}),$$

which needs a fast nuisance $n_1$ that dominates the short horizon, a slow nuisance $n_2$ that dominates the long one,
and a z of intermediate persistence. With equal-variance nuisances this is impossible, as A38 derived. Two
constructions at $h_1 = 1$, $h_2 = 16$, p = 20, unit noise, are solved for exact time constants and variances from the
target eigenvalues (a, b):

- *narrow* (margins like A38's search): z (0.95, 0.30), $n_1$ (1.0, 0.01), $n_2$ (0.60, 0.59); summed margin 5%;
- *wide*: z (0.95, 0.45), $n_1$ (1.0, 0.001), $n_2$ (0.50, 0.49); summed margin 40%.

"Verified" if the exact rank-1 single-horizon encoders give normalised z recovery below 0.5 at both horizons and the
summed objective gives at least 0.5. Finite samples: N = 10⁴, 10⁵ and 10⁶, 5 seeds each, learned encoders (common
inputs for the sum), reported descriptively.

None of FU-C is claimed as new mathematics; it is an audit of the project's own rule.

PACE job script `slurm/fu_audit.sbatch` (one task, 16 cores).

---

## FU-D: remaining empirical controls (specifications only; not submitted today)

None of these is cheap enough or fully specified enough to run today without new data or new modelling choices, so
each is recorded with its design and its blocker. They should be specified in full, as amendments, before running.

1. **Previous-trial events as covariates for the history association (claim 8b).** Add, to A23's J0 activity model
   (and to A26's movement-adjusted version), regressors for the previous trial's stimulus side × contrast, choice,
   feedback and their interaction, entered as fixed per-trial covariates in the pre-stimulus window; then recompute
   J0 against pseudo-sessions with the same covariates (the pseudo-sessions keep the real previous-trial events,
   since these are not part of the pseudo-generated sequence). Reading: the association "survives previous-trial
   carry-over" if the adjusted J0 rank stays positive with sign-flip p < 0.05 over the 12 sequences. Blocker: the
   pool sessions (`data_pool`, A22/A23 inputs) are not on PACE, and the A23 J0 code needs a covariate hook; about a
   day's work to specify and validate.
2. **Engagement-state covariates (GLM-HMM).** Fit a 3-state GLM-HMM (Ashwood et al. 2022) to each pool session's
   choices (stimulus, bias, previous choice, win-stay), take per-trial posterior state probabilities, and add them as
   covariates to J0 as in item 1. Blocker: no validated GLM-HMM implementation in the environment (`ssm` would need
   installing and checking against published fits); the posterior uses the same choices as the latent, so leakage
   between the covariate and the choice-history latent must be handled by cross-fitting across sessions.
3. **Cross-probe comparison of the session-time mode (claim 5).** In Brain-Wide Map sessions with two simultaneously
   recorded probes, fit the registered 30 s subspace separately on each probe and correlate the two slow-mode time
   courses (window means). Reading: a shared brain state predicts high correlation (above the across-session
   shuffled-pair null); probe-specific recording drift predicts correlation near the null. Blocker: needs a census of
   two-probe sessions and downloading the second probe's spikes through ONE (credentials, network), not done today.
4. **Matched pseudo-termination points (A44 follow-up).** For the slow mode's breakpoint analysis, compare the real
   task end with pseudo-termination points matched in elapsed time and trial count drawn from *other* sessions'
   termination times, rather than uniform random task times. Blocker: requires the A44 per-session window series and
   a decision on the matching rule (by elapsed time, by trial count or both), which should be made before computing.
5. **Informative session termination.** Test whether sessions end when the slow mode reaches a threshold (the
   experimenter or the mouse stops the task when engagement drops): regress session length on the slow mode's rate
   and on behavioural engagement measures across the 16 (or pool) sessions. Blocker: with 16 sessions the test has
   almost no power; it needs the pool sessions, whose slow-mode estimates are not computed.

---

## Submission record

Filled in after the specification commit. Job IDs, partition and the commit the jobs ran.

Submitted 2026-12-06 14:40 (US Eastern, PACE clock) from `~/scratch/pns_fu` on PACE ICE, a fresh checkout of commit
`a413248` (the specification commit), with `data/interim` linked to `~/scratch/pns/data/interim` (all 16 session
files md5-identical to the local copies). Partition `coc-cpu`, venv `~/scratch/venvs/pns` (numpy 2.5.5, scipy 1.18.1,
pandas 2.3.3, scikit-learn 1.9.1, the same versions as the local `pns` environment).

| Experiment | Job | ID | Resources |
|---|---|---|---|
| FU-A history encoders | `slurm/fu_history.sbatch` | 7595825 (array 0-7, 2 sessions each) | 16 cores, 48 GB, 5 h |
| FU-B loadings and P2 sensitivity | `slurm/fu_loadings.sbatch` | 7595826 (array 0-7, 2 sessions each) | 16 cores, 32 GB, 5 h |
| FU-C audit | `slurm/fu_audit.sbatch` | 7595827 | 16 cores, 16 GB, 3 h |
| FU-A and FU-B summaries | `slurm/fu_analyse.sbatch` | 7595828 (afterany on 7595825 and 7595826) | 2 cores, 30 min |

Outputs on PACE: `~/scratch/pns_fu/results_fu/{history,loadings,audit}/`; logs in `~/scratch/pns_fu/slurm/logs/`.

## Result notes

Added after the corresponding outputs, one per experiment, following the rules above. Anything not in the rules is
marked post hoc.

All jobs completed on 2026-12-06 between 14:41 and 14:47 (PACE clock) with exit code 0: FU-A tasks took 1.7 to 5.0
min, FU-B tasks 1.1 to 2.5 min, FU-C 1.1 min, the summaries 24 s. The summary files were fetched to `results_fu/` and
committed; the two large per-cell tables (`results_fu/history/plant_cells.csv`, 3 MB, and
`results_fu/loadings/part1_cells.csv`, 8.5 MB) and the per-cell JSON files stay on PACE in `~/scratch/pns_fu/results_fu/`
and are regenerated by `--analyse`.

### FU-A result note (2026-12-06, after jobs 7595825 and 7595828)

**What ran.** All 16 sessions: 8 planted shares × 3 plants (384 planted cells) and the real targets, every encoder at
both horizons and ranks 2 and 5 (rank 10 in the 10 sessions with p > 40).

**Null calibration (rule 1).** No method exceeds 0.15, so none is flagged. The rates are not all near the nominal 5%:
instantaneous RRR at 30 s, rank 5, 0.083; history-window RRR at 30 s, rank 5, 0.125; smoothed-input RRR at 30 s 0.125;
past-future CCA at 30 s 0.146 (the highest). Because the planted and null pseudo-priors are exchangeable, these are
sampling fluctuations of 48 correlated decodings, but they mean the history encoders' detections at small shares
carry a few percentage points of extra false positives.

**Detection against share (rule 2), rank 5: sessions (of 16) with majority detection.**

| Encoder | 0.05% | 0.1% | 0.2% | 0.5% | 1% | 2% | 5% | Recovery strength |
|---|---|---|---|---|---|---|---|---|
| Instantaneous RRR, 30 s | 0 | 1 | 1 | 5 | 11 | 13 | 13 | 1% |
| History-window RRR, 30 s (primary) | 0 | 0 | 1 | 8 | 10 | 12 | 16 | 0.5% |
| Smoothed-input RRR, 30 s | 2 | 1 | 1 | 6 | 11 | 13 | 16 | 1% |
| Multi-timescale RRR, 30 s | 1 | 1 | 1 | 6 | 10 | 12 | 16 | 1% |
| Past-future RRR, 30 s | 0 | 0 | 1 | 7 | 10 | 12 | 16 | 1% |
| Past-future CCA, 30 s | 0 | 0 | 1 | 5 | 10 | 11 | 16 | 1% |
| Readout control, 30 s | 0 | 0 | 1 | 6 | 10 | 12 | 14 | 1% |
| Instantaneous RRR, 0.5 s | 0 | 0 | 1 | 2 | 10 | 13 | 16 | 1% |
| PCA | 0 | 0 | 0 | 2 | 10 | 13 | 16 | 1% |
| Supervised, all units, instantaneous | 0 | 0 | 3 | 4 | 8 | 9 | 11 | 1% |
| Supervised, all units, multi-timescale | 2 | 2 | 4 | 6 | 7 | 9 | 11 | 2% |

**Primary test (rule 3): "inconclusive".** History-window RRR's recovery strength (0.5%) is one grid step below
instantaneous RRR's (1%), which meets the first criterion; but that step rests on 8 against 5 sessions at 0.5%, and
the per-session detection counts do not differ reliably: 7 sessions higher, 3 lower, 6 equal, median difference 0,
one-sided Wilcoxon p = 0.20. The second criterion fails, so the pre-specified reading is "inconclusive".

**Secondary comparisons (rule 4; nominal p values, about 24 comparisons, no multiplicity correction).**
- At rank 5 no other history encoder has a lower recovery strength than instantaneous RRR at either horizon.
  Smoothed-input RRR at 0.5 s has more detections per session (8 higher, 1 lower, p = 0.011) at the same recovery
  strength.
- At rank 2, two comparisons meet both criteria: smoothed-input RRR at 0.5 s (2% against 5%, 7 higher, 0 lower,
  p = 0.007) and past-future CCA at 0.5 s (2% against 5%, p = 0.017). At rank 10, every encoder except the readout control
  at 30 s (1%) reaches 0.5%, instantaneous RRR included, and several have more detections per session (for example past-future CCA at 30 s, 7 higher, 0 lower, p = 0.008), with
  no difference in recovery strength.
- The pattern is a small, inconsistent advantage of temporally pooled inputs, concentrated at low rank; it never
  amounts to more than one grid step (a factor of 2 to 2.5 in planted share).

**Readout control (rule 5).** Its condition is not met: smoothed-input RRR's recovery strength at 30 s, rank 5, equals
instantaneous RRR's (1%), so the rule does not attribute anything. (At rank 2 and 0.5 s, where smoothed-input RRR is
ahead, the readout control is also at 2%, which would point to readout averaging; that comparison is secondary.)

**Two qualifications found in the output.**
- *In-fold fitting costs sensitivity at large shares.* Instantaneous RRR at 30 s, fitted inside training folds with
  gaps, detects the 5% plant in 13 of 16 sessions, where A41's registered whole-session fit detected it in 16 of 16.
  FU-A's comparisons are internal (all encoders fitted the same way); its absolute numbers are not A41's.
- *The supervised "ceilings" are not ceilings.* Ridge from all units with the penalty chosen by inner
  cross-validation on about 400 trials is poorly regularised: its median corrected R² at 0.05% is −0.06 (instantaneous)
  and −2.6 (multi-timescale), and it detects the 5% plant in only 11 of 16 sessions. These two decoders are reported
  but not interpreted; A41's planted-direction reference remains the relevant upper reference.

**Real prior (rule 6): "history does not change the reading".** No encoder decodes the real prior above the
pseudo-session null at the group level. Instantaneous RRR at 30 s: median corrected R² over mice 0.007, 7 of 13 mice
positive, p = 0.50. History-window RRR at 30 s: −0.0003, 6 of 13, p = 0.73. The smallest p value among all rank-5
encoders is 0.21 (past-future RRR at 0.5 s). The 4-trial stimulus memory is not detected by any encoder either
(smallest p 0.34), so the stimulus-memory interpretation clause has nothing to qualify. The supervised decoders are
also null (p 0.25 and 0.50).

**P2-style horizon contrast (rule 7).** None is positive: instantaneous RRR median 0.022, p = 0.50; history-window RRR
−0.068, p = 0.90; smallest p 0.27 (past-future CCA). The registered P2 null is reproduced for every encoder family.

**Current side (rule 8): the sanity check passes.** Instantaneous RRR at 0.5 s, rank 5, decodes the current side in
all 13 mice (median corrected AUC 0.147, p = 0.0001), so anchor-bin decoding works. Every encoder decodes it
(p ≤ 0.029); the smoothed inputs are weakest (0.054 at 0.5 s), as expected for a fast stimulus response averaged over
8 s. The P3-style contrast (0.5 s better than 30 s) is positive for instantaneous RRR (0.063, p = 0.024), history-window
RRR (0.038, p = 0.013) and multi-timescale RRR (0.051, p = 0.011), and absent for smoothed-input RRR (−0.012, p = 0.45).

**What this means.** Giving the encoder the last 2.5 s of activity lowers the planted share needed for detection by at
most one grid step, and not reliably; the best case (0.5% planted share) is still about 2.5 times the real prior's
size (0.19% to 0.21%), and the real prior is not detected by any encoder. A42's simulated history advantage does not
transfer to these recordings as a reliable gain at the registered rank. Neither result says whether the prior is
represented. The next step, if any, would be a larger plant grid between 0.2% and 1% to resolve the one-step
difference, or PSID (deferred above).

### FU-B result note (2026-12-06, after jobs 7595826 and 7595828)

**What ran.** Part 1: 32 half-sessions × (3 unplanted fits + 7 loading types × 6 shares × 3 plants), 4,128 refits of
the registered pipeline, decoded at ranks 2, 5 and 10. Part 2: 16 sessions × 5 shares × 3 plants × 2 kinds, 480 refits.

**Null calibration (part 1, rule 1).** No method exceeds 0.15. At rank 5: 30 s RRR 0.104, 0.5 s RRR 0.042, PCA
0.062 (96 decodings each). The 30 s subspace's higher false-positive rate matters for rule 5 below.

**The loadings.** The prior's loading estimated on the other half has a median |cosine| of 0.35 with the other half's
slow mode (range 0.01 to 0.74), well above what a random direction gives for about 50 units (about 0.14). So the real
prior's estimated loading does lean towards the drift. (Descriptive, not a pre-specified readout.)

**Recovery strength (rule 2), rank 5, z-scored planted share (halves with majority detection out of 32 at
0.5% / 1% / 2%).**

| Loading | 30 s RRR | 0.5 s RRR | PCA |
|---|---|---|---|
| Random | 1% (8 / 20 / 28) | 2% (2 / 11 / 27) | 2% (4 / 9 / 26) |
| Sparse | 1% (9 / 20 / 30) | 2% (1 / 8 / 21) | 5% (1 / 4 / 14) |
| Dense | 1% (10 / 21 / 30) | 2% (1 / 12 / 27) | 2% (0 / 7 / 24) |
| Prior-estimated | 1% (11 / 21 / 30) | 1% (2 / 16 / 28) | 2% (5 / 11 / 23) |
| Slow-aligned | 1% (7 / 23 / 29) | 2% (0 / 9 / 22) | 2% (0 / 3 / 17) |
| Slow-orthogonal | 1% (8 / 21 / 31) | 2% (3 / 14 / 27) | 2% (2 / 7 / 28) |
| Subspace-orthogonal | 1% (9 / 20 / 27) | 2% (5 / 11 / 27) | 2% (3 / 11 / 26) |

In budget-V units the 30 s recovery strength is 0.72% to 0.85% of the z-scored variance for every loading type (0.83%
for the prior-estimated loading).

**Each loading against random (rule 3).** Only *sparse* loadings differ by the rule, and only for the non-30 s
subspaces: "less detectable than random" for PCA at rank 5 (5% against 2%, 2 sessions higher, 13 lower, p = 0.007),
PCA at rank 2 (never reaches half the halves, against 5%; p = 0.002) and 0.5 s RRR at rank 2 (never, against 5%;
p = 0.014). Every other loading, including the prior-estimated one, reads "no detectable difference" for every
method and rank. The slow-aligned loading has fewer detections per session than random for PCA and 0.5 s RRR at rank
5 (p = 0.003 and 0.048) without a change in recovery strength, so by the rule it is not different.

**Consistency with the real prior, realistic loading (rule 4): "consistent".** The real prior's median V (0.19%) is
below the prior-estimated loading's recovery strength for the registered 30 s subspace (0.83% in budget-V units), a
factor of about 4.4. A41's "consistent" reading does not depend on the plants having random loadings.

**Horizon specificity (rule 5): a horizon-specific advantage for 6 of 7 loading types.** In half-sessions the 30 s
subspace's recovery strength (1%) is one step below the 0.5 s subspace's (2%) with one-sided p < 0.05 for random
(p = 0.014), sparse (0.0008), dense (0.005), slow-aligned (0.0004), slow-orthogonal (0.009) and subspace-orthogonal
(0.036). For the prior-estimated loading both are at 1% (p = 0.010 on the counts, but the recovery-strength criterion
fails). Two cautions: the 30 s subspace's null exceedance is 0.104 against 0.042, which accounts for part of its
extra detections at small shares; and this differs from A41's full-session result, where the 30 s and 0.5 s
subspaces detected random plants at similar rates (0.73 against 0.67 at 1%). Half-sessions, z-scored shares and refits
of the slow mode on fewer bins all differ from A41, and which of these produces the difference was not tested.

**Part 2: P2 detects a planted horizon difference from the smallest share tested (rules).** The construction check
passes (median autocorrelation at 60 bins 0.75 for slow plants, 0.035 for fast ones).

| Raw planted share | 0.5% | 1% | 2% | 5% | 10% |
|---|---|---|---|---|---|
| Slow plant: median P2 over mice (mice positive of 13; p) | 0.26 (10; 0.002) | 0.21 (13; 0.0001) | 0.11 (10; 0.013) | 0.054 (9; 0.024) | 0.036 (9; 0.013) |
| Fast plant: median P2 (mice positive; p) | −0.02 (5; 0.68) | −0.11 (5; 0.61) | −0.55 (0; 1.0) | −0.90 (0; 1.0) | −0.93 (0; 1.0) |
| Slow minus fast: median (mice positive; p) | 0.20 (11; 0.016) | 0.55 (11; 0.0006) | 0.72 (13; 0.0001) | 0.92 (13; 0.0001) | 0.95 (13; 0.0001) |

Readings: "P2 detects a planted horizon advantage" from 0.5%, and "P2 distinguishes slow from fast" from 0.5%, the
smallest share tested. Two things shape these numbers. The slow plant's P2 shrinks as the share grows, because both
subspaces capture a large plant and the difference saturates. And much of the discrimination comes from the fast
plant, which the 30 s subspace loses (P2 down to −0.93), not from a 30 s gain for the slow one.

**What this means.** The registered P2 contrast is not insensitive by construction: a prior-like latent of 0.5% planted
share along a random loading produces a significant positive P2 across the 13 mice. The real prior is about 2.5 times
smaller than that share (0.19% to 0.21%), and A41 and FU-A show it is below what the subspaces detect at all, so P2's
null stays uninformative about the prior's representation. A41's addendum suggested that "P2's horizon contrast might
have been null even for a strong prior"; for slow, random-loading plants of 0.5% to 10% this is not borne out. Nothing
here is evidence about whether the real prior is represented.

### FU-C result note (2026-12-06, after job 7595827)

**What ran.** 1,512 two-latent models (RRR and CCA) on the 61-point grid with boundary searches; 12 finite-sample
models × 3 sample sizes × 10 seeds; both multi-horizon constructions, exact and at three sample sizes.

**Boundary shifts and their attribution (models with |exact − rule| ≥ 0.1 log10 units).** In every such model the
exact boundary lies *below* the rule's (z is recovered at a smaller variance ratio than the rule predicts); the rule
is never too optimistic in these three families. 668 of the 1,512 models have no finite exact boundary on the grid
(z recovered nowhere or everywhere between ratios 10⁻⁴ and 10²) and are outside this comparison.

| Family | Method | Models shifted | Median / largest shift (log10) | Orthogonalising restores the rule | Decorrelating restores it | Neither alone |
|---|---|---|---|---|---|---|
| Overlap | RRR | 108 of 324 | −0.10 / −1.11 | 108 | 0 | 0 |
| Overlap | CCA | 104 of 324 | −0.20 / −1.37 | 104 | 0 | 0 |
| Correlated | RRR | 52 of 324 | −0.05 / −0.47 | 0 | 52 | 0 |
| Correlated | CCA | 46 of 324 | −0.07 / −0.66 | 0 | 46 | 0 |
| Both | RRR | 37 of 108 | −0.25 / −0.70 | 21 | 17 | 4 |
| Both | CCA | 18 of 108 | −0.52 / −1.31 | 8 | 0 | 10 |

(In the "both" family a model can be restored by either twin, so the columns overlap.) Non-monotone exact recovery
(more than one crossing) occurs in 212 RRR and 132 CCA correlated models, and in 44 and 19 "both" models, and never
with overlap alone.

**Classification of the disagreeing grid points (rules).**

| Family | Method | Agree | Rule too pessimistic (genuine mixing) | Inherited via the nuisance | Metric artefact |
|---|---|---|---|---|---|
| Overlap | RRR | 19,187 | 256 | 229 | 92 |
| Overlap | CCA | 18,969 | 277 | 426 | 92 |
| Correlated | RRR | 11,892 | 616 | 2,940 | 4,316 |
| Correlated | CCA | 11,870 | 638 | 2,940 | 4,316 |
| Both | RRR | 3,006 | 284 | 1,874 | 1,424 |
| Both | CCA | 2,980 | 246 | 1,938 | 1,424 |

No grid point is "rule optimistic about an absent latent" or a "population-objective failure the rule misses".

**Finite samples.** The 12 sampled models all came from the overlap family at cosine 0.75 (the correlated models that
passed the boundary filter had several crossings and were excluded by the single-crossing criterion). In all 12 the
median learned encoder recovers z at N = 8,000 (median normalised recovery 0.57 to 0.66; population value 0.58 to
0.59), so none is a finite-sample failure at session size; the spiked-model reference 2p/λ is 19 to 126 samples, far
below 2,000. At the midpoints used, 8 of the 12 are "rule too pessimistic" points and 4 are "inherited via the
nuisance" (checked post hoc with the same classification function).

**Multi-horizon positive control: "verified" for both constructions.** Exact normalised recovery of z is below 10⁻²⁷
for the single-horizon rank-1 encoders at 1 and 16 steps and 1.00 for the summed objective, in both the narrow (summed
margin 5%) and the wide construction (40%). Solved parameters: narrow, z time constant 26 and variance 1.65, fast
nuisance 6.5 and 2.03, slow nuisance 1,785 and 1.13; wide, z 40 and 1.62, fast nuisance 4.3 and 2.28, slow nuisance
1,485 and 1.00. In finite samples the summed objective recovers z at every size tested (median 0.90 at N = 10⁴ to
0.99 at 10⁶ in the narrow case). Descriptive and not anticipated: in the wide construction at N = 10⁴ the learned
single-horizon encoder at 16 steps also recovers z (median 0.86), because the very slow nuisance has too few
effective samples to be estimated; it loses z as N grows (0.39 at 10⁵, 0.15 at 10⁶).

**What this means.** In these two-latent families the scalar rule fails in one direction only: it is too pessimistic.
The shift is caused entirely by loading overlap in the overlap family and entirely by latent correlation in the
correlated family (each restored by its twin in every shifted model); when both are present, each alone restores it in
most models and both are needed in a minority (4 RRR, 10 CCA). Most disagreeing points are not genuine mixing toward
z: with correlated latents, 92% (RRR) are either metric artefacts (high normalised recovery, absolute R² below 0.05) or
inherited from the nuisance's own direction; with overlap alone, genuine mixing is the largest class (44% for RRR).
Population-objective failures that the rule misses do not occur here; the rule's optimistic failure in A39 (the
rotating loading) is outside these families. Finite samples did not create failures at session size in the models
sampled. The multi-horizon advantage that A38 found rare exists exactly where the derivation says, with a fast and a
slow nuisance of unequal variances, and survives finite samples. None of this is new mathematics; it locates the
project's rule failures in the covariance structure.

### FU-D

Not run, as specified. Each item is deferred for the reason given in its specification (data not on PACE, a
validated GLM-HMM, a two-probe census and download, or a matching rule still to be decided).

## Correction (2026-12-06, evening; added by the coordinating session after a review of the course report)

The FU-A and FU-B result notes say the real prior is "about 2.5 times" smaller than a 0.5% planted share. That compares
a raw planted share with the prior-associated variance in budget units, which mixes scales (the same error the
METHODS_STUDY reproducibility addendum flags for A41). On the planted-share scale the prior-associated variance is about
0.125% to 0.140% (course_report/figures/MANIFEST.md), so 0.5% is about 3.5 to 4 times it. No reading changes. The
notes above are left as written.

---

# Second round (specified 2026-12-06, evening, before any second-round run)

Requested by the coordinating session after the first round's results. Same discipline: everything below was written
and committed before any of these runs started. Local smoke checks only touched code paths (one planted half-session
decode with a duplicated pseudo target, the pool file layout), and only output keys were inspected. Four experiments:

- **FU-A2, finer history-encoder grid.** Resolve FU-A's one-step difference between the history-window and the
  instantaneous encoder with a finer share grid and three times as many plants.
- **FU-B2, the half-session horizon advantage.** Find out why half-sessions showed a 30 s advantage (FU-B) that A41's
  full sessions did not: session length, the share definition, or the 30 s subspace's higher false-positive rate.
- **FU-PSID, preferential subspace identification.** The authors' implementation, unsupervised and supervised, on
  the 16 sessions, after validation on simulated data.
- **FU-D1, previous-trial covariates.** Does the history association (claim 8b) survive adjustment for the previous
  trial's events?

A *plant-level detection count* below is, for one session, the number of individual plants (over all positive shares)
whose decoding exceeds the null 95th percentile. It uses every plant, where FU-A's count used only the per-share
majority, so it is more sensitive. *Null-rate matching* means: for each method separately, the threshold on the per-cell
null p value (1 + number of null scores at or above the real score, over 51) is lowered to the largest attainable value
at which the share-0 decodings exceed it at most 5% of the time; detection is then recomputed with that threshold. This
removes differences between methods' false-positive rates (FU-A and FU-B saw 4% to 15%).

## FU-A2: finer planted-share grid for the history encoders

**Design.** Identical to FU-A: same script functions (`scripts/75_fu_history.py`, driven by
`scripts/78_fu_history_fine.py`), folds, encoders, decoders and FU-A's alpha tables. Only the grid changes:
- planted shares 0, 0.1%, 0.2%, 0.3%, 0.5%, 0.7% and 1% of the total square-root-count variance;
- 9 plants per share: A41's seeding extended, so plants 0 to 2 are FU-A's and A41's plants and 3 to 8 are new;
- majority detection in a session = at least 5 of 9 plants;
- recovery strength = smallest share with majority detection in at least 8 of 16 sessions.
No real-target decoding (FU-A did it). FU-A2 is not independent of FU-A: it shares 3 of 9 plants and 4 of 6 shares. It
refines FU-A's estimate rather than replicating it.

**Rules.**
1. Null calibration: share-0 exceedance over 144 decodings (16 sessions × 9 plant latents) above 0.15 flags a method
   as miscalibrated.
2. **Primary**: history-window RRR against instantaneous RRR, 30 s, rank 5. Per session, the plant-level detection
   count over the 6 positive shares (0 to 54); one-sided Wilcoxon signed-rank (history minus instantaneous).
   - "History lowers the share needed" if the history encoder's recovery strength is at least one step lower on the
     fine grid **and** p < 0.05.
   - "History does not help" if it is not lower **and** p ≥ 0.05.
   - "Inconclusive" otherwise.
3. Secondary: the same rule after null-rate matching (the "matched reading"). If the primary reading is "lowers" and
   the matched reading is not, the advantage is attributed to the history encoder's higher false-positive rate.
4. Secondary: every other encoder against instantaneous RRR at the same horizon and rank, same rule (nominal p values).

## FU-B2: why half-sessions showed a 30 s advantage and full sessions did not

**Design** (`scripts/79_fu_b2_horizon.py`). The registered pipeline (`fit_session_fast`) is refitted on every planted
copy, and the plant is decoded from the 30 s and 0.5 s RRR subspaces and PCA (rank 5) with the registered decoder,
against A41's 50 pseudo-priors. Three planting conditions:
- *full_raw*: full sessions, A41's planting (Gaussian loading in square-root-count coordinates, share of the raw
  variance). Plants 0 to 2 are A41's exactly (checked in the smoke test: same pseudo-priors and loadings).
- *full_z*: full sessions, FU-B's planting (Gaussian loading in z-scored coordinates, share of the z-scored variance).
- *half_z*: each registered half-session separately, FU-B's planting (new random loadings).

6 plants per share (pseudo-priors from A41's seeding extended to plants 0 to 5); shares 0, 0.2%, 0.5%, 1%, 2% and 5%.
Majority = at least 4 of 6 plants; recovery strength = majority in at least half of the units (8 of 16 sessions, or 16
of 32 halves).

**Rules.**
1. Per condition, "horizon-specific advantage" if the 30 s subspace's recovery strength is at least one grid step
   below the 0.5 s subspace's **and** a one-sided Wilcoxon on the per-session plant-level detection counts (30 s
   minus 0.5 s; halves summed within session) has p < 0.05. Computed with the standard thresholds and again after
   null-rate matching.
2. Attribution, fixed now:
   - advantage in half_z but not in full_z: "session length (halving) is necessary for the advantage";
   - advantage in full_z but not in full_raw: "the share definition and loading coordinates produce it";
   - advantage under standard thresholds but not after matching, in any condition: "the null-rate difference
     accounts for it in that condition";
   - advantage in all three: "A41's no-advantage reading does not reproduce with 6 plants and the plant-level
     statistic";
   - advantage in none: "FU-B's half-session result does not reproduce".
   Several readings can hold at once; all that hold are reported.
3. Reproduction check: for full_raw plants 0 to 2 at 0.5%, 1%, 2% and 5%, the exceedance decisions of the 30 s
   subspace must agree with A41's `plant_cells.csv` in at least 95% of cells. If not, comparisons with A41 are not read.

## FU-PSID: preferential subspace identification

**Implementation.** The `PSID` package (Sani, Pesaran and Shanechi 2021), version 1.2.6 from PyPI, is installed into a
private directory of the PACE checkout (`.pylib/`, 50 KB, `--no-deps`; its dependencies are already in the venv).
Script `scripts/80_fu_psid.py`. Filtered states x(t|t) come from a vectorised steady-state Kalman filter of the
identified model, which is checked against PSID's own filter (V0). PSID's workspace-reuse option is **not** used
across targets: it decides reuse by sample counts and the first sample only, so it would silently reuse one target's
projections for another (the pseudo-priors all start at 0.5).

**Validation on simulated linear dynamical systems (part `validate`), all fixed now.**
- *V0*: the vectorised filter equals PSID's `LSSM.kalman` (largest absolute difference of filtered states below 1e-6).
- *V1, identification*: three AR(1) latents (time constants 5, 20 and 200 bins, unit variances), 30 units,
  orthonormal loadings, unit noise, 8,000 bins; unsupervised PSID with 3 states and 5 block rows. Pass if, over 5
  seeds, the median of the largest error of the sorted identified eigenvalues of A is at most 0.05.
- *V2, prioritisation*: a weak z (variance 0.05, time constant 50) with a strong slow nuisance (variance 2, time
  constant 500), 30 units, 8,000 training bins and an independent 8,000-bin test trajectory. Supervised PSID (2
  states, 1 relevant): the held-out R² of a ridge decoder of z from the filtered states must reach at least 0.7 of a
  history ceiling (ridge from the stacked last 20 bins of activity) in at least 4 of 5 seeds. The unsupervised
  one-state model's R² is reported beside it.
- *V3, null behaviour*: the target is an AR(1) process (time constant 50) independent of the activity; supervised
  PSID's held-out R² must be at most 0.02 in at least 4 of 5 seeds.

**The real-data runs are read only if V0 to V3 all pass.** The session jobs depend on the validation job succeeding.

**Real-data design (part `session`).**
- FU-A's folds: protected interval, training bins outside it (as two segments), per-fold z-scoring, FU-A's
  pre-stimulus anchors.
- PSID with 5 block rows (2.5 s past and future) and 5 states (the registered rank).
- *Unsupervised PSID* (no relevant states): one fit per fold, every target decoded from the same states.
- *Supervised PSID* (1 relevant state of 5): one fit per fold **and per target column**, with the target mapped to
  bins. Every pseudo-session target therefore gets its own refit, and the null includes the overfitting of the
  supervised stage.
- Features: the 5 filtered states at the anchor (primary), and the relevant state alone (secondary, supervised only).
  The registered ridge decoder is pooled over folds.
- Targets: A41's plants 0 to 2 at shares 0, 0.2%, 0.5%, 1%, 2% and 5% (50 A41 null pseudo-priors); then the real prior
  against 200 pseudo-sessions (FU-A's null seeds, so the null draws match FU-A's).
- Fits that fail numerically are counted and reported; their folds are skipped.

**Rules.**
1. Null calibration per method (share 0, 48 decodings): above 0.15 is "miscalibrated".
2. Recovery strength: majority (at least 2 of 3 plants) in at least 8 of 16 sessions.
3. **Positive control (primary 1).** Supervised PSID (5 states) against FU-A's instantaneous RRR at 30 s, rank 5. The
   comparison uses the same plants, shares and folds: FU-A's stored cells, a deterministic computation on identical
   inputs. Per-session plant-level detection count over the 5 positive shares; one-sided Wilcoxon.
   - "More sensitive than instantaneous RRR" if the recovery strength is at least one step lower **and** p < 0.05.
   - "Not more sensitive" if neither holds.
   - "Inconclusive" otherwise.
   Unsupervised PSID gets the same comparison (secondary).
4. **Real prior (primary 2).** Per method: corrected R² per session, averaged within mouse, one-sided Wilcoxon over the
   13 mice. "Detected" if p < 0.05.
   **Interpretation fixed now:** supervised PSID is a supervised decoder with a dynamical bottleneck. A detection means
   that 2.5 s of activity history carries prior-correlated information, which past stimulus responses alone could
   supply. It is not evidence for a represented belief, nor about predictive subspaces.

## FU-D1: previous-trial events as covariates for the history association

**Feasibility.** The pool data needed (`data_pool/interim`, `meta`, `movement`; 173 MB) fit the storage budget, and the
existing A30 machinery (`pns.followups.j0_versions`) takes arbitrary covariates. So FU-D item 1 is run now. Items 2 to 5
stay deferred for the reasons given in FU-D.

**Design** (`scripts/81_fu_d1_prevtrial.py`). Every pool pair (456 pairs, 74 mice, 12 stimulus sequences), A23's seeds
and pseudo-sessions. J0 is computed on identical trials for four covariate versions:
- *unadj*: no covariates;
- *prev*: the previous trial's signed contrast (side × contrast), side, choice, feedback and choice × feedback;
- *a26*: A26's movement and arousal covariates (which already include the previous trial's log reaction time);
- *a26_prev*: both.

As in A26 and A30, the covariates enter the per-fold nuisance design that is regressed out of activity and latents
alike. The same real covariates are used for every pseudo-session latent (previous-trial events are not part of the
pseudo-generated sequence). A column is used only if finite on at least 90% of the A23 trials.

**Rules.**
1. **Primary**: version *prev*, A30's sequence-level statistic (rank of J0 against pseudo-sessions, averaged over pairs
   within mouse and over mice within sequence; one-sided exact sign-flip over the 12 sequences). "The association
   survives adjustment for previous-trial events" if p < 0.05; otherwise "does not survive".
2. Secondary: version *a26_prev*, same test; the share of the unadjusted (or A26-adjusted) sequence mean that remains.
3. **Interpretation fixed now:** the choice-history latent is built from past choices, so the previous choice is its
   most recent input. Adjusting for previous-trial events therefore removes the one-trial part of the history
   association by construction.
   - Survival means the association is carried by older history (or by more than a linear response to last-trial
     events).
   - Failure means last-trial events can account for it. That weakens a "history" reading but does not prove
     carry-over of sensory or motor responses, since the latent itself is dominated by recent trials.

## Second-round jobs (planned)

- FU-A2: 4 array tasks (4 sessions each).
- FU-B2: 4 array tasks.
- FU-PSID: 1 validation job, then 8 session tasks (2 sessions each) with `afterok` on it.
- FU-D1: 4 array tasks.
- One summary job with `afterany` on all of them.

All jobs run on `coc-cpu` with 16 cores, about 22 jobs in total, within the 50-job user cap. Outputs are summaries and
per-cell tables only (large tables gzip-compressed); no fitted models are saved. Job IDs and the storage check are
recorded below after submission.

## Second-round submission record

Submitted 2026-12-06 15:24 (PACE clock) from `~/scratch/pns_fu`, fast-forwarded to commit `998c73d` (the
second-round specification commit). Pool data uploaded to `~/scratch/pns_fu/data_pool/` (`interim`, `meta`,
`movement`: 174 MB, 930 files). PSID 1.2.6 is in `~/scratch/pns_fu/.pylib/` (50 KB). The first-round bundles were
deleted.

*Storage before submission* (`pace-quota`): scratch 275.3 of 300 GB (91.8%, flagged WARNING by the tool), 399,701 of
1,000,000 files. Of this, this project uses `~/scratch/pns` 2.2 GB and `~/scratch/pns_fu` 757 MB (including the pool
data). Nothing that is not this project's was touched.

| Experiment | Job script | Job ID | Dependency |
|---|---|---|---|
| FU-PSID validation | `slurm/fu_psid_validate.sbatch` | 7596484 | none |
| FU-A2 | `slurm/fu_history_fine.sbatch` | 7596485 (array 0-3) | none |
| FU-B2 | `slurm/fu_b2.sbatch` | 7596486 (array 0-3) | none |
| FU-PSID sessions | `slurm/fu_psid.sbatch` | 7596487 (array 0-7) | afterok 7596484 |
| FU-D1 | `slurm/fu_d1.sbatch` | 7596488 (array 0-3) | none |
| Summaries | `slurm/fu_round2_analyse.sbatch` | 7596489 | afterany on all of the above |

## Second-round result notes

### FU-A2 result note (2026-12-06, after job 7596485; summaries computed with the script's `--analyse` in a short job)

**What ran.** All 16 sessions × 7 shares × 9 plants (1,008 cells), every FU-A encoder. Each array task took 2 to 3.3 min.

**Null calibration (rule 1).** History-window RRR at 30 s 0.097, instantaneous RRR at 30 s 0.083 (144 decodings each).
The highest at rank 5 is past-future CCA at 30 s (0.125). No method is flagged.

**Sessions (of 16) with majority detection (at least 5 of 9 plants), rank 5, standard thresholds.**

| Encoder | 0.1% | 0.2% | 0.3% | 0.5% | 0.7% | 1% | Recovery strength |
|---|---|---|---|---|---|---|---|
| History-window RRR, 30 s | 0 | 1 | 3 | 5 | 8 | 11 | 0.7% |
| Instantaneous RRR, 30 s | 0 | 0 | 1 | 5 | 6 | 11 | 1% |
| Smoothed-input RRR, 30 s | 0 | 0 | 2 | 5 | 10 | 12 | 0.7% |
| Multi-timescale RRR, 30 s | 0 | 0 | 2 | 5 | 8 | 12 | 0.7% |
| Instantaneous RRR, 0.5 s | 0 | 0 | 0 | 2 | 6 | 9 | 1% |
| Smoothed-input RRR, 0.5 s | 0 | 0 | 2 | 7 | 12 | 12 | 0.7% |
| PCA | 0 | 0 | 0 | 2 | 4 | 10 | 1% |

**Primary (rule 2): "history lowers the share needed".** The history encoder's recovery strength is 0.7% against
1%, one step on the fine grid. Per session, its plant-level detection count is higher in 12 sessions, lower in 3 and
equal in 1 (median difference +3 plants of 54; one-sided Wilcoxon p = 0.0036). Both criteria hold.

**Null-rate-matched reading (rule 3): "inconclusive", so by the rule the advantage is attributed to the history
encoder's higher false-positive rate.** Matching set both encoders to the same, strictest threshold: the real score
above all 50 null scores, a per-cell p of 1/51. Under that threshold the share-0 exceedance is 0.021 (history) and
0.007 (instantaneous), and both recovery strengths are 1% (no step). The plant-level counts still favour the history
encoder (12 higher, 2 lower, p = 0.008), so the rule's verdict rests entirely on the recovery-strength criterion. The
following is a post hoc observation, not part of the rule: because the p values are discrete (steps of 1/51), the
matching could not equalise the two null rates (0.021 against 0.007). A small, consistent per-plant advantage survives
it, while the one-step difference in recovery strength does not.

**Secondary (rule 4; nominal).** At rank 5 and the same horizon, these meet both criteria against instantaneous RRR:
- at 30 s: smoothed-input RRR (0.7% against 1%, p = 0.019) and the readout control (p = 0.037);
- at 0.5 s: smoothed-input RRR (p = 0.0008), past-future RRR (p = 0.016), past-future CCA (p = 0.019) and the readout
  control (p = 0.027).

Multi-timescale RRR at 30 s is "inconclusive" (0.7%, p = 0.09). At rank 10, history-window RRR, smoothed-input RRR and
past-future CCA at 30 s meet both criteria (0.5% against 0.7%). Every advantage is one fine-grid step (a factor of
about 1.4), and the readout control matches the trained encoders. That points to temporal averaging of the input
rather than a different subspace (FU-A rule 5's logic, applied here descriptively).

**What this means.** With three times as many plants and a finer grid, temporally pooled inputs (a 5-bin window, an
8 s smoothing, or the instantaneous encoder applied to smoothed input) detect planted prior-like latents slightly more
often than the single-bin encoder: about one fine-grid step, roughly 0.7% instead of 1% planted share. Part of the
recovery-strength difference goes with the history encoder's slightly higher false-positive rate (by the
pre-specified rule, all of it). Even the best case stays 3 to 4 times above the real prior's size (0.19% to 0.21%).
FU-A's reading for the real prior, which no encoder detects, is therefore not expected to change. FU-A2 shares 3 of
its 9 plants and 4 of its 6 shares with FU-A, so it refines FU-A rather than replicating it independently.

### FU-B2 result note (2026-12-06, after job 7596486; summaries as above)

**What ran.** Full sessions with A41's planting (full_raw) and with FU-B's planting (full_z), and half-sessions with
FU-B's planting (half_z). 6 plants per share, shares 0.2% to 5%; 2,000 refits of the registered pipeline. Each task
took 1.1 to 1.8 min.

**Reproduction check (rule 3): passes.** The 30 s subspace's decisions for full_raw plants 0 to 2 at 0.5%, 1%, 2% and
5% agree with A41's stored decisions in 192 of 192 cells. So comparisons with A41 are read.

**Null rates.** Full sessions: 0.052 for all three methods (96 decodings). Half-sessions: 30 s RRR 0.073, 0.5 s RRR
0.057, PCA 0.047 (192 decodings). Matching brought each to between 0.021 and 0.047.

**Majority detection (at least 4 of 6 plants), standard thresholds: 30 s RRR / 0.5 s RRR / PCA.**

| Condition (units) | 0.5% | 1% | 2% | Recovery strength 30 s / 0.5 s / PCA | Plant-level 30 s minus 0.5 s: higher, lower, p |
|---|---|---|---|---|---|
| full_raw (16 sessions) | 5 / 0 / 0 | 12 / 12 / 11 | 15 / 14 / 14 | 1% / 1% / 1% | 11, 4, p = 0.012 |
| full_z (16 sessions) | 1 / 0 / 0 | 4 / 1 / 0 | 13 / 13 / 10 | 2% / 2% / 2% | 10, 5, p = 0.058 |
| half_z (32 halves) | 4 / 1 / 2 | 19 / 5 / 5 | 30 / 28 / 24 | 1% / 2% / 2% | 12, 3, p = 0.0027 |

**Readings (rules 1 and 2).**
- Horizon-specific advantage: full_raw no (recovery strengths equal), full_z no, half_z **yes** (one step,
  p = 0.0027).
- After null-rate matching: unchanged (half_z yes, p = 0.008; full sessions no).
- Attribution: **"session length (halving) is necessary for the advantage"**. The null-rate difference does not
  account for it. The share definition and loading coordinates do not produce it (full_z shows no advantage either).

**Post hoc observations, not tested.**
- In full sessions the 30 s subspace has more plant-level detections than the 0.5 s subspace (nominally significant
  under A41's planting). Its advantage is visible at 0.5% (5 of 16 sessions against 0), but the recovery strengths
  coincide.
- The half-session advantage comes mostly from the 0.5 s subspace and PCA doing worse in halves (5 of 32 halves at 1%
  against 12 of 16 sessions in full sessions), while the 30 s subspace does about as well (19 of 32 against 12 of 16).
  Why halving hurts the 0.5 s subspace more is not tested. A plausible but untested reason is that half the bins give a
  noisier fast subspace, while the slow plant's few blocks weigh more in a half-session's lagged covariance.
- FU-B's horizon-specificity finding is therefore specific to half-sessions. In full sessions, A41's no-advantage
  reading stands at the recovery-strength level.

### FU-PSID and FU-D1

FU-PSID: validation job 7596484 passed every pre-specified check (`results_fu/psid/validation.json`):
- V0: the vectorised filter equals PSID's own exactly (maximum difference 0).
- V1: largest eigenvalue errors 0.009 to 0.027 over the 5 seeds (median 0.018).
- V2: supervised PSID reached 1.06 to 1.23 times the 20-bin history ceiling. The unsupervised one-state model's
  R² was −0.12 to 0.00.
- V3: held-out R² for an unrelated target ranged from −0.18 to 0.007.

The real-data result notes follow once the session jobs (7596487) and FU-D1 (7596488) finish.

### FU-D1 result note (2026-12-06, after job 7596488; summary computed with `--stage analyse` in a short job)

**What ran.** All 456 pool pairs (161 sessions, 74 mice, 12 sequences), 0 errors, 0 skipped. A median of 99.8% of the
A23 trials were kept on the version-common trial set, and no previous-trial column was dropped. The 4 array tasks took
27 to 34 s each. Per-pair outputs: `results_fu/d1/sessions.tar.gz`.

**Results (sequence-level rank of J0 against pseudo-sessions: mean over 12 sequences, sequences positive, one-sided
exact sign-flip p).**

| Version | Sequence mean | Positive sequences | p | Mice positive (of 74) | Mouse-median corrected J0 |
|---|---|---|---|---|---|
| Unadjusted | +0.084 | 10 | 0.0024 | 48 | 0.017 |
| Previous-trial events | +0.071 | 10 | 0.011 | 47 | 0.009 |
| A26 movement and arousal | +0.066 | 10 | 0.0076 | 47 | 0.009 |
| A26 + previous-trial events | +0.092 | 10 | 0.0027 | 49 | 0.009 |

**Primary reading (rule 1): "the association survives adjustment for previous-trial events"** (p = 0.011). The
adjusted rank keeps 85% of the unadjusted sequence mean.

**Secondary (rule 2).** With A26's covariates as well, it also survives (p = 0.0027). Its sequence mean (+0.092) is
slightly larger than with A26 alone (+0.066). The mouse-median corrected J0 roughly halves under any adjustment (0.017
to 0.009), as in A26.

**Post hoc remark.** The unadjusted rank here (+0.084) differs from A30's all-pairs unadjusted value (+0.065) and from
A23's original (+0.097), because each analysis is computed on its own version-common trial set. The comparisons above
are within this run, on identical trials.

**What this means (by the interpretation fixed in advance).** Regressing out the previous trial's stimulus, choice and
feedback (which removes the one-trial component of the choice-history latent by construction) leaves most of the
null-relative association. It is therefore carried by history older than one trial, or by more than a linear response
to last-trial events. A pure carry-over of last-trial sensory or motor responses does not account for it. This does
not make the association mouse-specific (claim 8c) or mechanistic, and it does not exclude slow states (claim 8d).

### FU-PSID result note (2026-12-06, after jobs 7596484, 7596487 and 7596489)

**What ran.** Validation (job 7596484, 48 s) and all 16 sessions (job 7596487; tasks 7 to 74 min). Per session: 18 planted
cells and the real prior, each with 5 folds, unsupervised fits (one per fold) and supervised fits (one per fold and
target column), about 91,000 PSID fits in all. No fit raised an error. In 716 fits (about 0.8%) PSID could not solve
the steady-state Riccati equation; those were filtered with PSID's own non-steady-state Kalman filter, as the script
specifies, which is what made the large sessions slow. Outputs: `results_fu/psid/validation.json`, `summary.json`,
`cells.csv.gz`.

**Validation: all four checks pass** (see the note above). The real-data results are read.

**Null calibration (rule 1).** Share-0 exceedance 0.104 for supervised PSID (5 states and the relevant state alone)
and 0.083 for unsupervised PSID (48 decodings each). None is flagged.

**Positive control (rules 2 and 3): sessions (of 16) with majority detection (at least 2 of 3 plants).**

| Method | 0.2% | 0.5% | 1% | 2% | 5% | Recovery strength |
|---|---|---|---|---|---|---|
| Supervised PSID, 5 states | 5 | 7 | 7 | 10 | 13 | 2% |
| Supervised PSID, relevant state | 5 | 7 | 7 | 10 | 13 | 2% |
| Unsupervised PSID | 0 | 5 | 10 | 11 | 13 | 1% |
| Instantaneous RRR, 30 s (FU-A cells) | — | — | — | — | — | 1% |

Readings: supervised PSID is **"not more sensitive than instantaneous RRR"**. Its recovery strength is one step
*higher*, and the plant-level counts are 7 sessions higher and 7 lower (p = 0.27). Unsupervised PSID is **"not more
sensitive"** either (same recovery strength; 5 higher, 8 lower; p = 0.86).

Supervised PSID detects some plants at 0.2% in 5 sessions, but it never reaches 8 sessions below 2% and only 13 of 16
at 5%. Its held-out R² is strongly negative under the null: the median pseudo-target R² is about −0.7 at every share,
because each supervised refit overfits its target.

**Real prior (rule 4).**

| Method | Median corrected R² over 13 mice | Mice positive | p | Sessions above the null 95th percentile |
|---|---|---|---|---|
| Supervised PSID, 5 states | 0.46 | 9 | 0.024 | 8 of 16 |
| Supervised PSID, relevant state | 0.47 | 9 | 0.020 | 7 of 16 |
| Unsupervised PSID | 0.003 | 7 | 0.37 | 2 of 16 |

Pre-specified readings: supervised PSID **"detected"**; unsupervised PSID **"not detected"**.

**Qualifications (the first is the interpretation fixed in advance; the others are post hoc descriptions of the
same outputs).**
- *Fixed interpretation.* Supervised PSID is a supervised decoder with a dynamical bottleneck, and its Kalman states
  integrate activity over many past trials. A detection means that activity history carries information correlated
  with the real prior. Responses to past stimuli could supply that, since the prior is close to a short stimulus memory
  in this task. It is not evidence for a represented belief and says nothing about predictive subspaces.
- *The detection is relative to a badly overfitting null.* The real prior's held-out R² is positive in only 4 of 16
  sessions. Pseudo-target refits have median held-out R² between −4.3 and −0.36 per session. The large corrected
  values (0.46) are therefore differences between negative numbers: the real prior's supervised fit generalises less
  badly than pseudo-priors' fits.
- *Conflict with the positive control.* That is consistent with the real prior being partly predictable from
  activity history, but it sits uneasily with the positive control. Supervised PSID is less sensitive than
  instantaneous RRR for planted prior-like latents, and at the prior's size (0.2%) its plants' median corrected R² is
  −0.59. A plant of that size is not reliably detected, so the real-prior detection is unlikely to reflect a prior-like
  latent of that size alone. A plausible but untested reason is that the real prior, unlike a plant, is linked to the
  stimulus responses in the activity history.
- *Conflict with FU-A.* FU-A's supervised ridge decoders from all units (instantaneous and multi-timescale input) did
  not detect the real prior (p 0.25 and 0.50), and neither did its 4-trial stimulus memory target. The difference is
  that PSID's states integrate further back in time.
- *Next step.* A specified test would decode the 4-trial stimulus memory and the previous stimulus side with
  supervised PSID under the same refit null. A prior result at least as strong for those would support the
  stimulus-memory route. This is an overnight candidate.

**What this means.** PSID does not make prior-like signals easier to find than the registered encoder: unsupervised
PSID is no better and supervised PSID is worse on planted latents. Supervised PSID, refitted for every pseudo-session,
reports a group-level association with the real prior (p = 0.024). The association rests on less negative held-out R²
than its null, and the plants show this decoder is noisy. It should be treated as a lead about prior-correlated
information in activity history, not as a recovered representation.

## Second-round storage after the runs

`pace-quota` after all second-round jobs: scratch 275.4 of 300 GB (91.8%, still flagged WARNING), 403,893 files.
`~/scratch/pns_fu` is 783 MB (it was 757 MB before the runs), and `~/scratch/pns` is unchanged at 2.2 GB. Large outputs
were compressed (`cells.csv.gz`, `plant_cells.csv.gz`, `sessions.tar.gz`), no fitted models were saved, and both git
bundles were deleted. The per-cell JSON files stay on PACE for re-analysis. Nothing outside this project's directories
was touched.

## Correction to the second round (2026-12-06, late evening; added by the coordinating session at merge)

The FU-A2 note says the best case "stays 3 to 4 times above the real prior's size (0.19% to 0.21%)". That repeats the
scale mix-up corrected above: FU-A2's shares are planted shares of total square-root-count variance, on which the
prior-associated variance is about 0.125% to 0.140%, so 0.7% is about 5 to 5.6 times it (1% is about 7 to 8 times). No
reading changes. The note is left as written. None of the second-round results is used in the course report.

---

# Third round (specified 2026-12-07, before any third-round run)

Requested by the coordinating session: the two overnight experiments suggested at the end of the second round. Same
discipline as before.
- Everything below was committed before any third-round job ran.
- Local smoke checks (niced, single-threaded BLAS) touched only code paths. The checks were: the generalised ideal
  prior equals the registered Bayes prior for the IBL block law (largest difference 0); the residualised prior keeps
  about 10% of the prior's variance on simulated sessions; and one contiguous-quarter unit and one interleaved unit
  fit and decode a planted latent (output keys only).
- Units: any comparison of a planted share with the real prior uses the planted-share scale, on which the real prior
  is 0.125% to 0.140% of the total square-root-count variance (`course_report/figures/MANIFEST.md`), not the budget-V
  scale.

## FU-PSID2: what does supervised PSID's "detection" of the real prior reflect?

**Question.** In FU-PSID, supervised PSID (refitted for every pseudo-session) reported a group-level association with
the real block prior (p = 0.024), against a strongly overfitting null. The prior is close to a linear memory of past
stimulus sides in this task. Is the association specific to the prior, or is it matched or exceeded by plain memory of
past stimuli?

**Design** (`scripts/82_fu_psid2.py`). The functions of `scripts/80_fu_psid.py` are reused unchanged: FU-A's folds
and anchors, per-fold z-scoring, PSID with 5 states, 1 relevant state and 5 block rows, the vectorised Kalman filter,
and the registered ridge decoder. FU-PSID's validation therefore applies. The 16 registered sessions are used, on FU-A's
prior trials (all have a previous trial). There are four targets, each against the same 200 pseudo-sessions as
FU-PSID's real prior (FU-A's null seeds). Every pseudo target is computed from that pseudo-session's own sides, the
same way as the real target:
- *prior*: the Bayes-optimal block prior (reference; it reruns FU-PSID's analysis);
- *previous side*: the previous trial's stimulus side (+1 or −1);
- *4-trial stimulus memory*: the exponential memory of past sides with time constant 4 trials (A22's definition);
- *residualised prior*: the prior minus its least-squares fit (with intercept) on the seven exponential memories of
  past sides (time constants 1 to 64 trials), per session. This is note 15's residualisation
  (`scripts/44_task_identifiability.py`); the remaining share is about 10% of the prior's variance.

Supervised PSID is refitted for every target column, real and pseudo, in every fold. Unsupervised PSID (one fit per
fold) decodes the same targets as a secondary reference. All targets are scored as continuous (ridge R² pooled over
folds), the previous side included.

**Reported for every target and method:**
- the corrected R² (real minus the pseudo median), averaged within mouse, with a one-sided Wilcoxon over 13 mice;
- the number of sessions above the null 95th percentile;
- because the refit null overfits strongly, also the raw held-out R² (median over sessions), the number of sessions
  in which it is positive, and the median of the pseudo medians.

**Readings (primary method: supervised PSID with all 5 states), fixed now.** "Detected" means the group Wilcoxon p is
below 0.05.
- If the prior is not detected: "the FU-PSID detection of the prior does not reproduce".
- "**Specific to the prior**" if the prior is detected, neither the 4-trial memory nor the previous side is detected,
  and the prior's corrected R² exceeds the 4-trial memory's (paired one-sided Wilcoxon over mice, p < 0.05).
- "**Matched or exceeded by stimulus memory**" if the prior is detected and either:
  - the 4-trial memory or the previous side is detected with a mouse-median corrected R² at least as large as the
    prior's; or
  - the 4-trial memory is detected and the prior does not exceed it (paired p ≥ 0.05).
- Otherwise "intermediate".
- **Beyond memory.** Only a detection of the residualised prior is evidence for prior-related information beyond a
  linear memory of past sides. If it is detected: "beyond memory: residualised prior detected". If not: "no evidence
  beyond memory". The residual is about 10% of the prior's variance, so non-detection is not evidence of absence.
- Whatever the reading, none of these targets separates a represented belief from stimulus-response history in the
  activity. The pseudo-session null replaces the stimulus sides, so every real target is tied to the real stimuli and
  every pseudo target is not.

**Jobs.** `slurm/fu_psid2.sbatch`: 8 array tasks of 2 sessions each, 16 cores; then the summary job.

## FU-B3: why does halving the session help the 30 s subspace?

**Question.** In FU-B2 the 30 s subspace beat the 0.5 s subspace and PCA in half-sessions but not in full sessions.
Halving was necessary, and neither the null-rate difference nor the share definition explained it. Three candidate
mechanisms:
- (a) the number of bins (estimation noise);
- (b) the number of blocks the planted prior traverses;
- (c) the share of the slow session-time drift within the segment. A random-walk-like nuisance's within-window
  variance grows with window length (`research/predictive_relevance/`, observation E6), so shorter segments change how
  strongly the drift competes.

**Design** (`scripts/83_fu_b3_segments.py`). FU-B2's planting is used unchanged: a Gaussian loading in z-scored
coordinates, z-scored planted shares of 0, 0.2%, 0.5%, 1%, 2% and 5%, 6 plants per share, majority = at least 4 of 6,
A41's 50 null pseudo-priors, and the registered pipeline refitted on every planted copy. Detection is decoded from the
30 s and 0.5 s RRR subspaces and PCA at rank 5. Conditions (units per session):
- **C100**, the full session (1 unit). Identical loadings and plants to FU-B2's full_z.
- **C75**, the first and the last 75% (2 overlapping units).
- **C50**, the two registered halves (2 units). Identical to FU-B2's half_z.
- **C25**, the four quarters (4 units).
- **I50**, *interleaved halves* (2 units): alternating 4-minute (480-bin) chunks, one unit keeping the even chunks and
  the other the odd ones. It is implemented by marking the other chunks invalid, so no lagged pair crosses a seam (the
  chunks are longer than the longest lag). Decoded trials are those whose pre-stimulus window lies in a kept chunk.
  Each unit has half the bins but spans the whole session's drift and blocks.
- **F100s**, the full session planted with pseudo-priors whose blocks are half as long (1 unit). Block lengths are 10
  to 50 trials (scale 30); the planted latent is the ideal prior for that block law, and the null is 50 pseudo-priors
  of the same law. It uses the same loadings as C100: twice the blocks, the same bins.

**Per-unit covariates** (from the unit's unplanted registered fit):
- the valid bins and the decoded trials;
- the slow mode's share of the z-scored variance (the first column of the 30 s basis, as in A41);
- the slow mode's rank in the unit's principal components;
- the number of blocks the plants traverse (mean over the 6 plants);
- descriptively, each plant's autocorrelation at 60 bins.

**Statistics.**
- *Per condition*: FU-B2's rule for a "horizon-specific advantage" (the 30 s recovery strength at least one step
  lower than the 0.5 s one, and a one-sided Wilcoxon on per-session plant-level counts with p < 0.05), with standard
  and null-rate-matched thresholds.
- *Per unit*: Δ = plant-level detections of the 30 s subspace minus the 0.5 s subspace over the positive shares
  (30 s minus PCA is reported too).
- *Per session*: the mean Δ over the session's units in a condition.

**Reproduction check (fixed now).** C100 must agree with FU-B2's full_z, and C50 with FU-B2's half_z, in at least 95%
of exceedance decisions (same plants, loadings, shares and methods). Otherwise FU-B3 is not compared with FU-B2.

**Mechanism readings, fixed now** (each judged separately; several may hold):
- **(a) estimation noise (bins) is supported** if I50 shows the advantage, C100 does not, and F100s does not differ
  from C100 (two-sided paired Wilcoxon on session-mean Δ, p ≥ 0.05). Halving the bins without shortening the drift or
  the block sequence reproduces the effect.
- **(b) number of blocks is supported** if F100s has a smaller Δ than C100 (one-sided paired p < 0.05), I50 shows no
  advantage, and across the units of C25, C50, C75, C100 and I50, Δ falls with the number of blocks traversed
  (Spearman ρ < 0, p < 0.05).
- **(c) drift share is supported** if I50 shows no advantage, Δ grows as contiguous segments shorten (Spearman of Δ
  with the segment fraction across C25 to C100 units, ρ < 0, p < 0.05), Δ falls with the unit's slow-mode share across
  C25 to C100 and I50 units (ρ < 0, p < 0.05), and F100s does not differ from C100 (p ≥ 0.05).
- **None**: if no pattern holds, "none of the three mechanisms is supported".

Caveats fixed now:
- Shorter blocks also lower the plant's own autocorrelation at 30 s, so a smaller Δ in F100s cannot by itself separate
  (b) from the plant becoming less predictable at the 30 s horizon. The plant autocorrelations are reported.
- Bins, blocks and drift share all fall together along the contiguous series. I50 and F100s are the conditions that
  separate them.

**Jobs.** `slurm/fu_b3.sbatch`: 4 array tasks of 4 sessions each, 16 cores; then the summary job
`slurm/fu_round3_analyse.sbatch`, which also gzips large tables.

## Third-round submission record

Submitted 2026-12-07 00:15 (PACE clock) from `~/scratch/pns_fu`, fast-forwarded to `ccfd821` (the third-round
specification commit). Before fast-forwarding, two gzip files were checked and removed: they differed from the
committed ones only in their gzip headers, with identical decompressed contents.

*Storage before submission* (`pace-quota`): scratch 278.5 of 300 GB (92.8%, WARNING), 404,199 files.
`~/scratch/pns` is 2.2 GB and `~/scratch/pns_fu` 787 MB. The growth since the second round (275.4 GB) is not in this
project's directories.

| Experiment | Job script | Job ID |
|---|---|---|
| FU-PSID2 | `slurm/fu_psid2.sbatch` | 7605913 (array 0-7) |
| FU-B3 | `slurm/fu_b3.sbatch` | 7605914 (array 0-3) |
| Summaries and compression | `slurm/fu_round3_analyse.sbatch` | 7605915 (afterany on both) |

*Amendment (2026-12-07 ~00:35, before any third-round job started; scheduling only).* The cluster's CPU nodes were
fully allocated and the jobs were pending for priority. The three pending jobs were widened to the partitions
`coc-cpu,ice-cpu` with `scontrol update`, as other jobs on this account use. This changes only where the jobs may run,
not what they compute.

*Amendment (2026-12-07 ~00:55, before any third-round job started; resources only).* The jobs were still pending:
no node in either partition had 16 idle cores, though many had 6 to 12. The three pending jobs (7605913, 7605914,
7605915, all this project's) were cancelled and resubmitted at 8 cores and 24 GB per task. FU-PSID2 now runs one
session per task (16 tasks); FU-B3 keeps 4 tasks of 4 sessions. The worker count follows the allocated cores. Scripts,
seeds and analyses are unchanged; new job IDs are recorded below.

Resubmitted 2026-12-07 00:32 (PACE clock) from commit `f91b2ce`: FU-PSID2 **7606393** (array 0-15), FU-B3
**7606394** (array 0-3), summaries **7606395** (afterany on both). Five FU-PSID2 tasks started at once. The
cancelled 7605913 to 7605915 never ran.

## Corrections from the 7 December audit (added by the coordinating session)

From `reports/audit_2026-12-07.md`; the notes above are left as written.

- **FU-D1 is not interpreted.** `j0_versions` regresses the real session's previous-trial covariates out of the real
  and every pseudo-session latent alike, but they correlate only with the real latent, so only the real latent is
  reshaped. On rotated activity with no history signal (102 pairs), the adjustment raised the rank by about +0.04
  (paired difference +0.047, SE 0.021), more than half of the reported +0.071. A corrected null would residualise each
  pseudo latent on its own pseudo previous-trial events. A26's adjustment may carry a weaker version (untested).
- **FU-B2 note, post hoc bullets.** "19 of 32 against 12 of 16" compares a 1% z-share in halves with a 1% raw share in
  full sessions. Like for like (z-share), majority detection at 1% is 4 of 16 (full) against 19 of 32 (halves) for the
  30 s subspace, and the full-session 30 s recovery strength is 2% against 1% in halves. FU-B's 4.4-times figure comes
  from the more sensitive half-session setting.
- **FU-B "the prior's loading leans towards the drift".** Pseudo-prior loadings estimated the same way lean more
  (median |cos| 0.50 against 0.40); the lean is generic to estimating a loading for a block-structured target without
  removing drift.
- **FU-PSID.** Kalman states run over the whole session, so training-anchor features can carry test-block activity
  beyond the 60-bin gap; calibration under the exchangeable null is unaffected (share-0 rate 0.104).
- **Null rule.** "real > 95th percentile of 50 nulls" has a nominal per-plant rate of about 6.6%, not 5%; A41's
  planted-direction 10.4% (5 of 48) is not significantly above it (binomial p 0.22).

## Third-round result notes

All third-round jobs completed with exit code 0 on 2026-12-07 between 00:33 and 01:10 (PACE clock): FU-PSID2 7606393
(16 tasks), FU-B3 7606394 (4 tasks), summaries 7606395. Fetched summaries: `results_fu/psid2/{summary.json,
cells.csv.gz}` and `results_fu/b3/{summary.json, units_delta.csv, cells.csv.gz}`. FU-B3's per-cell JSON files were
compressed on PACE (`results_fu/b3/cell_jsons.tar.gz`, 1.4 MB) and the uncompressed copies removed.

### FU-PSID2 result note

**Pre-specified results** (supervised PSID with all 5 states unless stated; 16 sessions, 13 mice; 200 refitted
pseudo-sessions per target):

| Target | Median corrected R² over mice | Mice positive | p | Sessions above null 95th pct | Median raw R² | Sessions with raw R² > 0 | Median of pseudo medians |
|---|---|---|---|---|---|---|---|
| Prior (reference) | 0.463 | 9 | 0.024 | 8 | −0.24 | 4 | −0.70 |
| 4-trial stimulus memory | 0.593 | 12 | 0.0006 | 9 | −0.14 | 5 | −0.65 |
| Previous side | 0.173 | 10 | 0.14 | 7 | −0.14 | 5 | −0.31 |
| Residualised prior | −0.124 | 4 | 0.85 | 0 | −0.48 | 0 | −0.40 |

With the relevant state alone the pattern is the same (prior p = 0.020, memory p = 0.0017, previous side p = 0.19,
residual p = 0.85). Unsupervised PSID detects none of the four (p 0.27 to 0.37).

The prior arm gives FU-PSID's values exactly (corrected 0.4626, p 0.0239). This is a computational reproduction (same
seeds, folds and code), not an independent replication.

Paired comparisons of corrected R² over mice (supervised, 5 states):
- prior minus memory: median −0.086, 4 of 13 positive, one-sided p = 0.97;
- prior minus previous side: +0.28, 10 positive, p = 0.016;
- prior minus residual: +0.45, 11 positive, p = 0.0009.

**Pre-specified readings:**
- **"Matched or exceeded by stimulus memory".** The prior is detected, and the 4-trial memory is detected with a
  larger mouse-median corrected R² (0.593 against 0.463); the prior does not exceed it.
- **"No evidence beyond memory: residualised prior not detected"** (p = 0.85, no session above the null, raw R²
  negative in every session).

**Post hoc supplements (from the independent design review; computed after the readings).**
- *Corrected R² is not comparable across targets.* The refitted null medians differ by target (median −0.31 for the
  previous side, −0.65 to −0.70 for the prior and memory). Slow targets overfit more against drifting activity, so
  between-target comparisons of corrected R² favour slower targets. On the null-percentile scale (one minus the
  per-session null p), paired within mouse, the mouse-median percentiles are prior 0.93, memory 0.97, previous side
  0.84 and residual 0.44.
  - Prior minus memory: median −0.022, 2 mice higher and 7 lower, two-sided p = 0.055.
  - Prior minus previous side: +0.005, 7 higher and 5 lower, p = 0.87.
  So the prior's apparent advantage over the previous side on corrected R² does not survive the percentile scale,
  while memory stays at least as strong as the prior.
- *Raw held-out R² is negative in most sessions for every target.* Sessions with raw R² above 0: prior 4, memory 5,
  previous side 5, residual 0 (relevant state alone: 5, 6, 6, 0). Every "detection" is a less negative R² than the
  refitted pseudo targets reach.
- *Power of the residual arm.* The residualised prior carries about 10% of the prior's variance, on the order of 0.01%
  planted share on the planted-share scale. That is below where even A41's planted-direction reference detects plants
  (0.05%), and supervised PSID's own null exceedance is 10.4%. Its non-detection carries almost no information about
  belief-specific content.

**What this means.** Supervised PSID's association with the real prior is matched or exceeded by a plain 4-trial
memory of past stimuli, and nothing is detected beyond that memory. The FU-PSID "detection" is therefore best read as
activity history carrying stimulus-memory information (which includes past stimulus responses), not as evidence for a
represented block belief. The residual test has almost no power, so the question of belief-specific content stays
open (claim 9).

### FU-B3 result note

**Reproduction check: passes.** C100 agrees with FU-B2's full_z in 1,728 of 1,728 decisions, and C50 with FU-B2's
half_z in 3,456 of 3,456.

**Null rates** (share 0): from 0.047 to 0.083 across conditions and methods (the 30 s subspace's are the highest in the
segment conditions: C25 0.081, C50 0.073, C75 0.068, I50 0.068, F100s 0.083).

**Per-condition readings (FU-B2's rule).**

| Condition | Units | Recovery strength 30 s / 0.5 s / PCA | Plant-level 30 s minus 0.5 s: sessions higher, lower, p | Advantage (standard / matched) | Median session Δ |
|---|---|---|---|---|---|
| C100 full | 16 | 2% / 2% / 2% | 10, 5, 0.059 | no / no | +2.0 |
| C75 | 32 | 1% / 2% / 2% | 13, 2, 0.0013 | yes / yes | +3.5 |
| C50 halves | 32 | 1% / 2% / 2% | 12, 3, 0.0027 | yes / yes | +3.75 |
| C25 quarters | 64 | 2% / 2% / 2% | 14, 2, 0.0019 | no / no | +1.75 |
| I50 interleaved | 32 | 2% / 2% / 2% | 11, 2, 0.016 | no / no | +2.75 |
| F100s short blocks | 16 | 2% / 2% / 2% | 5, 9, 0.91 | no / no | −2.0 |

Other pre-specified statistics:
- F100s against C100: median session Δ difference −2.5; two-sided p = 0.0057, one-sided (smaller) p = 0.0029.
- Unit-level Spearman correlations of Δ (C25 to C100 and I50 units):
  - with segment fraction (contiguous only): ρ = +0.09, p = 0.26;
  - with log bins: ρ = +0.16, p = 0.037;
  - with blocks traversed: ρ = +0.07, p = 0.37;
  - with slow-mode share: ρ = −0.002, p = 0.98.

**Mechanism readings (pre-specified): none of the three mechanisms is supported.**
- (a) fails: the interleaved halves show no advantage.
- (b) fails: F100s does have a smaller Δ, but Δ does not fall with the number of blocks traversed (ρ = +0.07).
- (c) fails: Δ does not grow as segments shorten and does not track the slow-mode share.

The advantage appears at 75% and 50% but not at 25% or 100%, so it is non-monotone in segment length.

**Descriptives** (unit medians): valid bins 7,978 (C100), 5,984 (C75), 3,959 (C50), 1,995 (C25), 4,037 (I50); blocks
traversed 15.4, 12.4, 8.3, 4.7, 12.3 (F100s 28.4); slow-mode share 0.120, 0.099, 0.075, 0.053, 0.119; slow mode's rank
among principal components 1, 1, 2, 3, 1. Plant autocorrelation at 60 bins: median 0.76 (IBL blocks), 0.49 (short
blocks).

**Post hoc supplements (from the independent design review; computed after the readings).**
- *Each subspace separately* (plant-level detections per unit, out of 30, mean over units):

  | Condition | 30 s | 0.5 s | PCA |
  |---|---|---|---|
  | C100 | 14.8 | 12.8 | 12.1 |
  | C75 | 18.2 | 14.9 | 13.2 |
  | C50 | 18.1 | 14.8 | 13.5 |
  | C25 | 15.9 | 14.0 | 12.7 |
  | I50 | 14.1 | 12.1 | 11.9 |
  | F100s | 12.5 | 13.9 | 13.8 |

  On a like-for-like z-share scale, the half-session advantage comes mainly from the 30 s subspace *gaining* in 75% and
  50% segments, while the 0.5 s subspace and PCA change less. This corrects the FU-B2 note's post hoc wording, which
  compared a z-share in halves with a raw share in full sessions (see the audit correction above).
- *Per-session slopes* (the unit-level Spearman tests are anti-conservative, because units are nested and overlapping).
  Slopes of Δ over each session's own units, with sign tests over 16 sessions:
  - segment fraction: 11 positive, 5 negative, p = 0.21;
  - log bins: 11 positive, 5 negative, p = 0.21;
  - blocks: 10 positive, 6 negative, p = 0.45;
  - slow-mode share: 10 positive, 6 negative, p = 0.45.

  None is consistent across sessions. The nominal unit-level association with log bins (p = 0.037) does not hold at
  the session level. Per-subspace slopes on log bins are inconsistent too (30 s: 10 of 16 positive; 0.5 s: 7 of 16;
  PCA: 8 of 16).
- *The short-block condition changes more than the block count.* It roughly doubles the number of independent blocks
  (the plant's effective sample size) and lowers the plant's autocorrelation at 60 bins (0.49 against 0.76). The
  smaller Δ in F100s, driven by the 30 s subspace losing sensitivity (12.5 against 14.8 detections) while the 0.5 s
  subspace and PCA gain, fits the 30 s subspace favouring slow plants. It does not isolate the block count.

**What this means.** The three candidate mechanisms do not explain the half-session advantage as specified. Halving
the bins without shortening the drift or the block sequence (I50) does not reproduce it, and neither the number of
blocks nor the segment's drift share tracks it. The advantage is a modest, non-monotone gain of the 30 s subspace at
intermediate segment lengths (75% and 50%), absent in full sessions and quarters. The one clear effect is that faster
plants favour the 0.5 s subspace (F100s), as expected from predictability at the horizon. FU-B's half-session horizon
advantage should therefore be treated as a setting-specific observation without an identified mechanism.

## Third-round storage after the runs

`pace-quota` after all third-round jobs: scratch 278.6 of 300 GB (92.9%, WARNING), 405,315 files (278.5 GB before
submission). `~/scratch/pns_fu` is 790 MB (787 MB before) and `~/scratch/pns` 2.2 GB. No models were saved. Per-cell
outputs are compressed, and FU-B3's uncompressed cell files were removed after compression. Nothing outside this
project's directories was touched.
