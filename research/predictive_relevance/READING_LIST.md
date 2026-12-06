# Reading list

Written 2026-12-07 for you personally. It is ordered by what to read first, not by importance in the field. Each
entry says what to learn from it and why it matters for the directions in `RESEARCH_DIRECTIONS.md`. Full references
with DOIs are in `references.bib`; reading-level notes and section pointers are in `lit_notes/`. Where an agent could
not read a source, the entry says so, and you should read it yourself before citing it.

## Part 1. Essential, this week (about 10–14 hours)

These eight readings tell you what is already known, so that you do not spend months rediscovering it.

1. **Sani, Abbaspourazad, Wong, Pesaran and Shanechi (2021), "Modeling behaviorally relevant neural dynamics enabled
   by preferential subspace identification", *Nature Neuroscience* 24, 140–149.**
   - *Why:* the single closest precedent. Its unsupervised baseline is your objective with past and future windows.
   - *What to learn:* how they set up the simulations, what they claim about why standard subspace identification
     misses behaviourally relevant dynamics, whether they give any analytic argument, and how they choose the horizon.
   - *Note:* no agent could read the main text (closed access). Read the Methods "numerical simulations" section and
     Supplementary Fig. 1 yourself. Then skim DPAD (Sani, Pesaran and Shanechi 2024, *Nature Neuroscience*) for the
     clearest statements ("behaviorally relevant dynamics can be missed or confounded unless they are prioritized").
2. **Van Overschee and De Moor (1995), "A unifying theorem for three subspace system identification algorithms",
   *Automatica* 31, 1853–1864.**
   - *Why:* it shows that the "objective-specific competition" in your simulations is order-reduction bias in system
     identification.
   - *What to learn:* the weighted projection of future on past; Section 4.4 (all weightings give the same state space
     at the true order; under reduction the weighting decides what survives); Section 5 (weighting as frequency
     weighting).
3. **Chechik, Globerson, Tishby and Weiss (2005), "Information bottleneck for Gaussian variables", *JMLR* 6, 165–188.**
   - *Why:* your CCA recovery rule is a corollary of its Theorem 3.1. Each dimension enters at a critical trade-off
     value, one over its canonical correlation squared.
   - *What to learn:* Theorem 3.1 and Sections 7–8; then Section 7.3 on irrelevant structure in the target.
4. **Husic and Noé (2019), "Deflation reveals dynamical structure in nondominant reaction coordinates", *J. Chem. Phys.***
   with **Scherer et al. (2019)** (Section IV).
   - *Why:* the molecular-kinetics version of your problem. Lagged CCA (TICA/VAMP) picks slow artefacts over the
     process of interest; deflation recovers it; and a higher VAMP-2 score gave a worse model (your claim 5).
   - *What to learn:* the explicit "slow modes are not the modes of interest" discussion and the deflation remedy.
5. **Franzius, Wilbert and Wiskott (2011), "Invariant object recognition and pose estimation with slow feature analysis", *Neural Computation* 23, Section 3.3.3.**
   - *Why:* the slow-feature-analysis statement of the circadian-rhythm problem, which is your session-time mode. Ten
     minutes.
6. **Lam and Yao (2012), "Factor modeling for high-dimensional time series: inference for the number of factors",
   *Annals of Statistics* 40, 694–726**, with **Lam, Yao and Bathia (2011), *Biometrika*.**
   - *Why:* they use the sum over lags of each lagged autocovariance times its transpose, your unwhitened multi-horizon objective. They note it counts any
     serially correlated component as a factor, and they prove a two-step "remove strong factors first" procedure helps
     weak ones.
   - *What to learn:* the set-up (Sections 1–2), Theorem 4 and Remark 4, and the two-step procedure.
7. **Misra et al. (2024, ICLR), Theorem 3 and Appendix B.3; then Efroni et al. (2022, ICLR) Appendix A, and Tang et al.
   (2023, ICML) Theorem 6.**
   - *Why:* the RL literature's formal version of your thesis. Action-free observation data cannot identify the
     decision-relevant factor. Self-predictive learning without reward keeps the most persistent eigenvectors.
   - *What to learn:* the construction, and exactly what actions buy.
8. **Xue et al. (2023, ICML), Theorem 5.1, and Robinson et al. (2021, NeurIPS), Proposition 1 and Figure 2.**
   - *Why:* the contrastive-learning versions. A linear encoder learns a feature only if its variance is in the top p;
     lower self-supervised loss can mean worse downstream error.
   - *What to learn:* how the ML community states and proves the budget effect, which you would cite in an ML paper.

## Part 2. For the most promising directions (next one to two months)

### For Direction 1, recoverability certificates

- **Paul (2007), *Statistica Sinica*, Theorems 4–5**, and **Benaych-Georges and Nadakuditi (2011), *Advances in
  Mathematics*, Section 3.2.** The BBP threshold and eigenvector-overlap formulas: how to turn "is the latent in the
  top k?" into a finite-sample detectability statement.
- **Bao, Hu, Pan and Zhou (2019), *Annals of Statistics*, Section 1 and Theorem 1.8.** The CCA detection threshold.
- **Findling et al. (2025), *Nature*, "Brain-wide representations of prior information in mouse decision-making"**, and
  the **IBL brain-wide map (2025)**: methods on pseudo-sessions and the "absence of evidence" statement. Your
  certificates would be applied to these regions.
- **Harris (2020), "Nonsense correlations in neuroscience" (bioRxiv).** The statistical reason pseudo-session nulls are
  needed; it underlies every inference on slow variables. Only its abstract was read here.
- **Brillinger, *Time Series: Data Analysis and Theory*, Chapter 9, "Principal Components in the Frequency Domain"** (SIAM Classics 2001
  reprint), with **Hörmann et al. (2015)** for the modern treatment. The tool for the frequency-domain dominance check.
- **Jolliffe (1982), "A note on the use of principal components in regression", *Applied Statistics*,** and **Cook
  (2007), "Fisher Lecture: dimension reduction in regression", *Statistical Science*, Section 6.1.** The classical
  statements that variance-ranked components can miss the relevant direction. Useful for framing and citations.

### For Direction 2, non-ergodic nuisances

- **Phillips (1986), "Understanding spurious regressions in econometrics", *J. Econometrics*.** How functional limit
  theorems for random walks give non-degenerate limits of sample statistics, the core technique.
- **Granger and Newbold (1974)** and **Yule (1926)**: the history, short.
- **Antognini and Sohl-Dickstein (2018, NeurIPS), "PCA of high dimensional random walks with comparison to neural
  network training",** and **Shinn (2023, PNAS), "Phantom oscillations in principal component analysis".** What
  dimension reduction does to drifting data; the one-over-k-squared spectrum of a demeaned random walk.
- **Johansen (1988)** on cointegration, or the relevant chapter of a cointegration textbook. This is reduced-rank
  regression with nonstationary components and the closest existing theory. Read it to check whether Direction 2's
  population results are already known to econometricians.
- **von Bünau, Meinecke, Király and Müller (2009), *Physical Review Letters*, "Finding stationary subspaces in
  multivariate time series".** Using nonstationarity across epochs to find and remove a drifting subspace.
- **Bykhovskaya and Gorin (2022), "Cointegration in large VARs", *Annals of Statistics***: random-matrix tools for reduced-rank regression
  with unit roots.

### For Direction 3, finite-sample theory (only if you choose it)

- **Li, Wang and Yao (2017), *Annals of Statistics*, "Identifying the number of factors from singular values of a large
  sample auto-covariance matrix".** The nearest existing result for lagged objectives.
- **Bykhovskaya and Gorin (arXiv 2306.16393), Sections 2–3 and the conclusion,** where the time-series case is named as
  open.
- **Tieplova and Loubaton (2021, arXiv 2110.11627).** Past–future CCA in high dimension. Check whether it already
  contains eigenvector results; the agent read only the abstract and introduction.
- **Cai and Zhang (2018), *Annals of Statistics*, Theorems 1–4 and 7.** Non-asymptotic singular-subspace bounds,
  including CCA with estimated whitening.

## Part 3. Longer-term mathematical preparation

These are textbooks and courses, ordered by how directly they serve the directions above.

1. **Stochastic realization and subspace identification:** Lindquist and Picci, *Linear Stochastic Systems* (Springer
   2015), chapters on the predictor space, splitting subspaces and stochastic balancing; or Katayama, *Subspace Methods
   for System Identification* (Springer 2005), which is more applied. This is the right mathematical home for
   "predictive subspaces of a latent dynamical system".
2. **Multivariate reduced-rank regression:** Reinsel and Velu, *Multivariate Reduced-Rank Regression* (Springer; Theorem
   2.2 and the chapter on Anderson's model with two sets of regressors). The agents could not access it.
3. **High-dimensional probability and random matrices:** Vershynin, *High-Dimensional Probability* (concentration,
   covariance estimation); then Bai and Silverstein, *Spectral Analysis of Large Dimensional Random Matrices*, or
   Couillet and Liao, *Random Matrix Methods for Machine Learning* (Stieltjes transforms, spiked models), which is more
   accessible. Needed for Direction 3 and for finite-sample parts of 1 and 2.
4. **Time-series spectral theory:** Brockwell and Davis, *Time Series: Theory and Methods* (spectral representation,
   Bartlett's formula); Brillinger for multivariate frequency-domain methods.
5. **Brownian motion and functional limit theorems:** a chapter-level treatment (for example Billingsley, *Convergence
   of Probability Measures*, on Donsker's theorem; or Phillips's survey papers) for Direction 2.
6. **Matrix perturbation:** Stewart and Sun, *Matrix Perturbation Theory*, for Davis–Kahan, Wedin and secular equations.
7. **Identifiability and causal representation learning,** for context: Locatello et al. (2019); Hyvärinen, Sasaki and
   Turner (2019); Khemakhem et al. (2020); a recent survey of causal representation learning. This literature is where
   an ML audience will place any "relevance versus predictability" claim.

## What to skip

- General surveys of self-supervised learning and world models. The relevant theorems are the few listed above.
- The full bisimulation-metric literature. Li, Walsh and Littman (2006) plus the exogenous-noise papers are enough to
  see that the RL problem is understood.
- Nonlinear latent-dynamics models (LFADS and its successors) unless you pursue A42-style questions. They do not change
  the budget analysis.
