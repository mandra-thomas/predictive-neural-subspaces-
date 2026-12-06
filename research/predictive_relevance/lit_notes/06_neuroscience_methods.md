# 06. Neuroscience methods for extracting latent structure, and whether they know that variance- or predictability-ranked extraction misses weak relevant signals

Written 2026-12-06 by a literature agent. Scope: methods that extract neural latent structure (prioritised and
supervised dynamical models, demixing and targeted dimensionality reduction, predictive and temporal
dimensionality reduction, communication subspaces), the empirical literature on task-unrelated variance
dominating neural activity, the IBL block-prior papers, and the statistical literature on detecting weak signals
and nonsense correlations. The earlier project review on slow drift, recording drift and brain state (Cowley et al.
2020, Okun 2019, Allen 2019, Kilosort4, IBL reproducibility) is deliberately not repeated.

Reading-level tags follow the shared brief: **[FULL]** means the relevant sections of the full text were read this
session; **[ABSTRACT]** means only the abstract, landing page or bibliographic metadata were checked; **[UNVERIFIED]**
means background knowledge that was not fetched.

An important access caveat comes first. The single closest prior work, Sani et al. (2021, *Nature Neuroscience*,
preferential subspace identification, PSID), could not be read in full this session. The bioRxiv preprint returned
HTTP 403 to automated fetching, the Springer/Nature page redirected to a login, the shared-it link returned an empty
page, the article is not in PubMed Central, and the US patent that mirrors it (US 11,832,953) is a scanned image with
no text layer and no PDF renderer was available. Everything said below about PSID is therefore assembled from
(i) the authors' own code and tutorial (PyPSID, read in full), (ii) the follow-up papers by the same group that
describe PSID and re-use its simulation procedure (IPSID in *PNAS* 2024 and DPAD in *Nature Neuroscience* 2024,
both read in full via PMC/Europe PMC), and (iii) the TNDM paper's description of it. Claims about the PSID main text
itself that I could not check are flagged.

---

## (a) Overview: how this area maps onto the project

The project fits lagged reduced-rank ridge regression of $x_{t+h}$ on $x_t$ to motor-cortex population activity
and asks whether the rank-$k$ input-side subspace contains the mouse's block prior. It does not: a slow
"session-time" mode with about 23% of variance wins the predictive objective, while the prior (about 0.2% of
variance) is decodable from the full population but not from the predictive subspace.

Neuroscience has a mature literature that recognises the general version of this problem. It has three strands.

The first strand is **supervised or "prioritised" latent dynamical modelling** from the Shanechi lab (PSID 2021,
IPSID 2024, DPAD 2024, BRAID 2025) and from others (TNDM 2021, CEBRA 2023). These papers start from the premise,
stated in almost the project's words, that "neural dynamics related to a given behavior often constitute a minority
of the total neural variance" (DPAD, Main), so that unsupervised dynamical models, which "aim to simply explain the
most neural variance" (DPAD, Extended Data Fig. 1 legend), can miss them at a given latent dimension. They fix it
by putting a measured behaviour signal into the objective. The mathematical object they modify is exactly the
project's object. Standard subspace system identification (SID), which PSID reduces to when its behavioural stage
is switched off, computes a singular value decomposition of the orthogonal projection of stacked future neural
activity onto stacked past neural activity. That is a multi-horizon reduced-rank regression of future on past
activity. The project's lagged RRR is its single-past-lag, single-future-lag special case (derivation in the PSID
entry below). So PSID's central demonstration, that standard SID with too few states misses behaviourally relevant
dynamics while PSID recovers them, is the same phenomenon the project found, in the same model class
(linear-Gaussian state-space models).

The second strand is **demixing and targeted dimensionality reduction** (Machens et al. 2010; Mante et al. 2013;
Kobak et al. 2016; reviewed by Cunningham and Yu 2014). It established that PCA components mix task variables and
that condition-independent (time-in-trial) variance dominates, "65–90% of the signal variance" across the dPCA
datasets (Kobak et al. 2016, Results). The answer there is again to use labels: regress onto task variables, or
demix trial-averaged data by marginalising over task parameters.

The third strand is **empirical**. Stringer et al. (2019), Musall et al. (2019) and the IBL brain-wide map (2025)
quantify how small task signals are relative to movement- and arousal-related variance. The IBL papers, together
with Harris's nonsense-correlation preprint, supply the statistical machinery (pseudo-session nulls) that the project
needs to test a weak, slowly varying, temporally autocorrelated task variable such as the block prior.

What this literature does **not** supply, as far as I could find, is: (1) an analytic account in the neuroscience
papers of *which* latents an unsupervised predictive objective selects (the eigenvalue or Hankel-singular-value
ordering), as opposed to simulations showing that it misses some; (2) analysis of the specific adversarial case
in which the nuisance is not just high-variance but *slower and more predictable* than the relevant latent, so that
lengthening the prediction horizon makes things worse; (3) a treatment of relevant latents that have no measured
behavioural readout, only a model-derived one (the block prior is defined by a Bayesian model of the task); and
(4) any principled certification, such as a planted-signal power analysis, that a given subspace method *could*
have found a signal of a given size before one concludes the signal is absent from that subspace.

---

## (b) Key sources

### B1. Preferential subspace identification (PSID)

**Reference.** Sani, O. G., Abbaspourazad, H., Wong, Y. T., Pesaran, B. and Shanechi, M. M. (2021). Modeling
behaviorally relevant neural dynamics enabled by preferential subspace identification. *Nature Neuroscience* 24(1),
140–149. doi:10.1038/s41593-020-00733-0. PMID 33169030. Preprint bioRxiv 10.1101/808154 (first posted 2019-10-17,
with authors Sani, Pesaran and Shanechi on the first version).

**Reading level.** Bibliographic details **[ABSTRACT]** (verified against Europe PMC metadata and the authors'
GitHub page). Algorithm **[FULL]** via the reference implementation `source/PSID/PSID.py` and the tutorial notebook
`source/PSID/example/PSID_tutorial.ipynb` in https://github.com/ShanechiLab/PyPSID (whose code comments cite the
paper's equation numbers, Eqs. 10–35). Main-text simulations and wording **not read** (see access caveat above).

**What the algorithm does (verified from code).** PSID fits a linear-Gaussian state-space model

$$x_{k+1} = A x_k + w_k, \qquad y_k = C_y x_k + v_k, \qquad z_k = C_z x_k + \epsilon_k,$$

where $y_k$ is neural activity, $z_k$ is behaviour and $x_k$ is the latent state. The state is split into $n_1$
"behaviourally relevant" dimensions and $n_x - n_1$ others. It builds block-Hankel matrices with horizon $i$: a past
neural matrix $Y_p$ (lags $0,\dots,i-1$), a future neural matrix $Y_f$ (lags $i,\dots,2i-1$) and the analogous
future behaviour matrix $Z_f$.

Stage 1 (code comments "Eq. (10)–(17)") forms the orthogonal projection of future *behaviour* onto past *neural*
activity, $\hat Z = Z_f Y_p^\top (Y_p Y_p^\top)^{-1} Y_p$, takes its SVD, and keeps the top $n_1$ singular
directions to define an observability factor and the behaviourally relevant states; $A_{11}$ is then fitted by least
squares on those states.

Stage 2 ("Eq. (18)–(31)") subtracts from $Y_f$ the part explained by the stage-1 states, projects the residual future
*neural* activity onto past neural activity, takes the SVD and keeps the top $n_x - n_1$ directions.

Setting $n_1 = 0$ skips stage 1 entirely; the docstring says `idSysSID = PSID(Y, Z, nx, 0, i)  # Set n1=0 for SID`.
So "standard SID" in this paper means: SVD of the orthogonal projection of future neural activity onto past neural
activity, keeping the top $n_x$ directions. The projection is the unweighted orthogonal one (`projOrth`), not the
canonical-variate (whitened) weighting.

**Connection to the project's objective (our derivation, not stated in the source).** In population terms, the
SVD of $\hat Y = Y_f Y_p^\top (Y_p Y_p^\top)^{-1} Y_p$ has left singular vectors equal to the top eigenvectors of

$$\Sigma_{fp}\,\Sigma_{pp}^{-1}\,\Sigma_{pf},$$

where $\Sigma_{fp}$ is the cross-covariance of the stacked future with the stacked past and $\Sigma_{pp}$ the
covariance of the stacked past. This is the reduced-rank regression (redundancy analysis) of the future on the past.
With one past lag ($i=1$ on the past side) and a single future lag $h$, it is exactly the brief's output-side matrix
$C(h)^\top C(0)^{-1} C(h)$ with $\lambda = 0$. Standard SID with horizon $i$ is therefore the project's lagged RRR
generalised to a stack of past lags and a stack of future horizons $1,\dots,i$ (a multi-horizon objective). It
follows that, under the brief's toy model of independent AR(1) latents with orthogonal unit-norm loadings, the SID
singular values order the latents by a horizon-summed version of the brief's RRR eigenvalue, so a weak latent is
dropped whenever $n_x$ is smaller than the number of latents with larger singular values. PSID stage 1 replaces
$Y_f$ by $Z_f$, so its ordering is by how much each latent's past predicts future *behaviour*, which no longer
depends on the latent's share of neural variance (only on whether it is estimable from the past neural data). This
is why PSID can recover a low-variance, behaviour-coupled latent at small $n_x$. I have not seen this eigenvalue
statement written down in any of the Shanechi-lab papers I could read.

**Simulation design (what could be verified).** The DPAD paper (B2) states that its linear random models are
generated "as described in our prior work", citing PSID as ref. 6, and gives the procedure (DPAD Methods, "Numerical
simulations"): neural and behaviour dimensions drawn uniformly from 5 to 10; state dimension $n_x = 16$ with
$n_1 = 4$ latent dimensions driving behaviour; eigenvalues "selected randomly as complex conjugate pairs with uniform
probability within the unit disk"; readout matrices with i.i.d. Gaussian entries; state and observation noise
covariances random positive definite, scaled; behaviour receives additional dynamics from a separate random
four-dimensional state-space model (behaviour not encoded in neural activity); behaviour signal-to-noise ratios
drawn between 0.5 and 50; 100 random models; twofold cross-validation. The PSID tutorial's example model (the one
shown in PSID Supplementary Fig. 1, according to the code comment) has 2 behaviourally relevant latent states, 2
behaviourally irrelevant latent states, and 2 states that drive behaviour but are not represented in neural activity.
**Unverified:** whether PSID's own main-text simulations used exactly these numbers; the PSID Methods were not read.

**Claims (what could be verified).** Secondary descriptions consistently report the PSID result as follows: with a
low state dimension, standard SID/NDM ("neural dynamical modelling", i.e. unsupervised) does not recover the
behaviourally relevant eigenvalues and decodes behaviour poorly, whereas PSID recovers them with $n_x = n_1$ and needs
fewer training samples; in motor cortex recordings during 3D reach-and-grasp in two monkeys, behaviourally relevant
dynamics were lower-dimensional than unsupervised models implied, and PSID revealed rotational dynamics (opposite
rotation directions for reach and return) that NDM missed (DPAD, Extended Data Fig. 6 discussion; TNDM
Introduction; GitHub README). **Unverified:** any exact wording in PSID about *why* SID misses (for example whether
the paper attributes it to variance, to predictability, or to singular-value ordering).

**Assumptions compared with ours.** Linear-Gaussian state-space model; behaviour is a *measured* signal $z_t$ linearly
read out from the state with zero lag; nuisance dynamics are random (eigenvalues uniform in the unit disk), not
specifically slower than the relevant ones; stationarity. Our setting differs in that the relevant latent (block
prior) is not measured but defined by a task model, and the dominant nuisance is a slow, near-nonstationary mode.

**What it establishes.** That in the exact model class the project uses, an unsupervised past-to-future subspace
objective with a limited state budget can miss behaviourally relevant latent dynamics, and that supervising the
subspace with the relevant signal fixes it. It is the closest neuroscience precedent for claims 1, 2 and 10, and (via
the multi-horizon stacking in SID) relevant to claims 3 and 6.

**What it does not establish (as far as could be checked).** An analytic condition for when SID misses a given
latent; the role of the nuisance's timescale relative to the relevant latent's; anything about horizons; anything
for relevant latents without a measured readout; certification of absence.

### B2. DPAD: dissociative and prioritized analysis of dynamics

**Reference.** Sani, O. G., Pesaran, B. and Shanechi, M. M. (2024). Dissociative and prioritized modeling of
behaviorally relevant neural dynamics using recurrent neural networks. *Nature Neuroscience* 27(10), 2033–2045.
doi:10.1038/s41593-024-01731-2. PMID 39242944, PMCID PMC11452342. Link:
https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11452342/fullTextXML

**Reading level.** **[FULL]** for Main/Introduction, Use-case 3, Methods ("Numerical simulations"), Discussion
paragraphs on limitations, Extended Data Fig. 1 legend, and the reference list for the variance claim.

**Relevant results.** The Introduction (headed "Main") states that "neural dynamics related to a given behavior often
constitute a minority of the total neural variance", citing refs. 28–33 (Otazu et al. 2009; Goris et al. 2014;
Sadtler et al. 2014; Allen et al. 2019; Engel and Steinmetz 2019; Stringer et al. 2019), and that to avoid "missing
or confounding" these dynamics, models must dissociate them and prioritise their learning. The Extended Data Fig. 1
legend says that prioritised methods succeed with low-dimensional states "as opposed to aiming to simply explain the
most neural variance as non-prioritized methods such as NDM do"; with low-dimensional states NDM "can explain neural
activity well" but explains behaviour much worse. In Use-case 3 (behaviour-predictive nonlinear dimensionality
reduction) the authors conclude that "behaviorally relevant dynamics can be missed or confounded unless they are
prioritized during nonlinear learning", attributing NDM's lower decoding to "the dominant dynamics in spiking and LFP
modalities" being "unrelated to the modeled behavior". The model is a multi-section RNN: the first $n_1$ states are
trained only to predict behaviour, the remaining states only to predict residual neural activity one step ahead.

**What it establishes and what it does not.** It extends the PSID message to nonlinear RNN models and real data
(motor cortex spiking and LFP, and intracranial mood decoding). It adds no theory: the Discussion notes the objective
is non-convex and that "we cannot rule out different conclusions in other scenarios and/or brain regions". Its
evidence for "misses" is empirical (simulations plus real-data decoding comparisons at fixed dimension). The minority
-of-variance premise is cited, not measured.

### B3. IPSID: intrinsic versus input-driven dynamics

**Reference.** Vahidi, P., Sani, O. G. and Shanechi, M. M. (2024). Modeling and dissociation of intrinsic and
input-driven neural population dynamics underlying behavior. *Proceedings of the National Academy of Sciences* 121(7),
e2212887121. doi:10.1073/pnas.2212887121. PMCID PMC10873612. Link: https://pmc.ncbi.nlm.nih.gov/articles/PMC10873612

**Reading level.** **[FULL]** for Introduction, Results (Figs. 1–5 text), Methods overview; Supplementary Appendix
(derivations, eigenvalue generation) not read.

**Relevant results.** The Introduction repeats that "neural dynamics of a specific behavior often constitute a minority
of the total variance in the recorded neural activity". The prioritisation test (Fig. 2) uses 100 random models with
a 6-dimensional latent state of which 2 are behaviourally relevant, driven by 2-dimensional input models, with $10^6$
training samples. The Fig. 2 legend plots the error of learning the "intrinsic behaviorally relevant eigenvalues vs.
state dimension given $10^6$ training samples"; IPSID learns them at $n_x = 2$, while the non-prioritised input model
(INDM) "required a much larger latent state dimension of 6 (true total model dimension)". The paper also reports
that IPSID "required orders of magnitude fewer training samples". A further point relevant to the project: modelling
neural activity without the measured input "mistakes the temporal structure in the input as part of the intrinsic
dynamics" (Methods), i.e., a predictive objective attributes externally imposed temporal structure to the latent
dynamics.

**What it establishes.** This is the cleanest neuroscience evidence I found for the objective-level versus
finite-sample distinction. With $10^6$ samples (effectively the population limit for these small models), the
unsupervised objective still needs the *full* state dimension to capture the relevant eigenvalues; at a smaller
budget it captures other dynamics instead. That is a representation-budget (population-objective) failure, not an
estimation failure. Separately, prioritisation also improves sample efficiency (a finite-sample effect). The paper
does not frame it in those terms and gives no theorem.

### B4. BRAID

**Reference.** Vahidi, P., Sani, O. G. and Shanechi, M. M. (2025). BRAID: Input-driven nonlinear dynamical modeling
of neural-behavioral data. International Conference on Learning Representations (ICLR) 2025. arXiv:2509.18627.

**Reading level.** **[ABSTRACT]** (arXiv abstract page, which gives the ICLR 2025 journal reference).

**Relevance.** Nonlinear, input-driven extension of IPSID/DPAD with a forecasting objective and multi-stage
optimisation that prioritises intrinsic behaviourally relevant dynamics. Same premise; no new theory visible in the
abstract.

### B5. TNDM: targeted neural dynamical modeling

**Reference.** Hurwitz, C., Srivastava, A., Xu, K., Jude, J., Perich, M. G., Miller, L. E. and Hennig, M. H. (2021).
Targeted neural dynamical modeling. *Advances in Neural Information Processing Systems* 34 (NeurIPS 2021).
arXiv:2110.14853. Proceedings page:
https://papers.nips.cc/paper/2021/hash/f5cfbc876972bd0d031c8abc37344c28-Abstract.html

**Reading level.** **[FULL]** for Introduction, Section 4.1–4.2 setup and the Discussion opening (text extracted from
the arXiv PDF); the Lorenz simulation appendix was not read in detail.

**Relevant results.** The Introduction states the motivation directly: in PCA through LFADS, "the goal is to learn a
set of latent factors that best explain neural variability. As such, there is no guarantee that the different sources
of variability present in the population activity will be disentangled in the latent space (e.g. behaviour,
arousal, thirst, etc.)". It credits PSID and criticises it for linearity and for assuming zero-lag relations between
latents and behaviour; TNDM instead allows a causal linear decoder over time from relevant factors to behaviour,
and adds a disentanglement penalty. Simulations use spike trains generated from a Lorenz system; real data are
monkey M1/PMd during centre-out reaching, where TNDM's low-dimensional relevant factors predict behaviour better
than LFADS and PSID at matched dimension "without sacrificing its fit to the neural activity" (Discussion).

**What it establishes.** Another statement of the premise and another supervised fix; no theory of when unsupervised
models miss. Note that its "behaviour" is again measured (hand position).

### B6. CEBRA

**Reference.** Schneider, S., Lee, J. H. and Mathis, M. W. (2023). Learnable latent embeddings for joint behavioural
and neural analysis. *Nature* 617(7960), 360–368. doi:10.1038/s41586-023-06031-6. PMCID PMC10172131.

**Reading level.** **[FULL]** for the sections "Joint behavioural and neural embeddings", "Hypothesis-driven and
discovery-driven analyses" and the Discussion (first 100k characters of the PMC XML).

**Relevant results.** CEBRA uses contrastive learning with either "user-defined labels (supervised,
hypothesis-driven) or time-only labels (self-supervised, discovery-driven)". The labels determine which invariances
the embedding has, and the Discussion says CEBRA "allows the user to remove this unwanted variance". Two points bear
on the project. First, time-only (self-supervised) training "captured the major latent space structure, independent
of any label input", i.e., the self-supervised temporal objective finds whatever is temporally dominant. Second, the
authors use the contrastive loss with shuffled labels as a hypothesis test: "Erroneous (shuffled) labels converge to
considerably higher loss values". The identifiability claim is that contrastive learning with auxiliary variables is
identifiable "up to a known indeterminacy" under conditions (bijective encoders; relaxed for InfoNCE). There is no
analysis of weak labels or of what a self-supervised time-contrastive embedding misses. Shuffled-label controls are
not pseudo-sessions, so they are exposed to the nonsense-correlation problem for autocorrelated labels (B17).

### B7. dPCA, and its predecessor (Machens et al. 2010)

**Reference.** Kobak, D., Brendel, W., Constantinidis, C., Feierstein, C. E., Kepecs, A., Mainen, Z. F., Qi, X.-L.,
Romo, R., Uchida, N. and Machens, C. K. (2016). Demixed principal component analysis of neural population data.
*eLife* 5, e10989. doi:10.7554/eLife.10989. PMCID PMC4887222.

**Reading level.** **[FULL]** for Introduction, "Existing approaches", "Universal features", Discussion (first 100k
characters of the XML; detailed Methods not read).

**Relevant results.** Under "Existing approaches" the authors say PCA components "can retain mixed selectivity and
therefore fail to highlight neural tuning to the task parameters", because PCA ignores the stimulus and decision
labels. Under "Universal features" they report that condition-independent components (activity that varies with
time in the trial but not with stimulus or decision) "together amount to 65–90% of the signal variance" across the
four datasets. The dPCA objective reconstructs each marginalisation of the trial-averaged data (time, stimulus,
decision, interactions) from a low-dimensional code, and each term "can be minimized separately by using
reduced-rank regression"; demixing and variance capture "generally constitute a trade-off". Component significance
uses cross-validated decoding with a shuffle null. In the Discussion, targeted dimensionality reduction (Mante et al.
2013) "yields only one component per task parameter and ignores the condition-independent components".

**Machens, Romo and Brody (2010).** Functional, but not anatomical, separation of "what" and "when" in prefrontal
cortex. *Journal of Neuroscience* 30(1), 350–360. doi:10.1523/JNEUROSCI.3276-09.2010. **[ABSTRACT]** (metadata only;
PMC full text returned errors). Not used for any specific claim here.

**Assumptions compared with ours and what it establishes.** dPCA works on trial-averaged, balanced, labelled data. It
establishes, with numbers, that task-independent time-locked variance dominates prefrontal activity, and that the
remedy is to use the labels. It is not a temporal-prediction method and says nothing about single-trial slow
nuisances or about a latent like the block prior that varies across trials rather than within them.

### B8. Targeted dimensionality reduction (Mante et al. 2013)

**Reference.** Mante, V., Sussillo, D., Shenoy, K. V. and Newsome, W. T. (2013). Context-dependent computation by
recurrent dynamics in prefrontal cortex. *Nature* 503(7474), 78–84. doi:10.1038/nature12742. PMCID PMC4121670.

**Reading level.** **[FULL]** for the main-text description of the population analysis and the Extended Data Fig. 1
legend; Supplementary Information section 6.7 (details of regression and orthogonalisation) not read.

**Relevant results.** Task variables are "mixed both at the level of single neurons" and "at the level of individual
principal components", which motivates regressing activity onto choice, motion, colour and context to define
"orthogonal, task-related axes". But the procedure contains a variance-ranked step: "To 'de-noise' the population
responses, we restricted subsequent analyses to the subspace spanned by the first 12 principal components", and the
regression coefficients were also "de-noised with principal component analysis" (Extended Data Fig. 1). No fraction
of variance along the task axes is reported, and the risk that a weak task signal outside the leading PCs is
discarded is not discussed.

**Bearing.** TDR is the canonical supervised remedy, and it still embeds the very failure mode the project studies: a
weak task variable whose loading lies mostly outside the top-variance subspace would be attenuated by the PCA
denoising step. This is a concrete, citable example of variance-ranked preprocessing inside a supervised method.

### B9. Cunningham and Yu (2014) review

**Reference.** Cunningham, J. P. and Yu, B. M. (2014). Dimensionality reduction for large-scale neural recordings.
*Nature Neuroscience* 17(11), 1500–1509. doi:10.1038/nn.3776. PMCID PMC4433019.

**Reading level.** **[FULL]** for "Basic covariance methods", "Methods with dependent variables", "Time series methods"
(first 100k characters of the PMC text).

**Relevant results.** The review's caveat on PCA is that "the low-dimensional space identified by PCA captures variance
of all types", and that PCA "can be dominated by neurons with the highest modulation depths". It recommends methods
"with dependent variables" (LDA, demixing, regression-based) when the scientist wants axes tied to task variables.
For time-series methods it warns that "a particular low-dimensional trajectory may be as much a reflection of the
dynamics model as of the data", and that GPFA's stationary dynamics model "encourages the trajectories to be smooth".
It does **not** explicitly say that PCA or GPFA miss weak task-relevant dimensions; the point is implicit in "variance
of all types" and in the recommendation of supervised methods.

### B10. Dynamical Components Analysis (DCA)

**Reference.** Clark, D. G., Livezey, J. A. and Bouchard, K. E. (2019). Unsupervised discovery of temporal structure
in noisy data with dynamical components analysis. *Advances in Neural Information Processing Systems* 32 (NeurIPS
2019), 14267–14278. arXiv:1905.09944. Note: the paper is NeurIPS **2019**, not 2020 as the task prompt said.

**Reading level.** **[FULL]** (ar5iv HTML: Sections 2.1–2.3, Section 4 and Appendices B, H, I).

**Relevant results.** DCA finds a $d$-dimensional projection $Y = V^\top X$ maximising Gaussian predictive information
between past and future windows of length $T$,

$$I^{\text{pred}}_T(Y) = \log\left|\Sigma_T(Y)\right| - \tfrac{1}{2}\log\left|\Sigma_{2T}(Y)\right|,$$

where $\Sigma_T(Y)$ is the covariance of $T$ consecutive samples of the projection (Eq. 3). It is invariant to
invertible linear transformations within the subspace. Section 2.1 argues that "PCA is prone to extracting spatially
structured noise rather than dynamics" when noise variance is comparable to or exceeds the dynamics variance, while
"DCA extracts dynamical structure even for small SNR values"; the demonstration is a 3D Lorenz attractor embedded in
30 dimensions with anisotropic noise that is *temporally white* (Appendix B.1). Neural applications: monkey M1
(109 units, decoding cursor kinematics) and rat CA1 (55 units, decoding position), where DCA beats PCA and SFA but
causal Kalman-filter and GPFA factors decode slightly better (Appendix I). The window $T$ is varied (1, 5, 20) without
a selection rule, and the authors state "extending DCA for non-stationary data is a key direction for future work".

**Bearing.** DCA is the neuroscience-facing statement of the "predictive objectives beat variance objectives" view,
and its evidence is exactly the favourable case: the nuisance is high-variance but has no temporal structure, so the
predictive objective ignores it. It does not consider a nuisance that is itself the most predictable thing in the
data (slow drift or slow state), where the same objective prefers the nuisance. In the brief's toy model, a
DCA-like canonical criterion gives each latent the value
$\sigma_i^2\rho_i^h / (\sigma_i^2 + \sigma_\epsilon^2 + \lambda)$, which goes to 1 for a slow high-SNR nuisance
regardless of how predictable the weak relevant latent is; so DCA's claimed robustness to low SNR is robustness to
*white* noise, not to *slow structured* nuisance. The paper's own limitation statement (stationarity) is the opening
for the project's result. The relationship with CCA between past and future is discussed (Section 2.3, citing
Tegmark): DCA's single projection captures almost as much past–future information as CCA's pair.

### B11. GPFA and LFADS (brief)

**References.** Yu, B. M., Cunningham, J. P., Santhanam, G., Ryu, S. I., Shenoy, K. V. and Sahani, M. (2009).
Gaussian-process factor analysis for low-dimensional single-trial analysis of neural population activity. *Journal
of Neurophysiology* 102(1), 614–635. doi:10.1152/jn.90941.2008. **[ABSTRACT]** (metadata verified; full text fetches
failed). Pandarinath, C. et al. (2018). Inferring single-trial neural population dynamics using sequential
auto-encoders. *Nature Methods* 15(10), 805–815. doi:10.1038/s41592-018-0109-9. **[ABSTRACT]** (metadata verified).

**Relevance.** Both are unsupervised, likelihood-based latent models of all shared neural variability; they are the
"NDM" class against which PSID, TNDM and DPAD position themselves. **[UNVERIFIED, background]**: GPFA's latent
dimensions are reported after an orthonormalisation that orders them by shared covariance explained, so its "top"
dimensions are variance-ranked even though the fit uses per-latent timescales. I could not fetch the GPFA text to
confirm the wording.

### B12. Communication subspaces (Semedo et al. 2019) and lagged cross-area methods

**Reference.** Semedo, J. D., Zandvakili, A., Machens, C. K., Yu, B. M. and Kohn, A. (2019). Cortical areas interact
through a communication subspace. *Neuron* 102(1), 249–259.e4. doi:10.1016/j.neuron.2019.01.026. PMCID PMC6449210.

**Reading level.** **[FULL]** for Results ("Relationship to source population activity") and STAR Methods (regression
models, factor analysis, dominant vs predictive dimensions).

**Relevant results.** V2 trial-to-trial fluctuations are predicted from V1 by reduced-rank regression of
simultaneously binned residual counts (100 ms bins; no lag between areas), with ridge as the full model and rank
chosen as the smallest within one SEM of peak cross-validated performance. The key finding for the project is that
the V2-predictive dimensions "are not well aligned with the V1 predictive dimensions nor with the largest source V1
fluctuations"; "predicting V2 fluctuations almost always required more dominant V1 dimensions than V2 predictive
dimensions". Removing V1 activity along the few V2-predictive dimensions abolished prediction (normalised
performance about $-0.005$), while removing the same number of V1's own dominant/predictive dimensions left 0.24 of
performance. Dominant dimensions come from factor analysis ordered by shared variance. The authors note the
dimension estimates "likely depend on the number of recorded neurons and trials".

**Bearing.** This is the clearest neuroscience demonstration, on data, that the subspace relevant to a downstream
readout need not be the high-variance subspace of the source population, and that RRR with a *target* other than
the source itself recovers it. In the project's language, it contrasts a target-defined subspace with a
self-prediction or variance subspace. It contains no lagged analysis. **Lagged cross-area precedent:** Gokcen, E.,
Jasper, A., Semedo, J. D., Zandvakili, A., Kohn, A., Machens, C. K. and Yu, B. M. (2022). Disentangling the flow of
signals between populations of neurons. *Nature Computational Science* 2(8), 512–525 (DLAG, a time-delayed,
multi-area extension of GPFA/probabilistic CCA). **[ABSTRACT]** (DBLP record and press summary only).

### B13. Stringer et al. (2019): spontaneous behaviours

**Reference.** Stringer, C., Pachitariu, M., Steinmetz, N., Reddy, C. B., Carandini, M. and Harris, K. D. (2019).
Spontaneous behaviors drive multidimensional, brainwide activity. *Science* 364(6437), 255 (eaav7893).
doi:10.1126/science.aav7893. PMCID PMC6525101.

**Reading level.** **[FULL]** for Results and Discussion (Methods not in the retrieved text).

**Numbers.** Sixteen dimensions of facial motion predicted "21% ± 1% SE of the total population variance" of visual
cortex activity, or 31% of the reliable spontaneous variance. "The largest dimension correlated with arousal",
and arousal variables "together accounted for approximately 50% of the variance of the first neural PC" and "11% ±
1% SE of the total variance in these 128 components". Stimulus and behaviour subspaces "overlapped in only one
dimension"; the behaviour subspace contained "11% of the total stimulus-related variance, 96% of which was
contained in a single dimension". Stimuli "added onto" ongoing activity rather than interrupting it.

**Bearing.** This establishes that the leading variance (first PC) in sensory cortex is arousal-related and that task
(stimulus) signals live in largely separate, lower-variance dimensions. It does not discuss consequences for
unsupervised latent extraction beyond calling for "careful statistical analysis" of trial-to-trial variability.

### B14. Musall et al. (2019): uninstructed movements

**Reference.** Musall, S., Kaufman, M. T., Juavinett, A. L., Gluf, S. and Churchland, A. K. (2019). Single-trial neural
dynamics are dominated by richly varied movements. *Nature Neuroscience* 22(10), 1677–1686.
doi:10.1038/s41593-019-0502-4. PMCID PMC6768091.

**Reading level.** **[FULL]** for Results and Discussion.

**Numbers.** Widefield imaging (22 sessions): task variables cvR² 17.6% but unique ΔR² only 2.9%; instructed
movements cvR² 17.3%, unique 3.6%; uninstructed movements cvR² 38.3%, unique 17.8%. Two-photon single neurons:
task unique ΔR² 1.8% versus uninstructed movements 21.2%. Uninstructed movements can occur at predictable times and
can be "masquerading as activity related to instructed movements or cognitive variables" in trial averages.

**Bearing.** Strong evidence that task signals are a small unique share of single-trial variance. The paper does not
discuss unsupervised dimensionality reduction or latent models.

### B15. Steinmetz et al. (2019): engagement (brief)

**Reference.** Steinmetz, N. A., Zatka-Haas, P., Carandini, M. and Harris, K. D. (2019). Distributed coding of choice,
action and engagement across the mouse brain. *Nature* 576(7786), 266–273. doi:10.1038/s41586-019-1787-x. PMCID
PMC6913580. **[FULL]** for the engagement section and Methods exclusion criteria.

**Relevant results.** Engagement is operationalised by trial types (go, miss, passive) that "might represent three
points along a continuum corresponding to progressively lower levels of task engagement", with a brain-wide
"engagement index"; pre-stimulus activity in neocortex and sensory thalamus decreased in task context. The paper does
not quantify engagement variance relative to choice and does not discuss satiety or slow drift; disengaged
end-of-session trials were excluded. This is relevant to the project only as evidence that engagement is a brain-wide
state signal, a candidate for the slow session-time mode.

### B16. Findling et al. (IBL, 2025): brain-wide prior

**Reference.** Findling, C., Hubert, F., International Brain Laboratory et al. (2025). Brain-wide representations of
prior information in mouse decision-making. *Nature* 645(8079), 192–200. doi:10.1038/s41586-025-09226-1. PMCID
PMC12408363. Preprint bioRxiv 10.1101/2023.07.04.547684.

**Reading level.** **[FULL]** for "Decoding the prior during the ITI", the action-kernel section, Methods (decoders,
pseudo-sessions, session-count analysis), the Extended Data Figs 8–9 legends and the reference list.

**How the prior is decoded.** Spike counts per unit in the intertrial window −600 to −100 ms before stimulus onset;
Lasso (L1) linear regression for electrophysiology ("more robust to outliers"), ridge for widefield; nested fivefold
cross-validation repeated with ten seeds, median R² reported. The target is the Bayes-optimal prior from a model of
the task (also its log odds and the true block identity; an "action kernel" prior fits behaviour best but could not be
significance-tested). Significance: for each session, 1,000 pseudo-sessions are generated by resampling block and
stimulus sequences from the task's generative process, decoding the counterfactual Bayes-optimal prior, and requiring
the actual R² to exceed the 95th percentile. Effect sizes are reported as corrected R² (actual minus null median).
Region p-values are combined across recordings by Fisher's method. The rationale for pseudo-sessions is slow drift:
"Any predictive power from X to Y_i would arise from slow drift in X unrelated to the task itself", attributed to
"drift in the Neuropixels probes" ("WFI data barely exhibit any drift"). The pseudo-session method cites Harris (2020)
as ref. 34.

**Strength.** 30.2% of regions (73/242) significant for the Bayes-optimal prior in electrophysiology (38.0% for log
odds; 19.4% for the true block prior; 25.6% in a narrower window); example ORBvl corrected R² 0.28 from 160 neurons.
Roughly ten sessions per region are needed to find 95% of the significant regions (Extended Data Fig. 9e), and with a
median of six sessions per region the authors say significance is "likely" underestimated. The prior was also
decodable from video-tracked movements in 38% of sessions; decoding the residual after removing a video-based
estimate left neural R² strongly correlated with the original (R = 0.89).

**What it says, and does not say, about weakness.** It does **not** state that the prior is small relative to other
neural variance, does not report variance explained by the prior, and contains no subspace or geometry analysis of
the prior signal. Its framing is entirely supervised decoding from the full population with a carefully constructed
null. The project's statement that the prior explains about 0.2% of MOs activity variance is therefore not
contradicted by Findling et al.; it is simply something they did not measure.

### B17. IBL brain-wide map (2025) and Harris (2020) on nonsense correlations

**Reference.** International Brain Laboratory et al. (2025). A brain-wide map of neural activity during complex
behaviour. *Nature* 645(8079), 177–191. doi:10.1038/s41586-025-09235-0. PMCID PMC12408349.

**Reading level.** **[FULL]** for the analysis overview, Discussion, and Methods sections on decoding nulls,
"Assessing significance" and the single-neuron regression model.

**Relevant results.** Four families of analysis (decoding with pseudo-session, synthetic-session or "imposter" nulls;
single-cell tests; population-trajectory distances; event-kernel encoding models) are "not expected to agree
perfectly" and are to be "collectively interpreted". Single-cell analysis "has lower statistical power than decoding"
and "may miss areas that have weak but distributed correlates of a variable". In the Discussion: "external
cue-driven responses were consistently smaller than internally generated signals", and, most directly relevant,
"the absence of evidence for a neural representation of a task variable in a given region cannot be taken to
indicate evidence of absence", which the authors tie to their deliberate use of simple analysis methods. In
"Assessing significance": "Because standard correlation analyses assume that all samples are independent, they can
produce apparently significant nonsense correlations even for signals that are completely unrelated" (citing refs.
107–108); slow drifts "can create temporal correlations across trials". The encoding model includes a block-probability
regressor, but no effect size for it was found in the parts read.

**Reference.** Harris, K. D. (2020). Nonsense correlations in neuroscience. bioRxiv preprint
doi:10.1101/2020.11.29.402719 (posted 2020-11-30, CC BY). **[ABSTRACT]** (Europe PMC record PPR245958; full text not
reachable). The abstract reports simulations of drifting signals showing that cross-validation, circular shifting,
phase randomisation and detrending can give false-positive rates up to 100%, while the pseudo-session and
session-perturbation methods perform best; it recommends building randomisation into the design.

**Bearing.** The IBL statement is the explicit "absence of evidence is not evidence of absence" sentence the task asked
for, but it is about *regions* and *simple decoders*, not about low-dimensional subspaces; no power analysis with
planted signals is given. Harris's framework is about false positives; I could not check whether it discusses power
(false negatives).

### B18. Humphries (2021): strong and weak principles of dimension reduction

**Reference.** Humphries, M. D. (2021). Strong and weak principles of neural dimension reduction. *Neurons, Behavior,
Data Analysis, and Theory* 5(2). doi:10.51628/001c.24619. arXiv:2011.08088.

**Reading level.** **[FULL]** (ar5iv text, Sections 2, 5, 8.1).

**Relevant results.** Distinguishes the "weak principle" (dimension reduction "is a convenient tool") from the "strong
principle" (it "shows us the true latent signal(s) encoded by a population"). Footnote 2 in Section 2: "When we
eliminate (many) higher dimensions as noise, we inevitably run the risk of removing elements of neural activity that
could be crucial for understanding the coding" (and computation). Evidence offered is conceptual: "soloist" neurons,
which modelling by Sweeney and Clopath suggests have the least variable stimulus responses, contribute little to a
low-dimensional projection. Proposed checks for dimensionality (scaling with population size, cross-validation,
null models) are not checks for missed weak signals.

**Bearing.** A clear conceptual statement of claim 10 for variance-based reduction, without simulation or theory.

---

## (c) Bearing on the candidate claims

**Claim 1 (predictive objectives favour statistically predictable, not task-relevant, structure).** Established in
neuroscience for the linear-Gaussian state-space case by the Shanechi-lab line (PSID, IPSID, DPAD) and stated by TNDM
and Cunningham and Yu ("variance of all types"). The objective PSID compares against, standard SID, is a past-to-future
reduced-rank regression, so this is the same objective as the project's. Evidence is simulation plus real-data
decoding; no theorem. DCA, from the other side, explicitly advertises that its predictive objective finds
"dynamical structure" rather than high-variance noise, which is the favourable half of the same statement.

**Claim 2 (strong slow nuisance can dominate weak relevant variables).** The *strong nuisance* half is established
empirically (dPCA: condition-independent variance 65–90% of signal variance; Musall: task unique ΔR² 2.9% vs
uninstructed movement 17.8%; Stringer: first PC arousal-related; IBL BWM: cue-driven responses smaller than internally
generated ones) and is the stated premise of PSID/DPAD/IPSID. The *slow* half, that the nuisance wins because it is
more predictable at long lags rather than just larger, is not analysed in any methods paper I read; PSID-style
simulations draw nuisance eigenvalues uniformly in the unit disk. Findling et al. and the IBL BWM attribute
slow drift to probe motion and use pseudo-sessions for inference, but do not connect it to subspace extraction.

**Claim 3 (changing the horizon does not guarantee recovery).** Not addressed. Standard SID already sums over horizons
$1,\dots,i$ and PSID's tutorial says the horizon $i$ "only affects the intermediate linear algebra"; DCA varies its
window $T$ without a selection rule and reports that DCA's advantage grows with $T$ on its datasets. Nobody in this
literature studies how the selected subspace changes with horizon when latents have different timescales. Open.

**Claim 4 (more data cannot fix a population-objective limitation).** Implicitly established in IPSID Fig. 2: with
$10^6$ samples, the non-prioritised model needs the full true state dimension to capture the relevant eigenvalues.
PSID/DPAD also report that prioritisation improves sample efficiency, which is a separate finite-sample effect. Neither
paper names the distinction; making it explicit would be a framing contribution, not a new fact.

**Claim 5 (better predictive performance with worse downstream representation).** Established empirically: DPAD's
Extended Data Fig. 1 legend and Use-case 3 state that non-prioritised models at low dimension "can explain neural
activity well" while decoding behaviour much worse; TNDM shows relevance can improve "without sacrificing" the neural
fit, the complementary statement. These are comparisons across models at fixed dimension, not a monotone trade-off
along one model family.

**Claim 6 (multi-horizon prediction can fail to resolve nuisance competition).** Indirectly established, because the
SID objective PSID compares against stacks horizons $1,\dots,i$ and still misses behaviourally relevant dynamics at
low $n_x$. Not studied for a slow nuisance specifically.

**Claim 7 (noisy nuisance proxies improve recovery).** The neuroscience analogue is regressing out or modelling
measured nuisance: Musall's movement regressors, Findling's "DLC prior residual", IPSID's measured inputs (which
prevent input temporal structure from being "mistake[n]... as part of the intrinsic dynamics"), and CEBRA's ability
to "remove this unwanted variance" via labels. None of these studies the *noisy-proxy* case quantitatively or shows
it beats whitening. Partially anticipated, not established.

**Claim 8 (environment diversity improves relevant-latent recovery).** Not touched by this literature, except that
dPCA and TDR rely on balanced variation of task parameters, which is a form of designed diversity.

**Claim 9 (identifiability versus recoverability).** CEBRA discusses identifiability of contrastive embeddings (up to
a known indeterminacy); PSID/DPAD discuss whether the relevant states are learned at a given dimension (recoverability)
but do not name the distinction. IPSID mentions that unmeasured inputs make full disentanglement impractical (an
identifiability issue). The explicit two-obstacle framing is not present.

**Claim 10 (weak computational signals can be overlooked by predictive population subspace methods).** Established in
neuroscience as a premise and demonstrated by simulation. The clearest statements are DPAD (2024): "neural dynamics
related to a given behavior often constitute a minority of the total neural variance" and "behaviorally relevant
dynamics can be missed or confounded unless they are prioritized", with Extended Data Fig. 1 contrasting prioritised
learning with non-prioritised methods that "aim to simply explain the most neural variance"; and, for the predictive
(dynamical) case specifically, PSID (2021), whose baseline is the past-to-future subspace objective. Conceptual
statements: TNDM 2021, Humphries 2021, Cunningham and Yu 2014. Real-data analogue for a target-defined subspace:
Semedo 2019. Evidence type: simulations (random linear state-space models) and real-data decoding comparisons at fixed
latent dimension; no analytic criterion. What is new in the project relative to this is (i) the relevant latent is a
*cognitive* variable defined by a task model with no direct behavioural readout, (ii) the competing structure is a slow
mode that is more predictable than the relevant latent, so longer horizons make recovery worse, and (iii) the
explicit eigenvalue criterion for which latents a rank-$k$ lagged RRR, CCA or PCA keeps.

---

## (d) Open problems and gaps (stated as research questions)

1. **An analytic recovery criterion for unsupervised SID.** For a linear-Gaussian state-space model with independent
   latents, give the singular values of the SID projection (orthogonal and CVA weightings, horizon $i$) in terms of
   each latent's variance, timescale and loading norm, and hence the exact condition under which a rank-$n_x$ SID
   (or lagged RRR) retains a given latent. The brief's per-latent eigenvalues are the $i = 1$ special case. The
   system-identification literature may already have this (canonical-variate singular values equal canonical
   correlations between past and future); the neuroscience papers do not state it.
2. **Timescale-adversarial nuisance.** When the nuisance is slower than the relevant latent, does any choice of
   horizon, window or weighting recover the relevant latent at a fixed budget, and how does PSID-style supervision
   with a *noisy* target behave in that regime? PSID-type simulations draw nuisance eigenvalues uniformly in the unit
   disk and never construct this case.
3. **Relevant latents defined by a model rather than measured.** PSID, DPAD, TNDM and CEBRA all require a measured $z_t$.
   The block prior is a model-derived latent (Bayes-optimal or action-kernel prior). Using it as $z_t$ in PSID is
   possible but then the analysis is supervised decoding, vulnerable to slow-drift nonsense correlations, and needs
   pseudo-session nulls for the *subspace* statistic. No paper combines prioritised dynamical modelling with
   pseudo-session inference.
4. **Certifying that a method could have found a signal.** The IBL BWM states that absence of evidence "cannot be taken
   to indicate evidence of absence", and Findling et al. estimate the number of sessions needed per region, but no
   paper offers a planted-signal power analysis for *subspace* methods: inject a synthetic latent of known variance,
   timescale and loading into real recordings and measure the probability that the rank-$k$ subspace captures it.
   The project's eigenvalue criterion predicts this curve; validating it on real data would be new.
5. **Objective-level versus finite-sample failure as a reported quantity.** IPSID's $10^6$-sample comparison shows
   both effects but does not separate them as a diagnostic. A practical test (does the relevant latent's eigenvalue
   rank improve with more data, or only with more rank?) could be proposed for neural data.
6. **Variance-ranked preprocessing inside supervised methods.** TDR restricts to the top 12 PCs before regression;
   dPCA reconstructs marginalised variance. How much of a weak, cross-trial latent like the block prior survives
   these steps has not been quantified.

---

## (e) Terminology map

The project's **relevant latent** (block prior) corresponds to "behaviorally relevant dynamics/states" (PSID, DPAD,
IPSID), "relevant factors $z_r$" (TNDM), "task parameters" or "task variables" (dPCA, TDR, IBL), "auxiliary variables"
or labels (CEBRA, DCA evaluation), and "communication subspace" content (Semedo; there the relevance is defined by a
downstream area rather than a task).

The project's **nuisance latent** (session-time mode) corresponds to "behaviorally irrelevant dynamics" or "other
neural dynamics" (PSID, DPAD), "irrelevant factors $z_i$" (TNDM), "condition-independent components" (dPCA), "dominant
dimensions" (Semedo), "unwanted variance" (CEBRA), "uninstructed movements" (Musall), "arousal dimension"
(Stringer), "engagement" (Steinmetz), and "slow drift" or "drift in the Neuropixels probes" (Findling, IBL BWM,
Harris).

The project's **predictive subspace objective** (lagged RRR) corresponds to "standard subspace identification (SID)"
or "neural dynamical modeling (NDM)", i.e., PSID with $n_1 = 0$; the multi-step version is the SVD of the
"projection of future neural activity onto past neural activity". DCA's "predictive information" corresponds to the
project's CCA variant.

The project's **representation budget** $k$ corresponds to "latent state dimension $n_x$" (PSID/DPAD) and "number of
factors".

**Recoverability** corresponds to "learning the behaviorally relevant eigenvalues" at a given $n_x$ (PSID/IPSID) or
"behavior decoding at low dimension" (DPAD, TNDM). **Identifiability** is used in CEBRA in the ML sense ("true model
parameters can be determined, up to a known indeterminacy").

**Supervised fixes** go by "prioritization" and "dissociation" (Shanechi lab), "targeted" (TNDM, TDR), "demixing"
(dPCA), "hypothesis-driven" (CEBRA) and "methods with dependent variables" (Cunningham and Yu).

**Null construction** for autocorrelated task variables is called "pseudo-sessions" (Harris; Findling; IBL),
"synthetic sessions" (from a fitted behavioural model) and "imposter sessions" (IBL BWM, for continuous variables).
