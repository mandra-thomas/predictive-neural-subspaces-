# Morning executive assessment

Written 2026-12-07 for you, after an overnight review of the mathematics and literature behind the project's emerging
methodological direction. It answers your ten questions directly. The supporting documents, all in
`research/predictive_relevance/`, are:

- `MATHEMATICAL_FRAMEWORK.md`: derivations, each labelled by status;
- `LITERATURE_REVIEW.md`: synthesis of seven area reviews, with notes in `lit_notes/`;
- `NOVELTY_AUDIT.md`: claim-by-claim verdicts;
- `RESEARCH_DIRECTIONS.md`: ranked projects;
- `EXPERIMENTS_COMMENTARY.md`: theory against the overnight runs;
- `READING_LIST.md`: what you should read;
- `references.bib`: the verified bibliography;
- `code/`: numerical checks, all passing;
- `process/`: the agent brief and the independent verification report.

Commit identifiers are listed at the end.

## Two things to know before anything else

**1. The A29 variance-budget margin is missing a factor, and A29 stage 2 is running on it.** A signal's contribution to
the ridge-RRR objective is persistence² × variance × decodability ($\rho^2VR^2_\lambda$), not $\rho^2V$. The prior's
single-bin decodability is small (median pseudo-corrected $R^2_\lambda \approx 0.08$), so the margin overstates its
standing by about 13 times (2.5 nats). Corrected, the stage-1 cells with a positive margin fall from 38 to 8 of 176.

- Stage 1's "inconclusive" reading does not change.
- Stage 2's predicted entry ranks will be biased low.
- The RESULTS.md statement that the prior reaches "0.26 of the fifth eigenvalue" overstates it by roughly an order of
  magnitude, which makes the P2 null even more predictable.
- Separately, 6 of 16 sessions have a pseudo-corrected V of zero or less, which pins 64 of 176 cells at the log floor.

An independent verifier, which re-derived this without seeing my work, confirmed both the algebra and that the margin is optimistic by $\log(1/R^2_\lambda)$. It added that the bias varies by session, so it can change rankings and signs, not just shift everything. Details: Framework §4.3, `code/a29_corrected_margin.py`.

**2. For random-walk-like drift, the "expected windowed covariance" estimand (A39 case h, A43's drift variant) can
badly misrepresent single sessions.** A random walk's windowed variance has a coefficient of variation of 0.894 at
every window length, so it never concentrates. In one configuration, recovery at the expected covariance is 0.016 while
66% of individual windows recover the latent. A closed-form prediction of the per-window recovery probability matches
simulation. The A41 calibration suggests the real slow mode is long-memory (spectral slope about −0.8) rather than a
random walk, so this matters most for the simulations, and as a research direction.

Neither point was sent to the computational agent, as instructed. Both are recorded in `EXPERIMENTS_COMMENTARY.md`.

## Answers to your ten questions

### 1. How much of the emerging thesis is already established?

Almost all of it. All ten candidate claims are established or straightforward (`NOVELTY_AUDIT.md`).

- **Claims 1, 2, 4, 5 and 10 are established**, each in at least two literatures:
  - system identification (order-reduction bias);
  - molecular kinetics ("slow modes are not always the modes of interest");
  - slow feature analysis (the circadian-rhythm example);
  - factor models (weak factors);
  - contrastive learning (feature suppression; lower loss with worse downstream error);
  - RL (exogenous noise; the action-free non-identifiability theorem of Misra et al. 2024);
  - neuroscience (PSID and DPAD).
- **Claims 3 and 6 are straightforward** consequences of eigenvalue ordering.
- **Claims 7 and 8 are established in principle**: partial RRR and deflation; invariance and auxiliary-variable
  identifiability.
- **Claim 9 is established in substance**: structural versus practical identifiability; bias versus variance in
  subspace identification.

The precise form of the thesis, that relevance is not a functional of the observation process so no unsupervised
objective can be guaranteed to find relevant latents, is close to a tautology, with the same logical structure as the
impossibility of unsupervised disentanglement.

### 2. Which literature most directly anticipates the current findings?

In order of directness:

1. **PSID (Sani et al. 2021) and DPAD (2024).** In population terms PSID's unsupervised baseline is the project's
   objective with windows, and those papers show it misses behaviourally relevant dynamics at small state dimension.
   Their main texts or methods were only partly read, because PSID's main text was closed access; read it yourself.
2. **Van Overschee and De Moor (1995) and stochastic realization theory.** Weightings differ only under order
   reduction, where they decide which states survive; the eigenvalue rule is weighted Hankel truncation.
3. **The Gaussian information bottleneck (Chechik et al. 2005, Theorem 3.1).** The CCA recovery rule is a corollary.
4. **Molecular kinetics** (Husic and Noé 2019; Scherer et al. 2019; Husic and Pande 2017). The same objective (lagged
   CCA as TICA/VAMP), the same slow-artefact problem, the same remedies (deflation, lag fixed by the timescale of
   interest). Scherer et al. is a direct instance of "better score, worse model".
5. **Lam and Yao (2012).** Your unwhitened multi-horizon objective, with an explicit warning that it counts any serially
   correlated component.

### 3. Which mathematical results can be derived relatively straightforwardly?

All of the population-level results in `MATHEMATICAL_FRAMEWORK.md` §2–7, and I derived them overnight. Each was checked
numerically (V1–V11). The independent verifier re-derived ten key claims from scratch and found all ten true. It
identified conditions and conventions I had left implicit, now corrected in the framework: the penalised (not raw)
minimum risk; strict top-1 and Ville's theorem; the meaning of $R^2_\lambda$ for $\lambda>0$; the output-weight
convention for partial whitening.

- the ridge-RRR solution and the distinction between encoder, output and whitened coordinates;
- per-latent eigenvalues factorised into variance, decodability and persistence;
- crossover horizons and the exact conditions for exclusion at every horizon;
- full-rank sufficiency: competition exists only when the rank budget is below the number of latents;
- the exact rescue condition for multi-horizon objectives (a theorem of the alternative);
- a spectral boundary for every linear temporal prefilter;
- closed-form proxy adjustment, which reproduces A40's boundaries to two decimals;
- the isolated-latent eigenvalue behind the A29 correction.

They are useful, but none is a contribution by itself.

### 4. Which results appear to require genuinely new mathematical work?

Three.

1. **Sharp finite-sample theory** (BBP-type eigenvalue and eigenvector limits) for ridge-whitened lagged and
   multi-horizon objectives with temporally dependent latents. The gap is precisely identified: Li–Wang–Yao 2017 cover
   unwhitened lag-1 autocovariance, Bao et al. 2019 i.i.d. CCA, and Bykhovskaya–Gorin name the time-series case as
   open. This is real random matrix theory and hard.
2. **Predictive representation learning under non-ergodic nuisances.** The population target is random and depends
   on session length; it covers drifting loadings and pooling across sessions. The ingredients are classical
   (Brownian functionals, nonsense correlations, cointegration), and the application appears new. Its depth is
   moderate.
3. **The non-commuting cases**: multi-horizon selection and selection-oriented temporal weighting when loadings
   overlap. I suspect these have no clean general answer.

### 5. What are the strongest open research questions?

- **(a)** Can one certify, from a recording's own covariances, that an unsupervised or predictive method could or
  could not have recovered a latent of a given size and timescale? This separates objective-level from finite-sample
  failure. No precedent was found, and the field explicitly lacks it.
- **(b)** What does a predictive representation recover when the nuisance is non-ergodic, and when do longer sessions,
  more sessions or more diverse sessions help?
- **(c)** The finite-sample threshold question above.
- **(d)** For neuroscience: can prioritised dynamical models use a latent defined by a task model (no measured readout)
  with pseudo-session inference, and do history windows lift the prior above fast nuisances, as theory predicts?

### 6. Which overnight experiments are theoretically informative, and which reproduce known phenomena?

Details are in `EXPERIMENTS_COMMENTARY.md`.

**Reproduce known or predicted results:**

- A36's orthogonal cells (exact agreement guaranteed; two-thirds of cells are trivially recovered because rank ≥
  number of latents);
- A38's multi-horizon demonstration (the Gordan condition);
- A40 at zero contamination (closed forms match);
- A37 case 4 ("recovery falls with N" is decay from chance level).

**Informative:**

- A36's non-orthogonal and three-nuisance cells;
- A39 (a)–(c) and especially (g), rotating loadings, where the rule fails by up to 2.3 log units;
- A40's contamination and supervision arms;
- A41, the most informative for the neuroscience: real spectra, and planting in real activity;
- A43's misaligned-loading variant.

**Estimand concern:** A39 (h) and A43's drift variant (see "Two things" above).

**Missing experiments that would discriminate between explanations:**

- history-window encoders;
- population planting into each session's covariances;
- a frequency-domain dominance check;
- the rank-decay test of the slow component;
- session-length dependence of planted-latent recovery.

### 7. Is there a credible path to a substantive mathematical ML contribution?

Yes, but not from the current thesis. The thesis as stated is known. Two credible paths exist.

- **Non-ergodic nuisances (Direction 2).** This is the best balance of novelty, tractability and connection to your
  data. It would produce theorems about recovery probability under random-walk or long-memory nuisances, scaling laws
  in session length and number of sessions, and the effect of drifting loadings. Before investing, check how much of
  the population part is already in the cointegration literature (Johansen; Phillips; Bykhovskaya and Gorin 2022).
- **Finite-sample random matrix theory (Direction 3).** Deeper and more clearly novel, but technically demanding for
  someone without random-matrix training, and only indirectly related to why the prior was missed: the prior fails at
  the population level, not the finite-sample level.

A third, less mathematical but more certain contribution is **recoverability certificates (Direction 1)**.

### 8. Should this be computational neuroscience, methodological ML, theoretical ML, or separate manuscripts?

Separate manuscripts, with the neuroscience first.

- **Paper A (computational neuroscience).** The registered study and its failure; the variance budget, corrected; the
  session-time mode; the history-signal results. Add a methods section on recoverability, which can certify that the
  prior's signal was below what predictive subspaces could have found. The mathematics in the framework supports it
  without claiming novelty. A history-window or prioritised-model analysis (Directions 4 and 5) would give it a
  positive methodological result.
- **Paper B (methods or theory), only if Direction 2 or 3 produces a genuine result.** Mixing them risks the theory
  looking thin to ML reviewers ("this is weighted Hankel truncation") and the neuroscience looking secondary.

Positioning the current thesis as a standalone methodological ML paper is **not** justified on present evidence.

### 9. What should you study to pursue the most promising direction?

See `READING_LIST.md`.

- **Immediately (10–14 hours):** PSID's main text, Van Overschee and De Moor 1995, Chechik et al. 2005 Theorem 3.1,
  Husic and Noé 2019, Lam and Yao 2012, Misra et al. 2024 Theorem 3, Xue et al. 2023 Theorem 5.1.
- **For Direction 2:** Phillips 1986 on spurious regression and functional limit theorems; Johansen 1988 on
  cointegration; PCA of random walks (Antognini and Sohl-Dickstein 2018; Shinn 2023); stationary subspace analysis.
- **Longer term:** Lindquist and Picci (stochastic realization); Vershynin, then Couillet and Liao (random matrices);
  Brockwell and Davis (spectral time series); Stewart and Sun (matrix perturbation).

### 10. What are the most important reasons not to pursue this direction?

1. **The core thesis is known.** Every candidate claim has precedent, several in exactly your model class. A
   methodological paper built on it would be judged derivative by system-identification, kinetics and ML reviewers
   alike.
2. **The mathematics so far is elementary.** It is useful and correct, but none of it is a theorem a theory venue
   would value. The genuinely new problems are either technical (Direction 3) or need a few months to determine
   whether they are deep (Direction 2).
3. **The neuroscience payoff of more theory is small.** The prior is not lost to a subtle effect. It is about 0.2% of
   variance with single-bin decodability about 0.08, against a slow mode about 60 times larger. No unsupervised
   objective, filter or horizon could plausibly have recovered it (Framework §7.3, estimated from A41's spectra). More
   theory will not change that conclusion; it will only explain it more elegantly.
4. **The open-ended risk is high for Direction 3,** and Direction 2 might turn out to be "known to econometricians".
5. **Opportunity cost.** The strongest scientific questions the project raised are about the brain: what the
   session-time mode is, and whether the history signal is a belief. They need different data or designs (CLAIMS.md),
   not more theory of predictive objectives.

**Candid bottom line.** The project encountered established mathematical phenomena in a new empirical setting. That
setting, and the care with which the failure was diagnosed, is a legitimate computational neuroscience contribution,
especially with a recoverability analysis. The methodological thesis does not presently justify a standalone paper.
There is one moderately promising theory direction (non-ergodic nuisances) and one hard, clearly open one (finite-sample
theory for whitened lagged objectives). Either could become a real contribution, but neither is one yet.

## Process and artefacts

- Seven literature agents, covering multivariate statistics, random matrix theory, system identification, predictive
  information and self-supervised learning, RL and identifiability, neuroscience methods, and gap topics. Each read
  primary sources and tagged reading levels. One independent agent re-derived the key claims without seeing my
  derivations or code.
- I wrote the mathematics, the checks and the synthesis.
- Sources that could not be read and should be checked before citing:
  - PSID's main text;
  - Reinsel and Velu's monograph;
  - Creutzig et al. 2009 (past–future bottleneck);
  - Anderson 1951 and Izenman 1975 in full;
  - Tieplova and Loubaton 2021 beyond its introduction;
  - Harris 2020 beyond its abstract.
- **Commits** (branch `redesign-a21`; only files under `research/predictive_relevance/` were committed):
  - `a350869`: verification code (checks V1–V11), explorations E1–E5, and the post hoc A29 corrected-margin
    recomputation;
  - `01c3e03`: exploration E6, the bibliography merger, and rerun outputs;
  - `d25ce5d`: all documents, the area notes, `references.bib` and the independent verification report;
  - the commit that records these identifiers follows `d25ce5d`.
- **The A39 and A40 result note** committed overnight by the computational agent (`2c9609c`) says the rule "holds for
  independent orthogonal latents incl. nonstationary ones". For the random-walk case that agreement is evaluated at
  the expected windowed covariance, which is exactly the estimand concern above (`EXPERIMENTS_COMMENTARY.md`,
  A39).
