# 02. Finite-sample theory for estimated predictive subspaces

Area: matrix perturbation, spiked models and random matrix theory (RMT) for covariance, cross-covariance, autocovariance and CCA, and estimation from temporally dependent observations. Written 2026-12-06 by the literature agent for this area. Reading levels follow the shared brief: [FULL] means the relevant sections of the full text were read this session, [ABSTRACT] means only the abstract, landing page or registry metadata was checked, [UNVERIFIED] means background knowledge that was not fetched.

A note on provenance. Everything attributed to a paper below was read in that paper this session unless the entry says otherwise. Several statements are my own derivations connecting the literature to the project's objective; these are marked "(derivation, not from the literature)" and should be checked before being relied on. One of them (the finite-sample bias of the lagged objective, Section C.2) was checked by a small synthetic simulation in the scratchpad (not on project data).

---

## A. Overview: what this area says about the project's setting

### A.1 The object being estimated

The project's encoder is a top-k eigenspace of the symmetric matrix

$$
G \;=\; C_\lambda^{-1/2}\, C(h)\, C(h)^\top\, C_\lambda^{-1/2}, \qquad C_\lambda = C(0) + \lambda I ,
$$

where $C(0)$ is the lag-0 covariance of the $p$-dimensional activity vector and $C(h) = \mathbb{E}[x_t x_{t+h}^\top]$ is the lag-$h$ cross-covariance. In practice every ingredient is replaced by a sample version computed from $N$ time bins, giving

$$
\hat G \;=\; \hat C_\lambda^{-1/2}\, \hat C(h)\, \hat C(h)^\top\, \hat C_\lambda^{-1/2}.
$$

Three features of this estimator decide which parts of the literature apply. First, $\hat G$ is built from a *cross-covariance between two time-shifted copies of the same series*, not from a covariance matrix of independent samples. Second, the input side is *whitened* by an *estimated* ridge-regularised covariance, so the estimation error has two sources: the lagged cross-covariance and the whitening. Third, the rows of the data matrix (time bins) are *temporally dependent*, and different latent variables have different autocorrelations, so there is no single "effective sample size".

The literature splits cleanly into two kinds of results. Non-asymptotic perturbation bounds (Davis-Kahan, Wedin, Yu-Wang-Samworth, Cai-Zhang) apply to any estimate and convert a bound on $\|\hat G - G\|$ into a bound on the angle between estimated and population eigenspaces; they are general but only as sharp as the norm bound fed into them, and they give sufficient conditions, not thresholds. Proportional-asymptotic RMT results (BBP, Paul, Benaych-Georges and Nadakuditi, Bao et al., Bykhovskaya and Gorin, Li-Wang-Yao, Tieplova and Loubaton, Ding and Yang) give exact limits of sample eigenvalues and eigenvector overlaps when the dimension $p$ and sample size $N$ grow together, including sharp detection thresholds (the BBP phase transition). These are sharp but each holds under a specific model: i.i.d. samples, or a single lag without whitening, or white noise, or separable temporal correlation. None of them treats exactly $\hat G$.

### A.2 The main findings for the project, in brief

The weak-latent questions in the brief have clear answers in the spiked-model literature for the i.i.d. covariance and i.i.d. CCA cases, and partial answers for lagged autocovariance. A weak latent that is not among the top $k$ population eigenvalues is asymptotically absent from the top-$k$ sample eigenspace: its squared overlap is of order $1/N$ (Paul 2007, Theorem 5), which is the same order as random chance in the proportional regime but tends to zero, unlike chance, when $p$ is fixed. A weak latent that is among the top $k$ is detectable only above a BBP-type threshold that depends on the dimension-to-sample ratio $p/N$ and, for lagged objectives, on both its variance and its lag autocovariance (Li, Wang and Yao 2017). In fixed-rank asymptotics, strong spikes elsewhere do *not* change the weak spike's threshold or limiting overlap (Benaych-Georges and Nadakuditi 2011, Theorems 2.1 and 2.2), but they do slow its finite-sample rate when the strong spikes grow with dimension (Lam, Yao and Bathia 2011, Theorem 4), and a strong *temporal* or broad-spectrum nuisance changes the noise bulk itself and hence the threshold (Ding and Yang 2021).

Two further findings are directly relevant and less obvious. In high dimensions the *sample lagged autocovariance* produces outlier singular values even for factors with zero lag autocovariance, provided their variance is large (Li, Wang and Yao 2017, Corollary 2.2), and the count of outlier singular values of the past-future autocovariance is "almost independent" of the true predictive dimension, whereas the count of outlier canonical correlations is not (Tieplova and Loubaton 2021, abstract). My own calculation (Section C.2) shows why: the finite-sample lagged objective is, in expectation, the population objective plus a term of order $p/N$ proportional to the PCA (variance) objective, plus slowness-weighted Bartlett terms. So finite-sample lagged RRR partially reverts to variance ranking, and input-side whitening with small ridge removes most of that reversion. This gives a concrete mechanism by which recovery of a relevant latent can *decrease* as $N$ grows, which the learning-curve literature calls "dipping" (Loog and Duin 2012; Viering and Loog 2023).

---

## B. Sources

### B.1 Perturbation of eigenspaces and singular subspaces

**Davis, C. and Kahan, W. M. (1970). The rotation of eigenvectors by a perturbation. III. SIAM Journal on Numerical Analysis 7(1), 1-46. doi:10.1137/0707001.** Reading level [ABSTRACT]: metadata verified through the Crossref record of the DOI; the original was not fetched. The statement used here is the restatement in Yu, Wang and Samworth (2015, their Theorem 1), which I read in full. In that form: for symmetric $\Sigma$ and $\hat\Sigma$ with eigenvalues ordered decreasingly, and $V$, $\hat V$ the eigenvectors for indices $r,\dots,s$ ($d = s-r+1$),

$$
\|\sin\Theta(\hat V, V)\|_F \le \frac{\|\hat\Sigma - \Sigma\|_F}{\delta},
$$

where $\delta$ is the distance between the population eigenvalues $[\lambda_s, \lambda_r]$ and the *sample* eigenvalues outside the index range. (The arXiv v1 text prints the excluded set as $(-\infty, \hat\lambda_{s-1}] \cup [\hat\lambda_{r+1}, \infty)$ with $\hat\lambda_0 = -\infty$, $\hat\lambda_{p+1} = \infty$. With decreasing ordering the intended set is presumably the sample eigenvalues with indices outside $r,\dots,s$, i.e. $(-\infty, \hat\lambda_{s+1}] \cup [\hat\lambda_{r-1}, \infty)$. I report this as printed and flag the likely index slip; the published version was not checked.) (Yu et al. note that the original numerator is $\|V\Lambda - \hat\Sigma V\|_F$, which statisticians usually bound by $\|\hat\Sigma - \Sigma\|_F$; the Frobenius norm can be replaced by the operator norm.) The awkward feature is that the gap mixes population and sample eigenvalues.

**Wedin, P.-Å. (1972). Perturbation bounds in connection with singular value decomposition. BIT 12(1), 99-111. doi:10.1007/BF01932678.** Reading level [ABSTRACT]: metadata verified via Crossref; the statement used is the restatement in Cai and Zhang (2018, Section 2.3), which I read. For $\hat X = X + Z$ with leading-$r$ singular subspaces $U, V$ (population) and $\hat U, \hat V$ (sample), if $\delta = \sigma_{\min}(\hat\Sigma_1) - \sigma_{\max}(\Sigma_2) > 0$ (smallest leading *sample* singular value minus largest trailing *population* singular value), then

$$
\max\{\|\sin\Theta(V,\hat V)\|,\ \|\sin\Theta(U,\hat U)\|\} \le \frac{\max\{\|Z\hat V\|,\ \|\hat U^\top Z\|\}}{\delta}.
$$

The same denominator serves both sides, which is what Cai and Zhang improve on.

**Yu, Y., Wang, T. and Samworth, R. J. (2015). A useful variant of the Davis-Kahan theorem for statisticians. Biometrika 102(2), 315-323. doi:10.1093/biomet/asv008. arXiv:1405.0680.** Reading level [FULL] (Theorems 1, 2 and 4 and Corollary 3 read via ar5iv). Theorem 2 replaces the mixed gap by a population-only gap: with the same notation and $\lambda_0 = \infty$, $\lambda_{p+1} = -\infty$, if $\min(\lambda_{r-1} - \lambda_r,\ \lambda_s - \lambda_{s+1}) > 0$ then

$$
\|\sin\Theta(\hat V, V)\|_F \le \frac{2\min\left(d^{1/2}\|\hat\Sigma - \Sigma\|_{op},\ \|\hat\Sigma - \Sigma\|_F\right)}{\min(\lambda_{r-1} - \lambda_r,\ \lambda_s - \lambda_{s+1})},
$$

and there is an orthogonal $\hat O$ with $\|\hat V\hat O - V\|_F$ bounded by the same expression with $2$ replaced by $2^{3/2}$. Theorem 4 is the singular-vector version (a variant of Wedin's theorem): for $A, \hat A \in \mathbb{R}^{p\times q}$,

$$
\|\sin\Theta(\hat V, V)\|_F \le \frac{2\,(2\sigma_1 + \|\hat A - A\|_{op})\min\left(d^{1/2}\|\hat A - A\|_{op},\ \|\hat A - A\|_F\right)}{\min(\sigma_{r-1}^2 - \sigma_r^2,\ \sigma_s^2 - \sigma_{s+1}^2)},
$$

and the same bound holds for the left singular vectors. Assumptions: none beyond symmetry (or nothing, for the SVD version); this is a deterministic inequality. What it establishes for us: for the top-$k$ eigenspace of $G$ ($r = 1$, $s = k$) the only population quantity that matters is the gap $g_k - g_{k+1}$ between the $k$-th and $(k+1)$-th eigenvalues of $G$. If the relevant latent sits at position $k$ and the next population eigenvalue is close, the bound becomes useless even for small $\|\hat G - G\|$. What it does not establish: a threshold or an exact limit; the bound is loose by the factor $2$ and by using the operator norm of the whole perturbation rather than its projection onto the relevant directions.

**Cai, T. T. and Zhang, A. (2018). Rate-optimal perturbation bounds for singular subspaces with applications to high-dimensional statistics. Annals of Statistics 46(1), 60-89. doi:10.1214/17-AOS1541. arXiv:1605.00353.** Reading level [FULL] for Sections 2-3 and 5 (Theorems 1-4 and 7 and the proof structure of Theorem 7). Theorem 1 gives *separate* bounds for left and right singular subspaces. With $Z_{12} = P_U Z P_{V_\perp}$, $Z_{21} = P_{U_\perp} Z P_V$, $z_{ij} = \|Z_{ij}\|$, $\alpha = \sigma_{\min}(U^\top \hat X V)$, $\beta = \|U_\perp^\top \hat X V_\perp\|$, and the condition $\alpha^2 > \beta^2 + z_{12}^2 \wedge z_{21}^2$,

$$
\|\sin\Theta(V,\hat V)\| \le \frac{\alpha z_{12} + \beta z_{21}}{\alpha^2 - \beta^2 - z_{12}^2\wedge z_{21}^2}\wedge 1, \qquad
\|\sin\Theta(U,\hat U)\| \le \frac{\alpha z_{21} + \beta z_{12}}{\alpha^2 - \beta^2 - z_{12}^2\wedge z_{21}^2}\wedge 1 .
$$

Theorem 2 shows these are sharp up to constants. Theorems 3 and 4 give matching upper and lower minimax rates in the low-rank-plus-i.i.d.-noise model $Y = X + Z$ ($p_1 \times p_2$, rank $r$, noise variance 1, smallest signal singular value $\sigma_r$):

$$
\mathbb{E}\|\sin\Theta(V,\hat V)\|^2 \asymp \frac{p_2(\sigma_r^2 + p_1)}{\sigma_r^4}\wedge 1, \qquad
\mathbb{E}\|\sin\Theta(U,\hat U)\|^2 \asymp \frac{p_1(\sigma_r^2 + p_2)}{\sigma_r^4}\wedge 1 .
$$

So the right subspace is consistent once $\sigma_r^2 \gg (p_1p_2)^{1/2} + p_2$ and the left once $\sigma_r^2 \gg (p_1p_2)^{1/2} + p_1$, whereas Wedin's bound needs order $p_1 + p_2$; when $p_1 \gg p_2$ there is a regime where the right subspace is recovered and the left is not. Section 5 (Theorem 7) applies this to CCA with *estimated* whitening: with $S = \Sigma_X^{-1/2}\Sigma_{XY}\Sigma_Y^{-1/2}$ and $\hat S = \hat\Sigma_X^{-1/2}\hat\Sigma_{XY}\hat\Sigma_Y^{-1/2}$, the loss on the left canonical directions $\hat A = \hat\Sigma_X^{-1/2}\hat U_S$ is bounded by a sin-theta term for $\hat U_S$ plus a whitening term $\|\hat\Sigma_X^{-1/2} - I\|^2 \le C p_1/n$ (after setting $\Sigma_X = I$), giving a rate of order $p_1(n\sigma_r^2(S) + p_2)/(n^2\sigma_r^4(S))$ under $\sigma_r^2(S) \ge C\big((p_1p_2)^{1/2} + p_1 + p_2^{3/2}n^{-1/2}\big)/n$. Assumptions compared with ours: i.i.d. Gaussian samples, full (not ridge) whitening, $X$ and $Y$ separate variable sets. What it establishes for us: (i) the input-side (encoder) and output-side subspaces of the lagged regression can have different recoverability, and the side with the larger dimension is the harder one; (ii) the whitening error enters additively at order $p/n$. What it does not: temporal dependence, the lagged structure in which $X$ and $Y$ are shifted copies of one series, or ridge whitening.

**Application to the project's $\hat G$ (derivation, not from the literature).** Write $W = C_\lambda^{-1/2}$, $\hat W = \hat C_\lambda^{-1/2}$, $A = C(h)$, $\Delta_h = \hat C(h) - C(h)$, $\Delta_0 = \hat C(0) - C(0)$. Using $\hat W - W = \hat W\,(C_\lambda^{1/2} - \hat C_\lambda^{1/2})\,W$ and the standard square-root perturbation inequality $\|P^{1/2} - Q^{1/2}\| \le \|P - Q\|/(\lambda_{\min}(P)^{1/2} + \lambda_{\min}(Q)^{1/2})$ for positive definite $P, Q$ (background, not fetched this session), one gets $\|\hat W - W\| \le \|\Delta_0\|/(2\lambda^{3/2})$ and $\|W\|, \|\hat W\| \le \lambda^{-1/2}$. Expanding $\hat G - G$ then gives, to first order,

$$
\|\hat G - G\| \;\lesssim\; \frac{(2\|C(h)\| + \|\Delta_h\|)\,\|\Delta_h\|}{\lambda} \;+\; \frac{\|C(h)\|^2\,\|\Delta_0\|}{\lambda^{2}} .
$$

Feeding this into Yu-Wang-Samworth Theorem 2 bounds $\|\sin\Theta(\hat U_k, U_k)\|$ by $2\sqrt{k}\,\|\hat G - G\|/(g_k - g_{k+1})$. The encoder is the span of $\hat W\hat U_k$, so a further whitening error of order $\|\hat W - W\|\cdot\|W^{-1}\|$, amplified by the condition number of $W$, is added when passing from $U_k$ to the encoder. Two qualitative messages follow. The whitening error is weighted by $\lambda^{-2}$, so small ridge makes the bound blow up, which is the non-asymptotic counterpart of the RMT fact that $\hat C(0)^{-1}$ is badly biased when $p/N$ is not small. And the bound is controlled by the *global* operator norm of $\Delta_h$ and $\Delta_0$, which, under temporal dependence, is dominated by the slowest high-variance component (Section B.5); this is pessimistic for the weak latent's own direction, and the RMT results below are needed for sharp statements.

### B.2 Spiked covariance models and the BBP phase transition

**Johnstone, I. M. (2001). On the distribution of the largest eigenvalue in principal components analysis. Annals of Statistics 29(2), 295-327. doi:10.1214/aos/1009210544.** Reading level [ABSTRACT]: metadata via Crossref; the Project Euclid PDF refused automated download. From secondary descriptions read this session (Paul 2007, Section 1; Ding and Yang 2021, Section 1) this paper established the Tracy-Widom limit of the largest eigenvalue of a white Wishart matrix and is the origin of the "spiked covariance model" name. I did not verify its theorem numbers or its own spiked-model section.

**Baik, J., Ben Arous, G. and Péché, S. (2005). Phase transition of the largest eigenvalue for nonnull complex sample covariance matrices. Annals of Probability 33(5), 1643-1697. doi:10.1214/009117905000000233. arXiv:math/0403022.** Reading level [FULL] for Section 1 (setup and Theorem 1.1). Setting: $M$ i.i.d. *complex* Gaussian samples of $N$ variables, $M/N = \gamma^2 \ge 1$, covariance eigenvalues $\ell_1,\dots,\ell_r$ and the rest equal to 1. Theorem 1.1: if the top spikes equal $1 + \gamma^{-1}$ (critical) or lie below it, the largest sample eigenvalue sits at the bulk edge $(1+\gamma^{-1})^2$ with $M^{2/3}$ Tracy-Widom-type fluctuations (distributions $F_k$); if $\ell_1 > 1 + \gamma^{-1}$ it separates to

$$
\ell_1 + \frac{\ell_1\gamma^{-2}}{\ell_1 - 1}
$$

with $\sqrt{M}$ Gaussian-type fluctuations. In the more common notation $c = p/n$ (dimension over samples), $\gamma^{-1} = \sqrt{c}$, so the BBP threshold is $\ell > 1 + \sqrt{c}$. Eigenvalues only; no eigenvectors.

**Paul, D. (2007). Asymptotics of sample eigenstructure for a large dimensional spiked covariance model. Statistica Sinica 17(4), 1617-1642.** No DOI found; verified on the Statistica Sinica article page (www3.stat.sinica.edu.tw/statistica/j17n4/j17n418/). Reading level [FULL] (Sections 1-2: Theorems 1-6 read from the journal PDF). Setting: i.i.d. real Gaussian observations in dimension $p$ (Paul writes $N$) with $n$ samples, $\Sigma = \mathrm{diag}(\ell_1,\dots,\ell_M,1,\dots,1)$, $p/n \to \gamma \in (0,1)$. Theorems 1-2 (due to Baik and Silverstein 2006): the $\nu$-th sample eigenvalue converges to $(1+\sqrt\gamma)^2$ if $\ell_\nu \le 1 + \sqrt\gamma$ and to $\ell_\nu(1 + \gamma/(\ell_\nu - 1))$ otherwise. Theorem 4 is the eigenvector phase transition: if $\ell_\nu > 1 + \sqrt\gamma$ with multiplicity one,

$$
|\langle p_\nu, e_\nu\rangle| \xrightarrow{a.s.} \sqrt{\frac{1 - \gamma/(\ell_\nu - 1)^2}{1 + \gamma/(\ell_\nu - 1)}},
$$

and if $\ell_\nu \le 1 + \sqrt\gamma$ then $\langle p_\nu, e_\nu\rangle \to 0$. Theorem 5 gives the second-order behaviour of the "signal part" $p_{A,\nu}$ (the first $M$ coordinates) of the sample eigenvector for a supercritical simple spike:

$$
\sqrt{n}\left(\frac{p_{A,\nu}}{\|p_{A,\nu}\|} - e_\nu\right) \Rightarrow N_M\big(0, \Sigma_\nu(\ell_\nu)\big), \qquad
\Sigma_\nu(\ell_\nu) = \frac{1}{1 - \gamma/(\ell_\nu - 1)^2}\sum_{k\ne\nu}\frac{\ell_k\ell_\nu}{(\ell_k - \ell_\nu)^2}e_ke_k^\top ,
$$

and Theorem 6 says the "noise part" $p_{B,\nu}/\|p_{B,\nu}\|$ is uniformly distributed on the sphere of the noise coordinates. Section 2.3 credits the physics derivation of the eigenvector transition ("retarded learning") to Hoyle and Rattray (2004). This paper directly answers the first key question (Section C.1): the overlap of the $\nu$-th sample eigenvector with *another* spike direction $e_k$ is $O_P(n^{-1/2})$, with a constant governed by $\ell_k\ell_\nu/(\ell_k - \ell_\nu)^2$. Assumptions versus ours: i.i.d. samples, isotropic noise, PCA (not a lagged objective), $\gamma < 1$.

**Benaych-Georges, F. and Nadakuditi, R. R. (2011). The eigenvalues and eigenvectors of finite, low rank perturbations of large random matrices. Advances in Mathematics 227(1), 494-521. doi:10.1016/j.aim.2011.02.007. arXiv:0910.2120.** Reading level [FULL] for Sections 2-3 (Theorems 2.1-2.3, Proposition 2.4, Remark 2.5, Theorems 2.6-2.8, Section 3.2). Setting: $X_n$ symmetric with limiting spectral measure $\mu_X$ supported on $[a,b]$ and extreme eigenvalues converging to $a,b$; $P_n = \sum_{i\le r}\theta_i u_iu_i^*$ of fixed rank; one of them orthogonally invariant. With the Cauchy transform $G_{\mu_X}(z) = \int (z-t)^{-1}d\mu_X(t)$, Theorem 2.1: the $i$-th largest eigenvalue of $X_n + P_n$ converges to $G_{\mu_X}^{-1}(1/\theta_i)$ if $\theta_i > 1/G_{\mu_X}(b^+)$ and to $b$ otherwise. Theorem 2.2: above threshold, with $\rho = G^{-1}_{\mu_X}(1/\theta_{i_0})$,

$$
|\langle \tilde u, \ker(\theta_{i_0}I - P_n)\rangle|^2 \xrightarrow{a.s.} \frac{-1}{\theta_{i_0}^2 G'_{\mu_X}(\rho)}, \qquad
\Big\langle \tilde u, \textstyle\bigoplus_{i\ne i_0}\ker(\theta_iI - P_n)\Big\rangle \xrightarrow{a.s.} 0 .
$$

Theorem 2.3 (rank one, $G'_{\mu_X}(b^+) = -\infty$) gives zero overlap below threshold; Remark 2.5 says extending this to general rank requires an eigenvalue-repulsion hypothesis. Theorems 2.6-2.8 are the multiplicative analogues with the T-transform $T_{\mu_X}(z) = \int t(z-t)^{-1}d\mu_X(t)$. Section 3.2 recovers the spiked Wishart case ($c = $ dimension/samples, spike $\ell = 1+\theta$): threshold $\theta_c = \sqrt{c}$, eigenvalue limit $\ell(1 + c/(\ell - 1))$, and squared eigenvector overlap $(1 - c/(\ell-1)^2)/(1 + c/(\ell-1))$, identical to Paul's Theorem 4. What it establishes for us: the limit of each spike's eigenvalue and overlap depends only on its own $\theta_i$ and on the *bulk* $\mu_X$; the presence of other (stronger) fixed-rank spikes does not move the weak spike's threshold or limiting overlap, and the sample eigenvector for one spike has vanishing projection on the other spikes' eigenspaces. What it does not: rates, finite-$N$ leakage between spikes (Paul's Theorem 5 is the finite-$n$ refinement for Wishart), dependent samples, or spikes whose strength grows with $p$.

**Benaych-Georges, F. and Nadakuditi, R. R. (2012). The singular values and vectors of low rank perturbations of large rectangular random matrices. Journal of Multivariate Analysis 111, 120-135. doi:10.1016/j.jmva.2012.04.019. arXiv:1103.2221.** Reading level [FULL] for Section 2 (Theorems 2.8-2.10) and Section 3.1. For an $n\times m$ noise matrix with limiting singular-value law $\mu_X$ and $n/m \to c$, Theorem 2.8 gives the singular-value transition through the D-transform $D_{\mu_X}$; Theorem 2.9 gives left and right singular-vector overlaps and (part c) vanishing overlaps with other spikes; Theorem 2.10 gives zero overlap below threshold for rank one. Section 3.1 (Gaussian entries of variance $1/m$, $c\in(0,1]$): the singular value of $X + \theta uv^*$ separates iff $\theta > c^{1/4}$, converging to $\sqrt{(1+\theta^2)(c+\theta^2)}/\theta$, and

$$
|\langle\tilde u, u\rangle|^2 \to 1 - \frac{c(1+\theta^2)}{\theta^2(\theta^2 + c)}, \qquad
|\langle\tilde v, v\rangle|^2 \to 1 - \frac{c + \theta^2}{\theta^2(\theta^2 + 1)} ,
$$

for $\theta \ge c^{1/4}$, and zero otherwise. The left and right overlaps differ, the proportional-regime counterpart of Cai-Zhang's asymmetric rates. Relevance: the singular vectors of an estimated cross-covariance with i.i.d. noise; but $\hat C(h)$'s noise part $\frac1N\sum_t \varepsilon_t\varepsilon_{t+h}^\top$ is a product of two noise matrices, not an additive Gaussian matrix, so this model is an analogy rather than a match (Li-Wang-Yao below is the correct base model).

**Ding, X. and Yang, F. (2021). Spiked separable covariance matrices and principal components. Annals of Statistics 49(2), 1113-1138. doi:10.1214/20-AOS1995. arXiv:1905.13060.** Reading level [FULL] for the abstract, Section 1 and Theorem 3.6; the eigenvector theorems (3.10, 3.14) only skimmed. Model: $Y = \tilde A^{1/2}X\tilde B^{1/2}$ with spatial covariance $\tilde A$ and *temporal* covariance $\tilde B$ (separable, i.e. every coordinate shares the same temporal correlation), both with bulk plus spikes. Theorem 3.6: spikes of $\tilde A$ above a threshold $\ell_a$ (defined through the Stieltjes transform $m_{2c}$ at the edge, which depends on the spectra of *both* $\tilde A$ and $\tilde B$) produce outliers, and spikes of $\tilde B$ also produce outliers. Relevance: this is the only spiked-PCA result I found with temporal dependence, and it shows that (i) temporal correlation of the noise changes the BBP threshold through the bulk and (ii) a strong *temporal* spike (for example, a slow drift shared across units, which in the separable model is a spike of $\tilde B$) creates outlier eigenvalues on its own. What it does not cover: non-separable dependence in which latents have autocorrelations different from the noise, which is the project's model.

**Hoyle, D. C. and Rattray, M. (2004). Principal-component-analysis eigenvalue spectra from data with symmetry-breaking structure. Physical Review E 69, 026124. doi:10.1103/PhysRevE.69.026124.** Reading level [ABSTRACT]: Crossref metadata only; cited by Paul (2007, Section 2.3) as the statistical-physics derivation of the eigenvector phase transition ("retarded learning"). Not read.

**Johnstone, I. M. and Lu, A. Y. (2009). On consistency and sparsity for principal components analysis in high dimensions. JASA 104(486), 682-693. doi:10.1198/jasa.2009.0121.** Reading level [ABSTRACT]: Crossref metadata only; cited by Paul (2007) for the inconsistency of sample principal components when $p/n \to c > 0$. Not read.

### B.3 High-dimensional CCA

**Bao, Z., Hu, J., Pan, G. and Zhou, W. (2019). Canonical correlation coefficients of high-dimensional Gaussian vectors: finite rank case. Annals of Statistics 47(1), 612-640. doi:10.1214/18-AOS1704. arXiv:1704.02408.** Reading level [FULL] for Section 1 (Assumptions 1.1-1.2, Theorems 1.3-1.12). Setting: $n$ i.i.d. Gaussian observations of $(x, y)$ in dimensions $p > q$, $p/n \to c_1$, $q/n \to c_2$, $c_1 + c_2 < 1$, cross-covariance of fixed rank $k$ with squared population canonical correlations $r_1 \ge \dots \ge r_k$. The null bulk is the Wachter (MANOVA/Jacobi) law with right edge $d_+ = \big(\sqrt{c_1(1-c_2)} + \sqrt{c_2(1-c_1)}\big)^2$ (Theorem 1.3). The detection threshold on the *squared* canonical correlation is

$$
r_c = \sqrt{\frac{c_1c_2}{(1-c_1)(1-c_2)}} ,
$$

and Theorem 1.8: for $r_i > r_c$ the $i$-th squared sample canonical correlation converges to $\gamma_i = r_i(1 - c_1 + c_1r_i^{-1})(1 - c_2 + c_2r_i^{-1}) > d_+$; otherwise it sticks to $d_+$. Theorems 1.10 and 1.12 give Gaussian fluctuations above and Tracy-Widom below. Eigenvalues only. For a lagged CCA with $p = q$ and $c = p/N$ the threshold becomes $r_c = c/(1-c)$, i.e. the canonical correlation itself must exceed $\sqrt{c/(1-c)}$; at $p/N = 0.1$ this is $1/3$. This is a large threshold, and it is the i.i.d. benchmark against which the project's weak latent should be compared; whether it transfers to lagged time-series CCA is open (Section D).

**Ma, Z. and Yang, F. (2023). Sample canonical correlation coefficients of high-dimensional random vectors with finite rank correlations. Bernoulli 29(3), 1905-1932. doi:10.3150/22-BEJ1525. arXiv:2102.03297.** Reading level [ABSTRACT] (arXiv abstract; journal metadata via Crossref). Extends the Bao et al. dichotomy from Gaussian to fourth-moment conditions, including near-degenerate and near-threshold spikes, for a latent-factor model $\tilde x = Az + C_1^{1/2}x$, $\tilde y = Bz + C_2^{1/2}y$ with i.i.d. entries. Coefficients only according to the abstract.

**Bykhovskaya, A. and Gorin, V. (2023, revised 2025). High-dimensional canonical correlation analysis. arXiv:2306.16393 (v3 read; no journal reference listed on arXiv).** Reading level [FULL] for Sections 2-3 (Definition 2.4, equations (1)-(9), Theorem 2.5, Remark 2.6, Assumptions III-IV, Theorems 3.3-3.4, extensions list) and the concluding section. With $S$ samples, dimensions $K \le M$, $\tau_K = S/K$, $\tau_M = S/M$, and a single population canonical pair with squared correlation $\rho^2$, Theorem 2.5 (i.i.d. columns) gives the threshold $\rho_c^2 = 1/\sqrt{(\tau_M - 1)(\tau_K - 1)}$ (the same as Bao et al.'s $r_c$), the outlier location $z_\rho$, and the new result: the squared sine of the angle between the *sample and population canonical variables* converges to

$$
\mathfrak{s}_x = \frac{(1-\rho^2)(\tau_K - 1)}{(\tau_M-1)(\tau_K-1)\rho^2 - 1}\cdot\frac{(\tau_M-1)\rho^2 + 1}{(\tau_K-1)\rho^2 + 1}
$$

(and symmetrically $\mathfrak{s}_y$), which tends to 1 at the threshold. The abstract states this as the impossibility of consistently estimating canonical vectors when all dimensions are proportional. Remark 2.6 *conjectures* (not proved) that below threshold the angle tends to 90 degrees. Section 3 extends the result in ways relevant to us: Theorem 3.3 allows the *signal* to be arbitrarily correlated across samples (time) if the noise is i.i.d. Gaussian; Theorem 3.4 allows the *noise* to be arbitrary (even dependent across samples, or deterministic) if the signal rows are i.i.d. and independent of the noise, with formulas that depend on the noise's own sample canonical correlations through $G(z) = S^{-1}\sum_k (z - c_k^2)^{-1}$. The authors state explicitly that they cannot handle all generalisations simultaneously and list "full correlation across $S$ ... for a typical time series setting" as the first open direction. Theorem 3.8 handles several signals, with each signal's formulas the same as in the single-signal case (so, as in Benaych-Georges and Nadakuditi, other signals do not alter a signal's first-order limits). This is the closest existing result to whitened lagged CCA, and its own conclusion names the gap the project sits in.

**Bykhovskaya, A. and Gorin, V. (2022). Cointegration in large VARs. Annals of Statistics 50(3), 1593-1617. doi:10.1214/21-AOS2164. arXiv:2006.14179.** Reading level [ABSTRACT] (search-result summary of the abstract and Crossref metadata). Johansen-type cointegration tests, which are canonical correlations between levels and differences of a time series, in the regime where dimension and time length are proportional; under the null the eigenvalues follow MANOVA/Jacobi-type laws. Relevant as evidence that time-series CCA in high dimensions has been handled under specific null models, but it does not treat spiked alternatives with heterogeneous autocorrelation.

### B.4 Spiked autocovariance and lagged (multi-lag) factor estimation

**Li, Z., Wang, Q. and Yao, J. (2017). Identifying the number of factors from singular values of a large sample auto-covariance matrix. Annals of Statistics 45(1), 257-288. doi:10.1214/16-AOS1452. arXiv:1410.3687.** Reading level [FULL] for Sections 1-3 (Assumptions 1-3, Propositions 2.1-2.2, Theorem 2.1, Corollary 2.2, Theorem 3.1). Model: $y_t = Ax_t + \varepsilon_t$ with $A^\top A = I_k$, factors $x_{it}$ independent stationary linear processes with variance $\gamma_0(i)$ and lag-1 autocovariance $\gamma_1(i)$; noise with independent entries across coordinates *and time* (white), variance $\sigma^2$, Gaussian for Theorem 2.1; $p/T \to y > 0$. The object is $\hat M = \hat\Sigma_y\hat\Sigma_y^\top$ with $\hat\Sigma_y = T^{-1}\sum_t y_ty_{t-1}^\top$, i.e. exactly the unwhitened lag-1 RRR objective. The noise part $\hat M_\varepsilon$ has a limiting spectral law with right edge $b = \big(-1 + 20y + 8y^2 + (1+8y)^{3/2}\big)/8$ (Proposition 2.1, eq. 2.4), and its largest eigenvalue converges to $b$ (Proposition 2.2). Theorem 2.1: the $i$-th factor eigenvalue $l_i/\sigma^4$ converges to $b$ when $T_1(i) \ge T(b^+)$, where

$$
T_1(i) = \frac{2y\sigma^2\gamma_0(i) + \gamma_1(i)^2 - \sqrt{(2y\sigma^2\gamma_0(i) + \gamma_1(i)^2)^2 - 4y^2\sigma^4(\gamma_0(i)^2 - \gamma_1(i)^2)}}{2\gamma_0(i)^2 - 2\gamma_1(i)^2},
$$

and otherwise to an outlier $\lambda_i > b$ characterised by $\big(y\sigma^2 - \gamma_0(i)T(\lambda_i)\big)^2 = \gamma_1(i)^2T(\lambda_i)\big(1 + T(\lambda_i)\big)$. Corollary 2.2 rewrites significance as a region in the plane of the two signal-to-noise ratios $\gamma_0(i)/\sigma^2$ (variance) and $\gamma_1(i)/\sigma^2$ (lag-1 autocovariance): a factor is significant if $|\gamma_1(i)|/\sigma^2 > \tau_0$, *or* if $|\gamma_1(i)|/\sigma^2 \le \tau_0$ and

$$
\frac{\gamma_0(i)}{\sigma^2} > \frac{y - \sqrt{T^2(b^+) + T(b^+)}\,|\gamma_1(i)|/\sigma^2}{T(b^+)} ,
$$

with $\tau_0 = y/\big(T(b^+) + \sqrt{T^2(b^+) + T(b^+)}\big)$ (eq. 2.22). The authors' comments: a sufficient level for significance is $\gamma_0(i)/\sigma^2 > \tau_1 = y/T(b^+)$; as $y \to 0$ both $\tau_0, \tau_1 \to 0$, recovering the classical situation where every factor is detectable. Two points matter for us. First, the threshold depends on *both* the factor's variance and its lag autocovariance, and on $p/T$. Second, setting $\gamma_1(i) = 0$ in the corollary shows that a factor with *no* lag-1 autocorrelation still produces an outlier singular value of the lag-1 sample autocovariance once its variance is large enough. In finite high-dimensional samples the lagged objective therefore does not rank purely by predictability (Section C.2 gives the mechanism). Eigenvectors are not analysed. Caveat: I could not pin down from the text which spectral measure (that of $\hat M_\varepsilon$ or of its $T\times T$ companion) the T-transform in (2.5)-(2.7) refers to, and my numerical evaluation under one reading did not reproduce the stated limit $\tau_1 \to 0$, so I report the structure of the region and not numerical threshold values.

**Lam, C., Yao, Q. and Bathia, N. (2011). Estimation of latent factors for high-dimensional time series. Biometrika 98(4), 901-918. doi:10.1093/biomet/asr048. arXiv:1004.2138.** Reading level [FULL] for Sections 2-4 (model 2.2, estimator 2.5, Theorems 1-4). Model: $y_t = Ax_t + \varepsilon_t$ with $A^\top A = I_r$, white noise $\varepsilon_t$ (uncorrelated across time, arbitrary cross-sectional covariance), factor strength $\|\Sigma_x(k)\| \asymp p^{1-\delta}$ for $0 \le \delta \le 1$. The estimator is the top-$r$ eigenspace of the *multi-lag* matrix

$$
\tilde L = \sum_{k=1}^{k_0}\tilde\Sigma_y(k)\tilde\Sigma_y(k)^\top ,
$$

which is the unwhitened, summed-over-horizons version of the project's objective. It deliberately excludes lag 0 so that the white-noise covariance does not enter the population matrix. Theorem 1: $\|\hat A - A\| = O_P(n^{-l_x} + p^{\delta/2}n^{-l_{x\epsilon}} + p^{\delta}n^{-l_\epsilon})$, where the $l$'s are elementwise convergence exponents of the sample auto- and cross-covariances (at most $1/2$); strong factors ($\delta = 0$) give a dimension-free rate. Section 4 (Theorem 4) treats two groups of factors with strengths $\delta_1 < \delta_2$ (group 2 weaker). Estimating both together gives an error for the weak group of order $p^{2\delta_2 - 2\delta_1}\omega_1$ (in the case $\|\Sigma_{21}(k)\|_{\min} = O(p^{1-\delta_2})$), whereas the two-step procedure, which estimates the strong factors, projects them out ($y_t^* = (I - \hat A_1\hat A_1^\top)y_t$) and re-estimates, gives $p^{\delta_2 - \delta_1}\omega_1$. So in finite samples, with factor strengths growing in $p$, strong factors *do* slow the estimation of weak ones, and deflation (regressing out the strong factors) helps. This is a published precedent for the project's observation that regressing out a nuisance measurement helps more than whitening (candidate claim 7), here with the estimated nuisance rather than a noisy external proxy.

**Lam, C. and Yao, Q. (2012). Factor modeling for high-dimensional time series: inference for the number of factors. Annals of Statistics 40(2), 694-726. doi:10.1214/12-AOS970.** Reading level [ABSTRACT]: Crossref metadata and the Li-Wang-Yao description (the ratio estimator based on eigenvalues of the multi-lag matrix, which Li-Wang-Yao show fails for weak factors in the proportional regime). Not read.

**Tieplova, D. and Loubaton, P. (2021). On the largest singular values of certain large random matrices with application to the estimation of the minimal dimension of the state-space representations of high-dimensional time series. arXiv:2110.11627 (no journal reference listed).** Reading level [ABSTRACT] plus Section I (introduction and model) read; the main theorems were not read. Model: $y_n = u_n + v_n$ in dimension $M$, with $u_n$ the output of a state-space system of minimal dimension $P$ (low-rank rational spectral density) and $v_n$ white complex Gaussian noise with covariance $R$, $aI \le R \le bI$; regime $ML/N \to c_* \in (0,1)$ where $L$ is the past/future window length. Objects: singular values of the sample past-future autocovariance $\hat R^L_{f|p,y} = Y_fY_p^*/N$ (unwhitened, RRR-like), and the canonical correlations between past and future (whitened by the sample covariances of both windows, CCA-like). Abstract results: both have bulk thresholds set by the noise plus finitely many signal outliers; the number of autocovariance singular values above threshold is "almost independent from $P$ in general" and cannot estimate $P$; the number of canonical correlations above threshold is at most $P$ and equals $P$ under explicit conditions. This is the closest existing analysis to the project's lagged CCA, and its abstract-level message, that whitening makes the outlier count track the predictive (state) dimension while the raw autocovariance does not, matches the finite-sample bias mechanism derived in Section C.2. Ridge whitening is not covered, and I did not verify whether eigenvector (subspace) overlaps are derived.

### B.5 Temporally dependent data: concentration and effective sample size

**Basu, S. and Michailidis, G. (2015). Regularized estimation in sparse high-dimensional time series models. Annals of Statistics 43(4), 1535-1567. doi:10.1214/15-AOS1315. arXiv:1311.4175.** Reading level [FULL] for Section 2 (Assumption 2.1, definitions of $\mathcal M(f_X)$ and $\mathfrak m(f_X)$, Propositions 2.2-2.4). Dependence is measured through the spectral density $f_X(\theta) = (2\pi)^{-1}\sum_\ell \Gamma_X(\ell)e^{-i\ell\theta}$ via $\mathcal M(f_X) = \operatorname{ess\,sup}_\theta \Lambda_{\max}(f_X(\theta))$ and its sparse-restricted version $\mathcal M(f_X, k)$. Proposition 2.3: the covariance of the stacked data vector has eigenvalues in $[2\pi\mathfrak m(f_X),\ 2\pi\mathcal M(f_X)]$. Proposition 2.4(a) (stationary Gaussian): for unit $k$-sparse $v$,

$$
\mathbb P\left[\,|v^\top(S - \Gamma_X(0))v| > 2\pi\mathcal M(f_X,k)\,\eta\,\right] \le 2\exp\left[-cn\min\{\eta^2,\eta\}\right],
$$

with analogous bounds for bilinear forms and for cross-products $\mathcal X^\top\mathcal Y/n$ of two processes (part b, which requires the two processes to be uncorrelated at equal times). In i.i.d. sub-Gaussian theory the scale would be $\Lambda_{\max}(\Gamma_X(0))$; here it is the peak of the spectral density, which for slow processes is much larger. *(Derivation, not from the paper.)* For a scalar AR(1) latent with variance $\sigma^2$ and coefficient $\rho > 0$, $2\pi\sup_\theta f(\theta) = \sigma^2(1+\rho)/(1-\rho)$, so the deviation scale is inflated by $(1+\rho)/(1-\rho)$ relative to the variance: a slow nuisance with $\rho$ near 1 dominates $\mathcal M(f_X)$. Two further consequences, also my derivations: (i) a standard net argument over the unit sphere turns part (a) into an operator-norm bound $\|S - \Gamma_X(0)\| \lesssim 2\pi\mathcal M(f_X)\big(\sqrt{p/n} + p/n\big)$ with high probability; (ii) the lag-$h$ sample cross-covariance is an off-diagonal block of the lag-0 sample covariance of the stacked process $(x_t, x_{t+h})$, whose spectral-density peak is at most $2\mathcal M(f_X)$, so the same order of bound holds for $\|\hat C(h) - C(h)\|$. These are the inputs needed for the perturbation bound of Section B.1, and they show that operator-norm bounds are controlled by the slowest high-variance component. They are not direction-specific and so overstate the error in the weak latent's own direction.

**Bartlett, M. S. (1935). Some aspects of the time-correlation problem in regard to tests of significance. Journal of the Royal Statistical Society 98(3), 536 (first page; end page not verified). doi:10.2307/2342284.** Reading level [ABSTRACT]: Crossref metadata; content as reported by Afyouni, Smith and Nichols (2019), read [FULL] for the relevant section. This is the source of the AR(1) formula in the brief. For two *uncorrelated* AR(1) series with lag-1 autocorrelations $\rho_X$ and $\rho_Y$, the effective number of degrees of freedom of their sample Pearson correlation is

$$
\hat N = N\,\frac{1 - \rho_X\rho_Y}{1 + \rho_X\rho_Y},
$$

which for $\rho_X = \rho_Y = \rho$ gives $N(1-\rho^2)/(1+\rho^2)$ (the substitution is mine). So the exact form $N(1-\rho^2)/(1+\rho^2)$ refers to the **variance of the sample correlation (or cross-covariance) between two independent AR(1) series with equal autocorrelation, under the null of zero correlation**. It is not the effective sample size for a sample mean. *(Derivation, not from these sources.)* The same factor $\sum_u \rho^{2|u|} = (1+\rho^2)/(1-\rho^2)$ also governs the large-$N$ variance of the sample variance or lag-$h$ sample autocovariance of a single Gaussian AR(1) series. The sample mean is governed by $\sum_u \rho^{|u|} = (1+\rho)/(1-\rho)$, which is also the spectral-density factor in Basu and Michailidis.

**Bartlett, M. S. (1946). On the theoretical specification and sampling properties of autocorrelated time-series. Supplement to the Journal of the Royal Statistical Society 8(1), 27-41 (Crossref lists it under JRSS Series B). doi:10.2307/2983611.** Reading level [ABSTRACT]: Crossref metadata; content only as reported by Afyouni et al.: Quenouille (1947) built on it to obtain the general form $\hat N = N\big(\sum_k \rho_{XX}(k)\rho_{YY}(k)\big)^{-1}$ for two uncorrelated series. The title indicates it treats sampling properties of autocorrelations (the source usually cited for "Bartlett's formula" for the variance of sample autocorrelations), but I did not see the text.

**Bayley, G. V. and Hammersley, J. M. (1946). The "effective" number of independent observations in an autocorrelated time series. Supplement to the JRSS 8(2), 184-197. doi:10.2307/2983560.** Reading level [ABSTRACT]: Crossref metadata; as used in Afyouni et al., the finite-$N$ version $\hat N = N\big(1 + 2\sum_{k=1}^{N-1}\frac{N-k}{N}\rho_{XX}(k)\rho_{YY}(k)\big)^{-1}$. Not read.

**Afyouni, S., Smith, S. M. and Nichols, T. E. (2019). Effective degrees of freedom of the Pearson's correlation coefficient under autocorrelation. NeuroImage 199, 609-625. doi:10.1016/j.neuroimage.2019.05.011. PMC6693558.** Reading level [FULL] for the background section reviewing Bartlett (1935), Quenouille (1947), Bayley and Hammersley (1946) and Clifford et al. (1989). Its own contribution ("xDF") also accounts for instantaneous and lagged cross-correlation, which the classical formulas assume away. Useful as a neuroscience-facing, open-access citation for the effective-sample-size formulas.

**Simchowitz, M., Mania, H., Tu, S., Jordan, M. I. and Recht, B. (2018). Learning without mixing: towards a sharp analysis of linear system identification. Proceedings of the 31st Conference on Learning Theory, PMLR 75, 439-473. arXiv:1802.08334.** Reading level [FULL] for Section 2 (Theorem 2.1, Corollary 2.2, the three examples, Remarks 1-3). For OLS estimation of $A_*$ in $X_{t+1} = A_*X_t + \eta_t$, Theorem 2.1 bounds the operator-norm error by $C\big(T\lambda_{\min}(\Gamma_k)\big)^{-1/2}\sqrt{d\log(d/\delta) + \log\det(\Gamma_T\Gamma_k^{-1})}$, where $\Gamma_k$ is the controllability Gramian. For the scalar case the error is $\Theta\big(\sqrt{\log(1/\delta)(1-|a_*|)/T}\big)$ for stable $a_*$: *slower* processes are estimated *more* accurately. The mechanism is that the regression coefficient is a ratio in which the larger excitation of a slow process (larger covariate variance) cancels the slower mixing, and the authors stress that mixing-time arguments wrongly predict the opposite. Bearing on the brief's question: slowness helps estimation of a *normalised dynamical parameter* (a regression coefficient or autocorrelation), while it hurts estimation of *unnormalised second moments* (variances and covariances, whose relative error is inflated by Bartlett-type factors). The lagged RRR objective involves both. The slow latent's eigenvalue is large (the signal advantage), but its sampling fluctuation and its cross-terms with other slow latents are inflated (the Bartlett disadvantage). Whitening converts part of the objective into normalised quantities. Which effect dominates for the weak latent's eigenvector has not, as far as I found, been analysed.

### B.6 Non-monotone learning curves

**Viering, T. and Loog, M. (2023). The shape of learning curves: a review. IEEE Transactions on Pattern Analysis and Machine Intelligence 45(6), 7799-7819. doi:10.1109/TPAMI.2022.3220744 (published online 2022). arXiv:2103.10948.** Reading level [FULL] for Section 6 (ill-behaved learning curves: 6.3 dipping and objective mismatch, 6.4, 6.5-6.6 misspecified Gaussian processes and Bayesian regression). Section 6.3 defines **dipping**: the learning curve improves with more samples at first, then deteriorates and never recovers, even with infinite data, so the best performance is reached at a finite training-set size. The authors state that what is essential for dipping is that the problem is misspecified *and* the learner optimises something other than the evaluation metric. Consistent learners whose surrogate is calibrated to the metric cannot dip. Examples include linear classifiers trained with convex surrogates (with Ben-David et al. 2012 giving a case where all such classifiers converge to the worst error rate) and negative transfer. This is exactly the structure of "fit a predictive objective, evaluate decodability of a relevant latent".

**Loog, M. and Duin, R. P. W. (2012). The dipping phenomenon. In Structural, Syntactic, and Statistical Pattern Recognition (S+SSPR 2012), Lecture Notes in Computer Science, pp. 310-317. doi:10.1007/978-3-642-34166-3_34.** Reading level [ABSTRACT]: Crossref metadata and the description in Viering and Loog (2023). Origin of the term.

---

## C. Answers to the key questions

### C.1 A weak latent that is *not* among the top-k population eigenvalues

In the fixed-rank spiked models the answer is clear: the finite-sample top-$k$ estimate contains asymptotically nothing about it. Benaych-Georges and Nadakuditi (2011, Theorem 2.2, second display) and (2012, Theorem 2.9c) show that the sample eigenvector (singular vector) associated with one spike has vanishing projection onto the eigenspaces of all other spikes. Paul (2007, Theorem 5) gives the rate for i.i.d. Gaussian PCA: the projection of the $\nu$-th sample eigenvector onto another spike direction $e_j$ is $O_P(n^{-1/2})$, so the squared overlap is of order

$$
\frac{1}{n}\cdot\frac{\ell_j\ell_\nu}{(\ell_j - \ell_\nu)^2}\cdot\frac{\|p_{A,\nu}\|^2}{1 - \gamma/(\ell_\nu - 1)^2},
$$

summed over the $k$ retained eigenvectors. Compare this with random chance. A uniformly random $k$-dimensional subspace of $\mathbb R^p$ has expected squared overlap $k/p$ with any fixed direction. In the proportional regime $p = \gamma n$, both are of order $1/n$, so "of order chance" is correct up to a constant that depends on the spike strengths and gaps. When $p$ is fixed and $n\to\infty$, the overlap goes to zero while chance stays at $k/p$. The estimate then contains *less* than a random subspace would, because it converges to a population subspace orthogonal to the latent. One immediate consequence, which is straightforward rather than deep, is that downstream overlap with an excluded latent can *decrease* with $N$, from roughly chance level at small $N$ (when the sample top-$k$ space is noise-dominated) to zero.

Two qualifications apply to the project. (i) These results are for i.i.d. samples; for time series the $1/n$ should become a Bartlett-type $1/N_{\text{eff}}$. *(Derivation, not from the literature.)* For PCA of independent AR(1) latents $\nu$ and $j$ the relevant factor would be $(1 + \rho_\nu\rho_j)/(1 - \rho_\nu\rho_j)$, which stays bounded when only one of the two is slow and grows when both are slow. (ii) The statement is about the eigenvector of the *estimated objective*. If finite-sample bias moves the excluded latent *into* the sample top $k$ (Section C.2), it is no longer excluded at small $N$. That is a separate, non-vanishing-at-small-$N$ mechanism.

### C.2 Finite-sample bias of the lagged objective (derivation, not from the literature)

For zero-mean stationary Gaussian $x_t$ and $\hat C(h) = N^{-1}\sum_t x_tx_{t+h}^\top$, Isserlis' theorem gives, up to $O(N^{-2})$ edge terms and ignoring mean-centering,

$$
\mathbb E\big[\hat C(h)\hat C(h)^\top\big] \approx C(h)C(h)^\top + \frac{1}{N}\sum_{u}\Big[\operatorname{tr}\big(C(u)\big)\,C(u) + C(u+h)\,C(u-h)\Big],
$$

where $C(u) = \mathbb E[x_tx_{t+u}^\top]$ (symmetric in the isotropic latent model). For the project's simulation model (independent AR(1) latents with variances $\sigma_j^2$, coefficients $\rho_j$, orthonormal loadings $l_j$, white isotropic noise $\sigma_\varepsilon^2$) the quadratic form in latent $i$'s direction is

$$
l_i^\top\,\mathbb E[\hat C(h)\hat C(h)^\top]\,l_i \approx (\sigma_i^2\rho_i^h)^2 + \frac{1}{N}\Big[p\,\sigma_\varepsilon^2(\sigma_i^2 + \sigma_\varepsilon^2) + \sigma_\varepsilon^2\textstyle\sum_j\sigma_j^2 + \sigma_i^2\sum_j\sigma_j^2\frac{1+\rho_i\rho_j}{1-\rho_i\rho_j} + \sigma_i^4\rho_i^{2h}\Big(2h+1+\frac{2\rho_i^2}{1-\rho_i^2}\Big) + 2\sigma_\varepsilon^2\sigma_i^2\rho_i^{2h}\Big].
$$

The first bracketed term, $p\sigma_\varepsilon^2(\sigma_i^2 + \sigma_\varepsilon^2)/N$, is the PCA eigenvalue of latent $i$ times $p\sigma_\varepsilon^2/N$. To leading order in $p/N$, the finite-sample unwhitened lagged objective is therefore "population RRR objective plus $(p\sigma_\varepsilon^2/N)$ times the PCA objective". The remaining terms are Bartlett sums that favour slow latents, especially when other latents (such as the slow nuisance) are slow too. I checked the formula by simulation ($p = 100$, $N = 800$, $h = 1$, 200 repetitions) with three latents: a slow nuisance with variance 4 and $\rho = 0.98$; a weak predictive latent with variance 0.5 and $\rho = 0.5$; and a *white* high-variance latent with variance 3 and $\rho = 0$. The simulated and predicted values were 18.6 vs 18.0, 0.266 vs 0.270, and 0.536 vs 0.538. The white latent has population value 0 (it predicts nothing), yet its expected finite-sample value (0.54) exceeds both the weak predictive latent's population value (0.0625) and its finite-sample value (0.27). This matches the Li-Wang-Yao result that a factor with zero lag autocovariance produces an outlier when its variance is large, and the Tieplova-Loubaton statement that raw autocovariance outlier counts do not track the predictive dimension.

Input-side whitening changes this. Under the population whitening $C_\lambda^{-1/2}$, latent $i$'s bias term becomes roughly $p\sigma_\varepsilon^2(\sigma_i^2 + \sigma_\varepsilon^2)/\big(N(\sigma_i^2 + \sigma_\varepsilon^2 + \lambda)\big)$. That is nearly the same for all directions when $\lambda$ is small, so the bias stops favouring variance, and it is proportional to the PCA eigenvalue when $\lambda$ is large. The ridge parameter therefore interpolates between a finite-sample bias that is neutral with respect to variance ($\lambda \to 0$, at the price of a noisier whitening estimate, Section B.1) and one that is variance-ranked ($\lambda \to \infty$, plain RRR). With *estimated* whitening the correction is not exact, and I have not derived it.

Implication for "more data" (claim 4): in this mechanism the variance-ranked bias decays like $p/N$. A relevant latent with large variance but low predictability can be inside the sample top-$k$ at small $N$ and leave it as $N$ grows, so downstream recovery *decreases* with $N$ and never recovers. That is dipping in the sense of Viering and Loog (2023). For the project's actual prior (low variance, slower than most but not the slowest), this mechanism does not help at any $N$.

### C.3 A weak latent that *is* among the top k: thresholds, and whether strong spikes change them

For i.i.d. PCA the eigenvector is partially recovered iff the spike exceeds the BBP threshold. In noise units, with $\ell = 1 + \sigma_i^2/\sigma_\varepsilon^2$, this is

$$
\frac{\sigma_i^2}{\sigma_\varepsilon^2} > \sqrt{p/N},
$$

with limiting squared overlap $(1 - c/(\ell - 1)^2)/(1 + c/(\ell - 1))$, $c = p/N$ (Paul 2007, Theorem 4; Benaych-Georges and Nadakuditi 2011, Section 3.2). For i.i.d. CCA the threshold on the squared canonical correlation is $r_c = \sqrt{c_1c_2/((1-c_1)(1-c_2))}$ (Bao et al. 2019, Theorem 1.8), and the canonical-variable angle formula is Bykhovskaya and Gorin's Theorem 2.5. For the unwhitened lag-1 autocovariance with white noise, the threshold is the Li-Wang-Yao region, which involves the factor's variance and its lag-1 autocovariance (Corollary 2.2). "Consistent" recovery (overlap tending to 1) needs more than crossing the threshold: the overlap is strictly between 0 and 1 for any fixed supercritical spike and tends to 1 only as spike strength divided by the threshold tends to infinity, or as $p/N \to 0$ (Cai-Zhang Theorems 3-4 give the non-asymptotic version, $\sigma_r^2 \gg (p_1p_2)^{1/2} + p_1$).

Do strong spikes elsewhere change the weak spike's threshold? In proportional asymptotics with *fixed-rank, fixed-strength* spikes, no. Benaych-Georges and Nadakuditi (2011, Theorems 2.1-2.2) show the limits depend only on the spike's own strength and on the noise bulk, and Bykhovskaya and Gorin (Theorem 3.8) state that each signal's formulas are the same as in the single-signal case. Three routes do change things. (i) *Rates when strong factors grow with dimension*: Lam, Yao and Bathia (2011, Theorem 4) show the one-step multi-lag estimator's error for weak factors is inflated by $p^{\delta_2 - \delta_1}$ relative to deflating the strong factors first. (ii) *Changes to the bulk*: a nuisance that is not low rank (for example a slow drift with diffuse loadings, or temporal correlation shared by all units) changes the limiting noise spectrum, and the threshold moves with it (Ding and Yang 2021, Theorem 3.6, where the threshold depends on the temporal spectrum, and temporal spikes produce their own outliers). (iii) *Finite-$N$ leakage* between spikes, of order $\ell_j\ell_\nu/(\ell_j - \ell_\nu)^2/n$ (Paul 2007, Theorem 5), is negligible asymptotically but can matter when spike eigenvalues are close, and under temporal dependence it is inflated by Bartlett factors when both latents are slow.

### C.4 Coverage of the project's setting: what exactly is missing

No result I found covers the project's estimator. The nearest results, and the assumption each one breaks, are as follows. Li, Wang and Yao (2017) treat the lag-1 autocovariance with temporally dependent factors, but the noise is white, the result covers eigenvalues only, there is no whitening, and only one lag is considered. Lam, Yao and Bathia (2011) treat multi-lag sums with white noise, but give rates rather than sharp thresholds and use no whitening. Tieplova and Loubaton (2021) treat past-future windows with both raw and fully whitened (CCA) versions under white Gaussian noise and a rational-spectrum signal, but without ridge, and with eigenvector results unverified. Bykhovskaya and Gorin (2023/2025) obtain eigenvector angles for CCA when either the signal or the noise is temporally correlated, but not both, and for two distinct variable sets rather than lagged copies of one series. Bao et al. (2019) and Ma and Yang (2023) cover i.i.d. CCA eigenvalues only. Ding and Yang (2021) allow only separable temporal correlation in PCA. Cai and Zhang (2018) and Basu and Michailidis (2015) give non-asymptotic rates (i.i.d. CCA with estimated whitening; time-series concentration), not thresholds. The precise gap is a sharp, BBP-type description of the eigenvalues *and eigenvectors* of $\hat C_\lambda^{-1/2}\hat C(h)\hat C(h)^\top\hat C_\lambda^{-1/2}$, and of its multi-horizon sum, when latents have heterogeneous autocorrelations, the noise is white (or more generally temporally correlated), and whitening is ridge-regularised and estimated from the same data. Within that gap, the most project-relevant unknowns are the dependence of the threshold on $\lambda$ and the size of the variance-ranked finite-sample bias after estimated whitening.

---

## D. Bearing on the candidate claims

**Claim 1 (predictive objectives favour predictable, not task-relevant, structure).** This area does not address relevance, but it adds a finite-sample twist. In high dimensions the *estimated* lagged objective does not even rank purely by predictability: it adds a variance-ranked term of order $p/N$ (Li-Wang-Yao Corollary 2.2; Tieplova-Loubaton abstract; my Section C.2). The population claim is outside this area. The finite-sample refinement is partly established (eigenvalue level) and partly new (explicit bias formula, eigenvector level).

**Claim 2 (strong slow nuisances dominate weak relevant variables).** At the population level this is ordering of eigenvalues, outside this area. At the finite-sample level the literature establishes two relevant pieces. With fixed-strength spikes the nuisance does not change the weak latent's threshold (Benaych-Georges and Nadakuditi 2011), but with strengths growing in $p$ it slows the weak latent's estimation rate unless deflated (Lam, Yao and Bathia 2011, Theorem 4). Slow nuisances also inflate operator-norm deviation bounds through the spectral-density peak (Basu and Michailidis 2015) and inflate cross-term variances through Bartlett factors when the relevant latent is also slow.

**Claim 4 (more data cannot fix a population-objective limitation).** In the form "a consistent estimator converges to the population optimum, which excludes the latent", this is immediate from consistency and is formalised for spiked models by Paul (2007, Theorems 4-5) and Benaych-Georges and Nadakuditi (2011, Theorem 2.2): the overlap with an excluded spike tends to zero. Straightforward and established. The stronger version, that recovery can *decrease* with $N$, is documented generically as "dipping" (Loog and Duin 2012; Viering and Loog 2023, Section 6.3) and requires misspecification plus objective mismatch, both present here. I did not find it documented for spectral or subspace estimators of predictive objectives. The two concrete mechanisms identified here, chance-level overlap decaying to zero and the decay of the $p/N$ variance-ranked bias, are straightforward to show but appear not to be written down for this setting.

**Claim 5 (better prediction can coincide with worse representation).** The dipping literature establishes the general phenomenon: optimising a surrogate objective better (more data) worsens the evaluation metric. The spectral version is straightforward given C.2.

**Claim 6 (multi-horizon prediction can fail).** Lam, Yao and Bathia's multi-lag matrix $\sum_k\Sigma_y(k)\Sigma_y(k)^\top$ is the standard multi-horizon objective in the factor-model literature. Its population eigenvectors are ranked by summed squared autocovariances, which a slow nuisance dominates, and their two-step (deflation) procedure exists because one-step estimation struggles with weak factors. This makes the claim unsurprising to that literature, though they frame it as estimation rate, not selection.

**Claim 7 (noisy nuisance proxies can improve recovery).** Lam, Yao and Bathia (2011, Section 4, Theorem 4) prove that removing estimated strong factors and re-estimating improves the weak-factor rate, the closest precedent here. They use estimated factors, not an external noisy proxy, and the gain is in rate, not in which latent is selected.

**Claim 9 (identifiability and recoverability are distinct).** The BBP literature gives a sharp version of the *finite-sample* half of recoverability. A latent can be identifiable and selected by the population objective yet unrecoverable from $N$ samples if it lies below the phase-transition threshold: overlap tends to zero, not merely slowly (Paul 2007, Theorem 4b; Bao et al. 2019; Bykhovskaya and Gorin, Theorem 2.5 and Remark 2.6). Bykhovskaya and Gorin's abstract frames this as impossibility of identifying canonical variables when all dimensions are large. This supports splitting recoverability into population selection and finite-sample estimation, with finite-sample estimation having a hard threshold. Established for i.i.d. models.

**Claim 10 (weak computational signals can be overlooked).** The finite-sample threshold makes this sharper than a population-ranking statement. With a CCA-type objective and $p/N = 0.1$, an i.i.d. canonical correlation below $1/3$ is undetectable (Bao et al. 2019); a latent explaining about 0.2% of variance would be far below any of the thresholds above, even if it were in the top $k$ of the population objective. Whether time-series thresholds are higher or lower is open.

Claims 3 and 8 are not addressed by this area.

---

## E. Open problems and gaps (research-question form)

**Problem 1: BBP threshold and eigenvector overlap for ridge-whitened lagged RRR/CCA.** For $x_t = Ls_t + \varepsilon_t$ with independent AR(1) latents (coefficients $\rho_i$), white isotropic noise, $p/N \to c$, and fixed $h$ and $\lambda$, derive the almost-sure limits of the top eigenvalues and of the eigenvector overlaps of $\hat C_\lambda^{-1/2}\hat C(h)\hat C(h)^\top\hat C_\lambda^{-1/2}$. The ingredients exist: Li-Wang-Yao for the lag-1 noise bulk, Tieplova-Loubaton for past-future CCA, and Bykhovskaya-Gorin's Theorem 3.4 approach for correlated noise. The specific questions are how the threshold depends on $(\sigma_i^2, \rho_i^h, \lambda, c)$, and whether it reduces to the Li-Wang-Yao region as $\lambda \to \infty$ and to a Bao-type threshold as $\lambda \to 0$.

**Problem 2: Variance-ranked finite-sample bias at the eigenvector level.** The expected-value calculation in C.2 shows a $p/N$ PCA-like term. Does it produce sample eigenvectors aligned with high-variance, unpredictable latents (as the Li-Wang-Yao outliers suggest)? With estimated ridge whitening, for which $\lambda$ is the bias neutral? This would give a quantitative condition for non-monotone recovery in $N$ (dipping) for a relevant high-variance, low-predictability latent.

**Problem 3: Effect of a slow nuisance on the weak latent's estimation in the time-series case.** Paul's Theorem 5 leakage term $\ell_j\ell_\nu/(\ell_j - \ell_\nu)^2/n$ has, presumably, a Bartlett-weighted analogue with $(1+\rho_j\rho_\nu)/(1-\rho_j\rho_\nu)$. Derive it, and determine when a slow nuisance with $\rho_n \to 1$ (and finite $N$, so its own autocovariance estimate is poor) measurably degrades a slow weak latent's direction.

**Problem 4: Joint signal and noise temporal correlation in CCA eigenvectors.** Bykhovskaya and Gorin name this as their first open direction. The lagged-copy structure, in which the two CCA blocks are shifts of one series so that noise in one block is signal-correlated with the other, is an additional complication not covered by any result found.

**Problem 5: Mean-centering and drift.** All results assume known zero mean or i.i.d. centring. With a slow session-time drift ($\rho$ near 1 on the session scale), sample centring removes part of the drift and changes both the population target and the bias terms. No result found addresses spiked lagged objectives with near-unit-root components except the null-case cointegration analysis (Bykhovskaya and Gorin 2022).

---

## F. Terminology map

The project's weak relevant latent corresponds to a "weak factor" (Lam, Yao and Bathia; strength index $\delta$ near 1), a "subcritical spike" or "spike below the BBP threshold" (RMT), or a factor that is "not significant" (Li, Wang and Yao). The project's slow nuisance corresponds to a "strong factor" or "supercritical spike", and, when it is a common temporal mode, a "temporal spike" of the temporal covariance $\tilde B$ in the separable model (Ding and Yang). The project's lagged RRR objective $C(h)C(h)^\top$ is the "auto-covariance matrix" $\hat\Sigma_y\hat\Sigma_y^\top$ (Li, Wang and Yao), the multi-lag sum is the matrix $L$ or $\tilde L$ (Lam, Yao and Bathia), and the whitened version is "canonical correlations between past and future" (Tieplova and Loubaton), related to "canonical correlation analysis of the past and future" in subspace system identification. The noise eigenvalue range is the "bulk" (Marchenko-Pastur, Wachter, or the Li-Wang-Yao law), with its right endpoint the "edge". "Recovered" corresponds to an "outlier" eigenvalue with nonzero limiting overlap, and "not recovered" to a "sticking" eigenvalue with "delocalised" eigenvector. Partial recovery is measured by the "eigenvector overlap", "cosine" or "sin-theta distance". The physics literature calls the eigenvector transition "retarded learning" (Hoyle and Rattray, as cited by Paul). Effective sample size appears as "effective number of independent observations" (Bayley and Hammersley) or "effective degrees of freedom" (Afyouni et al.), and Basu and Michailidis measure dependence through "stability measures" (spectral-density extrema). Non-monotone learning curves under objective mismatch are "dipping" (Loog and Duin), and more data from the wrong source is "negative transfer".

---

## G. Items not verified or partially verified

The original texts of Davis and Kahan (1970), Wedin (1972), Johnstone (2001), Bartlett (1935, 1946), Bayley and Hammersley (1946), Loog and Duin (2012), Lam and Yao (2012), Hoyle and Rattray (2004) and Johnstone and Lu (2009) were not read. Their bibliographic details were verified through Crossref, and their content is reported only as restated in sources that were read (named in each entry). For Tieplova and Loubaton (2021) only the abstract and introduction were read. For Ma and Yang (2023) and Bykhovskaya and Gorin (2022) only the abstracts were read. The square-root perturbation inequality and the pseudo-inverse argument used in Section B.1 are standard background that I did not fetch. The numerical values of the Li-Wang-Yao thresholds are not reported because I could not resolve which measure their T-transform refers to (see the caveat in B.4). All passages marked "derivation, not from the literature" are mine. The C.2 formula was checked by one small simulation but has not been derived with full rigour (edge terms and centring are ignored).
