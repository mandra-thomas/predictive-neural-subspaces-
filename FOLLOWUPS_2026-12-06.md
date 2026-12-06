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
