# Literature notes 01: reduced-rank prediction, component selection, and factor models for time series

Written 2026-12-06 by the multivariate-statistics literature agent. Scope: reduced-rank regression (RRR) and its weighted, ridge and partial variants; canonical correlation analysis (CCA), redundancy analysis, partial least squares (PLS) and principal component regression (PCR); the cautionary literature on low-variance but predictive components; envelopes and sufficient dimension reduction (SDR) insofar as they bear on recovering weak relevant directions; and factor models for high-dimensional time series built from lagged autocovariances, including the weak-factor literature.

Reading levels follow the shared brief: **[FULL]** means the relevant sections of the full text were read in this session; **[ABSTRACT]** means only the abstract, landing page or bibliographic metadata (usually the Crossref record) was checked; **[UNVERIFIED]** means the item is mentioned from background and was not fetched. Where I read a preprint rather than the published version, I say so, because theorem numbers can differ between versions.

---

## (a) Overview and how the area maps onto the project

### The common mathematical object

Almost everything in this area reduces to choosing the top eigenvectors of one symmetric matrix. Which matrix you use depends on two choices: how the inputs are whitened, and how the outputs are weighted. The project's estimator is one member of this family, and so are its competitors, PCA and CCA.

The general population problem, in the form found in Izenman (1975), Reinsel and Velu (1998, Chapter 2) and She and Chen (2017, equation 1), is as follows. Let $X$ be the input vector and $Y$ the output vector, and fix a positive-definite output weight $\Gamma$. We minimise

$$\mathbb{E}\big[(Y - ABX)^\top \Gamma\, (Y - ABX)\big]$$

over $A \in \mathbb{R}^{q\times k}$ and $B \in \mathbb{R}^{k \times p}$. The solution is

$$A^{(k)} = \Gamma^{-1/2} V_k, \qquad B^{(k)} = V_k^\top \Gamma^{1/2}\Sigma_{YX}\Sigma_{XX}^{-1},$$

where $V_k$ holds the $k$ leading eigenvectors of

$$\Gamma^{1/2}\,\Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY}\,\Gamma^{1/2}.$$

In words: the output side is the top-$k$ eigenspace of the $\Gamma$-weighted covariance of the fitted values. The input side (the "encoder") is the corresponding span of $\Sigma_{XX}^{-1}\Sigma_{XY}\Gamma^{1/2}V_k$. Equivalently, it is $\Sigma_{XX}^{-1/2}$ times the top-$k$ left singular vectors of $\Sigma_{XX}^{-1/2}\Sigma_{XY}\Gamma^{1/2}$.

Three choices of $\Gamma$ matter here. Setting $\Gamma = I$ gives ordinary RRR, also called redundancy analysis (van den Wollenberg 1977) or "principal components of instrumental variables" (Rao 1964). Setting $\Gamma = \Sigma_{YY}^{-1}$ gives CCA (Hotelling 1936). Setting $\Gamma = \Sigma_{\varepsilon\varepsilon}^{-1}$, the inverse of the full-rank residual covariance, gives the Gaussian maximum-likelihood RRR, and that spans the same subspaces as CCA. Two sources state this: Reinsel and Velu (2006, equation 2.4), and Cook and Forzani (2008, Corollary 3.4) in the inverse-regression version. When $Y = X$ and $\Gamma = I$, the problem reduces to PCA.

**Mapping to the project.** Take $X = x_t$, $Y = x_{t+h}$ and $\Gamma = I$, and replace $\Sigma_{XX}$ by $C_\lambda = C(0) + \lambda I$. This replacement is exactly what Mukherjee and Zhu's (2011) data-augmentation trick does; see the entry below. The output-side matrix then becomes $C(h)^\top C_\lambda^{-1}C(h)$, and the encoder is $\mathrm{span}(C_\lambda^{-1/2}U_k)$. This is precisely the formula in the shared brief, so the project's estimator is a textbook member of the weighted-RRR family.

**A connection I derived and could not find stated in the sources.** Let the ridge parameter grow, $\lambda \to \infty$. Then $C_\lambda^{-1} = \lambda^{-1} I + O(\lambda^{-2})$, so the output-side matrix tends to $\lambda^{-1}C(h)^\top C(h)$, and the encoder tends to the top left singular space of $C(h)$. That is the unwhitened lagged cross-covariance SVD, which is the matrix $M$ of Lam, Yao and Bathia (2011) and Lam and Yao (2012) with a single lag. It is also the PLS-SVD, or Tucker inter-battery, solution between $x_t$ and $x_{t+h}$.

The project's ridge parameter therefore interpolates between two endpoints. At $\lambda = 0$ it is input-whitened RRR. As $\lambda \to \infty$ it is the Lam–Yao autocovariance factor estimator. Stacking several horizons as outputs and using $\Gamma = I$ gives the input-side matrix

$$C_\lambda^{-1/2}\Big(\sum_{h=1}^{H} C(h)C(h)^\top\Big) C_\lambda^{-1/2}.$$

As $\lambda\to\infty$ this tends to $\sum_h C(h)C(h)^\top$. Lam and Yao define $\Sigma_y(k) = \mathrm{Cov}(y_{t+k}, y_t)$, which equals $C(k)^\top$, so their $M$ is $\sum_k C(k)^\top C(k)$, the "output-side" version. The two versions coincide whenever every $C(h)$ is symmetric, which holds in the project's simulation model (independent latents, orthogonal loadings, isotropic white noise). In general they differ.

### The per-latent eigenvalue rule, stated as a corollary

Assume the project's simulation model, $x_t = L s_t + \varepsilon_t$, with orthonormal loadings $L$, independent AR(1) latents (variance $\sigma_i^2$, lag-1 autocorrelation $\rho_i$), and isotropic white noise of variance $\sigma_\varepsilon^2$. Then

$$C(0) = L\,\mathrm{diag}(\sigma_i^2)L^\top + \sigma_\varepsilon^2 I, \qquad C(h) = L\,\mathrm{diag}(\sigma_i^2\rho_i^h)L^\top \quad (h \ge 1).$$

All the matrices above are therefore diagonal in the basis formed by $L$ and its orthogonal complement. Each latent contributes exactly one eigenvalue to each objective, and the white-noise directions contribute zero (or, for PCA, the noise floor). For multi-horizon ridge RRR with stacked outputs, latent $i$ contributes

$$\sum_{h=1}^{H}\frac{(\sigma_i^2\rho_i^h)^2}{\sigma_i^2+\sigma_\varepsilon^2+\lambda}.$$

For the Lam–Yao matrix with lags 1 to $k_0$, it contributes $\sum_{k=1}^{k_0}(\sigma_i^2\rho_i^k)^2$.

Because the weighted-RRR solution keeps the top-$k$ eigenvectors, a rank-$k$ encoder contains latent $i$ if and only if its eigenvalue is among the $k$ largest. If there are ties, the eigenspace is not unique, and the encoder can contain any rotation within the tied eigenspace.

So the "objective-specific eigenvalue ordering" rule follows in one line from the classical weighted-RRR theorem plus simultaneous diagonalisability. I found the same structure stated explicitly in several neighbouring places: Cook (2007, Section 6.1) for PCA; Chang, Guo and Yao (2018, Proposition 1) for the whitened multi-lag matrix; Cook, Li and Chiaromonte (2010, Proposition 2.3) for envelopes; and Helland (1988, Section 3.1) for PLS. I did not find the explicit per-latent RRR and CCA formulas in any source I read. They are routine algebra rather than a literature result.

**A second derived consequence, relevant to claim 6, which I did not find stated anywhere.** Suppose a nuisance latent beats a relevant latent at every horizon, meaning that each horizon's term for the nuisance exceeds the matching term for the relevant latent. Then it beats it in any non-negatively weighted sum over horizons. This covers the Lam–Yao sum, stacked multi-horizon RRR, and any positive reweighting of horizons. Multi-horizon summation can only help when the ordering changes across horizons, and then the summed objective settles on a weighted compromise. Under the AR(1) model, the RRR term ratio between a nuisance $n$ and a relevant latent $r$ scales as $(\rho_n/\rho_r)^{2h}$. When the nuisance is the slower process ($\rho_n > \rho_r$), its advantage grows with every extra horizon. Lam, Yao and Bathia (arXiv v3, Section 5, Example 2) also note that adding lags where the true factors' autocorrelation is weak "accumulate[s] pure noises, which sometimes introduces non-genuine factors that are stronger than the genuine ones".

### Two senses of "weak"

The literature in this area uses "weak" in two quite different senses. The project needs to keep them apart.

The first sense is weak at the population level under a rank budget. The component has a nonzero population eigenvalue, but it is smaller than the eigenvalues of $k$ or more other components. A rank-$k$ population solution then excludes it, and no amount of data changes that. The PCR cautionary literature (Hotelling 1957; Cox 1968; Jolliffe 1982; Hadi and Ling 1998) and Cook's (2007, Section 6.1) exact eigenvalue condition are about this sense. So is the "sharp switch" in Bair et al. (2006, Figure 3). The project's main simulation finding is of this kind.

The second sense is weak in finite samples or high dimensions. The component's population eigenvalue is nonzero, and it would be kept if the rank were chosen correctly. However, its sample eigenvalue is swamped by noise, or by the estimation error contributed by stronger components. Lam and Yao (2012, Section 4), Lam, Yao and Bathia (2011, Section 4), Onatski (2012), Freyaldenhoven (2022) and the rank-selection theory of Bunea, She and Wegkamp (2011) are about this sense. In that literature the rank $r$ is the true number of factors, not a budget. A weak factor is therefore a target that estimation struggles to reach, not one the population objective excludes.

The project's "recoverability" obstacle has a population part (sense one) and an estimation part (sense two). Each has a well-developed literature, but the two literatures rarely meet.

### The crucial difference in what counts as "relevant"

In every regression-based method here, "relevant" means relevant to the response of the regression being fitted. The project's predictive objective takes future activity $x_{t+h}$ as its response. The slow nuisance genuinely predicts $x_{t+h}$. In the language of envelopes and SDR, it is material to the predictive regression: it lies in the central subspace of $x_{t+h}$ given $x_t$.

The block prior is relevant to a different response, namely the animal's behaviour or the task variable. No method in this area claims to recover structure relevant to a variable it is not given. Lam and Yao (2012, Section 1, page 3) state the closest version of the problem explicitly. Their autocovariance criterion will identify "both 'the common factors' and those serially correlated idiosyncratic components … as factors", and they concede this "is not ideal for the applications with the purpose to identify those common factors."

That sentence is, in effect, claim 1 stated for the Lam–Yao estimator. The project's contribution cannot be the bare observation. It has to be the characterisation of when the competition is lost, and of what fixes it.

### Answers to the key questions

**1. Has the failure of a rank-constrained predictive or variance objective to recover a weak but relevant component been characterised mathematically before?** Yes, in pieces.

- For PCA and PCR (variance objectives), it was recognised informally by Hotelling (1957) and Cox (1968), and shown on real data by Jolliffe (1982) and Hadi and Ling (1998).
- Cook (2007, Section 6.1, model (12)) characterises it exactly. For a sufficient direction with variance $\sigma_Y^2 + \sigma^2$ competing against immaterial variation $\sigma_0^2$, the first principal component recovers the sufficient direction if $\sigma_0^2 < \sigma_Y^2+\sigma^2$. The last component recovers it if the inequality is reversed. PCA fails completely at equality, because the eigenvalues tie.
- For finite-sample and high-dimensional masking of weak factors by strong ones in autocovariance-based estimators, see Lam and Yao (2012, Theorem 4 and Remark 4) and Lam, Yao and Bathia (2011, Section 4, Theorems 4 and 5 in arXiv v3). For PCA in the weak-factor regime, see Onatski (2012) (a phase transition below which the estimated factor is unrelated to the truth) and Freyaldenhoven (2022) (consistency only for factor strength exponent above 1/2, with strong factors slowing the estimation of weak ones).
- For RRR rank selection, see Bunea, She and Wegkamp (2011, Theorem 2 and Corollary 4). The selected rank estimates the number of singular values of the signal $XA$ that exceed the noise level of the projected noise, $d_1(PE)$.

What I did not find is a treatment of a rank-budgeted predictive objective where two components are both material for the prediction target, but only the weaker, faster one is of scientific interest. Nor did I find one where the competition is analysed as a function of horizon and whitening. The pieces exist; the assembly does not appear in this literature.

**2. Is the objective-specific eigenvalue ordering rule a textbook consequence of the weighted-RRR solution?** Yes, as a corollary. The weighted-RRR theorem (Reinsel and Velu 1998, Chapter 2, Section 2.3; Izenman 1975; restated in She and Chen 2017 and in Izenman's 2008 textbook as reproduced in the CRAN `rrr` vignette) says the rank-$k$ solution is the top-$k$ eigenspace of $\Gamma^{1/2}\Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY}\Gamma^{1/2}$. Under independence and orthogonal loadings, that matrix diagonalises in the latent basis, which gives one eigenvalue per latent.

The textbooks I could reach do not discuss how the solution "allocates rank among competing components" as a topic in its own right. They discuss rank selection (testing, information criteria, the effective-rank threshold). Nearby literatures do discuss allocation:
- Chang, Guo and Yao (2018, Proposition 1) note that a block is identifiable only if its eigenvalues are not shared with other blocks.
- Helland (1988, Section 3.1) shows that PLS picks "the eigenvectors of S with non-zero components along s … one for each eigenvalue".
- Cook, Li and Chiaromonte (2010, Proposition 2.3) characterise the envelope as a sum of eigenspace projections.

**3. Is nuisance-residualised (partial) RRR classical?** Yes.

- Anderson's (1951) founding paper already restricts only part of the coefficient matrix. The abstract, as indexed, concerns a matrix $\Gamma$ with $\Gamma^\top\bar B_2 = 0$, that is, a rank restriction on the coefficients of one block of regressors, with the remaining coefficients unrestricted.
- Reinsel and Velu's book devotes Chapter 3, Section 3.1, to "Reduced-Rank Model of Anderson", in the chapter "Reduced-Rank Regression Models with Two Sets of Regressors" (table of contents verified for the 2022 edition). Velu (1991) extends it.
- The best-known instance is Johansen's (1988) cointegration analysis. There the short-run dynamics are concentrated out before the rank-constrained step. Hansen (2002, Theorem 1) states the general solution: form residual moment matrices $S_{ij} = M_{ij} - M_{i2}M_{22}^{-1}M_{2j}$ after regressing out the unrestricted regressors $Z_2$, then solve the eigenproblem $|\lambda S_{11} - S_{10}S_{00}^{-1}S_{01}| = 0$.
- By the Frisch–Waugh–Lovell logic, residualising both sides on a measured covariate and then running RRR is the least-squares (identity-weighted) analogue.

Regressing out a measured nuisance before RRR is therefore entirely classical. Using a *noisy proxy* of a latent nuisance is the measurement-error or residual-confounding problem. A short derivation of what it does in the project's model is given under claim 7.

**4. Is the multi-horizon sum of lagged cross-covariance products established, and what is known about strong versus weak factors?** Yes.

- The matrix $M = \sum_{k=1}^{k_0}\Sigma_y(k)\Sigma_y(k)^\top$ is defined in Lam, Yao and Bathia (2011, equation 2.4 in arXiv v3) and Lam and Yao (2012, equation 2.6). The authors explain that the products are used "to avoid the cancellation of the information from different lags".
- Chang, Guo and Yao (2018, equation 2.5) use a prewhitened version, $W_y = I + \sum_{k}\Sigma_y(k)\Sigma_y(k)^\top$.
- At the population level, every genuine factor has a nonzero eigenvalue of $M$, so with the correct $r$ all factors are in the population eigenspace. Strength enters through the rate.
- With $r_1$ strong and $r_2$ weak factors, the ratio-based rank estimator applied in one step tends to return only $r_1$ (Lam and Yao 2012, Theorem 4(ii) and Remark 4(i)). The one-step estimate of the weak loadings converges more slowly than a two-step estimate.
- The two-step procedure (remove the estimated strong factors, then re-run the eigenanalysis on the residual series) is proposed and justified in both papers. The idea is credited to Peña and Poncela (2006).

This two-step procedure is structurally the same as the project's "regress out the nuisance, then refit". The difference is that Lam and Yao remove the estimated strong factors themselves, whereas the project removes a measured proxy.

---

## (b) Source entries

### B.1 Reduced-rank regression foundations

**Anderson, T. W. (1951). Estimating linear restrictions on regression coefficients for multivariate normal distributions. *Annals of Mathematical Statistics* 22(3), 327–351. doi:10.1214/aoms/1177729580.** [ABSTRACT]

- *What I checked:* Metadata via Crossref. The abstract text came via search-engine snippets of the Project Euclid page, which itself returned nothing to my fetcher (blocked by an anti-bot challenge).
- *What it establishes:* Per the abstract, it derives maximum-likelihood estimates of an $m\times p$ matrix $\Gamma$ satisfying $\Gamma^\top \bar B_2 = 0$, where $\bar B_2$ is the block of regression coefficients subject to the rank restriction. It gives confidence regions (Section 5) and the likelihood-ratio test for the rank (Section 3).
- *Bearing on the project:* The partitioned form, with restricted and unrestricted blocks, is what later authors call "Anderson's model" with two sets of regressors (Reinsel and Velu, Chapter 3.1; Velu 1991). That is the classical ancestor of partial RRR.
- *Caveat:* I did not see the body of the paper, so I cannot cite its equation numbers.

**Izenman, A. J. (1975). Reduced-rank regression for the multivariate linear model. *Journal of Multivariate Analysis* 5(2), 248–264. doi:10.1016/0047-259X(75)90042-1.** [ABSTRACT]

- *What I checked:* Crossref and EconPapers abstract. ScienceDirect refused the fetch.
- *What it establishes:* It names the method, treats random $X$ and $Y$, connects the rank choice to the number of principal components or canonical variates to retain, and derives asymptotic distributions and jackknife confidence bounds.
- *Caveat:* The weighted-$\Gamma$ theorem is usually attributed to this paper and to Izenman's 2008 textbook, Chapter 6. I verified the statement only through She and Chen (2017) and the CRAN `rrr` vignette, which follows Izenman (2008). Rudkiewicz and Verbockhaven (arXiv:2610.26051, 2026), which I read, remark that they "were unable to find a proof for the solution of Izenman [1975]" and prove its equivalence to their own balanced solution.

**Reinsel, G. C. and Velu, R. P. (1998). *Multivariate Reduced-Rank Regression: Theory and Applications*. Lecture Notes in Statistics 136. Springer. doi:10.1007/978-1-4757-2853-8.** And the second edition: **Reinsel, G. C., Velu, R. P. and Chen, K. (2022). *Multivariate Reduced-Rank Regression: Theory, Methods and Applications*, 2nd ed. Lecture Notes in Statistics 225. Springer. doi:10.1007/978-1-0716-2793-8.** [ABSTRACT]

- *What I checked:* Metadata via Crossref. The table of contents of the second edition came from a library PDF (hbz-nrw). Springer's site blocked access, so I could not read the chapter text.
- *Where the weighted solution lives:* Chapter 2 "Reduced-Rank Regression Model" contains Section 2.3 "Estimation of Parameters in the Reduced-Rank Model" (pp. 29–38 in the 2nd ed.) and Section 2.4 "Relation to Principal Components and Canonical Correlation Analysis" (2.4.1 PCA, 2.4.3 CCA). Chapter 3, "Reduced-Rank Regression Models with Two Sets of Regressors", opens with Section 3.1 "Reduced-Rank Model of Anderson". Chapter 5 covers "Multiple Time Series Modeling With Reduced Ranks", including reduced-rank autoregression and its relation to Box–Tiao canonical analysis (Section 5.2.2).
- *Theorem numbering, as cited by others:* Bunea, She and Wegkamp (2011, Remark after Proposition 1, read in full) cite "Theorem 2.2 in Reinsel and Vélu (1998)" for uniqueness of the normalised decomposition of the RRR solution. Reinsel and Velu (2006), read in full, cite "Reinsel and Velu (1998, p.28)" for the link to the eigenvectors of the largest canonical correlations, and "p.30" for the ML estimators $\hat A = \tilde\Sigma^{1/2}\hat V$ and $\hat B = \hat V^\top\tilde\Sigma^{-1/2}\tilde C$.
- *What I could not confirm:* That Theorem 2.2 is the general-$\Gamma$ theorem, and on exactly which page $\Gamma = I$ and $\Gamma = \Sigma_{yy}^{-1}$ are shown to give RRR and CCA. My best reconstruction is Chapter 2, Sections 2.3–2.4, but I did not see it.
- *Rank allocation:* From the table of contents, the book's treatment is rank identification (Sections 2.6, 3.6, 4.6, 7.6) rather than allocation among competing components.

**She, Y. and Chen, K. (2017). Robust reduced-rank regression. *Biometrika* 104(3), 633–647. doi:10.1093/biomet/asx032.** [FULL, for the relevant passage only, via PMC5793675]

- *What it establishes:* Equation (1) poses $\min_B \mathrm{tr}\{(Y-XB)\Gamma(Y-XB)^\top\}$ subject to $\mathrm{rank}(B)\le r$, with $\Gamma$ a "prespecified positive-definite weighting matrix". It gives the closed form $\hat B(r) = (X^\top X)^{-}X^\top Y\Gamma^{1/2}P_V\Gamma^{-1/2}$, where $V$ holds the leading $r$ eigenvectors of $\Gamma^{1/2}Y^\top P_X Y\Gamma^{1/2}$. Section 2.3 states that taking $\Gamma$ to be the inverse response covariance performs (robust) CCA, citing Reinsel and Velu (1998).
- *Why it matters here:* It is a peer-reviewed, accessible statement of the weighted-RRR solution in exactly the form the project needs.

**Reinsel, G. C. and Velu, R. P. (2006). Partially reduced-rank multivariate regression models. *Statistica Sinica* 16, 899–917.** [FULL, Sections 1–2]

- *What it establishes:* Section 2, equation (2.4), gives the ML solution for the reduced-rank block: $\hat V_j$ are the eigenvectors of $\tilde\Sigma_{11}^{-1/2}\tilde C_1\hat\Sigma_{xx}\tilde C_1^\top\tilde\Sigma_{11}^{-1/2}$. That is the $\Gamma = \tilde\Sigma^{-1}$ case. The non-reduced responses are then handled by "covariance adjustment" (equation 2.6).
- *Note:* Here the partition is over *responses*, not regressors. It is a different "partial" model from Anderson's, but it illustrates the same idea of concentrating out unrestricted parts.

**Hansen, P. R. (2002). On the estimation of reduced rank regressions. Working Paper 2002-08, Department of Economics, Brown University.** [FULL]

- *What it establishes:* Theorem 1 gives the solution of the partial RRR $Z_{0t} = \alpha\beta^\top Z_{1t} + \Psi Z_{2t} + \varepsilon_t$:
  - $\hat\beta$ spans the eigenvectors for the $r$ largest roots of $|\lambda S_{11} - S_{10}S_{00}^{-1}S_{01}| = 0$, with $S_{ij}$ the moment matrices of $Z_0$ and $Z_1$ after regressing out $Z_2$;
  - $\hat\Psi = M_{02}M_{22}^{-1} - \hat\alpha\hat\beta^\top M_{12}M_{22}^{-1}$;
  - Remark 3 identifies Johansen's (1988) cointegration analysis as this model, with lagged differences as $Z_2$.
- *Bearing on the project:* This is the cleanest available statement that "regress out unrestricted covariates, then do the rank-constrained eigenproblem on residuals" is exact maximum likelihood. Its weighting is the Gaussian-ML one ($S_{00}^{-1}$, which is CCA-like), not identity weighting. For $\Gamma = I$, the same concentration argument applies to least squares.

**Johansen, S. (1988). Statistical analysis of cointegration vectors. *Journal of Economic Dynamics and Control* 12(2–3), 231–254. doi:10.1016/0165-1889(88)90041-3.** [ABSTRACT] (metadata via Crossref; content via Hansen 2002, Remark 3)

**Velu, R. P. (1991). Reduced rank models with two sets of regressors. *Applied Statistics* 40(1), 159–170. doi:10.2307/2347914.** [ABSTRACT]

- Extends Anderson's model with two regressor sets and gives asymptotic theory and an iterative algorithm.

**Velu, R. P., Reinsel, G. C. and Wichern, D. W. (1986). Reduced rank models for multiple time series. *Biometrika* 73(1), 105–118. doi:10.1093/biomet/73.1.105.** [ABSTRACT]

- *What I checked:* Metadata via Crossref. The abstract came via a scite.ai reproduction found in search.
- *What it establishes:* Reduced-rank autoregression, which is exactly the project's model at $h = 1$ with $\lambda = 0$. The abstract states that the RRR procedure for multiple autoregressive processes corresponds to the canonical analysis of Box and Tiao (1977).

**Box, G. E. P. and Tiao, G. C. (1977). A canonical analysis of multiple time series. *Biometrika* 64(2), 355–365. doi:10.1093/biomet/64.2.355.** [ABSTRACT] (metadata via Crossref; content via secondary descriptions only)

- Orders linear combinations of a vector time series by predictability from the past. This is the CCA ($\Gamma = \Sigma_{YY}^{-1}$) member of the family at $h = 1$. It is the earliest explicit "rank components by predictability" method I found, and it is a direct ancestor of the project's whitened variant. Verify the details before citing them.

**Rao, C. R. (1964). The use and interpretation of principal component analysis in applied research. *Sankhyā, Series A* 26, 329–358.** [ABSTRACT] (Indian Academy of Sciences repository record)

- The abstract describes generalising principal components to study one set of variables "in relation to another set known as instrumental variables". This is the $\Gamma = I$ RRR, under the name "principal components of instrumental variables".

**van den Wollenberg, A. L. (1977). Redundancy analysis: an alternative for canonical correlation analysis. *Psychometrika* 42(2), 207–219. doi:10.1007/BF02294050.** [ABSTRACT]

- A component method that maximises the Stewart–Love redundancy index, meaning the variance of $Y$ explained by components of $X$. It is the same as $\Gamma = I$ RRR.

**Hotelling, H. (1936). Relations between two sets of variates. *Biometrika* 28(3/4), 321–377. doi:10.2307/2333955.** [ABSTRACT] (metadata via Crossref, start page only; end page 377 from the brief and secondary records)

- The origin of CCA.

### B.2 Reduced-rank ridge and rank selection

**Mukherjee, A. and Zhu, J. (2011). Reduced rank ridge regression and its kernel extensions. *Statistical Analysis and Data Mining* 4(6), 612–622. doi:10.1002/sam.10138.** [FULL, Section 2] (author PDF)

- *The exact estimator:* Equation (4) is $\hat B(\lambda,r) = \arg\min_{\mathrm{rank}(B)\le r}\|Y-XB\|_F^2 + \lambda\|B\|_F^2$. Equations (5)–(6) augment the data with $X^* = (X;\sqrt\lambda I)$ and $Y^* = (Y;0)$, turning the problem into plain RRR on the augmented data. Equations (7)–(9) then give $\hat B(\lambda,r) = (X^\top X+\lambda I)^{-1}X^\top Y P_r$, where $P_r = \sum_{i\le r} v_iv_i^\top$ and $v_i$ are the right singular vectors of the *augmented* fitted matrix $\hat Y^*_R = X^*\hat B_R$.
- *An important detail:* $\hat Y^{*\top}_R\hat Y^*_R = Y^\top X(X^\top X+\lambda I)^{-1}X^\top Y$. This is not $\hat Y_\lambda^\top\hat Y_\lambda$, the Gram matrix of the ordinary ridge fit. Its population analogue is exactly $C(h)^\top C_\lambda^{-1}C(h)$, which confirms the brief's formula. (The SVD of the un-augmented ridge fit would give a slightly different subspace.)
- *Encoder:* The column space of $\hat B$ is $(X^\top X+\lambda I)^{-1}X^\top Y V_r$, which equals $\mathrm{span}(C_\lambda^{-1/2}U_r)$ in population.
- *Limits:* The paper does not discuss rank allocation among components or any eigenvalue-ordering issue. It is purely an estimator paper.

**Bunea, F., She, Y. and Wegkamp, M. H. (2011). Optimal selection of reduced rank estimators of high-dimensional matrices. *Annals of Statistics* 39(2), 1282–1309. doi:10.1214/11-AOS876. arXiv:1004.2995.** [FULL, Sections 1–2] (I read arXiv v4 and checked v1, which had a different title.)

- *The criterion:* The rank selection criterion (RSC) minimises $\|Y-XB\|_F^2 + \mu\,\mathrm{rank}(B)$. Proposition 1 shows the selected rank $\hat k$ is the number of eigenvalues of $Y^\top PY$ that are at least $\mu$, where $P$ is the projection onto the column space of $X$. Equivalently, it is the number of singular values of the fitted matrix $PY$ that exceed $\sqrt\mu$.
- *Theorem 2 (the effective rank):* If $d_s(XA) > (1+\delta)\sqrt\mu$ and $d_{s+1}(XA) < (1-\delta)\sqrt\mu$, then $P\{\hat k = s\}\ge 1-P\{d_1(PE)\ge\delta\sqrt\mu\}$. The authors call $s$ the effective rank and write: "we can only hope to recover those singular values of the signal $XA$ that are above the noise level $d_1(PE)$."
- *Corollary 4 (v4):* For Gaussian noise, $\mu = (1+\theta)^2\sigma^2(\sqrt n+\sqrt q)^2/\delta^2$ gives consistent effective-rank selection. Here $n$ is the number of responses and $q = \mathrm{rank}(X)$.
- *Bearing on the project, and on claim 4 in particular:* The threshold is on singular values of the signal $XA$ computed over $m$ samples, and these grow like $\sqrt m$ times population singular values. The noise level does not grow with $m$. So under data-adaptive rank selection, a weak relevant component with a nonzero population singular value is eventually retained as $m$ grows. It enters after every component with a larger population singular value, but it does enter.
- *Consequence:* The population-level exclusion in claim 4 holds for a fixed rank budget, not for a consistently selected rank. The project should state that distinction explicitly. With a fixed $k$, more data cannot help. With RSC or cross-validated rank, more data adds components in the population eigenvalue order.

### B.3 CCA, PLS, PCR and the cautionary literature

**Hotelling, H. (1957). The relations of the newer multivariate statistical methods to factor analysis. *British Journal of Statistical Psychology* 10(2), 69–79. doi:10.1111/j.2044-8317.1957.tb00179.x.** [ABSTRACT]

- Metadata via Crossref. Content is known only through Jolliffe (1982), who says Hotelling (1957) is "unequivocal in saying that even the last (i.e. smallest variance) component can be important in the regression", and through Cook (2007), who cites it as expressing the same sentiment as Cox (1968).

**Cox, D. R. (1968). Notes on some aspects of regression analysis. *Journal of the Royal Statistical Society, Series A* 131(3), 265–279. doi:10.2307/2343523.** [ABSTRACT]

- Metadata via Crossref, which gives start page 265; the end page 279 comes from search records. The key sentence, quoted by Cook (2007, Section 2, which I read in full) with the page reference "Cox (1968, page 272)", is: "A difficulty seems to be that there is no logical reason why the dependent variable should not be closely tied to the least important principal component." I did not read Cox's paper itself.

**Jolliffe, I. T. (1982). A note on the use of principal components in regression. *Applied Statistics* 31(3), 300–303. doi:10.2307/2348005.** [FULL]

- *What it shows:* It is a short, purely empirical note. It argues against the then-spreading rule of keeping only high-variance components in PCR, and it traces the misconception through textbooks (Mansfield et al. 1977; Gunst and Mason 1980; Mosteller and Tukey 1977, who argued nature is "tricky, but not downright mean"; Hocking 1976).
- *Its four examples:*
  - Smith and Campbell (1980): the eighth of nine components, with 0.06% of variance, matters.
  - Kung and Sharif (1980): the smallest-variance component, under 1% of variance, is the third most important predictor of monsoon onset.
  - Hill et al. (1977): components with 0.25% and 0.04% of variance should be included.
  - A meteorological example of the author's own: cloud-base height depends on humidity, which is the difference between temperature and dewpoint. That is a low-variance contrast of two positively correlated variables. In Cardiff airport data, the last component (0.4% of variance) was "easily the most important predictor".
- *What it does not do:* There is no theorem and no population characterisation. It is the canonical citation that low-variance directions can carry the signal, and that variance-ranked selection is "downright mean" when they do.
- *Relevance:* The cloud-base example has exactly the project's structure. A large, shared, high-variance mode (overall temperature level, analogous to the slow session-time mode) masks a small contrast that carries the relevant signal (humidity, analogous to the block prior).

**Hadi, A. S. and Ling, R. F. (1998). Some cautionary notes on the use of principal components regression. *The American Statistician* 52(1), 15–19. doi:10.1080/00031305.1998.10480530.** [ABSTRACT]

- *What I checked:* Metadata via Crossref. The abstract came only via a search-engine summary of the Scilit page, and the full text was paywalled.
- *What it reportedly shows:* PCR "can fail badly". In their example, the first $p-1$ components contribute nothing to the fit when the response is regressed on all $p$ components. Van der Veen (arXiv:2301.01543) also cites them for the point that the PCR residual sum of squares can never be below the OLS one.
- *Caveat:* I could not see the data sets or the precise construction.

**Helland, I. S. (1988). On the structure of partial least squares regression. *Communications in Statistics – Simulation and Computation* 17(2), 581–607. doi:10.1080/03610918808812681.** [FULL, Sections 2–4]

- *Theorem 2.1:* The two classical PLS algorithms are equivalent.
- *Proposition 3.1:* The space spanned by the first $A$ PLS weight vectors has the Krylov basis $s, Ss, \dots, S^{A-1}s$, with $S = X^\top X$ and $s = X^\top y$. Helland adds that the maximal Krylov space "is also spanned by the relevant factors of S … i.e., the eigenvectors of S with non-zero components along s = X'y, one for each eigenvalue in case these should be degenerate."
- *Theorem 4.1:* With the maximal number of factors $M$, PLS equals PCR on exactly those eigenvectors. $M$ is the number of distinct eigenvalues with nonzero projection of $s$.
- *Bearing on the project:* PLS selects directions by covariance with the response. It therefore ranks by variance times squared correlation, which is the unwhitened, $\lambda\to\infty$ end of the project's family. Helland's "relevant factors" are the precursor of the envelope.

### B.4 Envelopes and sufficient dimension reduction

**Cook, R. D. (2007). Fisher lecture: Dimension reduction in regression. *Statistical Science* 22(1), 1–26. doi:10.1214/088342306000000682. arXiv:0708.3774.** [FULL, Sections 1–6]

- *Section 2* reviews the history: Mosteller and Tukey's "tricky, but not downright mean" against Cox (1968), with Jolliffe (1982) and Hadi and Ling (1998) as examples.
- *Section 4* defines principal fitted components (PFC). In the inverse model $X_y = \mu + \Gamma\beta f_y + \sigma\varepsilon$, the maximum-likelihood estimate of $\mathcal S_\Gamma$ is the span of the top-$d$ eigenvectors of $\hat\Sigma_{\rm fit}$, the covariance of the fitted values from regressing $X$ on $f_y$. This is identity-weighted RRR of $X$ on $f_y$ under another name.
- *Section 6.1 (the most directly relevant result):* In the extended PC model, $\Sigma = \Gamma_0\Omega_0^2\Gamma_0^\top + \Gamma\{\Omega^2 + \mathrm{Var}(\nu_Y)\}\Gamma^\top$. The PCA estimate of $\mathcal S_\Gamma$ "will be consistent if the largest eigenvalue in $D_0$ is smaller than the smallest eigenvalue in $D$". For model (12), $X_y = \Gamma y + \sigma_0\Gamma_0\varepsilon_0 + \sigma\Gamma\varepsilon$:
  - if $\sigma_0^2 < \sigma_Y^2+\sigma^2$, the first principal component is sufficient;
  - if $\sigma_0^2 > \sigma_Y^2+\sigma^2$, the last one is ("illustrating the possibility suggested by Cox (1968)");
  - if they are equal, "principal components will fail since all of the eigenvalues of $\Sigma$ are equal."
- *Assessment:* This is the exact population version, for PCA, of the project's eigenvalue-competition rule, including the tie case.

**Cook, R. D. and Forzani, L. (2008). Principal fitted components for dimension reduction in regression. *Statistical Science* 23(4), 485–501. doi:10.1214/08-STS275. arXiv:0906.3953.** [FULL, Sections 2–3 and 7.1]

- *Notation:* $S_d(A,B)$ is the span of $A^{-1/2}$ times the first $d$ eigenvectors of $A^{-1/2}BA^{-1/2}$.
- *Theorem 3.1 and Corollary 3.4:* With general error covariance $\Delta$, the ML reduction is $S_d(\hat\Sigma_{\rm res},\hat\Sigma_{\rm fit}) = S_d(\hat\Sigma,\hat\Sigma_{\rm fit})$. This is the whitened, CCA-type member of the family, and the corollary is the equivalence between ML weighting and CCA weighting.
- *Theorem 3.5:* $S_d(\hat\Sigma,\hat\Sigma_{\rm fit})$ is $\sqrt n$-consistent if and only if the correlation matrix $\rho$ between $\nu_Y$ and $f_Y$ has rank $d$.
- *Section 7.1:* "if the signal is sufficiently strong and the eigenvectors of $\Delta$ cooperate, then $\Sigma$ will exhibit collinearity in the direction of $\Gamma$. The reverse implication does not necessarily hold."
- *Bearing on the project:* Whitening removes competition from variation that is unpredictable given the regressor ($\Delta$, immaterial). It does not remove competition from variation that is itself predictable, which is the project's slow nuisance. That explains why CCA did not help in the project's simulations.

**Cook, R. D., Li, B. and Chiaromonte, F. (2010). Envelope models for parsimonious and efficient multivariate linear regression. *Statistica Sinica* 20, 927–1010.** [FULL, Sections 1–2, 5.2 and 6, plus Helland's discussion]

- *Definition:* The $\Sigma$-envelope of $\mathrm{span}(\beta)$ is the smallest reducing subspace of $\Sigma$ that contains it (Definition 2.1). Proposition 2.3 gives $\mathcal E_M(\mathcal S) = \oplus_i P_i\mathcal S$ over the eigenspace projections $P_i$.
- *The authors' words on the eigenvalue split:* "the eigenvalues of $\Sigma$ need not be partitioned in any particular order". The greatest efficiency gains occur when the material part "is associated with the smaller eigenvalues of $\Sigma$" (Section 1.1).
- *Shared eigenvalues:* Equation (6.6), with $p = 1$, $\Omega = \sigma^2 I$ and $\Omega_0 = \sigma_0^2 I$, gives the relative efficiency. The envelope and standard estimators are "equally efficient asymptotically when $\sigma^2 = \sigma_0^2$". In Section 5.2 the authors expect a key information matrix to be nonsingular in both extremes (no shared eigenvalues; all eigenvalues equal), but say they "do not have a full proof".
- *Terminology:* Helland's discussion, in the same pages, uses "projecting out immaterial dimensions".
- *Bearing on the project:* The envelope is defined relative to the response, so a predictable nuisance would be inside the envelope of the predictive regression. Envelopes improve efficiency when immaterial variation is large. They do not address variation that is material to the fitted response but irrelevant to the scientist.

**Cook, R. D., Helland, I. S. and Su, Z. (2013). Envelopes and partial least squares regression. *JRSS-B* 75(5), 851–877. doi:10.1111/rssb.12018.** [ABSTRACT]

- Paywalled. The authors' repository abstract identifies the predictor envelope as "the nucleus" of PLS and says the likelihood-based envelope estimator is less sensitive to the number of PLS components.
- The material/immaterial decomposition of the predictor covariance, and the statement that envelope gains are largest when immaterial variation is large, I know only from secondary descriptions (arXiv:1907.10524; arXiv:1701.00856; Zhu and Su 2020, *Annals of Statistics*). I read none of these in full.

**Li, K.-C. (1991). Sliced inverse regression for dimension reduction. *JASA* 86(414), 316–327. doi:10.2307/2290563.** [ABSTRACT]

- Included only for terminology: "effective dimension reduction directions", and inverse regression as the route to them. Cook's PFC (above) is the model-based descendant that connects to RRR.

**Bair, E., Hastie, T., Paul, D. and Tibshirani, R. (2006). Prediction by supervised principal components. *JASA* 101(473), 119–137. doi:10.1198/016214505000000628.** [FULL, Sections 1–3]

- *Section 2.2 example:* Two blocks of genes carry latent means $\mu_1$ (200 genes) and $\mu_2$ (50 genes), and the outcome is $y = \alpha\mu_1 + (1-\alpha)\mu_2 + \varepsilon$. When the outcome follows the second, lower-variance principal component, standard PCR fails and screening-then-PCA succeeds. The caption of Figure 3 notes that the "sharp switch … corresponds to the point at which the order of the principal components is reversed", which is the eigenvalue-ordering mechanism in action.
- *Section 3 and Theorem 1 (citing Lu 2002 and Johnstone and Lu 2006):* With $p/N\to\gamma>0$, the leading sample principal component is not consistent for the latent $U$. PCA restricted to the screened features is consistent.
- *Bearing on the project:* Supervised PCA is a two-stage "use the task variable to choose the subspace" remedy. Its population-level failure mode is the same eigenvalue reversal. It needs the task variable, which a purely predictive objective does not have.

### B.5 Factor models for high-dimensional time series

**Lam, C., Yao, Q. and Bathia, N. (2011). Estimation of latent factors for high-dimensional time series. *Biometrika* 98(4), 901–918. doi:10.1093/biomet/asr048. arXiv:1004.2138.** [FULL, Sections 1–5 of arXiv v3, whose title is "Estimation for latent factor models for high-dimensional time series". Theorem numbers below are those of v3.]

- *Model and estimator:* $y_t = Ax_t + \epsilon_t$ with white-noise $\epsilon_t$. Equation (2.4) defines $L = \sum_{k=1}^{k_0}\Sigma_y(k)\Sigma_y(k)^\top$, and the loading space is the span of its eigenvectors with nonzero eigenvalues.
- *Strength:* The strength index $\delta$ is defined by column norms of order $p^{1-\delta}$; Section 2.2 credits the concept to Chudik et al. (2009). All rates degrade as factors weaken (Theorem 1).
- *Section 4, two strength levels:* "Since the eigenvalues corresponding to those weak factors are typically small, it may be difficult in practice to distinguish them from 0 in the presence of some large eigenvalues. Under those circumstances, we should remove the strong (or stronger) factors first, and then repeat the estimation procedure again." They credit this idea to Peña and Poncela (2006).
- *Two-step estimator:* $y^*_t = y_t - \hat A_1\hat A_1^\top y_t$ (equation 4.9).
- *Theorem 4:* The weak-factor loading converges faster under the two-step estimator.
- *Theorem 5:* The estimated weak factors have smaller norm than the strong ones.
- *Section 5, Example 2 (simulation):* $k_0 = 3$ with weakly autocorrelated factors "accumulate[s] pure noises, which sometimes introduces non-genuine factors that are stronger than the genuine ones". With $k_0 = 1$ the performance was "much better".
- *Assumptions compared with ours:* White noise, stationarity, $p\to\infty$ asymptotics, and strength measured by loading pervasiveness, not by variance or autocorrelation. Every serially correlated component counts as a factor.

**Lam, C. and Yao, Q. (2012). Factor modeling for high-dimensional time series: inference for the number of factors. *Annals of Statistics* 40(2), 694–726. doi:10.1214/12-AOS970. arXiv:1206.0613.** [FULL, Sections 1–5; the arXiv version is the AoS reprint]

- *Estimator:* Equations (2.6)–(2.7) define $M$ and its sample version. Page 6 explains the choice: "We use the nonnegative definite matrix $\Sigma_y(k)\Sigma_y(k)'$ [instead of $\Sigma_y(k)$] to avoid the cancellation of the information from different lags." On the number of lags, they say "adding more terms will not alter the value of r".
- *Rank estimator:* The ratio estimator (2.8) is $\hat r = \arg\min_i\hat\lambda_{i+1}/\hat\lambda_i$.
- *Theorems 1–2:* Eigenvalue rates as $n$ and $p$ grow. The eigenvalue estimates are inconsistent when $p\asymp n$, but the ratio estimator still works.
- *Section 4, two-step estimation:* $r_1$ strong factors ($\delta_1 = 0$) and $r_2$ weak factors ($\delta_2 > 0$).
  - Theorem 3: $\|\hat A_1 - A_1\| = O_P(n^{-1/2})$, and the two-step weak loading converges at $O_P(\kappa_n)$ with $\kappa_n = p^{\delta_2/2}n^{-1/2}$. The one-step estimator converges at a slower $\nu_n$.
  - Theorem 4 and Remark 4(i): "the one-step estimation is likely to lead to $\hat r = r_1$", for instance when $p\asymp n$ and $\delta_2 > 2/5.
  - Remark 4(ii): the two-step version is "more capable to identify the additional $r_2$ factors".
  - The theory assumes the cross-autocovariance between strong and weak factors is "not similar" to the strong factors' own autocovariance. Without this, the intermediate eigenvalues "can become very small and give a bad estimator".
- *Section 5 data:* In the S&P 500 example the two-step procedure finds no third factor. In the sea-level pressure example it reveals two weaker factors after removing the first.
- *Page 3, the passage most relevant to the project:* the method identifies both common factors and serially correlated idiosyncratic components "as factors. This is not ideal for the applications with the purpose to identify those common factors."
- *What it does not establish:* Weak factors are masked at the population level only if one fixes $r$ below the true number. All the masking results are about estimation and rank selection.

**Pan, J. and Yao, Q. (2008). Modelling multiple time series via common factors. *Biometrika* 95(2), 365–379. doi:10.1093/biomet/asn009.** [ABSTRACT]

- The precursor. It searches for white-noise directions one by one through nonlinear optimisation and allows nonstationary factors.

**Peña, D. and Poncela, P. (2006). Nonstationary dynamic factor analysis. *Journal of Statistical Planning and Inference* 136(4), 1237–1257. doi:10.1016/j.jspi.2004.08.020.** [ABSTRACT] (metadata via Crossref)

- Credited by both Lam–Yao papers with the strong-first, weak-second procedure.

**Chang, J., Guo, B. and Yao, Q. (2018). Principal component analysis for second-order stationary vector time series. *Annals of Statistics* 46(5), 2094–2124. doi:10.1214/17-AOS1613. arXiv:1410.2323.** [FULL, Section 2 of arXiv v4]

- *Method:* After prewhitening ($\mathrm{Var}(y_t) = I$), equation (2.5) defines $W_y = \sum_{k=0}^{k_0}\Sigma_y(k)\Sigma_y(k)^\top = I + \sum_{k\ge1}\Sigma_y(k)\Sigma_y(k)^\top$. Its eigenvectors recover a transformation that splits the series into subseries uncorrelated at all lags.
- *Proposition 1:* This works provided "any two different blocks … do not share" eigenvalues.
- *Remark 1(ii):* All terms are non-negative definite, so "there is no information cancellation over different lags", and the method is insensitive to $k_0$.
- *Bearing on the project:* This is the whitened multi-lag analogue of Lam–Yao. It ranks components by summed squared lagged autocorrelation and ignores variance. Its identifiability condition (distinct eigenvalues across blocks) is the tie case of the project's rule.

**Onatski, A. (2012). Asymptotics of the principal components estimator of large factor models with weakly influential factors. *Journal of Econometrics* 168(2), 244–258. doi:10.1016/j.jeconom.2012.01.034.** [FULL for the 2007 working-paper version: "Asymptotics of the principal components estimator of large factor models with weak factors and i.i.d. Gaussian noise", Columbia, August 2007; ABSTRACT for the published version via EconPapers]

- *Working-paper setup:* Factors are weak in that the cumulative loadings $\sum_i L_iL_i^\top$ converge to a fixed $D$ instead of growing with $n$. The noise is i.i.d. Gaussian, and $n$ and $T$ grow proportionally.
- *Theorem 1 in that draft:* For factors with $d_i > \sqrt c\,\sigma^2$, the PC factor estimate is $\hat F = FQ + F^\perp$, with $Q^{(1)}_{ii} = \sqrt{(d_i^2-\sigma^4c)/(d_i(d_i+\sigma^2))} < 1$. Here $c$ is the draft's limiting ratio of cross-sectional dimension to time length. For factors below the threshold, the coefficient on $F$ tends to zero.
- *Theorem 5 in that draft:* Below the threshold, the sample eigenvalue converges to $(1+\sqrt c)^2\sigma^2$ whatever the factor's strength. The text continues: "the size of the i-th largest 'sample eigenvalue' does not reflect the strength of the cumulative effect, but measures the maximal amount of variation in the data that can be spuriously 'explained' by a linear combination of the idiosyncratic terms."
- *Published version:* The abstract says the PC estimator "is inconsistent", gives "explicit formulae for the amount of the inconsistency", and allows idiosyncratic terms correlated either cross-sectionally or temporally, but not both. Its theorem numbers may differ from the draft's.
- *Bearing on the project:* This is the finite-sample and high-dimensional version of recoverability failure. It is distinct from the project's population failure, but it adds to it.

**Freyaldenhoven, S. (2022). Factor models with local factors — determining the number of relevant factors. *Journal of Econometrics* 229(1), 80–102. doi:10.1016/j.jeconom.2021.04.006.** [FULL, Sections 1–3 of Philadelphia Fed WP 21-15, April 2021; published theorem numbers not checked]

- *Setup:* A factor $k$ affects about $n^{\alpha_k}$ of the $n$ series.
- *Theorem 2 (WP):* $\hat F_{tk} - F_{tk} = O_p(n^{\alpha_1/4-\alpha_k/2}) + O_p(n^{1/2-\alpha_k}) + O_p(n^{1-2\alpha_k})$. Consistency therefore requires $\alpha_k > 1/2$.
- *The masking term:* The first term grows with the strongest factor's exponent $\alpha_1$. So the presence of a strong factor slows the estimation of a weak one, which is a quantitative masking effect. Theorem 3 gives the same for loadings.
- *Section 3.2* argues that economically "relevant" factors are often those with $\alpha_k > 1/2$. Freyaldenhoven defines "relevant" as both economically important and estimable, which is a pairing of exactly the kind the project wants to separate.

### B.6 Measurement error in the adjusted covariate (brief)

**Ogburn, E. L. and VanderWeele, T. J. (2012). On the nondifferential misclassification of a binary confounder. *Epidemiology* 23(3), 433–439. doi:10.1097/EDE.0b013e31824d1f63.** [FULL for the results summary, via PMC3365922]

- *Result 1:* Adjusting for a nondifferentially misclassified binary confounder gives an estimate between the crude and the true effect, but only under monotonicity, meaning no qualitative treatment–confounder interaction. They note this "partial control" result had been cited without proof since about 1980, and give a counterexample (Table 1) when monotonicity fails.

**Fewell, Z., Davey Smith, G. and Sterne, J. A. C. (2007). The impact of residual and unmeasured confounding in epidemiologic studies: a simulation study. *American Journal of Epidemiology* 166(6), 646–655. doi:10.1093/aje/kwm165.** [ABSTRACT]

- Residual confounding from imperfectly measured confounders can produce bias of the size of typical reported effects.

I did not fetch a measurement-error textbook (for example Carroll, Ruppert, Stefanski and Crainiceanu; or Fuller), so the linear-Gaussian algebra under claim 7 below is my own derivation.

---

## (c) Bearing on the candidate claims

**Claim 1 (predictive objectives favour statistically predictable structure, not necessarily task-relevant structure).** Established in substance and essentially definitional within this area.
- Every method here selects directions relevant to the response it is given.
- Lam and Yao (2012, page 3) say outright that their autocovariance criterion will count any serially correlated idiosyncratic component as a factor, which is "not ideal" when one wants specific common factors.
- Box and Tiao (1977) and Chang, Guo and Yao (2018) rank by predictability by design.
- In SDR language: the nuisance belongs to the central subspace of the future given the past, so it is material to the predictive regression.
- What remains: little, beyond making the distinction between the objective's response and the scientist's variable explicit in the neuroscience setting.

**Claim 2 (strong slow nuisance variables can dominate weak relevant variables).** Established in two forms.
- At the population level: under a rank budget, the RRR, PCA or CCA solution keeps the top-$k$ eigenvalues. Cook (2007, Section 6.1) characterises this exactly for PCA, Bair et al. (2006, Figure 3) show the switch, and Jolliffe (1982) gives empirical instances.
- In finite samples: Lam and Yao (2012, Theorem 4 and Remark 4) and Freyaldenhoven (2022, Theorem 2) show strong factors masking or slowing weak ones.
- The specific per-latent formulas for RRR and CCA under AR(1) latents are straightforward corollaries, not literature results.
- The "slow" dimension, where the nuisance's advantage grows with horizon as $(\rho_n/\rho_r)^{2h}$, is not discussed explicitly in what I read. It is one line of algebra once the per-latent formula is written.

**Claim 3 (changing the prediction horizon does not guarantee recovery).** Straightforward given the per-latent formula. When the nuisance is slower, longer horizons strictly worsen the competition. Not stated explicitly in this area as far as I found. Lam and Yao (2012) say adding lags does not change $r$ (population) and that estimation is insensitive to $k_0$. Lam, Yao and Bathia (2011) observe that too many lags add noise "factors".

**Claim 4 (more data cannot fix a population-objective limitation).** True and immediate for a fixed rank budget: the population top-$k$ eigenspace is what a consistent estimator converges to. The literature makes a qualification the project should state: under data-adaptive rank selection, the effective rank grows with sample size because the signal singular values scale like $\sqrt m$ (Bunea, She and Wegkamp 2011, Theorem 2 and Corollary 4). The weak relevant latent is then eventually included, after the nuisance. The claim is therefore about the budget, not about predictive objectives in general.

**Claim 5 (better predictive performance can coincide with worse downstream representation quality).** Not addressed directly in this area. The closest material is that RRR optimises prediction of the chosen response, and Jolliffe's and Cook's examples where variance-ranked (or, by analogy, prediction-ranked) components are useless for a different response. That makes the claim straightforward rather than open.

**Claim 6 (multi-horizon prediction can fail to resolve nuisance competition).** The multi-horizon objective itself is established (Lam, Yao and Bathia 2011; Lam and Yao 2012; Chang, Guo and Yao 2018). The failure follows from the termwise-dominance observation in section (a), which I derived and did not find stated. If the nuisance wins at every horizon, it wins for every non-negative horizon weighting. The Lam–Yao simulation remark about noise accumulation is related empirical support.

**Claim 7 (noisy nuisance proxies can improve recovery).** Partial RRR with a measured nuisance is classical (Anderson 1951; Reinsel and Velu, Chapter 3.1; Johansen 1988; Hansen 2002, Theorem 1). The two-step "remove strong factors, then re-estimate" of Lam and Yao and of Peña and Poncela is a closely related idea that removes *estimated* nuisance directions instead of a measured proxy. That a noisy proxy gives partial but not complete removal is the residual-confounding literature (Ogburn and VanderWeele 2012; Fewell et al. 2007).

My own derivation for the project's model, not found in the sources, runs as follows. Let the nuisance $s_t$ be AR(1) with variance $\sigma^2$ and lag-1 autocorrelation $\rho$. Let the proxy be $w_t = s_t + u_t$, where $u_t$ is white with variance $\tau^2$. Write the reliability as $R = \sigma^2/(\sigma^2+\tau^2)$. Residualise $x_t$ on the contemporaneous proxy $w_t$, and $x_{t+h}$ on $w_{t+h}$. The residual nuisance $e_t = s_t - Rw_t$ then has variance $\sigma^2(1-R)$ and lag-$h$ autocovariance $\sigma^2\rho^h(1-R)^2$. Its RRR eigenvalue therefore falls from

$$\frac{(\sigma^2\rho^h)^2}{\sigma^2+\sigma_\varepsilon^2+\lambda} \quad\text{to}\quad \frac{(\sigma^2\rho^h)^2(1-R)^4}{\sigma^2(1-R)+\sigma_\varepsilon^2+\lambda}.$$

The numerator shrinks as the fourth power of the unreliability, so even a modest-reliability proxy can reverse the ordering. By contrast, CCA whitening does not reduce a slow nuisance's canonical correlation, because that correlation is driven by $\rho^h$ and signal-to-noise, not by variance.

If the project instead regresses both $x_t$ and $x_{t+h}$ on the same proxy $w_t$, the algebra changes. That case should be redone.

**Claim 8 (diversity across environments can improve relevant-latent recovery).** Not touched by this area.

**Claim 9 (identifiability and recoverability are distinct obstacles).** The area supports the distinction implicitly. In Lam–Yao and Chang–Guo–Yao, the loading space is identifiable (the nonzero eigenspace of $M$; distinct eigenvalues across blocks), yet weak factors can be unrecoverable at a given $n$ and $p$ (Onatski's threshold; Lam–Yao's ratio estimator). Envelope theory similarly separates the definition of the target subspace from the efficiency of estimating it, with shared eigenvalues as the degenerate case. No source I read uses the identifiability/recoverability vocabulary, or splits recoverability into population selection versus estimation as the project does.

**Claim 10 (weak computational signals can be overlooked by predictive population-subspace methods).** In this area it is a direct consequence of claims 1 and 2. The supervised-PCA literature (Bair et al. 2006) is the statistics precedent for "the unsupervised or predictive subspace misses the outcome-relevant direction; use the outcome to screen". What remains open is the neuroscience framing and quantitative estimates for real recordings, which this area cannot supply.

---

## (d) Open problems and gaps

1. **Allocation under a rank budget when components are material but not of interest.** Factor-model theory treats $r$ as the true number of factors. RRR theory treats rank as something to estimate. Neither studies the regime $k < $ (number of predictable components), where the scientist cares about a component ranked below $k$. A useful question: for multi-horizon ridge-RRR under a linear-Gaussian latent model, characterise the set of horizon weights $w_h \ge 0$ and ridge values $\lambda$ for which a given latent enters the top $k$. Is that set empty exactly when termwise dominance holds?

2. **Ridge as an interpolation between RRR and the Lam–Yao estimator.** The map from $\lambda$ to the top-$k$ eigenspace of $C(h)^\top C_\lambda^{-1}C(h)$ runs from input-whitened RRR at $\lambda = 0$ to the cross-covariance SVD as $\lambda\to\infty$.

   In the isotropic orthogonal-loading model the question has a one-line answer (my derivation). The ratio of a nuisance latent's eigenvalue to a relevant latent's eigenvalue is

   $$\frac{(\sigma_n^2\rho_n^h)^2}{(\sigma_r^2\rho_r^h)^2}\cdot\frac{\sigma_r^2+\sigma_\varepsilon^2+\lambda}{\sigma_n^2+\sigma_\varepsilon^2+\lambda}.$$

   When $\sigma_n^2 > \sigma_r^2$, the second factor is below 1 and increases monotonically to 1 as $\lambda$ grows. Ridge can therefore only shift the competition toward the higher-variance latent, so in this model ridge tuning is never a remedy for a high-variance nuisance.

   The open question is whether this monotonicity survives non-orthogonal loadings and anisotropic or correlated noise. Neuronal data plausibly have both.

3. **Finite-sample weak-latent recovery for lagged ridge-RRR.** Onatski and Freyaldenhoven give phase transitions and rates for PCA, and Lam–Yao for unwhitened lag products. I found no analogue for whitened or ridge-regularised lagged RRR. In particular, does a strong slow nuisance raise the detection threshold for a weak latent, as the $n^{\alpha_1/4-\alpha_k/2}$ term does in Freyaldenhoven (2022, Theorem 2)?

4. **Proxy residualisation versus estimated-factor removal.** Lam and Yao's two-step procedure removes the *estimated* top factor. The project removes a *measured noisy proxy*. These have different failure modes: estimation error in $\hat A_1$ versus reliability of $w$. A question: in the AR(1) latent model, which removes more nuisance eigenvalue at a given sample size, and can they be combined (for example, proxy-guided rotation of the first-step factor)?

5. **The tie and near-tie regime.** Chang, Guo and Yao (2018, Proposition 1) need distinct eigenvalues across blocks. Cook (2007) shows PCA "will fail" at equality. Near ties, the population encoder is ill-conditioned and sample encoders rotate arbitrarily within the near-degenerate space. Quantifying how near a tie the block prior is to the nuisance or to other components, for each objective, is a concrete empirical question.

6. **A gap in my verification.** I could not read the Reinsel–Velu chapter text. Confirming the precise theorem and page for the general-$\Gamma$ result, and whether the book remarks on the ordering of components (for example a rank-trace discussion), would close it.

---

## (e) Terminology map

The project's terms and this area's names for the same concepts are given in the table below. The text after the table notes where the correspondence is inexact.

| Project term | Name(s) in this literature |
|---|---|
| Encoder (input-side subspace) | Predictor-side coefficient factor $B$; "relevant factors" (Helland); canonical directions of $X$; PFC directions (Cook) |
| Output-side subspace | Response-side factor $A$; redundancy components; factor loading space (Lam–Yao) |
| RRR with identity output weighting | Redundancy analysis; principal components of instrumental variables; least-squares RRR |
| Whitened version | CCA; ML-RRR (Gaussian, $\Gamma$ = inverse error covariance); Box–Tiao canonical analysis (at lag 1) |
| Multi-horizon objective | Sum of lagged autocovariance products, $M$ or $L$ (Lam–Yao); $W_y$ (Chang–Guo–Yao, whitened) |
| Nuisance (slow drift or state) | Strong factor; serially correlated idiosyncratic component (Lam–Yao); immaterial variation (envelopes, but only if not predictive of the response); confounder (epidemiology) |
| Relevant but weak latent | Weak factor; weakly influential factor (Onatski); local factor (Freyaldenhoven); low-variance predictive component (Jolliffe); material part in small eigenvalues (envelopes) |
| Nuisance-residualised RRR | Partial or partially reduced-rank RRR; Anderson's model with two sets of regressors; concentrating out (Johansen); covariance adjustment |
| Removing estimated nuisance then refitting | Two-step estimation (Lam–Yao; Peña–Poncela) |
| Recoverability, population part | Eigenvalue ordering or reversal (Cook 2007; Bair et al. 2006) |
| Recoverability, estimation part | Effective rank (Bunea–She–Wegkamp); phase transition or inconsistency (Onatski); estimability threshold (Freyaldenhoven) |
| Identifiability of the subspace | Factor loading space identified as the nonzero eigenspace (Lam–Yao); distinct eigenvalues across blocks (Chang–Guo–Yao); envelope uniqueness |
| Noisy nuisance proxy | Mismeasured or misclassified confounder; residual confounding; partial control |

The match between the project's "nuisance" and the envelope literature's "immaterial variation" is only partial. Immaterial variation, by definition, carries no information about the regression response. The project's slow nuisance *does* predict the future activity, so in envelope terms it is material to the predictive regression and immaterial only to the scientific question. Keeping that asymmetry explicit is probably the clearest way to state what is new.
