# Literature notes 07: gap topics for the mathematical framework

Agent 07, written 2026-12-06. Scope: eight specific gap topics requested by the coordinator (second-order blind
source separation; stationary subspace analysis; frequency-domain principal components; PCA of random walks and
smooth data; nonsense correlations; information-limiting correlations; misspecified estimation and learning-curve
shape; common principal components). BibTeX for every verified entry is in `bib/07_gap_topics.bib`.

Reading-level tags follow the shared brief. **[FULL]** means I fetched the full text this session and read the
named sections. **[ABSTRACT]** means I verified only metadata and the abstract (from Crossref, OpenAlex, PubMed,
the publisher or a repository page). Where a claim about a closed paper is supported only through a secondary
source that I did read in full, I say so explicitly and name the secondary source.

---

## (a) Overview and mapping onto the project

The project's simulation model is a linear-Gaussian latent process. Write the observations as

$$x_t = L s_t + \varepsilon_t, \qquad s_{i,t} = \rho_i s_{i,t-1} + \eta_{i,t},$$

with independent latent AR(1) processes of stationary variance $\sigma_i^2$ and lag-one autocorrelation $\rho_i$, and
white noise $\varepsilon_t$ with covariance $\sigma_\varepsilon^2 I$. The lagged covariances are then

$$C(0) = L\,\mathrm{diag}(\sigma_i^2)\,L^\top + \sigma_\varepsilon^2 I, \qquad C(\tau) = L\,\mathrm{diag}(\sigma_i^2 \rho_i^{|\tau|})\,L^\top \quad (\tau \neq 0).$$

The white noise drops out of every lag $\tau \neq 0$. Each latent's *normalised* autocorrelation function is
$\rho_i^{|\tau|}$, which depends only on $\rho_i$.

The eight topics answer four questions that the framework needs.

The first question is whether the relevant latent is identifiable at all. Second-order blind source separation
(AMUSE, Molgedey–Schuster, SOBI, TDSEP) gives the classical answer for exactly this observation model. Uncorrelated
stationary sources mixed linearly can be recovered from lagged covariances alone, up to permutation, sign and scale,
when every pair of sources differs in normalised autocovariance at some lag in the set used. When a group of
sources ties at every lag used, only the subspace spanned by that group is recovered. For AR(1) latents with
distinct coefficients the condition holds at lag one, so the block-prior latent is identifiable even though a
rank-$k$ predictive objective does not select it. This is the cleanest literature anchor for the project's claim 9,
that identifiability and recoverability are distinct obstacles.

The second question is whether variation across epochs, sessions or subjects can identify a nuisance subspace.
Stationary subspace analysis (SSA) and its BCI descendants (stationary CSP, and the cross-subject transfer of
non-stationary subspaces) estimate the directions whose mean and covariance change across epochs or sessions and
then project them out. Common principal components (Flury) is the static multi-group version: covariance matrices
that share one eigenbasis across groups. These are the precedents for claim 8.

The third question is why slow nuisance dominates variance-ranked and predictability-ranked decompositions. Several
literatures give the mechanism. PCA of a high-dimensional random walk puts about 61% of the variance in the first
component, with explained-variance ratios $6/(\pi^2 k^2)$ and cosine-shaped component time courses (Antognini and
Sohl-Dickstein). Smooth or shifted data produce oscillatory "phantom" components that cross-validation does not
remove (Shinn; Novembre and Stephens for spatial data). Slowly varying series produce nonsense correlations and
spurious regressions (Yule; Granger and Newbold; Phillips; Harris for neuroscience). Brillinger's frequency-domain
(dynamic) principal components are the stationary-process generalisation in which components are ranked by spectral
power, so the ranking favours whatever has the most low-frequency power.

The fourth question is why decision-relevant information can sit in low-variance directions, and why more data
cannot repair an objective mismatch. The information-limiting-correlations literature (Moreno-Bote et al.;
Kanitscheider et al.; Kohn et al.; Rumyantsev et al.) shows empirically and theoretically that the noise directions
that limit coding are tiny compared with the dominant noise modes. Rumyantsev et al. report that the largest noise
mode in mouse V1 is perpendicular to the visual signal. White (1982) gives the pseudo-true-parameter view of
misspecified estimation. Viering and Loog document "dipping" learning curves, in which an objective that differs
from the evaluation metric gets worse as data grow without bound.

---

## (b) Source entries

### Topic 1. Second-order blind source separation using temporal structure

**Tong, L., Liu, R.-w., Soon, V. C., and Huang, Y.-F. (1991). Indeterminacy and identifiability of blind
identification. *IEEE Transactions on Circuits and Systems* 38(5), 499–509. doi:10.1109/31.76486.**
[ABSTRACT]: Crossref metadata and abstract (via OpenAlex). The full text is closed and I found no open copy.

The abstract says the paper formalises "acceptable indeterminacy" as an equivalence relation, defines
identifiability, exhibits "two identifiable cases" with algorithms, and evaluates FOBI, EFOBI and AMUSE. It finds
that AMUSE does better than EFOBI "in the case of nonwhite source signals". I could not read the identifiability
theorem itself. Note on names: the 1991 paper's author order is Tong, Liu, Soon, Huang (Crossref). The AMUSE algorithm itself is usually cited to a 1990 ISCAS paper by Tong, Soon, Huang and Liu ("AMUSE: a
new blind identification algorithm", Proc. IEEE ISCAS 1990, 1784–1787). That reference appears in the reference
list of Miettinen et al. (2016), which I read, but I did not fetch it.

**Molgedey, L. and Schuster, H. G. (1994). Separation of a mixture of independent signals using time delayed
correlations. *Physical Review Letters* 72(23), 3634–3637. doi:10.1103/PhysRevLett.72.3634.** [ABSTRACT]

The abstract says the separation of $n$ linearly superimposed uncorrelated signals "is reduced to an eigenvalue
problem which involves the simultaneous diagonalization of two symmetric matrices whose elements are measureable
time delayed correlation functions". This is the physics-literature version of AMUSE: diagonalise the zero-lag and
one lagged covariance matrix simultaneously.

**Belouchrani, A., Abed-Meraim, K., Cardoso, J.-F., and Moulines, E. (1997). A blind source separation technique
using second-order statistics. *IEEE Transactions on Signal Processing* 45(2), 434–444. doi:10.1109/78.554307.**
[ABSTRACT]: Crossref and OpenAlex abstract. OpenAlex lists only a dead CiteSeerX/Villanova PostScript copy, and I
found no open full text.

The abstract describes SOBI as relying "only on stationary second-order statistics that are based on a joint
diagonalization of a set of covariance matrices", with an asymptotic performance analysis. I could **not** read the
paper's own identifiability theorem, so I do not cite a theorem number. Its content is stated below through
secondary sources that I read in full.

**Ziehe, A. and Müller, K.-R. (1998). TDSEP — an efficient algorithm for blind separation using time structure.
In L. Niklasson, M. Bodén and T. Ziemke (eds.), *ICANN 98* (Perspectives in Neural Computing), Springer, London,
675–680. doi:10.1007/978-1-4471-1599-1_103.** [ABSTRACT]: metadata only, from Crossref and the TU Berlin group's
BibTeX file at doc.ml.tu-berlin.de. I could not open the Springer page or the abstract.

Pan et al. (2022, read in full, below) describe TDSEP as "a BSS algorithm which generalizes AMUSE in another
direction" than SOBI does, namely by jointly diagonalising several time-delayed correlation matrices.

**Secondary sources read in full that state the identifiability condition precisely:**

*Miettinen, J., Illner, K., Nordhausen, K., Oja, H., Taskinen, S., and Theis, F. J. (2016). Separation of
uncorrelated stationary time series using autocovariance matrices. *Journal of Time Series Analysis* 37(3),
337–354. doi:10.1111/jtsa.12159; arXiv:1405.3388.* [FULL]: Sections 2–4 of the arXiv version.

Section 2 defines the second-order source separation (SOS) model as $x_t = \mu + \Omega z_t$ with assumptions (A1),
$E z_t = 0$ and $E z_t z_t^\top = I$, and (A2), $E z_t z_{t+\tau}^\top = \Lambda_\tau$ diagonal for all $\tau$. The
sources need only be uncorrelated and weakly stationary, not independent, and the paper notes that "the mixing
matrix may now be identifiable for any number of gaussian components", unlike independent component analysis on
i.i.d. data. Section 3.1 defines AMUSE: it requires that "for some lag $\tau > 0$, the diagonal elements of
$\Lambda_\tau$ are distinct". The paper calls this a drawback, since "for the chosen lag $\tau$, the eigenvalues in
$\Lambda_\tau$ must be distinct. This is of course never known in practice." SOBI is motivated as the remedy:
jointly diagonalise $K$ whitened autocovariance matrices $R_k = S_0^{-1/2} S_k S_0^{-1/2}$ by maximising
$\sum_k \| \mathrm{diag}(U R_k U^\top) \|^2$ over orthogonal $U$. Section 4 assumption (A3) requires the diagonal
elements of $\sum_k \Lambda_k^2$ to be strictly decreasing, which "guarantees the identifiability of the mixing
matrix (with the specified autocovariance matrices)". (A3) is a sufficient condition and also fixes the ordering.

*Virta, J. and Nordhausen, K. (2021). Determining the signal dimension in second order source separation.
*Statistica Sinica* 31, 135–156. doi:10.5705/ss.202018.0347.* [FULL]: Section 1 and the assumptions and lemmas of
Section 2.

Section 1 states the pairwise condition precisely. The SOBI estimate "is consistent (up to permutation and signs of
its rows) if, for all pairs of sources, there exists a lag $\tau \in \mathcal{T}$, such that the lag-$\tau$
autocovariances of the two sources differ; see Belouchrani et al. (1997); Miettinen et al. (2014, 2016)." Section 2
handles the failure case. Sources are partitioned into groups "with matching autocovariance structures on all lags
$\tau \in \mathcal{T}$"; tied components are "indistinguishable to SOBI", which "makes the individual signals
unestimable". Lemma 2 shows that the estimated rotation is block-diagonal up to $O_p(T^{-1/2})$ off-diagonal
blocks, with one block per group of tied sources. In other words, **when sources tie, the span of the tied group
is still identified, but the individual sources within it are not.** Assumption 1 (every signal has a nonzero
autocovariance at some lag in $\mathcal{T}$) is what separates signal from white noise. White-noise components
form their own group.

*Kofidis, E. (2016). Blind source separation: fundamentals and recent advances (a tutorial overview presented at
SBrT-2001). arXiv:1603.03089.* [FULL]: Section 3, pp. 6–7.

This tutorial gives the clean AMUSE argument. Whitening leaves an orthogonal ambiguity $Q$. If there is a lag $k$
for which no two sources have the same autocorrelation (its eq. 11), then
$R_{\bar u}(k) = Q R_a(k) Q^\top$ is an eigendecomposition with distinct eigenvalues, which determines $Q$ up to
sign and order. It also warns that "if two sources have different, but similar, power spectra, the separation will
be theoretically possible but with practically unreliable results", and that SOS methods cannot separate white
(i.i.d.) sources.

*Pan, Y., Matilainen, M., Taskinen, S., and Nordhausen, K. (2022). A review of second-order blind identification
methods. *WIREs Computational Statistics* 14(4), e1550. doi:10.1002/wics.1550; PMC9540980.* [FULL]: Sections 2
and 3.5, read via PMC. The last ~26k characters, mostly references, were not read.

Section 2 restates the SOS model with mutually uncorrelated, jointly weakly stationary sources and diagonal
$D_\tau$. It says the AMUSE unmixing matrix "is uniquely defined only if all the eigenvalues" of the lagged
whitened autocovariance are distinct. It notes that more than two matrices "can be exactly jointly diagonalized
only if they commute", which is why SOBI uses approximate joint diagonalisation. TDSEP is described as a
generalisation of AMUSE. Section 3.5 covers block-nonstationary variants (NSS-TD-JD), the bridge to topic 2.

**What this establishes for the project.** Apply the condition to the independent-AR(1) model above. The normalised
lag-$\tau$ autocorrelation of latent $i$ is $\rho_i^\tau$. For $|\rho_i|, |\rho_j| < 1$ and any odd lag $\tau$ in
the set used, $\rho_i^\tau = \rho_j^\tau$ holds only if $\rho_i = \rho_j$. Hence, in the noise-free square-mixing
SOS model, **latents with pairwise distinct AR coefficients are identifiable from second-order statistics, and lag
one alone suffices (AMUSE).** This does not depend on the latent variances $\sigma_i^2$. That is the key contrast
with the rank-$k$ objectives in the brief, whose eigenvalues ($(\sigma_i^2\rho_i^h)^2/(\sigma_i^2+\sigma_\varepsilon^2+\lambda)$
for RRR, for example) mix variance and autocorrelation and select only the top $k$.

With orthonormal loadings and isotropic white noise the link is exact. The whitened lag-$h$ matrix is

$$C(0)^{-1/2} C(h)\, C(0)^{-1/2} = L\,\mathrm{diag}\!\left(\frac{\sigma_i^2 \rho_i^h}{\sigma_i^2+\sigma_\varepsilon^2}\right) L^\top \quad \text{(within the span of } L\text{)},$$

whose eigenvalues are the brief's CCA quantities at $\lambda = 0$. So AMUSE at lag $h$ *is* the full-rank,
symmetrised version of the CCA eigenproblem. Run at full rank, it separates every latent whose eigenvalue is
distinct. The rank-$k$ truncation, which keeps the top-$k$ eigenvalues, is what drops the prior. Two caveats follow.

The first caveat is that noise changes the identifiability condition. Whitening with $C(0)$ inflates each latent's
variance by $\sigma_\varepsilon^2$, so what must be distinct is the attenuated value
$\sigma_i^2\rho_i^h/(\sigma_i^2+\sigma_\varepsilon^2)$, not $\rho_i$ itself. Two latents with different $\rho$ can
tie after attenuation. Using lags $\tau \geq 1$ only, as SOBI does with an explicit white-noise model, or multiple
lags restores the $\rho$-based condition. I did not read Belouchrani et al.'s treatment of additive noise directly.

The second caveat is that BSS identifiability is only up to permutation. Separating the sources does not say which
separated component is "the block prior". Some external information (a behavioural covariate, or a known
autocorrelation signature) is still needed to label it. So "identifiable" in the BSS sense means "recoverable as one
of the $p$ separated components". That is weaker than "selected by an unsupervised criterion".

Finite-sample difficulty is governed by how close the autocorrelations are. Kofidis's warning, Miettinen et al.'s
asymptotic covariance results and Virta–Nordhausen's Lemma 2 all point the same way: near-ties make separation
unreliable even where it is identifiable.

### Topic 2. Stationary subspace analysis and nonstationarity across epochs

**von Bünau, P., Meinecke, F. C., Király, F. C., and Müller, K.-R. (2009). Finding stationary subspaces in
multivariate time series. *Physical Review Letters* 103(21), 214101. doi:10.1103/PhysRevLett.103.214101.**
[ABSTRACT]: APS landing page and OpenAlex abstract. The full text is closed. Method details below come from two
follow-ups that I read in full.

The abstract says SSA "decomposes a multivariate time series into its stationary and nonstationary part". It rests
on two assumptions: (a) observed signals are linear superpositions of stationary and nonstationary sources, and
(b) "the nonstationarity is measurable in the first two moments". Applied to EEG, it finds stationary components
"that lead to a significantly improved prediction accuracy".

**Király, F. J., von Bünau, P., Meinecke, F. C., Blythe, D. A. J., and Müller, K.-R. (2012). Algebraic geometric
comparison of probability distributions. *Journal of Machine Learning Research* 13, 855–903. arXiv:1108.1483.**
[FULL]: Section 5.1 (restatement of SSA) and Appendix B, Remark B.35 and Proposition B.36.

Section 5.1 restates SSA from the original letter. Write $x(t) = A_s s_s(t) + A_n s_n(t)$, where the sources "are
not assumed to be independent or uncorrelated". The mixing matrix is not identifiable, but the projection $P$ onto
the stationary sources is, up to a linear transformation of its image, with $P A_n = 0$. The data are cut into $m$
epochs, and $P$ solves

$$P^\ast = \arg\min_{PP^\top = I} \sum_{i=1}^m D_{\mathrm{KL}}\!\left[\mathcal{N}(\hat\mu^s_i, \hat\Sigma^s_i)\,\|\,\mathcal{N}(0, I)\right],$$

where $\hat\mu^s_i$ and $\hat\Sigma^s_i$ are the projected epoch mean and covariance after centring and whitening
the average epoch. Appendix B gives the identifiability result. Proposition B.36 says that a $d$-dimensional
subspace $S$ of $\mathbb{C}^D$ on which generic linear or quadratic polynomials $f_1,\dots,f_N$ vanish (one per
epoch-difference in mean or covariance) is identifiable from them if $N \geq D - d + 1$, and not identifiable from
a single quadric. Remark B.35 says the highest-dimensional part of their common zero set is $S$ iff $N > D - d$.
So the number of epoch contrasts needed scales with the number of non-stationary dimensions $D - d$, not with $D$.

**Flumian, L., Matilainen, M., Nordhausen, K., and Taskinen, S. (2021). Stationary subspace analysis based on
second-order statistics. arXiv:2103.06148.** [FULL]: Sections 1–3. The arXiv journal reference gives "Journal of
Applied and Computational Mathematics, 436, 115379, 2024", which I did not verify against the journal, so the BibTeX
entry cites the arXiv version.

Section 2.1 writes the SSA model with assumptions (A1)–(A4). The stationary part has fixed mean and identity
covariance. The nonstationary part has time-varying mean and diagonal covariance $D_t$, normalised over the
observed span. The two parts are uncorrelated at all lags. Section 2.1 notes that "the stationary components are
only specified up to a rotation". The paper connects SSA to supervised dimension reduction: epochs play the role
of slices in sliced inverse regression and SAVE (Section 2.2). It also extends SSA to detect nonstationarity in
autocorrelation as well as in mean and variance, by jointly diagonalising the three nonstationarity matrices
(Section 2.8, "SSAcomb"). Section 3 stresses that "the choice of the number of intervals K and how they are
divided is crucial".

**Samek, W., Vidaurre, C., Müller, K.-R., and Kawanabe, M. (2012). Stationary common spatial patterns for
brain–computer interfacing. *Journal of Neural Engineering* 9(2), 026013. doi:10.1088/1741-2560/9/2/026013.**
[ABSTRACT]

The abstract says non-stationarities in EEG "may come from many different sources, for instance, electrode
artefacts, muscular activity or changes of task involvement". It proposes "a method which regularizes CSP towards
stationary subspaces (sCSP)" and reports higher classification accuracy, "especially for subjects who are hardly
able to control a BCI".

**Samek, W., Meinecke, F. C., and Müller, K.-R. (2013). Transferring subspaces between subjects in
brain–computer interfacing. *IEEE Transactions on Biomedical Engineering* 60(8), 2289–2298.
doi:10.1109/TBME.2013.2253608; arXiv:1209.4115.** [FULL]: Sections II–III and the results tables, read via ar5iv.

This is the closest precedent for "diversity across environments identifies the nuisance". The authors observe
that session-to-session changes in EEG are similar across subjects. For each *other* subject they eigendecompose
the difference between training-session and test-session covariance matrices and keep the eigenvectors with the
largest absolute eigenvalues. They then pool these across subjects by PCA without mean subtraction to get a
low-rank non-stationary basis $P_\nu$. The target subject's CSP filters are forced into the orthogonal complement
through a penalty $\lambda P_\nu P_\nu^\top$ added to the CSP denominator, with $\lambda = 10^5$ (Section III-A,
Table I). Mean accuracy rose from 76.9% (CSP) to 78.9% (ssCSP) and 80.4% (combined with multi-task CSP), with
permutation-test $p = 0.045$ and $p = 0.022$ respectively (Tables III–IV), on 10 subjects across two datasets. No
identifiability or theoretical guarantee is given, and the Discussion says theoretical limits are left for future
work.

**What topic 2 establishes for the project.** The session-time mode is a nonstationary source in exactly SSA's
sense: its epoch mean drifts. SSA identifies the non-stationary subspace from across-epoch variation in mean and
covariance, without any proxy. The number of epoch contrasts needed grows with the number of non-stationary
dimensions. The project-specific catch is timescale. The block prior also has a mean that changes across epochs if
epochs are comparable to block length, which is tens of trials. SSA's notion of "stationary" is therefore relative
to the epoch partition. With epochs much longer than blocks, the prior looks stationary and the drift does not, so
SSA should separate them. With short epochs, both look non-stationary. Flumian et al.'s Section 3 remark about the
crucial role of $K$ is the general version of this.

### Topic 3. Frequency-domain principal components

**Brillinger, D. R. *Time Series: Data Analysis and Theory*.** Editions verified: first edition, Holt, Rinehart and
Winston, New York (Open Library and Internet Archive records give publication date 1974 and LCCN 74009674; the
book is often cited as 1975). Expanded edition, Holden-Day, San Francisco, 1981 (as cited in Hörmann et al. 2015,
which I read). SIAM Classics in Applied Mathematics vol. 36, Philadelphia, 2001, ISBN 978-0-89871-501-9,
doi:10.1137/1.9780898719246 (Crossref and Open Library). [ABSTRACT]: table of contents only. The SIAM table of
contents on the Schweitzer bookseller page lists **Chapter 9: Principal Components in the Frequency Domain** and
**Chapter 10: The Canonical Analysis of Time Series**. The Internet Archive scan is access-restricted and the SIAM
page refused automated access, so I did **not** read the chapter and cannot give its theorem numbers.

What the chapter is known for, as reported by a source I read in full: Hörmann, Kidziński and Hallin (2015) state
that "dynamic principal components first have been suggested by Brillinger [6] for vector time series". They also
say static principal components are "not the adequate concept of dimension reduction" for dependent data because "a
static FPC with small eigenvalue, hence negligible instantaneous impact on $X_t$, may have a major impact on
$X_{t+1}$, and high predictive value". That sentence is a published statement of the project's point that variance
ranking and predictive relevance differ.

**Hörmann, S., Kidziński, Ł., and Hallin, M. (2015). Dynamic functional principal components. *Journal of the
Royal Statistical Society Series B* 77(2), 319–348. doi:10.1111/rssb.12076; arXiv:1210.7192.** [FULL]: Section 1
and Theorems 1–2 of Section 3.

Theorem 2 ("Optimality of Karhunen–Loève expansions") is the functional analogue of Brillinger's result. Among all
reconstructions of $X_t$ from $p$ filtered scalar series, the dynamic principal components, obtained from the
eigenfunctions of the spectral density operator at each frequency, attain

$$E\Big\|X_t - \sum_{m=1}^p X_{mt}\Big\|^2 = \sum_{m>p} \int_{-\pi}^{\pi} \lambda_m(\theta)\, d\theta,$$

where $\lambda_m(\theta)$ is the $m$-th eigenvalue of the spectral density operator at frequency $\theta$. So
dynamic principal components rank directions **frequency by frequency by spectral power**, and the total retained
is the integrated power. Assumption B.2 (eigenvalue gaps with finitely many zeros) is the identifiability condition
for the eigenfunctions.

For the project, dynamic PCA ranks components by spectral power. A slow, high-variance drift has most of its power
near zero frequency and wins at low frequencies, and the weak prior has small power at every frequency. So dynamic
PCA has the same selection problem as static PCA, and it differs from lagged RRR, which ranks by squared
autocovariance at one lag.

**Ku, W., Storer, R. H., and Georgakis, C. (1995). Disturbance detection and isolation by dynamic principal
component analysis. *Chemometrics and Intelligent Laboratory Systems* 30(1), 179–196.
doi:10.1016/0169-7439(95)00076-3.** [ABSTRACT]: metadata only, with no abstract available through Crossref or
OpenAlex. This is the usual citation for the time-domain "dynamic PCA" of process monitoring. I did not read it and
make no claims about its content beyond its existence and title.

### Topic 4. PCA of random walks, drifting and smooth data

**Antognini, J. M. and Sohl-Dickstein, J. (2018). PCA of high dimensional random walks with comparison to neural
network training. *Advances in Neural Information Processing Systems 31 (NeurIPS 2018)*, 10307–10316.
arXiv:1806.08805.** [FULL]: Sections 2.1–2.3 and the supplementary figures referenced there. Page numbers are from
the NeurIPS proceedings metadata.

Set-up (Section 2.1): $x_t = x_{t-1} + \xi_t$ in $d$ dimensions, with increments of zero mean and covariance
normalised to trace one, and $n$ steps. The analysis takes $d \gg n$, so that $RR^\top \to I$. Using the asymptotic
equivalence of banded Toeplitz and circulant matrices (Gray 2006), Section 2.2 shows that the eigenvectors of the
$n \times n$ Gram matrix are Fourier modes, with eigenvalues $\tfrac12[1-\cos(\pi k/n)]^{-1}$ (eq. 9). The
explained-variance ratio of the $k$-th component as $n \to \infty$ is (eq. 12)

$$\rho_k = \frac{6}{\pi^2 k^2}.$$

So the first component explains about 61%, the first two about 80%, and "∼95% by the first 12 components". Section
2.3, eq. 16, shows that the trajectory projected on the $k$-th component is a cosine,

$$X_{\mathrm{PCA},k}(t) = \sqrt{\tfrac{2\lambda_k}{n}} \cos\!\left(\frac{\pi k t}{n}\right),$$

so projections onto pairs of components are Lissajous curves (Fig. 1). Footnote 2 notes that with a constant drift
term the first component "will simply pick out the direction of the drift", and the rest behave as a driftless
walk. Section 3 generalises to momentum (eq. 21) and to Ornstein–Uhlenbeck processes. The NeurIPS abstract reports
that PCA variance spectra of training trajectories for a linear model, a fully connected MNIST network and ResNet-50
"resemble those of a random walk with drift". The authors credit Moore and Ahmed (2017) with the original approach
and say they correct errors in it.

The assumptions differ from the project's in one important respect. The $6/(\pi^2 k^2)$ law needs a
*high-dimensional* walk with $d \gg n$, meaning many independent drift directions. A single drifting latent with one
fixed loading vector is rank one in neuron space and gives one component, not a cosine cascade. The cascade appears
if drift is spread over many independent directions, as with per-unit electrode drift. In that case the "session-time
nuisance" occupies a sequence of components ordered by $1/k^2$. Their time courses are half-cosines of increasing
frequency, and they are not separate physical processes.

**Shinn, M. (2023). Phantom oscillations in principal component analysis. *Proceedings of the National Academy of
Sciences* 120(48), e2311420120. doi:10.1073/pnas.2311420120; PMC10691246.** [FULL]: main text Results and
Discussion, read via the Europe PMC full-text XML. The SI Appendix proofs were not read.

The paper shows that "two common properties of data cause oscillatory principal components: smoothness and shifts in
time or space" ("phantom oscillations"). Low-pass-filtered white noise and random resting-state fMRI segments give
sinusoid-like loadings that explain far more variance than a white-noise null (Fig. 2). Crucially, "traditional
cross-validation does not detect phantom oscillations": projecting an independent second dataset on the first
dataset's components explains about the same variance, because "both halves of each dataset were similarly
smooth". Shift-driven phantom oscillations resemble derivatives of the mean signal (Fig. 3). The paper proposes
three diagnostics: the power spectrum (phantom oscillations show a 1/f-like spectrum with no peak), the covariance
matrix (one thick diagonal stripe), and a monotone relation between component index and oscillation frequency
(Fig. 5). It cites Novembre and Stephens (2008) and Antognini and Sohl-Dickstein (2018) as precedents.

**Novembre, J. and Stephens, M. (2008). Interpreting principal component analyses of spatial population genetic
variation. *Nature Genetics* 40(5), 646–649. doi:10.1038/ng.139; PMC3989108.** [FULL]: main text, via PMC.

PCA of data with covariance that decays with distance gives "sinusoidal functions of increasing frequency" (gradients,
saddles, mounds in 2D) even under homogeneous migration with no range expansions. The mathematical reason given is
that Toeplitz covariance matrices have eigenvectors close to sinusoids, approximately DCT columns for exponential
decay, and circulant matrices have exact Fourier eigenvectors. Biplots of these components are Lissajous curves (the
"horseshoe effect"). The paper notes that in time-series analysis "it has long been recognized that PCs are closely
approximated by the columns of the discrete Fourier transform matrix". This is the canonical warning that
structured-looking principal components can be artefacts of smooth covariance alone.

**What topic 4 establishes for the project.** PCA (and by extension any variance-ranked decomposition) of slowly
drifting data concentrates variance in a few low-frequency components. When the drift is high-dimensional, the
spectrum follows a universal $6/(\pi^2 k^2)$ law and the components have cosine time courses that look structured
but are not separate processes. Cross-validation does not protect against this, because held-out data share the same
smoothness. For the predictive objectives, an analogous calculation has not been done: what are the RRR or CCA
eigenvalues for a random-walk-like nuisance observed over a finite session? This is listed as an open problem below.

### Topic 5. Nonsense correlations with persistent and nonstationary series

**Yule, G. U. (1926). Why do we sometimes get nonsense-correlations between time-series? — A study in sampling and
the nature of time-series. *Journal of the Royal Statistical Society* 89(1), 1–63. doi:10.2307/2341482.**
[FULL]: Sections I and III, pp. 1–26, read from a scanned JSTOR copy hosted at gwern.net.

Section I gives the example of the proportion of Church of England marriages against standardised mortality,
1866–1911, with correlation $+0.9512$. Section III classifies series as random, conjunct (all serial correlations
positive), disjunct, and oscillatory. It concludes that correlations between samples from "conjunct series the
differences of which are random", which are random walks, give a distribution "more scattered, and possibly bimodal".
Samples from conjunct series whose differences are themselves conjunct, meaning smoother than a random walk, give "an
entirely divergent and probably U-shaped frequency-distribution of the correlations" (p. 26).

**Granger, C. W. J. and Newbold, P. (1974). Spurious regressions in econometrics. *Journal of Econometrics* 2(2),
111–120. doi:10.1016/0304-4076(74)90034-7.** [FULL]: a scanned copy at gwern.net, all of Sections 1, 4 and 5.

Two independent random walks of length 50 were regressed on each other, with 100 simulations (Table 1). The 5% t-test
rejected the true null "on approximately three-quarters of all occasions". The mean |t| was 4.5 rather than about
0.8, implying the coefficient standard error is understated by a factor of 5.6, so a critical value near 11.2 would
be needed. Table 2: with $m$ independent random-walk regressors, "the probability of accepting H₀ … becomes very
small indeed for $m > 3$". The conclusion is that "a high value for R² … combined with a low value of d
[Durbin–Watson], is no indication of a true relationship". The recommended remedy is first differencing, with
caveats.

**Phillips, P. C. B. (1986). Understanding spurious regressions in econometrics. *Journal of Econometrics* 33(3),
311–340. doi:10.1016/0304-4076(86)90001-1.** Cowles Foundation Discussion Paper 757 (1985). [ABSTRACT]: the
Elsevier abstract via OpenAlex, and the Yale EliScholar landing page for CFDP 757. The PDF was blocked by a
Cloudflare check.

The abstract says the usual t- and F-ratio statistics "do not possess limiting distributions … but actually diverge
as the sample size T ↑ ∞". The EliScholar summary adds that the Durbin–Watson statistic converges in probability to
zero. This is the asymptotic explanation of Granger and Newbold's simulations. I did not read the theorem
statements.

**Ernst, P. A., Shepp, L. A., and Wyner, A. J. (2017). Yule's "nonsense correlation" solved! *Annals of Statistics*
45(4), 1789–1809. doi:10.1214/16-AOS1509.** [ABSTRACT]

The abstract says the authors analytically compute the second moment of the empirical correlation between two
*independent* Wiener processes and find a standard deviation of "nearly 0.5". This "volatile" correlation is
"induced because each Wiener process is 'self-correlated' in time".

**Harris, K. D. (2020). Nonsense correlations in neuroscience. bioRxiv 2020.11.29.402719.
doi:10.1101/2020.11.29.402719.** [FULL]: v3, posted 19 June 2021, read via a ResearchHub mirror of the bioRxiv PDF.
**Publication status:** the bioRxiv API lists versions 1 and 2 (30 Nov 2020) and 3 (19 Jun 2021), with "published:
NA" and "no articles found for published version". As far as I can verify, it remains an **unpublished preprint**.

The simulation design is directly on point: $C = 10$ neurons over $T = 200$ trials with slow sigmoidal drifts plus
pink noise, and a binary "block" variable or a continuous behavioural variable generated independently. Naive
linear-regression F-tests reject in all 1000 of 1000 simulations, even with no relationship (Fig. 1). The paper
evaluates ten methods. The **pseudosession method** requires that one series be randomised by the experimenter, such
as block structure "generated randomly without dependence on the subject's choices". It compares a statistic
$V(\mathbf{x}, \mathbf{y})$ against $V(\mathbf{x}, \mathbf{y}'_i)$ for fresh draws $\mathbf{y}'_i$ from the known
generating distribution, and it is "the only method we describe here that can show a causal relationship". **Session
permutation** compares the sum of $V(\mathbf{x}_s, \mathbf{y}_s)$ over sessions to sums over all $S!$ session
permutations, and needs at least 5 sessions. The **linear-shift** method needs one series to be stationary.
Circular shift, phase and wavelet randomisation, cross-validation, detrending and auto-decorrelation all produced
false positives, "up to 100%" in the abstract. The paper also defines partial correlation for autocorrelated series
via a model $\mathbf{Y} = \mathbf{Z}\mathbf{W} + \mathbf{E}$ with $\mathbf{E}$ independent of $\mathbf{X}$. Its
example is population activity, block and choice, which is this project's exact confound structure.

**What topic 5 establishes for the project.** Two slowly varying series correlate spuriously with probability that
does not vanish as data grow (Phillips), and in neuroscience the valid fixes rely on experimental randomisation
(pseudosessions) or replication across sessions (session permutation). For this project, both the block prior and the
session-time mode are slow. Any claim that a predictive subspace "contains" or "lacks" prior information should be
tested against a pseudosession null that regenerates the block sequence from the IBL task's generative process.
Because the prior also depends on the mouse's choices and history, the cleanest null regenerates the *block sequence*
and recomputes the prior from it. Harris's partial-correlation section addresses that dependence.

### Topic 6. Information-limiting correlations and low-variance information

**Moreno-Bote, R., Beck, J., Kanitscheider, I., Pitkow, X., Latham, P., and Pouget, A. (2014). Information-limiting
correlations. *Nature Neuroscience* 17(10), 1410–1417. doi:10.1038/nn.3807; PMC4486057.** [FULL]: Results sections
"Information-limiting correlations in population codes" and "Differential correlations might be small and masked",
read via PMC through WebFetch. The final ~2k characters were not read.

Covariance $\Sigma = \Sigma_0 + \varepsilon f' f'^\top$ (eq. 4) gives Fisher information (eq. 5)

$$I = \frac{I_0}{1 + \varepsilon I_0},$$

which "saturates at $1/\varepsilon$ as N goes to infinity". "If u is not parallel to f′, then information decreases,
but it does not saturate in the large N limit" (Methods eq. 39 gives the angle dependence). The PubMed abstract
says: "differential correlations are likely to be very small and buried under correlations that do not limit
information, making them particularly difficult to detect".

**Kanitscheider, I., Coen-Cagli, R., and Pouget, A. (2015). Origin of information-limiting noise correlations.
*PNAS* 112(50), E6973–E6982. doi:10.1073/pnas.1508738112; PMC4687541.** [FULL]: main sections via PMC through
WebFetch. The last ~22k characters were not read.

Information-limiting correlations come mainly from peripheral sensory noise propagated through feedforward
processing, plus suboptimal computation. Global gain fluctuations "by themselves cannot limit information in large
populations". In the section "Computation-induced noise correlations contain a tiny amount of differential
correlations", the authors estimate that "information-limiting correlations contribute to 1% of the total
correlations". Removing them changes pairwise correlation coefficients by more than 0.05 in only about 5% of pairs.

**Kohn, A., Coen-Cagli, R., Kanitscheider, I., and Pouget, A. (2016). Correlations and neuronal population
information. *Annual Review of Neuroscience* 39, 237–256. doi:10.1146/annurev-neuro-070815-013851; PMC5137197.**
[FULL]: the first ~100k of ~154k characters via PMC through WebFetch, which covers the theory and measurement
sections.

Linear Fisher information is $I = f'^\top Q^{-1} f'$, and "only differential correlations cause information
saturation". The review says that "the differential correlations that limit information may be tiny" and "their
contribution to overall correlations may be negligible". It also says that a large contribution to correlation
magnitude "is not equivalent to having an important role in limiting information". Suboptimal (for example
factorised) decoders "can lead to the erroneous conclusion that a population contains much less information". The
abstract's closing argument is that "descriptions of population responses should be motivated by and linked to
well-specified function". It does not discuss principal components directly.

**Rumyantsev, O. I., Lecoq, J. A., Hernandez, O., Zhang, Y., Savall, J., Chrapkiewicz, R., Li, J., Zeng, H.,
Ganguli, S., and Schnitzer, M. J. (2020). Fundamental bounds on the fidelity of sensory cortical coding. *Nature*
580(7801), 100–105. doi:10.1038/s41586-020-2130-2.** [ABSTRACT]: PubMed abstract via NCBI E-utilities. Not in PMC,
and the Nature page needs authentication.

The abstract reports simultaneous recordings of thousands of mouse V1 neurons with a 16-beam two-photon microscope.
Correlated noise "constrained signalling for ensembles with 800-1,300 neurons". It also says: "visual signals were
perpendicular to the largest noise mode, which therefore did not limit coding fidelity. The information-limiting
noise modes were approximately ten times smaller". The conclusion is that cortex appears to restrict "around 90% of
noise fluctuations to modes that do not limit signalling fidelity".

**What topic 6 establishes for the project.** This literature establishes, theoretically and in large-scale data,
that the population directions relevant to a computation are not the high-variance directions. The dominant shared
fluctuation can be orthogonal to the signal, and the information-limiting structure can be roughly an order of
magnitude smaller in variance (Rumyantsev) or about 1% of total correlation (Kanitscheider). The analogy needs care.
These papers concern *noise* covariance relative to the *signal* derivative $f'$. In the project, the block prior is
itself the signal, and its variance share (about 0.2%) is what is small. The shared point is that a variance-ranked
or predictability-ranked decomposition is guided by the large modes, and those modes need not carry the
decision-relevant direction.

### Topic 7. Misspecified estimation and non-monotone learning curves

**White, H. (1982). Maximum likelihood estimation of misspecified models. *Econometrica* 50(1), 1–25.
doi:10.2307/1912526.** [ABSTRACT]: Econometric Society landing page and Crossref. Page range 1–25 is from
IDEAS/RePEc; the Econometric Society page shows 1–26. A one-page corrigendum appeared in *Econometrica* 51(2), 513
(1983, IDEAS listing seen in search). I did not fetch the corrigendum.

The abstract says the quasi-maximum-likelihood estimator "converges to a well defined limit" that may or may not be
consistent for the parameters of interest. It also says the usual Wald, LM and LR tests fail under misspecification,
and that information-matrix-based misspecification tests are derived. The widely cited characterisation of the limit
as the Kullback–Leibler-minimising "pseudo-true" parameter is in the body, which I did **not** read. I therefore do
not cite a theorem number.

For the project, the population objective of a rank-$k$ predictive estimator defines a pseudo-true target, here the
top-$k$ predictive subspace. More data makes the estimator converge to that target, not to the behaviourally
relevant latent. That is claim 4 in White's language.

**Viering, T. and Loog, M. (2023). The shape of learning curves: a review. *IEEE Transactions on Pattern Analysis
and Machine Intelligence* 45(6), 7799–7819. doi:10.1109/TPAMI.2022.3220744; arXiv:2103.10948.** [FULL]: Sections
6.2–6.4 and the opening of Section 6, arXiv v2 (5 Nov 2022).

Section 6 catalogues "ill-behaved" learning curves. **Dipping** (Section 6.3): "the learning curve may initially
improve with more samples, but the performance eventually deteriorates and never recovers, even in the limit of
infinite data". "What is essential for dipping to occur is that the classification problem at hand is misspecified,
and that the learner optimizes something else than the evaluation metric of the learning curve". Their examples
include surrogate-loss linear classifiers converging to a suboptimal boundary (Fig. 4, from Loog and Duin 2012), and
Ben-David et al. (2012), where convex-surrogate linear classifiers converge to the worst classifier. The section also
notes that negative transfer can be read as dipping. **Peaking/double descent** (Section 6.2) and **risk
non-monotonicity of ERM** (Section 6.4, Loog et al. 2019, with proofs for squared, absolute and hinge loss) give
non-monotonicity even when the learner optimises the evaluation loss.

For the project, the dipping mechanism has the same structure as claim 5. The learner optimises prediction of
$x_{t+h}$, but performance is evaluated on recovery of a behavioural latent. With objective mismatch and
misspecification, the evaluation metric can get *worse* with more data and never recover. Claim 5 is therefore a
special case of an established phenomenon.

### Topic 8. Common principal components and multi-group covariance structure

**Flury, B. N. (1984). Common principal components in $k$ groups. *Journal of the American Statistical Association*
79(388), 892–898. doi:10.1080/01621459.1984.10477108.** [ABSTRACT]: the abstract via OpenAlex. JSTOR and T&F are
closed.

The abstract poses the hypothesis that the covariance matrices of $k$ populations "are simultaneously
diagonalizable", meaning there is an orthogonal $\beta$ with $\beta^\top \Sigma_i \beta$ diagonal for all $i$. It
derives normal-theory maximum-likelihood estimates and likelihood-ratio tests, and says that "the solution has some
favorable properties that do not depend on normality". Applications include data reduction, regression and
discriminant analysis.

For the project, CPC is the static counterpart of SOBI's joint diagonalisation. Treating sessions, animals or
epochs as groups, a shared eigenbasis whose *eigenvalues* differ across groups is exactly what lets
cross-environment variation identify directions that a single covariance cannot. The nuisance direction would be
the eigenvector whose eigenvalue varies most across groups.

**Tyler, D. E., Critchley, F., Dümbgen, L., and Oja, H. (2009). Invariant co-ordinate selection. *Journal of the
Royal Statistical Society Series B* 71(3), 549–592. doi:10.1111/j.1467-9868.2009.00706.x.** [ABSTRACT]

The abstract describes ICS as the eigendecomposition "of one scatter matrix relative to another". It gives
affine-invariant coordinates that, under certain independent components models, "correspond to the independent
components". For mixtures of elliptical distributions, a subset recovers Fisher's discriminant subspace "even though
the class identifications of the data points are unknown". AMUSE is ICS with the covariance and a lagged covariance
as the two scatter matrices. I am adding this equivalence as a remark: it follows from the definitions above but is
not quoted from the abstract.

---

## (c) Bearing on the candidate claims

**Claim 1 (predictive objectives favour predictable structure, not task-relevant structure).** This is
*straightforward* given second-order BSS. AMUSE, Molgedey–Schuster and SOBI are built on the fact that the
lagged-covariance eigenproblem orders sources by their (normalised) autocovariance. Ranking by that eigenvalue is
ranking by predictability, with nothing in the objective about behaviour. Hörmann et al. (2015, Section 1) state
the complementary point in print: a low-variance component "may have a major impact on $X_{t+1}$, and high
predictive value". Brillinger-style dynamic PCA ranks by spectral power (Hörmann et al., Theorem 2). No source here
states claim 1 about task relevance specifically, but each is the same mathematics.

**Claim 2 (strong slow nuisance can dominate weak relevant variables).** For PCA this is *established*, with a
universal quantitative form for high-dimensional drift: $6/(\pi^2 k^2)$, with about 61% in the first component
(Antognini and Sohl-Dickstein, eq. 12). Phantom oscillations appear in smooth data and survive cross-validation
(Shinn), and Novembre and Stephens show the spatial version. For regression and decoding it is established as
nonsense correlation (Yule; Granger and Newbold; Phillips; Harris). For lagged RRR and CCA specifically it is
straightforward from the brief's eigenvalue formulas but not stated in this literature.

**Claim 3 (changing the horizon does not guarantee recovery).** This is *straightforward*. In the AR(1) model the
normalised autocorrelation $\rho_i^h$ preserves the ordering of the $\rho_i$ at every positive $h$, so a slower
nuisance stays ahead of a faster relevant latent at all horizons. The BSS literature makes the related point that a
single lag may fail to separate sources (Miettinen et al. 2016, Section 3.1: "the choice of τ may have a huge
impact"), which motivates multi-lag SOBI.

**Claim 4 (more data cannot fix a population-objective limitation).** This is *established in general form*.
White's (1982) quasi-MLE converges to a well-defined limit that need not be the parameter of interest, and
Viering and Loog's dipping persists "even in the limit of infinite data". The project's version is an instance.

**Claim 5 (better predictive performance can coincide with worse downstream quality).** This is *established as a
phenomenon* under the name dipping or objective mismatch (Viering and Loog, Section 6.3). Rumyantsev et al. and
Kohn et al. give the neuroscience analogue: the modes that dominate variance are perpendicular to, or uninformative
about, the coded variable.

**Claim 6 (multi-horizon prediction can fail to resolve nuisance competition).** This is *open in this literature
but clarified by it*. SOBI and TDSEP use many lags to **identify** sources (joint diagonalisation removes
single-lag ties), not to **select** them. Stacking horizons into one rank-$k$ objective still ranks by an aggregate
of $\sigma_i^4 \rho_i^{2h}$ over horizons, so it does not change which latent wins. The useful distinction for the
framework: multiple lags help identifiability, and they do not help selection.

**Claim 7 (noisy nuisance proxies can improve recovery).** This area does not address it directly. The nearest
analogues use *other data* rather than proxies to estimate the nuisance subspace: cross-subject non-stationary
subspaces (Samek et al. 2013) and session permutation (Harris). Harris's partial-correlation model, which conditions
on a measured confound $\mathbf{Z}$, is the testing-side counterpart. The claim is left open.

**Claim 8 (diversity across environments can improve relevant-latent recovery).** This is *established in
specific forms*. SSA identifies the non-stationary subspace from across-epoch changes in mean and covariance (von
Bünau et al. 2009). The number of epoch contrasts needed scales with the non-stationary dimension (Király et al.
2012, Proposition B.36). Samek et al. (2013) estimate and remove a session-change subspace from other subjects,
with small but significant accuracy gains. Flury's CPC formalises shared eigenvectors with group-varying
eigenvalues. What is not established is the *selection* side, namely that such removal makes a downstream rank-$k$
predictive objective pick the relevant latent. In the project's model, it does so exactly when it removes the
dominating eigenvalues.

**Claim 9 (identifiability and recoverability are distinct).** The BSS literature gives **the identifiability
half explicitly**. Sources are recoverable from second-order statistics iff every pair differs in normalised
autocovariance at some lag used; ties leave only the group subspace (Virta and Nordhausen, Section 2 and Lemma 2).
Variance plays no role in that condition. The rank-$k$ predictive objectives in the brief impose a different,
variance-weighted selection rule. So in the independent-AR(1) model the block prior is identifiable, by AMUSE at lag
one if its $\rho$ differs from every other latent's, but not recovered by rank-$k$ RRR or CCA unless its eigenvalue
is in the top $k$. This makes claim 9 a rigorous statement with a classical citation for the identifiability half.
I did not find the two concepts named and contrasted for predictive subspaces in this literature. Two caveats belong
in the framework: identification is only up to permutation, so labelling needs behaviour; and noise attenuates the
whitened autocorrelations, so the condition becomes distinctness of $\sigma_i^2\rho_i^h/(\sigma_i^2+\sigma_\varepsilon^2)$
unless only lags of at least one are used.

**Claim 10 (weak computational signals can be overlooked by predictive subspace methods).** For variance-ranked
analysis this is *established in neuroscience*. Decision-relevant directions can be roughly an order of magnitude
smaller in variance than the dominant modes and perpendicular to them (Rumyantsev et al. abstract). Information-limiting
correlations may be about 1% of total correlation (Kanitscheider et al.). Their effect is "buried under correlations
that do not limit information" (Moreno-Bote et al.). The extension to *predictive* subspace methods is
straightforward and, as far as this area goes, not stated.

---

## (d) Open problems and gaps

**Open problem 1: separate-then-select versus rank-$k$ prediction.** In the independent-AR(1) model with
isotropic noise, compare two routes. The first is a full-rank second-order BSS (SOBI on lags $1,\dots,H$),
followed by selecting the separated component most correlated with behaviour. The second is rank-$k$ RRR, which
fails whenever the prior's eigenvalue

$$\frac{(\sigma_{\text{prior}}^2\rho_{\text{prior}}^h)^2}{\sigma_{\text{prior}}^2+\sigma_\varepsilon^2+\lambda}$$

is not among the top $k$. The research question is the finite-sample error of the BSS route as a function of the
autocorrelation gap $\min_j |\rho_{\text{prior}} - \rho_j|$, the session length $T$ and the noise level. Miettinen
et al. (2016) give the limiting distribution of symmetric SOBI. Specialised to AR(1) sources, it would give the
sample size at which "identifiable" becomes "practically recoverable". This would separate the recoverability
sub-obstacles cleanly: population selection, which fails for RRR and is absent for BSS, versus estimation, which for
BSS is governed by the autocorrelation gap.

**Open problem 2: a predictive-objective analogue of the random-walk spectrum.** Antognini and Sohl-Dickstein give
$6/(\pi^2k^2)$ for PCA of a high-dimensional random walk. What are the eigenvalues of the lagged RRR and CCA
objectives for a high-dimensional random walk, or a near-unit-root AR(1) observed over a finite window of $n$
samples? The expectation is a cosine-mode cascade with lag-dependent weights. If so, a drift spread over many units
would fill several of the top $k$ predictive components, and a single nuisance regressor could not remove it. This
bears directly on why regressing out one session-time proxy helped but may not have sufficed.

**Open problem 3: timescale-relative stationarity.** SSA's split into stationary and non-stationary parts depends
on the epoch partition. Let $B$ be the block length, $\tau_d \gg B$ the drift timescale, $E$ the epoch length and
$K$ the number of epochs. For which $E$ does SSA keep the prior in the stationary subspace while removing the drift?
Is there an identifiability statement in terms of $(B, \tau_d, E, K)$ that complements Király et al.'s counting
bound?

**Open problem 4: joint diagonalisation across sessions as a nuisance identifier.** Combine Flury's CPC with SOBI:
jointly diagonalise lagged covariances across sessions, and identify the nuisance as the component whose variance
$\sigma_i^2$ varies most across sessions while its autocorrelation stays fixed. When does cross-session eigenvalue
variability identify the nuisance even if within-session autocorrelations tie?

**Open problem 5: nulls for "absent from the subspace" claims.** Harris shows that cross-validation and detrending
do not control nonsense correlation, and Shinn shows that cross-validation does not control phantom components. The
project's negative claim (the prior is decodable from the full population but not from the predictive subspaces),
and any positive decoding claim, should be calibrated against a pseudosession null that regenerates block sequences.
The open methodological question is how to define the null for a quantity that depends on both the randomised block
sequence and the animal's choices. Harris's partial-correlation model is the starting point.

---

## (e) Terminology map

The table maps the project's terms to the names used in these literatures. Details are in the prose above.

| Project term | Name in this literature |
|---|---|
| Latent variables and their loading matrix | sources and mixing matrix (BSS); stationary and non-stationary sources (SSA) |
| Identifiability of a latent | identifiability "up to permutation and sign" (Tong et al.; Miettinen et al.); essential uniqueness of joint diagonalisation |
| Distinct lag-autocorrelations condition | distinct eigenvalues of the lagged autocovariance (AMUSE); pairwise differing autocovariance at some lag (SOBI); "different power spectra" (Kofidis) |
| Tied latents, only their span identified | groups with "matching autocovariance structures", "indistinguishable to SOBI" (Virta and Nordhausen) |
| Lag-one CCA eigenproblem at full rank | AMUSE / Molgedey–Schuster generalised eigenproblem; ICS with covariance and lagged covariance |
| Session-time nuisance, drift | non-stationary source or subspace (SSA); session-to-session change (BCI); trend, integrated or conjunct series (Yule; econometrics); "random walk with drift" (Antognini) |
| Diversity across environments/epochs | epochs and epoch contrasts (SSA); slices (SIR/SAVE analogy, Flumian et al.); groups (CPC); other subjects (Samek et al.) |
| Spurious decoding of a slow variable | nonsense correlation (Yule; Harris); spurious regression (Granger and Newbold; Phillips); volatile correlation (Ernst et al.) |
| Artefactual structured components | phantom oscillations (Shinn); sinusoidal PC-maps and horseshoe effect (Novembre and Stephens); Lissajous curves (Antognini) |
| Behaviourally relevant direction | signal direction (tuning-curve derivative); differential or information-limiting correlations (Moreno-Bote et al.; Kohn et al.) |
| High-variance nuisance modes | largest noise mode, non-limiting noise modes (Rumyantsev et al.); global or gain fluctuations (Kanitscheider et al.) |
| Population objective target | pseudo-true parameter; quasi-MLE limit (White) |
| Predictive gain with representation loss | dipping; objective misspecification or mismatch (Viering and Loog) |
| Frequency-resolved variance ranking | dynamic principal components; principal components in the frequency domain (Brillinger, Ch. 9) |
| Frequency-domain CCA | canonical analysis of time series (Brillinger, Ch. 10, table of contents only) |

---

## Sources not verified or only partially verified

The full text of Tong et al. (1991), Molgedey and Schuster (1994), Belouchrani et al. (1997) and Ziehe and Müller
(1998) was not accessible. Their identifiability content is reported through Miettinen et al. (2016), Virta and
Nordhausen (2021), Kofidis (2016) and Pan et al. (2022), all read in full, and no theorem numbers from the
originals are cited.

The Brillinger chapter contents (Ch. 9 and 10) were not read; only the table of contents was verified.

Phillips (1986), White (1982), Flury (1984), Rumyantsev et al. (2020), Samek et al. (2012), Tyler et al. (2009),
von Bünau et al. (2009) and Ernst et al. (2017) are at abstract level only.

The journal version of Flumian et al. was not verified; the BibTeX entry cites arXiv.

Ku, Storer and Georgakis (1995) is metadata only.
