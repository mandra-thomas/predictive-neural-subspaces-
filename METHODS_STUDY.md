# Methods study: when does predictive representation learning recover a weak, relevant latent?

Started 2026-12-06 (overnight), at the author's request, after A35. This is a methodological simulation study. It is
kept apart from the empirical pipeline (`AMENDMENTS.md`, A1 to A35) and none of it is evidence about the IBL
hypotheses. Everything here is exploratory. Specifications below were committed before the corresponding runs;
amendments made later are dated and say why. Code: `src/pns/predsim.py` (shared model, population objectives,
metrics), scripts `64` to `72`; results in `results_sim/`.

## Common framework (all of A36 to A43)

**Generative model.** K latent processes s_t (relevant ones and nuisance ones) follow a stable linear dynamical
system s_{t+1} = A s_t + eta_t, Cov(eta) = Q. Observations are x_t = L s_t + eps_t with white noise of variance
sigma_eps^2 per unit, in p units. Unless stated otherwise A is diagonal with entries exp(-1/tau_i), Q is set so each
latent has its stated marginal variance, and the loading columns have unit norm. A process is "relevant" by
designation, not by any property the learner can see.

**Exact population quantities.** For stationary models every lagged covariance is exact:
Sigma_s solves the discrete Lyapunov equation, E[s_t s_{t+h}^T] = Sigma_s (A^h)^T,
C(h) = E[x_t x_{t+h}^T] = L Sigma_s (A^h)^T L^T for h >= 1, C(0) = L Sigma_s L^T + sigma_eps^2 I,
E[x_t s_t^T] = L Sigma_s. Extra observed channels (a nuisance proxy, a task label) are rows appended to L with their
own noise, so their covariances follow from the same formula. For nonstationary models (A39) there is no stationary
covariance; the estimand is the *expected windowed covariance*: the mean, over independent windows of the stated
length, of the window's mean-removed empirical covariances (Monte Carlo, at least 200 windows).

**Methods** (each returns an encoder W, p x k; all objective matrices are written in input space with
C_l = C(0) + lambda I, lambda = lambda_frac tr C(0) / p):
- *RRR(h)*: span of C_l^{-1/2} U_k, U_k the top-k eigenvectors of G_h = C_l^{-1/2} C(h) C(h)^T C_l^{-1/2}
  (identical span to ridge reduced-rank regression of x_{t+h} on x_t with identity output weighting).
- *CCA(h)*: whitened on both sides (output side also ridge-regularised); *partial whitening(beta)*: output weighting
  C_l^{-beta}, beta = 0 is RRR and beta = 1 is CCA.
- *PCA*: top-k eigenvectors of C(0); *PCA->RRR*: RRR restricted to the top-m principal subspace (m = 10).
- *Multi-horizon* (A38): G = sum_h w_h G_h (one shared encoder, separate linear heads per horizon).
- *Nuisance-aware* (A40): residualised observations, conditional (partial) prediction given a proxy, innovations
  input, first differences, supervised multi-task. Defined in A40.

**Metrics** (for an encoder W; computed for every latent j):
- *Recovery* of latent j: the R^2 of s_j from W^T x (population covariances), divided by the R^2 of s_j from all of x.
  This is "normalised recovery", in [0, 1]. Methods that use extra channels are normalised by the same x-only ceiling,
  so they can exceed 1.
- *Chance*: the same quantity for random k-dimensional subspaces (Gaussian W, 200 draws); its mean and 95th
  percentile are reported for every p and k.
- *Recovered* means normalised recovery >= 0.5 and above the chance 95th percentile.
- *Predictive performance* at horizon h: tr(C(h)^T W (W^T C(0) W)^-1 W^T C(h)) / tr(C(h)^T C(0)^-1 C(h)), the share of
  the full-rank linearly predictable variance captured.
- *Finite-sample versions* (A37 and finite-sample spot checks):
  - the population metric of the *learned* W (representation quality on an infinite test set);
  - *test-trajectory recovery*: a linear readout of s_j from W^T x fitted on the training trajectories and scored on
    independent test trajectories, normalised as above;
  - *in-sample recovery*: readout fitted and scored on the training data, reported only to show its inflation;
  - *distance to the population optimum*: 1 - ||P_W P_W*||_F^2 / k (Euclidean projectors).

**Analytic rule** being tested (A35). For independent latents with orthogonal unit loadings and white noise, each
latent contributes one eigenvalue to the objective matrix:
- RRR: (sigma_i^2 rho_i^h)^2 / (sigma_i^2 + sigma_eps^2 + lambda);
- CCA: sigma_i^2 rho_i^h / (sigma_i^2 + sigma_eps^2 + lambda);
- PCA: sigma_i^2 + sigma_eps^2.

Here rho_i = exp(-1/tau_i). The rule predicts recovery when the relevant latent's eigenvalue ranks within the top k
of the K latent eigenvalues. In A35 the rule's lambda and noise were omitted; the objective-specific version above is
the one tested now.

**Seeds.** Development and smoke tests use seeds >= 10,000; evaluation uses seeds 0 to 19 (independent). Test
trajectories are always simulated independently of training trajectories, never as a second half of one trajectory.

**Validation gates** (run before any sweep; written to `results_sim/gates.json`; a failing gate stops the dependent
sweep and is reported):
- G1: analytic C(0) and C(h) agree with Monte Carlo estimates from 20 independent trajectories of 50,000 steps (max
  relative Frobenius error below 3%), for a diagonal, a coupled and a correlated-noise model.
- G2: in the orthogonal independent case, the numerically computed eigenvalues of each objective matrix equal the
  analytic rule's values (relative error below 1e-6), with ridge and noise included.
- G3: population recovery from Monte Carlo covariances (T = 10^6) agrees with the exact value to 0.02.
- G4: random-subspace chance levels are computed and stored for every p and k used.

## A36: population phase diagrams, and the analytic rule against exact population solutions

**Question.** Where, in the space of variance ratio, persistence, horizon, rank, noise, dimension, number of nuisance
processes and ridge, does each objective's population optimum recover the relevant latent? Where does the simplified
eigenvalue rule disagree with the exact population solution, and why?

**Design** (`scripts/64_a36_phase.py`, population only, exact). One relevant latent and n_d nuisance latents.
Factorial grid:
- relevant time constant: 2, 5, 20, 80 or 320 steps;
- horizon: 1, 2, 4, 8, 16, 32, 64 or 128;
- rank k: 1, 2 or 4;
- nuisances n_d: 1 (time constant 500) or 3 (time constants 50, 300, 2000);
- total nuisance variance 2, split equally;
- noise variance: 0.25, 1 or 4;
- p: 20 or 100;
- lambda_frac: 0, 0.01 or 1;
- loading cosine between the relevant and the first nuisance loading: 0 or 0.5 (the others random).

Methods: RRR, CCA, PCA. For every cell, the exact *boundary variance ratio* (the relevant-to-total-nuisance ratio at
which normalised recovery crosses 0.5) is found by bisection on a log scale between 1e-6 and 1e4. That puts the
resolution at the boundary. The rule's predicted boundary is computed from its formula; with k > 1 or several
nuisances it ranks the K latent eigenvalues. Phase diagrams are drawn as boundary ratio against horizon and
persistence.

**Estimands.** Exact log10 boundary ratio, per method and cell; rule log10 boundary ratio; their difference.

**Expected.**
- *Orthogonal, single nuisance:* the rule's boundary equals the exact one (G2 makes this nearly certain).
- *Disagreement:* arises with non-orthogonal loadings, and when k > 1 with mixed eigenvectors.
- *Noise and ridge:* move both boundaries, but the rule must track them.

Alternatives: the exact boundary deviates even in the orthogonal case. That would point to an error in the rule's
derivation, to be found before any finite-sample explanation is invoked.

**Reported.**
- The distribution of (exact - rule) per factor level.
- Cells where they differ by more than 0.1 log10 units, with the mechanism for each class of discrepancy (checked by
  computing the exact eigenvectors).
- Nuisance recovery at the boundary.

## A37: finite-sample failure versus objective-level failure

**Question.** When a weak relevant latent is not recovered, is that because the population objective ignores it, or
because the estimate has not converged? Does more data help, and is effective sample size the better predictor?

**Design** (`scripts/65_a37_learning.py`). Base model: p = 60, noise variance 1, one nuisance (time constant 500,
variance 2), relevant time constant 20, horizon 4, lambda_frac 1e-3, RRR. Four designated cases, fixed before running
by their population behaviour:
1. *Population recovers, estimation may fail:* rank 2, variance ratio 0.01 (rank 2 spans both latents in the
   population).
2. *Population ignores:* rank 1, ratio 0.1, below the exact rank-1 boundary.
3. *Rank needed:* ratio 0.05. Rank 1 fails and rank 2 recovers in the population (both reported).
4. *More data converges to an objective that ignores it:* rank 1, ratio at 0.5 times the exact boundary.

Each case is run over the total number of samples N (250, 500, 1k, 2k, 5k, 10k, 20k, 50k, 100k and 200k), split into
m = 1, 4, 16 or 64 independent trajectories of equal length. Twenty evaluation seeds and one test set of 4
independent trajectories of 50,000 steps are used.

One-at-a-time sweeps at every N (m = 1):
- p: 20, 60, 200;
- k: 1, 2, 4;
- relevant time constant: 5, 20, 80 (changes the autocorrelation);
- lambda_frac: 1e-4, 1e-2, 1.

**Metrics.** All finite-sample metrics of the framework, plus the population optimum's own values.

**Effective sample size.** N_eff = N (1 - rho_z^2) / (1 + rho_z^2) for the relevant latent; for m trajectories of
length n the same formula holds per trajectory (trajectory boundaries add no correlation). Pre-specified comparison:
logistic regression of "recovered" (population metric of the learned W) on log10 N, against on log10 N_eff, pooling
the relevant-time-constant sweep. The predictor with the lower deviance "explains recovery better". If both deviances
are within 2%, neither is preferred.

**Expected.**
- Case 1: recovery rises with N to its population value.
- Case 2: recovery stays low at every N and may fall with N.
- Case 3: the rank-2 curve rises; the rank-1 curve does not.
- Case 4: recovery *falls* with N, as the estimate converges to the nuisance-dominated optimum (chance-level
  recovery at small N is above zero).
- Several short trajectories match one long one at equal N, because the processes are stationary and trajectories
  are independent.
- N_eff is the better predictor.

Alternative: trajectory number matters at fixed N when time constants are long relative to the trajectory length,
because the window-mean removal absorbs slow variance.

## A38: multi-horizon predictive learning

**Question.** Does predicting several horizons at once recover relevant latents that single-horizon prediction
misses, or does it accumulate predictable nuisance?

**Analytic baseline (derived before the run).**
- Single nuisance, orthogonal loadings: under any nonnegative weighting the relevant-to-nuisance eigenvalue ratio is
  a weighted mean of the single-horizon ratios. It can never beat the best single horizon.
- Several nuisances: the relevant latent must outrank each nuisance. A weighted sum can put first a latent that is not
  first at any single horizon: for example, a medium time constant between a fast and a slow nuisance, each of which
  wins at its own horizons. This is a predicted qualitative phenomenon of multi-horizon objectives, checked
  numerically here.
- Under stationarity every target x_{t+h} has the same covariance C(0), so per-horizon normalisation of target
  variance is a constant rescaling: it is identical to uniform weighting, and is reported as such rather than run as
  a separate method.

**Design** (`scripts/66_a38_multihorizon.py`, population exact, plus a finite-sample spot check at N = 20,000 with
10 seeds). Nuisances:
- three, with time constants 20, 200 and 2000 and variance 2/3 each;
- or two, with time constants 3 and 1000.

Relevant time constant 5, 20, 80 or 300; variance ratio on a log grid from 1e-4 to 10 (25 points); k = 1, 2, 4, 8;
p = 60; noise 1; lambda_frac 1e-3.

Methods, all with the same total encoder dimension k:
- single RRR at h = 1, 4, 16, 64;
- multi-horizon uniform over {1, 4, 16, 64};
- multi-horizon uniform over log-spaced {1, 2, 4, ..., 128};
- multi-horizon weighted inversely by each horizon's predictable variance (w_h = 1 / tr G_h);
- separate rank-(k/4) RRR subspaces at h = 1, 4, 16, 64, concatenated (k = 4 and 8 only);
- for reference only, flagged as *unmatched capacity*: separate rank-k subspaces at each of the four horizons,
  concatenated (4k dimensions).

**Estimands.** Per method and condition:
- recovery of the relevant latent and of each nuisance;
- the number of latents recovered;
- predictive performance at h = 1 and h = 16;
- the boundary variance ratio.

**Reading.**
- "Multi-horizon recovers what single horizons miss" if there are conditions where a matched-capacity multi-horizon
  method recovers the relevant latent and no single horizon of the same rank does.
- Otherwise "no advantage at matched capacity".

## A39: beyond independent orthogonal latents

**Question.** Which phenomena appear when the assumptions of the rule fail? Separate failures of the *rule* (the
exact population solution disagrees with the rule's prediction) from failures of *predictive learning* (the exact
population solution does not recover the relevant latent).

**Cases** (`scripts/67_a39_beyond.py`; RRR, CCA, PCA, at h = 1, 4, 16; k = 1, 2; ratio grids as A38).

Stationary cases, exact:
- (a) Non-orthogonal loadings: cosine 0, 0.3, 0.6, 0.9.
- (b) Correlated latent innovations: correlation between relevant and nuisance innovations of 0, 0.3 or 0.6.
- (c) Coupled dynamics: relevant drives nuisance, or nuisance drives relevant, with coupling 0.02, 0.05 or 0.1.
- (d) A relevant latent that influences future observables: z drives a high-variance observed latent w
  (w_{t+1} = a_w w_t + kappa z_t). z itself has low marginal variance (ratio 1e-3 to 1e-1). This is "low marginal
  variance, high conditional predictive information".

Nonstationary cases. The estimand is the windowed expectation with window length T = 20,000 and 200 windows:
- (e) Intermittent relevance: z's loading is on in random blocks (on fraction 0.3, mean block 500 steps).
- (f) Piecewise-stationary nuisance: its time constant switches between 50 and 2000 in blocks of 5,000.
- (g) Slowly rotating nuisance loadings (a full rotation into an orthogonal direction over the window).
- (h) Random-walk nuisance drift (step SD chosen so that its window variance equals 2).

**Estimands.** For each case and method, the exact (or windowed) normalised recovery, set beside the rule's
prediction computed as if the latents were independent and orthogonal, using their marginal variances and lag-h
autocorrelations.

**Reported.**
- Rule failures: rule and exact solution disagree.
- Objective failures: the exact solution does not recover the relevant latent.
- A list of qualitative phenomena absent from the independent AR(1) setting, each with the case that shows it.

## A40: nuisance-aware and alternative objectives

**Question.** When does nuisance information help, and when does adjustment remove the relevant signal too?

**Proxy.** A scalar q_t = alpha d_t + beta z_t + e_t, with:
- quality corr(q, d) of 0 (uninformative), 0.3, 0.5, 0.7, 0.9 or 0.99;
- contamination corr(q, z) of 0, 0.2 or 0.5.

**Methods.**
- Unsupervised (realistic):
  - RRR;
  - CCA;
  - partial whitening, beta = 0.5;
  - PCA -> RRR;
  - innovations input: x_t replaced by x_t - B x_{t-1}, B the population one-step regression ("prewhitening");
  - first differences of inputs and outputs.
- Requiring a nuisance measurement (realistic when the nuisance is measured, as movement is):
  - residualised RRR: x regressed on q at the same time, at both ends;
  - conditional RRR: input and output residualised on q_t, i.e. a partial cross-covariance objective.
- Requiring task labels (privileged, but available to experimenters):
  - multi-task RRR, G_h / tr G_h + gamma g g^T / ||g||^2, with g = C_l^{-1/2} Cov(x, z) and gamma 0.01, 0.1 or 1;
  - a finite-sample version with labels on 1% or 10% of time points.
- Oracle reference: the direct regression of z on x.

The encoder learned on transformed inputs is evaluated as a set of directions applied to x_t (or to the residualised
x_t for proxy methods), so recovery is comparable across methods.

**Related existing methods** (no novelty is claimed for any of these): covariate adjustment and partial
correlation; conditional or partial reduced-rank regression; prewhitening (Box and Jenkins); differencing; supervised
and multi-task reduced-rank regression, demixed PCA and related targeted dimensionality reduction; CCA, slow feature
analysis and dynamical components analysis (Clark et al. 2020).

**Design** (`scripts/68_a40_nuisance.py`, population exact): one nuisance (time constant 500, variance 2), relevant
time constant 20, h = 4, k = 1, p = 60, noise 1, ratio grid 1e-4 to 10.

**Estimands.** Boundary ratio per method, proxy quality and contamination; recovery of z and d at ratios 0.01, 0.1
and 1.

**Expected.**
- Residualisation helps in proportion to proxy quality when contamination is 0.
- With contamination it removes part of z (recovery falls below the unadjusted level at high ratios).
- Innovations and differences favour fast latents (helping a fast z against a slow d) at a cost in noise.
- Small amounts of supervision move the boundary down by orders of magnitude.

## A41: empirically calibrated simulations

**Question.** Is the failure to recover the block prior in the registered analysis quantitatively what a planted
latent of the prior's strength would show, under the recordings' own nuisance structure?

**Part 1: descriptive parameters** (`scripts/69_a41_calibrated.py --part params`; 16 original MOs sessions).
- Number of units, bins and trials.
- Variance share of the 30 s-window slow component and the autocorrelation function of the slow mode (lags 0.5 s to
  10 min), with its spectral slope.
- Residual (non-slow) variance; effective sample sizes.
- The prior's pseudo-corrected variance share V and its lag autocorrelation.
- The 4-trial stimulus memory's V.
- Wheel speed's R^2 on the top 5 principal components.
- The between-session spread of each.

These are reported as ranges; they are not used to tune anything.

**Part 2: planting in real activity** (`--part plant`). Into each session's square-root counts (continuous bins and
pre-stimulus windows alike), a pseudo-session's Bayes-optimal prior is added along a random unit loading:
- strength set so its variance share is 0.05%, 0.1%, 0.2%, 0.5%, 1%, 2%, 5% or 10% of the total;
- 3 independent plants per strength and session.

The real activity keeps all its real drift, noise and (tiny) real prior; the planted pseudo-prior is independent of
them. The registered pipeline (`fit_session`, d = 5) is run unchanged. The planted variable is decoded from the
30 s subspace (and the 0.5 s subspace and PCA) with the registered ridge decoder on the pre-stimulus window, against
50 unplanted pseudo-priors.

Estimands, per strength:
- the share of sessions in which the decoded score exceeds the null 95th percentile;
- the median corrected score;
- the angle between the planted loading and the subspace.

The *recovery strength* is the smallest planted share at which the 30 s subspace exceeds the null in at least half
of the sessions. *Consistency rule, fixed now:* the registered P2 null is "quantitatively consistent with the planting
results" if the real prior's median V (0.21%) is below the recovery strength. It is "inconsistent" if the real V is at
or above it, which would mean that a planted latent of the prior's size is recovered and the real prior should have
been too.

**Part 3: synthetic ranges** (`--part synth`). The predsim model is used with p, T, slow-nuisance variance share and
time constant drawn from the part-1 ranges (uniform on a log scale between the session minimum and maximum). It
includes a mixture case in which half the slow variance is a random walk ("recording-like") and half is AR(1).
Relevant latent: a prior-like block process (a pseudo-session's prior mapped to bins). Recovery against planted share,
as in part 2.

**Avoiding circularity.** No parameter is adjusted after seeing any recovery result. Planted shares are fixed above.

## A42: nonlinear predictive representation learning (pilot)

**Question.** Does a more expressive predictive model recover the weak relevant latent, or does it only predict the
nuisance better?

**Data** (`scripts/70_a42_nonlinear.py`; numpy networks, since torch is not available on this machine).
- (i) The linear-Gaussian A37 base model at variance ratio 0.05 (rank-1 RRR fails, rank 2 recovers).
- (ii) A nonlinear observation model: rates softplus(L s + 1), observations square-root Poisson counts at 0.1 s
  bins, same latents.

p = 30, T = 20,000 training, 2 independent test trajectories of 20,000, h = 4.

**Models**, all with bottleneck dimension k = 1 or 2, input x_t (and, for the history models, x_{t-4..t}):
- RRR (closed form);
- linear encoder with a 1-hidden-layer MLP head (64 tanh units);
- MLP encoder (64 tanh) with a linear head;
- MLP encoder with an MLP head;
- history MLP encoder over 5 lags with an MLP head, and its matched-history linear control (RRR on the stacked
  5-lag input).

Training: Adam, MSE on x_{t+h}, 150 epochs, batch 256, learning rate 1e-3, 3 initialisation seeds; no
hyperparameter search.

**Metrics.**
- Test predictive R².
- z and d decodability from the bottleneck on the test trajectories, with a linear probe and with a small MLP probe,
  both fitted on the training trajectory.
- An optimisation check: each network's training loss against the RRR loss with the same bottleneck. A network
  doing worse than RRR has an optimisation failure, and is flagged rather than interpreted.

**Reading.** "Expressivity helps recovery" if any network recovers z (normalised linear-probe recovery >= 0.5 and
above chance) in a condition where RRR with the same k does not, in at least 2 of 3 seeds.

## A43: cross-environment predictive learning

**Question.** Does requiring predictive structure shared across environments recover the relevant latent without
an explicit nuisance measurement?

**Design** (`scripts/71_a43_envs.py`, population exact).
- E = 2, 5 or 10 environments share the relevant latent (same loading, time constant 20, variance ratio grid).
- Each has its own nuisance:
  - loading random per environment;
  - time constant drawn log-uniformly from 100 to 3000;
  - variance drawn from 1 to 4;
  - optionally a second, environment-specific random-walk drift (windowed, as in A39).
- Methods:
  - within-environment RRR;
  - pooled RRR (sum of the environments' G matrices);
  - normalised pooled RRR (each G_e divided by its trace);
  - a common-direction objective: maximise the sum over e of log(w^T G_e w / w^T w), by gradient ascent from 20
    starts.
- Evaluation on training environments and on a held-out environment (leave one out).
- Also a variant in which the relevant loading differs between environments (rotated by 0, 30 or 60 degrees). This
  shows what happens when observation coordinates are not aligned.

**Expected** (analytic, before the run). With orthogonal nuisance directions, the pooled relevant eigenvalue grows
in proportion to E, while each nuisance's stays fixed. So pooling recovers z when E times its eigenvalue exceeds the
largest single nuisance eigenvalue. This is coherent averaging, a known consequence of summing covariance matrices,
not a new effect. The open question is how much of the gain survives non-orthogonal nuisance and misaligned loadings.

**IBL.** Neurons and observation coordinates are not aligned across sessions, so a cross-session shared encoder is
not defensible without an alignment step that would itself use the activity (and could import the drift it is meant
to remove). No empirical analysis is run. Within-session "environments" (task halves) share the nuisance drift, so
they are not an analogue either.

## A44: follow-ups of A32 on existing data (empirical, exploratory)

**Question.** What does the session-time mode track, and does its stop at the end of the task look like the end of
a task-driven process? This is not an attempt to establish a mechanism.

**Data.**
- The 14 sessions of A32.
- Wheel position and video motion energy for those sessions (fetched by `scripts/56_fetch_followups.py --part
  movement0`, public server), covering task and passive periods.
- The per-unit amplitude classes of A13 (`results/a13/units_{eid}.csv`).

**Analyses** (`scripts/72_a44_spont_followup.py`).
1. *Abrupt or gradual.* The slow-mode projection is computed in 30 s windows, continuously from 20 min before the
   task's end, through the gap, to the end of the spontaneous period. A two-segment linear model is fitted with its
   breakpoint searched over task end ± 10 min. "Abrupt at task end" if the fitted breakpoint lies within ± 2 min of
   task end in at least 9 of 14 sessions.
2. *Per trial or per minute.* Within the task, the window-to-window change of the slow mode is regressed on the
   number of trials in the window and on window wheel movement (with an intercept, the per-minute drift). Across
   sessions:
   - sign tests on the trial coefficient and on the intercept;
   - "advances per trial" if the trial coefficient is positive with p < 0.05 and the intercept is not;
   - "advances with time" if the reverse;
   - otherwise "not separable".
3. *Duration.* The spontaneous slope over the first 5 min only, against the full period.
4. *Cross-fitted pseudo-boundaries.* The slow direction is refitted (registered pipeline, d = 5) on the first 60% of
   the task bins only. In the last 40%, every within-task boundary with at least L windows on each side gives a
   plateau statistic: the slope after minus the slope before, over L windows, with L the session's spontaneous
   length. The real boundary's plateau statistic (spontaneous slope minus the slope of the last L task windows) uses
   the same cross-fitted direction. The per-session percentile of the real value within the pseudo-boundary values is
   reported, with a sign test of percentile < 0.5.
5. *Amplitude classes.* Per-unit slopes in the spontaneous period against the task, separately for amplitude-stable
   and amplitude-unstable units (A13 rule). The statistic is the ratio of the spontaneous to the task slope along
   each group's own task-slope direction.
6. *Movement.* Wheel speed and motion energy per window across task and rest. Does the mode's plateau coincide with
   the drop in movement? Within the task, the correlation of window movement with the window change in the mode.

**Limits.**
- Trial count, elapsed time and cumulative movement are nearly collinear within a session. Only their
  window-to-window variation separates them, and that variation is modest.
- Analysis 4 removes the in-sample bias of A32's within-task references for the slow direction only.
- None of these can distinguish a task-driven neural process from task-movement-driven electrode change.

## Order and resources

The running A29 to A34 jobs keep priority and are not interrupted. Simulation sweeps use joblib with
single-threaded BLAS: 4 workers while A31 and A34 run, more once they finish. The order is:
1. gates;
2. A36 and A38 to A40 (cheap, exact);
3. A37 and A41 part 1;
4. A41 part 2 (registered fits) once A31 is done;
5. A42 and A43;
6. A44 once its movement data are fetched.

Every script writes complete per-cell results (CSV), its configuration (JSON) and a log, and is restartable.

## Amendments and implementation decisions

**2026-12-06 04:05 (core module and gates; no A36 to A44 result had been seen).**

*Core (`src/pns/predsim.py`).*
- Population computations for isotropic-noise models are done after an exact reduction to the span of the loadings
  (`Model.reduced`). Outside that span C(0) is sigma_eps^2 I, every lagged covariance is zero and nothing covaries
  with s, so objectives, recovery and predictive performance are unchanged; lambda keeps its full-space value
  (lambda_frac tr C(0) / p with the full p). The reason is numerical: in the full p-space an eigenvalue below about
  1e-10 of the largest (e.g. a fast latent at a long horizon) is not resolvable in double precision and would tie
  with the p - K exact zeros, giving an arbitrary encoder. Tested to agree with the full-space computation.
- Encoders are computed from the SVD of the whitened cross-covariance M_h = C_l^{-1/2} C(h) C_out,l^{-beta/2} (G_h =
  M_h M_h^T). Multi-horizon objectives use one common input covariance (that of the largest horizon in finite
  samples, so every horizon uses the same inputs; C(0) in the population).
- CCA: the rule's value sigma^2 rho^h / (sigma^2 + sigma_eps^2 + lambda) is a canonical correlation, i.e. the square
  root of G's eigenvalue (with the same lambda on the output side). G2 compares it with sqrt(eig G); the ranking is
  identical.
- PCA->RRR(m): inputs and targets are both restricted to the top-m principal subspace; lambda = lambda_frac tr(P^T C(0)
  P) / m.
- Chance (G4) depends on the signal-to-noise of the latent and the nuisance geometry, not only on p and k: at p = 20
  with high variance the 95th percentile of random-subspace recovery exceeds 0.5 (119 of 414 tabulated rows in
  `results_sim/gates_chance.csv`). Every analysis therefore computes chance per cell wherever "recovered" is used,
  with the Gram-matrix form of a Gaussian p x k encoder (exact in distribution for isotropic noise, full p).

*Gates (`scripts/sim_gates.py`, results `results_sim/gates.json`).*
- G1 models, not fixed by the specification: p = 12; latent time constants 2, 10, 50 (variances 0.5, 1, 2); (i)
  diagonal; (ii) coupled, with a rotation between the two faster latents (complex eigenvalues, which exercises the
  modal simulator) and a one-way input to the slowest; (iii) correlated innovations (correlations 0.5, 0.2, 0.3) and
  correlated observation noise (0.8 x 0.4^|i - j| + 0.2 I). Monte Carlo covariances use the known zero mean, lags 0, 1,
  2, 5, 10, 25.
- G1 result of the first run: diagonal 2.0%, coupled 2.2%, correlated-noise **4.1% (fail)**, the maximum at lag 25
  where the Monte Carlo standard error of the estimate is 2.35% (all errors were 1 to 2 standard errors). Because the
  criterion was too tight for the 50-step latent at 10^6 samples, a diagnostic was added after seeing this failure:
  a model that fails is rerun with 200 trajectories of 50,000 steps (10 times the data); the gate passes only if the
  error then falls below 3%. Result: 0.54% (an error that shrinks by 7.6 for 10 times the data, as Monte Carlo error
  does). Recorded as a pass on the diagnostic; the primary failure is preserved in `gates.json`.
- G2 grid: p 20, 100; 1 or 3 nuisances (orthonormal loadings); noise 0.25, 1, 4; lambda_frac 0, 0.01, 1; h 1, 4,
  16, 64; relevant time constant 2, 20, 320; ratio 0.01, 1 (2,592 cells x method). Computed in the full p-space;
  eigenvalues whose rule value is below 1e-10 of the largest (162) are below double-precision resolution and are
  excluded from the 1e-6 criterion (they motivate the reduction above). Max relative error of the rest: 1e-11. The
  RidgePath check: predsim's RRR encoder span equals `pns.rrr.RidgePath.rrr(...).Vin` to 1.5e-6 degrees (arccos
  resolution) at three (h, alpha, rank) settings.
- G3 is split into (a) a fixed encoder's recovery computed from Monte Carlo moments (T = 10^6) against exact moments
  (all cells) and (b) the optimum of the Monte Carlo objective, evaluated exactly, against the exact optimum (cells at
  least 0.5 log10 units from the exact boundary, where finite-sample flips are not expected). Max errors 0.003 and
  0.003.

*A36 decisions (before the run).*
- "The others random": nuisance loadings 2 and 3 are independent Gaussian unit vectors, drawn once per (p, n_d,
  cosine) with a fixed seed, not orthogonalised (cosines with the relevant loading of order 1 / sqrt(p)). Added level:
  for n_d = 3, an "orthogonal" design in which all loadings are mutually orthogonal, so that the rule for k > 1 and
  several nuisances can be tested apart from non-orthogonality (for n_d = 1 with cosine 0 the loadings are already
  orthogonal).
- Boundary: on a 41-point grid of log10 ratio from -6 to 4, refined by bisection to 1e-4 log10 units; the reported
  boundary is the smallest ratio above which normalised recovery is >= 0.5 at every grid point (-inf if recovered
  everywhere, +inf if not recovered at 1e4). Cells with more than one crossing are flagged as non-monotone. The rule
  boundary is found by the same search applied to the rule's indicator (relevant eigenvalue within the top k), with
  lambda recomputed at each ratio exactly as for the exact solution (lambda depends on the relevant variance through
  tr C(0)). The A35 form of the rule (no ridge, unit noise) is reported as a secondary column.
- Cells with k >= K (all latents fit in the encoder) are trivially recovered by both; they are counted separately.
- Chance at the boundary is computed per cell (200 draws) and cells where its 95th percentile is >= 0.5 are flagged.

*A37 decisions (before the run).*
- Loadings orthogonal (cosine 0; the specification does not state them), p-dimensional random orientation.
- Exact rank-1 boundary of the base model (computed, not yet used in any result): see the A37 config file; case 4's
  ratio is 0.5 times it.
- One-at-a-time sweeps are run for each of the five case configurations (case 1; case 2; case 3 rank 1; case 3 rank
  2; case 4), holding the case's ratio fixed; the population optimum's recovery is reported for every sweep cell, so
  that a sweep that changes the population behaviour is visible.
- Each trajectory has n = floor(N / m) steps and contributes n - h lagged pairs; the number of pairs is reported.
  Settings with n <= h + 1 (no usable pairs; N = 250 at m = 64) are skipped and listed.
- Centring: primary, inputs and targets centred by their own pooled training means (as `pns.rrr`); secondary, each
  training trajectory centred separately ("window-mean removal"), which tests the stated alternative. Readouts are
  always fitted with the pooled training means and scored on the test set against the training mean.
- The test set (4 independent trajectories of 50,000 steps) is simulated once per model configuration from seed
  streams disjoint from the evaluation seeds; only its sufficient statistics are kept.
- The N versus N_eff logistic comparison is pre-specified on case 1 (where the population optimum recovers the latent
  at every time constant, so only estimation varies); the other cases are reported as secondary.

*A38 decisions (before the run).*
- Loadings orthogonal (primary) and random Gaussian (secondary, one fixed draw).
- Analytic note written before the run: with orthogonal loadings and *equal-variance* nuisances, every objective
  ranks the nuisances in the same order (by time constant) at every horizon, because their eigenvalues differ only
  through rho^h. If the relevant latent is outside the top k at every horizon, it is below the same k-th nuisance at
  every horizon and therefore below it under any nonnegative weighting. So, in the specified nuisance sets (equal
  variances 2/3 or 1), the "medium latent wins only under the sum" phenomenon cannot occur with orthogonal loadings.
  It is checked numerically in the grid and, as a supplementary, clearly labelled demonstration outside the
  specified grid, in a nuisance set with unequal variances (a high-variance fast nuisance and a lower-variance slow
  one) found by a small search.
- Separate matched-capacity subspaces: rank k/4 per horizon at h = 1, 4, 16, 64 (k = 4: rank 1 each; k = 8: rank 2
  each). The 4k-dimensional reference is flagged "unmatched capacity" in every table.
- Finite-sample spot check: N = 20,000 in one trajectory, evaluation seeds 0 to 9; multi-horizon objectives use
  N - 128 common input pairs (N - 64 for {1, 4, 16, 64}), single horizons N - h pairs; reported.

## A44 result note (2026-12-06 ~04:30; after `72_a44_spont_followup.py`; empirical, exploratory)

All 14 sessions ran. The A13 spikes reproduced the registered counts, and the continuous bins extended the task bins
exactly (both asserted). Motion energy was missing in the spontaneous period for 2 sessions, and absent for one
session altogether. Values are in `results/a44/` (`sessions.csv`, `pseudo_boundaries.csv`, `windows.csv`,
`summary.json`). Slopes are in task-window SD per minute.

1. **Breakpoint: not abrupt at task end** (pre-specified rule).
   - The breakpoint lies within ±2 min of task end in 0 of 14 sessions.
   - The median fitted breakpoint is 6.75 min *before* task end. Five sessions sit at or near the search limit of
     -10 min.
   - Median slope before the breakpoint 0.035; after it 0.000.
   - The slope over the last 10 min of the task is 0.008, against 0.045 over the whole task (A32).
   - So the mode decelerates within the task and is already nearly flat when the task ends.
2. **Per trial or per minute: "advances with time"** (pre-specified rule).
   - The intercept (drift per minute) is positive in 14 of 14 sessions, p = 6e-5, median +0.04.
   - The coefficient on trials per window is positive in only 8 of 14, p = 0.40. Its window-to-window variation is
     modest (median coefficient of variation 0.34).
   - Wheel movement in the window is positive in 5 of 14.
3. **Duration.** The spontaneous slope over the first 5 min (median +0.003) is no different from the full period
   (-0.005).
4. **Cross-fitted pseudo-boundaries.**
   - With the slow direction refitted on the first 60% of the task, the real boundary's plateau statistic falls below
     the within-task pseudo-boundaries of the last 40%: median percentile 0.19, 12 of 14 below 0.5, sign test
     p = 0.006.
   - The cross-fitted spontaneous slope has median -0.013.
   - There is some additional flattening or reversal at the end of the task beyond the within-task variation. It is
     small next to the within-task deceleration in item 1.
5. **Amplitude classes.**
   - The ratio of the spontaneous slope to the task slope, along each class's own direction, has median -0.51 for
     amplitude-stable units and -0.09 for amplitude-unstable units (13 sessions; two-sided Wilcoxon p = 0.22).
   - Neither class continues its task trend at rest.
   - The ratios are very noisy, because some classes have few units.
6. **Movement.**
   - Wheel movement falls from the last 10 task minutes to rest (median 7.2 to 3.3 per window), while motion energy
     barely changes (5.2 to 5.0).
   - Within the task, movement does not track the change of the mode (median correlation -0.01 wheel, -0.01 motion
     energy).

**What this changes.** A32's "the mode does not continue outside the task" stands as a description. But the
interpretation offered in the A32 note, that the mode stops *because* the task stops, is not supported:
- The deceleration starts minutes before task end.
- The mode advances with time, not with trials.
- It does not follow movement.

The pattern fits a *decelerating, time-driven process* that has mostly saturated by the end of the session, plus a
small additional change at the boundary (item 4). Such a process could be recording settling after probe insertion
(typically fastest early and slowing), or a saturating neural process such as satiety or fatigue. It no longer
argues against a recording cause. The two remain undistinguished. The A32 conclusion that the result "moves the
session-time mode towards something tied to doing the task" should be read with this note.

**Limits.**
- Trial count and time are nearly collinear except for pace variation within the session.
- The breakpoint search window (±10 min) truncates earlier breakpoints.
- The cross-fitted direction is estimated on 60% of the task.
- None of this distinguishes neural from recording causes.
