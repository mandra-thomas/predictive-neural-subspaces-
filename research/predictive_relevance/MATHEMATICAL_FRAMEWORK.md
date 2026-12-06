# Mathematical framework: predictive relevance, computational relevance and recoverability

Written 2026-12-06/07 (overnight) as part of the methods-theory review. It does not modify any project file. Every
numerical claim cited as "check V*" or "observation E*" is reproduced by
`code/verify_framework.py` (checks V1 to V11, all passing) or `code/explore_extensions.py` (observations E1 to E5),
with outputs in `code/out/`. Literature attributions are cross-referenced to `LITERATURE_REVIEW.md`, where the
reading level of each source is recorded.

## 0. How to read this document, and a summary

Every result is labelled with one of the following classes. They are used conservatively.

- **[Literature]**: an established result, with the source in `LITERATURE_REVIEW.md`.
- **[Elementary]**: follows in a few lines from standard linear algebra, convexity or the [Literature] results. I
  derived it here, and I would not claim it as a contribution.
- **[Verified extension]**: derived here, checked numerically, and not found stated in this form in the reviewed
  literature. That is weak evidence of novelty (Section 11 explains why).
- **[Proposed theorem]**: a precise statement I believe is true and partly argued, that still needs a proof.
- **[Conjecture]**: a precise statement with numerical support only, or none.
- **[Numerical observation]**: a computed fact in a specific model, with no claim of generality.
- **[Open]**: a question I could not resolve.

**Summary of the mathematics.**

- The population objective of the project's RRR is the classical weighted reduced-rank regression solution
  [Literature]. In the commuting case (independent latents, orthogonal loadings, isotropic noise), "which latent is
  recovered" reduces to ordering one scalar per latent [Elementary]. That scalar factorises into variance,
  decodability and persistence, with exponents that differ by objective. This factorisation is the cleanest way to see
  why whitening cannot fix a persistence disadvantage (Section 3).
- Outside the commuting case, a rank-one latent's own contribution to the RRR objective is exactly persistence
  squared, times variance explained, times ridge decodability (displayed below this list) [Elementary].
  **The A29 "variance budget" margin omits the ridge decodability factor.** On the 16 sessions this
  overstates the prior's contribution by a median of 2.5 nats (about 13 times) and turns 38 positive-margin cells into
  8 (Section 4.3). Stage 1's "inconclusive" reading is unaffected. Stage 2's predicted entry ranks are biased low.
- Competition between latents is purely a representation-budget phenomenon. At rank k at least K (the number of latents
  with nonzero lagged autocovariance), RRR loses no linear information about any latent, whatever the loadings,
  correlations or coupling [Elementary; Section 5]. The question is therefore one of *model reduction*, which connects
  it to balanced truncation and subspace identification [Literature].
- Exact necessary and sufficient conditions for exclusion at every horizon, for multi-horizon rescue, and for rescue
  by temporal prefiltering all follow from theorems of the alternative (Gordan) applied to per-latent eigenvalue
  curves or spectra [Elementary or Verified extension; Sections 3.4, 6 and 7.3]. In particular, a weak latent is
  excluded by *every* linear time-invariant prefilter followed by a variance objective if and only if its spectrum is
  dominated at almost every frequency by a convex mixture of nuisance spectra.
- Nuisance proxies are exactly tractable. Same-time residualisation at both ends multiplies the nuisance's lagged
  covariance by the square of one minus the proxy reliability, which explains A35's "conservative approximation". Temporal smoothing of a proxy for a
  *slow* nuisance raises its reliability from 0.5 to 0.97 in the A35 setting [Elementary/Numerical; Section 7.4].
- **For random-walk-like nuisances, the "expected windowed covariance" estimand specified for A39 (case h, and to a
  lesser degree f) and A43's drift variant can be badly unrepresentative.** In one case it gives recovery 0.016 while 66% of individual windows
  recover the latent. The windowed variance of a random walk does not concentrate: its coefficient of variation is
  the square root of 1/45 divided by 1/6, about 0.894, for every window length (Section 8).
- Finite-sample theory: once an excluded latent is excluded in population, its finite-sample "recovery" falls to
  chance. This is consistency under misspecification [Literature], not a phenomenon. The genuinely open finite-sample
  questions concern temporally dependent, ridge-whitened, lagged objectives with long-memory nuisances (Section 9).
- "Computational relevance" is not a functional of the distribution of the observations. So no unsupervised objective
  can be guaranteed to find relevant latents without an assumption linking relevance to observable statistics
  [Elementary; Section 10]. This is the precise form of the project's thesis, and it is the same logical structure as
  the impossibility of unsupervised disentanglement [Literature].

The isolated-latent contribution in the second item is

$$\rho^2 V R^2_\lambda,$$

where $\rho$ is the latent's persistence, $V$ the variance it explains and $R^2_\lambda$ its ridge decodability.

## 1. Setting and notation

### 1.1 Generative model

Latent state $s_t \in \mathbb{R}^K$ and observations $x_t \in \mathbb{R}^p$ follow a stable, stationary linear
Gaussian state-space model,

$$s_{t+1} = A s_t + \eta_t,\qquad \eta_t \sim \mathcal{N}(0, Q),\qquad x_t = L s_t + \varepsilon_t,\qquad \varepsilon_t \sim \mathcal{N}(0, R),$$

with the noises white and mutually independent. The stationary state covariance $\Sigma_s$ solves the discrete
Lyapunov equation $\Sigma_s = A \Sigma_s A^\top + Q$. Write

$$C(0) = \operatorname{Cov}(x_t) = L\Sigma_s L^\top + R,\qquad C(h) = \mathbb{E}[x_t x_{t+h}^\top] = L\Sigma_s (A^h)^\top L^\top\quad(h\ge 1),$$

and $C_\lambda = C(0) + \lambda I$. Observation noise enters $C(0)$ but not $C(h)$ for $h \ge 1$, because it is white.
This is the convention of `pns.predsim` and of `METHODS_STUDY.md`.

The *commuting case* is the special case in which the latents are independent AR(1) processes
($A = \operatorname{diag}(\rho_i)$, $Q$ diagonal), the loading columns $a_i$ are orthonormal, and $R = nI$. Latent
$i$ then has marginal variance $\sigma_i^2$ and lag-$h$ autocorrelation $\rho_i^h$, with $\rho_i = e^{-1/\tau_i}$.

### 1.2 Three distinct obstacles

The project's "identifiability versus recoverability" distinction needs one more split to be precise. For a
designated latent $z$ and a method $\mathcal{M}$ with representation budget $k$, there are three questions.

1. **Identifiability (a property of the model class and the data distribution).** Is z, or the linear functional
   of x that best estimates it, determined by the distribution of the observation sequence up to the symmetries we accept? For linear
   Gaussian state-space models the state is identified only up to an invertible linear change of basis. So "latent
   coordinate z" is not identifiable without further structure [Literature: stochastic realization theory]. In the
   commuting case with distinct persistences, the coordinates *are* identified up to scale, sign and permutation, from
   second-order temporal statistics alone (second-order blind source separation: AMUSE, SOBI, TDSEP) [Literature].
2. **Population selection (a property of the objective).** Does the population optimum of the method at budget
   k contain z's information? Define the *population recovery* as the ratio displayed below this list, which
   compares what the population encoder keeps about z with what the full activity carries.
3. **Finite-sample estimation (a property of the estimator and the data size).** Does the encoder estimated
   from N samples converge to the population encoder fast enough at the available N, given temporal dependence?

The population recovery of item 2 is

$$\mathrm{Rec}_\infty(z;\mathcal{M},k) = \frac{R^2(z \mid W_\infty^\top x_t)}{R^2(z \mid x_t)},$$

where $W_\infty$ is the population encoder and the estimate in item 3 is $\widehat W_N$.

The project's "recoverability" conflates 2 and 3. Section 5 shows that 2 is a budget (model-reduction) question;
Section 9 treats 3. A latent can be identifiable and still not selected. In the commuting case with distinct time
constants, every latent is identifiable, yet rank-$k$ RRR selects only $k$ of them. Conversely, a latent can be
selected without being identifiable as a coordinate: if two latents have equal $(\sigma, \rho)$, any rotation of them
is equally optimal (Section 4.4).

### 1.3 Recovery metric

For an encoder $W \in \mathbb{R}^{p \times k}$ the population $R^2$ of latent $j$ from $W^\top x$ is

$$R^2(s_j \mid W^\top x) = \frac{c_j^\top W (W^\top C(0) W)^{-1} W^\top c_j}{\operatorname{Var}(s_j)},\qquad c_j = \operatorname{Cov}(x_t, s_{j,t}) = (L\Sigma_s)_{:,j}.$$

It depends only on $\operatorname{span}(W)$. Normalised recovery divides by $R^2(s_j \mid x) = c_j^\top C(0)^{-1} c_j / \operatorname{Var}(s_j)$.
This matches `METHODS_STUDY.md` and A35. Because the metric depends only on the span, any orthonormalisation of the
encoder (as `pns.rrr` does with `orth(B_R V_d)`) is harmless.

## 2. Population reduced-rank (ridge) prediction

### 2.1 The solution [Literature: Anderson 1951; Izenman 1975; Reinsel and Velu; Mukherjee and Zhu 2011]

We predict $x_{t+h}$ from $x_t$ with $\hat x_{t+h} = B x_t$ and minimise the population ridge risk over
$\operatorname{rank}(B)\le k$. With $\mathbb{E}[x_t x_{t+h}^\top] = C(h)$,

$$\mathcal{R}(B) = \mathbb{E}\lVert x_{t+h} - Bx_t\rVert^2 + \lambda\lVert B\rVert_F^2 = \operatorname{tr}C(0) - 2\operatorname{tr}(B\,C(h)) + \operatorname{tr}(B C_\lambda B^\top).$$

Completing the square with $M = C_\lambda^{-1/2} C(h)$ gives

$$\mathcal{R}(B) = \operatorname{tr}C(0) - \lVert M\rVert_F^2 + \lVert B C_\lambda^{1/2} - M^\top\rVert_F^2 .$$

$\operatorname{rank}(BC_\lambda^{1/2}) = \operatorname{rank}(B)$, so by Eckart–Young the optimum makes $BC_\lambda^{1/2}$
the best rank-$k$ approximation of $M^\top$. With the singular value decomposition $M = U\operatorname{diag}(s)V^\top$,

$$B^\star = V_k V_k^\top C(h)^\top C_\lambda^{-1} = V_k\,\operatorname{diag}(s_{1:k})\,(C_\lambda^{-1/2}U_k)^\top,\qquad \mathcal{R}(B^\star) = \operatorname{tr}C(0) - \sum_{j\le k} s_j^2 .$$

Two precisions (both raised by the independent verification, `process/independent_verification.md`).
$\mathcal{R}(B^\star)$ is the minimum of the *penalised* objective. The prediction error itself is lower by
$\lambda\lVert B^\star\rVert_F^2$. The solution is unique only when $s_k > s_{k+1}$.

Three objects need to be kept apart.

- The **encoder** (the input-side representation, the row space of the optimal map, which the project decodes from)
  is the first subspace displayed below this list, in observation coordinates.
- The **output (predicted) subspace** (the column space of the optimal map) is the span of the top-k right singular
  vectors: the top-k eigenvectors of the output-side operator displayed below this list.
- The **whitened singular vectors** are directions in whitened coordinates. They are not representation
  directions in observation space until mapped by the inverse square root of the ridge-regularised covariance.

In symbols, the encoder and the output subspace of $B^\star$ are

$$\operatorname{span}(C_\lambda^{-1/2}U_k) = \operatorname{span}(C_\lambda^{-1}C(h)V_k) \qquad\text{and}\qquad \operatorname{span}(V_k),$$

where $V_k$ holds the top-$k$ eigenvectors of $C(h)^\top C_\lambda^{-1} C(h)$, and the whitened singular vectors $U_k$
become observation-space directions only after mapping by $C_\lambda^{-1/2}$.

The eigenvalues $s_j^2$ of $G = MM^\top = C_\lambda^{-1/2}C(h)C(h)^\top C_\lambda^{-1/2}$ are the amounts of future
variance (net of the ridge cost) that each rank adds. They determine the allocation of capacity.

**Check V1.** In a coupled, non-normal model with non-orthogonal loadings and anisotropic noise, the closed form
attains the brute-force minimum over rank-2 maps to $10^{-10}$. The encoder and output subspaces differ by up to 71°,
and the encoder differs from the whitened singular vectors $U_k$ by up to 41°. The project's `pns.rrr.RidgePath.rrr`,
fitted to 200,000 simulated samples, converges to the population encoder (largest principal angle 1.1°) and output
subspace (0.2°). Its convention $\lambda = \alpha\,\mathrm{tr}(X^\top X)/p$, with unnormalised $X^\top X$, corresponds to
population $\lambda = \alpha\,\mathrm{tr}\,C(0)/p$, which is `lam_frac` in `pns.predsim`.

**When the encoder and output subspaces coincide** [Elementary]: when $C(h)$ is symmetric (time-reversible second-order
structure) and commutes with $C_\lambda$. Then $U = V$ up to signs, and $C_\lambda^{-1/2}$ maps the eigenspace to itself.
Non-normal or rotational latent dynamics ($C(h) \ne C(h)^\top$) or non-commuting covariances separate them.

### 2.2 The weighted family [Literature: Reinsel and Velu; Izenman 1975]

If the output error is weighted by a positive definite matrix $\Gamma$, the solution is the same with
$M_\Gamma = C_\lambda^{-1/2}C(h)\Gamma^{1/2}$. The encoder is $C_\lambda^{-1/2}U_k$, and the output directions are
$\Gamma^{-1/2}V_k$. Three choices of $\Gamma$ matter here:

- the identity weighting (the first in the display below this list) is RRR, equivalently redundancy analysis (Rao's
  "principal components of instrumental variables");
- the inverse ridge-regularised covariance (the second) is ridge CCA: the singular values of the weighted matrix are
  canonical correlations;
- the regularised covariance raised to the power minus beta, with beta between 0 and 1 (the third), is the project's
  "partial whitening". This means the weighting is the weight in the output error norm, as in `pns.predsim`, where M is
  post-multiplied by the covariance to the power minus beta over two. If instead the covariance to the power minus
  beta were applied to the outputs themselves, the exponents in Section 3.1 would be one plus twice beta rather than
  one plus beta.

The three weightings are

$$\Gamma = I,\qquad \Gamma = (C(0)+\lambda' I)^{-1},\qquad \Gamma = C_\lambda^{-\beta}\ \text{with}\ \beta \in [0,1].$$

### 2.3 What ridge and observation noise do [Elementary]

As $\lambda \to \infty$, $\lambda G \to C(h)C(h)^\top$. The encoder then tends to the top left singular vectors of the
unwhitened lagged covariance: partial-least-squares-like, with no input whitening. Lam, Yao and Bathia's lagged
factor estimator uses exactly $\sum_h C(h)C(h)^\top$ [Literature; Section 6]. So ridge interpolates between RRR and an
unwhitened lagged-covariance objective, and as Section 3.2 shows it shifts capacity towards high-variance latents.
Observation noise enters only through $C_\lambda$ (input side, and output side for CCA), and acts on the ranking
exactly like additional ridge in the isotropic case.

### 2.4 Reconciliation with the implementation

- `pns.rrr` fits on per-unit z-scored square-root counts. The objective is therefore the one above applied to
  x scaled by the inverse square root of the diagonal of C(0). That is a fixed diagonal reweighting of both input and output (a
  diagonal partial whitening), plus a ridge on the standardised scale. All the results here apply to the standardised
  process. Whether z-scoring helps a weak latent depends on whether it is carried by low-variance units.
- `pns.predsim` (uncommitted at the time of reading) defines the encoder as in Section 2.1 (displayed below
  this list), the CCA output weighting as the inverse square root of the regularised output covariance applied to M,
  and the multi-horizon objective with one common input whitening.
  These agree with the derivations here. Its analytic rule (CCA as canonical correlation, RRR as squared singular
  value) gives the same orderings as Section 3. My independent check V2 reproduces those eigenvalues to 6 × 10⁻¹⁵.
- The A29 operator (displayed below this list) is the output-side operator, which has the same nonzero eigenvalues
  as G. That part of A29 is correct; its comparison term is not (Section 4.3).

In symbols, `pns.predsim`'s encoder and CCA output weighting are $C_\lambda^{-1/2}U_k$ and
$C_{\mathrm{out},\lambda}^{-1/2}$, and the A29 operator and its identity with the output-side operator are

$$C_L^\top (C_0+\lambda I)^{-1} C_L = M^\top M.$$

## 3. The commuting case

### 3.1 Per-latent eigenvalues [Elementary; check V2]

In the commuting case every loading $a_i$ is a common eigenvector of $C(0)$, $C(h)$ and $C_\lambda$, so $G$ is diagonal
in the basis $\{a_i\}$ and each latent contributes one eigenvalue. Write $m = n + \lambda$ for the effective noise and
define the latent's decodability $R_i^2 = \sigma_i^2/(\sigma_i^2+m)$ (its ridge population $R^2$ from $x_t$). The
eigenvalues are:

$$\text{PCA: } \sigma_i^2 + n = \frac{\sigma_i^2}{R_i^2}\ (\text{at } \lambda=0),\qquad \text{RRR: } \frac{(\sigma_i^2\rho_i^h)^2}{\sigma_i^2+m} = \sigma_i^2\,R_i^2\,\rho_i^{2h},$$

$$\text{CCA (squared canonical correlation): } \frac{(\sigma_i^2\rho_i^h)^2}{(\sigma_i^2+m)^2} = R_i^4\,\rho_i^{2h},\qquad \text{partial whitening } \beta:\ \frac{(\sigma_i^2\rho_i^h)^2}{(\sigma_i^2+m)^{1+\beta}} = \sigma_i^{2(1-\beta)}R_i^{2(1+\beta)}\rho_i^{2h}.$$

A rank-$k$ encoder recovers latent $i$ fully if its eigenvalue is among the top $k$, and not at all otherwise (ties
aside). Checks V2 and the project's own gate G2 confirm these formulas independently.

**The factorisation is the useful content.** Variance $\sigma^2$, decodability $R^2$ and persistence $\rho^h$ enter
each objective with different exponents:

| Objective | Exponent of variance | Exponent of decodability | Exponent of persistence |
|---|---|---|---|
| PCA | 1 | −1 | 0 |
| RRR | 1 | 1 | 2 |
| Partial whitening (β) | 1 − β | 1 + β | 2 |
| CCA (squared) | 0 | 2 | 2 |
| Linear decoding of the latent itself | 0 | 1 | 0 |

The last row is what a downstream linear readout of the latent needs (Section 10). Whitening removes the variance
factor. It cannot remove the persistence factor, so a latent that is less persistent than a nuisance stays
disadvantaged under CCA however strong its signal-to-noise ratio. This is the precise content of A35's observation
that "whitening removes the variance advantage but not the persistence advantage".

### 3.2 Monotonicity in ridge, noise and whitening [Elementary]

For two latents $z$ and $d$, the RRR ratio of eigenvalues is

$$\frac{\lambda_z}{\lambda_d} = \frac{\sigma_z^4}{\sigma_d^4}\cdot\frac{\sigma_d^2+m}{\sigma_z^2+m}\cdot\Big(\frac{\rho_z}{\rho_d}\Big)^{2h}.$$

If $\sigma_z < \sigma_d$, the middle factor decreases towards 1 as $m$ grows. So ridge and isotropic noise
monotonically worsen a weaker latent's standing. Comparing objectives,

$$\frac{\lambda_z^{\mathrm{RRR}}}{\lambda_d^{\mathrm{RRR}}} = \Big(\frac{\lambda_z^{\mathrm{CCA}}}{\lambda_d^{\mathrm{CCA}}}\Big)\cdot\frac{\sigma_z^2+m}{\sigma_d^2+m},$$

using squared canonical correlations for CCA. Whitening therefore helps a weaker latent and hurts a stronger one. More
generally, the partial-whitening ratio is monotone increasing in $\beta$ exactly when $\sigma_z < \sigma_d$. This is
why A35's CCA recovered *fewer* cells than RRR: its recovered cells were those in which $z$ won on variance.

### 3.3 Crossover horizons [Elementary; check V4]

Suppose $z$ is slower ($\rho_z > \rho_d$) but has the smaller RRR prefactor ($c_z < c_d$, with $c_i = \sigma_i^2R_i^2$).
$z$ wins for $h > h^\star$, where

$$h^\star_{\mathrm{RRR}} = \frac{\ln(c_d/c_z)}{2\ln(\rho_z/\rho_d)},\qquad h^\star_{\mathrm{CCA}} = \frac{\ln(R_d^2/R_z^2)}{\ln(\rho_z/\rho_d)},\qquad \ln\frac{\rho_z}{\rho_d} = \frac{1}{\tau_d}-\frac{1}{\tau_z}.$$

$h^\star_{\mathrm{CCA}} < h^\star_{\mathrm{RRR}}$ always holds under these premises: $c_i$ and $R_i^2$ both increase with
$\sigma_i^2$, so $c_z < c_d$ already implies $\sigma_z < \sigma_d$. Whitening therefore brings the crossover earlier when
the relevant latent is slower. "Slower" should be read with $|\rho|$ if autocorrelations can be negative. Check V4 reproduces both crossovers at the first integer horizons
predicted (60 and 45). **No crossover exists** when $z$ is faster and weaker: $z$ is then excluded at every horizon.
That is the empirical situation, since the session-time nuisance is slower than the block prior. The original
hypothesis (longer horizons isolate the prior) was therefore predictably wrong once the nuisance's timescale was
known.

### 3.4 Exact conditions for exclusion at every horizon [Elementary, possibly folklore]

Write each latent's log-eigenvalue curve as a line in $h$: $\ell_i(h) = \alpha_i + h\,\varsigma_i$, with
$\alpha_i = \ln c_i$ and $\varsigma_i = 2\ln\rho_i = -2/\tau_i$. Latent $z$ is top-1 at horizon $h$ exactly when the linear
functional $(\varsigma,\alpha)\mapsto \alpha + h\varsigma$ is maximised at $z$'s point. By duality between lines and points
we get two statements.

**Rank 1.** $z$ is selected at some real horizon $h \ge h_{\min}$ if and only if its point $(-2/\tau_z, \ln c_z)$ is a
vertex of the upper convex hull of the points $\{(-2/\tau_i, \ln c_i)\}$, exposed by a direction $(h,1)$ with
$h \ge h_{\min}$. It is excluded at every horizon if and only if it lies below that hull chain. With integer horizons
the condition is slightly stronger. For a single nuisance this reduces to: $z$ is excluded for all $h\ge1$ if and only if
$\rho_d \ge \rho_z$ and $c_d\rho_d^2 \ge c_z\rho_z^2$.

**Rank $k$.** $z$ is selected at some horizon if and only if it lies on the $\le k$-level of the arrangement of lines
$\{\ell_i\}$ over $h \ge h_{\min}$.

These are exact and easily computed. They are elementary consequences of eigenvalue ordering, and I would not present
them as results. Their value is to make "no horizon recovers $z$" a checkable geometric condition.

### 3.5 Dominance and the limits of the weighted family [Elementary; check V5]

Every member of the family {output weight $C_\lambda^{-\beta}$ with $\beta\in[0,1]$, $\lambda \ge 0$,
nonnegative weights over horizons $h \ge 1$, and PCA} assigns each latent an eigenvalue that is nondecreasing in its
variance and in $|$autocorrelation$|$ at every lag used. Hence:

> **Proposition 3.1.** In the commuting case, if at least $k$ nuisances each have variance $\ge \sigma_z^2$ and
> $|\text{autocorrelation}| \ge |\rho_z(h)|$ at every lag, then no member of the family recovers $z$ at rank $k$.

Check V5 found no violation in 300 random members. The proposition is not an impossibility theorem for unsupervised
learning in general. Predicting *first differences* lies outside the family, and it recovers a fast, weak latent
that every member misses (V5: recovery 0 to 1). The cost is that differencing turns white noise into MA(1) noise with
lag-1 autocovariance $-n$ in every direction, which competes; V5 needed low noise for differencing to win. The right
boundary for unsupervised second-order methods is spectral (Section 7.3).

## 4. Beyond the commuting case

### 4.1 The isolated contribution of a rank-one latent [Elementary; check V3]

Let one latent $y$, with unit variance and lag-$L$ autocorrelation $\rho$, enter the observations along an
arbitrary vector $a$ (so $\operatorname{Cov}(x_t, y_t) = a$ and $V = \lVert a\rVert^2$ is the variance it explains in
activity), independently of everything else. Its own term in $C(L)$ is $\rho\,aa^\top$. Its own term in the output-side
operator is

$$(\rho aa^\top)^\top C_\lambda^{-1}(\rho aa^\top) = \rho^2\,(a^\top C_\lambda^{-1}a)\,aa^\top,$$

which is rank one with eigenvalue

$$\boxed{\;\lambda_y = \rho^2\,V\,R^2_\lambda(y\mid x),\qquad R^2_\lambda(y\mid x) = a^\top C_\lambda^{-1}a\;}$$

Here $R^2_\lambda = a^\top C_\lambda^{-1}a$ is a decodability quantity. At $\lambda=0$ it is exactly the OLS population
$R^2$ of $y$ from instantaneous activity. For $\lambda>0$ it equals one minus the minimum *penalised* risk of
decoding $y$, and it is at most the OLS $R^2$ (the ordinary $R^2$ of the ridge decoder is larger). In every case
$0\le R^2_\lambda\le 1$, which is all the A29 argument needs. In the commuting case this reduces to
$\sigma^2R^2\rho^{2h}$ (Section 3.1), so it is the right general form of the variance-budget heuristic.

It is exact for the latent's own term. It is an eigenvalue of the *full* operator only when the cross terms between $y$
and the background vanish, as in the commuting case. So it remains a heuristic for entry into the top-$k$ subspace, and
Section 4.2 gives the exact treatment. The verifier also noted that script 55 standardises activity on the in-block
bins for $V$ but on all valid bins for the operator, a small inconsistency.

### 4.2 Exact entry: secular equations [Literature: low-rank eigenvalue perturbation]

Adding $y$ changes $C(L)$ by a rank-one term and $C_\lambda$ by a rank-one term. $G$ therefore changes by a
perturbation of rank at most four. The exact eigenvalues solve a small secular (determinantal) equation, and the exact
recovery of $y$ at rank $k$ is a continuous function of its strength. In practice it is simpler and exact to *plant*
$y$ into a session's own estimated population covariances, recompute the top-$k$ encoder and evaluate recovery. No
refitting or decoding is needed, so this costs seconds per session. It is the population counterpart of A41 part 2.
**Recommendation (Section 12):** a "population planting" curve per session (recovery against planted strength, using
the session's $C(0)$ and $C(L)$ and the prior's known autocorrelation) gives the exact population entry strength for
the prior. It separates objective-level failure from finite-sample failure, which A41's refit-based planting cannot.

### 4.3 Consequence for A29 (prominent) [Elementary; numerical, post hoc]

The A29 margin is $m = \ln(\rho^2 V / \lambda_d)$. RESULTS.md describes it as "a signal with total variance $V$ and lag
autocorrelation $\rho$ adds about $\rho^2 V$ to the ridge-RRR objective". By Section 4.1 the signal adds
$\rho^2 V R^2_\lambda$. The heuristic is exact only if the prior were perfectly decodable from a single bin of activity.
`code/a29_corrected_margin.py` recomputes stage 1 on the cached sessions. It reads only cached session files and
`results/a29/stage1.csv`, and writes only to `code/out/`. It finds:

- the pseudo-corrected ridge decodability of the prior from single-bin activity has a median of 0.079 over sessions and
  ranks (interquartile range 0.03 to 0.12);
- the A29 margin therefore overstates the prior's contribution by a median of 2.5 nats (a factor of about 13);
- cells with a positive margin fall from 38 (my recomputation; A29 reported 36) to 8 of 176;
- the Spearman correlation with the observed corrected score is 0.10 (session-bootstrap interval −0.23 to 0.46),
  against 0.07 for the uncorrected margin in the same recomputation.

**Consequences.**

1. Stage 1's reading ("inconclusive") does not change.
2. **Stage 2's predicted entry rank (d-star) is computed with the same margin, and will be biased towards entry at
   too low a rank.** Its comparison of the predicted entry rank with the observed one partly tests this bias rather than the budget
   account.
3. The RESULTS.md statement that the prior "reaches 0.26 of [the fifth eigenvalue] in the median session"
   overstates its standing by roughly an order of magnitude. This *strengthens* the conclusion that the P2 null was
   predictable.

A second weakness is separate from the missing factor. Six of the 16 sessions have a pseudo-corrected $V \le 0$, so 64
of 176 cells sit at the $\ln(10^{-6})$ floor. The margin's spread is then dominated by the sign of a noisy difference.
Excluding those sessions, the A29 Spearman correlation is −0.01. A margin built on the planted-population recovery of
Section 4.2 would avoid both problems. Nothing here was run on outcome-bearing data other than reading the existing
stage-1 scores. I have not modified A29 or its outputs.

### 4.4 Coordinates, subspaces and when a scalar ranking stops making sense [Elementary]

- **Ties.** If two latents have equal eigenvalues and the budget cuts through their eigenspace, the population
  optimum is not unique. Any rotation within the tied eigenspace is optimal, and per-latent recovery can take any value
  between 0 and 1. Only the recovery of the joint subspace is determined. The A35 note that PCA agreement near the boundary
  was 0.17 "with most cells exact ties" is this phenomenon.
- **Non-orthogonal loadings, correlated innovations, coupled or non-normal dynamics.** G is not diagonal in any
  latent basis. Its eigenvectors mix latents, and recovery becomes a continuous function of parameters. A scalar
  ranking then predicts only the limiting behaviour far from boundaries. A35 found exactly this: rule agreement was
  0.95 to 0.99 overall, but only 0.33 to 0.67 for RRR within one log unit of the boundary.
- **Leakage through correlated latents.** If z is correlated with a nuisance d, a d-dominated encoder carries a
  share of z's information approximately equal to the squared correlation times the ratio of decodabilities. That is
  partial "recovery" with no selection of z at all. Recovery thresholds such as 0.5 then conflate selection with
  leakage.
- **What is invariant.** Under any of these departures, the *subspace* statements of Section 5 remain exact, and the
  isolated-latent eigenvalue of Section 4.1 remains exact for that latent's own term. Statements about "the j-th
  latent coordinate" require identifiability assumptions (Section 1.2) that the objective does not supply.

## 5. Competition is a budget phenomenon

### 5.1 Full-rank sufficiency [Elementary; check V7]

> **Proposition 5.1.** Suppose $C(h)$ has rank $K$ (for instance $A^h$ invertible, $L$ of full column rank and
> $\Sigma_s \succ 0$). Then the rank-$K$ RRR encoder spans $C_\lambda^{-1}\operatorname{span}(L)$. At $\lambda = 0$ this
> contains the optimal linear decoder $C(0)^{-1}L\Sigma_s e_j$ of every latent $j$, so normalised recovery is 1 for every
> latent. This holds for arbitrary loadings, correlated innovations and coupled or non-normal dynamics. If the noise is
> isotropic, $\operatorname{span}(L)$ is invariant under $C_\lambda$, and recovery is 1 for every $\lambda\ge0$.

*Proof sketch.* The range of $M = C_\lambda^{-1/2}C(h)$ is $C_\lambda^{-1/2}\operatorname{range}C(h) = C_\lambda^{-1/2}\operatorname{span}(L)$,
so the encoder $C_\lambda^{-1/2}U_K$ spans $C_\lambda^{-1}\operatorname{span}(L)$. The best linear estimate of $s_t$ from
$x_t$ is $\Sigma_sL^\top C(0)^{-1}x_t$, whose rows lie in $C(0)^{-1}\operatorname{span}(L)$. With isotropic noise,
$(L\Sigma_sL^\top + cI)L = L(\Sigma_sL^\top L + cI)$, so $\operatorname{span}(L)$ is invariant. ∎

Check V7: over 50 random coupled systems, recovery is 1 to $10^{-8}$ at $\lambda=0$ and with isotropic noise at
$\lambda>0$. With anisotropic noise at $\lambda=0.5$ the worst case is 0.9989.

**Consequences.** Nuisance competition in linear predictive representations happens only when the budget $k$ is
smaller than the number of autocorrelated latents. It is therefore a question about *model order reduction*: which
$k$-dimensional reduced model a given weighting keeps. In subspace identification, different weightings are known to
give the same state space at the true order and to differ only under reduction (see LITERATURE_REVIEW §B). The
"objective-specific eigenvalue rule" is the static, single-lag special case of weighted truncation. This
reformulation removes much of the apparent novelty of the competition results.

Two exceptions are worth stating:

- a latent with zero lagged autocovariance at every horizon used (for example an oscillation whose autocovariance
  vanishes at horizon h) is invisible to the predictive objective at any rank;
- with a nonstationary nuisance, K is effectively unbounded (Section 8.2).

### 5.2 What "budget" means for the recordings [Numerical observation]

The registered analysis used $d = 5$ on populations of 22 to 128 units. Whether $K$ exceeds 5 is an empirical question
about the activity's lagged spectrum. A29 stage 2's rank sweep to $d = 20$ measures it directly.

## 6. Multi-horizon objectives

### 6.1 Population solution [Elementary]

Consider a shared encoder $W$ with separate unconstrained linear heads per horizon and weights $w_h \ge 0$. Under
stationarity the input covariance is the same for every horizon, and optimising out each head gives

$$\max_W \sum_h w_h\,\operatorname{tr}\!\big[(W^\top C_\lambda W)^{-1}W^\top C(h)C(h)^\top W\big] \;\Longrightarrow\; W = C_\lambda^{-1/2}\,\mathrm{top}_k\Big(\sum_h w_h G_h\Big).$$

This is RRR of the stacked future $[x_{t+h_1};\ldots;x_{t+h_H}]$ on $x_t$ with block weights. It is the
single-time-input special case of the stacked-future Hankel regressions of subspace identification
(LITERATURE_REVIEW §B). Normalising each horizon's target variance is a constant rescaling under stationarity
(`METHODS_STUDY.md` A38 already notes this).

### 6.2 When aggregation helps: a theorem of the alternative [Elementary; check V6]

In the commuting case each latent has an eigenvalue vector $\boldsymbol\lambda_i = (\lambda_i(h))_{h\in H}$. Latent $z$ is
strictly top-1 under weights $w \ge 0$ exactly when $w^\top(\boldsymbol\lambda_z - \boldsymbol\lambda_j) > 0$ for every nuisance $j$. By
the theorem of the alternative for nonnegative variables (Ville's form of Gordan's theorem), such a $w$ exists if and only if no convex combination $\sum_j \pi_j(\boldsymbol\lambda_j - \boldsymbol\lambda_z)$ is
componentwise nonnegative. In words: some nonnegative horizon weighting selects $z$ if and only if $z$'s eigenvalue
curve is not dominated, on the horizon set, by any mixture of the nuisances' curves. Being top at a single horizon
needs much more, namely beating *every* nuisance at one common horizon. Two consequences follow:

- With one nuisance, a mixture is a single curve. Aggregation can never beat the best single horizon, as A38's
  analytic baseline states.
- With two or more nuisances that dominate at different horizons, aggregation can select a latent that no single
  horizon selects. Check V6 constructs one: a fast strong nuisance wins at horizons up to 8, a slow weak one at
  horizons of 16 and above, the intermediate latent is second everywhere, and a weighting concentrated on horizons 8 and
  16 recovers it fully. Uniform weighting over horizons 1 to 128 does not.

### 6.3 When aggregation hurts, and matched capacity [Elementary; observation E2]

The converse is immediate. A latent that wins at one horizon can lose under uniform weights that include horizons
dominated by nuisances, because the weighted mean dilutes its advantage. At matched total capacity, neither design
dominates the other:

- a shared rank-2 encoder over horizons 1 and 64 misses a latent that separate rank-1 encoders at horizons 1 and 64 recover
  (E2, "separate wins");
- in the V6 configuration the shared rank-2 encoder recovers it and the separate ones do not (E2, "shared wins").

In the non-commuting case the eigenvectors of $\sum_h w_hG_h$ differ from those of each $G_h$. By the Ky Fan maximum
principle the attained objective is subadditive over horizons, but recovery of a particular latent has no comparable
monotone structure. **[Open]**: a clean characterisation of multi-horizon selection when the $G_h$ do not commute.
Simultaneous diagonalisability fails generically, and I do not know a useful general statement.

## 7. Whitening, alternative objectives and side information

### 7.1 Within the weighted family [Elementary]

Sections 3.2 and 3.5 settle the commuting case. Whitening trades variance for decodability and leaves persistence
untouched. "Over-whitening" ($\beta > 1$) would favour low-variance latents, and in finite samples would amplify
noise directions without bound. Noise directions have zero population lagged covariance, but their estimated lagged
covariance does not vanish.

### 7.2 Information bottleneck objectives [Literature; see LITERATURE_REVIEW §D]

For jointly Gaussian variables the information bottleneck's optimal projections are CCA-type eigenvectors, and
dimensions enter at critical trade-off values set by their canonical correlations. For past and future of a stationary
Gaussian process the relevant canonical correlations are those of the past–future Hankel operator. In our notation, a
Gaussian predictive bottleneck with a single-time input is ordered by the CCA column of Section 3.1. With a past
window it is ordered by past–future canonical correlations (stochastic balancing), which integrate evidence over time
and so favour slow, persistent latents even more strongly. No IB variant changes the persistence factor without a
relevance variable.

**Past windows** [derived by the system-identification literature agent; consistent with Lindquist and Picci 1996,
eq. 4.14]. Past and future are conditionally independent given the state. So for a single latent, the canonical
correlation between any function of the data up to $t$ and any function of the data from $t+h$ on is
$\kappa(h) = \rho^h\sqrt{f^-f^+}$, where $f^\mp$ is the fraction of the latent's variance explained by the past (or
future) data used. With one bin each side, $f = \sigma^2/(\sigma^2+r)$, which reproduces the CCA column of Section 3.1.
With full windows, $f$ becomes the Kalman-filtered fraction, which approaches 1 for slow latents however weak they are
per bin. A past window therefore lifts a weak, slow latent above faster, stronger ones. It cannot lift it above a
nuisance that is both stronger and slower, because the nuisance gains as much. The project's single-bin encoder pays the
full per-bin signal-to-noise penalty for the block prior. Using a history window is the one modification within
unsupervised prediction that the theory says should help the prior relative to fast nuisances such as movement.

### 7.3 Temporal prefiltering and the spectral boundary [Verified extension, elementary in content; check V11]

Consider any linear time-invariant filter $F$ applied to every unit, followed by PCA. With independent latents,
orthogonal loadings and isotropic white noise, the filtered variance in direction $a_i$ is

$$\int_{-\pi}^{\pi}|F(\omega)|^2\big(\sigma_i^2 S_i(\omega) + n\big)\,\frac{d\omega}{2\pi},$$

where $S_i$ is the unit-variance spectral density of latent $i$. The noise term is common to all directions and
cancels in comparisons. By Gordan's theorem in function space:

> **Proposition 7.1.** Some prefilter makes $z$ the strict top-1 direction if and only if no convex combination of the
> functions $\sigma_j^2S_j - \sigma_z^2S_z$ is nonnegative almost everywhere. With several nuisances, checking each
> nuisance separately is not sufficient; the mixture condition is needed. For a single nuisance: if and only if
> $\sigma_z^2S_z(\omega) > \sigma_d^2S_d(\omega)$ on a set of positive measure. For two AR(1) spectra the ratio is
> monotone in $\cos\omega$, so it suffices to check $\omega = 0$ and $\omega = \pi$.

At $\omega=\pi$ the condition reads

$$\sigma_z^2\frac{1-\rho_z}{1+\rho_z} > \sigma_d^2\frac{1-\rho_d}{1+\rho_d},$$

which for slow processes is approximately $\sigma_z^2/\tau_z > \sigma_d^2/\tau_d$. Check V11 confirms the criterion
against an exact band search over 400 random AR(1) pairs. A first, uniform-grid version disagreed in 27 cases, all
because the selecting band was narrower than the grid.

This is the natural boundary for "unsupervised second-order methods". Every horizon-weighted, whitened or
prefiltered variant of PCA, RRR or CCA ranks latents by functionals of their spectra. A latent whose spectrum is
everywhere dominated by a mixture of nuisance spectra cannot be selected by any of them in population. Three caveats
apply. Finite samples make narrow bands expensive (the variance of a band-power estimate scales inversely with
bandwidth times duration). With noise and RRR/CCA the noise does not cancel. Non-commuting loadings break the
reduction.

**Bearing on the recordings (estimate, not a test).** A41 part 1 (`results_sim/a41/params_summary.json`, produced
overnight by the computational agent) gives the relevant spectra:

- the slow mode explains a median 12% of variance, with spectral slope about −0.8 (long-memory, much flatter than a
  random walk's −2) and autocorrelation 0.87 at 1,200 bins;
- the prior explains about 0.19%, with autocorrelation 0.77 at 60 bins, crossing zero near 240 bins and negative at
  600 bins, so its power is concentrated near the block-alternation timescale.

A $1/f^{0.8}$ spectrum over a session of about 8,000 bins puts roughly 10% of its power in the band
$[1/2000, 1/500]$ cycles per bin, while most of the prior's power lies there. Even an ideal band-pass at the prior's
timescale would leave the slow mode about 6 to 10 times stronger in its direction (in-band power about 1.2% of total against at most 0.19%), before accounting for
the prior's low single-bin decodability. Under orthogonal loadings this means no linear temporal filter would have
selected the prior over the slow mode alone, let alone over movement-related variance. This rests on rough numbers and
the commuting approximation. The direct check is to compare $V\,S_y(\omega)$ with the eigenvalues of the activity's
cross-spectral density across frequencies (frequency-domain PCA; Brillinger) (Section 12).

### 7.4 Nuisance proxies: exact formulas [Elementary; check V8, observation E1]

Let $q_t = d_t + e_t$ with $e$ white, where $d$ has unit variance, so the reliability is
$r^2 = \operatorname{corr}(q,d)^2 = 1/(1+\operatorname{Var}e)$. Activity is
$x_t = \sigma_z z_ta + \sigma_d d_tb + \varepsilon_t$ with orthonormal $a$ and $b$.

**(i) Same-time residualisation at both ends** (A35's `rrr_proxy`; A40's "residualised RRR"). The residual nuisance
is $u_t = (1-r^2)d_t - r^2e_t$. It has variance $(1-r^2)$ and lag-$h$ autocovariance $(1-r^2)^2\rho_d^h$, because the
injected proxy noise is white. The nuisance eigenvalue becomes

$$\frac{\big(\sigma_d^2(1-r^2)^2\rho_d^h\big)^2}{\sigma_d^2(1-r^2)+m}.$$

A35's approximation used $\sigma_d^2(1-r^2)$ in the numerator as well. At $r^2 = 0.5$ the exact value is 0.123,
against 0.492 for the approximation and 1.31 with no adjustment (V8). This is why A35 found the approximation
"conservative".

**(ii) Partial (conditional) RRR given $q_t$** [Literature: Anderson 1951's RRR with additional full-rank regressors].
The partial lagged covariance in the nuisance direction is $\sigma_d^2(1-r^2)\rho_d^h$. Its eigenvalue *equals* A35's
approximation. Same-time residualisation of the target uses the proxy at $t+h$ as well, which is extra information
that partial RRR does not use.

**(iii) Temporally smoothed proxy** (E1). For a slow nuisance, the two-sided Wiener smoother of $q$ has reliability
far above $r^2$, and the residual is nearly unpredictable. With $\tau_d=500$ and $r^2=0.5$, the smoothed reliability is
0.968 and the nuisance eigenvalue falls from 1.31 (unadjusted) to 0.123 (raw proxy) to 0.0023 (smoothed proxy). Even at
$r^2 = 0.2$ smoothing gives 0.937. **Practical implication:** a noisy proxy of a *slow* nuisance should be smoothed on
the nuisance's timescale before adjustment. For fast nuisances such as movement, smoothing gains little.

**(iv) Contaminated proxy** $q = d + gz + e$ (E1). Residualisation removes a fraction $g^2/\operatorname{Var}(q)$ of $z$'s
variance and injects proxy-borne $d$ and $e$ into $z$'s direction. When $z$ is not recovered without adjustment
(variance ratio 0.03 to 1 in the grid), adjustment still helps at every contamination level tried, though less as
$g$ grows. When $z$ *is* recovered without adjustment (ratio 3), adjustment always lowers its recovery, to 0.18 to 0.21
at $\operatorname{corr}(q,z)\approx0.8$. This is the familiar over-adjustment trade-off of causal inference. Because the
adjusted representation is built from $x$ and $q$ together, its recovery can exceed the $x$-only ceiling (values above
1 in E1). Comparisons with $x$-only methods must say so.

**Why a proxy can beat whitening** [Elementary]. Whitening is a function of the distribution of $x$ and changes the
*objective*. A proxy adds *information*: it labels which variation is nuisance. Proposition 3.1 and Proposition 7.1
bound what any function of second-order $x$-statistics can do; the proxy is outside those bounds by construction.
The comparison "proxy versus whitening" is therefore not a comparison of two objectives, and should not be presented
as one.

## 8. Nonstationary nuisances and the choice of estimand

### 8.1 Random-walk nuisances do not concentrate [Elementary; check V9, observation E3]

Let $d_t$ be a random walk with step variance $q$, observed in a window of length $T$ with its mean removed. Its
expected windowed variance (with $1/T$ normalisation; with $1/(T-1)$ it is $q(T+1)/6$) is $q(T^2-1)/(6T) \approx qT/6$, which grows with $T$ (V9, exact). Its temporal covariance
kernel has the Karhunen–Loève spectrum of demeaned Brownian motion: component $k$ carries a share $6/(\pi^2k^2)$ (V9,
to 1% for $k\le8$). The windowed variance is a random variable with mean $qT/6$ and standard deviation
$qT\sqrt{1/45}$, because $\sum_k 2/(\pi^4k^4) = 1/45$. Its coefficient of variation is therefore
$6\sqrt{1/45}\approx 0.894$ for every $T$: it does not shrink with longer windows. E3 measures 0.877 to 0.97.

**Consequence for estimands.** `METHODS_STUDY.md` defines the nonstationary estimand as recovery at the *expected*
windowed covariance. Recovery is a nonlinear, threshold-like function of the covariance, and the per-window covariance
does not concentrate. So recovery at the averaged covariance can be far from the distribution of per-window
recoveries. In E3 (random-walk nuisance on a fixed loading, stationary $z$ with $\tau=20$, $h=4$, rank 1, $T=20{,}000$),
at a relevant variance of 2.5 against a mean windowed nuisance variance of 2, recovery at the expected covariance is
0.016 while 66% of individual windows recover $z$. At relevant variance 1.0 it is 0 against 21%. **This affects A39 case (h) (random-walk
drift) and A43's random-walk variant.** I recommend reporting the distribution (or at least the median and the share
recovered) of per-window population recoveries, computed from each window's realised latent covariances, alongside
the expected-covariance value. Case (g) rotates the loading deterministically, and its stationary nuisance spans about
40 time constants per window, so it concentrates. Case (e), with about 40 on/off blocks per window, is mildly
affected. Case (f), with only 4 blocks of switching time constant, is moderately affected.

**The per-window recovery probability is predictable in closed form** [Verified extension; observation E6]. A window's
nuisance variance is $V_w = 6\bar V Q$, with $\bar V$ its mean (2 in E3) and $Q = \int_0^1 (W-\bar W)^2 = \sum_k \xi_k^2/(\pi^2k^2)$
($\xi_k$ i.i.d. standard normal). For $h \ll T$ its lag-$h$ autocovariance is close to $V_w$. Rank-1 RRR recovers $z$ in a
window if and only if $V_w^2/(V_w+m)$ is below $z$'s eigenvalue, so

$$P(\text{recover } z) = P\!\left(Q < \frac{V^\star}{6\bar V}\right),\qquad \frac{V^{\star 2}}{V^\star + m} = \frac{(\sigma_z^2\rho_z^h)^2}{\sigma_z^2 + m}.$$

The distribution of $Q$ is classical (its Laplace transform is $\sqrt{\sqrt{2s}/\sinh\sqrt{2s}}$). Evaluated by
simulation of the series, the formula predicts 0.06, 0.21, 0.39 and 0.62 for the four E3 settings that recover at all,
against simulated shares of 0.09, 0.21, 0.41 and 0.66. Three consequences follow, and they distinguish this regime
sharply from stationary theory.

- Because the mean nuisance variance is proportional to T, the probability of recovering z *falls* as the recording gets longer. "More data" in the
  form of a longer session makes recovery less likely, for a reason that has nothing to do with estimation error: the
  estimand itself changes with T.
- Pooling m independent windows averages m draws of Q. The pooled nuisance variance concentrates at its mean, so
  pooling pushes the recovery probability towards 0 or 1 according to whether the mean is above or below the
  threshold. It can help or hurt.
- If the nuisance direction differs between windows (sessions), pooling the covariances divides each nuisance
  direction's variance by roughly m while the shared relevant latent keeps its own. That is the mechanism behind
  "diversity across environments helps" (Section 12, item 5).

### 8.2 Drifting loadings consume many dimensions [Conjecture, with an exact special case]

If the nuisance's *loading* also wanders (an isotropic random walk of the rates, rather than a scalar random walk
along a fixed direction), the windowed nuisance covariance in a single window has eigenvalues with shares
approximately $6/(\pi^2k^2)$ along random directions. A weak stationary latent then has to beat the $k$-th drift
component, not just the first. If the drift's variance is $V_d$ and the latent's objective eigenvalue is $\lambda_z$,
the entry rank scales as $k^\star \approx \sqrt{0.61\,V_d/\lambda_z}$: about 8 for a variance ratio of 100 under PCA. With
the A29-corrected eigenvalue of the prior ($\rho^2VR^2$, with $R^2\approx0.08$) the entry rank would be in the tens. This
is exact for PCA of an isotropic random walk [Literature: PCA of high-dimensional random walks]. The extension to
lagged RRR, and to partially isotropic drift, is a conjecture. It predicts something checkable: if the session-time
mode is a drifting direction rather than a fixed one (which the split-half instability in CLAIMS.md suggests), the
leading lagged eigenvalues should fall roughly as $1/k^2$.

## 9. Finite-sample learnability

### 9.1 What follows from consistency [Literature: M-estimation under misspecification; Elementary]

The empirical RRR encoder is a continuous function of the sample moments wherever the $k$-th eigengap of $G$ is
positive. It converges to the population encoder at rate $N_{\mathrm{eff}}^{-1/2}$. If the population encoder excludes
$z$, the learned encoder's recovery of $z$ tends to its population value, which is 0 in the commuting case. At small
$N$ the estimate is close to random, so recovery is near the random-subspace chance level. Recovery therefore
"decreases with $N$" from chance to the population value. That is a statement about the metric's baseline, not a
phenomenon. **A37's case 4 is predicted by this argument and will not be informative unless recovery is reported
relative to chance.** Near a boundary, where the eigengap is small, eigenvector swaps produce more variable,
non-monotone behaviour. The informative quantity is the swap probability as a function of $N_{\mathrm{eff}}$ and the
gap, which Davis–Kahan-type bounds address (Section 9.2).

**A second mechanism for "dipping"** [derived by the finite-sample literature agent from Isserlis' theorem, checked
by one simulation; not from the literature]. To first order in $p/N$, the *expected* finite-sample unwhitened lagged
objective is the population objective plus $(p\sigma_\varepsilon^2/N)$ times the PCA objective, plus Bartlett terms that
favour slow latents. A high-variance latent with no lagged covariance can therefore sit inside the sample top-$k$ at
small $N$ and leave it as $N$ grows. Input whitening makes this bias nearly variance-neutral at small $\lambda$. This is
the non-monotone learning curve that the learning-curve literature calls "dipping" (Viering and Loog). It needs a
relevant latent of high variance and low predictability, which is not the block prior's profile.

**Adaptive rank** [Literature: Bunea, She and Wegkamp 2011]. Claim 4 holds for a fixed budget. If the rank is selected
from data, the effective rank grows with $N$, because signal singular values grow relative to the noise threshold. The
weak latent then eventually enters, after every stronger component. The limitation is therefore a property of the
budget, not of predictive objectives as such.

### 9.2 Perturbation bounds [Literature: Davis–Kahan, Wedin, Yu–Wang–Samworth, Cai–Zhang]

For the top-$k$ eigenspace of $G$, $\sin\Theta(\widehat U_k, U_k) \lesssim \lVert\widehat G - G\rVert/\delta_k$, with
$\delta_k$ the $k$-th eigengap. $\widehat G$ depends on $\widehat C_\lambda^{-1/2}$ as well as $\widehat C(h)$. The
error from estimating the whitening is controlled by $\lVert \widehat C(0) - C(0)\rVert / \lambda_{\min}(C_\lambda)$,
which ridge bounds; that is the statistical role of $\lambda$. These give guarantees for the *subspace*. A guarantee for
a particular latent additionally needs its decoder direction to lie in the population subspace with margin, which is
Section 4.

### 9.3 Effective sample size for the relevant error terms [Elementary; check V10]

The estimation error that mixes $z$'s direction with $d$'s is driven by the sample cross-covariance of $z$ and $d$.
For independent AR(1) processes its variance is
$\sigma_z^2\sigma_d^2(1+\rho_z\rho_d)/\{N(1-\rho_z\rho_d)\}$ (Bartlett), giving

$$N_{\mathrm{eff}}^{(zd)} = N\,\frac{1-\rho_z\rho_d}{1+\rho_z\rho_d}.$$

This depends on the product of the autocorrelations. A37's pre-specified $N(1-\rho_z^2)/(1+\rho_z^2)$ is the
effective sample size of $z$'s own variance. With $\tau_z=20$ and $\tau_d=500$ the two are $0.026N$ and $0.050N$
(V10, Monte Carlo within 5%). Within A37's sweep of $\tau_z$ at fixed $\tau_d$ the two are monotonically related, so
A37's logistic comparison of $\log N$ against $\log N_{\mathrm{eff}}$ cannot distinguish them. For a random-walk
nuisance neither applies, because the sample cross-covariance with a random walk does not converge to 0 at the usual
rate: this is the nonsense-correlation regime [Literature: Yule; Granger and Newbold; Phillips].

### 9.4 Does a strong slow nuisance slow the estimation of a weak latent? [Numerical observation E5]

With both latents inside the budget (rank 2), the median recovery of a weak latent (variance 0.3, $\tau=20$) is lower
with the slow nuisance present at $N=1000$ (0.19 against 0.42), and indistinguishable from $N = 4000$ onwards (0.76,
0.94 and 0.98 in both conditions). This is consistent with the spiked-model result that well-separated spikes decouple
asymptotically [Literature; LITERATURE_REVIEW §G]. The nuisance matters at small $N$ through the leakage term of 9.3.

### 9.5 Open finite-sample questions [Open / Proposed theorem]

> **Proposed theorem 9.1 (BBP-type threshold for lagged ridge RRR with temporally dependent latents).** In the
> proportional regime $p/N \to \gamma$, with $K$ fixed latents (spikes), white isotropic noise and fixed $h$, the
> $j$-th population eigen-direction of $G$ is consistently recovered (its overlap with the estimate converges to a
> nonzero limit) if and only if its lagged signal strength $\sigma_j^2\rho_j^h$ exceeds a threshold that depends on
> $\gamma$, $n$, $\lambda$ and the noise's lagged structure, but not on the other spikes. Temporal dependence of the
> latents enters the fluctuations of the spike estimates (through $N_{\mathrm{eff}}$) but not the threshold.

The i.i.d.-noise lagged-autocovariance case is close to existing results on singular values of sample autocovariance
matrices (LITERATURE_REVIEW §G). The ridge whitening and the multi-horizon sum are, as far as I found, not covered. The
obstacle is the product of a whitening factor and a lagged cross-covariance, both random and dependent.

**[Open]:** finite-sample theory with long-memory or random-walk nuisances, where the nuisance's estimated direction
and strength never concentrate (Section 8). This is where finite-sample behaviour in the recordings plausibly
differs from the stationary theory.

## 10. Computational or behavioural relevance, formally

### 10.1 Relevance is not a functional of the observation process [Elementary]

Let $\mathcal{P}$ be the distribution of the observation process $(x_t)$. A *relevance specification* is extra
structure, for example a designated latent $z$, a target $y$ with joint law $P(x,y)$, or a decision problem with loss
$\ell$. Any unsupervised objective is a functional $F(\mathcal{P})$. Two generative models with the same $\mathcal{P}$,
differing only in which latent is designated relevant, give the same unsupervised solution. That solution cannot
recover the designated latent in both whenever the budget is smaller than the number of candidate latents.

> **Proposition 10.1.** For any unsupervised objective and any budget $k$ smaller than the number of latents, there
> exist relevance specifications under which its population solution has recovery 0 for the relevant latent.

This is trivial. It is also the honest core of the "predictive versus computational relevance" thesis, and it has
the same logical form as the impossibility of unsupervised disentanglement without inductive biases [Literature:
Locatello et al. 2019]. Every unsupervised discovery method therefore rests on an assumption linking relevance to
observable statistics: "relevant = slow" (SFA), "relevant = predictable" (RRR, CPC, predictive IB), "relevant = high
variance" (PCA), "relevant = shared across views or environments" (contrastive and invariance methods). The scientific
questions are which links hold in which systems, and how to detect when one has failed.

### 10.2 Candidate definitions, and whether the choice matters

- **(D1) Decodability** of a designated latent or target y: the variance of y explained by the representation, or
  the mutual information between them (both written out below this list). This measures the information about y that
  the representation preserves.
- **(D2) Downstream risk over a task family**: the largest loss of explained variance over the family (written out
  below this list), or an average over the family. This is the self-supervised learning theory notion (LITERATURE_REVIEW §D).
- **(D3) Decision sufficiency or regret:** the increase in Bayes risk of a decision problem when the action may depend
  only on the representation. Bisimulation, value equivalence and decision-aware models are of this type (LITERATURE_REVIEW §E).
- **(D4) Control relevance:** the contribution to the optimal value of a control problem (value equivalence).

In symbols, with $W^\top x$ the representation and $\mathcal{T}$ the task family, (D1) is $R^2(y \mid W^\top x)$ or
$I(y; W^\top x)$, and (D2) is

$$\sup_{y\in\mathcal{T}}\big[R^2(y\mid x) - R^2(y\mid W^\top x)\big]$$

or an average of the same gap over $\mathcal{T}$.

For linear-Gaussian models with a scalar target that is a linear function of the latent, (D1) and (D2) coincide for
that target. (D3) can differ sharply. In the IBL task the Bayes-optimal choice depends on the posterior log-odds,
which add the prior's log-odds to the stimulus evidence. On zero-contrast trials, using the prior raises the
achievable accuracy from 50% towards 80% (80% with certain knowledge of the 0.8/0.2 block; the ideal observer's
uncertainty about the block lowers it somewhat). The prior is therefore highly decision-relevant on exactly those trials, while
explaining 0.2% of activity variance and having single-bin decodability $R^2 \approx 0.08$. Variance, predictability,
decodability and decision relevance are four different orderings of the same latents.

For the neuroscience question ("does this area carry the prior, and is it found by predictive subspaces?") the
appropriate definition is (D1) for the model-defined latent: the full-population decodability is the ceiling, and
the subspace's recovery is the fraction retained. Establishing that a downstream computation *uses* the signal
requires perturbation and is outside every definition here. For machine learning the natural generalisation is
(D2), relevance with respect to a family of downstream tasks. Section 3.1's table shows the key asymmetry: a linear
readout of a latent cares about decodability alone, while every predictive objective also weights variance and/or
persistence.

### 10.3 Low-variance but high-information directions [Literature: information-limiting correlations]

In neural coding theory, information about a variable is limited by noise *along* the signal direction, not by the
variance of the signal. Decision-relevant information can sit in low-variance directions. A variance- or
predictability-ranked subspace can therefore exclude exactly the dimensions that carry the information a downstream
readout uses. This is a well-established point in population coding, and LITERATURE_REVIEW §H documents it.

## 11. Classification of the results above

| Result | Section | Class |
|---|---|---|
| Ridge-RRR solution; encoder, output and whitened coordinates | 2.1 | Literature (reconciled with code: V1) |
| Weighted family, CCA, partial whitening | 2.2 | Literature |
| Per-latent eigenvalues and their factorisation | 3.1 | Elementary (V2) |
| Ridge, noise and whitening monotonicity | 3.2 | Elementary |
| Crossover horizons, no-crossover condition | 3.3 | Elementary (V4) |
| Hull/level characterisation of exclusion at all horizons | 3.4 | Elementary, possibly folklore |
| Dominance proposition for the weighted family | 3.5 | Elementary (V5) |
| Isolated rank-one eigenvalue; correction of A29 | 4.1, 4.3 | Elementary; post hoc numerical |
| Full-rank sufficiency | 5.1 | Elementary (V7); its consequence is Literature (SID) |
| Gordan criterion for multi-horizon selection | 6.2 | Elementary (V6) |
| Matched-capacity non-dominance | 6.3 | Numerical observation (E2) |
| Spectral selectability boundary | 7.3 | Verified extension, elementary in content (V11) |
| Proxy formulas, smoothing gain, contamination | 7.4 | Elementary (V8); Numerical (E1) |
| Non-concentration of random-walk windowed variance; estimand mismatch | 8.1 | Elementary (V9); Numerical (E3) |
| Closed-form per-window recovery probability under a random-walk nuisance | 8.1 | Verified extension (E6) |
| Past-window canonical correlation (persistence to the power h, times the square root of the past and future explained-variance fractions) | 7.2 | Elementary; Literature-consistent (Lindquist–Picci) |
| Variance-ranked finite-sample bias of lagged objectives | 9.1 | Agent derivation, one simulation; related Literature (Li–Wang–Yao) |
| Entry rank under drifting loadings | 8.2 | Literature (PCA case); Conjecture (RRR) |
| Consistency; A37 case 4 | 9.1 | Literature |
| Leakage effective sample size | 9.3 | Elementary (V10) |
| Spike decoupling in finite samples | 9.4 | Numerical observation (E5) |
| BBP-type threshold for lagged ridge RRR | 9.5 | Proposed theorem |
| Relevance is not a functional of the observation process | 10.1 | Elementary |
| Multi-horizon selection without commutation; finite-sample theory with long-memory nuisances | 6.3, 9.5 | Open |

Why "not found in this form" is weak evidence of novelty: many results labelled Elementary are one-line applications
of eigenvalue ordering or of theorems of the alternative. Such results are typically left unstated in papers, or
stated in passing in a different vocabulary (Hankel singular values, spectral densities, canonical correlations).
Absence from my search is not evidence of absence from the literature.

## 12. Recommendations that follow from the mathematics

1. **A29 stage 2.** Compute the corrected margin (persistence squared times variance times decodability), or better, the population-planting entry rank
   (Section 4.2), next to the registered predicted entry rank, and label it as post hoc. The registered comparison, run on the
   uncorrected margin, partly tests the missing factor.
2. **A39 (h), to a lesser degree (f), and A43's drift variant.** Report per-window population recoveries (distribution, median, share
   recovered) next to the expected-covariance estimand (Section 8.1).
3. **A37.** Report learned-encoder recovery relative to the random-subspace chance level. Case 4's "decrease with N"
   is predicted by consistency (Section 9.1). If the effective-sample-size question matters, compare
   the leakage term's effective sample size as well (Section 9.3).
4. **A40.** Expect same-time residualisation to beat partial RRR by the factor one minus the proxy reliability, squared, against one minus the proxy reliability in the
   nuisance's lagged covariance (Section 7.4), and expect differencing to be noise-limited. Adding a
   temporally smoothed proxy would show the largest gain at no cost in assumptions for slow nuisances.
5. **A43.** A sum of environment-specific operators G (Section 2.1, computed per environment), each whitened by
   its own covariance, would mix eigenvectors from different whitened coordinate systems and would not define one
   encoder in observation space. *Checked after writing:* `scripts/71_a43_envs.py` whitens every environment with the
   pooled input covariance (the mean over environments of each environment's zero-lag covariance). That is coherent, so this concern does not apply to the
   implementation. The random-walk variant is still subject to item 2.
6. **New, cheap, empirical diagnostics** (not run here):
   - population planting of the prior into each session's own covariances (Section 4.2), giving an exact
     objective-level entry strength;
   - a frequency-domain dominance check of the prior's contribution against the activity's cross-spectral eigenvalues
     (Section 7.3);
   - the decay of the leading lagged eigenvalues with rank, to test whether the slow mode behaves like a drifting
     direction (Section 8.2).

The environment-specific operator in item 5 is

$$G_e = C_{\lambda,e}^{-1/2}C_e(h)C_e(h)^\top C_{\lambda,e}^{-1/2},$$

and the pooled input covariance used by `scripts/71_a43_envs.py` is $\operatorname{mean}_e C_e(0)$.
