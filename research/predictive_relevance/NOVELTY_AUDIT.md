# Novelty audit: the ten candidate claims, and the project's own results

Written 2026-12-07. For each candidate claim, this audit names the closest existing work, says what that work
establishes and how its assumptions compare, and gives a verdict. The sources and their reading levels are in
`LITERATURE_REVIEW.md` and `lit_notes/`; the mathematics is in `MATHEMATICAL_FRAMEWORK.md`.

## Verdict categories

The verdicts use five categories, applied conservatively.

- **Established**: stated, proved or demonstrated in published work, possibly in other vocabulary.
- **Straightforward**: not found stated, but follows in a few lines from established results. A competent reviewer
  would call it obvious.
- **Potentially original**: not found, and not immediate, but plausibly in work the searches missed.
- **Apparently original within the reviewed literature**: not found after targeted searches of the relevant areas, and
  not immediate.
- **Unresolved**: the claim's truth or its novelty could not be settled.

Absence from seven literature searches is weak evidence. Several areas have closed-access core sources that were not
read (PSID's main text, Reinsel and Velu's monograph, Creutzig et al. 2009, Anderson 1951 and Izenman 1975 in full).

## Summary table

| # | Claim (short) | Closest existing work | Verdict |
|---|---|---|---|
| 1 | Predictive objectives favour predictable, not task-relevant, structure | Shalizi–Crutchfield 2001; Lam–Yao 2012; Franzius et al. 2011; PSID 2021; RL exogenous-noise literature | Established |
| 2 | Strong slow nuisances dominate weak relevant variables | Molecular kinetics (Husic–Noé 2019; McGibbon et al. 2017); Franzius et al. 2011; weak-factor theory; Xue et al. 2023 | Established (the "slow" case explicitly in kinetics and SFA) |
| 3 | Changing the horizon does not guarantee recovery | Husic–Pande 2017; frequency weighting in SID; the CPC claim it refutes | Straightforward; the empirical neural instance is new |
| 4 | More data cannot fix a population-objective limitation | Van Overschee–De Moor 1995 (order-reduction bias); IPSID 2024; consistency under misspecification | Established (with a qualification for adaptive rank) |
| 5 | Better prediction can coincide with worse downstream representation | Robinson et al. 2021; Scherer et al. 2019; Grimm et al. 2020; Tschannen et al. 2020 | Established |
| 6 | Multi-horizon prediction can fail to resolve competition | Lam–Yao multi-lag objective; SID stacked futures; PSID's baseline uses stacked horizons | Straightforward; the exact rescue condition is elementary |
| 7 | Noisy nuisance proxies can improve recovery | Anderson 1951 partial RRR; Lam–Yao two-step; Chechik–Tishby 2002; residual-confounding literature | Established in principle; the quantitative lag-structured version is straightforward but unpublished |
| 8 | Diversity across environments can improve recovery | Rosenfeld et al. 2021; ICP; auxiliary-variable identifiability; stationary subspace analysis | Established in general; the linear budgeted predictive version is straightforward |
| 9 | Identifiability and recoverability are distinct | Raue et al. 2009; SID bias/variance split; second-order BSS; iVAE | Established in substance; the three-level naming is a synthesis |
| 10 | Weak computational signals can be overlooked by predictive neural subspace methods | PSID 2021; DPAD 2024; TNDM 2021; Semedo et al. 2019 | Established in neuroscience (as a premise backed by simulation) |

None of the ten candidate claims, as stated, is an original contribution. The rest of this document explains each
verdict and then audits the project's own derived results, where a few items survive.

## Claim-by-claim

### Claim 1: predictive objectives favour statistically predictable structure, not necessarily task-relevant structure

**Closest work.**

- Shalizi and Crutchfield (2001, Appendix G.2) define the minimal sufficient statistic for prediction and note that
  optimal behaviour need not use it.
- Lam and Yao (2012, p. 3) say their predictability criterion counts any serially correlated idiosyncratic component.
- Franzius, Wilbert and Wiskott (2011) say the slowest features need not be interesting.
- In RL, Zhang et al. (2021) and the exogenous-noise literature make this the starting premise. Misra et al. (2024,
  Theorem 3) prove non-identifiability of the decision-relevant factor from action-free observations.
- In neuroscience, it is the motivation of PSID, DPAD and TNDM.

**Assumptions.** Each source's setting differs: discrete processes, factor models, nonlinear SFA, MDPs, linear
state-space models of neural data. The claim is general across them.

**Verdict: Established.** It is close to definitional: an objective defined without reference to a task cannot
privilege the task (Framework Proposition 10.1).

### Claim 2: strong slow nuisance variables can dominate weak relevant variables

**Closest work.**

- **Molecular kinetics** has explicit slow artefacts dominating TICA coordinates: villin's misfolded state, a rare
  residue contraction in alpha-3D, proline isomerisation slower than folding (Husic and Noé 2019; McGibbon, Husic and
  Pande 2017; Scherer et al. 2019).
- **Slow feature analysis:** the circadian-rhythm example (Franzius et al. 2011).
- **Factor models:** weak factors masked by strong ones (Lam and Yao 2012, Theorem 4; Onatski 2012; Freyaldenhoven
  2022).
- **PCA regression:** Jolliffe (1982) and Cook (2007) give the population version for regression. Jolliffe's
  cloud-base example has a large shared temperature mode masking a small humidity contrast.
- **Contrastive learning:** Xue et al. (2023, Theorem 5.1).

**Verdict: Established**, including the specifically *slow* form.

### Claim 3: changing prediction horizons does not guarantee recovery

**Closest work.**

- Husic and Pande (2017) argue the lag must be fixed in advance by the timescale of interest.
- Noé and Clementi (2015) show lag reweights processes by their timescales.
- Subspace identification treats horizon weighting as low-pass frequency weighting (Van Overschee and De Moor 1995,
  Section 5), so long horizons keep slow poles.
- CPC (van den Oord et al. 2018) claims the opposite: long horizons isolate interesting slow features.

**What the project adds.** An exact crossover formula, and the condition under which no crossover exists: the
relevant latent is faster and weaker (Framework §3.3). There is also an exact geometric characterisation of exclusion
at all horizons (Framework §3.4). Both are elementary.

**Verdict: Straightforward.** The empirical demonstration in neural data, a slower nuisance defeating the prior at
every horizon, is new as a documented case, but not as a phenomenon.

### Claim 4: increasing dataset size cannot resolve a population-objective limitation

**Closest work.**

- Van Overschee and De Moor (1995, Section 4.4) separate the order-reduction "bias error", present with infinite
  data, from finite-sample variance.
- IPSID (Vahidi et al. 2024) shows that with one million samples the unsupervised model still needs the full state dimension.
- In general, consistency under misspecification (White 1982; see note 07) means estimators converge to the
  population optimum of their own objective.

**Qualification.** The claim holds for a fixed representation budget. Under data-adaptive rank selection (Bunea, She
and Wegkamp 2011), the selected rank grows with $N$ and the weak latent eventually enters, after the stronger
components.

**Verdict: Established** (and logically immediate for a fixed budget).

### Claim 5: improving predictive performance can coincide with worse downstream representation quality

**Closest work.**

- Robinson et al. (2021, Figure 2): lower contrastive loss, higher downstream error.
- Scherer et al. (2019): the feature set with the highest VAMP-2 score gave the less useful kinetic model.
- Grimm et al. (2020, Proposition 6): rank-constrained maximum likelihood misallocates capacity relative to value
  equivalence.
- Tschannen et al. (2020): mutual-information maximisation does not explain representation quality.
- The learning-curve literature documents "dipping" (Loog and Duin 2012; Viering and Loog 2023).

**Verdict: Established.**

### Claim 6: multi-horizon prediction can fail to resolve nuisance competition

**Closest work.**

- Lam, Yao and Bathia (2011) and Lam and Yao (2012) define the multi-lag objective, the sum over lags of each lagged autocovariance times its transpose.
- Subspace identification stacks horizons by construction. PSID's unsupervised baseline uses stacked horizons and still
  misses relevant dynamics.

**What the project adds.** Two things, both elementary but worth stating precisely:

- an exact Gordan-type condition (Framework §6.2) under which aggregation *rescues* a latent that no single horizon
  selects, namely when different nuisances dominate different horizons;
- the observation that at matched capacity neither shared nor separate horizon-specific encoders dominate (Framework
  §6.3).

A38's demonstration found the rescue case.

**Verdict: Straightforward.** The failure is implicit in established work, and the rescue condition follows from
convex duality. The non-commuting case is open (Framework §6.3), but it is not obviously worth a paper.

### Claim 7: noisy nuisance proxies can improve recovery

**Closest work.**

- Partial RRR with measured covariates (Anderson 1951; Reinsel and Velu Section 3.1; Johansen 1988; Hansen 2002).
- Inputs in N4SID and CVA (partial CVA conditioned on future inputs).
- Estimated-factor deflation (Lam and Yao; Peña and Poncela 2006; Husic and Noé 2019).
- The information bottleneck with side information (Chechik and Tishby 2002).
- Residual confounding from a mismeasured confounder (Ogburn and VanderWeele 2012; Fewell et al. 2007).

**What the project adds.** Exact formulas with lag structure (Framework §7.4): same-time residualisation shrinks the
nuisance's lagged covariance by $(1-r^2)^2$; partial RRR given the current proxy shrinks it by $(1-r^2)$. Further:

- temporal smoothing of a proxy for a slow nuisance raises its effective reliability dramatically, from 0.5 to 0.97
  in the A35 setting;
- contamination by the relevant latent has a help-or-harm boundary;
- these closed forms reproduce A40's exact boundaries to two decimals.

The multivariate-statistics agent derived the same $(1-r^2)^2$ factor independently. The system-identification area
calls the noisy-proxy (errors-in-variables) version open in its literature.

**Verdict: Established in principle; the lag-structured quantitative version is straightforward and apparently
unpublished.** The comparison "proxy beats whitening" is not a comparison of objectives: the proxy adds information
(Framework §7.4).

### Claim 8: diversity across environments can improve relevant-latent recovery

**Closest work.**

- Rosenfeld, Ravikumar and Risteski (2021, Theorem 5.1): the IRM optimum needs more environments than spurious
  dimensions, regardless of sample size.
- Invariant causal prediction (Peters et al. 2016).
- Auxiliary-variable identifiability (Hyvärinen, Sasaki and Turner 2019; Khemakhem et al. 2020; Kong et al. 2022).
- Stationary subspace analysis (von Bünau et al. 2009; note 07).
- Common principal components across groups (Flury 1984).

In the linear budgeted predictive setting, pooled covariances coherently average a shared relevant latent while
diluting environment-specific nuisance directions, which A43's specification itself calls "a known consequence of
summing covariance matrices". Framework §8.1 adds a twist: for random-walk nuisances, pooling can help or hurt
depending on whether the mean nuisance variance is below the recovery threshold.

**Verdict: Established in general; straightforward in the project's linear form.** The non-ergodic version is
discussed below.

### Claim 9: identifiability and recoverability constitute distinct obstacles

**Closest work.**

- Structural versus practical identifiability (Raue et al. 2009).
- Order-reduction bias versus finite-sample variance in subspace identification.
- Identifiability (iVAE, Theorem 1) versus estimator consistency (Theorem 4).
- Second-order blind source separation: the relevant latent in the project's simulations is identifiable even when
  not selected.
- Locatello et al. (2019) separate inductive biases on model and data.

No source names the three levels (identifiability, population selection, finite-sample estimation) together.

**Verdict: Established in substance; the naming is a useful synthesis, not a contribution.**

### Claim 10: weak computational signals can be overlooked by predictive neural population subspace methods

**Closest work.**

- PSID (Sani et al. 2021); main text unread, algorithm verified from code. Its unsupervised baseline is, in
  population terms, the project's objective with windows.
- DPAD (2024): "behaviorally relevant dynamics can be missed or confounded unless they are prioritized".
- TNDM (2021), Cunningham and Yu (2014) and Humphries (2021) say the same conceptually.
- Semedo et al. (2019) give real-data evidence that predictive dimensions are not the dominant ones.

**Verdict: Established** as a premise backed by simulation and data. What is *not* established is an analytic
account, the slower-nuisance case, latents defined by a task model rather than measured, and certification of absence.

## The project's own derived results

| Result (Framework section) | Closest work | Verdict |
|---|---|---|
| RRR/CCA population solution; encoder vs output vs whitened coordinates (§2) | Izenman; Reinsel–Velu; Mukherjee–Zhu | Established |
| Factorisation of per-latent eigenvalues into variance, decodability and persistence (§3.1) | Chechik et al. 2005 for CCA; Cook 2007 for PCA | Straightforward; a clear presentation device |
| Whitening helps a weaker latent but cannot change persistence ordering (§3.2) | Implicit in CCA/TICA literature | Straightforward |
| Crossover horizons; no-crossover condition; hull characterisation (§3.3–3.4) | Lag reweighting in kinetics | Straightforward |
| Dominance proposition (§3.5) | — | Straightforward |
| Isolated latent eigenvalue (persistence squared times variance times decodability); A29 correction (§4.1, 4.3) | Rank-one perturbation algebra | Straightforward; a practical error in the project, not a contribution |
| Full-rank sufficiency (§5.1) | SID unifying theorem (same subspace at true order) | Established (single-bin form is straightforward) |
| Gordan criterion for multi-horizon rescue (§6.2) | — | Straightforward |
| Spectral selectability boundary for prefiltered second-order methods (§7.3) | Wiener filtering; Enns frequency weighting; BSS identifiability | Straightforward in content; apparently original as a stated selection criterion |
| Proxy formulas with lag structure; smoothing gain; contamination trade-off (§7.4) | Partial RRR; residual confounding | Straightforward; apparently unpublished |
| Non-concentration of random-walk windowed variance and the estimand mismatch (§8.1) | Brownian-motion functionals; nonsense correlations; PCA of random walks (note 07) | Straightforward in content; the consequence for predictive representation learning is apparently original within the reviewed literature |
| Closed-form per-window recovery probability; longer sessions lower it; pooling helps or hurts (§8.1) | — | Apparently original within the reviewed literature (but small) |
| Entry rank under drifting loadings scaling as the square root of the variance ratio (§8.2) | PCA of high-dimensional random walks (note 07) | Established for PCA; Conjecture for lagged RRR |
| Finite-sample BBP-type threshold for ridge-whitened lagged RRR (§9.5) | Li–Wang–Yao 2017; Bao et al. 2019; Bykhovskaya–Gorin; Tieplova–Loubaton 2021 | Unresolved; apparently open, with a named gap |
| Variance-ranked p/N bias as a dipping mechanism (§9.1) | Li–Wang–Yao outliers; dipping literature | Potentially original at the eigenvector level; derived by an agent and checked once |
| Relevance not a functional of the observation process (§10.1) | Locatello et al. 2019; Misra et al. 2024 | Established in form |

## What survives

After removing established and straightforward material, four things remain.

1. **An empirical case study.** A weak, task-model-defined cognitive latent (the block prior) loses to a slower,
   stronger session-scale mode in predictive population subspaces, with quantitative accounting of why (variance
   share, decodability, persistence) and of what each remedy can and cannot do. This is a solid computational
   neuroscience *methods* contribution. Its novelty lies in the setting and the care, not the mathematics.
2. **Non-ergodic nuisances.** When the nuisance is random-walk-like, the population target of a predictive objective
   is itself random and depends on session length. This makes "more data" in the form of longer sessions harmful in a
   way unrelated to estimation error, and makes the value of pooling or diversity across sessions threshold-dependent.
   The ingredients are classical; the application to representation learning appears new. Its mathematical depth is
   moderate.
3. **Finite-sample theory for ridge-whitened, lagged, multi-horizon objectives with temporally dependent latents.**
   This is a genuine open problem with a precisely identified gap in random matrix theory. It is a real theorem-level
   contribution if solved, but it is technical, and its relevance to the neuroscience question is indirect.
4. **Recoverability certificates for neural subspace methods.** A principled way to say "this method could (or could
   not) have found a latent of this size and timescale in this recording", using the recording's own covariances. No
   precedent was found. Its value is methodological, not theoretical.

`RESEARCH_DIRECTIONS.md` develops these and ranks them.
