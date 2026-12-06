# Independent verification of the linear predictive-representation claims

Verifier: independent agent, 2026-12-06. I did not read the claims' author's derivations or code under `research/`; the only project files I read were `src/pns/rrr.py` (claim 1) and `scripts/55_budget_A29.py` (claim 2). Every claim was re-derived by hand first, then checked with my own numpy/scipy scripts, which are in `/private/tmp/claude-501/s/305440558303/scratchpad/verify/` (`common.py` plus `c1.py` ... `c10.py`, outputs in the matching `.out` files). The scratchpad is temporary, so the essential numbers are reproduced below.

Setting throughout: the latent state evolves as $s_{t+1} = A s_t + \eta_t$ with $\mathrm{Cov}(\eta)=Q$, observations are $x_t = L s_t + \varepsilon_t$ with $\mathrm{Cov}(\varepsilon)=R$, both noises are white, and the process is stationary with latent covariance $\Sigma = A\Sigma A^\top + Q$. Then

$$C(0) = L\Sigma L^\top + R, \qquad C(h) = \mathbb{E}[x_t x_{t+h}^\top] = L\,\Sigma\,(A^h)^\top L^\top \quad (h\ge 1),$$

and $C_\lambda = C(0) + \lambda I$. The "commuting case" means $A=\mathrm{diag}(\rho_i)$, $Q$ diagonal, orthonormal loading columns $a_i$, $R = nI$, and latent $i$ has variance $\sigma_i^2$, so that $C(0)=\sum_i \sigma_i^2 a_i a_i^\top + nI$ and $C(h)=\sum_i \sigma_i^2\rho_i^h a_i a_i^\top$.

Summary of verdicts:

| Claim | Topic | Verdict |
|---|---|---|
| 1 | Population ridge RRR solution; rrr.py | TRUE, with one wording caveat about which "risk" is minimised |
| 2 | Isolated latent eigenvalue; script 55 margin | Algebra TRUE; "ridge R^2" identification true only in the penalised sense; the margin criticism is CORRECT (margin is optimistic) |
| 3 | Commuting-case eigenvalues (RRR, CCA, partial whitening) | TRUE (the partial-whitening exponent depends on a convention) |
| 4 | Full-rank sufficiency | TRUE under the stated rank premise; failure with anisotropic noise and positive penalty confirmed |
| 5 | Proxy residualisation | TRUE |
| 6 | Multi-horizon reduction and Gordan criterion | TRUE for strict top-1, with the penalty placed on the composite maps |
| 7 | Spectral selectability | TRUE (strict inequality, single nuisance) |
| 8 | Windowed random-walk variance | TRUE (with the 1/T normalisation of the sample variance) |
| 9 | Variance of the cross-product mean | TRUE asymptotically |
| 10 | Crossover horizons | TRUE; the "whenever" condition is automatically satisfied under the claim's own premise |

---

## Claim 1. Population ridge reduced-rank regression and rrr.py

**Verdict: TRUE**, with one caveat. The quantity $\operatorname{tr}C(0)-\sum_{j\le k}s_j^2$ is the minimum of the *penalised* objective, not the prediction error of the minimiser. The solution is unique only if $s_k > s_{k+1}$. rrr.py is exactly the finite-sample version, with population penalty equal to the code's penalty divided by the number of samples.

**Derivation.** Write $y = x_{t+h}$ and $x = x_t$, so that $\mathbb{E}[y x^\top] = C(h)^\top$. Then

$$J(B) = \mathbb{E}\|y-Bx\|^2+\lambda\|B\|_F^2 = \operatorname{tr}C(0) - 2\operatorname{tr}(B\,C(h)) + \operatorname{tr}(B\,C_\lambda B^\top).$$

Substitute $M = B C_\lambda^{1/2}$ and $G = C_\lambda^{-1/2}C(h) = U\,\mathrm{diag}(s)\,V^\top$. Completing the square gives

$$J = \operatorname{tr}C(0) - \|G\|_F^2 + \|M - G^\top\|_F^2 .$$

Multiplying on the right by an invertible matrix does not change rank, so the problem reduces to the best rank-$k$ approximation of $G^\top = V\,\mathrm{diag}(s)\,U^\top$. By Eckart–Young that is $M^* = V_k S_k U_k^\top$. Hence

$$B^* = V_k S_k U_k^\top C_\lambda^{-1/2} = V_kV_k^\top G^\top C_\lambda^{-1/2} = V_kV_k^\top C(h)^\top C_\lambda^{-1}.$$

The row space of $B^*$ is the column space of $C_\lambda^{-1/2}U_kS_kV_k^\top$, which is $\mathrm{span}(C_\lambda^{-1/2}U_k)$ provided $s_k>0$. Its column space is $\mathrm{span}(V_k)$. Its value is $J(B^*) = \operatorname{tr}C(0) - \sum_{j\le k}s_j^2$, and the $s_j^2$ are the eigenvalues of $C(h)^\top C_\lambda^{-1}C(h)$.

**Caveat about "risk".** The prediction error alone is $\mathbb{E}\|y-B^*x\|^2 = J(B^*) - \lambda\|B^*\|_F^2$. For $\lambda>0$ this is strictly smaller than the stated "minimum risk". The claim is right if "risk" means the penalised objective; it is wrong if it means mean squared prediction error.

**rrr.py.** Let $X$ and $Y$ be the centred $N\times p$ data matrices, $\hat C_0 = X^\top X/N$ and $\hat C_h = X^\top Y/N$. The code computes the ridge map $B_R = (X^\top X+\lambda_{\rm code}I)^{-1}X^\top Y$ and takes the top eigenvectors of

$$B_R^\top X^\top X B_R + \lambda_{\rm code} B_R^\top B_R = Y^\top X (X^\top X+\lambda_{\rm code}I)^{-1}X^\top Y = N\,\hat C_h^\top(\hat C_0 + \tfrac{\lambda_{\rm code}}{N}I)^{-1}\hat C_h .$$

This is $N$ times the population operator evaluated with the sample covariances and population penalty $\lambda_{\rm pop}=\lambda_{\rm code}/N$. Since $\lambda_{\rm code} = \alpha\operatorname{tr}(X^\top X)/p$, it follows that $\lambda_{\rm pop} = \alpha\operatorname{tr}(\hat C_0)/p$, which is about $\alpha$ for z-scored data. Script 55 uses exactly this convention.

The code's matrices map row vectors to row vectors, so its coefficient matrix is the transpose of the population one. Its $B_{RRR} = B_RV_dV_d^\top$ equals $(B^*)^\top$. Its $V_{\rm out}=V_d$ corresponds to $V_k$. Its $V_{\rm in}=\mathrm{orth}(B_RV_d)$ spans $(\hat C_0+\lambda_{\rm pop}I)^{-1}\hat C_hV_d = \hat C_\lambda^{-1/2}\hat U_d\hat S_d$, which corresponds to $C_\lambda^{-1/2}U_k$. The code also minimises the finite-sample penalised objective exactly; this is the same argument with sample covariances.

**Numerical check (c1.py).** I used a random non-commuting model with 7 units, 4 latents, lag 2, rank 2 and $\lambda=0.7$.

- **Population formula.** The formula's objective (135.582858) matched both its closed-form value and the minimum from 15 random-start L-BFGS fits over factorised rank-2 matrices (135.582861).
- **Row and column spaces.** Both matched the predicted subspaces to arccos precision (about 3e-8 rad).
- **Prediction error versus objective.** The prediction MSE at the minimiser was 135.10, below the objective. This illustrates the caveat.
- **rrr.py against the formula.** With 4000 simulated samples, `RidgePath.rrr`'s coefficient matrix equalled the transposed formula computed from the sample covariances with penalty $\lambda_{\rm code}/N$, to 7e-16. $V_{\rm in}$ and $V_{\rm out}$ matched with an angle of 0. The identity $\lambda_{\rm code}/N = \alpha\operatorname{tr}\hat C_0/p$ held to 1e-15, and the code's objective equalled a brute-force minimum.
- **Convergence to the population answer.** With the population penalty held fixed, the angle between rrr.py's input subspace and the population encoder fell from 0.52 to 0.04 rad as the sample size grew from 2,000 to 200,000.

---

## Claim 2. The isolated latent eigenvalue, and script 55's margin

**Verdict.** The algebra is **TRUE**. The identification "$a^\top C_\lambda^{-1}a$ is the ridge population $R^2$" is **TRUE ONLY UNDER A SPECIFIC DEFINITION**: it holds exactly at $\lambda=0$, and for $\lambda>0$ only if ridge $R^2$ means one minus the minimum *penalised* risk. The criticism of script 55 is **CORRECT**: the margin omits a factor $q=a^\top C_\lambda^{-1}a\le R^2_{\rm OLS}\le 1$ and is therefore optimistic by $\log(1/q)\ge 0$. There is also a second, smaller issue: the "own term" is not in general an eigenvalue of the full operator.

**Derivation.** Write $x_t = a y_t + w_t$, with $y$ of unit variance and $w$ independent of $y$ at all lags. Then

$$C(L) = \rho\,aa^\top + C_w(L), \qquad C(0) = aa^\top + \Sigma_w .$$

The own term of the operator is

$$(\rho aa^\top)^\top C_\lambda^{-1}(\rho aa^\top) = \rho^2\,(a^\top C_\lambda^{-1}a)\,aa^\top .$$

This has rank one, and its nonzero eigenvalue is $\rho^2\|a\|^2 q$ with $q = a^\top C_\lambda^{-1}a$. By Sherman–Morrison,

$$q = \frac{s}{1+s}, \qquad s = a^\top(\Sigma_w+\lambda I)^{-1}a ,$$

so $q<1$ strictly whenever $\Sigma_w + \lambda I$ is positive definite, and $q$ decreases as $\lambda$ grows.

**What $q$ is, as an $R^2$.** The ridge decoder is $\beta = C_\lambda^{-1}a$. Its minimum penalised risk is $\min_\beta\{\mathbb{E}(y-\beta^\top x)^2 + \lambda\|\beta\|^2\} = 1-q$. So $q$ is exactly "one minus the minimum penalised risk". The ordinary $R^2$ of that decoder is larger:

$$1-\mathbb{E}(y-\beta^\top x)^2 = q + \lambda\|C_\lambda^{-1}a\|^2 \;\ge\; q .$$

The squared correlation between $y$ and $\beta^\top x$ is larger again, $q^2/(q-\lambda\|C_\lambda^{-1}a\|^2)$. At $\lambda=0$ all three coincide with $a^\top C(0)^{-1}a = R^2_{\rm OLS}$, which is at most 1 because $C(0)-aa^\top\succeq 0$.

**Script 55.** The script computes $r_u = Z^\top x/N$, where $Z$ holds the z-scored units and $x$ is the standardised prior. This is exactly $\mathrm{Cov}(z_u, y)$, the loading of the prior in z-scored units. So $V = \sum_u r_u^2 = \|a_z\|^2$, apart from the pseudo-session bias correction. The prior's own eigenvalue in the operator the script uses (sample $C_L^\top(C_0+\lambda I)^{-1}C_L$, with $\lambda = \alpha\operatorname{tr}C_0/p$) is therefore

$$\rho^2 V q \quad\text{and not}\quad \rho^2 V .$$

The margin $\log(\rho^2V/\lambda_d)$ is too large by $\log(1/q)$. The statement "omits a factor $R^2\le 1$" is right, with the refinement that the omitted factor is $q$. For $\lambda>0$, $q$ is smaller than the ordinary ridge $R^2$ and smaller than the OLS $R^2$, so the optimism is at least $\log(1/R^2_{\rm OLS})$.

In the commuting approximation $q = V/(V+n+\lambda)$, where $n$ is the residual per-unit variance (about 1 minus the loading share for z-scored units). The corrected comparison term is then $\rho^2V^2/(V+n+\lambda)$. In practice $q$ can be estimated directly as $r^\top(\hat C_0+\lambda I)^{-1}r$, using the same bias-corrected $r$.

**Is there a reading under which $\rho^2V$ is the right term?** I found only two.

1. **An oracle input.** The variance of $x_{t+L}$ that is linearly explained by the *true* prior $y_t$ is $\|\mathrm{Cov}(x_{t+L},y_t)\|^2 = \rho^2\|a\|^2 = \rho^2V$. So $\rho^2V$ is the correct comparison if the predictor were given the latent itself rather than $x_t$. That is not the operator whose $\lambda_d$ the script computes.
2. **Perfect decodability.** The two terms coincide when $q=1$, meaning the prior is perfectly decodable from $x_t$ and $\lambda=0$. That is impossible with full-rank observation noise. It is approached only as the signal-to-noise ratio $s\to\infty$, for example with many units at fixed per-unit loading and fixed $\lambda$.

Other natural operators do not give $\rho^2V$. The unwhitened $C_L^\top C_L$ gives an own term $\rho^2V^2$. The CCA operator at $\lambda=0$ gives $\rho^2 R^4_{\rm OLS}$.

**Second issue: the own term is not an eigenvalue.** The margin compares an own term with an eigenvalue of the *full* operator. The own term is an exact eigenvalue only if the cross terms $\rho\,aa^\top C_\lambda^{-1}C_w(L)$ and their transposes vanish, as they do in the commuting case. In general they do not.

**Numerical check (c2.py).** I used 12 units, one AR(1) prior latent (lag-3 autocorrelation 0.729) plus an independent 3-latent non-commuting system and anisotropic noise.

- **The algebra.** The own term of $C(L)$ was exactly $\rho aa^\top$. The own-term operator had rank 1, with eigenvalue 0.287470582 against the formula's 0.287470582. Sherman–Morrison matched: $q = 0.25747 = s/(1+s)$.
- **The R² notions at λ = 0.5.** $q$ was 0.2575, the ordinary $R^2$ of the ridge decoder was 0.2860 (equal to $q+\lambda\|\beta\|^2$), and the squared correlation was 0.2896. The $\lambda=0$ value $a^\top C_0^{-1}a$ was 0.2914, and a 200,000-sample simulated OLS $R^2$ was 0.2901.
- **Script 55's quantities.** Script 55's formula for $V$, applied to the simulation, gave 0.0931, against the z-scored $\|a_z\|^2$ of 0.0930. With $\alpha = 0.3$: $\rho^2V = 0.0494$, but the own-term eigenvalue was $\rho^2Vq = 0.0053$, with $q = 0.107$. The margin is therefore overstated by $\log(1/q) = 2.24$ nats, a factor of 9.4.
- **Own term versus actual eigenvalue.** The corresponding eigenvalue of the full operator was 0.00515, close to but not equal to the own term (0.00528), because of the cross terms.

**Side observation (not a mathematical error).** In script 55, $V$ is computed on bins `inb`, z-scored on those bins, while the operator uses `Zf`, z-scored on all valid bins. The correlations themselves do not depend on scale, but the two quantities live in slightly different standardisations whenever unit variances differ between the bin sets.

---

## Claim 3. Commuting-case eigenvalues

**Verdict: TRUE.** The partial-whitening formula needs one convention stated.

**Derivation.** In the commuting case, $C(h)$, $C(0)$ and $C_\lambda$ are simultaneously diagonal in the orthonormal basis $\{a_i\}$ completed to all of $\mathbb{R}^n$. The eigenvalues of $C(h)$ are $\sigma_i^2\rho_i^h$ (this uses $\mathbb{E}[s_ts_{t+h}^\top]=\Sigma(A^h)^\top$ and white observation noise). The eigenvalues of $C_\lambda$ are $\sigma_i^2+n+\lambda$, and both are zero or $n+\lambda$ on the complement. Hence:

$$\text{RRR: } \frac{(\sigma_i^2\rho_i^h)^2}{\sigma_i^2+n+\lambda},\qquad \text{CCA: } \frac{(\sigma_i^2\rho_i^h)^2}{(\sigma_i^2+n+\lambda)^2},\qquad \text{weight } C_\lambda^{-\beta}:\ \frac{(\sigma_i^2\rho_i^h)^2}{(\sigma_i^2+n+\lambda)^{1+\beta}} .$$

**Conventions.**

- **Partial whitening.** The formula holds if $C_\lambda^{-\beta}$ is the weight matrix of the output norm, $\|e\|^2_W = e^\top C_\lambda^{-\beta}e$, so that the operator is $C_\lambda^{-\beta/2}C(h)^\top C_\lambda^{-1}C(h)C_\lambda^{-\beta/2}$. If instead $C_\lambda^{-\beta}$ is applied to the output vector itself, the effective weight matrix is $C_\lambda^{-2\beta}$ and the exponent becomes $1+2\beta$. The CCA case is the $\beta=1$ case of the first convention.
- **CCA with a penalty.** At $\lambda=0$ the CCA values are true squared canonical correlations between $x_t$ and $x_{t+h}$; this uses stationarity, so that $\mathrm{Var}(x_{t+h})=C(0)$. For $\lambda>0$ they are ridge-regularised versions, with the output side regularised by the same $\lambda$.

**Numerical check (c3.py).** I used 9 units, 4 latents with autoregressive coefficients 0.95, 0.7, −0.5 and 0.3 (including a negative one), $n=0.8$, $\lambda=0.6$, and lags 1 and 3. All three formulas matched the numerically computed spectra (`allclose`), for $\beta$ = 0.5 and 1. The $\lambda=0$ CCA values matched squared canonical correlations computed independently.

---

## Claim 4. Full-rank sufficiency

**Verdict: TRUE** under the stated premise that $C(h)$ has rank $K$. I tried hard to break it and could not. The "can fail" part (anisotropic noise with $\lambda>0$) is confirmed. A useful sharper sufficient condition for $\lambda>0$ is given below.

**Derivation.** $C(h) = L\,\Sigma(A^h)^\top L^\top$ has rank $K$ exactly when three things hold: $L$ has full column rank (so $K\le n$), $A$ has no zero eigenvalue, and $\Sigma\succ 0$. Under these conditions both the column space and the row space of $C(h)$ equal $\mathrm{span}(L)$. Non-diagonalisability and complex eigenvalues of $A$ are irrelevant: only the invertibility of $A^h$ matters.

The rank-$K$ encoder is $C_\lambda^{-1/2}U_K$. Here $U_K$ spans the column space of $C_\lambda^{-1/2}C(h)$, which is $C_\lambda^{-1/2}\mathrm{span}(L)$, so the encoder spans $C_\lambda^{-1}\mathrm{span}(L)$. The optimal linear decoder of $s_j$ from $x_t$ is $C(0)^{-1}L\Sigma e_j\in C(0)^{-1}\mathrm{span}(L)$. At $\lambda=0$ this lies in the encoder, so the normalised recovery is 1 for every latent. This uses only white observation noise; $L$, $Q$, $A$ and $R$ are otherwise arbitrary.

**Positive penalty.** If $R\,\mathrm{span}(L)\subseteq\mathrm{span}(L)$, then $C(0)$ and $C_\lambda$ both leave $\mathrm{span}(L)$ invariant and are invertible on it. So $C_\lambda^{-1}\mathrm{span}(L) = C(0)^{-1}\mathrm{span}(L) = \mathrm{span}(L)$ for every $\lambda\ge0$. Isotropic $R=nI$ is the special case the claim names. Generic anisotropic $R$ breaks the invariance.

**Numerical check (c4.py, c4b.py).** I ran 197 random models with 4 to 9 units and 1 to $n-1$ latents. The transition matrices were of four kinds: random; Jordan blocks (non-diagonalisable); rotation blocks conjugated by a random non-orthogonal matrix (complex eigenvalues and non-normal); and random again. Noise covariances $R$ had condition number up to 50, and horizons ran from 1 to 5.

- **Penalty 0.** Minimum normalised recovery was 1.000000000000 for every kind.
- **Isotropic noise, penalty 2.** Minimum recovery was again 1.000000000000.
- **Anisotropic noise, penalty 2.** Minimum recovery was 0.969, 0.966, 0.907 and 0.947 for the four kinds. These are counterexamples to the stronger statement, as the claim anticipates.
- **Encoder span.** The encoder equalled $C_\lambda^{-1}\mathrm{span}(L)$ to within 1.5e-5 rad.
- **Invariant-subspace condition (c4b.py).** An anisotropic $R$ that leaves $\mathrm{span}(L)$ invariant gave an encoder equal to $\mathrm{span}(L)$ at $\lambda=2$ (angle 2e-8).

**When the premise fails.** I used a nilpotent block in $A$, which makes $C(h)$ rank deficient. With rank 2 at lag 1, the rank-2 encoder recovered the first latent at only 0.03. With rank 1 at lag 2, two latents fell to 0.02 to 0.03. So the rank premise is essential.

**Practical caveat.** The premise can hold while $s_K/s_1$ is tiny; it went as low as 4e-8 in my random draws. Then the rank-$K$ encoder is population-correct but very poorly determined from finite data.

---

## Claim 5. Proxy residualisation

**Verdict: TRUE**, for both parts.

**Derivation.** Set up the model as follows. The $b$-coordinate is $x^b_t = \sigma_d d_t + \varepsilon^b_t$. The proxy is $q_t=d_t+e_t$, with $e$ white, of variance $v_e$, and independent of everything else, so that $r^2 = 1/(1+v_e)$.

**(i) Residualising each time point on its own proxy.** The same-time regression coefficient is $\mathrm{Cov}(x_t,q_t)/\mathrm{Var}(q_t) = \sigma_d r^2\,b$. The $b$-coordinate of the residual is $\sigma_d(1-r^2)d_t - \sigma_d r^2 e_t + \varepsilon^b_t$. Using $r^4v_e = r^2(1-r^2)$, its variance is

$$\sigma_d^2(1-r^2)^2+\sigma_d^2r^2(1-r^2)+n = \sigma_d^2(1-r^2)+n .$$

Since $e$ and $\varepsilon$ are white, the lag-$h$ autocovariance is $\sigma_d^2(1-r^2)^2\rho_d^h$.

**(ii) Partial lagged covariance.** Conditioning on $q_t$ alone,

$$\sigma_d^2\rho_d^h - \frac{\sigma_d\cdot\sigma_d\rho_d^h}{1+v_e} = \sigma_d^2(1-r^2)\rho_d^h .$$

This is a linear partial covariance; it equals the conditional covariance under Gaussianity. The $z$ direction is untouched in both cases.

**Numerical check (c5.py).** I simulated a series of length $10^6$ with $\sigma_d^2=2.89$, $\rho_d=0.6$, $v_e=0.8$, $n=0.7$ and $h=3$.

| Quantity | Simulated | Theory |
|---|---|---|
| Regression coefficient | 0.946 | 0.944 |
| Residual variance | 1.981 | 1.984 |
| Residual lag-3 autocovariance | 0.1215 | 0.1233 |
| Partial covariance | 0.2766 | 0.2774 |

The $z$-direction partial covariance was unchanged at 1.228, against 1.232. All differences are within Monte Carlo error.

---

## Claim 6. Multi-horizon objective and the Gordan-type criterion

**Verdict: TRUE**, under two clarifications. First, the penalty must be $\lambda\|B_hW^\top\|_F^2$ on each composite map, with a common $\lambda$. Second, "top-1" must mean strictly top-1. The alternative theorem used is strictly Ville's theorem (the nonnegative-variable form of Gordan's).

**Reduction.** For a fixed encoder $W$, the optimal head is $B_h = C(h)^\top W(W^\top C_\lambda W)^{-1}$. The resulting objective is

$$\sum_h w_h\big[\operatorname{tr}C(0) - \operatorname{tr}(\Pi_P\, C_\lambda^{-1/2}C(h)C(h)^\top C_\lambda^{-1/2})\big],$$

where $P = C_\lambda^{1/2}W$ and $\Pi_P$ is the orthogonal projector onto $\mathrm{span}(P)$. By Ky Fan's maximum principle, the optimal $P$ is spanned by the top-$k$ eigenvectors of $M=\sum_h w_hC_\lambda^{-1/2}C(h)C(h)^\top C_\lambda^{-1/2}$, and $W = C_\lambda^{-1/2}P$.

The penalty form matters. If $B_h$ and $W$ were penalised separately, or with horizon-specific $\lambda$, the operator would change.

**Gordan step.** In the commuting case, the eigenvalue of $M$ for latent $i$ is $\sum_h w_h\lambda_i(h)$; the complement has eigenvalue 0. Let $D$ be the matrix whose rows are $v_j = (\lambda_j(h)-\lambda_z(h))_{h\in H}$, one row per nuisance $j$. Then $z$ is strictly top-1 for some $w\ge0$ exactly when there is a $w\ge 0$ with $Dw<0$ in every coordinate. Such a $w$ is automatically nonzero, and $\lambda_z(h)>0$ beats the complement provided $\rho_z\ne0$.

Ville's theorem says that exactly one of two things holds: either there is $w\ge0$ with $Dw<0$, or there is $y\ge0$, $y\ne0$, with $D^\top y\ge0$. Normalising $y$ turns the second alternative into "some convex combination of the $v_j$ is componentwise at least 0". The stated equivalence follows.

**Ties.** If "top-1" allows ties (weakly largest), the right condition is different. Weak top-1 for some nonzero $w\ge0$ means $Dw\le 0$. By Ville's theorem applied to $-D^\top$, this holds exactly when there is no $y\ge0$ with $D^\top y>0$ strictly. With the convex-combination criterion as stated, a nuisance identical to $z$ (a zero row) correctly rules out strict selection.

**Numerical check (c6.py, c6b.py).**

- **Reduction.** I used a non-commuting model with 7 units, 4 latents, rank 2, horizons 1, 3 and 6, and weights 0.5, 1 and 2. The eigen-solution gave 1530.089187. This matched "constant minus the sum of the top-$k$ eigenvalues" (1530.089187) and a joint brute-force L-BFGS fit over $W$ and all heads (1530.089193).
- **Alternative.** In 2000 random commuting cases (1 to 4 nuisances, horizons 1 to 32, negative autoregressive coefficients allowed), I solved both alternatives as linear programs. Exactly one held in every case; $z$ was selectable in 839.
- **Random search.** A random search over the weights never found a strictly separating $w$ that the linear program missed.
- **Note on my own first run.** It reported 14 such disagreements. These were a numerical-scaling artefact of my linear program, caused by eigenvalues as small as about $10^{-20}$ at long horizons. Rescaling each column, which is a legitimate change of variables for $w$, removed them. This is a warning for anyone implementing the criterion numerically, not a flaw in the claim.
- **Ties.** The tie case behaved as described: not strictly selectable.

---

## Claim 7. Spectral selectability

**Verdict: TRUE**, for strict top-1 and a single nuisance.

**Derivation.** Applying the same linear time-invariant (LTI) filter $F$ to every unit keeps the problem diagonal in $\{a,b,\text{complement}\}$. With $\int$ denoting the normalised integral over frequency, the PCA eigenvalues are

$$\sigma_z^2\!\int|F|^2S_z+n\!\int|F|^2,\qquad \sigma_d^2\!\int|F|^2S_d+n\!\int|F|^2,\qquad n\!\int|F|^2 .$$

This only needs the noise to be spatially isotropic. So $z$ is strictly top-1 exactly when $\int|F|^2(\sigma_z^2S_z-\sigma_d^2S_d)>0$, which also forces $\sigma_z^2\int|F|^2S_z>0$.

- **Only if.** If $\sigma_z^2S_z\le\sigma_d^2S_d$ almost everywhere, the integral is at most 0 for every $F$.
- **If.** If the inequality is strict on a set of positive measure, take $|F|^2$ to be the indicator of that set (an ideal, non-causal band filter). For continuous spectra a smooth FIR bump on an open subset also works.

With several nuisances the pairwise conditions are not sufficient. One then needs a single $|F|^2$ that works against all of them at once, which is a Gordan-type condition in function space.

**AR(1) case.** The unit-variance AR(1) spectrum is $S(\omega) = (1-\rho^2)/(1-2\rho\cos\omega+\rho^2)$. The ratio $S_z/S_d$ is a linear-fractional function of $c=\cos\omega$ with a positive denominator:

$$\frac{S_z}{S_d}=\frac{1-\rho_z^2}{1-\rho_d^2}\cdot\frac{(1+\rho_d^2)-2\rho_d c}{(1+\rho_z^2)-2\rho_z c}.$$

Its derivative in $c$ has the sign of $(\rho_z-\rho_d)(1-\rho_z\rho_d)$, so the ratio is monotone. The supremum is therefore at $\omega=0$ or $\omega=\pi$, and by continuity strict excess at an endpoint implies a set of positive measure. Checking $\omega=0$ and $\omega=\pi$ suffices, with strict inequality, where $S(0)=(1+\rho)/(1-\rho)$ and $S(\pi)=(1-\rho)/(1+\rho)$.

**Numerical check (c7_10.py).**

- **Monotonicity and the endpoint rule.** Across 5000 random AR(1) pairs (both signs) on a grid of 20,001 frequencies, the ratio was never non-monotone. The endpoint rule never disagreed with the "positive-measure set" criterion.
- **Worked example.** The slow but weak latent had variance 0.5 and coefficient 0.97; the fast but strong nuisance had variance 2.0 and coefficient 0.3; the noise variance was 1. Unfiltered PCA eigenvalues were 1.5 for $z$ and 3.0 for $d$. After an ideal low-pass they were 0.343 for $z$ and 0.075 for $d$.
- **Time-domain confirmation.** On a 400,000-sample simulation, the top principal component flipped from the $d$ axis to the $z$ axis after a 4th-order Butterworth low-pass.

---

## Claim 8. Random walk in a window

**Verdict: TRUE**, for the sample variance with $1/T$ normalisation. With $1/(T-1)$ normalisation the expectation is $q(T+1)/6$ instead.

**Derivation.** Write $X_t=\sum_{s\le t}\xi_s$ with $\mathrm{Var}(\xi)=q$, so that $\mathrm{Cov}(X_s,X_t)=q\min(s,t)$. A starting offset is removed by demeaning. Then

$$\mathbb{E}S = \frac1T\sum_t\mathrm{Var}X_t - \mathrm{Var}\bar X = q\Big[\frac{T+1}{2}-\frac{(T+1)(2T+1)}{6T}\Big] = \frac{q(T^2-1)}{6T}.$$

By Brownian scaling, $S/(qT)\to Y=\int_0^1(B-\bar B)^2$. The covariance kernel of demeaned Brownian motion is

$$K(s,t)=\min(s,t)-s+\tfrac{s^2}{2}-t+\tfrac{t^2}{2}+\tfrac13 .$$

Its eigenfunctions are $\sqrt2\cos(k\pi u)$ with eigenvalues $1/(\pi^2k^2)$. So $Y=\sum_k Z_k^2/(\pi^2k^2)$, giving $\mathbb{E}Y=1/6$ and $\mathrm{Var}Y = 2\sum_k 1/(\pi^4k^4)=1/45$. The coefficient of variation is $6/\sqrt{45}=0.8944$. This limit does not depend on the increment distribution (by the functional central limit theorem); finite-$T$ values do depend on its kurtosis.

**Numerical check.**

| Window length $T$ | Exact Gaussian coefficient of variation |
|---|---|
| 10 | 0.9145 |
| 100 | 0.89463 |
| 1000 | 0.89443 |
| 3000 | 0.89443 |

For every $T$, the exact expected variance equalled $(T^2-1)/(6T)$ to all printed digits. The limit $\sqrt{1/45}\cdot 6$ is 0.894427. The eigenvalues of the discretised kernel, multiplied by $\pi^2k^2$, were 1.00000 for $k$ from 1 to 6. A Monte Carlo run with $T=2000$ gave $S/T$ of 0.1662 (against 1/6) and a coefficient of variation of 0.890.

---

## Claim 9. Variance of the mean cross-product of two independent AR(1) series

**Verdict: TRUE** asymptotically, meaning $N(1-\rho_z\rho_d)\gg1$. It needs $z$ and $d$ to be independent, not merely uncorrelated; Gaussianity is not needed.

**Derivation.** By independence, $\mathbb{E}[z_td_tz_{t+k}d_{t+k}]=(\rho_z\rho_d)^{|k|}$. With $r=\rho_z\rho_d$,

$$N\,\mathrm{Var}\Big(\frac1N\sum_t z_td_t\Big) = 1+2\sum_{k=1}^{N-1}\Big(1-\frac kN\Big)r^k \;\to\; \frac{1+r}{1-r}.$$

**Numerical check.** I used $N=5000$ and 1500 replicates. The table shows $N$ times the variance.

| Autoregressive coefficients | Monte Carlo | Exact finite-$N$ | Limit formula |
|---|---|---|---|
| 0.9 and 0.8 | 5.86 | 6.139 | 6.143 |
| 0.99 and 0.5 | 2.83 | 2.960 | 2.960 |
| −0.7 and 0.6 | 0.421 | 0.409 | 0.408 |

The Monte Carlo standard error is about 4%, so all rows agree within it.

---

## Claim 10. Crossover horizon

**Verdict: TRUE.** Under the claim's own premise, the CCA threshold is *always* the smaller one. The prefactor $c$ and the gain $k$ are both strictly increasing in $\sigma^2$, so $c_z<c_d$ is equivalent to $\sigma_z<\sigma_d$, and the "whenever" condition is automatic. "Slower" should be read as $|\rho_z|>|\rho_d|$.

**Derivation.** For RRR, $z$ beats $d$ when $c_z\rho_z^{2h}>c_d\rho_d^{2h}$. That is, $h>\ln(c_d/c_z)/(2\ln(\rho_z/\rho_d))$, given $\rho_z>\rho_d>0$. For CCA it is $k_z^2\rho_z^{2h}>k_d^2\rho_d^{2h}$, that is, $h>\ln(k_d/k_z)/\ln(\rho_z/\rho_d)$. Write $m=n+\lambda$ and use $c_i = \sigma_i^2k_i$. The RRR threshold minus the CCA threshold is

$$\frac{\ln\!\big[(\sigma_d^2+m)/(\sigma_z^2+m)\big]}{2\ln(\rho_z/\rho_d)},$$

which is positive exactly when $\sigma_d>\sigma_z$. At the threshold itself the two latents tie, and in practice $h$ is restricted to integers.

**Numerical check (c10.py).** I generated 10,078 random cases satisfying the premise and compared in log space on a horizon grid up to 200. There were 0 errors in either threshold, 0 violations of "the CCA threshold is smaller", and the CCA threshold was never negative. My first run compared raw powers, and about 140 apparent failures appeared from floating-point underflow of $\rho^{2h}$ at large $h$. They vanished in log space, so they were an artefact of my check, not of the claim.

---

## Errors and weaknesses found, ranked by importance

1. **Script 55's margin is optimistic (claim 2).** It compares the prior's oracle explained variance, rho squared times V, with an eigenvalue of an operator whose input is the noisy activity x_t. The prior's actual own eigenvalue in that operator is smaller by the factor q (the penalised decodability of the prior from x_t, which is at most the OLS R-squared and at most 1). In my realistic toy example q was 0.107, so the margin was inflated by about 2.2 nats. Because q varies across sessions and lags, the bias is not a constant offset. It can therefore change rank correlations and the sign of the margin, not just shift it. The corrected term multiplies by q; in the commuting approximation that means replacing V by V squared over (V plus the per-unit noise plus the penalty). rho squared times V is the right term only for an oracle input (the latent itself) or in the limit of perfect decodability with no penalty.
2. **The own term is not an exact eigenvalue (claim 2, secondary).** Even after multiplying by q, the own term equals an eigenvalue of the full operator only when cross terms between the prior and the other lagged structure vanish, as in the commuting case. Otherwise the comparison is approximate.
3. **"q is the ridge population R-squared" holds only in one sense (claim 2).** That is true only at zero penalty, or if ridge R-squared is defined as one minus the minimum penalised risk. The ordinary R-squared of the population ridge decoder is q plus a positive penalty-dependent term, and the squared correlation is larger still. This does not weaken item 1, since q is at most the OLS R-squared in any case.
4. **"Minimum risk" in claim 1 is the penalised objective.** The prediction error of the minimiser is lower by the penalty times the squared Frobenius norm of the minimiser. The solution is unique only when the k-th and (k+1)-th singular values differ.
5. **Claim 6 needs strict top-1 and the right penalty.** The criterion holds for strict top-1 (Ville's theorem) with the penalty on each composite map and a shared penalty. For "top-1 allowing ties" the dual condition changes, and with differently placed penalties the reduction changes. Implementations also need column rescaling, because long-horizon eigenvalues underflow.
6. **Convention dependence (claims 3 and 8).** The partial-whitening exponent is 1 + beta only if the matrix to the power minus beta is the weight matrix of the norm; it is 1 + 2 beta if that matrix is applied to the outputs. The random-walk expectation formula assumes the 1/T normalised sample variance.
7. **Conditions to state explicitly.** For claim 4, the rank premise means full-column-rank loadings, an invertible transition matrix and a positive-definite stationary covariance; my nilpotent example shows recovery collapsing without it, and finite-sample conditioning can be extremely poor even when it holds. For claim 7, a single nuisance and strict inequality are required; with several nuisances the pairwise test is not sufficient. For claim 9, the formula is asymptotic and needs independence, not just uncorrelatedness. For claim 10, the condition sigma_z below sigma_d is implied by the premise, so the "whenever" adds nothing and the CCA threshold is always the smaller.

No claim was found to be false as a mathematical statement under its natural reading. The substantive error is the applied one in item 1: script 55's margin omits the decodability factor.
