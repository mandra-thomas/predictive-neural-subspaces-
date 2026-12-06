# How the overnight experiments relate to theory (A29 stage 2, A36 to A43)

Written 2026-12-07 from results available at about 06:00. It reads outputs only. It does not change any
specification, script or result, and it was not sent to the computational agent. Results still running when this
was written are marked as such; the comments below should be checked against the final outputs.

For each experiment this note says what theory predicts and whether the result so far matches. It also separates
results that merely reproduce known phenomena from those that are informative, flags implementation or estimand
issues, and lists missing experiments that would discriminate between explanations. "Framework §n" refers to
`MATHEMATICAL_FRAMEWORK.md`.

## Summary

| Experiment | Theoretically informative? | Main comment |
|---|---|---|
| A29 stage 2 | Partly; it tests a margin with a missing factor | The margin omits decodability (about 0.08), so the predicted entry rank is biased low (Framework §4.3) |
| A36 orthogonal cells | No: exact agreement is guaranteed | The rule equals the exact solution identically (Framework §3.1); 960 of 1,440 cells have rank at least the number of latents and are trivially recovered (§5.1) |
| A36 non-orthogonal and three-nuisance cells | Yes | This is where the rule can fail; it is the useful part of A36 |
| A37 cases 1–3 | Mildly | Consistency predicts them; the effective-sample-size comparison cannot separate the candidate formulas |
| A37 case 4 | No, unless reported relative to chance | "Recovery falls with N" is decay from chance level to the population value (§9.1) |
| A38 | Confirms an elementary prediction | The rescue demonstration is exactly the Gordan condition (§6.2); matched-capacity results are case-dependent (§6.3) |
| A39 (a)–(c), (g) | Yes | Non-commuting cases; (g) shows rule failures up to 2.3 log units |
| A39 (d) | Probably little | Indirect influence helps only by making the latent visible in a high-variance direction (observation E4) |
| A39 (e), (f), (h) | Estimand concern | Expected-covariance estimand is unrepresentative for random-walk nuisances (§8.1) |
| A40 zero contamination | No: closed forms reproduce it exactly | Boundaries match the formulas with factors one minus the proxy reliability, squared, and one minus the proxy reliability to two decimals |
| A40 contamination, labels | Yes, mildly | Contamination trade-off and supervision thresholds are the informative parts |
| A41 | Yes, the most informative for the neuroscience | Part 1 gives the real spectra; part 2 is the empirical test of the account |
| A42 | Uncertain | No theory of what nonlinear predictive objectives select under a budget |
| A43 | Partly | Pooled whitening is coherent; the coherent-averaging result is expected; the random-walk variant has the estimand concern |

## A29 stage 2 (running)

**Prediction.** The registered margin $\ln(\rho^2V/\lambda_d)$ omits the factor $R^2_\lambda$ (Framework §4.1). On the
16 sessions the median pseudo-corrected single-bin $R^2_\lambda$ of the prior is 0.079, so the margin is optimistic by
about 2.5 nats. In stage 1 the corrected margin left 8 of 176 cells positive, against 38.

**Expected reading.** Predicted entry ranks $d^\star$ will be too small. If observed entry ranks are mostly censored at
21, the comparison will read "not predictive" partly because of the missing factor. A post hoc corrected $d^\star$
would separate the two, using $\rho^2VR^2_\lambda$, or better the exact population planting curve (Framework §4.2).

**Second issue.** Six of 16 sessions have a pseudo-corrected $V\le0$, which puts the margin at its floor regardless of
rank. With the 4-trial stimulus memory as target this is less severe.

## A36

**Orthogonal cells.** The rule and the exact solution agree to numerical precision in every cell. This is guaranteed
by the diagonalisation in Framework §3.1 and adds nothing beyond gate G2. Two-thirds of cells have rank at least the
number of latents and are recovered trivially (Framework Proposition 5.1).

**Informative part.** The non-orthogonal ($c = 0.5$) and three-nuisance designs, where eigenvectors mix. There the
useful outputs are the size and sign of exact-minus-rule differences and their mechanism. A good mechanistic check
would compare the exact boundary with the isolated-latent eigenvalue $\rho^2VR^2_\lambda$, which includes the overlap
through $R^2_\lambda$, rather than with the orthogonal rule.

**Metric caution.** The summary reports 188 RRR boundary cells where the random-subspace 95th percentile of normalised
recovery is at least 0.5. Near a boundary with strong latents at $p = 20$, the "recovered" criterion (at least 0.5 and
above chance) is then dominated by the chance condition.

## A37 (not yet run when written)

- Cases 1 and 3 are consistency. Case 2 should show recovery near zero at every N.
- **Case 4** ("recovery falls with N") is the decay from random-subspace chance to the population value 0
  (Framework §9.1). Report recovery minus the chance level, or the probability that the estimate's top direction is
  z's, for it to say anything. Near the boundary, eigenvector swaps between nearly tied directions give the
  informative behaviour, and a Davis–Kahan swap-probability estimate would predict it.
- **Effective sample size.** The pre-specified formula (the first one displayed below this list) is the effective
  sample size of z's own variance. The leakage term that mixes z and d has the second one (Framework §9.3). With
  d's timescale fixed and z's timescale swept, the two are monotonically related, so the logistic comparison cannot
  tell them apart. It can only say whether z's timescale matters in the predicted direction.
- **Trajectory count.** With stationary latents, m trajectories of length n and one of length mn should agree,
  except through per-trajectory mean removal of the timescale-500 nuisance when n is short. This is the stationary
  shadow of the non-ergodic effect in Framework §8.
- **Finite-sample bias.** The finite-sample literature agent's derivation predicts a variance-ranked bias of order
  p times the noise variance divided by N in unwhitened lagged objectives, nearly neutral after whitening at small
  lambda (Framework §9.1). The sweep over lambda in A37 could show it: larger lambda should favour high-variance
  directions at small N.

The two effective sample sizes in the effective-sample-size item above are, for $z$'s own variance and for the leakage
term that mixes $z$ and $d$,

$$N\,\frac{1-\rho_z^2}{1+\rho_z^2} \qquad\text{and}\qquad N\,\frac{1-\rho_z\rho_d}{1+\rho_z\rho_d},$$

where $\rho_z$ and $\rho_d$ are the lag-one autocorrelations of $z$ and $d$, set by their timescales $\tau_z$ and
$\tau_d$.

## A38

The demonstration found a configuration where uniform multi-horizon weighting recovers $z$ and no single horizon does.
A fast strong nuisance wins at $h=1$ and the slow nuisance from $h=2$ or $h=4$ onwards, while $z$ is never first. That
is the Gordan condition of Framework §6.2 (and check V6), predicted analytically. A38's analytic baseline (a single
nuisance can never be beaten by aggregation) is the one-nuisance case of the same theorem. The per-horizon
normalisation check (constant rescaling under stationarity) is correct and exact.

The remaining informative question is how often the rescue configuration arises in realistic parameter ranges, and the
non-commuting case. At matched capacity, neither shared nor separate encoders dominate (observation E2), so any
aggregate comparison will depend on the parameter grid.

## A39

**(a)–(c), non-orthogonal loadings, correlated innovations, coupled dynamics.** Informative, because the scalar rule
can fail here (Framework §4.4). Correlated innovations add a leakage route: a nuisance-dominated encoder carries part of
$z$'s information without selecting it, so "recovered" at 0.5 can be reached by leakage.

**(d) indirect influence.** My small exploration (observation E4) found that a low-variance latent driving a fast,
observed latent is recovered only once the driven latent's variance exceeds the nuisance's. At that point PCA recovers
it as well, so predictive objectives gain no advantage there. A latent poorly decodable from $x_t$ cannot be a good
predictor whatever its causal influence, because its contribution is bounded by $R^2$ (Framework §4.1).

**(e)–(h), nonstationary.** The boundaries reported so far are computed at the expected windowed covariance (200
windows of 20,000 bins), and for (e), (f) and (h) the rule agrees exactly with this "exact" solution. For (h), the
random walk, that agreement is under an estimand that does not represent single windows: the windowed nuisance
variance has coefficient of variation 0.894 at any window length. In a matched exploration (observation E3), recovery
at the expected covariance was 0.016 while 66% of windows recovered $z$, and the share recovered is predicted in closed
form (observation E6). I recommend adding the per-window distribution of population recoveries. Case (g), rotating
loadings, already shows real rule failures: exact minus rule up to +2.0 (RRR) and +2.3 (CCA) log units at $k=2$, $h=16$.
Rotation spreads the nuisance over two directions, so the scalar rule, which assigns it one eigenvalue, mispredicts.
That is the informative nonstationary result, and it connects to the drifting-loading conjecture of Framework §8.2.

## A40

**Zero contamination.** The exact boundaries are reproduced by closed forms (Framework §7.4). Same-time residualisation
gives log10 boundaries 0.02, −0.18, −0.56, −1.41 and −3.33 at proxy qualities 0.3, 0.5, 0.7, 0.9 and 0.99; the
formula with nuisance lagged covariance scaled by $(1-r^2)^2$ gives the same values to two decimals. Conditioning on the
current proxy matches the $(1-r^2)$ formula to within 0.01. These results reproduce known algebra.

**Informative parts.**

- The contamination trade-off, where adjustment removes part of z and injects proxy-borne nuisance into z's
  direction.
- The supervision threshold for multi-task RRR, which is a secular-equation boundary and elementary in the commuting
  case.
- The finite-sample label-fraction results.

Differencing's boundary at −2.71 is consistent with the spectral criterion of Framework §7.3. Its noise cost (white
noise becomes MA(1) noise competing in every direction) should show up at higher noise.

**Missing arm.** A temporally smoothed proxy. For a slow nuisance, smoothing raises reliability from 0.5 to 0.97 and
lowers the nuisance eigenvalue about 50-fold beyond raw-proxy residualisation (observation E1). This is the practically
relevant version for drift proxies.

## A41

**Part 1, descriptive parameters.** These are the most useful numbers produced overnight for the theory.

- The slow mode explains a median 12% of variance (34% in the 30 s-window slow component).
- Its spectral slope is −0.8 (interquartile range −0.89 to −0.67): long-memory, but much flatter than a random walk's
  −2.
- Its autocorrelation stays at 0.87 at 1,200 bins.
- The prior's autocorrelation is 0.77 at 60 bins and crosses zero near 240 bins, so its power is concentrated near the
  block-alternation timescale.
- The prior's pseudo-corrected share is 0.19%.

A back-of-envelope spectral comparison (Framework §7.3) runs as follows. A $1/f^{0.8}$ process over a session of about
8,000 bins puts roughly a tenth of its power in the prior's band. So even an ideal band-pass at the prior's timescale
leaves the slow mode about 6 to 10 times above the prior, before considering the prior's low single-bin
decodability. This supports the reading that no unsupervised linear temporal filter would have rescued the prior
against the slow mode. It is an estimate, not a test: it assumes orthogonal loadings and a single slow direction.

**Part 2, planting in real activity.** Directly informative. One caution: the consistency rule compares variance shares,
but recovery depends on $\rho^2VR^2_\lambda$. A planted latent along a random loading has an $R^2_\lambda$ set by that
loading's alignment with the background, which may differ from the real prior's. Reporting the planted latents'
single-bin $R^2_\lambda$ next to their variance share would make the comparison with the real prior's
$R^2_\lambda\approx0.08$ exact. The population-planting version (Framework §4.2), with no refitting, would separate
objective-level from finite-sample failure in the same sessions at negligible cost.

## A42

No theory predicts what a nonlinear bottlenecked predictor keeps. The closest literature is feature suppression in
contrastive learning, where suppression also arises from optimisation and loss saturation, not only from the budget
(Review §3). Results will be informative mainly as an existence check, and will be hard to generalise. The flagged
optimisation check (networks worse than RRR) is essential.

## A43

The implementation whitens every environment with the pooled input covariance, which is coherent. Coherent averaging
of a shared latent against environment-specific nuisance directions is expected (the specification says so). The
informative parts are misaligned loadings (rotation by 30° and 60°) and the held-out environment. The random-walk
variant should report per-window or per-environment distributions, as for A39 (h). With random-walk nuisances, pooling
can push recovery probability either way, depending on whether the mean nuisance strength is above or below the
recovery threshold (Framework §8.1).

## Missing experiments that would discriminate between explanations

1. **History-window encoders.** Run lagged RRR and CCA with a past window, the subspace-identification form, on the
   simulations and on the 16 sessions. Theory (Review §2.2; Framework §7.2) predicts the following, and confirming it
   on data would be a clean, new positive result:
   - a window lifts a weak slow latent above faster nuisances such as movement;
   - it does not lift it above a slower, stronger one.
2. **Population planting in the real sessions** (Framework §4.2). This gives the exact objective-level entry strength
   of a prior-like latent per session in minutes, and separates objective failure from estimation failure. Pair it with
   A41 part 2.
3. **Frequency-domain dominance check.** Compare the prior's contribution (V times the prior's spectral density) with the eigenvalues of the
   activity's cross-spectral density across frequencies (Framework §7.3). This tests directly whether any linear
   temporal filter could have selected the prior.
4. **Rank decay of the slow component.** Do the leading lagged eigenvalues of the session-time structure fall like
   one over k squared (a drifting direction, Framework §8.2) or drop after one or two (a fixed direction)? This decides whether
   the non-ergodic direction (Research Direction 2) applies to these recordings.
5. **Session-length dependence.** Plant a stationary latent in real sessions truncated to different lengths and test
   whether recovery falls with length, as the non-ergodic account predicts and the stationary account does not.
