# Literature notes 04: predictive information, information bottlenecks, slowness, computational mechanics, and the theory of self-supervised / contrastive learning

Written 2026-12-06 by the literature agent for area 04. Reading levels follow the shared brief: **[FULL]** means the relevant sections of the full text were read in this session (I name the sections), **[ABSTRACT]** means only the abstract, landing page or bibliographic record was checked, **[UNVERIFIED]** means background knowledge that I did not fetch. All bibliographic details in the companion BibTeX file were checked against Crossref, arXiv, PMLR, NeurIPS proceedings, JMLR, Europe PMC or the PDF header, as recorded in each entry's `note` field.

Several details in the task prompt turned out to be slightly off and are corrected here. Still (2014) appeared in *Entropy* 16(2):968–989, not EPL. Dynamical Components Analysis (DCA, Clark, Livezey and Bouchard) is NeurIPS 2019, not 2020. InfoMin (Tian et al.) is NeurIPS 2020. Crossref gives the pages of Shalizi and Crutchfield (2001) as 817–879, while the arXiv journal-ref gives 816–879.

---

## (a) Overview: how this area maps onto the project

The project fits a lagged linear encoder that compresses the present population activity $x_t \in \mathbb{R}^p$ into $k$ dimensions in order to predict $x_{t+h}$. In information-theoretic language this is a *predictive information bottleneck*: compress the past, keep what is informative about the future. Four bodies of work study exactly this object, under different names:

1. **The information bottleneck (IB)** and its Gaussian solution. For jointly Gaussian variables, the optimal compression of one variable that preserves information about another is a noisy linear projection onto canonical-correlation (CCA) directions. Dimensions are added one at a time at critical values of the trade-off parameter, and the past–future IB applies this to dynamical systems. This is the closest pre-existing formal counterpart of the project's "eigenvalue entry" rule.
2. **Slowness and temporal coherence.** Slow feature analysis (SFA), IMAX and their probabilistic and information-theoretic reinterpretations are, in the linear case, one-step predictive compressions. This literature carries an explicit hope, and in places an explicit caveat, that the slowest features are the interesting ones.
3. **Computational mechanics and predictive state representations (PSRs).** These define the minimal sufficient statistic for predicting the future of the observations (the *causal states*), and their rate-limited versions (optimal causal filtering, predictive rate-distortion) define what a budgeted predictive compression keeps. They are explicit that "relevance" is defined as relevance to the observation future, and at least one foundational paper states outright that task-optimal statistics can differ.
4. **Theory of self-supervised and contrastive learning (SSL).** This literature asks when a representation learned for a pretext prediction task is useful downstream. It contains (i) sufficient conditions (conditional independence, multi-view redundancy, spectral clustering structure) under which a *full* or *large enough* representation is guaranteed useful, and (ii) a body of work on *feature suppression*, where easy or strong shared features crowd out harder task-relevant ones. One theorem (Xue et al. 2023, Theorem 5.1) is a near-verbatim linear analogue of the project's top-k recovery rule.

The overall verdict is that the project's *central mechanism* is well established in all four areas: a predictive bottleneck keeps the most predictable components, and those need not be the task-relevant ones. Its specific *setting* has not been worked out in this literature as far as I found: rank-constrained lagged regression on neural population data, a weak computational latent competing with a slow nuisance, horizon and multi-horizon as the control knob, and noisy nuisance proxies as the remedy. What remains is a set of fairly specific quantitative questions, listed in section (d).

### The precise formal bridge (worked out here from the fetched theorems)

Take $X = x_t$ (or a past window) and $Y = x_{t+h}$ (or a future window), jointly Gaussian. Chechik, Globerson, Tishby and Weiss (2005), Theorem 3.1, show that the IB optimum

$$\min_{A,\Sigma_\xi}\; I(X;T) - \beta\, I(T;Y), \qquad T = AX + \xi,$$

is attained with $\Sigma_\xi = I$ and with the rows of $A$ equal to $\alpha_i v_i^\top$. Here $v_i$ are the left eigenvectors of $\Sigma_{x|y}\Sigma_x^{-1}$, sorted by ascending eigenvalues $\lambda_i$. Row $i$ is nonzero exactly when $\beta$ exceeds the critical value

$$\beta_i^{c} = \frac{1}{1-\lambda_i}, \qquad \alpha_i = \sqrt{\frac{\beta(1-\lambda_i)-1}{\lambda_i r_i}},\quad r_i = v_i^\top \Sigma_x v_i .$$

Section 7.1 of the same paper writes $\Sigma_{x|y}\Sigma_x^{-1} = I - \Sigma_{xy}\Sigma_y^{-1}\Sigma_{yx}\Sigma_x^{-1}$, and Section 8 notes that $\sqrt{1-\lambda_i}$ is the correlation coefficient between the $i$-th pair of CCA projections. Writing $c_i$ for the $i$-th canonical correlation, we therefore have $\lambda_i = 1 - c_i^2$, and the entry threshold is

$$\beta_i^{c} = \frac{1}{c_i^{2}} .$$

So the GIB representation has exactly $k$ active dimensions when $1/c_k^2 \le \beta < 1/c_{k+1}^2$, and on that interval its span is the span of the top-$k$ input-side canonical directions. That span is the rank-$k$ (unregularised, $\lambda = 0$) CCA encoder. The project's statement "a rank-$k$ CCA encoder recovers latent $i$ iff its canonical correlation is among the top $k$" is the same statement as "latent $i$ has entered the Gaussian IB representation before the $k$-th structural phase transition".

In the project's factorised model (independent AR(1) latents, orthogonal unit-norm loadings, isotropic white observation noise), $Y$ given $X$ decomposes coordinate by coordinate along the loadings. Each latent therefore contributes one canonical correlation,

$$c_i(h) = \frac{\sigma_i^2 \rho_i^{h}}{\sigma_i^2 + \sigma_\varepsilon^2},$$

which is the brief's CCA eigenvalue at $\lambda = 0$. Latent $i$ thus enters the predictive bottleneck at

$$\beta_i^{c}(h) = \left(\frac{\sigma_i^2+\sigma_\varepsilon^2}{\sigma_i^2\rho_i^{h}}\right)^{2}.$$

The information curve, meaning the best achievable $I(T;Y)$ as a function of $I(T;X)$, is given in closed form in Section 5, Eqs. (14)–(15). It is concave and is built from analytic segments, one per entered component.

Two limits of the bridge need stating explicitly.

*First limit: the bridge covers CCA only, not RRR.* The IB objective is invariant to invertible transformations of $Y$, so GIB reproduces CCA (whitened outputs). It does *not* reproduce reduced-rank regression with identity output weighting (redundancy analysis). The RRR ordering, by $(\sigma_i^2\rho_i^h)^2/(\sigma_i^2+\sigma_\varepsilon^2+\lambda)$, is the eigen-ordering of the covariance of the fitted values $\mathbb{E}[Y\mid X]$. In rate-distortion terms, it is the ordering that appears when the *distortion* is mean-squared error on $Y$ rather than log-loss. That is the "remote" or "indirect" source-coding problem of Wolf and Ziv (1970), where reverse water-filling acts on the eigenvalues of $\mathrm{Cov}(\mathbb{E}[Y\mid X])$. I verified only the bibliographic record of Wolf and Ziv; the water-filling statement is standard but I did not read it in the source this session. Treat it as **[UNVERIFIED]** for citation purposes, although it is easy to derive.

*Second limit: ridge is not in GIB.* The ridge term $\lambda$ has no counterpart in GIB, which is a population and noise-free-estimation statement. A regularised GIB would be needed to match reduced-rank *ridge* exactly.

---

## (b) Key sources

### B1. Information bottleneck and predictive information

**Tishby, Pereira and Bialek (1999/2000), "The information bottleneck method."** Proc. 37th Allerton Conference, pp. 368–377 (1999); arXiv:physics/0004057. https://arxiv.org/abs/physics/0004057 . **[ABSTRACT]**, plus the Allerton page range as cited in Palmer et al. 2015's reference list.
The founding formulation: compress $X$ into $T$ while keeping information about a *relevance variable* $Y$. Relevance is defined entirely by the choice of $Y$. For our purposes the key conceptual point is that "relevant" in IB means "informative about the chosen $Y$". When $Y$ is the observation future, IB relevance is *predictive* relevance by construction. Nothing in the method distinguishes predictive from task relevance unless the task is $Y$.

**Chechik, Globerson, Tishby and Weiss (2005), "Information bottleneck for Gaussian variables."** JMLR 6:165–188. https://jmlr.org/papers/v6/chechik05a.html . **[FULL]**: Sections 1–3 (Theorem 3.1 and proof), 5 (information curve), 7.1 (CCA and IMAX), 7.3 (GIB with side information), 8 and 9 read.
The result is stated precisely above. What matters for the project:
- the optimum is a noisy linear projection onto CCA directions;
- dimensions enter in order of canonical correlation, each at its own critical value of the trade-off parameter (formula in the "formal bridge" subsection above);
- between transitions the solution changes continuously, so the trade-off parameter acts as a "continuous rank" (Section 3);
- the information curve is concave and piecewise analytic (Section 5);
- the GIB weighting of the eigenvectors differs from the usual CCA weighting by the canonical correlation, and "emphasizes large gaps in the eigenspectrum" (Section 8).

Section 7.3 is directly relevant to the project's nuisance problem. It says: "the relevance variable $Y$ often contains multiple structures that are correlated to $X$, although many of them are actually irrelevant". It then formulates GIB with side information (minimise information about an irrelevance variable $Y^-$). The resulting matrix equation is "similar in form to a generalized eigenvalue problem", but **no closed-form solution is given**.

The paper's assumptions are full-rank covariances and joint Gaussianity, with no estimation, ridge or rank budget beyond what $\beta$ induces. These match the project's population analysis exactly for the CCA arm.

What it establishes: the "eigenvalue entry" structure for CCA-type predictive compression, in full generality for Gaussians.

What it does not establish: anything about the RRR or redundancy-analysis ordering; the per-latent formula for latent-variable time series; or which components are *task*-relevant. Section 7.3 only flags that the relevance variable can contain irrelevant structure.

**Creutzig, Globerson and Tishby (2009), "Past-future information bottleneck in dynamical systems."** Phys. Rev. E 79(4):041925. doi:10.1103/PhysRevE.79.041925. **[ABSTRACT]**: Europe PMC abstract and Crossref record. The full text is closed and I could not obtain it.
The abstract confirms the essential content. The method "selectively extracts information of the input past that is predictive about the output future, obtaining a generalized eigenvalue problem". It "unravel[s] the input history in terms of structural phase transitions corresponding to additional dimensions of a state space". It "elucidate[s] the relation to canonical correlation analysis", and it links information-theoretic optimisation to "system identification and model reduction". Crossref's reference list shows that it builds on the Gaussian IB, Ho–Kalman realisation, Katayama's subspace identification, and Akaike's CCA of time series.

This is the past/future-window version of the bridge above. In our language: PFIB = GIB with $X$ = past window and $Y$ = future window, and its phase transitions add state-space dimensions in order of past–future canonical correlation. **The project's horizon-$h$ single-lag analysis is a special case, and its multi-horizon question (claim 6) maps onto PFIB with a future window.** I could not check whether PFIB discusses which state dimensions are behaviourally relevant. Nothing in the abstract suggests it does.

**Bialek, Nemenman and Tishby (2001), "Predictability, complexity, and learning."** Neural Computation 13(11):2409–2463. doi:10.1162/089976601753195969. **[ABSTRACT]**.
This paper defines *predictive information* $I_{\mathrm{pred}}(T) = I(X_{\mathrm{past}};X_{\mathrm{future}})$ and classifies processes by how it grows with window length. It is the foundational quantity that DCA, CPIC and the PFIB optimise. It is a property of the process alone and carries no notion of task relevance.

**Palmer, Marre, Berry and Bialek (2015), "Predictive information in a sensory population."** PNAS 112(22):6908–6913. doi:10.1073/pnas.1506855112; arXiv:1307.0225. **[FULL]**: Introduction, Section III (bounds on predictability) and Discussion read from the arXiv version.
The paper builds the IB bound $I_{\mathrm{future}} \le I^*_{\mathrm{future}}(I_{\mathrm{past}})$ for a moving-bar stimulus and shows that groups of retinal ganglion cells sit near it. Section III states that a compressed representation "can saturate this bound only if we extract the most predictive features".

The Discussion contains the clearest *pro*-prediction argument in this literature, and it bears directly on claim 1: "while it is difficult to guess how organisms will value information about particular features of the world, we know that value can be attached only to bits that have the power to predict the organism's future sensory experience … simply providing an efficient representation of the predictive information—separating the potentially valuable from the surely valueless—may take the system a long way toward its goal."

Read carefully, this argument treats predictiveness as a *necessary* condition for value. It does not claim that predictiveness is sufficient. Once a budget is imposed, the bound is saturated by the *most* predictive bits, which need not be the valuable ones. The paper does not draw that consequence. It is precisely the gap the project exposes.

**Sachdeva, Mora, Walczak and Palmer (2021), "Optimal prediction with resource constraints using the information bottleneck."** PLoS Comput Biol 17(3):e1008743. doi:10.1371/journal.pcbi.1008743. **[FULL]**: Introduction, Section 2.1 (stochastically driven damped harmonic oscillator) and Discussion, read through the fetch tool's extraction of the article HTML.
The paper applies GIB to the future of Gaussian processes. The optimal encoding of the past (position, velocity) is at most two-dimensional, and it gains its second dimension at a critical $\beta$ given by the GIB formula. It shows that the optimal encoder weighs features unequally: "encoding velocity and position is not equally important, even for equal compression levels"; "not all input dimensions are equally relevant for prediction". Relevance is defined as "the future behavior of that input". The authors caution that "we only expect our maximally predictive encodings to match biological filters" when the system has a behavioural goal requiring prediction.

What it establishes: the GIB entry structure applied to dynamical systems, and an explicit caveat that predictive optimality is the right yardstick only for prediction-driven goals.

What it does not do: analyse a competing irrelevant predictable signal.

**Still (2014), "Information bottleneck approach to predictive inference."** Entropy 16(2):968–989. doi:10.3390/e16020968. **[ABSTRACT]**, metadata only, from Crossref and search snippets; the MDPI site refused automated download.
A synthesis of the IB-for-prediction programme (optimal causal filtering and its thermodynamic interpretation). Cite as background only.

**Chalk, Marre and Tkačik (2018), "Toward a unified theory of efficient, predictive, and sparse coding."** PNAS 115(1):186–191. doi:10.1073/pnas.1711114115. **[ABSTRACT]** (Europe PMC).
The abstract shows that what an optimal code keeps depends on whether the objective is to recover the past or predict the future. Predictive coding can make responses either correlate or decorrelate their inputs, depending on stimulus statistics. This is relevant as evidence that the *choice of objective*, not only the data, determines the selected features. That is a general form of claim 1.

### B2. Slowness and temporal coherence

**Wiskott and Sejnowski (2002), "Slow feature analysis: unsupervised learning of invariances."** Neural Computation 14(4):715–770. doi:10.1162/089976602317318938. **[FULL]**: Section 2 (learning problem), Section 5 (Discussion, including 5.2 Future Perspectives).
SFA minimises $\langle \dot y_j^2\rangle$ subject to zero mean, unit variance and decorrelation (Eqs. 2.1–2.4), producing features "ordered by their degree of invariance".

On noise, Section 5 argues that "a slow signal corrupted by noise will usually be slower than a fast signal corrupted by noise of the same amount, so that the slow signal will still be the first one extracted. Only if the noise is unevenly distributed over the potential output signal components can one expect the slow components not to be correctly discovered." This is the SFA version of the project's observation that the ranking depends jointly on signal-to-noise and timescale.

Section 5.2 notes that "learning multiple invariances simultaneously leads to a significant degradation of performance". The abstract adds that the learned invariance depends "on only the training stimulus". The paper does not discuss slow *irrelevant* features.

**Franzius, Wilbert and Wiskott (2011), "Invariant object recognition and pose estimation with slow feature analysis."** Neural Computation 23(9):2289–2323. doi:10.1162/NECO_a_00171. **[FULL]**: Section 3.3.3 (Background and Distractors) and Section 4 (Discussion), read from the author reprint.
**This is the clearest statement in the SFA literature of the project's slow-nuisance problem.** Section 3.3.3 reads: "In natural scenes, the assumption that the slowest features are the most interesting can also break down to some extent. The circadian rhythm, for example, might be extracted by SFA, although it is not necessarily of interest. However, the timescales of the interesting features are typically not known." The circadian rhythm is a near-exact analogue of the project's session-time / satiety / engagement mode. The same section argues that background changes "typically happen on a different timescale" than object identity, so that "the background properties would enter the model output, [but] the relevant object variables should still be present as well". That argument implicitly assumes an output dimension large enough to hold both.

The Discussion adds that "the time structure of object presentation determines the learned representations". The paper does not give a formal counterexample or a remedy beyond suggesting adaptive timescales (citing Stone and Bray 1995) and attentional top-down mechanisms.

**Creutzig and Sprekeler (2008), "Predictive coding and the slowness principle: an information-theoretic approach."** Neural Computation 20(4):1026–1041. doi:10.1162/neco.2008.01-07-455. **[ABSTRACT]** (Europe PMC). The EPFL open-access copy is behind a bot wall.
The abstract says that the authors use IB to state an objective for "temporally local predictive coding" and show that "the linear case of SFA can be interpreted as a variant of predictive coding that maximizes the mutual information between the current output of the system and the input signal in the next time step". Linear SFA is thus a one-step Gaussian predictive bottleneck. I could not check the conditions; DCA (below) states the precise relation.

**Clark, Livezey and Bouchard (2019), "Unsupervised discovery of temporal structure in noisy data with dynamical components analysis."** NeurIPS 32, pp. 14267–14278 (arXiv journal-ref); arXiv:1905.09944. **[FULL]**: Sections 2.2–2.3 (predictive information, DCA), 3 (Related work: SFA, CCA, Tegmark) and 4 (neural data).
DCA finds a $d$-dimensional projection $V$ maximising the Gaussian predictive information of the projected series, $I^{\mathrm{pred}}_T(V^\top x)$. Section 3 gives the precise relations. Linear SFA solves

$$\max_V \operatorname{tr}(V^\top C_1^{\mathrm{sym}} V) \quad \text{subject to} \quad V^\top C_0 V = I,$$

with $C_0$ the covariance, $C_1$ the lag-one cross-covariance and $C_1^{\mathrm{sym}}$ its symmetrised version. The relaxed problem, with separate past and future projections, is CCA on $(x_t, x_{t+1})$, solved by the singular vectors of $C_0^{-1/2} C_1 C_0^{-1/2}$. The paper then states:
- for one-dimensional projections, SFA and DCA with a one-step window coincide;
- SFA and DCA agree for time-reversible processes and differ for time-irreversible or non-Markovian ones.

The paper also cites Tegmark (2019) for the point that "predictive features are not necessarily predictable, and vice versa" (past-side versus future-side features).

Section 4 is important for claim 10. DCA is validated by decoding behaviour (cursor kinematics, rat location) from the subspace, on the stated premise that these subspaces "should be more predictive of behavioral variables … since neural dynamics are believed to underlie or encode these variables". **This is the assumption the project falsifies** for a weak cognitive variable (the block prior) in the presence of a strong slow nuisance. DCA's comparison is against PCA, which DCA beats because PCA is "drawn to … noisy, high-variance dimensions". The project's point is the next step: predictive methods are in turn drawn to *slow*, high-variance dimensions.

**Meng, Luo and Bouchard (2022), "Compressed predictive information coding."** arXiv:2203.02051 (preprint; I found no venue). **[ABSTRACT]**, plus a skim of the introduction.
CPIC is a variational, IB-style extension of DCA: it compresses the past and maximises predictive information in a latent space. It reports recovery of noisy dynamics and "features predictive of exogenous variables in neuroscience data". It inherits DCA's premise.

**Turner and Sahani (2007), "A maximum-likelihood interpretation for slow feature analysis."** Neural Computation 19(4):1022–1038. doi:10.1162/neco.2007.19.4.1022. **[ABSTRACT]**, metadata only. The description below comes from the secondary account in Schüler and Wiskott, arXiv:2506.00580, which I fetched; I did not obtain the original PDF.
According to that account, linear SFA is recovered as the maximum-likelihood estimate of the emission model of a linear-Gaussian state-space model with AR(1) latents, "with exact equivalence only in the limit of zero observation noise". This is notable because the project's simulation model *is* this generative model with nonzero observation noise. It means the project's eigenvalue analysis can be read as studying probabilistic SFA away from its equivalence limit. I do not know whether Turner and Sahani discuss irrelevant slow latents.

**Sprekeler (2011), "On the relation of slow feature analysis and Laplacian eigenmaps."** Neural Computation 23(12):3287–3302. doi:10.1162/NECO_a_00214. **[ABSTRACT]** (Crossref).
SFA is a Laplacian-eigenmap embedding on a graph defined by temporal adjacency. This links SFA to the spectral contrastive theory below (HaoChen et al. 2021): in both, the representation is the bottom of a graph-Laplacian spectrum, and what is kept is whatever is most "connected" under the pairing.

**Escalante-B. and Wiskott (2013), "How to solve classification and regression problems on high-dimensional data with a supervised extension of slow feature analysis."** JMLR 14:3683–3719. **[FULL]** (abstract and Introduction).
Graph-based SFA replaces temporal adjacency by a "training graph" whose edges encode label similarity, so that "slowness" is defined with respect to the label. This is the SFA community's *supervised* fix for "the slowest features may not be the label-relevant ones". In the project's language it is changing the pairing (the "view" structure) so that only the relevant variable is shared.

**Richthofer and Wiskott (2015), "Predictable feature analysis."** ICMLA 2015, pp. 190–196. doi:10.1109/ICMLA.2015.158; arXiv:1311.2503. **[FULL]** (arXiv version, abstract and Introduction).
PFA replaces slowness by predictability under an explicit predictive model, motivated by agents that need a model of the consequences of their actions. It still selects by predictability, not task relevance.

**Becker and Hinton (1992), "Self-organizing neural network that discovers surfaces in random-dot stereograms."** Nature 355:161–163. doi:10.1038/355161a0. **[ABSTRACT]** (Crossref). Its content is as summarised in the GIB paper's Section 7.1, which I read.
IMAX maximises mutual information between the outputs of modules that see different inputs. The GIB paper notes that CCA is the linear special case of continuous IMAX. This is the ancestor of multi-view contrastive learning.

### B3. Computational mechanics and predictive state representations

**Shalizi and Crutchfield (2001), "Computational mechanics: pattern and prediction, structure and simplicity."** J. Stat. Phys. 104(3–4):817–879. doi:10.1023/A:1010388907793; arXiv:cond-mat/9907176. **[FULL]**: Sections IV–V (causal states; Theorems 1–3: causal states are maximally prescient, minimal and unique) and Appendix G.2 ("Decision-Theoretic Problems").
Causal states are the minimal sufficient statistic of the past for predicting the future of the observations.

Appendix G.2 contains **the most direct statement in this area of the gap between prediction-sufficient and task-sufficient statistics**: "On the one hand, it is not hard to concoct time-series tasks where the optimal rule of behavior does not use ε at all. On the other hand, if we simply aim to predict the process indefinitely far into the future, then because the causal states are minimal sufficient statistics for the distribution of futures (Thm. 2, Remark 4), the optimal rule of behavior will use ε." The statement is made in passing, with no example and no analysis of the budgeted case.

For the project, note that in a linear-Gaussian latent model the full predictive state contains every latent that affects future observations, so it contains the block prior. The project's failure is therefore not a failure of sufficiency but of *rate limitation*, which is the subject of the next two papers.

**Still, Crutchfield and Ellison (2010), "Optimal causal inference: estimating stored information and approximating causal architecture."** Chaos 20(3):037111. doi:10.1063/1.3489885; arXiv:0708.1580. **[FULL]**: Sections III–IV (Proposition 1, Lemma 1, Theorem 1) and VII (Conclusion).
This paper makes IB with $Y$ = future into a time-series modelling principle ("optimal causal filtering", Eq. 7: $\max\, I[R;\overrightarrow{X}] - \lambda I[\overleftarrow{X};R]$). Theorem 1 shows that it recovers the causal-state partition as $\lambda \to 0$. At finite $\lambda$ it yields "a graded model-complexity hierarchy of approximations to the causal architecture", and "abrupt changes in the hierarchy … capture distinct scales of structural organization". These are the discrete analogue of the GIB phase transitions.

Section III is explicit that the distortion function "determines what is considered to be 'relevant' … Since there is no universal distortion function, it has to be assumed ad hoc", and that in time-series modelling "there is a natural notion of relevance: the future data". In other words, the *definition* of relevance is predictive. No treatment of task relevance.

**Marzen and Crutchfield (2016), "Predictive rate-distortion for infinite-order Markov processes."** J. Stat. Phys. 163(6):1312–1338. doi:10.1007/s10955-016-1520-1 (correction: J. Stat. Phys. 182, 2021, doi:10.1007/s10955-021-02698-1); arXiv:1412.2859. **[FULL]**: Introduction and closing discussion of the arXiv version.
The paper computes predictive rate-distortion and IB curves via forward and reverse causal states. It frames the low-rate codebook as identifying "emergent macrostates" and "approximately predictive models of neural spike trains". The closing discussion notes that the method could be adapted to settings "in which other properties, besides structure or prediction, are desired, such as optimizing utility functions". The gap is acknowledged as a direction, not analysed.

**Littman, Sutton and Singh (2002), "Predictive representations of state."** NIPS 14 (conference December 2001). **[FULL]**: abstract, Section 1 and the closing discussion, from the proceedings PDF.
State is represented by predictions of tests (future action–observation sequences). Any system has a linear PSR whose size is no larger than its minimal POMDP. The paper is explicit that "we consider only predicting the system, not controlling it, so we do not designate an explicit reward observation". PSR state is prediction-sufficient by definition, and task relevance is out of scope.

**Jaeger (2000), "Observable operator models for discrete stochastic time series."** Neural Computation 12(6):1371–1398. doi:10.1162/089976600300015411. **[ABSTRACT]** (Crossref).
The precursor of linear PSRs. Its spectral estimation keeps the top singular directions of a past–future (Hankel) matrix, which is again a predictive truncation. I did not read the estimation section this session.

**Reinforcement-learning follow-ups on task-irrelevant predictable structure** (brief, since this may overlap other agents).
- Zhang, McAllister, Calandra, Gal and Levine (2021), "Learning invariant representations for reinforcement learning without reconstruction," ICLR 2021, arXiv:2006.10742. **[FULL]**: Introduction. Reconstruction and prediction world models "are task-agnostic: the models represent all dynamic elements they observe in the world, whether they are relevant to the task or not", for example "cloud shapes and architectural details". The paper's fix is bisimulation metrics, which use reward to define relevance.
- Wang, Du, Torralba, Isola, Zhang and Tian (2022), "Denoised MDPs: learning world models better than the world itself," ICML 2022 (PMLR 162), arXiv:2206.15477. **[FULL]**: Introduction and Section 3. It sorts information into four types by controllability and reward relevance, and calls the uncontrollable or reward-irrelevant types "noise distractors".

Both papers *assume* that the task signal (reward) is available during representation learning. The project's setting has no such signal for the block prior.

### B4. Contrastive and predictive self-supervised learning

**van den Oord, Li and Vinyals (2018), "Representation learning with contrastive predictive coding."** arXiv:1807.03748. **[FULL]**: Section 2 (motivation, InfoNCE, related work).
**This is the canonical statement of the hypothesis the project tested and falsified.** Section 2.1: "When predicting further in the future, the amount of shared information becomes much lower, and the model needs to infer more global structure. These 'slow features' that span many time steps are often more interesting (e.g., phonemes and intonation in speech, objects in images, or the story line in books)." Section 2.4: CPC "allows us to extract slow features, which maximize the mutual information of observations over long time horizons." The paper gives no caveat about slow uninteresting features.

**Tschannen, Djolonga, Rubenstein, Gelly and Lucic (2020), "On mutual information maximization for representation learning."** ICLR 2020; arXiv:1907.13625. **[FULL]**: abstract, Introduction and Section 3 overview.
Bijective encoders maximise mutual information trivially, yet the representations they learn can be poor. Success "cannot be attributed to the properties of MI alone" and depends on the inductive biases of the architecture and the estimator. This directly supports claim 5: a better value of the information objective does not mean a better representation.

**Lee, Lei, Saunshi and Zhuo (2021), "Predicting what you already know helps: provable self-supervised learning."** NeurIPS 34 (2021); arXiv:2008.01064. **[FULL]**: Sections 2–4 and Appendix B (jointly Gaussian warm-up), including Lemma 3.1, Assumption 4.1, Definition 4.1, Theorem 4.2, Remark 4.1, Assumption B.3 and Corollary B.4.
Setting: learn $\psi^*(x_1) = \mathbb{E}[X_2\mid X_1]$ (the pretext task) and then linearly regress the downstream $Y$ on $\psi$.

Key assumption: *conditional independence* $X_1 \perp X_2 \mid \bar Y$ with $\bar Y = [Y, Z]$, where $Z$ is any additional latent. Together with it, $\Sigma_{X_2 \bar Y}$ must be full rank $k+m$ (Assumption B.3; Assumption 4.1 in general). That is, the pretext target must depend on every direction of $Y$ and of $Z$.

Result (Corollary B.4, Gaussian case): $\mathbb{E}_L[Y\mid X_1]$ is exactly linear in $\psi^*$, so the approximation error is zero, and downstream sample complexity scales with $k+m$. Under approximate CI (Theorem 4.2), the excess risk is bounded by an estimation term plus an approximation term $(\epsilon_{\mathrm{CI}}^2 + \epsilon_{\mathrm{pre}}^2)/\beta^2$, where $1/\beta$ measures how weakly $X_2$ correlates with $\bar Y$. The authors call that term "non-reducible", which is the population-versus-estimation split of claim 4.

*Application to the project.* Take $X_1 = x_t$, $X_2 = x_{t+h}$ and $\bar Y = s_t$, the full latent vector (block prior plus nuisance plus others). Because the latents are Markov and the observation noise is white, $x_t \perp x_{t+h} \mid s_t$ holds *exactly*. The rank condition holds whenever every $\rho_i \ne 0$. **So the project's setting satisfies Lee et al.'s assumptions, and their theorem guarantees that the *full* ridge predictor $\mathbb{E}_L[x_{t+h}\mid x_t]$ linearly contains the prior.** This matches the project's finding that the prior is decodable from the full population but not from the rank-$k$ subspace.

Their *bottleneck* statement is Remark 4.1: apply PCA to $\psi(X_1)$ and keep "the top $km$ principal components". PCA of the fitted values $\mathbb{E}_L[x_{t+h}\mid x_t]$ is exactly rank-$k$ reduced-rank regression with identity output weighting. The guarantee needs the retained dimension to cover all of $\bar Y$, *nuisance latents included*. Below that dimension the theory says nothing. The components dropped first are those with the smallest predicted-future variance, i.e. the smallest RRR eigenvalues. **The project's setting therefore does not violate Lee et al.'s distributional assumptions. It violates their representation-size requirement, and the project's failure lives entirely in the regime the theorem does not cover.**

**Tosh, Krishnamurthy and Hsu (2021), "Contrastive learning, multi-view redundancy, and linear models."** ALT 2021, PMLR 132:1179–1206; arXiv:2008.10150. **[FULL]**: Sections 1, 2.4 (redundancy, Lemma 1), 4 (direct embeddings, Lemmas 6–7) and 5.
The key assumption is *multi-view redundancy*: both

$$\varepsilon_X = \mathbb{E}\big[(\mathbb{E}[Y\mid X]-\mathbb{E}[Y\mid X,Z])^2\big] \quad\text{and}\quad \varepsilon_Z = \mathbb{E}\big[(\mathbb{E}[Y\mid Z]-\mathbb{E}[Y\mid X,Z])^2\big]$$

are small. Under it, the predictor $\mu(x) = \mathbb{E}[\mathbb{E}[Y\mid Z]\mid X=x]$, which is linear in the contrastive density-ratio representation, is near-optimal (Lemma 1).

On dimension, the paper shows that low-dimensional embeddings *exist* when a hidden variable renders the views conditionally independent (Lemma 7). It states plainly that "they do not guarantee that there exist useful minimizers of (2) for any given dimension", and that "we do not actually have a handle on the relationship between embedding dimension and" approximation quality (end of Section 4.2.1 and Section 5).

*Application to the project.* With $X = x_t$, $Z = x_{t+h}$ and $Y$ = block prior, each view is a noisy readout of a weak latent. Combining the two views materially improves estimation of $Y$, so $\varepsilon_X$ is not small relative to $\mathrm{Var}(Y)$. **Redundancy fails precisely because the relevant latent is weak**, while a strong latent (the nuisance) would satisfy it. Tosh et al.'s Section 1 summarises the earlier line of Kakade and Foster (2007) and Foster et al. (2009): under redundancy, regression on a *low-dimensional CCA projection* is near-optimal. That is the multi-view-regression version of the project's question. Its message, as Tosh et al. summarise it, is that dimension reduction by canonical correlation is safe *when the task is redundant across views*. A weak latent with low canonical correlation is the typical non-redundant case.

**Kakade and Foster (2007), "Multi-view regression via canonical correlation analysis."** COLT 2007, LNCS 4539:82–96. doi:10.1007/978-3-540-72927-3_8. **[ABSTRACT]** (mlanthology record); the full text was not reachable.
The abstract says that "either view of the input is sufficient to make accurate predictions" (the redundancy assumption), and that the intrinsic dimensionality of CCA-norm ridge regression is governed by the canonical correlation coefficients. I did not verify the specific lemma bounding the target's weight on low-correlation directions. That lemma would make the connection to the project quantitative and should be read before citing.

**HaoChen, Wei, Gaidon and Ma (2021), "Provable guarantees for self-supervised deep learning with spectral contrastive loss."** NeurIPS 2021 (oral, per arXiv comment); arXiv:2106.04156. **[FULL]**: Section 3.3 (Assumptions 3.5–3.7, Theorem 3.8).
The representation of dimension $k$ minimises a spectral contrastive loss, equivalent to the top eigenvectors of the normalised augmentation-graph adjacency. Theorem 3.8 needs $k \ge 2r$ ($r$ = number of classes) and bounds the linear-probe error by $\tilde O(\alpha/\rho_{\lfloor k/2\rfloor}^2)$. Here $\alpha$ is the probability that augmentation obscures the label (Assumption 3.6), and $\rho_i$ is the $i$-way expansion (conductance) of the graph. The bound becomes small only when $k > 2m$, where $m$ is the number of weakly connected clusters (Assumption 3.5).

*Application.* Pairing $(x_t, x_{t+h})$ defines a temporal "augmentation graph" whose weakly connected clusters are the slowly mixing structures: session-time *and* block prior. Labels are recoverable (small $\alpha$) because the prior is slow. But if $k$ is smaller than twice the number of slow structures, $\rho_{\lfloor k/2\rfloor}$ is small and the guarantee is vacuous. **Bottlenecked SSL guarantees require the dimension to exceed the number of slow structures, nuisance included.**

**Tian, Sun, Poole, Krishnan, Schmid and Isola (2020), "What makes for good views for contrastive learning?"** NeurIPS 2020; arXiv:2005.10243. **[FULL]**: Section 3 (Proposition 3.1, the "sweet spot" and three regimes).
The views should share exactly the task-relevant information. In the "excess noise" regime, views share additional information that "is irrelevant for the downstream task" and that can "lead to worse generalization". Proposition 3.1: the optimal views minimise $I(v_1;v_2)$ subject to $I(v_1;y)=I(v_2;y)=I(x;y)$. The authors note that this cannot be applied without knowing the task.

The project's horizon is a *view-construction* knob. Under InfoMin, a slow nuisance shared by $x_t$ and $x_{t+h}$ is exactly "excess" shared information, and *lengthening* the horizon does not remove it when the nuisance is the slowest component.

**Wang, Guo, Deng and Lu (2022), "Rethinking minimal sufficient representation in contrastive learning."** CVPR 2022; arXiv:2203.07004. **[FULL]**: abstract, Introduction and Section 3 (Theorems 1–3).
A minimal sufficient representation keeps only information shared between views and can lose task-relevant information that is *not shared*. The proposed fix is to increase $I(z;x)$. This is a different failure from the project's: the block prior *is* shared between $x_t$ and $x_{t+h}$, and the project's loss is caused by the budget, not by non-sharing.

**Chen, Luo and Li (2021), "Intriguing properties of contrastive losses."** NeurIPS 2021; arXiv:2011.02803. **[FULL]**: Section 4 (feature suppression) and Sections 5–6.
This is the empirical definition of *feature suppression*: "a few bits of easy-to-learn shared features can suppress, and even fully prevent, the learning of other sets of competing features". It is shown on three probing datasets:
- **DigitOnImageNet**: more unique MNIST digits gives better MNIST accuracy and much worse ImageNet accuracy (Figure 6);
- **MultiDigits**: a larger digit suppresses a smaller one, with accuracy falling to near the random-network baseline (Table 4);
- **RandBit**: a few shared random bits disable learning of the RGB content (Figure 7).

The mechanism is attributed to "saturation of the distribution matching loss": a linear increase in bits needs an exponential increase in batch size. A generative VAE is "nearly" unaffected. The conclusion calls feature suppression "still an open challenge".

**Robinson, Sun, Yu, Batmanghelich, Jegelka and Sra (2021), "Can contrastive learning avoid shortcut solutions?"** NeurIPS 2021; arXiv:2106.11230. **[FULL]**: Section 2 (Definition 1, Propositions 1–2, Figure 2).
The paper defines suppression distributionally (Definition 1). Proposition 1: with uniform latent marginals, the infinite-negatives InfoNCE loss has global minimisers that suppress any given feature *and* minimisers that distinguish it, so "the possibility of feature suppression is built into the loss". Figure 2: across trained encoders, *lower InfoNCE loss is correlated with higher linear-readout error* on some tasks (texture, shape, STL10). This is a direct empirical instance of claim 5. Proposition 2: making negatives hard on features $S$ forces the encoder to suppress $S$.

**Xue, Joshi, Gan, Chen and Mirzasoleiman (2023), "Which features are learnt by contrastive learning? On the role of simplicity bias in class collapse and feature suppression."** ICML 2023, PMLR 202:38938–38970; arXiv:2305.16536. **[FULL]**: Sections 3 (data model, linear model, spectral losses) and 5 (Theorems 5.1, 5.4, Remark 5.2, Figures 4–5).
This is the **closest formal analogue of the project's rule**. The data are $x = u + \xi$, with orthonormal feature directions (class, subclass, irrelevant features) of strengths $\phi_j$, and the encoder is linear, $f(x) = Wx + b$, with $p$ outputs trained on the spectral contrastive loss (Eq. 1). Augmentation redraws the noise.

Theorem 5.1 (Feature Suppression 1): if the class-feature variance $\phi_1^2$ "is not among the $p$ largest elements" of the tuple of feature variances, then the *minimum-norm* global minimiser has zero weight on the class feature, even though *some* global minimiser represents it. Remark 5.2 covers the converse and the tie case. Figure 4 shows the transition at equality of variances. Larger embedding dimension relieves the suppression (Figure 5).

Theorem 5.4 (Feature Suppression 2): high-dimensional irrelevant features that augmentation preserves suppress the class feature *for any* $p$.

The mapping is direct: "feature variance shared across augmented views" ↔ "predictable variance shared across lag $h$"; "embedding dimension $p$" ↔ "rank $k$"; "augmentation that preserves the irrelevant feature" ↔ "a lag over which the nuisance barely decorrelates".

---

## (c) Bearing on the candidate claims

**Claim 1 (predictive objectives favour statistically predictable, not necessarily task-relevant, structure): established.**
The formal core is GIB Theorem 3.1: the predictive bottleneck admits components in order of canonical correlation with the future, with no reference to any task. The explicit acknowledgements are:
- Shalizi and Crutchfield 2001, Appendix G.2 ("not hard to concoct time-series tasks where the optimal rule of behavior does not use ε");
- Chechik and Tishby 2002 and GIB Section 7.3 (the relevance variable contains irrelevant structures);
- Franzius et al. 2011, Section 3.3.3 (the circadian rhythm);
- Zhang et al. 2021 (world models "represent all dynamic elements … whether they are relevant to the task or not");
- the whole feature-suppression literature.

The novelty of claim 1 as a general statement is nil. Its instantiation for neural population subspaces and a cognitive latent is new as far as I found.

**Claim 2 (strong slow nuisance variables can dominate weak relevant variables): established in mechanism, with formal analogues.**
- Xue et al. 2023, Theorem 5.1, is the formal "strong irrelevant feature displaces weak relevant feature under a dimension budget" result for linear contrastive learning.
- Chen et al. 2021 give the empirical "a few easy bits suppress everything else".
- Franzius et al. 2011 give the slow-nuisance (circadian) remark.
- Wiskott and Sejnowski 2002, Section 5, discuss the noise–timescale interplay.

In the GIB language the dominance condition is simply $c_{\mathrm{nuis}}(h) > c_{\mathrm{rel}}(h)$, i.e.

$$\frac{\sigma_n^2\rho_n^h}{\sigma_n^2+\sigma_\varepsilon^2} > \frac{\sigma_r^2\rho_r^h}{\sigma_r^2+\sigma_\varepsilon^2}.$$

Deriving that per-latent formula is straightforward. The project's contribution is that it holds for real data, at an extreme ratio (about 23% versus 0.2% of variance).

**Claim 3 (changing horizons does not guarantee recovery): straightforward from GIB, and directly contradicts the optimistic CPC statement.**
CPC Section 2.1 asserts that longer horizons isolate "slow features" that are "more interesting". The GIB threshold depends on $h$ only through $\rho_i^h$. If the nuisance is both slower ($\rho_n > \rho_r$) and stronger, its advantage *grows* with $h$, because the ratio $(\rho_n/\rho_r)^h$ increases. Franzius et al. note that "the timescales of the interesting features are typically not known". I found no paper that states the horizon result formally, but it is a one-line consequence of the formulas above. Its value is as a counter to the CPC intuition rather than as new mathematics.

**Claim 4 (more data cannot fix a population-objective limitation): established in vocabulary.**
- GIB, PFIB and OCI are population objectives.
- Lee et al. 2021 split the excess risk into an estimation term and approximation terms they call "non-reducible" (Theorem 4.2 and the discussion after it).
- Robinson et al. 2021, Proposition 1, put suppression in the population loss itself ("not simply due to a failure to sufficiently optimize the loss").
- Chen et al. 2021 show the batch-size requirement grows exponentially.

The project's split into population selection versus finite-sample estimation matches this vocabulary.

**Claim 5 (better predictive performance can coincide with worse downstream representation quality): established.**
Robinson et al. 2021, Figure 2, show lower InfoNCE loss correlating with higher downstream error on some tasks. Tschannen et al. 2020 show that MI maximisation alone does not explain quality. Chen et al. 2021, Figure 6, show a learnable shared feature trading off against the downstream task. InfoMin's "excess noise" regime makes the same point.

**Claim 6 (multi-horizon prediction can fail to resolve nuisance competition): straightforward in the factorised model, formally open in general.**
PFIB (Creutzig et al. 2009) is the multi-horizon version: past window to future window. In the project's factorised model (orthogonal loadings, isotropic white noise) the past–future problem decomposes latent by latent, and each latent contributes its own past–future canonical correlation. (Each latent's projected series is a scalar AR(1)-plus-noise process whose Hankel matrix has rank one; this is my derivation.) The ranking is therefore again by one scalar per latent, and any weighting over horizons cannot reorder two latents if one dominates the other at every horizon. I found no paper that states this. The general, non-factorised case, where a nuisance is stronger but faster, is open; see section (d).

**Claim 7 (noisy nuisance proxies can improve recovery): established in spirit; the specific form is open.**
The IB-with-side-information formulation (Chechik and Tishby 2002) is exactly "supply information about an irrelevant variable and penalise retaining it". Its abstract argues that "in many other cases it is in fact easier to specify what is irrelevant than what is". GIB Section 7.3 sets up the Gaussian version but leaves it unsolved. In SSL the analogue is augmentation that destroys the irrelevant feature (Xue et al. Theorem 5.4 and the InfoMin view design). The specific claim — that *regressing out a noisy measurement* of the nuisance beats whitening, and by how much as a function of proxy noise — is not in this literature.

**Claim 8 (diversity across environments can improve relevant-latent recovery): partially established, via view design.**
InfoMin (Tian et al. 2020) and Xue et al. (2023) say that views should vary the irrelevant factor while preserving the relevant one. Pairing samples across sessions or environments, where the nuisance differs and the task latent's structure is shared, is the time-series analogue. Escalante and Wiskott's training graphs are a supervised version. I found no explicit environment-diversity theorem for predictive or slowness objectives in this area; the invariance literature (another agent's area) is the likely home.

**Claim 9 (identifiability and recoverability are distinct): implicitly present; not named this way.**
- Lee et al.'s conditional-independence theorem guarantees that the *full* predictor contains the target. That is the identifiability or information-availability side. The truncation in Remark 4.1 is a separate question that their guarantee does not cover.
- Tosh et al. separate the *existence* of useful low-dimensional embeddings from whether the *minimisers* of the objective are useful (Section 4.2).
- Robinson et al. Proposition 1 shows that both suppressing and non-suppressing encoders are optimal.
- Xue et al. show that some global minimiser represents the class feature, while the minimum-norm one does not.

These distinctions match the project's split. The explicit two-word framing is not used in this literature.

**Claim 10 (weak computational signals can be overlooked by predictive neural population subspace methods): not addressed in this area; the area's methods assume the opposite.**
DCA (Section 4) and CPIC validate predictive subspaces by decoding behaviour, assuming that dynamics encode behaviour. Palmer et al.'s Discussion argues that value lives only in predictive bits. No paper in this area tests a weak cognitive latent against a slow nuisance in neural data. This is the most defensible locus of novelty from the standpoint of this literature, although the neural-methods agents should check for direct precedents.

---

## (d) Open problems and gaps (specific enough to be research questions)

The six problems are written as paragraphs so that their formulas render.

**Problem 1: an RRR analogue of the GIB phase transitions.** GIB gives closed-form entry thresholds for CCA, namely $\beta^c_i = 1/c_i^2$. What is the analogous rate–distortion characterisation of rank-$k$ reduced-rank *ridge* regression, i.e. mean-squared-error distortion on $x_{t+h}$ with a ridge penalty? This would give a unified "entry threshold" for PCA, RRR and CCA as three distortion and whitening choices. One could then state exactly when a weak relevant latent enters before a nuisance, as a function of the latent variances, autocorrelations, horizon and ridge. The Wolf–Ziv remote-source framework is the natural starting point.

**Problem 2: closed-form Gaussian IB with side information in the factorised latent model.** GIB Section 7.3 leaves the side-information problem as an unsolved matrix equation. In the project's factorised model, take the irrelevance variable to be a noisy nuisance proxy; the problem should then decouple. Derive how the proxy noise variance shifts the nuisance's entry threshold, and compare with simply partialling the proxy out. This would turn claim 7 into a theorem with a quantitative proxy-quality requirement.

**Problem 3: a multi-horizon dominance theorem.** In the factorised model each latent has a single past–future canonical correlation under PFIB. Prove that if a nuisance latent dominates the relevant latent in both signal-to-noise and autocorrelation, then no weighting of horizons (no choice of future window) reorders them. Characterise the region (nuisance stronger but faster) where a horizon choice *can* reorder them. This would make claims 3 and 6 precise and is likely short.

**Problem 4: a truncated Lee–Lei–Saunshi–Zhuo bound.** Extend Theorem 4.2 / Remark 4.1 to a representation truncated below the dimension of the full latent vector $\bar Y$. The excess risk on the task variable should be governed by the spectral position of its loading in $\mathrm{Cov}(\mathbb{E}[X_2\mid X_1])$, giving a *bottlenecked* SSL guarantee or impossibility result. As far as I found, the SSL theory has no such statement for the bottlenecked predictive (non-contrastive) case; Xue et al. come closest for contrastive learning.

**Problem 5: a temporal version of Xue et al. Theorem 5.1 with nonlinear encoders.** Under temporal InfoNCE (CPC) with nonlinear encoders, when is suppression of a weak slow latent driven by the dimension budget (Theorem 5.1-like), and when by loss saturation and simplicity bias (Chen et al., Theorem 5.4-like)? This decides whether increasing the rank is a sufficient remedy in deep predictive models of neural data.

**Problem 6: a redundancy diagnostic for neural data.** Tosh et al.'s redundancy gap $\varepsilon_X$ (how much a second lagged view adds to decoding the task variable) is estimable when the task variable is known. Does it predict, across task variables and areas, which variables predictive subspaces will capture? This would convert the theory into a practical diagnostic for claim 10.

---

## (e) Terminology map

The table translates the project's terms into the vocabulary of each sub-area. Notes on the less obvious entries follow it.

| Project term | IB / predictive information | SFA / slowness | Computational mechanics / PSR | SSL / contrastive theory |
|---|---|---|---|---|
| predictive relevance | relevant information about the future (the relevance variable); "predictive information" | slowness; temporal invariance; predictability | prescience; statistical relevance basis | shared information between views; MI between views |
| computational / behavioural relevance | value, behavioural goal (Palmer; Sachdeva) | the "interesting" features (Franzius) | utility; "optimal rule of behavior" (Shalizi–Crutchfield) | downstream task label; task-relevant information |
| nuisance latent | irrelevant structure in the relevance variable; the irrelevance variable of IB with side information | uninteresting slow feature (e.g. circadian rhythm) | not discussed | irrelevant, easy or competing feature; shortcut; style; distractor |
| rank-k encoder / budget | finite trade-off parameter; compression rate; number of active eigenvectors | number of output features | coding rate; statistical complexity budget | embedding dimension |
| eigenvalue entry rule | critical trade-off values (structural phase transitions) | ordering by slowness value | hierarchy of causal-state approximations | "among the p largest feature variances" (Xue et al. Theorem 5.1) |
| horizon | lag between past and future | time step of the derivative | future length | view-generation or augmentation strength |
| full-population decodability | sufficiency; information present in the input | — | causal states (minimal sufficient statistic) | approximation error of the full representation |
| recoverability failure | budgeted IB drops low-canonical-correlation components | — | rate-limited causal filtering | feature suppression; class collapse |
| nuisance proxy regression | IB with side information | — | — | augmentation that destroys the irrelevant feature |
| identifiability vs recoverability | sufficiency vs rate-limited selection | — | — | existence of useful embedding vs usefulness of the minimiser |

Notes on the table:
- In the second row, Denoised MDPs uses "reward-relevant and controllable information" for the RL version of behavioural relevance.
- In the third row, the RL papers call nuisance latents "noise distractors" or "task-irrelevant details".
- In the eighth row, regressing out a nuisance proxy also corresponds to "negative information" in the IB-with-side-information sense.

---

## Sources: reading levels at a glance

The full-text reading was done on these sources:
- Chechik et al. 2005;
- Palmer et al. 2015;
- Sachdeva et al. 2021, read through the fetch tool's extraction;
- Wiskott and Sejnowski 2002;
- Franzius et al. 2011;
- Clark et al. 2019 (DCA);
- Escalante and Wiskott 2013 (introduction only);
- Richthofer and Wiskott (arXiv version: introduction);
- Shalizi and Crutchfield 2001;
- Still, Crutchfield and Ellison 2010;
- Marzen and Crutchfield 2016 (arXiv);
- Littman, Sutton and Singh (PSR);
- Chechik and Tishby 2002 (abstract and introduction);
- van den Oord et al. 2018;
- Tschannen et al. 2020;
- Lee et al. 2021;
- Tosh et al. 2021;
- HaoChen et al. 2021;
- Tian et al. 2020;
- Wang et al. 2022;
- Chen et al. 2021;
- Robinson et al. 2021;
- Xue et al. 2023;
- Zhang et al. 2021 (introduction);
- Wang et al. 2022, Denoised MDPs (introduction and Section 3).

At ABSTRACT or metadata level only:
- Tishby, Pereira and Bialek 1999;
- Creutzig, Globerson and Tishby 2009 (PFIB);
- Creutzig and Sprekeler 2008;
- Bialek, Nemenman and Tishby 2001;
- Still 2014;
- Turner and Sahani 2007 (plus a secondary account);
- Sprekeler 2011;
- Becker and Hinton 1992;
- Jaeger 2000;
- Kakade and Foster 2007;
- Meng et al. 2022 (CPIC);
- Chalk et al. 2018.

Unverified content claims:
- the Wolf and Ziv 1970 reverse-water-filling characterisation (I verified only the bibliographic record);
- the specific Kakade–Foster lemma relating redundancy to canonical correlations;
- whether PFIB (Creutzig et al. 2009) discusses behavioural relevance (full text not obtained).
