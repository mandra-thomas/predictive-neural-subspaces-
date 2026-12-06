# Research directions after the novelty audit

Written 2026-12-07. Each direction is assessed on eight criteria: apparent novelty, mathematical depth, scientific
significance, tractability, applicability beyond the IBL data, relationship to existing evidence, expected effort, and
publication relevance. I give reasons rather than scores. The directions are ordered by my overall recommendation, and
the ordering depends on what you want the next months to produce, so Section 9 restates it under different goals.

Cross-references: "Framework §n" is `MATHEMATICAL_FRAMEWORK.md`; "Review §n" is `LITERATURE_REVIEW.md`; "Audit" is
`NOVELTY_AUDIT.md`.

---

## Direction 1. Recoverability certificates for unsupervised neural population methods

**Research question.** Given a recording, an unsupervised method (PCA, lagged RRR or CCA at horizon $h$, multi-horizon,
or a history-window variant) and a hypothesised latent with a known temporal structure (for example the block prior,
whose autocorrelation the task model fixes), what is the smallest embedding strength (variance share, or single-bin
decodability) at which the method would have recovered the latent from *this* recording? Is the observed strength of
the real latent above or below that bound?

**What existing work establishes.**

- The neuroscience field acknowledges that absence of evidence is not evidence of absence (IBL brain-wide map 2025).
- Supervised remedies exist (PSID, DPAD, TNDM, CEBRA).
- Planting synthetic signals for power analysis is a generic technique.
- Spiked-model theory gives finite-sample thresholds for i.i.d. models (Review §6).

**What remains unresolved.**

- No method certifies non-recovery for subspace methods using the recording's own covariance structure.
- Nobody separates the population-objective bound (would the method's population optimum include the latent?) from
  the finite-sample bound (would it be estimated from the effective number of samples?).
- A29's attempt at the population bound used a margin with a missing factor (Framework §4.3). The correct isolated
  eigenvalue is persistence squared times variance times decodability, and the exact version is a rank-four perturbation computation (Framework §4.2).

**Why it matters.** Many neural-data papers report that a latent subspace from an unsupervised or predictive method
"contains" or "does not contain" a task variable. A certificate turns the negative case into a quantitative statement
about the method, not the brain. It is the honest form of the project's own P2 result.

**Assumptions needed.**

- Linear second-order structure (the certificate is exact for linear methods).
- A planted latent independent of the background.
- Second-order stationarity within a window, or explicit per-window treatment.
- For the finite-sample part, a BBP-type approximation or a resampling procedure valid under temporal dependence.

**Tools.**

- Low-rank perturbation (secular equations).
- Population planting into estimated covariances.
- Frequency-domain PCA (Brillinger) for the spectral dominance check (Framework §7.3).
- Spiked-model thresholds and block-bootstrap or planted-signal simulation for the finite-sample bound.

**Kind of contribution.** Methodological, with simple supporting theory. A software tool plus a brain-wide
application would be the meaningful unit. A useful product would be a "discoverability map" across IBL regions:
for each region and method, the minimal detectable prior strength next to the region's actual decodable prior signal
(which Findling et al. 2025 measured).

**Foundation in the project.**

- The registered pipeline and the variance-budget idea.
- A29's per-session covariances.
- A41 part 2, which is the refit-based planting version.
- The pseudo-session machinery.
- The corrected margin script (`code/a29_corrected_margin.py`).

**Next steps.**

- *Derivation:* the exact population entry strength via planting into each session's zero-lag and lag-L covariances; compare with
  the isolated-eigenvalue approximation; add a finite-sample correction.
- *Experiments:* apply to the 16 MOs sessions (cheap, minutes); compare with A41 part 2 (refit planting) to measure
  the finite-sample gap; then extend to IBL brain-wide regions where Findling et al. found prior signals.

**Reasons it could fail or be uninteresting.**

- Reviewers may see it as a power analysis with extra steps.
- The certificate is exact only for linear methods, while popular methods (LFADS, CEBRA) are nonlinear; extending it
  to them needs planting plus refitting, which is expensive and loses the population/finite-sample split.
- If every task variable is far below every method's bound, as the prior likely is, the map is uniformly negative and
  less interesting.

**Assessment.**

- *Novelty:* moderate; no direct precedent found, but the ingredients are standard.
- *Depth:* low to moderate.
- *Significance:* moderate to high for the neuroscience methods community.
- *Tractability:* high.
- *Applicability:* any domain using unsupervised latent discovery (neuroscience, climate, finance, molecular kinetics).
- *Relationship to evidence:* it directly reinterprets the project's main negative result.
- *Effort:* weeks for MOs, two to three months for a brain-wide version.
- *Publication relevance:* a methods paper in a computational neuroscience venue (*PLoS Computational Biology*,
  *eLife* Tools and Resources, *Journal of Neuroscience Methods*, or a NeurIPS datasets/benchmarks-style track).

---

## Direction 2. Predictive representation learning under non-ergodic nuisances

**Research question.** When a nuisance is random-walk-like, or has a $1/f^\alpha$ spectrum with $\alpha \ge 1$, the
population objective of a predictive (or slowness, or variance) method computed on a finite window is itself random.
Its law depends on the window length. What is the probability that a rank-$k$ predictive representation recovers a
stationary relevant latent? How does it scale with session length, number of sessions, nuisance dimensionality and
drifting loadings? When does pooling across sessions help, and when does it hurt?

**What existing work establishes.**

- Nonsense correlations with persistent series (Yule 1926; Granger–Newbold 1974; Phillips 1986; Harris 2020 in
  neuroscience).
- PCA of high-dimensional random walks gives cosine-like components with power-law explained variance (Antognini and
  Sohl-Dickstein 2018; Shinn 2023, phantom oscillations).
- Cointegration methods use exactly this dominance of unit-root components in lagged-covariance eigen-analysis to
  *identify* them (Bykhovskaya–Gorin 2022; note 07).
- Stationary subspace analysis uses nonstationarity across epochs to find and remove nonstationary subspaces.

**What remains unresolved.** None of these asks what a predictive representation learner recovers about a *stationary
relevant* latent when the nuisance is non-ergodic. Framework §8 found the following:

- the windowed nuisance variance has coefficient of variation six times the square root of 1/45, about 0.894, at every window length;
- the expected-covariance estimand misrepresents typical behaviour;
- a closed-form per-window recovery probability matches simulation;
- longer sessions lower the probability of recovery, because the estimand itself changes with session length;
- pooling sessions can help or hurt.

Open: drifting loadings, which consume about $\sqrt{\text{variance ratio}}$ dimensions under PCA (exact) and possibly
under lagged RRR (conjectured), and the finite-sample theory, in which estimation and non-ergodicity interact.

**Why it matters.**

- **Neuroscience:** chronic and long recordings, representational drift and probe motion all produce exactly this kind
  of nuisance.
- **Machine learning:** self-supervised pretraining on long nonstationary streams (video, sensor data, continual
  learning) has the same structure.
- **Both:** it gives a precise, non-trivial sense in which "more data hurts" that is unrelated to the trivial
  consistency argument.

**Assumptions needed.**

- Linear-Gaussian latent models with one or more random-walk (or fractional) nuisances.
- Fixed or diffusing loadings.
- Windows with mean removal.
- Population objectives per window, then finite-sample corrections.

**Tools.**

- Karhunen–Loève expansions of Brownian functionals; distributions of Gaussian quadratic forms (Imhof's method,
  Laplace transforms).
- Free probability or random matrix theory for high-dimensional random walks.
- Cointegration asymptotics (Phillips; Johansen).
- Perturbation theory.

**Kind of contribution.**

- Theorems on recovery probability and its scaling with session length, number of sessions and drift dimensionality.
- Simulation, plus one or two empirical demonstrations: IBL session-time modes; possibly a self-supervised ML
  benchmark with synthetic drift.

**Foundation in the project.**

- The session-time mode, which is about 23% of variance, slow, unstable in direction across halves, and stops at
  task end (A32).
- A28's drift sweep and the detrending analyses.
- Framework §8 with observations E3 and E6.

**Next steps.**

- *Derivations:* rank-k recovery probability with several latents; the diffusing-loading case for lagged RRR (does
  the one-over-k-squared spectrum carry over to the whitened lagged-covariance matrix displayed below this list?); the
  effect of detrending at scale s, which turns the random walk into a band-limited process and restores
  concentration.
- *Experiments:*
  - test on IBL whether the leading lagged eigenvalues of the slow component fall as one over k squared;
  - whether recovery of planted latents varies with session length as predicted;
  - whether pooling sessions, after alignment, behaves as predicted.

The whitened lagged-covariance matrix in the first derivation item is

$$C(h)^\top C_\lambda^{-1}C(h).$$

**Reasons it could fail or be uninteresting.**

- Real drift may be low-dimensional and fixed in direction, which reduces the problem to the stationary case with a
  random scale. That is less interesting, though the session-length effect survives.
- The mathematics may be considered "known to econometricians". Cointegration theory is extensive; a check of
  Phillips-style asymptotics for reduced-rank regressions with I(1) regressors (the Johansen framework) is needed
  before investing.
- The ML relevance may be hard to demonstrate convincingly with nonlinear models.

**Assessment.**

- *Novelty:* moderate, and the highest among the theory directions that connect to the data.
- *Depth:* moderate.
- *Significance:* moderate, potentially high for chronic-recording neuroscience.
- *Tractability:* good for population results, harder for finite-sample ones.
- *Applicability:* broad (any nonstationary time series).
- *Relationship to evidence:* strong; it explains why the session-time mode is so damaging and why its direction is
  unstable.
- *Effort:* two to four months for a solid paper.
- *Publication relevance:* a theory-plus-application paper (AISTATS, TMLR, *Neural Computation*), or a section of a
  neuroscience methods paper.

---

## Direction 3. Sharp finite-sample theory for ridge-whitened lagged and multi-horizon objectives

**Research question.** In the proportional regime $p/N\to c$, with $K$ fixed latents of heterogeneous autocorrelation,
white (or temporally correlated) noise, horizon $h$ and ridge $\lambda$, what are the almost-sure limits of the
eigenvalues and eigenvector overlaps of $\widehat C_\lambda^{-1/2}\widehat C(h)\widehat C(h)^\top\widehat C_\lambda^{-1/2}$,
and of its multi-horizon sum?

**What existing work establishes.**

- BBP-type thresholds for PCA (Baik–Ben Arous–Péché 2005; Paul 2007).
- For i.i.d. CCA (Bao et al. 2019; Bykhovskaya–Gorin).
- For unwhitened lag-1 autocovariance with white noise (Li, Wang and Yao 2017).
- Rates for multi-lag sums (Lam, Yao and Bathia 2011).
- Past–future CCA without ridge (Tieplova and Loubaton 2021; only abstract and introduction read).

**What remains unresolved.** The ridge-whitened, lagged-copy structure with whitening estimated from the same data, and
eigenvectors (not just eigenvalues) with heterogeneous temporal dependence. Bykhovskaya and Gorin name the time-series
case as their first open direction (Review §6.4). A related open item is the variance-ranked $p/N$ bias at the
eigenvector level (Framework §9.1), which would give a quantitative dipping condition.

**Why it matters.** It would say precisely when a weak but population-selected latent is recoverable from a given
recording, how ridge trades bias against variance in the threshold, and whether whitening raises or lowers the
threshold. That last question is open in system identification too (Tsiamis and Pappas 2019).

**Assumptions needed.** Gaussian latents and noise; fixed $K$; proportional asymptotics; probably white noise first.

**Tools.** Free probability (rectangular and multiplicative free convolution), Stieltjes transforms, linearisation
tricks for products of random matrices, deterministic equivalents for resolvents with temporal correlation.

**Kind of contribution.** A theorem. It would be publishable in a statistics or probability venue (*Annals of
Statistics*, *Bernoulli*, *Electronic Journal of Statistics*) or in a theoretical ML venue (COLT) if framed around
representation learning.

**Foundation in the project.** The model class, the population theory, and simulations (A37) that could serve as
numerical checks.

**Next steps.** Work through Benaych-Georges–Nadakuditi and Bykhovskaya–Gorin in full. Derive the white-noise,
single-lag, $\lambda\to\infty$ case first (it should reduce to Li–Wang–Yao), then $\lambda\to0$ (towards a Bao-type
threshold), then interpolate. Run numerical experiments at large $p$ and $N$ to guide conjectures.

**Reasons it could fail or be uninteresting.**

- It is technically hard: products of dependent random matrices with ridge whitening may not admit closed forms.
- Someone in the random matrix community may be close; Tieplova and Loubaton's eigenvector results need checking.
- The answer may be "the same threshold as i.i.d. with N replaced by the effective sample size", which would be correct but
  less exciting.
- Its relevance to the neuroscience question is indirect, because the prior fails at the population level.

**Assessment.**

- *Novelty:* moderate to high (an identified gap).
- *Depth:* high.
- *Significance:* moderate (mainly within statistics).
- *Tractability:* low to moderate for a master's student without random matrix training.
- *Applicability:* broad within time-series statistics.
- *Relationship to evidence:* weak; it explains finite-sample behaviour, not the project's main failure.
- *Effort:* six months or more, with a real risk of not closing.
- *Publication relevance:* high if solved.

---

## Direction 4. Task-model-defined relevance in prioritised dynamical models

**Research question.** PSID, DPAD and CEBRA need a measured behavioural signal. Many cognitive latents, including the
block prior, belief states, value and uncertainty, are defined by a model of the task, not measured. Can prioritised
latent dynamical modelling use a model-derived latent as its target, with pseudo-session nulls for inference, and with
history windows for temporal integration? Does it recover the prior's dynamics in MOs and elsewhere where the
unsupervised objectives fail?

**What existing work establishes.**

- Prioritised identification works when the target is measured (PSID, DPAD, IPSID).
- Pseudo-session nulls handle nonsense correlations for decoding (Harris 2020; Findling et al. 2025).
- The prior is decodable in about 30% of regions (Findling et al. 2025).

**What remains unresolved.** The combination. A prioritised dynamical model with a model-defined target is
statistically delicate: the target is a deterministic function of stimuli, so the inference must use the task's own
generative process (pseudo-sessions) to avoid circularity. The neuroscience area found no paper combining them.

**Why it matters.**

- It converts the project's diagnosis into a positive tool.
- It asks a new scientific question: not just whether the prior is decodable, but what dynamics it has in neural
  population space (its timescale, its interaction with the session-time mode, its dimensionality).

**Assumptions needed.** Linear state-space structure; the task model's latent as a noisy readout of a neural state;
stationarity within sessions or explicit drift terms.

**Tools.** PSID/IPSID algebra; Kalman smoothing; pseudo-session inference; A23's joint latent model.

**Kind of contribution.** A method plus an empirical result. It could become the "positive half" of a computational
neuroscience paper whose "negative half" is Direction 1.

**Foundation in the project.** A23 (joint latent model of choices and activity), A22 (history kernels), the
pseudo-session generator and the pool of 456 pairs and 74 mice.

**Next steps.**

- Run PSID with the Bayes-optimal prior (or A22's best history kernel) as PSID's behavioural signal z, with n1 (the number of relevant states) equal to 1 or 2.
- Assess with pseudo-sessions.
- Compare the identified relevant dynamics' timescale with the prior's.
- Use IPSID with the stimulus sequence as input (Direction 6).

**Reasons it could fail or be uninteresting.**

- At the prior's signal size (single-bin decodability about 0.08), the relevant dynamics may be indistinguishable
  from the decodability already measured by A21–A23.
- The method then adds little beyond "the prior is decodable".
- Reviewers may see it as applying an existing method.

**Assessment.**

- *Novelty:* moderate (a new combination).
- *Depth:* low.
- *Significance:* moderate for neuroscience.
- *Tractability:* high.
- *Applicability:* any model-defined cognitive variable.
- *Relationship to evidence:* direct.
- *Effort:* one to two months.
- *Publication relevance:* best as part of a larger neuroscience paper.

---

## Direction 5. Selection-oriented temporal weighting (when an unsupervised objective can be steered to a timescale)

**Research question.** If the relevant latent's timescale is known (the block prior's is, from the task), which
temporal weighting of a second-order unsupervised objective maximises its rank? This covers horizon weights, including
negative or differencing weights, band-pass prefilters and history windows. When is rescue impossible?

**What existing work establishes.**

- Frequency-weighted balanced truncation (Enns 1984) and the identification of horizon weighting with frequency
  weighting (Van Overschee and De Moor 1995, Section 5).
- Lag choice by timescale of interest (Husic and Pande 2017).
- Second-order blind source separation identifiability.
- Framework §7.3: Proposition 7.1 (spectral selectability) in the commuting case.

**What remains unresolved.** The non-commuting case, in which loadings overlap and the eigenvectors change with
frequency; the finite-sample cost of narrow bands; the joint optimisation of spatial and temporal filters with a
selection objective rather than an approximation objective.

**Why it matters.** It answers the original scientific hypothesis properly. The right horizon or filter for the
prior, if any exists, could have been computed. It also yields a principled detrending choice.

**Tools.** Spectral theory, theorems of the alternative, frequency-domain PCA, model reduction.

**Kind of contribution.** A small theory result plus a practical procedure, which would fit naturally as a section of
Direction 1's paper.

**Reasons it could fail.** For the prior against the session-time mode, the high-frequency condition is plausibly
violated (Framework §7.3), so the answer may simply be "no filter works", which is useful but brief.

**Assessment.**

- *Novelty:* low to moderate.
- *Depth:* low to moderate.
- *Significance:* moderate.
- *Tractability:* high.
- *Effort:* weeks.
- *Publication relevance:* best as a component of another paper.

---

## Direction 6. Experimenter-controlled inputs as the missing "actions"

**Research question.** RL theory says observation-only prediction cannot identify decision-relevant factors (Misra et
al. 2024), while action-driven inverse models can (Efroni et al. 2022; Lamb et al. 2023). In a task, the experimenter's
open-loop stimulus and block schedule drive the relevant latents and are independent of drift. Do input-driven
identification methods separate task-driven latents from intrinsic drift with provable guarantees? Examples are IPSID,
subspace identification with exogenous inputs, and multi-step inverse models predicting past stimuli from activity.

**What existing work establishes.**

- Identification with exogenous inputs is classical (N4SID with inputs).
- IPSID separates input-driven from intrinsic dynamics.
- RL guarantees need an exogenous-independent data policy, which an open-loop experimenter schedule satisfies.

**What remains unresolved.** Making the RL guarantee formal for linear-Gaussian neural models with open-loop inputs.
The case of latents that depend on the inputs only through a nonlinear belief update (the Bayesian prior).

**Why it matters.** It is the principled middle ground between "unsupervised" (which fails) and "supervised by a model
of the latent" (which assumes the model).

**Reasons it could fail.** Inverse models that predict past stimuli from activity are close to decoding the stimulus
history, which A22 already does. The difference may be one of framing.

**Assessment.**

- *Novelty:* moderate as a bridge between RL theory and neuroscience.
- *Depth:* moderate.
- *Tractability:* moderate.
- *Effort:* two to three months.
- *Publication relevance:* an interesting conceptual paper if a clean guarantee emerges.

---

## Directions not recommended

- **A general "predictive versus computational relevance" thesis paper.** Every component is established (Audit), and
  the precise version is close to a tautology (Framework Proposition 10.1).
- **Multi-horizon theory in the commuting case.** The Gordan condition is elementary and A38 demonstrates it. The
  non-commuting case is open, but I see no reason it would yield a clean or important answer.
- **Proxy adjustment as a standalone contribution.** The closed forms are routine and match A40 exactly. They belong
  as a section in a methods paper (Directions 1 or 4), and the practical message (smooth proxies of slow nuisances) is
  one paragraph.
- **Nonlinear predictive models (A42) as a route to novelty.** Without a theory of what nonlinear predictive objectives
  select under a budget, results will be anecdotal. Feature suppression in contrastive learning (Review §3) is the
  relevant literature.

## 9. Recommendation under different goals

- **To publish a solid paper from this project within a few months:** Direction 1 (certificates) with Direction 5 and
  the proxy closed forms as sections, framed as computational neuroscience methods, using the block prior and the
  session-time mode as the worked example. Add Direction 4 if a positive result is wanted.
- **For a substantive mathematical machine learning contribution:** Direction 2 (non-ergodic nuisances) is the most
  promising combination of novelty, tractability and connection to the data. Direction 3 is deeper but riskier and
  further from the scientific question.
- **To keep the neuroscience central:** Directions 4 and 6, which turn the diagnosis into a tool for finding
  model-defined latents.
- **Separate manuscripts?** The empirical IBL story (registered study, the variance budget, the session-time mode, the
  A21–A28 history results) and a methods or theory paper (Direction 1 or 2) have different audiences and standards.
  Combining them risks the theory looking thin to ML reviewers and the neuroscience looking secondary to
  neuroscientists.
