# Overnight report, 6 December 2026

Written for you on the morning of 6 December, about the work done overnight on `redesign-a21` and
`manuscript-rewrite`. Every number here comes from a result note that was written after the corresponding run and
committed with it. The notes, not this summary, are the record:

- the empirical follow-ups (A29 stage 2 and A30 to A34) are in `AMENDMENTS.md`;
- the simulation study (A36 to A43) and the A44 follow-up are in `METHODS_STUDY.md`.

Where this report interprets a result, it says so.


## 1. What was done, and in what order

Overnight there were three strands of work, deliberately kept apart.

**(a) The empirical follow-ups you had deferred.** These use the existing recordings:

- *A29 stage 2*: does the variance budget predict the rank at which a task-history signal enters the 30 s subspace?
- *A30*: a fuller movement model, with pose, nonlinear and lagged terms.
- *A31*: a session-swap null using every Brain-Wide Map mouse on the same stimulus sequence as donors.
- *A32*: is the session-time mode present in the spontaneous activity recorded after the task?
- *A33*: is the session-time mode present in the original spike sorting?
- *A34*: can nonstationary or lapse-acting slow states produce the history association?
- *A35*: a pilot of the controlled simulation study.
- *A44*: follow-ups to A32, added after A32's result.

All of them were specified in `AMENDMENTS.md` (commit `37740cc`) before any of them ran. A44 was specified in
`METHODS_STUDY.md` (commit `f7ddbc7`) before it ran.

**(b) A controlled simulation study.** It asks when a predictive objective recovers a weak latent that matters for
behaviour, in the presence of stronger predictable nuisance latents. It is numbered A36 to A43 and was specified in
full in `METHODS_STUDY.md` (commit `f7ddbc7`) before any simulation ran. It was built on a new core module
(`src/pns/predsim.py`) and passed four validation gates (G1 to G4) before any study analysis ran. Two agents ran it:
the first did the core and A36 to A38, the second A39 to A43.

**(c) A provisional manuscript restructuring.** This was done on a separate branch (`manuscript-rewrite`, in its own
worktree), after the old report had been archived in full (tag `report-archive-pre-rewrite-2026-12-06`). Section 10
covers it.

A separate session, which I did not start or direct, also committed a methods-theory review to `redesign-a21`
overnight (`research/predictive_relevance/`, commits `a350869`, `01c3e03`, `d25ce5d` and `9f43afc`). I have not
edited it. Where it bears on the results, mainly a correction to the A29 margin, this report says so.

The machine ran at a load average of 80 to 186 on 16 cores for most of the night. That slowed everything. A33 was
being starved by 06:30, so I lowered the scheduling priority of the A31 workers. This changes only how the CPU is
shared, not any computation.

## 2. Results of the empirical follow-ups

### A32 and A44: what the session-time mode does after the task

**What was asked.** The session-time mode is the slowest direction of the 30 s subspace, which drifts steadily across
each session. A32 asked whether it keeps drifting during the 5 to 10 min of spontaneous activity recorded after the
task, when the mouse sees no stimuli and gets no rewards. Continuing would point to a recording process (electrode or
tissue drift) or a task-independent neural state. Stopping would point to something tied to the task.

**Findings (14 sessions, 12 mice).** By the pre-specified rule, the mode does not continue:

- its slope in the spontaneous period was positive in only 3 of 14 sessions (median −0.003 SD per minute, against
  +0.045 over the whole task);
- the units' slopes at rest did not resemble their task slopes in any session.

**A44 (written after A32's result, before running).** A44 asked whether the mode stops because the task stops. It
does not:

- *The mode decelerates inside the task.* A two-piece (hinge) fit puts its breakpoint a median 6.75 min *before* the
  end of the task, and within ±2 min of the end in 0 of 14 sessions. The slope is about 0.035 per minute before the
  breakpoint and near 0 after it.
- *The mode follows elapsed time.* Regressing the mode on elapsed time and on trial number together, the time term
  is positive in 14 of 14 sessions (p = 6e-5). The trial-number term is positive in only 8 of 14 (p = 0.40).
- *It is not a boundary artefact.* When pseudo-boundaries are placed at random task times, cross-fitted, the real
  task end is not special: the real breakpoint falls below the pseudo-boundary in 12 of 14 sessions (p = 0.006).
- *It is not explained by amplitude class or movement.* It does not differ between amplitude-stable and unstable
  units (p = 0.22). Motion energy at rest was unchanged (5.2 against 5.0), and movement does not track the mode.

**Interpretation.** A32's own interpretation, that the mode stops because the task stops, is not supported. The data
fit a process that runs on elapsed time and decelerates, whether that is the recording settling or a slow neural
process. Neither A32 nor A44 can tell those two apart.

### A33: the session-time mode in the original spike sorting

**What was asked.** Everything so far used IBL's 2024 re-sort of the spikes. Two questions follow:

- Does the session-time mode also appear in the original (pre-2024) spike sorting?
- Does its concentration in amplitude-unstable units, from the A25 addendum, also appear there?

(A true re-sort with drift correction needs the raw 30 kHz data and a GPU, and was not feasible.)

**Findings.** By the pre-specified rules:

- *The mode reproduces.* The two sortings' slow-mode time courses correlate at a median of 0.976 across 15 sessions,
  and at least 0.9 in 14 of 15. One session had no usable original-sorting units.
- *The amplitude finding does not reproduce.* The amplitude-stable subset decodes elapsed time worse than random
  subsets of the same size in only 3 of 5 informative sessions (sign test p = 0.5). It recurs in the two sessions
  informative in both sortings. It reverses in two newly informative sessions, including the largest (123 units).

**Interpretation.**

- The mode is robust to the sorting version, which A13's multi-unit refit (no sorting at all) had already implied.
  That is robustness, not evidence that the mode is neural.
- The A25 argument that the mode lives in amplitude-drifting units is weaker than A25 alone suggested.
- Combined with A32 and A44, the origin of the mode is open. It is time-driven, it decelerates, it is not tied to
  movement or trials, and it is not concentrated in amplitude-drifting units by a test that holds across sortings.

### A34: can nonstationary or lapse-acting slow states produce the history association?

**What was asked.** The history association (claim 8b) means that activity tracks the mouse's own choice-history
latent better than it tracks pseudo-session latents. Could a slow behavioural state, with no history encoding at
all, produce it? A27 tested only a stationary AR(1) state acting on choice bias. A34 simulated four further kinds of
state, each at several strengths, in every pool session:

- a bias that ramps across the session;
- a bias that steps once;
- an AR(1) state acting on lapses (errors on easy trials);
- a lapse rate that ramps.

It then asked how often each analysis (J0 against pseudo-sessions, and both swap scores) wrongly rejects.

**Findings.**

- *With A23's 20 min detrend:* no state produces a rejection, even at strengths several times what real mice show.
  Ramps are removed by the detrend, and lapses are unsigned, so they do not align with signed history latents.
- *Without detrend:* trending bias states do fool J0. A step of size 1 rejects in 100% of resamples; it also fools
  the swap null partly (rank 0.21, centred 0.32). This matches A28, where the mouse-specific part was significant
  only without detrend.
- *The plausibility check was empty.* The pre-specified rule asks which analyses fail at *plausible* state
  strengths. Every simulated state changed the mice's behaviour statistics 2.4 to 7.8 times more than real mice show,
  so no condition qualified and the rule's verdict is vacuous.
- *One anomaly, recorded but not interpreted:* at the 5 min detrend, the weaker lapse ramp rejects on the centred
  swap score in 58% of resamples, while the stronger one rejects in 2%. Each condition rests on one simulated library
  per pair, so this may be a single realisation.

**Interpretation.** These forms of slow state do not explain the association at A23's settings. Without detrend
they could, and that is what A28 had hinted.

### A31: a swap null with many donors

**What was asked.** Is any part of the history association specific to the mouse's *own* choices, rather than
shared by all mice that saw the same pre-generated stimulus sequence? The test replaces the mouse's choices with
another mouse's choices on the same sequence (a "donor"), and asks whether the real mouse's choices fit its activity
better than the donors' do.

A24's version of this test had two problems:

- it had few donors per mouse, because it drew them only from the 74-mouse pool;
- its rank score was biased when donors were few.

A31 adds every Brain-Wide Map session on the same sequences as a donor, 298 new sessions. It uses a centred score
that averages zero under the null whatever the number of donors: (donors below the real mouse − donors above) /
(2 × donors).

**Findings.** By the pre-specified rule, *no mouse-specific component is detected*:

| Version | Centred score, mean over 12 sequences | Sign-flip p |
|---|---|---|
| 20 min detrend (primary) | −0.001 | 0.51 |
| No detrend | +0.030 | 0.099 |
| A26 movement covariates | −0.015 | 0.62 |

The median number of donors per pair is now 79 (range 2 to 91).

**Did A31 fix A24's donor problem?**

- *For the statistic, yes.* The centred score is unbiased, and it is unrelated to donor count across pairs
  (correlation 0.03).
- *For the design, only partly.* Four sequences have only 2 to 6 sessions in the whole Brain-Wide Map, so their pairs
  still have 2 to 6 donors. The pre-specified test weights all 12 sequences equally, so those 4 carry a third of the
  weight.

**A post hoc pattern that deserves a mention, not a claim.** Restricted to the 8 sequences with many donors, the
centred score is:

- +0.053, positive in 7 of 8 sequences (exact sign-flip p = 0.008), with the 20 min detrend;
- +0.017, also 7 of 8 (p = 0.016), with movement covariates;
- −0.004 without detrend.

This is the same restriction A24's post hoc check used, on the same 74 target mice. So it repeats that check with
three to four times more donors; it is not an independent replication. The size is small: the mouse's own choices
fit its activity better than about 55% of other mice's choices.

It also reverses A28's descriptive reading. A28 found the mouse-specific part significant only *without* detrend.
With many donors it appears only *with* detrend. A28's no-detrend result may have rested on the few-donor sequences,
although that was not tested directly.

**Interpretation.** Claim 8c (the association is specific to the mouse's own choice history) remains "not supported
by the pre-specified test", now with adequate donors where the data allow. A small mouse-specific lean survives
detrending and partly survives movement adjustment. Even if real, it would not be history-specific, because a
mouse's own slow state is also mouse-specific.

### A29 stage 2: does the variance budget predict the entry rank?

**What was asked.** The "variance budget" (claim 4) is our explanation of why the 30 s subspace missed the prior: the
prior's predictable variance is too small to compete with drift for the subspace's few dimensions. If that is right,
the budget should predict the rank at which a task signal enters the subspace as the rank grows.

Stage 2 fitted the registered pipeline at every rank from 1 to 20 in each of the 16 sessions. At each rank it:

- decoded two targets from the 30 s subspace: the block prior, and a 4-trial stimulus memory with more variance;
- compared each with 100 pseudo-sessions.

A target "enters" when it beats the pseudo-session 95th percentile at three consecutive ranks. The predicted entry
rank is the first rank at which the budget margin is positive.

**Findings.** By the pre-specified rule, the reading is *inconclusive* for both targets. The rank correlation between
predicted and observed entry is 0.21 for the prior (interval −0.08 to 0.56) and 0.33 for the stimulus memory (−0.13
to 0.76).

The descriptive pattern is more informative than the correlation:

- *Entry is rare.* With ranks up to 20, the prior enters in only 2 of 16 sessions, and the stimulus memory in 5.
- *The registered margin over-predicts entry.* It predicts entry in 10 of 16 sessions for each target. It catches
  every real entry, and places it within 1 to 5 ranks. But it also predicts 8 prior entries, and 5 stimulus-memory
  entries, that never happen.

**A known issue with the pre-specified predictor, found overnight by the separate review session.** The A29 budget
margin is defined as

$$m = \log\frac{\rho^2 V}{\lambda_d},$$

where:

- $V$ is the activity variance the target explains;
- $\rho$ is its autocorrelation at the 30 s lag;
- $\lambda_d$ is the $d$-th eigenvalue of the ridge-whitened lagged objective.

But an isolated rank-one signal $y_t a$ contributes

$$\rho^2 \, \|a\|^2 \, (a^\top C_\lambda^{-1} a)$$

to that objective's spectrum. Here $C_\lambda$ is the ridge-regularised activity covariance $C_0 + \lambda I$, and
$a^\top C_\lambda^{-1} a$ is the ridge $R^2$ of the target from instantaneous activity. The margin therefore omits a
decodability factor that is at most 1, and it is optimistic by

$$\log\left(\frac{1}{R^2_\lambda}\right).$$

That is about 2.5 nats for the prior, whose median single-bin decodability is about 0.08. I checked the algebra and
agree. It does not change stage 1's "inconclusive", but it means stage 2's predicted entry ranks are biased low.

I wrote the corrected margin into `AMENDMENTS.md` and committed it as a post hoc secondary while stage 2 was still
running, before reading any of its outputs (commit `0f66319`). Its results:

- *The overstatement.* The registered margin overstates by a median 2.7 nats for the prior and 2.5 for the stimulus
  memory. Positive-margin cells fall from 131 to 51 for the prior.
- *The formal reading.* For the prior, the corrected margin meets the rule for "the budget predicts the entry rank"
  (correlation 0.35, interval 0.05 to 0.77).
- *Why that reading does not hold.* All of its agreements within 3 ranks are sessions where the prior enters on
  neither side. In the 2 sessions where the prior does enter, the corrected margin places entry 7 and 10 ranks too
  late. For the stimulus memory it is 3 to 15 ranks too late, and it misses one entry.

**Interpretation.** Neither margin is a good quantitative predictor:

- the registered one is too optimistic about *whether* a signal enters;
- the corrected one is too pessimistic about *where* it enters.

A plausible reason, untested, is that both treat the signal as an isolated component and measure its decodability
from a single bin. In reality the signal's directions overlap with the drift's (A36 and A39 show how much that
matters), and the decoder averages a window.

What stands is the descriptive fact. The prior enters the 30 s subspace in at most 2 of 16 sessions even at rank 20,
which agrees with A41's planting result. Claim 4 remains a heuristic, not a predictive account.

### A30: a fuller movement model

**What was asked.** A26 showed that about half of the history association survives adjustment for video-based
movement and arousal: motion energy, pupil, licks and wheel. Does the rest survive richer movement covariates?

The pre-specified "full" set adds three kinds of terms, about 64 columns in all:

- pose from DeepLabCut: paw and nose speeds, paw and nose positions, and tongue visibility;
- the previous trial's movement;
- the square of every covariate.

**What went wrong.** The full version broke numerically. Its J0 is beyond ±5 nats per trial in 53 of 456 pairs, with
values down to −26,000. The unadjusted and A26 versions on the same trials have none.

A diagnostic on the six worst pairs found the cause: the squared terms. Heavy-tailed squared covariates are fitted
by least squares on training folds and extrapolate wildly on contiguous held-out folds. Removing only the squares
brings every value back into the normal range.

The pre-specified full-version readings ("does not survive", "further reduced") are therefore invalid, and I have
not interpreted them. The record keeps them unchanged. I then specified and ran a post hoc version with the same
covariates minus the squares, recorded before running (commit `d681d4b`).

**Findings (post hoc no-squares version).** "Rank" is J0's rank against pseudo-sessions, averaged over the 12
sequences:

| Sample | Unadjusted | A26 covariates | Full, no squares |
|---|---|---|---|
| Pose-complete sessions (275 pairs, 58 mice) | rank +0.079, p 0.023 | +0.038, p 0.080 | +0.043, p 0.074 |
| All pairs (456, 74 mice) | +0.065, p 0.016 | +0.043, p 0.044 | +0.048, p 0.036 |

**Interpretation.**

- *Pose and lagged movement add nothing beyond A26.* All the reduction happens when A26's covariates are added.
- *On the pose-complete sessions the adjusted association is not significant,* already with A26's covariates (A26's
  own result was on a larger, different set of sessions).
- *The nonlinear part of the question is unanswered.* It needs a regularised or winsorised nuisance model, specified
  in advance.
- *So A30 provides no materially new evidence beyond A26.* It neither explains the remaining association nor
  strengthens it.

## 3. The simulation study (A35 to A43)

### Common set-up, in plain words

Each simulated recording is a linear dynamical system:

- a few latent processes, each an autoregressive process with its own variance and time constant;
- each latent projected into p "neurons" through a loading vector;
- independent noise added to every neuron.

One latent, z, is "relevant": the analysis cares about recovering it. The others are "nuisance" latents, usually
stronger or slower.

A predictive method learns a k-dimensional encoder from current activity that best predicts activity h steps ahead.
The methods compared:

- *Reduced-rank regression (RRR):* the registered method.
- *CCA:* the whitened version of RRR.
- *PCA:* not predictive at all.
- *Multi-horizon sums of these objectives.*
- *Nuisance-aware variants.*

*Recovery* is the R² of z from the encoder's output, divided by the R² of z from all of activity. A latent counts as
"recovered" when this normalised recovery exceeds 0.5. Because the covariances are known exactly, the
population-optimal encoder can be computed exactly. It is then compared with a simple *analytic rule*: score each
latent by its contribution to the objective, and predict that the top k latents are recovered. For RRR the score is

$$\frac{(\sigma^2 \rho^h)^2}{\sigma^2 + \sigma_\varepsilon^2 + \lambda},$$

where $\sigma^2$ is the latent's variance, $\rho^h$ its autocorrelation at horizon $h$, $\sigma_\varepsilon^2$ the
noise variance and $\lambda$ the ridge. For CCA the numerator is not squared. For PCA the score is the variance.

The *variance ratio* is the relevant latent's variance divided by the strongest nuisance's. The *boundary* is the
ratio above which z is recovered.

**Validation before any analysis** (`results_sim/gates.json`). All four gates pass:

- *G1:* exact covariances against Monte Carlo. One model first failed at 4.1% against a 3% limit, at a lag where the
  Monte Carlo standard error itself is 2.35%. A diagnostic run with 10 times the data brought the error to 0.54%. The
  original failure is kept in the file.
- *G2:* numerical eigenvalues against the rule, worst relative error 1e-11.
- *G3:* recovery from simulated covariances, maximum error 0.003.
- *G4:* chance levels. Chance recovery depends on the model and can exceed 0.5 at high variance ratios with p = 20,
  so every analysis computes chance per cell.

### A35 (pilot) and A36: where the boundary lies, and how well the rule predicts it

**Findings.**

- *Orthogonal loadings.* When the latents' loading vectors are orthogonal, the rule matches the exact population
  boundary in every one of the A36 cells (10,800 configurations × 3 methods). That includes ranks above 1 and three
  nuisances. This is guaranteed by the block structure and is a check, not a discovery.
- *Non-orthogonal loadings.* When loadings overlap, the exact boundary is *lower* than the rule's (z is recovered
  sooner) in 83% to 88% of cells. The median difference for RRR is 0.087 log10 units, the maximum 1.13; for CCA the
  maximum is 1.71.
  - The mechanism is eigenvector mixing. Overlapping loadings make the top encoder direction carry part of z before
    the eigenvalues cross, so recovery rises gradually rather than switching. Going from 0.1 to 0.9 takes a median
    1.9 log10 units of the ratio, against exactly 0 in orthogonal cells.
  - At the rule's predicted boundary, exact recovery is already about 0.7.
- *In the A36 grid, no recovery below a variance ratio of about 0.14* in the population, by any method, unless the
  rank covers every latent. The mathematical-ML review notes that this is a property of the grid, not a general
  floor; A38 has counterexamples. The boundary rises with horizon and falls with z's own time constant.
- *Whitening does not help.* CCA recovers fewer cells than RRR (A35: 12% against 18%). It removes the nuisance's
  variance advantage but not its persistence advantage.
- *A35's poor agreement near the boundary has a full explanation.* A35's rule form omitted ridge and noise, but at
  A35's own settings it equals the full rule. A35's errors near the boundary (RRR agreement 0.67 in 9 cells) came
  from its cosine-0.5 loadings, which is A36's mixing mechanism, and from finite samples.

**Phase diagrams:**

- `results_sim/a36/fig_a36_phase_nd1_c0.png`;
- `fig_a36_phase_nd3_c0.5.png`;
- `fig_a36_phase_rank_rrr.png`;
- rule against exact: `fig_a36_rule_vs_exact.png`, `fig_a36_noise_ridge.png` and `fig_a36_diff_by_factor.png`.

### A37: failing because of the sample, or because of the objective

**What was asked.** Four designated cases separate two questions. Does the population optimum recover z (an
objective-level question)? Does the learned encoder reach the optimum (a finite-sample question)?

**Findings.**

- *Case 1: the population optimum recovers z (ratio 0.01, rank 2), but estimation fails across the whole range.*
  Median recovery is 0.075 at N = 200,000 samples, and 0 of 200 fits are recovered. The learned encoder finds the
  nuisance early and stays about 0.5 from the optimum.
- *Cases 2, 3 and 4 behave as expected:*
  - Case 2 (the population ignores z): recovery goes to 0 as the estimate converges.
  - Case 3 (rank 2): recovery reaches 0.50 at N = 20,000 and 0.95 at N = 200,000.
  - Case 4 (half the boundary): recovery falls from the chance-inflated 0.59 at N = 1,000 to 0.
- *Trajectory number does not matter once centring is pooled; removing each trajectory's mean does.* Removing the mean
  of short trajectories absorbs the slow nuisance and changes the target: case 4 recovery reaches 0.94 to 0.99 when
  trajectories are shorter than about one nuisance time constant. This is a change of estimand, not of precision.
- *Sample size and effective sample size.* The pre-specified comparison asked which predicts recovery better: the
  sample size N, or the effective sample size N_eff (N corrected for autocorrelation). In case 3, N predicts better
  than N_eff (deviance 174 against 449). The primary test, on case 1, could not be estimated, because nothing was
  recovered there.
- *Exploratory regularity, found after seeing the results:* wherever the population recovers z, median recovery
  crosses 0.5 at a sample size close to

  $$N^* \approx \frac{2p}{\lambda_z},$$

  where $\lambda_z$ is z's eigenvalue in the whitened objective. The product $N^*\lambda_z/p$ is 1.7 to 2.1 in the
  weak-latent settings with the default ridge. Across all committed settings it ranges more widely: 0.96 under
  strong ridge, and 3.0 to 3.3 at the larger variance ratio 0.67 (`table_a37_threshold.csv`; the reproducibility
  review caught the omission). This behaves like a spiked random-matrix detection threshold, and it explains why N_eff
  orders the cases wrongly: a slower latent has fewer effective samples but a larger eigenvalue. It was fitted post
  hoc.
  - The mathematical-ML review points out that it follows from known spiked random-matrix results (for example
    Benaych-Georges and Nadakuditi 2012), so it is not new.
  - 2p/λ_z is the 50%-recovery point; the detection threshold is about p/λ_z.
  - On the reviewer's estimate for the real prior (eigenvalue about 0.005, p about 50, N about 8,000), the prior
    would be below the single-session detection threshold even if the objective ranked it first. That is the
    reviewer's calculation, not a computation of mine.
- *Case 4 needs a caveat* (from the same review). Its fall in recovery with N reflects window length and centring,
  that is, a change of estimand: with 64 jointly centred windows, recovery is already 0.01 at N = 1,000.
- *In-sample recovery is badly inflated when estimation is poor.* In case 1 at N = 1,000, in-sample recovery is 0.43,
  population recovery 0.02 and held-out recovery −0.57.

**Learning curves:**

- `results_sim/a37/fig_a37_learning_curves.png`;
- `fig_a37_sweeps.png`;
- `fig_a37_centring.png`;
- `table_a37_threshold.csv`.

### A38: does learning from several horizons at once help?

**Findings.**

- *No advantage at matched capacity.* A multi-horizon method recovers z where no single horizon of the same rank
  does in 0 of 1,600 population conditions and 0 of 144 finite-sample conditions. The reverse happens in 152 to 213
  conditions.
- *Multi-horizon boundaries are never better.* They sit at or above the best single horizon's, because summing
  horizons accumulates the fast nuisance's short-horizon predictability.
- *The predicted phenomenon is real but rare.* A medium-timescale z that wins only under a weighted sum of horizons
  occurs in 0 conditions of the specified grid. I derived beforehand that it cannot occur with equal-variance
  nuisances. A supplementary search, widened after a narrower one found nothing (recorded as an amendment made after
  seeing output), finds it in 84 of 181,170 configurations, with margins of at most 18%.
- *Separate per-horizon subspaces collapse* onto the same direction: their average effective rank is 1.17 out of 4.
- *An unmatched-capacity reference appears to recover everything, but this is an artefact.* It relies on a direction
  with a singular value about 2e-4 of the largest.

### A39: beyond independent orthogonal latents

**What was asked.** A39 ran 19 departures from the base model: correlated latents, coupling between latents,
nonstationarity, and others. Each was compared with the rule at the exact or windowed population optimum.

**Findings.**

- *Independent latents with orthogonal loadings obey the rule exactly, even when nonstationary,* once windowed
  variances are used. This covers intermittent relevance, a switching time constant and a random-walk nuisance.
- Six phenomena are absent from the independent model:
  1. *high normalised recovery at negligible absolute R²* (the note's "recovery without identifiability"; the
     mathematical-ML review rightly says the name misuses the paper's own definition). Normalised recovery is high
     while z is almost not linearly present in the data at all (absolute R² below 0.05). This is a limit of the
     normalised metric, and it also inflates part of A36's finding that overlapping loadings help.
  2. *non-monotone recovery in the variance ratio.* With correlated latents, z is recovered when weak and when strong,
     and lost in between.
  3. *inherited predictability.* A z driven by a slow nuisance is recovered because it mostly is the nuisance.
  4. *recovery through a downstream observable.* A weak z that drives a strong observed latent is recovered through
     it, even by PCA. The rule from z's own variance is pessimistic by more than 2 log10 units.
  5. *dimension inflation by a rotating loading.* One rotating nuisance takes two encoder dimensions. This is the one
     strong case where the rule is too *optimistic*, by up to 2.3 log10 units.
  6. *mixed eigenvectors*, as in A36.

### A40: nuisance-aware and alternative objectives

**Findings.**

- *No unsupervised alternative helps in a way that survives finite samples.* Partial whitening and restricting to
  PCA first do not help, and CCA is worse. Innovations help by 0.06 log10 units.
- *Differencing is the cautionary case.* Taking first differences lowers the population boundary by 2.8 log10 units,
  because it suppresses the slow nuisance. At N = 20,000 the learned encoder recovers z in 0 of 20 seeds, because z's
  differenced signal falls below the sampling noise.
- *Every large gain needs privileged information.* The two cases are a measured proxy of the nuisance, and labels of
  z.
  - With a proxy, residualising improves the boundary in proportion to the proxy's quality, steeply only near quality
    1 (−1.4 log10 units at quality 0.9).
  - With labels, the label term must be comparable to the nuisance eigenvalue, and at that point the labels alone do
    as well.
- *A contaminated proxy leaks.* If the nuisance proxy also contains z, residualising "recovers" z at every ratio by
  supplying z through the proxy itself. That would look like success in an analysis that adjusts for a movement
  measure which partly reflects the latent of interest.

These are known consequences of partial covariance, prewhitening, differencing and supervised RRR. No novelty is
claimed.

### A41: simulations calibrated to the recordings, and planted latents

This is the simulation result most directly about the neuroscience.

**What was done.**

- *Part 1* estimated the recordings' nuisance structure from the 16 original sessions:
  - the slow share of variance is 20% to 51%;
  - the slow mode's spectral slope is about −0.8, so it has long memory rather than being a random walk;
  - the prior's variance share has a median of 0.19%.
- *Part 2* planted artificial prior-like latents of known size along random loadings into the real activity, then ran
  the registered pipeline unchanged.

**Findings.**

- *Recovery strength.* The registered 30 s subspace detects a planted latent in at least half the sessions from about
  1% planted share. In the units of the variance budget, that is a median of 1.55%.
- *The real prior is far below that.* Its median is 0.19% to 0.21%. In like-for-like budget units that is about 8 times below majority detection (1.55%
  against 0.19%); against the 1% planted share it is about 5 times.
  Some detection starts earlier: 6 of 16 sessions at 0.5% planted share, about 2.5 times the prior's share. A planted
  latent of the prior's own size is detected at the null rate (0 to 1 of 16 sessions).
- *Decoded from its own planted direction,* the same latent is detected in 15 to 16 of 16 sessions. So the decoder,
  the pre-stimulus window and the null are adequate for a signal of this size. The loss happens in the subspace.
  - This reference is privileged: a real analysis never knows the direction.
  - It was added after the pilot.
  - Its own false-positive rate under the null is 10.4%, which was not in the original note (see the A41 addendum in
    `METHODS_STUDY.md`).
  - It is still far above that rate from 0.05% planted share.
- *The 30 s subspace has no consistent advantage* over PCA or the 0.5 s subspace for this slow latent. At 1% planted
  share the three detect it in 73%, 67% and 60% of plants.
- *The pre-specified consistency rule reads "consistent":* the real prior is far smaller than what the registered
  subspace detects.
- *What A41 does not show (the computational-neuroscience review's point, which I checked).*
  - It does not show that the horizon-specific, temporal-prediction allocation explains the P2 null, as opposed to
    variance ranking in general: PCA and the 0.5 s subspace miss a prior-sized latent just as often.
  - Because the 30 s and 0.5 s subspaces detect strong plants alike, P2's horizon contrast might have been null even
    for a strong prior.
  - The accurate statement is that the prior is below what any of these subspaces detects in these recordings.

**Caveats.**

- Each plant uses a random loading. The real prior's loading may align differently with the drift.
- From 05:47, a faster fitting path was used for the remaining fits. It was verified bitwise identical to the
  registered fit, but it was adopted after interim results up to 1% had been seen. This is recorded as an amendment.

### A42: a pilot with nonlinear predictive models

**What was asked.** Does a more expressive predictive model recover the weak latent where the linear one does not?
Small neural networks (MLP or linear encoders with MLP or linear heads, k = 1 or 2) were trained to predict activity
4 steps ahead. The data were linear-Gaussian, or square-root Poisson counts. Recovery was compared with linear RRR at
the same rank.

**Findings.**

- *By the pre-specified reading, expressivity does not help.* No network recovered z in any cell or seed.
- *The one case where linear RRR recovers z* is linear data at k = 2, with recovery 0.68. There every network loses it
  in all 3 seeds.
  - A network with a linear encoder matched RRR's training loss to within 0.03% and still missed z. Its contribution
    to the loss is so small that a solution at essentially optimal loss need not contain z's direction.
  - This is the clearest practical illustration of "the objective barely sees z".
- *The MLPs overfit.* They reach lower training loss than RRR and lower held-out predictive R².
- *Secondary reading, added after the pilot.* A linear model given a 5-step history window recovers z: 2.11 and 0.89
  relative to the single-time ceiling, so history adds information about z. The history MLP stays at chance. History,
  not nonlinearity, is what helped.

**Limits.** This is one fixed training recipe without regularisation or early stopping, one data seed and 3
initialisations. It says nothing general about nonlinear predictive learning.

### A43: learning across several "environments"

**What was asked.** When the same weak latent appears in several environments (think sessions), each with its own
nuisance, does pooling help, and when does misalignment of the loadings break it?

**Findings.**

- *Pooling helps.* At 10 environments the boundary falls by 0.81 log10 units
  with a shared readout, and by 0.39 to 0.40 with normalised pooling or a common-direction objective. With
  environment-specific readouts the gain is only 0.22: the pooled whitening under-whitens each environment's own
  nuisance.
- *Loadings rotated by 30° keep most of the gain.*
- *At 60°, encoders learned on other environments fail on held-out ones.* The held-out boundary is 0.2 to 0.85, against
  0.0 to 0.25 for the training environments.
- *Random-walk drift changes little.*

The mathematical-ML review notes that the A43 note's −0.5 log10 E expectation assumes a weak latent, which does
not hold at these boundaries; it derives about −0.2, −0.5 and −0.7 at E = 2, 5 and 10. The simulated pooled methods
also whiten with the average covariance, so they are not the analysed objective. The magnitudes stand; the comparison
with theory does not. This is a known consequence of averaging covariance matrices. Its relevance to IBL is the caution that neurons are
not aligned across sessions.

## 4. Expected, surprising and unresolved

**Expected, and confirmed.**

- *Independent latents with orthogonal loadings.* The analytic eigenvalue rule matches the exact population solution
  in every such cell, including nonstationary latents once windowed moments are used (A36, A39 cases e, f and h).
  This is guaranteed by the block structure.
- *Whitening.* CCA does not rescue a weak latent from a persistent nuisance; it is worse than RRR (A35, A36, A40).
- *Privileged information.* Large gains come only from it: a good nuisance proxy, or labels (A40).
- *Pooling environments.* It helps when loadings are aligned (A43). The note's comparison with a −0.5 log10 E
  expectation is not valid, because that expectation assumes a weak latent and the simulated methods are not the
  analysed objective (mathematical-ML review).
- *The prior is too small to be found.* A prior-sized latent planted into real activity is found by the registered
  30 s subspace at the null rate, and the real prior is about 8 times below the recovery strength in like-for-like units (A41). This was the
  variance budget's qualitative claim, and A41 gives it a number. But PCA and the 0.5 s subspace do no better, so
  temporal prediction specifically is not isolated as the cause.
- *Slow states.* Nonstationary or lapse-acting slow states do not produce the history association at A23's detrend
  (A34).

**Surprising.**

- *Overlapping loadings move the boundary.* The exact boundary is lower than the rule's in most non-orthogonal cells,
  and recovery becomes gradual (A36). At the rule's predicted boundary, recovery is already about 0.7.
- *Correlated or coupled latents break the rule in qualitatively new ways* (A39):
  - high normalised recovery at negligible absolute R²;
  - recovery that is non-monotone in the variance ratio;
  - inherited predictability;
  - recovery through a downstream observable;
  - a rotating nuisance loading that consumes two encoder dimensions. Here the rule is too optimistic, by up to 2.3
    log10 units.
- *Estimation can fail where the population succeeds* (A37 case 1). With the population optimum recovering z at
  rank 2, estimation still fails at 200,000 samples. The sample size needed tracks 2p/λ_z (post hoc), not N_eff.
- *Removing short windows' means changes the target.* It absorbs a slow nuisance (A37); this is a change of estimand,
  not of precision.
- *Differencing's large population gain vanishes at N = 20,000* (A40).
- *A contaminated nuisance proxy leaks the latent of interest* (A40). An analysis adjusting for a movement measure
  that partly reflects the latent would show this as spurious success.
- *A network can match the linear objective's loss and still miss the weak latent* (A42). Linear history models
  recover it.
- *The 30 s subspace has no consistent advantage over PCA or the 0.5 s subspace* for a slow, prior-like planted latent
  (A41).
- *The session-time mode decelerates and stops about 7 minutes before the task ends.* It follows elapsed time, not
  trials (A44). That reversed A32's reading.
- *With many donors, the post hoc mouse-specific lean appears with detrend, not without* (A31). That contradicts A28's
  descriptive reading.
- *The variance-budget margin has two problems* (A29 stage 2 and the separate review):
  - it omits a decodability factor;
  - neither form predicts entry rank well. The registered form predicts too many entries; the corrected one places
    real entries too late.

**Unresolved.**

- *Whether the session-time mode is neural or recording-related.* A33 removed the main argument for recording (A25's
  amplitude finding does not reproduce); A32 and A44 show the mode is time-driven and decelerating.
- *Whether any part of the history association is mouse-specific.* The pre-specified test says no; a post hoc lean
  says perhaps 5 percentage points.
- *Why the margin fails.* Overlap with drift directions and window decoding are untested hypotheses.
- *Whether the A37 threshold regularity has a derivation.* The separate review notes that the relevant
  random-matrix result for ridge-whitened lagged objectives with dependent data is open.
- *Whether real neural data show the A39 phenomena,* especially recovery through downstream observables and
  dimension inflation by drifting loadings.
- *The A34 anomaly at the 5 min detrend.*

## 5. Which methods succeed under which conditions

"Succeeds" means that normalised population recovery exceeds 0.5, and that it survives finite samples where that was
checked. The variance ratio is relevant ÷ strongest nuisance.

| Condition | RRR (registered) | CCA (whitened) | PCA | Multi-horizon sum | Differencing / innovations | Nuisance proxy (privileged) | Labels (privileged) |
|---|---|---|---|---|---|---|---|
| Independent latents, orthogonal loadings, nuisance more persistent | only above a ratio of about 1, lower with short horizon and slow z | worse than RRR | only if more variance than the nuisance | never better than the best single horizon | differencing: population yes, finite N no; innovations +0.06 | yes, in proportion to quality, steep near 1 | yes if label weight ~ nuisance eigenvalue; labels alone suffice |
| Overlapping loadings | gradual; boundary usually lower than the rule's | same pattern | same pattern | not tested separately | not tested | not tested | not tested |
| Latent coupled to or correlated with nuisance | non-monotone, or recovered because it is mostly the nuisance | same | same | not tested | not tested | contaminated proxy leaks z | not tested |
| Latent drives a strong observable | recovered through the observable, even at low variance | same | yes | not tested | not tested | not tested | not tested |
| Rotating nuisance loading | fails where the rule says success (nuisance takes 2 dimensions) | same | not affected the same way | not tested | not tested | not tested | not tested |
| Rank at or above the number of latents | always | always | always | always | n/a | n/a | n/a |
| Finite samples, population recovers | needs N of about 2p/λ_z (post hoc); in-sample recovery badly inflated | similar | similar | no finite-sample advantage | fails | not tested | yes at 10% labels |
| Several aligned environments | pooled gain −0.2 to −0.8 log10 at E = 10 | — | — | — | — | — | — |
| Misaligned environments (60°) | fails on held-out environments | — | — | — | — | — | — |
| Nonlinear networks (pilot) | linear k = 2 recovers | — | — | — | — | — | — |
| Real recordings (A41 planting) | 30 s subspace detects ≥ about 1% planted share (1.55% budget units); real prior 0.19% | — | about the same as RRR | — | — | — | the planted direction itself detects 0.05% |

In the "nonlinear networks" row, the networks lose z where linear RRR recovers it, and linear history models recover
z. The table summarises the result notes in `METHODS_STUDY.md`, and those notes are the authority.

## 6. Counterexamples to the theory

The "theory" here is the simple rule: the encoder keeps the latents with the largest per-latent eigenvalue, scored
by variance, persistence at the horizon, noise and ridge. Its counterexamples, all in the exact population solution:

1. *Overlapping loadings* (A36, A39 case a). The boundary is wrong by up to 1.1 (RRR) and 1.7 (CCA) log10 units,
   usually in the latent's favour.
2. *A rotating nuisance loading* (A39 g). The rule is too optimistic by up to 2.3 log10 units.
3. *A latent driving a strong observable* (A39 d). The rule is too pessimistic by more than 2 log10 units.
4. *A latent driven by a slow nuisance* (A39 c). It is recovered at every ratio, because it is mostly the nuisance.
5. *Correlated innovations* (A39 b). Recovery is non-monotone in the variance ratio.
6. *Finite samples* (A37 case 1). The population optimum recovers the latent and the estimate does not.
7. *The A29 margin as applied to real data.* It omits decodability and over-predicts entry.

Separately, the normalised recovery metric can report success where the latent is barely present in the data
(A39). Every recovery claim therefore needs the absolute R² beside it.

## 7. Potential contributions: established and speculative

The separate review's novelty audit (`research/predictive_relevance/NOVELTY_AUDIT.md`) and my own reading agree on
the main point. The general statement, "predictive relevance is not computational relevance", is established in
several literatures:

- subspace identification (weightings decide which states survive order reduction);
- slow-mode kinetics (TICA/VAMP);
- slow feature analysis;
- weak factors;
- contrastive learning (feature suppression);
- reinforcement learning (exogenous noise);
- neuroscience (PSID and DPAD).

The eigenvalue rule is a form of weighted Hankel truncation, and its CCA version a corollary of the Gaussian
information bottleneck. The separate review also judged the precise thesis to be close to a tautology, with the same
logic as the impossibility of unsupervised disentanglement. I did not verify the citations independently.

**Established and useful, but not new:**

- the population rule and its orthogonal-case exactness;
- whitening's failure against persistent nuisances;
- proxy residualisation and supervision;
- coherent pooling.

**Defensible as a contribution in a neuroscience paper:**

- *A quantitative account of the P2 null's size side* (A41). Planting through the registered pipeline shows that the
  prior is far below what the recordings let any of the tested subspaces detect. This is a "recoverability
  certificate" for the null, a framing the separate review also identified. Its weaknesses:
  - random loadings for the plants;
  - a privileged reference with a 10% false-positive rate;
  - no separation of temporal prediction from variance ranking.
- *A careful negative.* The history association is null-relative, largely shared across mice, partly
  movement-related, and not explained by tested slow states.
- *The session-time mode's description.* It is time-driven, decelerates, and stops before the end of the task.

**Speculative; would need new work:**

- *A finite-sample theory* for ridge-whitened lagged objectives with dependent latents. The A37 regularity matches
  known spiked-model results for the independent case. The open part, according to the separate review, is
  temporally dependent data with ridge whitening.
- *Recovery under non-ergodic nuisances* (random-walk or long-memory drift, drifting loadings). The separate review
  rates this the best balance of novelty and tractability, and notes that a random walk's windowed variance never
  concentrates.
- *A catalogue of the A39 failure modes* as a characterisation of when the rule fails. Useful, but each phenomenon
  follows from the covariance structure. The novelty would lie in the systematic treatment and the metric warnings,
  not the phenomena.
- *History-window encoders as a positive method.* A42's linear history result is suggestive, but it is a single
  post hoc reading in a pilot.

## 8. Failed jobs, invalid analyses and outstanding tasks

**No job failed in the end.** Every specified analysis ran to completion with 0 errors. Problems met on the way:

- *Gate G1 failed on its first run* for one model, at a lag where the Monte Carlo error is itself large. A diagnostic
  with 10 times the data passed. Both results are kept.
- *The original-sorting download first rejected the metrics file.* It is stored in a revision folder. The check was
  corrected to verify one metrics row per cluster, and the files refetched.
- *A35's held-out recovery metric was inflated by chance* at small ceilings, which the smoke test showed. The primary
  metric was switched to population recovery before the run, as a recorded amendment.
- *Machine overload.* Load reached 186 on 16 cores. A33 got a third of a core, and I lowered the A31 and A29 stage 2
  workers' priority. The simulation agents capped themselves at 3 to 4 workers.
- *A41* switched to a faster fitting path mid-run. It was verified bitwise identical, but adopted after interim
  results had been seen. A42's run was restarted once, and orphaned workers were stopped.
- *One of my commits accidentally included two files another agent was editing.* I undid it before pushing and
  recommitted only my file. No pushed history contains it.

**Analyses whose verdicts are void or not interpretable as specified:**

- *A30's pre-specified full movement model.* It is numerically invalid: the squared covariates blow up on held-out
  folds. A post hoc version without squares replaces it, recorded before it ran (§2).
- *A34's pre-specified rule.* It is vacuous: no simulated slow state was at a plausible strength.
- *A37's primary test of sample size against N_eff.* It could not be estimated, because nothing was recovered in case
  1. The script's automatic verdict there is meaningless.
- *A29 stage 2's post hoc corrected reading.* "Predicts" is produced by double censoring, and its rule's
  "within 3 ranks" criterion was dominated by sessions with no entry.
- *A29 stage 2's observed-entry criterion.* Its false-positive rate under the null was not computed.

**Not done, by design or for lack of means:**

- *A true re-sort with drift correction* would need the raw 30 kHz data and a GPU. A33 instead compares the two
  existing IBL sortings.

**Problems the reviews found in the analysis record itself** (beyond the manuscript):

- *A41.* The planted-direction reference's null false-positive rate is 10.4%. "5 to 8 times" mixed units. A41 does
  not isolate temporal prediction from variance ranking. All three are recorded in addenda to `METHODS_STUDY.md`.
- *A37.* The threshold constant's full range is 0.96 to 3.30, not 1.7 to 2.1. Its regularity is a known spiked-model
  result. Case 4's fall with N is an estimand effect.
- *A43.* Its comparison with a −0.5 log10 E expectation is invalid.
- *A36.* Its "floor" is a property of the grid.
- *Timing.* Some note headers carry times later than their commits, and G1 is called "pre-declared" in one place,
  although its diagnostic was added after its failure. These are imprecise timestamps in the record, not changes of
  analysis.
- `CLAIMS.md` is stale relative to the overnight results.

**Outstanding:**

- *The manuscript agent's fixes for the reviews:* see §10.
- *Unresolved review items,* listed in §10 for you to decide.
- *Revising `CLAIMS.md` and `RESULTS.md`.* I have not changed their claims. Suggested changes are listed in §9 for you
  to approve.

## 9. Recommended next direction

These are my recommendations. The decisions are yours, as you asked.

**On the manuscript.** The completed results favour a neuroscience-centred paper with a mathematical explanation,
the first or fourth of your four directions. Three findings carry it:

- the registered test failed;
- A41 shows from the recordings themselves that the prior is far below what any of the tested subspaces detects,
  though not that temporal prediction specifically is to blame;
- the history and session-mode findings are characterised carefully, including their nulls.

The methodological material belongs in it as an explanatory framework and a set of cautions, without novelty claims:

- the rule;
- where it breaks;
- the finite-sample gap;
- the leakage of a contaminated proxy.

A separate methods paper is justified only if one of the speculative items in §7 produces a real result. Non-ergodic
nuisances look most promising.

**On the next computations,** in order of value:

1. *Strengthen A41's certificate.* Plant along realistic loadings, for example the real prior's estimated loading, or
   loadings drawn to match its overlap with the drift directions. Compute the null rate of A29's entry criterion.
2. *Test history-window encoders on the real data.* Suggested by A42 and by the separate review. Specify it first, as
   a fresh exploratory analysis.
3. *If you pursue the methods direction,* start with recovery under non-ergodic nuisances. That would test the
   expected-covariance estimand used for random-walk drift in A39 and A43, which the separate review shows can
   misrepresent single sessions.

**Suggested changes to `CLAIMS.md`,** not made:

- *Claim 4:* add that A41 makes the budget quantitative for the P2 null (real prior about 8 times below recovery
  strength), while A29 stage 2 shows the margin does not predict entry rank.
- *Claim 5:* add A32, A44 and A33. The mode reproduces across sortings; the amplitude finding does not; the status
  moves from "leans towards a recording contribution" to "origin open".
- *Claim 8c:* add A31's "not detected" with many donors, and the post hoc detrended lean.
- *Claim 8d:* add that A34's nonstationary and lapse states do not produce J0 at A23's detrend.

## 10. The manuscript

**The archive.** The report as it stood before the rewrite is preserved in full:

- it is in `report_archive/2026-12-06_pre_rewrite/`, with source, figures (force-added, because the originals were
  gitignored), bibliography, the compiled PDF, the PDF as committed, and `ARCHIVE_README.md` with build instructions;
- it was archived at commit `1f79656`, with tag `report-archive-pre-rewrite-2026-12-06` (source commit `f7ddbc7`);
- it was checked to compile.

**The provisional manuscript.**

- *Where it is.* Branch `manuscript-rewrite`, final commit `907a451`, pushed. The files are under `manuscript/`:
  `main.tex`, `sections/`, `appendices/`, `references.bib`, `figures/`, `scripts/make_figures.py`,
  `scripts/verify_equations.py` and `main.pdf`.
- *Build.* I rebuilt it from a fresh copy of that commit: 72 pages, no LaTeX warnings, no undefined references or
  citations.
- *Structure.*
  - The main text, about 30 pages: introduction; framework (the population objective and per-latent eigenvalues, with
    no novelty claimed); methods; horizon results; why the test is hard to interpret (capacity, identifiability,
    movement and slow states, the session-time mode); the simulation study; implications; discussion; conclusion.
  - The appendices: A, the ID mapping; B, derivations; C, the registered study; D, the history follow-ups; E, the
    session-time mode; F, the simulations; G, the chronology.
- *Every section is labelled provisional.*
- *`manuscript/NOTES.md`* has nine parts:
  - (a) the provisional thesis;
  - (b) the ID mapping;
  - (c) the changes from the archived report;
  - (d) provisional or unsupported claims;
  - (e) pending results (now none);
  - (f) the literature assessment;
  - (g) an assessment of your four directions;
  - (h) problems found in the analysis record;
  - (i) open review items.

**How the thesis is now stated.** It changed during the night as results came in and the reviews landed. That is how
you asked the two strands to interact: results shaped the thesis, not the reverse.

- The registered null is consistent with the variance budget, and *overdetermined*. A prior-sized latent along
  random loadings is missed by every low-rank summary tested (30 s RRR, 0.5 s RRR and PCA alike). On the
  mathematical-ML reviewer's spiked-model estimate, it would be near or below a single session's detection threshold
  even if ranked first.
- So the null says little about whether a block belief is represented. The data do not separate temporal prediction
  from variance ranking.
- "Predictive relevance is not computational relevance" is offered as a hypothesis, shown for linear RRR under
  stated assumptions, not as the contribution.

**The adversarial reviews.** Three independent reviewers read the same frozen draft (`ada6c1b`): mathematical ML,
computational neuroscience, and reproducibility and integrity. Their full reports and check scripts are in
`reports/reviews_2026-12-06/` (commit `bd5ca84`).

- *Mathematical ML.*
  - Correct: the core propositions (the population RRR solution; the RRR, CCA and PCA eigenvalues for independent
    orthogonal latents; the rank-1 boundary formula).
  - Not correct: an over-generalised horizon argument (at rank k a latent is excluded at long horizons only if at
    least k competitors are more persistent); the A43 yardstick; the abstract's orthogonality condition.
  - Also flagged: the post hoc N* regularity is a known spiked-model result; the metric's inflation at small
    ceilings; the random-walk estimand.
- *Computational neuroscience.* The decisive point: A41 cannot separate temporal prediction from variance ranking. It
  also found under-reported A14 and A27 caveats, the A21 framing, and several judgement items:
  - previous-trial carry-over;
  - GLM-HMM engagement states;
  - a cross-probe test of the session-time mode;
  - "cortical" in the title;
  - crediting Findling et al.
- *Reproducibility and integrity.* It checked 121 numbers: 98 match, about 20 shift emphasis and 4 are wrong. The build
  is clean. The critical finding: the main text described A21 with numbers from the bug-fix rerun, not the
  confirmatory run (gate false positives 0.69 to 0.99 before the data; H1 +0.0002, Holm 0.91, inconclusive). It also
  found:
  - the post hoc status of the A41 reference;
  - the A37 constant's full range;
  - a mis-filtered A37 figure;
  - an ID map that merged pre-specified and post hoc statuses.

**What was fixed.** I checked the key claims myself before passing them on: the A41 rates, the A21 gate numbers and
the A37 table. The manuscript agent fixed every item that needed no new computation and could be verified. Its
mapping of fixes to review items is in its NOTES and commit messages. Where a review exposed a problem in the
analysis record itself, I added dated addenda to `METHODS_STUDY.md` rather than editing earlier notes, and I
corrected this report.

**What was not fixed,** and needs your decision or new work:

- *New analyses suggested by the reviews:*
  - previous-trial event regressors;
  - GLM-HMM state covariates;
  - a cross-probe test of the session-time mode;
  - sequence-level tests for the prior gate and P3;
  - planting along realistic or drift-aligned loadings, with a full-population decode;
  - per-window recovery distributions.
- *Citations the manuscript agent could not verify in time.* They are recorded as leads in NOTES, not cited: CEBRA,
  Morcos and Harvey, Akrami, Urai, Gallego, Misra, Xue and others.
- *Inconsistencies in the record:* timestamps, and the G1 "pre-declared" wording. The manuscript agent also reports two
  things I have not verified:
  - A24's "about a fifth" compared a sequence mean with a mouse median;
  - the A43 note's drift comparison does not reproduce from the committed boundaries.
- *The framing questions:* the paper's thesis, its novelty claims, and whether to split it. Both the manuscript agent
  and the neuroscience reviewer find that only your direction (i) is well supported: an empirical paper with a
  mathematical account of why the test failed, narrowed as the reviews suggest. My reading in §9 agrees. That
  decision is yours.

## 11. Commits and locations

**Branches.**

- `redesign-a21`: all analyses, records and this report, pushed. Tonight's commits run from `37740cc` (the
  follow-up specification) to the commit that adds this section.
- `manuscript-rewrite`: the provisional manuscript, final commit `907a451`, pushed. It branched from `redesign-a21`
  at `4dee202`.
- Tag `report-archive-pre-rewrite-2026-12-06`: the archived report.
- `master` and the freeze tag were not touched.

**Key commits on `redesign-a21`, in order.**

| What | Commit |
|---|---|
| Follow-up specification (A29 stage 2, A30 to A35) | `37740cc`, `b295e96` |
| Methods-study specification (A36 to A44) | `f7ddbc7` |
| Report archive | `1f79656` |
| Simulation core and gates | `c9fbd77` |
| A32 and A35 results | `62b80fb` |
| A44 | `9b7108f` |
| A34 | `279b507` |
| A39 and A40 | `2c9609c` |
| A36, A37, A38 | `22e11dc`, `9d70371`, `0735025` |
| A41 | `e7738c4` |
| A31 | `c1fa36e` |
| A29 stage 2 corrected-margin specification, then results | `0f66319`, `9e890cc` |
| A43, A42 | `1a9dc33`, `3ecc274` |
| A33 | `265ecd4` |
| A30 failure and post hoc specification, then results | `d681d4b`, `c3bde71` |
| Addenda after the reviews | `05b6454`, `1c7b36c`, `de6e010` |
| Reviews | `bd5ca84` |
| Separate methods-theory review (not mine) | `a350869`, `01c3e03`, `d25ce5d`, `9f43afc` |

**Where things are.**

- *Records:*
  - `AMENDMENTS.md`: the specification and notes for A29 stage 2 and A30 to A34, at the end;
  - `METHODS_STUDY.md`: A35 to A44, the amendments and the review addenda.
- *Empirical outputs:* `results/a29/` (`stage2*`), `results_a30/` (including `nosq/`), `results_a31/`, `results/a32/`,
  `results/a33/`, `results_a34_gate/`, `results/a35/`, `results/a44/`.
- *Simulation outputs and figures:* `results_sim/` (`gates.json`, `a36` to `a43`).
- *Recovery-boundary maps:*
  - `results_sim/a36/fig_a36_phase_*.png`;
  - `results_sim/a39/fig_a39_*.png`;
  - `results_sim/a40/fig_a40_proxy_boundaries.png`;
  - `results_sim/a43/fig_a43_boundaries.png`.
- *Learning curves:* `results_sim/a37/fig_a37_*.png` and `results_sim/a42/fig_a42_recovery.png`.
- *Planting:* `results_sim/a41/fig_a41_*.png`.
- *Scripts:* `scripts/56` to `63` (follow-ups), `scripts/67` to `71` (simulations), `scripts/72` (A44), `scripts/73`
  (A29 stage 2 corrected margin), `scripts/74` (A30 without squares).
- *Code:* `src/pns/followups.py`, `src/pns/predsim.py`, `src/pns/predsim_ext.py`, with tests in `tests/`.
- *The separate methods-theory review:* `research/predictive_relevance/`.

## Correction (added 2026-12-06, afternoon)

In §2, under A44, "the real task end is not special … (p = 0.006)" misreads the A44 result note. Per
`METHODS_STUDY.md` (A44 result note) and `results/a44/summary.json`, the real task end showed a *small additional
flattening* relative to cross-fitted pseudo-boundaries within the last 40% of the task (median percentile 0.19; 12 of
14 sessions below 0.5; sign test p = 0.006), small next to the within-task deceleration. This is weak evidence for some
task-linked contribution and leaves the mode's origin open. Found by the accuracy review of the course report; the text
above is left as written.
