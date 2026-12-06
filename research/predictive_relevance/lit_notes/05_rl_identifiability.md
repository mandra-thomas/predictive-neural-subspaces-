# Literature notes 05: task-relevant representation in RL, and identifiability / multi-environment representation learning

Written 2026-12-06 by the literature agent for area 05. Every bibliographic detail below was checked against a page
fetched in this session (arXiv abstract page, PMLR/NeurIPS/ICLR proceedings page, Crossref record of the DOI, or the
author's PDF). Reading levels are tagged **[FULL]** (relevant sections of the full text read this session),
**[ABSTRACT]** (abstract, landing page or metadata only) or **[UNVERIFIED]** (not fetched; listed separately at the end).
When a sentence goes beyond what a paper states, it is marked as my inference or as a translation into the project's
notation.

---

## (a) Overview: what these two literatures are about and how they map onto the project

### The project's question in the language of these fields

The project fits a rank-$k$ lagged reduced-rank ridge regression of $x_{t+h}$ on $x_t$ and asks whether its encoder
subspace recovers a weak, computationally meaningful latent (the block prior) or a strong, slow nuisance (session-time
drift). Both bodies of literature reviewed here have studied the same tension under different names.

**Reinforcement learning (RL) representation learning** asks which features of an observation an agent should keep.
The classical answer (state abstraction, bisimulation, value equivalence) is that a representation should keep exactly
what is needed to predict *reward* and the *future of the kept features themselves under the agent's actions*. A large
recent literature on "exogenous noise" or "distractors" shows, partly formally and partly empirically, that objectives
which predict future observations (reconstruction, next-frame prediction, forward models in observation space,
contrastive temporal objectives) keep predictable variables that the agent cannot control and that do not affect
reward. This is the RL version of the project's claim 1. The RL fix is always to inject a signal the observations alone
do not contain: reward (bisimulation, DeepMDP, value equivalence, TIA, Denoised MDP) or actions (multi-step inverse
models: PPE, AC-State, ACRO, and the linear "exogenous subspace" method of Dietterich et al.). There is now also a
clean *impossibility* result for the action-free case: Misra et al. (ICLR 2024) prove that from video alone
(observations without actions) one cannot tell which of several statistically identical factors is the controllable
one, so no amount of video data suffices.

A second RL line, the analysis of **self-predictive learning** (Tang et al. 2023; Khetarpal et al. 2025; Le Lan et al.
2023; Ni et al. 2024), is the closest analytic cousin of the project's linear analysis. In an idealised tabular/linear
setting these papers show that predicting one's own next latent with an orthonormality constraint selects the top-$k$
eigenvectors (or singular vectors) of the transition matrix, i.e. the most persistent modes of the dynamics, without
any reference to reward. Monte Carlo value-style prediction with generic targets selects the top singular vectors of
the successor representation, which weights slow modes even more heavily. None of these papers asks what happens when
a slow mode is task-irrelevant; they simply note (in passing) that the self-prediction loss is "not grounded" in
reward.

**Identifiability / causal representation learning** asks when a latent variable model's latents are determined by
the distribution of observations at all. The core results are negative for i.i.d. data (Hyvärinen and Pajunen 1999;
Locatello et al. 2019) and positive once extra structure is supplied: temporal dependence (TCL, PCL, SlowVAE,
LEAP), an observed auxiliary variable whose different values modulate the latent distributions (Hyvärinen, Sasaki and
Turner 2019; iVAE; Kong et al. 2022), paired views sharing a content block (von Kügelgen et al. 2021; Zimmermann et
al. 2021; Daunhawer et al. 2023), or sparse mechanisms (Lachapelle et al. 2022). The **invariance / multi-environment**
literature (ICP, IRM, anchor regression, and the RL adaptation by Zhang et al. 2020) asks a closely related question
for prediction: when does heterogeneity across environments identify the stable (causal) predictors? These results
share a striking feature that bears directly on claim 8: the required *number and diversity of environments* is a
condition that no amount of data from too few environments can replace (ICP returns the empty set with one
environment; IRM's population optimum uses spurious features whenever the number of environments $E$ is at most the
spurious dimension; iVAE and its relatives need $nk+1$ or $2n+1$ sufficiently different values of the auxiliary
variable).

Finally, the **structural versus practical identifiability** distinction of systems biology (Raue et al. 2009) makes
explicit a two-way split (does the model's output distribution determine the parameter at all, versus is the data
informative enough to pin it down), which maps onto the project's identifiability versus finite-sample estimation. The
project's middle category, "the population objective under a rank budget selects something else even though the
target is identifiable", appears in these literatures but is rarely named as a category of its own (closest: Grimm et
al. 2020, Proposition 6; Locatello et al. 2019 on "inductive biases of models"; Tang et al. 2023 on critical points
versus maximisers).

### A useful linear bridge: the project's encoder is a truncated second-order blind source separation

One observation that is not in any single paper but follows from sources read here organises much of this file. In
the project's linear-Gaussian simulation, with independent AR(1) latents of lag-1 autocorrelation $\rho_i$ and
loadings $L$, the lagged covariances are

$$
C(h) = L\,\mathrm{diag}(\sigma_i^2 \rho_i^{h})\,L^\top \quad (h \ge 1), \qquad C(0) = L\,\mathrm{diag}(\sigma_i^2)\,L^\top + \sigma_\varepsilon^2 I .
$$

The classical second-order source separation methods AMUSE (Tong et al. 1991) and SOBI (Belouchrani et al. 1997),
as reviewed by Pan et al. (2022, Section 2), whiten the data with $C(0)^{-1/2}$ and then eigendecompose (AMUSE) or
jointly diagonalise (SOBI) the whitened symmetrised lagged covariances; the separating matrix is "uniquely defined
only if all the eigenvalues" of the whitened lag-$\tau$ autocovariance are distinct (Pan et al. 2022, Section 2). That
eigendecomposition is, up to symmetrisation, the full-rank version of the project's CCA objective. So in the project's
own model the block prior is *identifiable* (from second-order statistics alone, whenever its autocorrelation differs
from the other latents'), and the failure the project documents is one of *recoverability*: the rank-$k$ truncation
keeps the components with the largest canonical correlations, and the prior is not among them. This is the cleanest
available illustration of claim 9, and it is built entirely from classical material. (Caveats: the basic SOS results assume a
square, noise-free mixing. Pan et al. 2022, Section 3.8, discuss the "external noise model" $x_t = \mu + A z_t +
\varepsilon_t$ with a $p \times q$ mixing matrix and white Gaussian noise, which is exactly the project's simulation
model and which they note is the econometric dynamic factor model; there the signal subspace dimension $q$ must be
estimated, and the recovered signals "will always be contaminated by noise". I did not read the identifiability
conditions for that model in detail.)

---

## (b) Source entries

### Part I. RL: state abstraction, value equivalence, exogenous noise, self-predictive spectra

#### I.1 Li, Walsh and Littman (2006). Towards a unified theory of state abstraction for MDPs. ISAIM 2006. [FULL]

Link: http://anytime.cs.umass.edu/aimath06/proceedings/P21.pdf (author PDF in the ISAIM 2006 proceedings; read all
pages relevant to Sections 3.1 to 3.4).

Definition 3 lists five exact abstractions of a finite MDP, ordered from finest to coarsest. The finest,
*model-irrelevance* $\phi_{\text{model}}$, requires that two aggregated states have equal expected reward for every
action and equal probability of transitioning into every abstract class; it "preserves the one-step model (e.g.
bisimulation)". The others preserve $Q^\pi$ for all policies, $Q^*$, the optimal action with its value, or only the
optimal action. Theorem 2 proves the chain $\phi_0 \succeq \phi_{\text{model}} \succeq \phi_{Q^\pi} \succeq \phi_{Q^*}
\succeq \phi_{a^*} \succeq \phi_{\pi^*}$. Theorem 3 shows the four finer abstractions preserve optimal policies under
planning, and Theorem 4 analyses Q-learning convergence (fails or chatters for the two coarsest).

What it establishes for us: the RL notion of "relevant information" is defined *relative to reward and to the
abstraction's own dynamics*. A formal corollary that I derive directly from Definition 3 (it is not stated in the
paper) is important for the unsupervised setting: if reward is constant, the one-class abstraction satisfies the
model-irrelevance conditions trivially (reward is equal, and every state transitions into the single class with
probability one). So without reward, "keep what predicts its own future" does not single out any non-trivial
representation; which non-trivial representation an unsupervised objective returns is decided by its non-collapse
constraint and capacity, not by relevance. Efroni et al. (2022, Appendix A.2, Claim 2) make the same point for
bisimulation.

Assumptions versus ours: finite, fully observed MDPs, exact equalities; no latent-variable or noise model.

#### I.2 Givan, Dean and Greig (2003). Equivalence notions and model minimization in Markov decision processes. *Artificial Intelligence* 147(1-2):163-223. [ABSTRACT]

Verified via Crossref for DOI 10.1016/S0004-3702(02)00376-4 (publisher page refused automated access). This is the
source of the bisimulation (stochastic bisimilarity) notion that Li et al. call model-irrelevance; I rely on Li et al.'s
and Ni et al.'s restatements rather than having read it.

#### I.3 Ferns, Panangaden and Precup (2004). Metrics for finite Markov decision processes. UAI 2004, pp. 162-169. [ABSTRACT]

arXiv:1207.4114 (abstract page lists the UAI 2004 report number UAI-P-2004-PG-162-169). Introduces bisimulation
metrics, a quantitative relaxation where distance zero implies bisimilarity, with bounds relating metric distance to
differences in optimal value. This is the base of DeepMDP and DBC below.

#### I.4 Abel, Hershkowitz and Littman (2016). Near optimal behavior via approximate state abstraction. ICML 2016, PMLR 48:2915-2923. [ABSTRACT]

Approximate versions of the Li et al. abstractions (aggregate states whose $Q^*$, model, etc. are within
$\varepsilon$), with polynomially bounded value loss. Relevant only as the "approximate" version of the reward-anchored
abstraction hierarchy.

#### I.5 Farahmand, Barreto and Nikovski (2017). Value-aware loss function for model-based reinforcement learning (VAML). AISTATS 2017, PMLR 54:1486-1494. [ABSTRACT]

The abstract argues that log-likelihood (maximum-likelihood) model fitting is "excessive" because it ignores the
decision problem, and proposes a loss that weights model errors by their effect on value. This is the earliest formal
statement of "fit the model only where it matters for the task", the antithesis of fitting a rank-limited dynamics
model by least squares.

#### I.6 Grimm, Barreto, Singh and Silver (2020). The value equivalence principle for model-based reinforcement learning. NeurIPS 2020 (Advances in NeurIPS 33). [FULL]

arXiv:2011.03506; read Sections 3 to 5.

Two models are value equivalent with respect to a set of policies $\Pi$ and functions $\mathcal V$ if their Bellman
operators agree on all those pairs (Definitions 1-2). The set of value-equivalent models shrinks as $\Pi$ or
$\mathcal V$ grows (Property 3) and collapses to the true model when both span everything (Property 2, Remark 4);
Proposition 5 bounds the dimension of the remaining model set by $|\mathcal S|(|\mathcal S||\mathcal A| - mk)$ for $m$
pointwise linearly independent policies and $k$ linearly independent functions. Two results are directly relevant:

- **Proposition 6** shows that even when a value-equivalent model exists inside the candidate class, the
  maximum-likelihood estimate need not be one of them. This is precisely a "population-objective selection" failure:
  the target is attainable in the class but the objective does not select it.
- **Section 5** fits *rank-constrained* transition models (four rooms, catch, cart-pole) and finds that
  value-equivalent models beat maximum-likelihood models, with the gap largest when capacity is most restricted.

Mapping to the project: the project's reduced-rank regression is a rank-constrained least-squares (Gaussian
maximum-likelihood) model of the dynamics. Grimm et al. show, in RL, that how such a model allocates a limited rank is
determined by the loss, and that likelihood allocates it to what is predictable rather than to what matters for the
chosen functions. What it does not give: any eigenvalue-level characterisation of which directions maximum likelihood
keeps; no latent-variable noise model.

#### I.7 Lehnert and Littman (2020). Successor features combine elements of model-free and model-based reinforcement learning. *JMLR* 21(196):1-53. [FULL]

arXiv:1901.11437; read Sections 2 to 4. (The prompt's "reward-predictive representations" paper.)

Section 2.2, Equation 5, defines a representation as *reward-predictive* if expected reward after any action sequence
is a function of the representation and the actions; such representations "need to encode information about both the
transition and reward functions" and are policy-independent. Theorems 1 and 2 show that one-hot representations
satisfying the linear action model or linear successor feature model conditions generalise only across bisimilar
states; Theorems 3 and 4 bound reward-sequence and value errors; Section 4.2 shows real-valued reward-predictive
representations can be coarser than bisimulation. The training loss (Equation 31) always includes a reward term.

Relevance: confirms that in RL the "predictive" representation of interest is predictive of *reward sequences*, not of
observations. The paper does not analyse the reward-free case.

#### I.8 Gelada, Kumar, Buckman, Nachum and Bellemare (2019). DeepMDP: learning continuous latent space models for representation learning. ICML 2019, PMLR 97:2170-2179. [FULL]

arXiv:1906.02736; read Sections 2 to 5 and 8.

The latent model is trained with a reward loss and a latent transition loss (Section 2.2, Equations 1-2). Theorem 3
bounds bisimulation distance by latent distance plus the losses; Theorem 1 says states with different values cannot be
merged when losses are zero. Two observations are on point:

- Section 8.1: "If the deep state representation is uniformly zero, the transition loss will be zero as well; this is
  an easily-discovered local optimum." The reward loss is what prevents collapse.
- Section 8.5: next-observation prediction and reconstruction did worse as auxiliary losses because "accurately
  modeling Atari 2600 frames ... forces the representation to encode irrelevant information".

This is an informal (empirical) statement of claim 1, with the formal guarantee resting entirely on the reward term.

#### I.9 Zhang, McAllister, Calandra, Gal and Levine (2021). Learning invariant representations for reinforcement learning without reconstruction (DBC). ICLR 2021 (oral; arXiv comment). [FULL]

arXiv:2006.10742; read Sections 1, 4, 5 and Appendix A.

Deep bisimulation for control trains an encoder so that latent $\ell_1$ distances match reward difference plus
discounted 2-Wasserstein distance between latent transition distributions (Section 4, Equation 4). Theorem 4 (with
proof in Appendix A) says the representation encodes the causal ancestors of reward and gives zero bisimulation distance
to states differing only in factors outside them; Theorem 3 is cited from Zhang et al. (2020). Section 4: task-irrelevant
details "are still important for reconstruction"; Section 1: reconstruction-based models "represent all dynamic
elements they observe in the world". The distractors are natural videos (temporally correlated) and "easy-to-predict"
ideal-gas circles. No formal result about what reconstruction keeps, and no analysis of the zero-reward case, where the
reward term vanishes and the target reduces to the transition term (my observation; by Li et al. this admits collapse).

#### I.10 Fu, Yang, Agrawal and Jaakkola (2021). Learning task informed abstractions (TIA). ICML 2021, PMLR 139:3480-3491. [FULL]

arXiv:2106.15612; read Sections 1, 3 and 6.

The Task Informed MDP (Section 3) splits the latent into a task part $s^+$ (reward depends only on it) and a distractor
part $s^-$ with independent action-conditioned dynamics; both render the observation. The objective (Equation 4)
reconstructs from both, predicts reward from $s^+$, and adversarially removes reward information from $s^-$.

Most relevant here is Section 1 and Figure 1: in Cheetah Run with a complex video background, the reconstruction-based
world model (Dreamer) needs monotonically more capacity, and the authors conclude that "excess model capacity is
devoted to representing background information"; they summarise the trade-off as "reconstruction captures too much
information, whereas reward-prediction captures too little." This is the closest RL analogue of the project's finding
that a rank budget is consumed by a strong nuisance (claim 2). It is empirical only; Section 6 states the factorised
dynamics assumption may be too strong, and there is no identifiability guarantee.

#### I.11 Wang, Du, Torralba, Isola, Zhang and Tian (2022). Denoised MDPs: learning world models better than the world itself. ICML 2022, PMLR 162:22591-22612. [FULL]

arXiv:2206.15477; read Sections 1 to 3 and 5.

Sections 1-2 and Figures 1-2 classify information by two binary properties: controllable or not, reward-relevant or
not, with only the controllable and reward-relevant part ($x$) kept for control. The objective (Equations 1-4) is a
variational world model with a regulariser that minimises $I(x; s \mid a)$, i.e. keeps $x$ minimal. Section 2.3: a
reconstruction-based single-latent world model "necessarily contains all types of information". Section 3 is notable
for an explicit *non-identifiability admission*: the same dynamics and rewards "can be decomposed ... in many different
ways", and $x$ "may even contain all information in the raw state"; the minimality regulariser is introduced exactly to
select among the equivalent decompositions. That is the RL literature recognising that the split into relevant and
irrelevant latents is not determined by fit alone and must be selected by an extra criterion.

#### I.12 Efroni, Misra, Krishnamurthy, Agarwal and Langford (2022). Provably filtering exogenous distractors using multistep inverse dynamics. ICLR 2022. [FULL]

ICLR title verified on the ICLR 2022 virtual poster page (OpenReview id RQLLzMCefQu); arXiv:2110.08847 has the title
"Provable RL with exogenous distractors via multistep inverse dynamics". Read Sections 1 to 5, Appendices A and B.

Definition 1 (Section 2) defines the **Exogenous Block MDP (EX-BMDP)**: latent $z = (s, \xi)$ with a small endogenous
part $s$ and an arbitrary exogenous part $\xi$ whose dynamics do not depend on actions or on $s$,

$$
T(z' \mid z, a) = T(s' \mid s, a)\, T_\xi(\xi' \mid \xi),
$$

and a block (decodable) emission. The objective is reward-free exploration (a policy cover). Section 3 and Appendix A
catalogue failures of existing objectives:

- noise-contrastive learning (HOMER) over-splits states by exogenous value (Appendix A.1, Claim 1, with deterministic
  exogenous dynamics);
- one-step inverse dynamics can merge distinct endogenous states (Appendix A.3, Proposition 1);
- bisimulation without reward can merge everything into one state (Appendix A.2, Claim 2);
- Bellman rank, and hence OLIVE's sample complexity, can scale with the size of the exogenous state space (Appendix
  A.4, Proposition 2);
- FLAMBE-style observation-space dynamics modelling must model the exogenous state (Appendix A.5, informal argument
  only);
- autoencoding prefers high-entropy irrelevant noise (Appendix A.6, informal only).

Theorem 1 gives a sample complexity for Predictive Path Elimination (PPE) that depends on the number of endogenous
states $S$, not on $|\Xi|$ or the observation space, under near-deterministic endogenous dynamics (Assumption 1) and
realisability (Assumption 2). The mechanism is entirely action-based: PPE learns to predict which open-loop action
path produced an observation; Appendix B, Proposition 3, shows open-loop policies are "endogenous" and preserve the
factorisation of the state distribution, while non-endogenous policies can break it.

Status for claim 1: the strongest *formal* failure results here are for contrastive learning, one-step inverse
models, reward-free bisimulation and Bellman rank. The statement "forward/observation prediction captures exogenous
noise" is given only informally (A.5, A.6). The formal version for forward models appears later in Misra et al. (2024),
entry I.15.

#### I.13 Lamb, Islam, Efroni, Didolkar, Misra, Foster, Ogunmolu (Molu), Chari, Krishnamurthy and Langford (2023). Guaranteed discovery of control-endogenous latent states with multi-step inverse models (AC-State). *Transactions on Machine Learning Research*, February 2023. [FULL]

arXiv:2207.08229 (the arXiv page lists the seventh author as "Lekan Molu"; Microsoft Research's TMLR listing gives
"Olalekan Ogunmolu"). Read Sections 2 to 5 and 7.

Definition 3.1 restricts the EX-BMDP to deterministic control-endogenous dynamics. The AC-State loss (Equation 1) is
$-\log P(a_t \mid f(x_t), f(x_{t+k}); k)$, predicting the first action from the current and a $k$-step-ahead
observation, with the encoder chosen to have minimal range among loss minimisers (Equations 2-3) and implemented via a
bottleneck (Equation 4). Proposition 5.1: under an endogenous data-collection policy the Bayes-optimal action predictor
depends on observations only through the endogenous state. Theorem 5.1: under bounded diameter (Assumption 3.1) and a
high-coverage endogenous policy, the true endogenous partition is the *coarsest* partition consistent with the
objective. Section 7 lists the limits: deterministic endogenous dynamics; exact recovery relies on the bottleneck
finding the coarsest solution. Section 2 (footnote 1) argues autoencoders and generative models encode distractors; the
evidence for forward and contrastive baselines is empirical (Appendix A.2, Table 2).

Note the internal identifiability/recoverability distinction: Theorem 5.1 is about the *set* of objective minimisers
(identifiability given the objective), while selecting the right element of that set is delegated to the bottleneck.

#### I.14 Levine, Stone and Zhang (2024). Multistep inverse is not all you need. RLC 2024 (arXiv comment). [ABSTRACT]

arXiv:2403.11940. Reports cases where AC-State "will fail to learn a correct latent representation" of the
controllable state, and adds a latent forward-dynamics loss (ACDF) with a recovery guarantee for a large class of
EX-BMDPs. Relevant as evidence that even action-based objectives have objective-level failure modes. Venue taken from
the arXiv comment only; I did not find the RLC proceedings page.

#### I.15 Misra, Saran, Xie, Lamb and Langford (2024). Towards principled representation learning from videos for reinforcement learning. ICLR 2024. [FULL]

Verified on the ICLR 2024 proceedings page; arXiv:2403.13765v1 read for the main text and Appendix B.3.

This is the single most relevant RL paper for the question "does the RL mathematics transfer when there are no
actions?". The setting is an EX-BMDP, but the representation is pre-trained on *video*: observation sequences without
actions or rewards. The objectives analysed are forward modelling and temporal contrastive learning (autoencoding only
empirically).

*Positive result (Theorem 1, with Theorem 2 comparing margins).* With only i.i.d. observation noise and no exogenous
process, and under data coverage with noise-free data policies (Assumption 1), realisability (Assumption 2) and a
positive margin (Assumption 3), forward modelling and temporal contrastive learning recover the latent state up to a
bijection.

*Lower bound (Theorem 3).* With temporally correlated exogenous noise, for any decoder whose number of distinct outputs
satisfies

$$
L \le 2^{1/(4\varepsilon) - 1},
$$

no algorithm achieves $\varepsilon$-optimal downstream behaviour, *regardless of the amount of video data or online
episodes*. The hard family (Appendix B.3) has $d$ binary factors. In instance $i$, factor $i$ is endogenous
(deterministically driven by the action) and the other $d-1$ are exogenous, each flipping with probability $p$; reward
depends only on the endogenous factor; and the data policy chooses actions with probabilities matching $p$. The paper
states that "all MDP instances in such a family will have an identical video data distribution", so the video cannot
reveal which factor matters. Main-text gloss: "without the action information, it is impossible for the learning agent
to distinguish between endogenous states and exogenous noise."

This is a formal non-identifiability result for the action-free case: the relevant factor and the nuisance factors
generate identical observation distributions, so the obstacle is identifiability, not optimisation or sample size, and
the only way out is a compact representation large enough to keep everything (exponential in $1/\varepsilon$), i.e. a
representation budget. In the project's terms it shows claims 1, 4 and 9 at once in a discrete model. The authors also
note that latent-action methods can fail because "the latent actions can capture exogenous noise" when it is more
predictive of observation changes.

#### I.16 Islam, Tomar, Lamb, Efroni, Zang, Didolkar, Misra, Li, van Seijen, Tachet des Combes and Langford (2023). Principled offline RL in the presence of rich exogenous information (ACRO). ICML 2023, PMLR 202:14390-14421. [ABSTRACT]

The PMLR title differs from the arXiv title ("Agent-controller representations: principled offline RL with rich
exogenous information", arXiv:2211.00164). Multi-step inverse models in the offline setting, reward-free; the abstract
says "contemporary representation learning techniques can fail" when exogenous noise is complex and time-dependent.

#### I.17 Dietterich, Trimponias and Chen (2018). Discovering and removing exogenous state variables and rewards for reinforcement learning. ICML 2018, PMLR 80:1262-1270. [FULL]

arXiv:1806.01584; read Sections 2 to 4.

The closest *linear* method in the RL exogenous-noise literature. State $s = (e, x)$ with $x$ exogenous if
$P(e', x' \mid e, x, a) = P(x' \mid x)\,P(e' \mid x, e, a)$ (Section 2); reward additively decomposes; Theorem 1 and
Lemma 1 show the endogenous MDP has the same optimal policies. The discovery problem (Section 4, Equation 9) seeks the
*largest* exogenous projection subject to conditional independence of its next value from the action (and endogenous
state). The linear instantiation (Equations 10-12) maximises the variance of $W_x^\top s'$ over orthonormal $W_x$
subject to a partial-correlation constraint with the action, solved by manifold optimisation. Theorem 3 gives a
variance-covariance condition under which removing the exogenous reward speeds Monte Carlo evaluation.

Relevance: this is "regress out a high-variance subspace that is provably unaffected by the agent's inputs", the RL
cousin of the project's nuisance-regression idea (claim 7). The criterion is defined through actions; my inference
(not stated in the paper) is that with no action variation the constraint is vacuous and the method would declare the
highest-variance subspace exogenous.

#### I.18 Efroni, Kakade, Krishnamurthy and Zhang (2022). Sparsity in partially controllable linear systems. ICML 2022, PMLR 162:5851-5860. [ABSTRACT]

arXiv:2110.06150. Linear dynamical systems where many state variables "evolve exogenously, independent of the control
inputs"; structural results identify which variables are irrelevant to optimal control. Listed as the linear-systems
counterpart of the EX-BMDP; I did not read the theorems.

#### I.19 Zhang, Lyle, Sodhani, Filos, Kwiatkowska, Pineau, Gal and Precup (2020). Invariant causal prediction for block MDPs. ICML 2020, PMLR 119:11214-11224. [FULL]

arXiv:2003.06016; read Sections 1 to 5, 7 and Appendix B. The RL bridge to Part II.

A family of block MDPs shares latent states, dynamics and reward, and differs in observations; each training
environment is an intervention on an observation variable (Assumption 3). Theorem 1: the causal ancestors of reward give
a model-irrelevance abstraction in every environment (ancestors, not parents, because return depends on multi-step
dynamics). Appendix B, Proposition 1: in the linear case, invariant causal prediction identifies that set if the
environments satisfy ICP's identifiability conditions; otherwise a spurious variable can look valid. Section 4: with a
single environment, learning a minimal representation "may not always be possible"; Section 7.1.2: a single environment
gives "no way to disentangle what is causal in terms of dynamics, and what is not". This is the RL statement of claim 8,
with the relevant variable defined by reward.

#### I.20 Tang, Guo, Richemond, Ávila Pires, Chandak, Munos, Rowland, Gheshlaghi Azar, Le Lan, Lyle, György, Thakoor, Dabney, Piot, Calandriello and Valko (2023). Understanding self-predictive learning for reinforcement learning. ICML 2023, PMLR 202:33632-33656. [FULL]

arXiv:2212.03319; read Sections 1 to 6 and Appendices D and G.

Setting (Section 2): reward-free finite MDP under a fixed policy, one-hot states, representation $\Phi \in
\mathbb R^{|\mathcal X| \times k}$ and latent predictor $P \in \mathbb R^{k\times k}$, loss (Equation 1)

$$
\mathbb E\,\big\| P^\top \Phi^\top x - \Phi^\top y \big\|^2, \qquad x \sim d,\; y \sim P^\pi(\cdot \mid x),
$$

trained with semi-gradient (stop-gradient on the target) and a faster predictor.

Theorem 1 shows that the Gram matrix $\Phi^\top\Phi$ is conserved by these dynamics, so the representation does not
collapse. Lemma 5 shows that when $P^\pi$ is real diagonalisable, any orthonormal $\Phi$ spanning $k$ of its
eigenvectors is a critical point; there are other critical points too, and a two-state example converges to a
non-eigenvector one. Theorem 6 assumes $P^\pi$ symmetric (with orthonormal initialisation and uniform state
distribution, Assumptions 3-4) and shows that the trace objective

$$
f(\Phi) = \mathrm{Tr}\big[(\Phi^\top P^\pi \Phi)^\top (\Phi^\top P^\pi \Phi)\big]
$$

is non-decreasing along the dynamics, and that its maximiser spans the top-$k$ eigenvectors of $P^\pi$ ranked by
absolute eigenvalue; the paper calls this a principal-subspace analysis of the transition matrix. Convergence to the
maximiser is not proven. Section 5 shows that a bidirectional variant performs a singular value decomposition of
$P^\pi$ (Theorem 11, assuming $P^\pi$ doubly stochastic, Assumption 9).

What it says about budgets and relevance: the selection criterion is the eigenvalue magnitude of the dynamics alone;
Section 1 notes that unlike value learning, the self-prediction error is not grounded in reward. Neither the main text
nor the appendices I read discuss reward-irrelevant persistent features.

Translation into the project's notation (my derivation, not the paper's): for a reversible chain, an eigenvector of
$P^\pi$ with eigenvalue $\lambda$ is a feature whose lag-1 autocorrelation under the stationary distribution is
$\lambda$, and the constraint $\Phi^\top\Phi = I$ with uniform $d$ is a whitening constraint. Tang et al.'s objective is
therefore the sum of squared lag-1 autocorrelations of whitened features, the same criterion as the project's CCA
objective in the noise-free, ridge-free limit, where each latent contributes $\rho_i^{2}$ (squared canonical correlation).
Self-predictive RL thus selects the *slowest* modes irrespective of their variance or reward relevance. A slow
session-time drift would beat a faster block prior under this objective whenever its autocorrelation is larger, which
is the project's observation, now seen to be the default behaviour of a widely used RL auxiliary loss.

#### I.21 Khetarpal, Guo, Ávila Pires, Tang, Lyle, Rowland, Heess, Borsa, Guez and Dabney (2025). A unifying framework for action-conditional self-predictive reinforcement learning. AISTATS 2025, PMLR 258:181-189. [FULL]

arXiv:2406.02035v1; read Sections 2 to 5 and Appendix D.1 (also a NeurIPS 2024 workshop poster).

Three trace objectives, each with an eigen-characterisation under symmetric, simultaneously diagonalisable per-action
transition matrices $T_a = Q D_a Q^\top$, uniform policy and uniform state distribution (Assumptions 1-6):

$$
f_\Pi = \mathrm{Tr}\big(\Phi^\top T^\pi \Phi\, \Phi^\top T^\pi \Phi\big), \qquad
f_{AC} = \tfrac{1}{|\mathcal A|}\textstyle\sum_a \mathrm{Tr}\big(\Phi^\top T_a \Phi\, \Phi^\top T_a \Phi\big), \qquad
f_{VAR} = f_{AC} - f_\Pi .
$$

Theorem 1: the maximiser of $f_\Pi$ (BYOL-Π, Equation 3) spans the top-$k$ eigenvectors of $(T^\pi)^2$. Theorem 2:
BYOL-AC (Equation 7) spans the top-$k$ eigenvectors of $|\mathcal A|^{-1}\sum_a T_a^2$. Theorem 3: BYOL-VAR (Equation
11) spans the top-$k$ eigenvectors of $|\mathcal A|^{-1}\sum_a T_a^2 - (T^\pi)^2$. Remark 2 reads these as the squared
mean, second moment and *variance across actions* of each eigenvector's per-action eigenvalue. Section 4: BYOL-VAR
"tries to only capture features that can distinguish across $T_a$". Theorem 5 links the three to fitting one-step
value-, Q- and advantage-like functions under an isotropic reward assumption; Table 2 shows the variance
representation fits advantages best but values very poorly.

Why this matters for the project: BYOL-VAR is the first analytic result I found in which a predictive objective is
modified so that a mode that is persistent *but unaffected by the conditioning variable* gets zero weight. If one
reinterprets "actions" as experimental conditions or environments (my extrapolation), the variance-across-conditions
objective is a principled way to remove a slow nuisance whose dynamics are condition-invariant, at the cost of also
removing condition-invariant relevant structure. This is the spectral counterpart of claim 8.

#### I.22 Le Lan, Tu, Rowland, Harutyunyan, Agarwal, Bellemare and Dabney (2023). Bootstrapped representations in reinforcement learning. ICML 2023, PMLR 202:18686-18713. [FULL]

arXiv:2306.10171; read Sections 3 to 5.

For policy evaluation with cumulant matrix $G$ and representation dimension $d$: TD-learned representations have
critical points at invariant subspaces of $P^\pi$ (Lemma 1, Corollary 1), and only the top-$d$ real invariant subspace is
stable (Theorem 1; complex eigenvalues can make TD rotate without converging, Figure 2). Monte Carlo (supervised)
representations with targets $(I - \gamma P^\pi)^{-1} G$ span the top-$d$ left singular vectors of that matrix
(Proposition 1); with $G = I$ these are the top singular vectors of the successor representation, and Lemma 3 shows this
is optimal when rewards are averaged over an $\ell_1$ ball. Corollary 2: for symmetric $P^\pi$, TD and MC agree.
Proposition 3 bounds the error of random Gaussian cumulants. Selection is by dynamics alone; a specific reward is not
analysed.

Relevance to multi-horizon prediction (claim 6): the successor representation is the discounted sum over all horizons.
My translation: for a symmetric $P^\pi$ with eigenvalue $\lambda$, the successor representation's singular value is
$1/(1-\gamma\lambda)$, a monotone increasing function of $\lambda$, so integrating over horizons with geometric weights
preserves (and sharpens) the ordering by persistence rather than reordering modes by relevance.

#### I.23 Ni, Eysenbach, Seyedsalehi, Ma, Gehring, Mahajan and Bacon (2024). Bridging state and history representations: understanding self-predictive RL. ICLR 2024 (arXiv comment). [FULL]

arXiv:2401.08898v3; read Sections 2 to 6 and Appendix A.2.

Defines reward prediction (RP), next-latent prediction (ZP), expected next-latent prediction (EZP), next-observation
prediction (OP) and observation reconstruction (OR). Theorem 1 and Theorem 4 give the granularity order
$\phi_O \succeq \phi_L \succeq \phi_{Q^*} \succeq \phi_{\pi^*}$: the observation-predictive abstraction ($\phi_O$, RP +
OP + recurrence) is the finest, the self-predictive abstraction ($\phi_L$, RP + ZP; Appendix A.2 identifies it with Li
et al.'s model-irrelevance) is coarser. Section 2 notes that ZP alone is trivially satisfied by a constant
representation and must be combined with RP. Proposition 3 and Theorem 3 extend Tang et al.'s non-collapse result to
action-dependent and partially observed settings (conservation of $\phi^\top\phi$ under stop-gradient).

Distractor experiments (Section 5.2, Figure 5): learning $\phi_O$ degrades faster than learning $\phi_L$ as distractor
dimension grows, "verifying our distraction hypothesis". Important caveat for our purposes: the distractors are
*i.i.d.* standard Gaussians, i.e. unpredictable. So this paper's evidence concerns unpredictable distractors, not the
project's predictable slow nuisance; with a predictable nuisance and no reward term, $\phi_L$'s ZP component has no
reason to drop it.

#### I.24 Successor representations, briefly

- **Dayan (1993).** Improving generalization for temporal difference learning: the successor representation. *Neural
  Computation* 5(4):613-624. [ABSTRACT] (Crossref.)
- **Barreto, Dabney, Munos, Hunt, Schaul, van Hasselt and Silver (2017).** Successor features for transfer in
  reinforcement learning. NIPS 2017 (Advances in NeurIPS 30), pp. 4055-4065. [ABSTRACT] (proceedings metadata,
  arXiv:1606.05312.)
- **Stachenfeld, Botvinick and Gershman (2017).** The hippocampus as a predictive map. *Nature Neuroscience*
  20(11):1643-1653. [ABSTRACT] (Crossref.)
- **Machado, Rosenbaum, Guo, Liu, Tesauro and Campbell (2018).** Eigenoption discovery through the deep successor
  representation. ICLR 2018 (arXiv comment). [FULL for Section 3.2] The theorem in Section 3.2 (attributed to
  Stachenfeld et al. 2014) relates successor representation eigenvectors to proto-value functions (graph-Laplacian
  eigenvectors) under a uniform random policy; one is "interested in the eigenvectors with the *largest* eigenvalues" of
  the SR, which correspond to the "smoothest" Laplacian eigenvectors.

The common thread: the multi-horizon discounted-prediction objective in RL emphasises the slowest, smoothest modes of
the dynamics. The neuroscience application (grid-like SR eigenvectors) is built on exactly this emphasis, which is the
opposite of what the project needs when the slowest mode is a nuisance.

### Part II. Identifiability, content/style, multi-environment, structural vs practical

#### II.1 Hyvärinen and Pajunen (1999). Nonlinear independent component analysis: existence and uniqueness results. *Neural Networks* 12(3):429-439. [ABSTRACT]

Crossref metadata for DOI 10.1016/S0893-6080(98)00140-3; the content (solutions always exist and are highly
non-unique for i.i.d. data) is as restated in Hyvärinen, Sasaki and Turner (2019, Section 2), which I read.

#### II.2 Locatello, Bauer, Lucic, Rätsch, Gelly, Schölkopf and Bachem (2019). Challenging common assumptions in the unsupervised learning of disentangled representations. ICML 2019, PMLR 97:4114-4124. [FULL]

arXiv:1811.12359; read Sections 3 and 6. Theorem 1 (Section 3): for a factorised prior $p(z) = \prod_i p(z_i)$ with
$d > 1$, there are infinitely many bijections $f$ with $f(z)$ completely entangled yet equal in distribution to $z$, so
no method seeing only $x$ can distinguish the two generative models. Section 3 adds that inductive biases are
"required both for the models (so that we find a specific set of solutions) and for the data sets (such that these
solutions match the true generative model)". Section 6 names supervision, grouping information and "temporal structure"
as ways forward.

The quoted sentence is the clearest statement in this literature of the project's distinction: an inductive bias on
the *model/objective* decides which element of an equivalence class is returned (recoverability), and an inductive bias
on the *data* decides whether that element is the true one (identifiability).

#### II.3 Hyvärinen and Morioka (2016). Unsupervised feature extraction by time-contrastive learning and nonlinear ICA (TCL). NIPS 2016 (Advances in NeurIPS 29), pp. 3765-3773. [FULL]

NeurIPS metadata record and arXiv:1605.06336; read Sections 2, 4 and 5. Data are split into time segments; the
sources' exponential-family parameters change across segments (nonstationarity "much slower than the sampling rate").
Theorem 1 (Section 5): training a classifier to tell segments apart recovers the sources' sufficient statistics up to an
invertible linear map; Corollary 1 then applies linear ICA. Assumption A3 requires the modulation matrix (segment-wise
parameter differences) to have full column rank $n$, i.e. "the variances of the independent components are modulated
sufficiently independently of each other"; my inference from its shape is that at least $n$ segments beyond the
reference are needed.

Relevance: TCL turns *slow nonstationarity* into an identifiability resource. In the project, slow session-time drift is
exactly such nonstationarity, so a TCL-like method would identify the drift as a source rather than suppress it (my
inference); TCL identifies, but does not rank by relevance.

#### II.4 Hyvärinen and Morioka (2017). Nonlinear ICA of temporally dependent stationary sources (PCL). AISTATS 2017, PMLR 54:460-469. [ABSTRACT]

The PMLR abstract: discriminating real windows from time-shuffled windows recovers the sources under smooth invertible
mixing provided the temporal dependence is strong enough and differs from that of Gaussian processes; for Gaussian-like
sources the method recovers only the nonlinear part of the mixing.

#### II.5 Hyvärinen, Sasaki and Turner (2019). Nonlinear ICA using auxiliary variables and generalized contrastive learning. AISTATS 2019, PMLR 89:859-868. [FULL]

arXiv:1805.08651; read Sections 2 to 5 and Appendix B. Sources are conditionally independent given an observed
auxiliary variable $u$ (Section 3.1, Equation 4). Theorem 1's **Assumption of Variability**: for any $y$ there exist
$2n+1$ values of $u$ such that the $2n$ difference vectors of first and second log-density derivatives are linearly
independent; the paper glosses it as "the auxiliary variable must have a sufficiently strong and diverse effect on the
distributions of the independent components". Theorem 2: for conditionally exponential sources of order $k = 1$ the
assumption "cannot hold"; Theorem 3 then gives only identifiability up to a linear map of the sufficient statistics.

This is the template for "environment diversity, not more data, gives identifiability": the condition is on the number
and diversity of distinct $u$ values, and with too few (or $u$ independent of the sources) no amount of data helps.

#### II.6 Khemakhem, Kingma, Monti and Hyvärinen (2020). Variational autoencoders and nonlinear ICA: a unifying framework (iVAE). AISTATS 2020, PMLR 108:2207-2217. [FULL]

arXiv:1907.04809; read Sections 2 to 4 and Appendices B and D. Model $x = f(z) + \varepsilon$ with a conditionally
factorial exponential-family prior $p(z \mid u)$. Theorem 1: identifiability up to an invertible linear map of the
sufficient statistics provided there are $nk+1$ distinct values of $u$ whose natural-parameter differences form an
invertible $nk \times nk$ matrix (assumption iv). Theorems 2-3 reduce the ambiguity to permutation plus pointwise
transforms; Proposition 1 shows that for the Gaussian location family it cannot be reduced (orthogonal ambiguity).
Section 2.3 and Appendix D: with an unconditional prior the model is unidentifiable (rotation example). Theorem 4
(Section 4.3) is a separate *consistency* statement: the VAE recovers the identifiable solution only if the variational
family contains the true posterior and the ELBO is maximised jointly, asymptotically. The paper thus separates
identifiability (Theorem 1) from whether its estimator attains the identified solution (Theorem 4). A published
corrigendum retracts the extension to discrete observations.

#### II.7 Klindt, Schott, Sharma, Ustyuzhaninov, Brendel, Bethge and Paiton (2021). Towards nonlinear disentanglement in natural data with temporal sparse coding (SlowVAE). ICLR 2021 (arXiv comment). [FULL]

arXiv:2007.10930; read Sections 3 and 5. Transitions are factorised generalised Laplace with shape $\alpha$ centred on
the previous latent (Section 3.1, Equation 2). Theorem 1 (Section 3.2): with injective generators, no misspecification,
$\alpha < 2$ and matching pair distributions, the generator is identified up to permutation and sign flips. Section 3.1:
"for our proof we assume $\alpha<2$ to ensure that temporal transitions are sparse"; Section 3.3: any $\alpha<2$ breaks
the rotation symmetry. My inference: Gaussian ($\alpha = 2$) transitions, i.e. the project's linear-Gaussian AR(1)
setting, are outside the theorem; there, identifiability must come from second-order temporal structure (SOS, entry
II.15) rather than from sparsity of transitions.

#### II.8 von Kügelgen, Sharma, Gresele, Brendel, Schölkopf, Besserve and Locatello (2021). Self-supervised learning with data augmentations provably isolates content from style. NeurIPS 2021 (Advances in NeurIPS 34). [FULL]

arXiv:2106.04619; read Sections 1 and 3 to 6. Latent $z = (c, s)$; augmentation keeps content $c$ fixed and resamples a
random subset of style $s$ (Section 3); dependence between $c$ and $s$ is allowed. Definition 4.1 (block-identifiability):
the inferred content contains "all and only information about" the true content. Theorem 4.2 (generative) and Theorem
4.4 (alignment plus entropy, the population form of InfoNCE) block-identify content; style is not identified and is
effectively discarded. Section 6: "The choice of augmentation technique implicitly defines content and style."

Relevance: the content/style results make the *definition of relevance* an explicit input (which variables are held
fixed across paired views). Without such a pairing signal there is no content/style split. In a neural time series, the
natural "views" are temporally adjacent windows; what stays invariant across them is whatever is slow, which in the
project is the nuisance (my inference). So the content block that a temporal-pairing objective identifies would be the
slow nuisance plus any slow relevant latent, not the relevant latent alone.

#### II.9 Zimmermann, Sharma, Schneider, Bethge and Brendel (2021). Contrastive learning inverts the data-generating process. ICML 2021, PMLR 139:12979-12990. [FULL]

arXiv:2102.08850; read Sections 3 and 4. Latents uniform on the hypersphere, positive pairs from a von Mises-Fisher
conditional (Equation 2). Theorem 1 links InfoNCE in the many-negatives limit to a cross-entropy; Propositions 1-2 and
Theorem 2: minimisers recover the latents up to an orthogonal transformation and scaling. Theorems 5-6 extend to convex
bodies and $L^\alpha$ metrics ($\alpha \ne 2$ gives generalised permutations). Section 4.1: identifiability of the affine
kind is robust to mismatched conditionals, permutation identifiability less so.

Relevance: identification is of the *whole* latent space up to a rotation; nothing in the objective ranks latents by
relevance, so under a dimension budget the selection question remains open.

#### II.10 Daunhawer, Bizeul, Palumbo, Marx and Vogt (2023). Identifiability results for multimodal contrastive learning. ICLR 2023 (arXiv comment). [ABSTRACT]

arXiv:2303.09166. Contrastive learning across modalities with distinct generative mechanisms can "block-identify latent
factors shared between modalities", even with dependent factors. Relevance: "shared across modalities" is a third
definition of what is kept (after "invariant under augmentation" and "predictive of reward").

#### II.11 Kong, Xie, Yao, Zheng, Chen, Stojanov, Akinwande and Zhang (2022). Partial disentanglement for domain adaptation. ICML 2022, PMLR 162:11455-11472. [FULL]

PMLR PDF, Section 4 and Appendix A read. Latents split into invariant components $z_c$ (same distribution in all
domains) and changing components $z_s$ (distribution depends on domain $u$). Theorem 4.1: under smooth positive
densities, conditional independence given $u$ (A2) and a linear-independence condition over $2n_s + 1$ domains (A3),
the changing components are identified component-wise. Theorem 4.2: with an additional domain-variability condition
(A4), the invariant components are identified only as a block. The paper stresses that smaller $n_s$ means fewer
required domains ("we need only $2n_s+1$ domains with sufficient variability, whereas prior work often require $2n+1$").

This is the most precise statement I found of claim 8 in the *unsupervised* setting: latents whose distribution changes
across environments become individually identifiable once the number of sufficiently varied environments exceeds twice
their number; latents that do not change remain lumped together. For the project: if blocks (or sessions) are the
domains, the block prior's distribution changes across them and the drift's does not (if that is true; it is an
assumption), so a Kong-style model would isolate the prior; if the drift also changes across sessions it too becomes a
"changing component" and must be counted in $n_s$.

#### II.12 Yao, Sun, Ho, Sun and Zhang (2022). Learning temporally causal latent processes from general temporal data (LEAP). ICLR 2022 (arXiv comment). [FULL]

arXiv:2110.05428; read Section 2 and Section 4.1. Theorem 1 (nonparametric, nonstationary): latent transitions with
noise whose distribution changes across regimes $u$; identifiability needs $2n+1$ regimes satisfying a
linear-independence ("sufficient variability") condition. Theorem 2 (parametric): linear VAR latent dynamics with
generalised-Laplacian noise of shape $\alpha_i < 2$ and a full-rank lag matrix; Section 4.1 reports that Gaussian noise
"distort[s] the results obviously". Temporal latent processes are thus identifiable from multi-regime data or from
non-Gaussian innovations; the stationary linear-Gaussian case is not covered (my reading).

#### II.13 Lachapelle, Rodriguez, Sharma, Everett, Le Priol, Lacoste and Lacoste-Julien (2022). Disentanglement via mechanism sparsity regularization: a new principle for nonlinear ICA. CLeaR 2022, PMLR 177:428-484. [FULL]

arXiv:2107.10098; read Section 2.4. Latents depend sparsely on past latents and on actions (auxiliary variables) via
graphs $G^z$ and $G^a$. Theorem 5: permutation identifiability under sufficient time-variability (Assumption 1: the
Jacobian of the transition with respect to past latents varies enough), sufficient action-variability (Assumption 2),
sparsity regularisation and a graphical criterion. Proposition 6: without actions, the criterion holds when every latent
has a self-loop and $G^z$ has no 2-cycles, so actions are "not necessary" in that case. My inference: with linear
dynamics the Jacobian is constant, so the time-variability assumption cannot hold; the theorem does not cover the
project's linear AR model.

#### II.14 Invariance and multi-environment prediction

**Peters, Bühlmann and Meinshausen (2016).** Causal inference by using invariant prediction: identification and
confidence intervals. *JRSS-B* 78(5):947-1012. [FULL] (Crossref; arXiv:1501.01332, Sections 1-4 read.) Assumption 1
(Equation 3): some set $S^*$ makes $Y \mid X_{S^*}$ invariant across environments. The estimator intersects all
accepted sets; Theorem 1 guarantees $P[\hat S \subseteq S^*] \ge 1-\alpha$. Theorem 2 (Section 4.3) gives sufficient
conditions for full identification (one do- or noise intervention per non-target variable, or simultaneous noise
interventions). Section 2.1: with a single environment the identified set is empty and the method makes "no statement
as to which variables are causal". So more data from one environment cannot identify anything; more environments can.

**Arjovsky, Bottou, Gulrajani and Lopez-Paz (2019).** Invariant risk minimization. arXiv:1907.02893. [ABSTRACT] Learn
a representation on which one classifier is simultaneously optimal across training environments.

**Rosenfeld, Ravikumar and Risteski (2021).** The risks of invariant risk minimization. ICLR 2021 (arXiv comment).
[FULL] (arXiv:2010.05761, Sections 3, 5, 6.) Model with invariant features $z_c$ and environmental features $z_e$ whose
class-conditional means $\mu_e$ vary by environment. Theorem 5.1 and Corollary 5.2: in the linear case the invariant
predictor is IRM's global optimum if and only if the number of environments exceeds the environmental dimension,
$E > d_e$; for $E \le d_e$ (with means in general position, a generic condition) a feasible predictor using environmental
features has strictly lower risk. Theorem 6.1: in the nonlinear case IRM can match the invariant predictor on training
data yet behave like ERM away from it unless environments "cover" the space of non-invariant features. This is a
*population* statement: the failure at $E \le d_e$ is about the objective's optimum, not about sample size, so more data
per environment cannot fix it. It is the sharpest available result of the form "environment diversity helps when more
single-environment data cannot" (claims 4 and 8).

**Rothenhäusler, Meinshausen, Bühlmann and Peters (2021).** Anchor regression: heterogeneous data meet causality.
*JRSS-B* 83(2):215-246. [FULL] (Crossref; arXiv:1801.06229, Sections 1-3 read.) With an exogenous anchor $A$, the
estimator (Section 1.2, Equation 4) is

$$
b^\gamma = \arg\min_b\; \mathbb E\big[((I - P_A)(Y - X^\top b))^2\big] + \gamma\, \mathbb E\big[(P_A(Y - X^\top b))^2\big],
$$

interpolating partialling-out ($\gamma = 0$), OLS ($\gamma = 1$) and IV ($\gamma \to \infty$) (Equation 7). Theorem 1
(Equation 11): the objective equals the worst-case risk over shifts $v$ with $vv^\top \preceq \gamma M\,\mathbb
E[AA^\top]M^\top$, and these shifts lie in the span of the shift matrix $M$. Protection is therefore only against shifts
in directions, and of sizes, that the training heterogeneity spans. Relevance: (i) the $\gamma = 0$ endpoint is exactly
"regress out an observed proxy of the nuisance" (claim 7); (ii) the guarantee is limited by how much the anchor varied
in training (claim 8).

**Proxy variables (pointer only).** Miao, Geng and Tchetgen Tchetgen (2018), Identifying causal effects with proxy
variables of an unmeasured confounder, *Biometrika* 105(4):987-993. [ABSTRACT] (Crossref only.) Listed as the entry
point to the causal-inference literature on noisy proxies of unobserved nuisances; another agent's area.

#### II.15 Linear second-order source separation (identifiability from temporal structure in the linear case)

**Tong, Liu, Soon and Huang (1991).** Indeterminacy and identifiability of blind identification. *IEEE Transactions on
Circuits and Systems* 38(5):499-509. [ABSTRACT] (Crossref.) AMUSE.

**Molgedey and Schuster (1994).** Separation of a mixture of independent signals using time delayed correlations.
*Physical Review Letters* 72(23):3634-3637. [ABSTRACT] (Crossref.)

**Belouchrani, Abed-Meraim, Cardoso and Moulines (1997).** A blind source separation technique using second-order
statistics. *IEEE Transactions on Signal Processing* 45(2):434-444. [ABSTRACT] (Crossref.) SOBI.

**Pan, Matilainen, Taskinen and Nordhausen (2022).** A review of second-order blind identification methods. *WIREs
Computational Statistics* 14(4):e1550. [FULL for Section 2] (Open-access accepted version from the University of
Jyväskylä repository; Crossref.) Section 2, Equations 1-6: model $x_t = \mu + A z_t$ with uncorrelated, weakly
stationary sources assumed to "have different autocovariance structures"; AMUSE eigendecomposes the whitened lag-$\tau$
autocovariance and the separating matrix "is uniquely defined only if all the eigenvalues ... are distinct"; SOBI
jointly diagonalises several lags. My reading: since only second moments are used, Gaussian sources are not excluded,
unlike in the nonlinear-ICA results above. Section 3.8 treats the noisy, non-square "external noise model" (the
dynamic factor model), which matches the project's simulation model.

Relevance: this is the classical identifiability result for exactly the project's simulation model (linear mixing of
AR latents). It says the latents are identifiable (up to sign and order) when their autocorrelation sequences differ,
with no need for non-Gaussianity, multiple environments or actions. Hence the project's failure in simulation is a
recoverability failure, as argued in Section (a). The remaining identifiability question is *semantic*: identifiability
up to permutation does not say which separated component is the block prior; that requires an external reference
(behaviour, the block schedule), the analogue of reward or actions in RL.

#### II.16 Raue, Kreutz, Maiwald, Bachmann, Schilling, Klingmüller and Timmer (2009). Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood. *Bioinformatics* 25(15):1923-1929. [FULL]

Crossref; Oxford Academic page, Sections 2 to 5 read. Structural non-identifiability (Section 2.3.1) arises from a
redundant parameterisation; the profile likelihood is flat; it "is independent of the accuracy of available
experimental data" and "the only remedy is a qualitatively new measurement which alters the mapping $g$" from states to
observables. Practical non-identifiability (Section 2.3.2, Definition 1): the parameter is structurally identifiable but
the likelihood-based confidence region is infinite in at least one direction because of insufficient amount or quality
of data; it can be resolved by more or better data or better choice of measurement times.

Mapping: the project's "identifiability" is Raue's structural identifiability; the project's "finite-sample
estimation" part of recoverability is Raue's practical identifiability. Raue has no counterpart for the middle
category, an objective that consistently converges to the wrong (budget-truncated) target. Raue's remedy for structural
problems ("a qualitatively new measurement") is the dynamical-systems version of "add actions, rewards or
environments".

---

## (c) The key questions, answered explicitly

### Q1. Is "predicting observations captures predictable but task-irrelevant variables; you need reward, action or task signals to filter them" already well understood in RL? What are the strongest formal results?

Yes, it is well understood and is the explicit motivation of a whole line of work since about 2019 (DeepMDP, DBC, TIA,
Denoised MDP, EX-BMDP, AC-State, ACRO). The strongest *formal* statements are:

1. **Non-identifiability without actions** (Misra et al. 2024, Theorem 3 with the construction in Appendix B.3): a
   family of EX-BMDPs in which the controllable, reward-relevant factor and many exogenous factors produce identical
   action-free observation distributions; a compact representation pre-trained on such data cannot support
   near-optimal control unless its size grows exponentially in the inverse of the allowed suboptimality, irrespective
   of data quantity.
2. **Coarsest-partition recovery with actions** (Lamb et al. 2023, Theorem 5.1; Efroni et al. 2022, Theorem 1): under an
   endogenous (exogenous-independent) data policy and deterministic endogenous dynamics, multi-step inverse objectives
   identify the endogenous state, with sample complexity independent of the exogenous space.
3. **Objective-specific counterexamples** (Efroni et al. 2022, Appendix A): contrastive learning over-splits by exogenous
   state; reward-free bisimulation collapses; one-step inverse models over-merge; Bellman rank can scale with the
   exogenous space. The forward-model and autoencoder failures are argued only informally there (A.5, A.6).
4. **Reward-anchored abstraction theory** (Li et al. 2006, Theorem 2; Ni et al. 2024, Theorem 4): the
   observation-predictive abstraction is the finest; abstractions defined through reward and self-prediction are coarser
   and can drop exogenous factors. Without reward the model-irrelevance condition is satisfied by the trivial abstraction
   (direct from Li et al.'s Definition 3; Efroni et al. Appendix A.2, Claim 2).
5. **Capacity allocation** (Grimm et al. 2020, Proposition 6 and Section 5): maximum-likelihood models with a rank
   constraint allocate capacity worse than value-equivalent models, and may miss a value-equivalent model inside the
   class.

What is *not* in the RL literature, as far as I found: a quantitative, eigenvalue-level statement of *when* a forward or
self-predictive objective under a dimension budget prefers a nuisance over a relevant factor as a function of their
variances and timescales. The self-predictive papers (Tang, Khetarpal, Le Lan) give the eigen-characterisation but never
pose the relevance question; the exogenous-noise papers pose the relevance question but work with discrete,
block-structured, often deterministic models and with "keep everything" versus "keep the endogenous part" rather than
"which $k$ directions win". The project's eigenvalue formulas sit in that gap, although given Tang et al. the gap is
narrow (see claim 2 below).

### Q2. Does the RL mathematics transfer to unsupervised predictive learning without actions or rewards? What exactly breaks?

Largely no, and Misra et al. (2024) say precisely why. Every positive RL guarantee for filtering exogenous noise uses a
signal the neuroscience setting does not have in the same form:

- **Reward** (bisimulation, DeepMDP, DBC, TIA, Denoised MDP, value equivalence): without reward, model-irrelevance and
  bisimulation admit the trivial one-class abstraction (Li et al.; Efroni et al., Claim 2), DeepMDP's transition loss has
  the all-zero optimum (Section 8.1), and the self-predictive objective is "not grounded" (Tang et al., Section 1). The
  only thing left choosing the representation is the non-collapse constraint and the budget, which choose the most
  persistent modes (Tang et al., Theorem 6; Le Lan et al., Theorem 1).
- **Actions** (PPE, AC-State, ACRO, Dietterich et al.): the inverse-model guarantees need (i) an action variable that
  causally drives the endogenous state, (ii) chosen by a policy that is independent of the exogenous noise (open-loop
  paths in Efroni et al., Appendix B, Proposition 3; endogenous policies in Lamb et al., Proposition 5.1), (iii) enough
  coverage, and in the current theory (iv) deterministic endogenous dynamics. Dietterich et al.'s linear criterion is a
  conditional independence from the action, which is vacuous without action variation (my inference).
- **Without either**, Misra et al.'s Theorem 3 shows that the endogenous factor can be statistically indistinguishable
  from the exogenous ones; the obstacle becomes identifiability, not optimisation.

What partially survives, by analogy (my extrapolation, worth stating carefully). In neuroscience the animal's choices are
*outputs* of the neural state (a policy), not inputs that drive it, so predicting choices from activity is decoding,
not inverse dynamics, and the RL inverse-model theorems do not apply to it. The experimenter, however, does play the role
of an agent: stimulus sequences and the block schedule are inputs that drive the animal's internal state (including the
block prior), are chosen open-loop and independently of drift, and so satisfy the "endogenous policy" condition of
Efroni et al. and Lamb et al. In that framing the block prior is *control-endogenous with respect to the experimenter's
inputs* and session-time drift is *exogenous*, and a multi-step inverse objective that predicts past stimulus or block
inputs from pairs of neural states is the formal analogue of AC-State. The existing theorems still do not transfer
directly (stochastic endogenous dynamics, continuous latents, partial observability, and the block schedule changes
rarely), so this is a research question, listed in Section (e), not an established result.

### Q3. Under which assumptions does variation across environments make a relevant latent identifiable or recoverable? Is there a result that environment diversity helps when more single-environment data cannot?

Yes; several, with a consistent structure.

- **Auxiliary-variable nonlinear ICA** (Hyvärinen, Sasaki and Turner 2019, Theorem 1; Khemakhem et al. 2020, Theorem 1;
  TCL, Assumption A3; LEAP, Theorem 1; Kong et al. 2022, Theorems 4.1-4.2): latents are identifiable if their
  conditional distributions given an observed environment or segment index vary "sufficiently" across enough distinct
  values of that index (roughly twice the number of latents plus one, or the number of latents times the number of
  sufficient statistics plus one, depending on the paper). Kong et al. sharpen this: only latents whose distribution
  *changes* need to be counted, and they become individually identifiable, while invariant latents are identified only
  as a block.
- **Invariant prediction** (Peters et al. 2016, Section 2.1 and Theorem 2): one environment identifies nothing (the
  estimate is empty); sufficient interventions identify the causal parents.
- **IRM** (Rosenfeld et al. 2021, Theorem 5.1): the population optimum is the invariant predictor if and only if the
  number of environments exceeds the dimension of the spurious (environmental) features; otherwise the optimum uses
  spurious features, regardless of sample size.
- **Anchor regression** (Rothenhäusler et al. 2021, Theorem 1): robustness only in the directions spanned by observed
  anchor variation.
- **RL** (Zhang et al. 2020, Theorem 1, Proposition 1, Sections 4 and 7.1.2): multiple block MDPs differing by
  interventions on observation variables identify the reward-relevant causal ancestors; one environment cannot.

In all of these, the condition is on *the number and diversity of environments*, and the failure with too few
environments is a population-level (identifiability or objective-optimum) failure, so more data per environment does
not help. That is exactly the structure of the project's claims 4 and 8. Two cautions for the project. First, in ICP,
IRM and anchor regression the *invariant* part is the relevant part (stable causal mechanism), whereas in TCL, iVAE and
Kong et al. the *changing* part is what becomes individually identifiable; which side the block prior and drift fall on
depends on the choice of environment (blocks, sessions, animals) and must be argued, not assumed. Second, slow drift is
itself nonstationarity and would be "changing across segments" for a TCL-style analysis.

### Q4. Is "identifiability versus recoverability" already distinguished?

Partly, under several names, but no source I read separates all three of the project's levels.

- **Structural versus practical identifiability** (Raue et al. 2009): population identifiability versus whether the data
  are informative enough. This is the project's identifiability versus finite-sample estimation.
- **Identifiability versus estimator consistency** (Khemakhem et al. 2020, Theorem 1 versus Theorem 4): the model is
  identifiable, and separately the VAE recovers it only if the variational family is rich enough and the ELBO is tight.
- **Inductive biases on models versus on data** (Locatello et al. 2019, Section 3): which solution the method returns
  versus whether it matches the truth.
- **Objective-level selection** (Grimm et al. 2020, Proposition 6: maximum likelihood may miss a value-equivalent model
  inside the class; Tang et al. 2023, Lemma 5 versus Theorem 6: many critical points, the leading eigenspace is only the
  maximiser; Lamb et al. 2023, Theorem 5.1 versus Section 5.1: the objective's solution set contains the endogenous
  partition, selecting it relies on a bottleneck; Wang et al. 2022, Section 3: many equivalent decompositions, a
  minimality regulariser selects one).

The project's middle category, "identifiable, but the population objective under a representation budget selects other
directions", is therefore present in examples but not, as far as I found, named and analysed as a distinct obstacle with
its own conditions. The SOS bridge in Section (a) gives a clean instance in the project's own model.

---

## (d) Bearing on the candidate claims

**Claim 1 (predictive objectives favour predictable, not task-relevant, structure).** Established in RL, with formal
support. The formal statements are Misra et al. (2024, Theorem 3) for forward and contrastive objectives on action-free
data, Efroni et al. (2022, Appendix A) for contrastive and reward-free bisimulation objectives, and Ni et al. (2024,
Theorem 4) for the granularity order (observation-prediction is finest). Informal and empirical versions are in DeepMDP
(Section 8.5), DBC (Sections 1 and 4), TIA (Section 1), Denoised MDP (Section 2.3) and AC-State (Section 2). In
identifiability terms, Locatello et al. (2019) and von Kügelgen et al. (2021, Section 6) make the same point: what is
kept is defined by the objective's invariances, not by downstream use. Not novel.

**Claim 2 (strong slow nuisances dominate weak relevant variables).** Straightforward given Tang et al. (2023, Theorem
6), Khetarpal et al. (2025, Theorem 1) and Le Lan et al. (2023, Theorem 1, Proposition 1): self-predictive, TD and Monte
Carlo representation objectives keep the top-$k$ eigen- or singular directions of the dynamics, ordered by persistence.
TIA (Section 1, Figure 1) shows the capacity-consumption effect empirically. What is new in the project is only the
explicit per-latent eigenvalue for the noisy linear-Gaussian model, which combines variance and persistence (the RL
results are whitened and noise-free, so they rank by persistence alone).

**Claim 3 (changing the horizon does not guarantee recovery).** Straightforward: for independent latents every
single-horizon eigenvalue is a product of a variance factor and a power of $\rho_i$, so a latent that is both weaker
and faster is dominated at every horizon. The RL papers do not state this, but it follows from the same
eigen-characterisations.

**Claim 4 (more data cannot fix a population-objective limitation).** Established in several forms: Misra et al.
(2024, Theorem 3: "regardless of video dataset size"), Rosenfeld et al. (2021, Theorem 5.1: a population optimum), Peters
et al. (2016, Section 2.1), Raue et al. (2009, Section 2.3.1: structural non-identifiability "is independent of the
accuracy of available experimental data"). It is also immediate from the definition of a population objective. Not
novel.

**Claim 5 (better prediction can coincide with worse downstream representation).** Established in RL as an empirical
and partly formal statement: Grimm et al. (2020, Proposition 6, Section 5: maximum-likelihood models worse for planning
than value-equivalent ones under capacity constraints); DeepMDP Section 8.5 and Ni et al. Section 5.2 (observation
prediction hurts control); Khetarpal et al. (2025, Table 2: the variance representation fits advantages best but values
worst, showing that what is "best" depends on the downstream target). Not novel.

**Claim 6 (multi-horizon prediction can fail to resolve nuisance competition).** Straightforward. Le Lan et al. (2023,
Proposition 1 and Lemma 3) and Machado et al. (2018, Section 3.2) show that discounted multi-horizon prediction (the
successor representation) emphasises the slowest modes even more strongly than one-step prediction. For the project's
stacked multi-horizon RRR with nonnegative horizon weights $w_h$ and orthogonal loadings, each latent's eigenvalue is
$\sum_h w_h\, \sigma_i^4 \rho_i^{2h} / (\sigma_i^2 + \sigma_\varepsilon^2 + \lambda)$, so termwise dominance carries over
to any mixture. Not novel beyond the formula.

**Claim 7 (noisy nuisance proxies can improve recovery).** Supported by analogy, not established in this area in the
project's form. Anchor regression's $\gamma = 0$ endpoint (Rothenhäusler et al. 2021, Equation 7) is regression on an
observed anchor; Dietterich et al. (2018, Equations 10-12) remove a variance-maximising exogenous subspace defined
through actions; the proxy-variable literature (Miao et al. 2018) is the causal-inference home of the idea. I found no
RL or identifiability result about how the *quality* (noise level) of a nuisance proxy trades off against recovery of a
weak latent under a rank budget; that quantitative question looks open in these literatures (another area may cover
it, e.g. errors-in-variables or partial-regression literature).

**Claim 8 (environment diversity can improve relevant-latent recovery).** Established in several settings: Kong et al.
(2022, Theorems 4.1-4.2), Hyvärinen et al. (2019, Theorem 1), Khemakhem et al. (2020, Theorem 1), TCL (Theorem 1), LEAP
(Theorem 1), Peters et al. (2016, Theorem 2), Rosenfeld et al. (2021, Theorem 5.1), Zhang et al. (2020, Theorem 1 and
Proposition 1). The spectral analogue (removing condition-invariant persistent modes by a variance-across-conditions
objective) is Khetarpal et al. (2025, Theorem 3), with actions as conditions. What is open is the *recoverability*
version under a rank budget in a linear predictive objective: how many environments, and how much variation of the
relevant latent's variance or timescale across them, are needed for a rank-$k$ predictive encoder (or a
difference-of-covariances variant) to select the relevant latent over a stronger invariant nuisance.

**Claim 9 (identifiability and recoverability are distinct).** Partly established: Raue et al. (2009) separate
population from finite-sample identifiability; Khemakhem et al. (2020) separate identifiability from estimator
consistency; Locatello et al. (2019) separate model from data inductive biases; Grimm et al. (2020, Proposition 6) and
Tang et al. (2023, Lemma 5 versus Theorem 6) give objective-level selection failures. The three-level decomposition
(identifiable? selected by the population objective under the budget? estimable with finite data?) is not, to my
knowledge, stated as such. The project's own linear model, read through second-order source separation, is a clean
example where the target is identifiable but not selected (Section (a)). This is a modest but defensible conceptual
contribution, best presented as a synthesis rather than a discovery.

**Claim 10 (weak computational signals can be overlooked by predictive population subspace methods).** Outside this
area's core (neuroscience), but the RL analogue is established: DeepMDP, TIA and Misra et al. all document small,
task-relevant factors being lost to large, predictable backgrounds.

---

## (e) Open problems and gaps (stated as research questions)

1. **Eigenvalue-level competition theory for self-predictive objectives with observation noise.** Tang et al. and
   Khetarpal et al. characterise maximisers for tabular, whitened, noise-free dynamics, where selection is by persistence
   alone. For a linear-Gaussian latent model with observation noise and ridge regularisation, what are the exact
   conditions (in terms of each latent's variance and autocorrelation, the noise variance, the ridge and the rank)
   under which a BYOL-style
   self-predictive encoder, a one-step forward model (RRR), a whitened model (CCA) or a Monte Carlo successor-feature
   model recovers a given latent? The project's formulas answer this for RRR and CCA; extending them to the
   stop-gradient self-predictive dynamics (whose fixed points need not be maximisers) would connect directly to the RL
   theory.
2. **A "conditions-as-actions" variance objective for neural data.** Khetarpal et al.'s BYOL-VAR removes eigen-directions
   whose dynamics are the same under every action. With experimental conditions (blocks, sessions, stimulus contexts) in
   place of actions, does the objective built from the eigenvectors of the across-condition mean of squared lagged
   operators minus the square of their mean isolate a weak latent whose timescale or variance differs across conditions,
   while suppressing a stronger condition-invariant drift? What happens when the drift's variance also differs across
   sessions?
3. **Experimenter-as-agent multi-step inverse models.** Can the AC-State guarantee (Lamb et al. 2023, Theorem 5.1) be
   adapted to stochastic, continuous, linear-Gaussian endogenous dynamics in which the "actions" are open-loop
   experimenter inputs (stimuli, block switches)? Under which conditions on the input schedule (how often blocks switch,
   how informative stimuli are) does predicting past inputs from pairs of neural states identify the input-driven latent
   (the block prior) and exclude drift?
4. **Semantic identification after statistical identification.** In the project's linear model, SOS methods identify all
   latents with distinct autocorrelation sequences up to permutation. Selecting which component is the block prior
   requires an external reference. What is the minimal external signal (number of labelled trials, noisy behavioural
   proxy) needed to pick the right component, and does doing source separation first and selecting second beat a
   reduced-rank predictive encoder followed by decoding, at matched data size?
5. **Recoverability versus number of environments in linear predictive models.** Rosenfeld et al. give an exact threshold
   for IRM in a linear classification model (more environments than spurious dimensions). Is there an analogous
   threshold for a linear predictive (lagged) objective pooled or contrasted across several sessions, in which the
   nuisance's loading or variance changes across sessions while the relevant latent's loading is shared (or the
   reverse)?
6. **Practical identifiability of a 0.2%-variance latent.** Combining Raue et al.'s profile-likelihood approach with the
   SOS asymptotics reviewed by Pan et al. (2022, Section 2, limiting distributions of AMUSE and SOBI): how long a recording
   is needed before a latent explaining 0.2% of variance, with autocorrelation close to a stronger component's, becomes
   practically identifiable? This would separate "not selected by the objective" from "not estimable from one session".

---

## (f) Terminology map

| Project's term | RL name(s) | Identifiability / causal-representation name(s) |
|---|---|---|
| Nuisance latent (session-time drift) | exogenous state, exogenous noise, distractor, uncontrollable and reward-irrelevant information | style, spurious / environmental feature, nuisance, invariant (non-changing) component (in Kong et al.) |
| Computationally relevant latent (block prior) | endogenous / control-endogenous state, agent-centric state, task-relevant latent, causal ancestors of reward | content, shared factor, causal feature, changing component (in Kong et al.), invariant predictor (in ICP/IRM) |
| Predictive relevance | contribution to forward-model or observation-prediction likelihood; eigenvalue magnitude of the transition operator | contribution to the likelihood of the observed (paired) data |
| Computational / behavioural relevance | reward relevance, value relevance, model-irrelevance abstraction, value equivalence | relevance to the label or target, task-relevant block |
| Predictive objective (RRR, CCA) | forward model, observation prediction (OP), self-prediction (ZP), latent self-prediction, successor features | generative model, time-contrastive or permutation-contrastive objective, AMUSE/SOBI (second-order source separation) |
| Representation budget (the rank) | latent dimension, capacity, bottleneck, decoder output range | number of latents, content-block size |
| Identifiability | (rare in RL) indistinguishable video distributions; non-unique decompositions | identifiability, block-identifiability, structural identifiability |
| Recoverability (population) | which minimiser / critical point the objective or its dynamics reaches; value equivalence versus maximum likelihood | estimator consistency; inductive bias of the model |
| Recoverability (finite sample) | sample complexity | practical identifiability |
| Diversity across environments | multiple training environments, interventions, action variability | auxiliary variable, segments, domains, regimes, anchors, sufficient variability |
| Noisy nuisance proxy | (none direct) exogenous-variable discovery | anchor, proxy variable, partialling out |
| Multi-horizon prediction | successor representation, discounted multi-step prediction, Monte Carlo targets | (none direct) SOBI's multiple lags |

---

## (g) Reading levels and verification notes

Read in full (relevant sections) this session: Li, Walsh and Littman 2006; Grimm et al. 2020; Lehnert and Littman 2020;
Gelada et al. 2019; Zhang et al. 2021 (DBC); Fu et al. 2021; Wang et al. 2022; Efroni et al. 2022 (ICLR); Lamb et al.
2023; Misra et al. 2024; Dietterich et al. 2018; Zhang et al. 2020 (ICP for block MDPs); Tang et al. 2023; Khetarpal et al.
2025; Le Lan et al. 2023; Ni et al. 2024; Machado et al. 2018 (Section 3.2); Locatello et al. 2019; Hyvärinen and Morioka
2016; Hyvärinen, Sasaki and Turner 2019; Khemakhem et al. 2020; Klindt et al. 2021; von Kügelgen et al. 2021;
Zimmermann et al. 2021; Kong et al. 2022; Yao et al. 2022; Lachapelle et al. 2022; Peters et al. 2016; Rosenfeld et al.
2021; Rothenhäusler et al. 2021; Raue et al. 2009; Pan et al. 2022 (Section 2).

Abstract or metadata only: Givan et al. 2003; Ferns et al. 2004; Abel et al. 2016; Farahmand et al. 2017; Levine et al.
2024; Islam et al. 2023; Efroni et al. 2022 (ICML, linear systems); Dayan 1993; Barreto et al. 2017; Stachenfeld et al.
2017; Hyvärinen and Pajunen 1999; Hyvärinen and Morioka 2017; Daunhawer et al. 2023; Arjovsky et al. 2019; Tong et al.
1991; Molgedey and Schuster 1994; Belouchrani et al. 1997; Miao et al. 2018.

Verification caveats:
- Venues for Efroni et al. 2022 (ICLR), Zhang et al. 2021 (ICLR), Ni et al. 2024 (ICLR), Klindt et al. 2021 (ICLR),
  Rosenfeld et al. 2021 (ICLR), Daunhawer et al. 2023 (ICLR), Machado et al. 2018 (ICLR), Yao et al. 2022 (ICLR) and
  Levine et al. 2024 (RLC) come from arXiv comment fields or ICLR virtual pages, not from proceedings pages with page
  numbers; Efroni et al.'s ICLR title was checked on the ICLR 2022 virtual page.
- Lamb et al. 2023: TMLR February 2023 per the Microsoft Research listing; I did not fetch the OpenReview/TMLR page.
- Li et al. 2006: verified from the PDF hosted in the ISAIM 2006 proceedings directory; I could not load a separate
  bibliographic listing (researchr timed out).
- The SOS identifiability statement is cited from the Pan et al. (2022) review, not from Tong et al. or Belouchrani et al.
  directly.
- Machado et al. attribute the SR/Laplacian eigenvector theorem to Stachenfeld et al. (2014, NIPS), which I did not fetch.

**[UNVERIFIED], mentioned only as pointers:** Stachenfeld, Botvinick and Gershman (2014), "Design principles of the
hippocampal cognitive map" (as cited by Machado et al. 2018); Lyle et al. (2021), auxiliary tasks and representation
dynamics; Castro et al. (2009) and Jiang (2018) on belief/naive abstractions (as cited by Ni et al.).
