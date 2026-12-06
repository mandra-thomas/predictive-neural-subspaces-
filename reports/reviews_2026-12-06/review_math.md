# Adversarial review of the mathematical content (snapshot ada6c1b)

Reviewer stance: mathematical machine learning (reduced-rank regression, CCA, linear dynamical systems, random-matrix theory). I reviewed `main.tex`, `sections/*.tex` and `appendices/*.tex` in the frozen snapshot. I checked them against `METHODS_STUDY.md`, the A43 script, the overnight report and the independent review in `research/predictive_relevance/`. Every derivation I could check cheaply I re-derived by hand and confirmed numerically. The scripts are in `/private/tmp/claude-501/s/721220577614/scratchpad/review_math/` (`check1.py` to `check6.py`). I edited nothing in the manuscript or the repository.

Section numbers follow the source order. Section 2 is the framework: 2.1 is the latent model, 2.2 the population ridge RRR, 2.3 orthogonal latents, 2.4 entry and exit, 2.5 variants, 2.6 identifiability and 2.7 related theory. Section 5.1 is capacity, Section 6.3 is A35 and Section 6.4 is A36 to A43. Line numbers refer to the `.tex` files. I had no PDF text-extraction tool, so I give no PDF page numbers.

## What I verified as correct

First, the parts that hold up, so that the problems below are read in proportion.

Proposition 1 (population ridge RRR) is correct. With $M = C_\lambda^{-1/2}C(h)$, the objective is

$$J(B) = \operatorname{tr}C(0) - \lVert M\rVert_F^2 + \lVert C_\lambda^{1/2}B - M\rVert_F^2 .$$

Eckart–Young then gives the stated minimiser, the minimum $\operatorname{tr}C(0)-\sum_{i\le k}\mu_i$ and the readout span $C_\lambda^{-1/2}U_k$. I checked the minimum value to machine precision on a random instance. The sample identity

$$\hat B_R^\top (X^\top X + n\lambda I)\hat B_R = Y^\top X (X^\top X + n\lambda I)^{-1} X^\top Y$$

is also correct, and the attribution to Mukherjee and Zhu (2011) is appropriate.

Proposition 2 (per-latent eigenvalues for RRR, ridge-whitened CCA and PCA under independent orthogonal AR(1) latents with isotropic noise) is correct. The numerical eigenvalues match the closed forms exactly (`check1.py`). The statement that normalised recovery is exactly 1 or 0 in this model is also correct.

Corollary 1 is correct at rank 1 with one nuisance; Section 1 below covers its generalisation. Corollary 2 (the boundary variance from the positive root of the quadratic) is correct. For the A37/A40 base model with $\lambda$ solved self-consistently, I get a boundary ratio of $1.3431$ ($\log_{10} = 0.128$), which matches the text. The A36 reference-slice boundaries also match the closed form: $10^{0.031}$, $10^{0.547}$ and $10^{2.453}$ for RRR at $h = 1, 16, 64$, and $10^{1.218}$ for CCA at $h = 8$ (`check5.py`).

Three smaller claims also check out:
- The single-nuisance multi-horizon bound (the ratio of sums is a weighted mean of the single-horizon ratios) is correct.
- The impossibility argument for equal-variance orthogonal nuisances is correct.
- In the A35 paragraph, the factor by which CCA multiplies RRR's relevant-to-nuisance ratio is correct.

The illustrative calculation in Section 5.1 is arithmetically right. The prior's eigenvalue is about $0.005$, the slow component's about $10$, and $2p/\mu$ is about $2\times10^4$ for $p = 50$.

The citations I spot-checked describe what the text says they describe: Anderson 1951, Izenman 1975, Reinsel and Velu 1998, Velu et al. 1986, Hotelling 1936, Box and Tiao 1977, Akaike 1975, Larimore 1990, Van Overschee and De Moor 1995, Chechik et al. 2005 (critical trade-off values for each canonical dimension), Jolliffe 1982, Lam and Yao 2012, Husic and Noé 2019, Baik et al. 2005, Bao et al. 2019 and Tschannen et al. 2020. The bibliographic details look accurate. Finding 13 notes one misapplied citation.

---

## Part A: clearly established problems (most severe first)

### 1. The horizon corollary is generalised beyond rank 1, and the empirical inference rests on the generalisation

**Severity:** critical.

**Location:** `sections/s2_framework.tex` lines 190–195 (Section 2.4, the paragraph after Corollary 1). The same reasoning appears in `s7_implications.tex` line 12 ("loses at every horizon"), `s4_horizons.tex` line 116, and implicitly in the abstract and conclusion ("too weak and too short-lived … for any tested horizon").

**What is wrong.** The text says that "lengthening the horizon never helps a latent that is less persistent than the strongest competitor, however slow it is in absolute terms". It then concludes that because the session mode is slower than the prior, "no horizon could favour the prior". Corollary 1 is proved for rank 1 with a single nuisance. The empirical objective has rank 5.

At rank $k$, the relevant latent only needs to beat the $k$-th largest competitor. Lengthening the horizon raises its standing against every competitor that is *less* persistent than it. In the limit $h\to\infty$ the encoder keeps the $k$ most persistent latents. So at long horizons the latent is excluded only if at least $k$ competitors are more persistent than it, not just one.

**Evidence.** A counterexample under the paper's own model, with $s = 1$ and rank 2: a fast nuisance (variance 3, time constant 3), a slow nuisance (variance 2, time constant 1000) and a relevant latent (variance 0.5, time constant 20). The rank-2 encoder is {slow, fast} at $h = 1, 2, 4$ and {slow, relevant} at $h = 8, 16, 32$ (`check3.py`). Lengthening the horizon therefore helps a latent that is less persistent than the slow competitor. A38 shows the same effect in the paper's own simulations: with a time-constant-3 nuisance, a single long horizon at $k = 2$ recovers the latent down to a ratio of $10^{-6}$. The independent review (`MATHEMATICAL_FRAMEWORK.md` §3.4) gives the correct rank-$k$ condition, which is a level set of an arrangement of lines.

**Suggested fix.** Restrict the corollary and its prose to rank 1. Add the rank-$k$ statement: the latent is recovered at some horizon if and only if, for some $h$, fewer than $k$ competitors have a larger eigenvalue; as $h\to\infty$ this means fewer than $k$ competitors are more persistent. For the recordings, the claim "no horizon could favour the prior" then needs evidence that at least five components are both more persistent than the prior and larger at every tested horizon. Alternatively, rest that claim on the finite-sample argument in Finding 6 instead.

### 2. The A43 "coherent averaging" expectation is mis-derived, and the simulated pooled objective is not the one analysed

**Severity:** critical, but limited in scope to A43 and its readings.

**Location:** `s6_simulation.tex` lines 343–349; `s2_framework.tex` lines 242–246; `appendices/b_derivations.tex` lines 58–61; the A43 result note in `METHODS_STUDY.md` (around line 1313).

**What is wrong.** There are two problems.

(a) The expected boundary shift of $-0.5\log_{10}E$ assumes the weak-latent limit, where the RRR eigenvalue scales with the square of the latent's variance. At the A43 boundaries the latent is not weak. The within-environment boundary is at a log ratio of about 0.1 to 0.18 with a reference variance of 2.5, so the latent's variance is about 3 to 4 against $s \approx 1$. If the shared eigenvalue grows $E$-fold while the nuisance eigenvalues stay fixed, the boundary moves by

$$\Delta\log_{10}\sigma_r^{2\ast} = -\frac{\log_{10}E}{\varepsilon},\qquad \varepsilon = \frac{d\ln\mu}{d\ln\sigma^2} = 2 - \frac{\sigma_r^2}{\sigma_r^2+s}.$$

At these variances $\varepsilon \approx 1.2$, not 2.

(b) Section 2.5 and Appendix B analyse a sum of per-environment objective matrices, each with its own whitening. The simulated "pooled" methods all whiten with the *average* input covariance (`scripts/71_a43_envs.py` lines 12–16 and 128–131). So none of the simulated methods is the objective that was analysed. The result note itself says the average whitening "under-whitens each environment's own nuisance".

**Evidence.** I solved the boundary exactly in the orthogonal model with an $E$-fold gain in the shared eigenvalue, $h = 4$, time constant 20, for nuisances spanning the A43 draw ranges (`check3.py`). The shifts are about $-0.20$ to $-0.25$ at $E = 2$, $-0.45$ to $-0.56$ at $E = 5$ and $-0.62$ to $-0.76$ at $E = 10$. The text's yardstick is $-0.15$, $-0.35$ and $-0.50$. So "normalised pooling and the common-direction objective came close ($-0.10, -0.25, -0.39$)" is not supported: they reach only about 50 to 60% of the coherent-averaging gain. Likewise, "the shared head beats the expectation ($-0.81$)" is not surprising, because it is near the correct value.

**Suggested fix.** Replace the expectation with the formula above, evaluated at each draw's within-environment boundary. Either implement the analysed objective (each environment whitened by its own covariance) or rewrite Section 2.5 and Appendix B to analyse the objective that was simulated. Then revise the reading "pooling helped roughly as coherent averaging predicts", together with its echoes in the abstract and Section 7.

### 3. The abstract says the rule is exact "whenever loadings were orthogonal"; A39 contradicts this

**Severity:** critical, because it is a false statement in the abstract (easy to fix).

**Location:** `s0_abstract.tex` lines 19–20.

**What is wrong.** Exactness requires orthogonal loadings *and* independent, uncoupled latents.

**Evidence.** A39 cases (b) and (c) use orthogonal loadings with correlated innovations or coupled dynamics. The rule fails there. Recovery is non-monotone in 11 of 14 cells. With a coupling of 0.02, 9 of 14 boundaries are lower by a median 0.18. With couplings of 0.05 and 0.1, the latent is recovered at every ratio (`METHODS_STUDY.md` A39 note, "b (correlated innovations) and c"). The manuscript's own Section 8 (line 18) states the correct condition, "independent orthogonal latents".

**Suggested fix.** Replace the phrase with "whenever the latents were independent and their loadings orthogonal (including nonstationary but independent latents, evaluated at the expected windowed covariance; see Finding 7)".

### 4. "Recovery fell with sample size" is attributed to convergence, but the effect comes from window length

**Severity:** major.

**Location:** `s6_simulation.tex` lines 150–154; `s8_discussion.tex` line 21 ("so recovery could fall with sample size").

**What is wrong.** The text says that in case 4 (ratio 0.67, rank 1) "more data made the representation worse for the relevant latent, because the estimate converged to an objective that ignores it". But in the primary curve ($m = 1$), the total sample size $N$ *is* the window length. The high recovery at small $N$ (0.48 to 0.59) comes from removing the mean of a window shorter than the nuisance's time constant. That changes the estimand, because the windowed covariance of a short window does include the latent. It is not estimation noise around the stationary optimum.

**Evidence.** The A37 note reports that at $N = 1{,}000$, recovery was 0.59 with one trajectory but 0.07, 0.06 and 0.01 with 4, 16 and 64 jointly centred trajectories. With the window effect removed, there is no fall with $N$. With per-trajectory centring, recovery rose as high as 0.99, which also shows that the estimand changes. The next paragraph of the manuscript explains this centring mechanism correctly, but the headline sentence and the Discussion keep the wrong causal reading. (The independent review, §9.1, makes a related point: a fall from chance to zero is a baseline effect, not a phenomenon.)

**Suggested fix.** Say: "With one trajectory, $N$ and window length move together. The apparent fall reflects the estimand changing with window length (mean removal acts as a high-pass filter), not estimation converging away from the latent. At a fixed window length, recovery was at its population value of zero from the smallest $N$." Remove "recovery could fall with sample size" from Section 8, or qualify it in the same way.

### 5. The "post hoc regularity" $N^\ast \approx 2p/\mu_z$ follows from a known spiked-matrix result and is mislabelled as a detection threshold

**Severity:** major. It affects both correctness and novelty.

**Location:** `s6_simulation.tex` lines 170–179; `s8_discussion.tex` line 21; NOTES (g)(ii), which lists it among results "beyond restating the rule".

**What is wrong.** There are three problems.

(a) The constant 2 is not a detection threshold. It is the point at which the squared overlap reaches one half, which is twice the detection threshold.

(b) The regularity follows quantitatively from the rectangular spiked model of Benaych-Georges and Nadakuditi (2012), which is not cited. Write the whitened sample cross-covariance as a rank-one signal of squared singular value $\mu_z$ (the population eigenvalue of $G_h$) plus a $p\times p$ noise matrix. For white noise, each noise entry has variance $\tau^2/N$ with

$$\tau^2 = \frac{\sigma_\varepsilon^4}{\sigma_\varepsilon^2+\lambda}.$$

In the square case the theorem gives a squared overlap of the estimated singular vectors that converges to

$$1-\frac{p\,\tau^2}{N\mu_z}\qquad\text{above the detection point } N = p\tau^2/\mu_z .$$

For a weak latent, normalised recovery is approximately this squared overlap. It equals one half at

$$N^\ast = \frac{2p\,\tau^2}{\mu_z},$$

which is $2p/\mu_z$ when the noise has unit variance and the ridge is small.

(c) The Discussion states "$2p$ divided by its eigenvalue" as a general fact. In fact the constant depends on ridge and noise: A37's own record reports a constant of 0.96 at $\lambda_{\mathrm{frac}} = 1$, which the formula above predicts. It also depends on the noise being white.

**Evidence.** In `check4.py` I simulated sample ridge RRR on an AR(1) latent (time constant 20, $h = 4$) in white noise, with 20 seeds per point:

| Setting | Median recovery at 0.5, 1, 2 and 4 times the predicted $N^\ast$ | Spiked-model prediction |
|---|---|---|
| p = 60, small ridge, no nuisance | 0.15, 0.54, 0.72, 0.87 | 0, 0.50, 0.75, 0.88 |
| p = 60, $\lambda_{\mathrm{frac}} = 1$ | 0.55 at 2,292 samples (half of $2p/\mu$) | 0.50 |
| p = 20, A37 case 3 with nuisance, rank 2 | 0.13, 0.58, 0.80, 0.90 | 0, 0.50, 0.75, 0.88 |
| p = 60, A37 case 3 with nuisance, rank 2 | 0.19, 0.49, 0.75, 0.87 | 0, 0.50, 0.75, 0.88 |

At $\lambda_{\mathrm{frac}} = 1$, the $2p/\mu$ rule is off by a factor of 2, while the spiked-model prediction holds. In A37 case 3 at $p = 60$, the predicted value is 19,700 against the recorded 19,900.

**Suggested fix.** State the result as a consequence of the rectangular spiked model. Cite Benaych-Georges and Nadakuditi (2012); Paul (2007) is the covariance analogue. Give the general $N^\ast$ with $\tau^2$, call $p\tau^2/\mu$ the detection threshold, and note that temporally correlated noise inflates $\tau^2$ by the Bartlett factor. The illustrative $2\times10^4$ bins for the recordings is then a lower bound. Remove it from the list of new results in NOTES (g).

### 6. The capacity-competition reading ignores the finite-sample failure that the paper's own numbers imply for the real prior

**Severity:** major.

**Location:** the abstract (lines 23–25, "that allocation suffices to explain the null"); `s5_interpretation.tex`, the "Variance budget", "Illustrative calculation" and "Reading" paragraphs; `s7_implications.tex` lines 10–14.

**What is wrong.** The thesis attributes the P2 null to failure mode (1), where the objective's population optimum excludes the prior. The manuscript's own numbers show that failure mode (2) would suffice on its own: even if the prior were ranked first, one session could not estimate it. A41's refit-based planting cannot tell the two modes apart, because it refits on finite samples.

**Evidence.** Take $\mu_\pi \approx 0.005$ from Section 5.1, $p \approx 50$ and $N \approx 8{,}000$ bins (A41 part 1: median 7,978). The normalised spike strength is

$$\frac{\mu_\pi N}{p} \approx 0.8 ,$$

which is below the detection point of 1 even with white noise; real residuals are autocorrelated, which makes this worse. At the planted shares, the same calculation gives about 0.9 at 0.2% (at threshold) and about 4.5 at 0.5% (well above). So competition is what binds at 0.5 to 1% planted share, but at the prior's own size both mechanisms bind. The independent review (§4.2) recommends a population-level planting, using each session's own covariances, to separate the two; this has not been done.

**Suggested fix.** State that the null is overdetermined at the prior's size: the prior is near or below the single-session detection threshold and also below the competition boundary. Weaken "that allocation suffices to explain the null" to "allocation and finite-sample detectability each suffice". Report the population-planting curve if possible.

### 7. Nonstationary results are evaluated at an expected windowed covariance that no single recording has

**Severity:** major.

**Location:** `s6_simulation.tex` lines 223–226 (A39: "the rule held exactly … random-walk nuisance once windowed variances … are used") and lines 341–350 (A43: "Random-walk drift changed little"); `s8_discussion.tex` line 18 ("the rule is exact for independent orthogonal latents even when they are nonstationary").

**What is wrong.** For a random walk, the variance within one mean-removed window does not concentrate as the window lengthens. Its coefficient of variation is about 0.89 for every window length. Recovery is a threshold function of the covariance, so recovery at the *expected* windowed covariance can differ sharply from the distribution of per-window recoveries. The exactness for independent nonstationary latents is a property of the averaged matrix, which is block-diagonal by construction. It is not a statement about any recording.

**Evidence.** I simulated 400 windows of 20,000 steps. The window variance divided by $T/6$ had mean 0.978 and coefficient of variation 0.905, against a theoretical 0.894 (`check6.py`). The independent review (§8.1, E3) found per-window recovery in 66% of windows where the expected-covariance recovery was 0.016.

**Suggested fix.** Say explicitly that the estimand is recovery at the expected windowed covariance. Add the per-window distribution (median and share recovered) for A39 case (h) and the A43 drift variant. Rephrase the Discussion as "exact for the expected covariance of independent latents".

### 8. Normalised recovery is ill-conditioned when its ceiling is small, and two headline readings depend on this

**Severity:** major.

**Location:** `s6_simulation.tex` lines 36–40 (definition), lines 108–113 (A36 "overlapping loadings make recovery easier") and lines 227–237 (A39).

**What is wrong.** Normalised recovery is the ratio of two $R^2$ values. When the ceiling, the $R^2$ of $z$ from all of $x$, is small, any direction correlated with $z$ through a nuisance scores highly. A39 counts 2,030 of its 2,071 rule-versus-exact disagreements as cases where the rule says "not recovered" and the metric says "recovered"; in 803 of those the ceiling is below 0.05. A36's result that overlapping loadings make recovery *easier* (88% of non-orthogonal cells) is partly the same effect. The A36 result note says "Normalising by the ceiling contributes too", but the manuscript leaves this out and gives only the eigenvector-mixing mechanism.

**Evidence.** These figures come from the A39 and A36 result notes in `METHODS_STUDY.md`.

**Suggested fix.** Report two quantities next to the normalised metric: the absolute $R^2$, and a "unique recovery", namely the partial $R^2$ of $z$ from $W^\top x$ given the best linear estimate of the nuisances. Re-state the A36 sign result and the A39 failure counts using a metric that is not inflated by proxy correlation, or state the share of the effect that is due to the ceiling.

### 9. The A36 "floor" of about 0.14 (a seventh) is a property of the grid, yet it is placed next to the prior's ratio

**Severity:** major.

**Location:** `s6_simulation.tex` lines 120–123; `s8_discussion.tex` line 21.

**What is wrong.** The statement "no method recovered the relevant latent in the population below a variance ratio of about 0.14, for any rank that did not already include every latent" holds only because the A36 grid never pairs a relevant latent with fewer than $k$ more persistent competitors. Finding 1 shows that a more persistent latent is recovered at arbitrarily small variance once the horizon is long enough. A38, reported a paragraph later, recovers at a ratio of $10^{-6}$. Placing the floor next to the prior's ratio of about 0.01 invites an inference that the theory does not support.

**Evidence.** A36 design (relevant time constants up to 320; nuisances of 500, or of 50, 300 and 2000; $k \in \{1, 2, 4\}$). A38 note ($h = 64$, $k = 2$, recovered down to $10^{-6}$).

**Suggested fix.** Say what produces the floor: in the grid, at least $k$ competitors are as persistent as the relevant latent or more. Drop the comparison with the prior or qualify it in the same terms. Reconcile the statement with A38 in Section 8.

### 10. The planting result is overstated as "only at 5 to 8 times the prior's share"

**Severity:** major.

**Location:** abstract line 11; `s8_discussion.tex` line 13; `s5_interpretation.tex` lines 101–105; `s1_intro.tex` lines 68–70.

**What is wrong.** "Recovery strength" is a point on the planting grid. At 0.5%, about 2.4 to 2.6 times the prior's share, the 30 s subspace detected the planted latent in 6 of 16 sessions. For comparison, the per-session criterion (at least 2 of 3 plants above the null's 95th percentile) has a null rate of about 0.7% for independent plants. The 50% crossing lies between 0.5% and 1%. Interpolating log-linearly between 6/16 at 0.5% and 11/16 at 1% puts it at about 0.66%, which is roughly 3.5 times the prior's 0.19%. The phrase "found … only at 5 to 8 times" is therefore inaccurate.

**Evidence.** The A41 result note table.

**Suggested fix.** Say "detected in at least half the sessions from the 1% grid point (6 of 16 sessions at 0.5%, about 2.5 times the prior's share; 1 of 16 at the prior's size)". The pre-specified verdict ("consistent") is unaffected.

### 11. The multi-horizon example in Appendix B fails as printed and is knife-edge

**Severity:** minor.

**Location:** `appendices/b_derivations.tex` lines 53–56; `s2_framework.tex` lines 235–237.

**What is wrong.** With the rounded values given (fast nuisance 0.28 with time constant 3, slow nuisance 0.12 with time constant 1000, relevant latent 0.15 with time constant 20, noise 1), the relevant latent is *first* at $h = 4$. Its eigenvalue is 0.01311 against 0.01275 for the slow nuisance. That contradicts "second at each horizon". With the unrounded values from the verification script's grid, it is second at $h = 4$ by only 0.3%, and it leads the sum by 1.8% (`check2.py`).

**Suggested fix.** Print enough digits, or choose an example with a margin. State that the phenomenon is knife-edge, as A38 found (median margin 4%).

### 12. Remark 1 states its conditions too loosely, and one number disagrees with the record

**Severity:** minor.

**Location:** `s2_framework.tex` lines 148–163.

**What is wrong.** There are three problems.

(a) The isolated-signal quantity $\rho^2\lVert a\rVert^2\,(a^\top C_\lambda^{-1}a)$ is the eigenvalue of the signal's *own* term in $G_h$. It is an eigenvalue of the full $G_h$ only when the cross terms with the background vanish. "Contributes … to the spectrum" should be "is the eigenvalue of its own term; an eigenvalue of $G_h$ only if cross terms vanish".

(b) The text describes the factor using $\sigma_\perp^2$, "the non-prior variance along the prior's direction". In general the correct factor uses the inverse quadratic form. For non-prior covariance $D$ and a unit loading $\ell$, Cauchy–Schwarz gives

$$\ell^\top D^{-1}\ell \ge \frac{1}{\ell^\top D\ell},$$

so the "variance along the direction" version overstates the penalty whenever $D$ is not isotropic.

(c) The remark says "about 2.5 nats for the prior", but the record and Section 5.1 give 2.7 nats for the prior and 2.5 for the stimulus memory.

**Suggested fix.** Add the condition and the inequality, and correct the number.

### 13. Several statements are out of date or inconsistent with the records

**Severity:** minor.

**Location and evidence.** Six statements are out of date or do not match the records:
- `s1_intro.tex` lines 75–76 says the simulation study is "of which only a pilot has results". It is complete.
- `s8_discussion.tex` lines 55–57 describes the simulation study's "pending parts" and lists A41 as future work. Both are done.
- `s9_conclusion.tex` line 13–15 refers to "a two-latent simulation pilot" and "work in progress".
- The header of `s7` (lines 5–6) says the section will be revised "once the simulation study is complete".
- `s6` lines 53–55 says A35 was "fitted on the first half and evaluated on the second; recovery was … population $R^2$". These contradict each other; the appendix says the population metric replaced the held-out one.
- `s6` lines 365–367 says the A42 network "contained the relevant latent's direction in at most 1 of 3 seeds". The per-seed values are 0.25, 0.08 and 0.00, which is 0 of 3 by the paper's criterion.

**Suggested fix.** Update each statement to match the records.

### 14. Smaller statements that are inaccurate

**Severity:** minor.

There are five, each with the fix it needs.

(a) In the A36 caption and line 119, RRR "never recovered at $h = 128$" reflects the search stopping at a ratio of $10^4$. The RRR boundary exists near $10^{5.2}$, whereas for CCA "never" is genuine. Say "not recovered at ratios up to $10^4$".

(b) The abstract says pooling "helped only when observation coordinates were aligned". At 30 degrees of misalignment most of the gain survived. Say "aligned or modestly rotated".

(c) The abstract says whitening "gave no gain that survived finite samples". In the population, whitening (CCA) was *worse* than RRR, so it had no gain to lose. Separate the two statements.

(d) Section 2.6 says that "a fixed memory whose time constant happens to match the task" makes predictions *identical* to an adaptive belief. A linear exponential memory leaves about 10% residual variance, which is exactly the weak-identifiability case. The structural claim needs "a fixed filter equal to the Bayes filter for this block structure".

(e) The pre-specified effective-sample-size test in A37 used the latent's own effective sample size. In the spiked-model account, what matters is the effective sample size of the *noise*, which is $N$ for white noise; for the cross terms it depends on the product of the autocorrelations (independent review §9.3). So the test was ill-posed, not merely unsupported. Say so.

---

## Part B: matters of judgement or framing

### 15. Novelty positioning in Section 2.7 and NOTES

**Severity:** major (framing).

Leaving open whether the reliability-weighted RRR eigenvalue "has been stated before" gives an elementary computation more weight than it deserves. In the orthogonal model it is one line: the eigenvalue factors as variance × decodability ($R^2$ from $x$) × persistence. The same per-spike algebra appears throughout the spiked and factor-model literature. I recommend stating plainly that it is "an elementary computation; no novelty claimed".

Three positioning points also need attention:
- The Lam and Yao (2012) matrix is not a "close relative" of the unwhitened multi-horizon objective; it is that objective, as the limit of large $\lambda$.
- The A37 threshold (Finding 5) should leave the list of results that go "beyond restating the rule".
- NOTES (f) lists the reinforcement-learning and contrastive-learning precedents (Misra et al. 2024; Efroni et al. 2022; Xue et al. 2023; Robinson et al. 2021) as unread. Until they are read, Section 7's claims about predictive learning in general should not grow.

### 16. Terminology: "phase diagrams" and "boundaries"

**Severity:** minor (framing).

In the population, the A36 "boundaries" are crossings of eigenvalues (with orthogonal loadings) or a 0.5 convention on a smooth curve (with overlapping loadings, a transition 1 to 2 $\log_{10}$ units wide). The search ranges over $[10^{-6}, 10^{4}]$. These are not phase transitions in the statistical-physics sense. The genuine phase transition in this problem is the finite-sample spiked-model threshold of Finding 5, which the "phase diagrams" do not map.

**Suggested fix.** Call them "population recovery-boundary maps". Define the boundary in the main text, not only in a caption, including the 0.5 convention and the search range. Reserve "phase transition" for the finite-sample threshold.

### 17. The phrase "recovery without identifiability"

**Severity:** minor-to-major (framing).

Section 2.6 defines identifiability as whether the data can distinguish hypotheses. The A39 phenomenon is a low decodability ceiling combined with a ratio metric. In the cosine-0.9 or correlated-innovation models, $z$ remains identifiable as a latent of the generative model. It is simply poorly decodable from $x_t$.

**Suggested fix.** Rename it "recovery by proxy" or "low-ceiling recovery", and keep "identifiability" for the sense defined in Section 2.6. Section 6.4 also says five phenomena "were found". Several of them (inherited predictability, recovery through a downstream observable) are immediate consequences of the covariance structure, as the A39 note itself says. Present them as illustrations, not findings.

### 18. Pooling is presented as the linear analogue of invariance-seeking objectives

**Severity:** minor (citation).

**Location:** `s2_framework.tex` lines 245–246.

Summing covariance or objective matrices over environments is pooled empirical risk minimisation. That is the baseline that invariant prediction (Peters et al. 2016) and invariant risk minimisation (Arjovsky et al. 2019) are designed to depart from, so it is not their linear analogue. The A43 common-direction objective, which maximises the sum of log eigen-contributions and so penalises directions that are weak in any one environment, is closer to their intuition.

**Suggested fix.** Reword, or tie the citation to the common-direction objective.

### 19. "Established" in the contributions list

**Severity:** minor-to-major (overclaiming).

**Location:** `s1_intro.tex` lines 68–70.

"Established by post hoc analyses … a planted prior-like latent shows that the registered subspace would have missed a represented prior of the recorded size" drops two qualifiers that the body keeps: the plants used random loadings, and the analysis is exploratory. Taken together with Finding 6, the cause is also not uniquely competition.

**Suggested fix.** Use "indicate" rather than "established", and add "along a random loading".

### 20. The budget compares a population quantity with a sample eigenvalue

**Severity:** minor.

The variance budget and the A29 margin compare a population quantity ($\rho^2 V$, with or without the decodability factor) with an empirical eigenvalue $\lambda_d$ from one session. In the recordings $\lambda_5$ appears to sit well above the noise edge (roughly 0.23 against about $4p/N \approx 0.025$), so the bias is probably small. Even so, the text should say that the comparison is between a population term and a sample eigenvalue, as part of keeping population, finite-sample and held-out quantities apart.

---

## Overall assessment

The core linear algebra is sound and correctly attributed. Proposition 1, Proposition 2, the rank-1 corollaries and the boundary formula are right. The paper is generally careful to call them classical or elementary, and the recorded A36 and A40 numbers match the closed forms exactly.

The problems lie where the analysis is extended or interpreted:
- The horizon argument is applied to a rank-5 estimator using rank-1 logic (Finding 1).
- One analytic expectation (A43) is mis-derived and was tested against an objective that was not simulated (Finding 2).
- The abstract overstates where the rule is exact (Finding 3).
- A window-length effect is described as a sample-size effect (Finding 4).
- The "post hoc regularity" is a quantitative consequence of a known spiked-matrix theorem, and it is mislabelled (Finding 5).
- Applied to the paper's own numbers, that theorem shows the null at the prior's size is overdetermined by finite-sample detectability as well as competition, which weakens the claim that capacity allocation "suffices to explain" it (Finding 6).

The recovery metric and the nonstationary estimand also need qualifying before the simulation readings can be summarised as they now are (Findings 7 and 8).

None of this reverses the paper's broad conclusion, that a variance-ranked predictive objective was poorly suited to finding the prior. But several sentences in the abstract, Section 6 and the Discussion are stronger or more general than the mathematics and the records support. On modesty, the framework section is already appropriately modest. The simulation summaries, the NOTES' list of "results beyond the rule", and the abstract's causal sentence are where the main overreach remains.
