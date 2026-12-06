# Literature review: predictive relevance, computational relevance, and what a budgeted predictive objective keeps

Written 2026-12-07 as the synthesis of seven area reviews (`lit_notes/01` to `07`). Each area note records, for
every source, the reading level: **[FULL]** means the relevant sections were read this session; **[ABSTRACT]** means
abstract, metadata or a secondary restatement only. This synthesis repeats those tags only for sources whose content
it leans on, and keeps the full source entries, theorem pointers and verification URLs in the notes. Verified BibTeX
is in `references.bib`. Mathematics referred to as "Framework §n" is in `MATHEMATICAL_FRAMEWORK.md`.

The review is organised by research problem rather than by field, because the same mathematics recurs under different
names in statistics, system identification, molecular kinetics, information theory, self-supervised learning,
reinforcement learning and neuroscience. The terminology table at the end maps the project's vocabulary onto each.

## 1. The bottom line

The project's estimator, and the phenomenon it ran into, sit inside well-developed theory. Five statements are
established, each in at least two literatures.

1. **The estimator is a classical object.** Lagged ridge RRR is the weighted reduced-rank regression of Anderson,
   Izenman and Reinsel–Velu, specialised to a lagged copy of the series (§2). With a past window instead of a single
   bin it is the "unweighted" member of the subspace-identification family, and the CCA version is canonical variate
   analysis. Without ridge and with whitening, its entry structure is exactly the Gaussian information bottleneck's.
2. **A budgeted predictive objective keeps the components with the largest objective-specific singular values and
   drops the rest.** In system identification this is the definition of order reduction by (weighted) Hankel
   singular values. In the Gaussian information bottleneck each dimension enters at a critical trade-off value set by
   its canonical correlation. In factor models it is the masking of weak factors. In self-predictive RL and spectral
   contrastive learning it is selection of the top eigenvectors of a transition or augmentation operator (§3).
3. **"The most predictable (or slowest) is not necessarily the most relevant" is stated explicitly**, with
   counterexamples, in slow feature analysis, computational mechanics, molecular kinetics, model-based RL and
   neuroscience (§4). The optimistic converse (CPC: longer horizons isolate the "more interesting" slow features)
   is also stated, and is what the project tested.
4. **In neuroscience, the closest precedent is preferential subspace identification** (PSID; Sani et al. 2021). Its
   unsupervised baseline is, in population terms, reduced-rank regression of stacked future on stacked past activity:
   the project's objective with past and future windows. PSID and its successors show by simulation and data that
   this baseline misses behaviourally relevant dynamics at small state dimension, and that supervising with behaviour
   fixes it (§4.4).
5. **The finite-sample side has sharp theory for i.i.d. models but not for the project's estimator.** Phase-transition
   (BBP-type) results exist for PCA, for i.i.d. CCA and for unwhitened lag-1 autocovariance. No result covers
   ridge-whitened, multi-horizon lagged objectives on temporally dependent data (§6).

What the reviewed literature does *not* contain, as far as seven searches could tell:

- the specific case in which the nuisance is *slower* as well as stronger, so that lengthening the horizon
  systematically favours it;
- per-latent closed forms that separate variance, decodability and persistence across RRR, CCA and partial whitening
  (these are routine algebra, but unpublished in this form);
- a treatment of noisy nuisance proxies (an errors-in-variables version of partial RRR or partial CVA) with lag
  structure;
- non-ergodic (random-walk) nuisances in predictive representation learning;
- any method for certifying that a neural subspace method *could* have found a signal of a given size.

These gaps are real, but most are small. Section 9 assesses them.

## 2. What the estimator is

### 2.1 Weighted reduced-rank regression

Anderson (1951) introduced estimating a coefficient matrix under a rank restriction, including the case with a second
set of unrestricted regressors. Izenman (1975) gave the general weighted solution. Rao (1964) called the
identity-weighted case "principal components of instrumental variables", and van den Wollenberg (1977) called it
redundancy analysis. The general result (Reinsel and Velu's monograph; confirmed by the multivariate area through She
and Chen 2017 and the CRAN `rrr` vignette, because the book itself was inaccessible) is that the rank-$k$ solution is
the top-$k$ eigenspace of $\Gamma^{1/2}\Sigma_{yx}\Sigma_{xx}^{-1}\Sigma_{xy}\Gamma^{1/2}$. Here $\Gamma = I$ gives RRR and
$\Gamma = \Sigma_{yy}^{-1}$ gives CCA. Mukherjee and Zhu (2011) [FULL, Section 2] define the reduced-rank *ridge*
estimator the project implements: the SVD of the ridge fit augmented by the penalty rows. Framework §2 derives the
population form and reconciles it with `pns.rrr`.

The per-latent eigenvalue rule is a one-line corollary. When latents are independent with orthogonal loadings, the
weighted matrix diagonalises in the loading basis. The multivariate area found the same structure stated for nearby
methods: Cook (2007, Fisher Lecture, Section 6.1) for PCA, with the exact condition under which the leading principal
component carries the response-relevant direction; Chang, Guo and Yao (2018, Proposition 1) for lagged PCA of time
series; and Cook, Li and Chiaromonte (2010) for envelopes. The explicit RRR and CCA formulas with AR(1) latents are not
published, but they are routine.

### 2.2 Subspace identification and stochastic realization

Van Overschee and De Moor's unifying theorem (1995, *Automatica*; [FULL]) shows that N4SID, MOESP and CVA all take the
SVD of one weighted projection of future outputs onto past outputs. Their Section 4.4 states that the methods
"calculate the same result (up to within a similarity transform) whenever the exact system order $n$ is chosen and the
number of data points goes to infinity". Under order reduction the weighting determines "which part of the original
row space … is retained". Their 1996 book (Section 3.3) maps the "unweighted principal component" algorithm to the
project's RRR, and CVA to its lagged CCA, here with a past window of one sample.

Stochastic realization theory (Akaike; Desai, Pal and Kirkpatrick 1985; Lindquist and Picci 1996 [FULL, Sections 1,
3 and 4] and their 2015 book) shows that past–future canonical correlation analysis recovers the Kalman predictor space.
States are ordered by stochastic Hankel singular values, and stochastic balanced truncation drops the smallest.
Framework §5.1's full-rank sufficiency result is the single-bin form of the first sentence of this paragraph:
competition between latents exists only under order reduction.

The single-bin encoder is the one-measurement (non-steady-state Kalman) estimate. It loses the temporal integration
that past windows give weak, slow latents. The system-identification area derived the canonical correlation
$\rho^h\sqrt{f^-f^+}$, where $f$ is the fraction of a latent's variance explained by the data used. A history window
should therefore help the block prior against fast nuisances, but not against the slower session-time mode.

### 2.3 The Gaussian information bottleneck

Chechik, Globerson, Tishby and Weiss (2005, JMLR, Theorem 3.1; [FULL]) solved the information bottleneck for jointly
Gaussian variables. The optimal projection uses the left eigenvectors of $\Sigma_{x|y}\Sigma_x^{-1}$, whose eigenvalues
are one minus the squared canonical correlations. Dimension $i$ enters at $\beta_i^c = 1/c_i^2$. Between successive
critical values the representation spans exactly the top-$k$ input-side CCA directions. The project's CCA recovery rule
is therefore a corollary of this theorem, with $c_i(h) = \sigma_i^2\rho_i^h/(\sigma_i^2+\sigma_\varepsilon^2)$. Creutzig,
Globerson and Tishby (2009, *Phys. Rev. E*; [ABSTRACT]) extend this to past and future of linear dynamical systems.
The bottleneck does not cover RRR, because it is invariant to invertible transformations of the target and RRR is not.
The predictive-information area suggests RRR's ordering matches squared-error rate–distortion (Wolf and Ziv 1970), but
that link is unverified.

## 3. Which components a budgeted objective keeps: the same theorem in six vocabularies

The common structure is that a rank-$k$ (or information-limited) representation keeps the $k$ largest values of an
objective-specific spectrum. The literatures differ only in which spectrum.

| Literature | Spectrum that sets the ordering | Key sources (reading level in notes) |
|---|---|---|
| Multivariate regression | Weighted RRR / CCA eigenvalues | Izenman 1975; Reinsel–Velu; Cook 2007 |
| Factor models for time series | Eigenvalues of the sum over lags of each lagged autocovariance times its transpose | Lam, Yao and Bathia 2011; Lam and Yao 2012 |
| System identification, model reduction | (Weighted) Hankel singular values | Van Overschee–De Moor 1995; Lindquist–Picci 1996; Moore 1981; Glover 1984 |
| Information theory | Canonical correlations (critical beta) | Chechik et al. 2005 |
| Self-predictive RL, successor features | Eigenvalues of the transition operator | Tang et al. 2023 (Theorem 6); Le Lan et al. 2023 |
| Contrastive learning | Augmentation-graph spectrum; feature variance | HaoChen et al. 2021; Xue et al. 2023 (Theorem 5.1) |

Three of these are close enough to the project's analysis to be stated separately.

**Factor models.** Lam and Yao (2012, p. 3; [FULL]) state that their lagged-autocovariance criterion counts "any
serially correlated idiosyncratic component" as a factor, which is "not ideal" when specific common factors are
wanted. That is the project's claim 1 for the unwhitened multi-horizon objective. Their two-step procedure (estimate
and remove strong factors, then re-estimate weak ones; Lam, Yao and Bathia 2011, Theorem 4) is the closest statistical
precedent for nuisance removal. It credits the idea to Peña and Poncela (2006).

**Self-predictive RL.** Tang et al. (2023, ICML; [FULL]) show that linear self-predictive learning with a non-collapse
constraint finds the top eigenvectors of the transition matrix. The RL area noted that their whitened objective ranks
modes by squared autocorrelation, which is the noise-free form of the project's CCA criterion. Grimm et al. (2020,
NeurIPS, Proposition 6; [FULL]) show that rank-constrained maximum-likelihood models allocate capacity in ways that can
miss a value-equivalent model inside the class. That is the RL statement of claim 5.

**Contrastive learning.** Xue et al. (2023, ICML, Theorem 5.1; [FULL]) prove that for a linear encoder with $p$ outputs
trained on the spectral contrastive loss, a class feature is learned only if its variance is among the $p$ largest. This
is a near-exact analogue of the project's top-$k$ rule. Robinson et al. (2021, NeurIPS, Proposition 1 and Figure 2;
[FULL]) show that lower contrastive loss can go with worse downstream error (claim 5). Chen, Luo and Li (2021) document
"feature suppression". In contrastive learning, suppression can also come from loss saturation and optimiser bias,
not only from the budget. The project's linear setting isolates the budget mechanism.

## 4. "Predictable is not relevant": explicit statements and counterexamples

### 4.1 Slowness

Wiskott and Sejnowski (2002) introduced slow feature analysis on the premise that slowly varying features are
meaningful. Franzius, Wilbert and Wiskott (2011, *Neural Computation*, Section 3.3.3; [FULL]) state the limitation
directly: "the assumption that the slowest features are the most interesting can also break down … The circadian
rhythm, for example, might be extracted by SFA, although it is not necessarily of interest. However, the timescales of
the interesting features are typically not known." The session-time mode is this circadian-rhythm case. Turner and
Sahani (2007) give SFA's maximum-likelihood interpretation as a linear-Gaussian latent model [ABSTRACT only].

### 4.2 Molecular kinetics

Time-lagged independent component analysis and the variational approach to conformational dynamics are lagged CCA
under another name. This literature has an explicit "slowest is not the process of interest" thread [FULL for all of
the following]:

- Husic and Noé (2019): "a common criticism of these methods [is] that the slow modes are not always the same as the
  modes of interest". In villin the slowest coordinate tracks a rare misfolded artefact.
- McGibbon, Husic and Pande (2017): a rare residue contraction ahead of folding; proline isomerisation slower than
  folding.
- Husic and Pande (2017): the slowest processes are "often assumed, but not guaranteed, to be the processes of
  interest". The lag must be fixed in advance by the timescale of interest.
- Scherer et al. (2019): in two proteins none of the five slowest processes tracks folding. In a third, the feature set
  with the highest VAMP-2 score gave the less useful model, a direct instance of claim 5.

Their remedies are post hoc inspection, deflation of unwanted processes, a lag fixed by the timescale of interest,
feature selection, and checks against an external order parameter. Husic and Noé list time-series deflation guided by
an external observable as unexplored.

### 4.3 Computational mechanics, information theory and reinforcement learning

Shalizi and Crutchfield (2001, Appendix G.2; [FULL]) define causal states as the minimal sufficient statistic for
predicting the future, and note that "it is not hard to concoct time-series tasks where the optimal rule of behavior
does not use ε at all". Chechik and Tishby (2002) propose penalising information about a known irrelevant variable, the
information-theoretic analogue of nuisance-proxy adjustment, but solve the Gaussian case only in set-up.

In RL the issue is the stated motivation of a literature: DeepMDP, deep bisimulation for control, task-informed
abstractions, Denoised MDPs, Ex-BMDP and multi-step inverse models (notes 05 [FULL]). The strongest formal statement is
a non-identifiability theorem. Misra et al. (2024, ICLR, Theorem 3 and Appendix B.3) construct families in which the
controllable, reward-relevant factor and the other factors produce identical action-free observation data. No
representation trained on such data can support near-optimal control, whatever the data size. With actions chosen
independently of the exogenous factors, multi-step inverse models provably recover the endogenous state (Efroni et al.
2022, Theorem 1; Lamb et al. 2023, Theorem 5.1). Those guarantees need actions, which the neural setting lacks.

CPC (van den Oord, Li and Vinyals 2018, Section 2.1) states the optimistic converse: predicting further ahead
isolates "slow features" that "are often more interesting". The project's original hypothesis was this claim, and its
data falsify it for the block prior.

### 4.4 Neuroscience

PSID (Sani et al. 2021, *Nature Neuroscience*). The main text could not be read; the algorithm was verified
from the authors' reference code. It splits the latent state into behaviourally relevant and other dimensions. Its
first stage projects future *behaviour* onto past neural activity. With that stage switched off ($n_1 = 0$), it is
standard subspace identification: the SVD of the orthogonal projection of stacked future neural activity onto stacked
past activity. In population terms this is the top eigenspace of $\Sigma_{fp}\Sigma_{pp}^{-1}\Sigma_{pf}$, the project's
objective with windows. Secondary sources and the successor papers DPAD (Sani, Pesaran and Shanechi 2024) and IPSID
(Vahidi, Sani and Shanechi 2024) [both FULL] report that the unsupervised baseline misses behaviourally relevant
eigenvalues at small state dimension. IPSID shows that even $10^6$ samples do not fix this unless the state dimension
reaches the true total (6 against 2). That is claim 4, demonstrated but not named. None of these papers gives an
analytic condition. Their simulated nuisance eigenvalues are drawn uniformly in the unit disk, so the "slower nuisance"
case is never constructed.

Related methods that supervise with behaviour: TNDM (Hurwitz et al. 2021), CEBRA (Schneider, Lee and Mathis 2023),
dPCA (Kobak et al. 2016) and targeted dimensionality reduction (Mante et al. 2013). Mante et al. restrict to the top 12
principal components before regressing on task variables, which is itself a variance-ranked step that could remove a
weak signal. CEBRA's time-only mode "captured the major latent space structure, independent of any label input", that
is, whatever is temporally dominant. Dynamical Components Analysis (Clark, Livezey and Bouchard, NeurIPS **2019**, not
2020 as METHODS_STUDY.md cites it) maximises Gaussian predictive information of a projection. Its robustness claims
use white noise only, and it validates subspaces by decoding behaviour, on the premise the project falsified.

**How big task signals are.** The neuroscience area collected variance shares:

- Musall et al. (2019): the unique task share is 2.9% against 17.8% for uninstructed movements (widefield), and 1.8%
  against 21.2% (two-photon).
- Kobak et al. (2016): condition-independent components are 65–90% of signal variance.
- Stringer et al. (2019): 16 facial-motion dimensions explain 21% of variance.

Findling et al. (2025, *Nature*; [FULL]) decode the Bayes-optimal prior from 600 to 100 ms before the stimulus in 30%
of regions, with 1,000 pseudo-sessions per session (citing Harris 2020 on nonsense correlations). They never report the
prior's variance share or analyse its subspace, so the project's 0.2% is new rather than contradicted. The IBL
brain-wide map (2025) states that "the absence of evidence for a neural representation … cannot be taken to indicate
evidence of absence". That statement concerns regions and decoders, not subspace methods.

## 5. Identifiability, selection and estimation

The project's distinction between identifiability and recoverability is supported in every area, and each splits it
slightly differently.

- **Identifiability from temporal structure.** Second-order blind source separation (AMUSE: Tong et al. 1991; SOBI:
  Belouchrani et al. 1997; TDSEP: Ziehe and Müller 1998; Molgedey and Schuster 1994) identifies independent sources,
  up to permutation and sign, when every pair of sources differs in normalised autocovariance at some lag used. The
  condition was read in full in secondary sources (Miettinen et al. 2016, §3.1; Virta and Nordhausen 2021, Lemma 2; Pan
  et al. 2022); the original theorems were not accessible. When sources tie at every lag, only their span is
  identified. For independent AR(1) latents the condition is distinct AR coefficients rho, with no role for the variances.
  After zero-lag whitening, AMUSE is full-rank symmetrised CCA. In the project's simulation model the relevant latent is therefore
  identifiable from activity alone. The failure is selection by a rank-k objective, not identifiability. Choosing
  *which* separated source is the prior still needs an external reference. Nonlinear ICA is not identifiable without
  structure (Hyvärinen and Pajunen 1999), and temporal structure, auxiliary variables or multiple environments restore
  it (Hyvärinen and Morioka 2016; Hyvärinen, Sasaki and Turner 2019; Khemakhem et al. 2020). Locatello et al. (2019)
  prove unsupervised disentanglement impossible without inductive biases, the same logical form as Framework
  Proposition 10.1.
- **Population selection.** System identification separates the order-reduction "bias error", set by the weighting and
  present with infinite data, from finite-sample variance (Van Overschee and De Moor 1995, Section 4.4). The RL and
  contrastive literatures show objective-level selection failures (Grimm et al., Proposition 6; Tang et al., Lemma 5
  against Theorem 6; Xue et al.).
- **Estimation.** Raue et al. (2009) separate structural from practical identifiability in dynamical models. The
  BBP-type results (§6) give a hard threshold below which a population-selected component is unrecoverable from N
  samples.

No source names all three levels together. The three-level split is a defensible synthesis, not a discovery.

## 6. Finite-sample theory

### 6.1 Perturbation and phase transitions

Davis–Kahan and Wedin bounds (in the useful variants of Yu, Wang and Samworth 2015 and Cai and Zhang 2018 [FULL])
control subspace error by operator-norm error over the eigengap. Cai and Zhang's Theorem 7 covers i.i.d. CCA with
estimated whitening, where whitening error adds a term of order $p/n$.

Spiked-model theory gives sharp thresholds:

- **PCA.** Baik, Ben Arous and Péché (2005) and Paul (2007): a spike is detectable if its signal-to-noise ratio
  exceeds the square root of p/N, with the limiting eigenvector overlap displayed below this list.
- **CCA.** Bao, Hu, Pan and Zhou (2019): the squared canonical correlation must exceed the threshold displayed below
  this list. For lagged CCA at p/N = 0.1, canonical correlations below about 1/3 are
  undetectable. Bykhovskaya and Gorin give canonical-variable angles above threshold.
- **Lag-1 autocovariance with white noise.** Li, Wang and Yao (2017) give the threshold as a region involving both
  the factor's variance and its lag-1 autocovariance.
- **Spikes decouple.** With fixed-rank, fixed-strength spikes, strong spikes do not move a weak spike's threshold
  (Benaych-Georges and Nadakuditi 2011, 2012). They do matter when strengths grow with dimension (Lam, Yao and Bathia
  2011, Theorem 4; Onatski 2012; Freyaldenhoven 2022) and through finite-N leakage (Paul 2007, Theorem 5).

The PCA limiting eigenvector overlap and the CCA threshold referred to in the first two items are

$$\frac{1 - c/(\ell-1)^2}{1+c/(\ell-1)} \qquad\text{and}\qquad \sqrt{\frac{c_1c_2}{(1-c_1)(1-c_2)}}.$$

### 6.2 Temporal dependence and system identification

Basu and Michailidis (2015) bound deviations by the peak of the spectral density, so a slow nuisance inflates bounds
by $(1+\rho)/(1-\rho)$. Bartlett's effective-sample-size factor for the correlation of two AR(1) series,
$N(1-\rho_X\rho_Y)/(1+\rho_X\rho_Y)$, is the relevant one for $z$–$d$ leakage (Framework §9.3; the finite-sample area
traced it to Bartlett 1935 via Afyouni et al. 2019). Simchowitz et al. (2018) show that slow mixing need not slow
estimation of dynamics. In system identification, Oymak and Ozay (2019), Tsiamis and Pappas (2019, 2021) and Hsu,
Kakade and Zhang (2012, Theorem 6, with sample size scaling as the inverse fourth power of the smallest relevant
singular value) tie sample complexity to the smallest retained Hankel singular value. Tsiamis and Pappas (2021) show
that weakly excited directions can need samples exponential in dimension.

### 6.3 Non-monotone learning curves

"Dipping", where more data makes an evaluation metric worse because the model is misspecified and optimises a
different objective, is documented in Loog and Duin (2012) and Viering and Loog (2023, Section 6.3). Nobody has
documented it for spectral predictive estimators. Framework §9.1 gives two mechanisms: decay from chance-level overlap,
which is trivial, and the decay of a variance-ranked $p/N$ bias derived by the finite-sample area.

### 6.4 The gap

No result gives eigenvalue *and* eigenvector limits for
$\widehat C_\lambda^{-1/2}\widehat C(h)\widehat C(h)^\top\widehat C_\lambda^{-1/2}$ or its multi-horizon sum, with
heterogeneous latent autocorrelations, ridge-regularised whitening estimated from the same data, and temporally
dependent signal. Bykhovskaya and Gorin name the time-series case as their first open direction. Tieplova and Loubaton
(2021) treat past–future CCA without ridge; only their abstract and introduction were read.

## 7. Side information and remedies

| Remedy | What it needs | Precedent | Status for the project's question |
|---|---|---|---|
| Supervise the subspace with the relevant signal | A measured readout | PSID, DPAD, TNDM, CEBRA; supervised PCA (Bair et al. 2006); multi-task RRR | Established. The prior has no measured readout, but the task model supplies it, with pseudo-session nulls |
| Regress out a measured nuisance | A measurement | Anderson's partial RRR; Johansen; inputs in N4SID/CVA | Classical. The noisy-proxy, lag-structured version is unstudied (Framework §7.4) |
| Deflate an estimated nuisance | Nothing extra | Lam–Yao two-step; Peña–Poncela; Husic–Noé deflation | Established. Fails if the relevant latent mixes into the estimated nuisance |
| Penalise information about an irrelevant variable | A measurement | Chechik and Tishby 2002 | Set up but not solved for Gaussians |
| Frequency- or horizon-weighting | Knowledge of the target timescale | Enns 1984; Van Overschee–De Moor 1995, Section 5; Husic–Pande lag choice | Machinery exists. Posing it as a selection problem is open (Framework §7.3) |
| Past windows (Kalman integration) | Nothing extra | Stochastic realization; PSID uses windows | Established. Helps against fast nuisances only |
| Multiple environments | Nuisance variation across environments | ICP (Peters et al. 2016); IRM; Rosenfeld et al. 2021; Kong et al. 2022; stationary subspace analysis | Established in general. The linear, budgeted predictive version is open |
| Actions or exogenous inputs | Inputs that drive the relevant state independently of the nuisance | Efroni et al. 2022; Lamb et al. 2023; IPSID | Established with actions. The experimenter's open-loop task schedule is a possible analogue |

Rosenfeld, Ravikumar and Risteski (2021, Theorem 5.1; [FULL]) give the sharpest "diversity beats data" result: the IRM
optimum is the invariant predictor only if the number of environments exceeds the spurious feature dimension. Below
that it fails at the population level, whatever the sample size. Kong et al. (2022) identify latents whose distribution
*changes* across domains. Slow drift is itself change, so drift would be what such methods identify; that inverts the
ICP/IRM logic, in which the invariant part is the relevant one.

## 8. Nonstationarity, drift and nonsense correlations

Five bodies of work bear on the project's session-time mode. All five are from `lit_notes/07`.

**Nonsense correlations.** Yule (1926) showed that series with smooth or random-walk differences give wildly dispersed
correlation coefficients. Granger and Newbold (1974; [FULL]) found that regressing one length-50 random walk on
another rejects a true null about 75% of the time, with standard errors understated about 5.6-fold. Phillips (1986;
[ABSTRACT]) explained this with functional limit theorems: statistics built from random walks converge to random
limits rather than constants. In neuroscience, Harris ("Nonsense correlations in neuroscience", bioRxiv v1–v3, latest
2021, unpublished; [FULL]) shows that cross-validation, circular shifts, phase randomisation and detrending all fail as
nulls for slow variables. Pseudo-sessions, which need an experimenter-randomised variable such as the IBL blocks, and
session permutation are valid. The project's pseudo-session machinery follows this.

**PCA of drifting data.** Antognini and Sohl-Dickstein (2018, NeurIPS; [FULL]) show that PCA of a high-dimensional
random walk gives explained-variance ratios $6/(\pi^2k^2)$ (their eq. 12), with cosine projections (eq. 16). This needs
the walk to be high-dimensional relative to its length. A single drifting latent along one loading gives one component.
Shinn (2023, PNAS; [FULL, main text]) shows that smoothness or time shifts alone produce oscillatory "phantom" principal
components that cross-validation does not detect. Novembre and Stephens (2008) is the population-genetics precedent.
These results underlie Framework §8.2's conjecture: a drifting rather than fixed nuisance direction would consume many
dimensions, about $\sqrt{\text{variance ratio}}$ under PCA.

**Separating stationary from nonstationary structure.** Stationary subspace analysis (von Bünau et al. 2009, PRL;
[ABSTRACT]; method read in Király et al. 2012, [FULL]) finds the subspace whose mean and covariance are constant across
epochs. Its identifiability needs enough epochs (Király et al., Proposition B.36). Samek et al. (2013; [FULL]) estimate
a session-change subspace from other subjects and project it out, with small accuracy gains. This is the closest
precedent for "diversity identifies the nuisance". Flury's common principal components (1984) is the
multi-group-covariance analogue.

**Frequency-domain dimension reduction.** Brillinger's *Time Series: Data Analysis and Theory* (Chapter 9, "Principal
Components in the Frequency Domain", verified from the table of contents only) and its functional extension (Hörmann
et al. 2015, Theorem 2; [FULL]) rank directions by spectral power frequency by frequency. Hörmann et al. note in print
that a low-variance component can have high predictive value. This is the tool for Framework §7.3's dominance check.

**Cointegration.** Reduced-rank regression with unit-root components is Johansen's framework. High-dimensional versions
(Bykhovskaya and Gorin 2022, *Annals of Statistics*, "Cointegration in large VARs") deliberately *use* the dominance of
nonstationary components in lagged-covariance eigen-analysis to identify them. That is the project's nuisance problem
turned into an estimation target.

**What is missing.** The pieces above describe what nonstationary components do to correlations and to PCA, and how to
identify or remove them. None asks what a *budgeted predictive representation* recovers about a *stationary relevant*
latent when the nuisance is non-ergodic. Nor do they address the consequence that the population target becomes
random and depends on session length. That is Research Direction 2. Before pursuing it, check Johansen-type asymptotics
for reduced-rank regression with integrated regressors, which may already contain the population half.

**Information-limiting correlations.** Not a nonstationarity topic, but it belongs to the variance-versus-relevance
question (Framework §10.3). Moreno-Bote et al. (2014; [FULL]) show that population information saturates at
$1/\varepsilon$ under differential correlations, which are "very small and buried". Kanitscheider et al. (2015)
estimate them at about 1% of total correlations. Rumyantsev et al. (2020; [ABSTRACT]) report that about 90% of noise
lies in modes that do not limit coding. Decision-relevant structure can therefore sit in directions that variance-
ranked methods discard.

## 9. What remains after removing the established material

1. **The slower-nuisance case and horizon choice.** All neuroscience precedents draw nuisance dynamics at random. The
   project's empirical case, a nuisance slower than the relevant latent so that longer horizons favour it, is the
   molecular-kinetics "slow artefact" situation transplanted into neuroscience. The theoretical content is elementary
   (Framework §3.3–3.4). The empirical documentation is new.
2. **Exact per-latent closed forms for RRR, partial whitening and proxies.** These are unpublished but routine, so they
   are useful in a methods paper and not a contribution by themselves.
3. **Finite-sample thresholds for ridge-whitened lagged objectives with temporal dependence** (Framework Proposed
   theorem 9.1). This is a genuine open technical problem in random matrix theory with an identified gap (§6.4).
4. **Non-ergodic nuisances.** Random-walk-like drift makes the population target random and dependent on session
   length (Framework §8). Precedents exist for nonsense correlations and PCA of random walks (§8). Predictive
   representation learning under such nuisances, and what pooling or diversity across sessions buys, appears
   unstudied.
5. **Certifying recoverability in neural data.** The field states that absence of evidence is not evidence of
   absence. No subspace-method power analysis or planted-signal certificate exists.
6. **Relevance defined by a task model rather than a measured signal**, combined with pseudo-session inference inside
   prioritised dynamical models. No paper combines them.

`NOVELTY_AUDIT.md` turns this into claim-by-claim verdicts, and `RESEARCH_DIRECTIONS.md` into projects.

## 10. Terminology map

| Project term | Statistics | System identification and kinetics | Information theory and SSL | RL and causal representation learning | Neuroscience |
|---|---|---|---|---|---|
| Lagged RRR | Redundancy analysis; PCs of instrumental variables | Unweighted PC subspace method (window length 1) | RRR, rate–distortion with squared error (unverified) | Self-predictive / latent model learning | Communication-subspace RRR; SID (with windows) |
| Lagged CCA | Box–Tiao canonical analysis | CVA; TICA / VAC / VAMP | Gaussian IB; predictive information | Whitened self-prediction | DCA (information form) |
| Representation budget k | Rank | Model order | Information rate | Abstraction size | Latent dimensionality |
| Strong slow nuisance | Strong factor; serially correlated idiosyncratic component | Slow artefactual process | Slow but uninteresting feature | Exogenous noise; distractor; style | Slow drift; engagement / arousal mode |
| Weak relevant latent | Weak factor; low-variance predictive PC | Weakly observable state; small Hankel singular value | Task-relevant bits | Endogenous / controllable state; content | Behaviourally relevant dynamics; task variable |
| Population selection failure | Order-reduction bias | Truncation by Hankel singular value | Bottleneck dropping a dimension | Objective-level abstraction failure | "Missed unless prioritised" (DPAD) |
| Finite-sample failure | Subcritical spike | Practical non-identifiability | — | Sample complexity | Underpowered decoding |
| Nuisance proxy adjustment | Partial RRR; covariance adjustment | Inputs in N4SID/CVA; deflation | IB with side information | Exogenous-noise filtering | Movement regressors |
| Environment diversity | Multi-group / common principal components | Persistency of excitation | Augmentation and view design | Interventions; auxiliary variables | Multiple sessions or animals |
