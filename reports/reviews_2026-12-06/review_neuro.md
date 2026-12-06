# Adversarial review from a systems-neuroscience perspective

**Manuscript:** "What does a temporal prediction objective recover? Prediction horizon, a weak task variable and a session-scale mode in mouse cortical population activity" (provisional draft, frozen snapshot at commit ada6c1b).

**Reviewer stance:** a computational and systems neuroscientist who knows the IBL task and Brain-Wide Map, block priors and choice history, pseudo-session nulls, latent-variable methods (PSID, DPAD, LFADS, CEBRA), electrode drift and spike sorting, and movement confounds.

**Date:** 6 December 2026.

## What I read and how I checked it

I read the full LaTeX source (main.tex, sections s0 to s9, appendices A to G, including the `_extracted` files that the appendices include) and NOTES.md. I compared the manuscript against the underlying records:

- AMENDMENTS.md: A12 to A17, the A18 notes, the A21 result note and notes 13 to 15, the A22 and A23 gate and result notes, A24 to A29, A31, A32, A34, and A29 stage 2.
- METHODS_STUDY.md: the A41 specification, implementation decisions and result note, the A44 specification and result note, and the A36 and A38 grids.
- CLAIMS.md and the relevant parts of RESULTS.md: the registered study, A15, A16, A17, A18, A20 and A21.
- The A41 result files: `results_sim/a41/plant_summary.csv` and `summary.json`.

I checked 34 quantitative statements against the records (Part C). I verified two citations against the published papers (Findling et al. 2025; Boucher et al. 2023). The PDF could not be text-searched in this environment, so locations are given as file and line, plus the section number. The section numbers are: 1 Introduction, 2 Framework, 3 Methods, 4 Horizons (4.3 is A21), 5 Interpretation (5.1 capacity, 5.2 identifiability, 5.3 movement, 5.4 session mode), 6 Simulation, 7 Implications, 8 Discussion, 9 Conclusion.

## Overall assessment

The draft is unusually honest about status and keeps its records well. Most numbers I checked match the records exactly. The problems are mostly of three kinds:

1. **The headline inference outruns the real-data evidence.** The abstract and conclusion say the temporal-prediction objective's allocation of capacity "suffices to explain the null". The records support a weaker claim. Any low-rank, unsupervised summary of these sessions (PCA as much as 30 s RRR) misses a prior-sized latent along a random loading. And no simulation reproduced the specific signature of the recorded P2 failure.
2. **Some evidence on the neuroscience questions is presented selectively.** Examples are the session-time mode (the A14 results are omitted) and the slow-state gates (A27 is described as having tested plausible states when it tested none).
3. **The status text is stale.** The introduction, discussion and conclusion still describe the simulation study and A41 as pending or pilot-only.

From a neuroscience point of view, the empirical contribution is mostly cautionary:

- a registered null;
- a small, brain-wide current-stimulus effect;
- a history association that is shared across mice and halved by movement;
- a slow mode whose origin is unresolved.

Several of the history and identifiability points are already present, at least partly, in Findling et al. (2025), and the draft under-credits that paper.

---

# Part A. Clearly established problems (factual, internal-consistency or record-consistency errors)

Ranked from most to least severe.

### A1. The central conclusion is stated more strongly than the records allow, and records that cut against it are left out. CRITICAL

**Location:** abstract (s0_abstract.tex, lines 10 to 11 and 23 to 25); introduction "Contributions" (s1_intro.tex, lines 68 to 70); Section 5.1 "Simulation" (s5, lines 47 to 57) and "Reading" (lines 133 to 138); Section 8, item (2) (s8, lines 11 to 13); conclusion (s9, lines 9 to 12).

**Problem.** The abstract concludes that "a temporal prediction objective allocates capacity by predictable variance, not by relevance ... and here that allocation suffices to explain the null". The real-data evidence does not isolate the *predictive* objective as the bottleneck. Nor does it show that the account reproduces the null that was actually observed. Three records cut against the wording.

1. **A41 (planting a prior-like latent into the real sessions) does not separate prediction from plain variance ranking.** A planted latent was detected (at least 2 of 3 plants above the null in a session) at about the same rate in all three low-rank summaries. At a 0.5% share the counts were 6 of 16 sessions for the 30 s subspace, 3 for the 0.5 s subspace and 1 for PCA. At a 1% share they were 11, 12 and 10 (`plant_summary.csv`). PCA ranks directions by variance and uses no temporal prediction at all. So the real-data bottleneck is "any five-dimensional unsupervised summary of drift-dominated activity", not "the temporal-prediction objective".
2. **A41 also shows the registered P2 contrast would have been null at any planted share.** P2 tested whether the 30 s subspace carries more of the prior than the 0.5 s subspace. At 2% to 10% shares both subspaces detect the planted latent in 13 to 16 of 16 sessions, with median corrected scores of 0.99 against 0.94 at 5% and 1.08 against 1.02 at 10%. The manuscript notes this as an "unanticipated" observation (s5, lines 114 to 118) but never draws the implication. A weak prior is not needed to explain the P2 null: a strong prior along a random loading would also have given a null contrast. The prior's weakness therefore cannot be singled out as the explanation of that null.
3. **The A18 calibrated simulation did not reproduce the recorded failure.** RESULTS.md (A18, point 3) records that at recorded drift the simulated 30 s subspace still beat the 0.5 s subspace in 21 of 32 seeds (mean +0.027), whereas the recordings gave −0.099. Point 5 records that "every condition misses the two features that discriminate: the recordings' positive 0.5 s prior score (0.054) and their negative P2 change". The record states explicitly that "drift is not established as the cause of the recorded result" and that "any framing of the report around drift is a post hoc choice". The manuscript gives the pre-set reading "intermediate" (s5, line 55). But it headlines the paragraph "a prior of the recorded size is lost to drift of the recorded size", and Section 8, item (2) repeats it as evidence, without stating that no simulated condition matched the recorded sign pattern.

**Suggested fix.** Replace "suffices to explain the null" with wording such as: "is sufficient to make a prior-sized latent undetectable in any low-rank unsupervised summary of these recordings, for random loadings; the specific sign pattern of the recorded P2 contrast is not reproduced by any simulated condition." State in Section 5.1 that PCA fails equally in A41, so the real data do not discriminate prediction-based from variance-based ranking. State also that the P2 contrast is uninformative even for strong planted latents. Add the A18 "every condition misses the two discriminating features" result to the main text.

### A2. "The predictive subspace is the bottleneck" rests on an oracle reference that was added post hoc, has an inflated null rate, and uses random loadings; the introduction calls this "established". MAJOR

**Location:** s5, lines 112 to 114 ("the decoder, window and null are adequate ... and the predictive subspace is the bottleneck"); s1, lines 68 to 70 ("Established by post hoc analyses ... a planted prior-like latent shows that the registered subspace would have missed a represented prior of the recorded size"); s0, line 11; s8, line 13.

**Problems.**

- **The adequacy check uses a privileged one-dimensional projection, not a realistic decoder.** The "own direction" reference is decoding from the exact planted loading. A real analysis never has that. No full-population decoding of the plant was run (`plant_summary.csv` has columns for the 30 s subspace, the 0.5 s subspace, PCA and `oracle_dir` only). So A41 does not show that the registered full-population decoder would detect a prior-sized latent. It shows that a perfect projection would.
- **The oracle was added after interim data had been seen.** METHODS_STUDY.md, the A41 implementation decisions, records it as added "after the pilot (seen: 2 sessions at share 0 and one session-plant at share 1%)". The manuscript does not say this. The fit was also switched to a faster code path after interim results up to 1% had been seen. That switch is disclosed, and it was verified bitwise identical.
- **The oracle's null calibration is worse than the one reported.** At share 0 the oracle direction exceeds the null 95th percentile in 10.4% of plants (5 of 48; `oracle_dir_share_all` = 0.104). Only the 30 s subspace's 6% is reported.
- **The loadings are random.** The planted latent is a pseudo-session prior: it is independent of the real stimuli, choices and movements, and it is added continuously along a dense random loading. The real prior correlates 0.64 with the previous side, so any real prior coding is entangled with the previous trial's evoked, motor and reward responses. Those responses load on trial-locked directions that short-horizon RRR and PCA favour. The simulations in the same paper show that loading geometry can move recovery either way. Overlap with the nuisance makes recovery easier than the rule predicts (A36) and can create "recovery without identifiability" (A39). A rotating nuisance makes recovery harder (A39). So the sign of the random-loading bias is unknown.

**Suggested fix.**

- Report the oracle as a post hoc diagnostic, together with its 10% null exceedance.
- Add a full-population decode of the plant as the realistic reference.
- Replace "the predictive subspace is the bottleneck" with "the low-rank summaries (30 s RRR, 0.5 s RRR and PCA alike) are the bottleneck for random loadings".
- In the introduction, move A41 from "Established" to "Exploratory, for random loadings".
- If more work is possible, repeat the planting along (a) cross-fitted empirical prior-decoder weights, (b) drift-aligned and drift-orthogonal loadings, and (c) sparse loadings, and plant a stimulus-memory latent locked to the real stimuli.

### A3. The status statements contradict Section 6 and NOTES.md: the simulation study and A41 are described as pending or pilot-only. MAJOR

**Locations and evidence.**

- s1, lines 75 to 76: "Ongoing: a controlled simulation study ..., of which only a pilot has results at the time of writing." Section 6 (s6, lines 5 to 6) says all parts had result notes by 07:45, and NOTES.md (e) says "methods study complete".
- s7, lines 5 to 6: the header says the section "will be revised once the simulation study is complete".
- s8, lines 55 to 58 (Future work): "the simulation study's pending parts decide ..." and "Second, the planting analysis on real sessions (A41) is the most direct test ..." both describe done work as future work. A41 is reported as completed in Section 5.1.
- s9, lines 13 to 15: "with a two-latent simulation pilot. Whether they hold for richer objectives, nonstationary nuisance and other designs is the subject of work in progress." A39 tested nonstationary nuisance, A42 nonlinear objectives and A43 multiple environments.
- s8, line 32: "the swap null was biased as specified". This is true of A24, but A31 re-ran the test with the unbiased centred score, and the sentence does not say so.

**Suggested fix.** Update all five places, and state the open items correctly (A30, A33, and generality across configurations).

### A4. Section 5.4 leaves out the A14 evidence against detection loss and against early settling, while offering "settling after insertion, fastest early" as fitting A44. MAJOR

**Location:** s5, lines 359 to 373 and 416 to 424; s8, lines 35 to 37. A14 appears only in the ID map (a_idmap.tex, line 32) and in the appendix pilots table.

**Problem.** The main text says the session-time mode "lives disproportionately in amplitude-unstable units" and "A25 still leans towards a recording contribution". After A44 it says that "recording settling after probe insertion, which is typically fastest early and slows, fits it". The records contain three directly relevant A14 results that the main text does not mention:

- **The coupling has the wrong sign for detection loss.** The fluctuation coupling between amplitude and rate beyond the trend is negative (mean −1.54, p = 0.99; the isolated-spike version is −1.32). Higher rates go with smaller amplitudes, which is the adaptation or burst signature, not the signature of spikes being lost at the detection threshold.
- **Removing amplitude-linked rate changes leaves the mode in place.** The maximal and slow-maximal corrections leave the mode at R² 0.80 and 0.78 ("survives"), and the maximal correction removes only about 15% of the ramp.
- **Amplitude change is not concentrated early.** The early-concentration index is −0.12 (p = 0.75; "if anything, later"), which is the opposite of what settling predicts. RESULTS.md also states "the timing does not match settling".

A14's negative coupling also supplies a concrete physiological route by which amplitude-unstable units could carry a *neural* rate ramp. That undercuts the reading of A13 and A25 as leaning towards a recording cause.

**Suggested fix.** Add one paragraph to Section 5.4 that reports A14:

- the coupling sign;
- that the maximal corrections survive;
- that amplitude change is not concentrated early.

Then revise the post-A44 paragraph. Early settling is not supported by the amplitude timing. A14's negative coupling gives a physiological reading of A13 and A25. The overall lean towards a recording cause should be weakened accordingly.

### A5. The A27 summary implies that plausible slow states were tested; none was, and the "at most 0.6%" figure holds only for small activity effects. MAJOR

**Location:** s5, lines 296 to 301; s5, lines 340 to 342 ("is not produced by the stationary, trending or lapse-acting slow states that were simulated").

**Problems.**

- **No tested state was plausible.** The text says "So a stationary slow state of this kind, at strengths consistent with the choices, does not produce J0". But no A27 condition fell inside the pre-specified plausibility window (the ratio of slow signed-error variance in the choices to that of the behaviour model, 1.0 to 1.5). The nearest had a ratio of 1.54. The manuscript correctly calls A34's verdict "empty" for the same reason, but presents A27 as if it were not.
- **The 0.6% applies only to small activity effects.** "At most 0.6% of resamples" holds only for activity amplitudes of 0.1 or less. At amplitude 0.2, the nearest state (time constant 30 trials, choice weight 0.5) rejects in 0.108 of resamples (A27 result note).
- **The plausibility metric favours the conclusion.** Real choices are compared with simulations from a behaviour model *fitted to those same choices*, and that model includes choice memories up to 64 trials that "can absorb some slow drift" (A27 result note). Simulated slow states are added on top of that model and are not absorbed. A real slow bias state would therefore look less extreme than a simulated one of the same size.
- **The grid misses the likely case.** It never crossed a small choice weight (b below 0.5, which would fall inside the plausibility window) with a large activity effect. A state that moves activity a lot and choices a little is exactly what arousal does.

**Suggested fix.**

- Rewrite as: "No simulated state was within the plausible range of the real choices. At activity amplitudes of 0.1 or less, the nearest states rarely produced J0. At 0.2 they rejected in about 11% of resamples."
- State the asymmetry of the plausibility metric.
- Recommend a grid with small choice weights and large activity effects.
- Remove "is not produced by ..." from the Reading paragraph, or qualify it as "was not produced by the implausibly strong states simulated, at the 20 min detrend".

### A6. The "two orders of magnitude" variance comparison omits the caveat that the record itself requires. MAJOR (it feeds the abstract and NOTES.md)

**Location:** s5, lines 21 to 24, and lines 37 to 45 (the illustrative calculation).

**Problems.**

- **The two shares are different kinds of quantity.** The A17 review note (AMENDMENTS.md) states: "The variance shares are measured differently and are not one budget ... The report says 'about two orders of magnitude larger, under the respective measurements'." The 22.6% is an in-sample fit on all bins and is not null-corrected. The 0.20% is pseudo-corrected, on pre-stimulus windows, after the cosine span has been projected off both activity and prior. The manuscript drops the "under the respective measurements" qualifier.
- **The real prior's share is barely above zero in many sessions.** With the A41 budget function, the real prior's share is positive in only 9 of 16 sessions (range −1.07% to 3.19%). The manuscript uses the A17 and A41 "0.2%" figures interchangeably ("0.19% (recomputed; 0.21% in the earlier budget)", next to "0.20%"), but they come from different estimators.
- **The illustrative calculation exaggerates the gap.** It compares the prior with the *leading* slow eigenvalue, giving a gap of "three to four orders of magnitude". Eligibility for a rank-5 subspace depends on the *fifth* eigenvalue, and the heuristic budget against that put the prior at 0.26 of the threshold in the median session. The leading slow mode itself carries only 4% to 23% of the variance (median 12%; A41 part 1).
- **The "upper bound" claim was withdrawn.** The A17 review note withdrew the claim that the prior "could not have entered" a rank-5 subspace. It also recorded that the pseudo-corrected Rayleigh quotient along the prior-loading direction exceeds the fifth eigenvalue in 2 to 7 sessions. The manuscript's sentence "the P2 null was close to predictable before any subspace was fitted" (s5, line 31) should carry that caveat.

**Suggested fix.**

- Restore "under the respective measurements".
- Report that the prior's variance share is positive in only 9 of 16 sessions.
- Recompute the illustrative calculation against the fifth eigenvalue, or state that comparing with the leading eigenvalue overstates the gap.
- Cite the A17 withdrawal of the "could not have entered" bound.

### A7. A21 is described as "confirmed on 74 further mice" without saying that the pool is brain-wide, how small the effect is, or which run the numbers come from; and a post hoc sign is read as theory-consistent. MAJOR

**Location:** s0, line 7 ("a result confirmed on 74 further mice"); s4, lines 113 to 116; s4, line 126 ("a confirmatory sample six times larger").

**Problems.**

- **It is a conceptual replication across regions, not an MOs replication.** The pool spans 119 regions, and the strongest prior regions in it are subcortical (MRN, SCm and GRN; A22 note, S5). The registered study was MOs only. The metric also differs: the AUC gain over a choice-only model, as a slope on log horizon.
- **The effect is very small.** The H2 slope is −0.0006 AUC per doubling, so about −0.004 AUC from 0.5 to 60 s. The registered P3 drop was 0.061 AUC. "Confirmed" is right about the sign only.
- **The main text quotes the rerun, not the confirmatory run.** It gives the post-bug-fix rerun (55 of 74 mice, Holm 0.0008). The run that was actually confirmatory gave 52 of 74, Holm 0.002. That appears only in Appendix D.
- **A decoder-dependent sign is read as support for the theory.** The main text reads the negative H1 slope under the CAP decoder (−0.0037, with a mouse-level interval below zero) as "as Section 2.4 would lead one to expect". But CAP was selected only after the bug fix changed the gate outcome. With the fixed D1 the slope is −0.0004 (34 of 74). In the first run it was +0.0002 (38 of 74). Under D0 it was +0.0009 (46 of 74, uncorrected p = 0.036; Note 14 outcome). Reading theory-consistency into a sign that depends on the decoder is post hoc.

**Suggested fix.**

- In the abstract: "a small decrease confirmed in 74 further mice across 119 brain regions".
- In Section 4.3: report the confirmatory-run numbers first and the rerun second.
- Delete or strongly hedge the clause that interprets the H1 sign.

### A8. A29 stage 2's "prior enters in at most 2 of 16 sessions" is presented as support for A41, with no full-population reference and no null rate. MAJOR

**Location:** s5, lines 73 to 75 and 84 to 86.

**Problem.** Non-entry at rank 20 can be attributed to the subspace only if the same criterion, applied to the full population, detects the prior in most sessions. Neither of the checks needed for that was done.

- **No full-population reference.** The registered gate found the prior individually significant in only 5 of 16 sessions, and that was with a different decoder. Entry in 2 of 16 at rank 20 is not far from what the full population achieves. In sessions with 22 units, rank 20 is almost the whole space.
- **No null rate for the entry criterion.** The A29 stage 2 note says the criterion's false-positive rate "was not computed, so 2 of 16 may be near chance". The manuscript repeats this caveat but still draws the "consistent with A41" conclusion.

**Suggested fix.** Either compute the entry criterion on the full population and under the null, or drop the claim that the sweep "shows" anything consistent with A41. Report that the prior is only weakly detectable per session even from the full population.

### A9. Appendix D's A23 reading says the association is with "the mouse's own" history, which contradicts the swap null. MINOR to MAJOR

**Location:** appendices/_extracted/a23.tex, line 145: "Pre-stimulus activity across many regions is associated with the mouse's own slow choice-bias history more than with matched artificial histories."

**Problem.** Both A24 and A31 failed to show specificity to the mouse's own choices. The main text (s5, lines 233 to 258) and CLAIMS.md 8c are careful about this; this appendix sentence is not.

**Suggested fix:** replace "the mouse's own" with "a choice-selected".

### A10. Smaller factual and wording errors. MINOR

- **The original sorting is not pre-2024.** s5, line 423 says "the original (pre-2024) spike sorting". The A33 specification gives the original pykilosort revision as 2024-03-12, and appendix E.3 (e_session_mode.tex, line 73) says the same. Fix: "the original (March 2024) sorting".
- **A32 compares levels across the boundary although its specification said not to.** s5, lines 379 to 380 report "its level at rest matched its level at the end of the task" as evidence. The A32 specification said: "Activity levels differ between task and rest, so the level of the projection is not compared across the boundary." Fix: present the level match as descriptive and against the pre-specified plan. The same lines say the spontaneous period was recorded "1 to 2 min after the task", but the range is 0.7 to 13.3 min.
- **Remark 1 gives one value for both targets.** b_derivations or s2, line 157 says the margin is "optimistic by ... about 2.5 nats for the prior and for a four-trial stimulus memory". The record gives a median of 2.7 nats for the prior and 2.5 for the memory. Section 5.1 correctly says "2.5 to 2.7".
- **One A37 sentence is garbled.** s6, lines 151 to 152 read "recovery fell with sample size, from 0.48 to 0.59 at N ≤ 1,000 to 0 at 200,000". Rephrase as "from about 0.5 to 0.6 at N of 1,000 or less to 0 at 200,000".
- **A grid-specific bound is stated without its grid.** s8, line 21 says "no objective recovered a latent below about a seventh of the nuisance variance". That holds on the A36 grid, whose nuisances are all slow (time constants 50 to 2,000 steps). The same manuscript reports a single long horizon recovering a latent at ratios down to 10⁻⁶ when the nuisance is fast (A38; s6, lines 205 to 208). Say that the bound depends on the grid.
- **The timescale uses two different conversions.** s5, lines 18 to 21 give the prior's timescale as "67 s, or 12.2 trials" (a bin-based estimate and a trial-indexed estimate), while 30 s is said to span "about eight trials" using the median interval. The two conversions are consistent only through the mean interval of 5.1 s (RESULTS.md). Either explain this or quote one estimate.

---

# Part B. Judgement, framing and design weaknesses a neuroscience referee would raise

Ranked from most to least severe.

### B1. History decoding is open to carry-over from the previous trial, and the movement controls are weak in exactly the window used. MAJOR

**Location:** Sections 5.2 and 5.3; Section 3.3 (pre-stimulus window from −0.6 to −0.1 s).

**Problems.**

- **Previous-trial responses may still be present in the window.** The median interval between stimuli is 3.9 s, and the pre-stimulus window ends 0.1 s before onset. Residual activity from the previous trial (feedback, reward consumption and licking, the wheel movement and its outcome) can still be present. Previous side, previous choice and previous outcome are all strongly correlated with the one- to four-trial memories that A22 finds decodable. The registered study ran a trial-locked-residual sensitivity analysis (A11). The pool analyses (A22 to A31) did not include previous-trial event kernels.
- **The wheel controls cannot control much in this window.** The IBL task requires a quiescent period (the wheel held still for roughly 0.4 to 0.7 s) before the stimulus. Pre-stimulus wheel speed is therefore near zero by design, so the A24 "wheel and RT" control is weak by construction.
- **The video covariates are one-dimensional.** A26 used scalar left-camera motion energy. Stringer et al. (2019) and Musall et al. (2019) showed that many dimensions of facial movement (the SVD components of video motion energy) explain far more neural variance than one motion-energy scalar. "Halved by movement" is therefore a lower bound on the movement contribution.

**Suggested fix.**

- Add previous-trial event regressors (previous feedback type, previous choice, previous movement kernel and licking) before decoding history in the pool.
- State the quiescence constraint.
- Describe A26 as a lower bound, and say that A30 should include face-video SVD components, not only DeepLabCut pose.

### B2. The most likely alternative for J0 is a slow bias state of the kind IBL itself has documented, and it is not tested directly. MAJOR

**Location:** s5, lines 226 to 227 ("choice memory minus stimulus memory ... a running average of the side the mouse errs towards") and lines 296 to 315.

**Problem.** The latent that activity prefers is slow: a 64-trial choice memory, about 4 min. It also resembles a running average of the side of the mouse's errors. That is the signature of the left-biased and right-biased disengaged states found by the GLM-HMM of Ashwood et al. (2022) in IBL mice. Those states last tens to hundreds of trials, which falls inside the 4 to 20 min band that the 20 min detrend leaves in. The authors already used IBL's per-trial engagement posteriors (A13). But they did not use the posteriors of the *biased* states as covariates for J0, or as a slow state in the gate.

**Suggested fix.** Use the GLM-HMM state posteriors, including the left- and right-biased states, as covariates in a J0 rerun. Or simulate those states with parameters fitted to each mouse. Cite Ashwood et al. 2022 at this point, and cite Roy et al. 2021 (PsyTrack) for nonstationary biases.

### B3. The session-time mode: the cheapest decisive test is missing, and some neuroscience readings run ahead of the evidence. MAJOR

**Location:** Section 5.4; Section 7, lines 56 to 58; Section 8, lines 35 to 37.

**Problems.**

- **A cross-probe test is possible and has not been run.** The 16 registered sessions contain 20 MOs probes, so some sessions have two probes. A neural state (satiety, arousal or fatigue) should be shared by independent probes after detrending. Electrode-tissue drift at one insertion site should not be shared, unless both probes settle in parallel. A15 tested only regions on the *same* probe, which the manuscript rightly says cannot separate the causes.
- **Other quick diagnostics are not used.** IBL's motion registration and spike localization (Boussard et al. 2021; Windolf et al. 2023) give unit depth trajectories over time. LFP power trends would be another check. Both are cheaper than a re-sort.
- **Section 7 presumes a recording cause.** "otherwise the slowest predictable signal will be whatever the recording supplies" takes the origin as settled, although it is unresolved.
- **A33 cannot settle the question in either direction.** Both sortings start from the same raw data with related drift registration. NOTES.md (g)(iv) says non-reproduction "points to the recording". It would point to the *sorting version*.
- **The drift citations are partly misplaced.** Representational drift (Rule et al. 2019; Sadeh and Clopath 2022) is mainly a change across days in stable recordings. Within-session ramps in acute recordings are a different phenomenon. Citing those papers next to probe motion blurs the distinction.

**Suggested fix.**

- Add a cross-probe test on detrended fluctuations in the two-probe sessions, which the existing data allow.
- Reword the Section 7 sentence neutrally.
- Correct the A33 interpretation in NOTES.md.
- Separate within-session nonstationarity from representational drift across days.

### B4. Sample size, region choice and generalisation. MAJOR

**Location:** title; abstract; Sections 3.5 and 8.

**Problems.**

- **The registered study is small and confined to one region.** It has 13 mice in MOs, and only 5 distinct stimulus sequences (groups of 6, 5, 3, 1 and 1 sessions). At the sequence level the P2 change is positive in 1 of 5 sequences (RESULTS.md, Limitations). The manuscript acknowledges the dependence but does not report sequence-level versions of the prior gate or of P3. The Fisher combination over 16 sessions treats dependent sessions as independent. P3's target, the current side, is identical across sessions on the same sequence. A22's gate showed that mouse-level tests on shared sequences can be badly miscalibrated (74% false positives for K5).
- **The choice of MOs is not justified against the IBL results.** Findling et al. report the prior in at least 20% to 30% of regions. In this pool the strongest regions are subcortical. In A15's neighbouring areas the prior is barely present (median corrected score 0.001).
- **The capacity account (A41) was tested only in MOs.** The title says "cortical population activity", but the history analyses are brain-wide and include midbrain and hindbrain regions.
- **The ID map summarises A15 without saying where the prior was absent.** In A15 the P1, P3 and drift pattern replicated, but the prior was nearly absent. So the neighbouring areas say nothing about the capacity account.

**Suggested fix.**

- Report sequence-level versions of the gate and of P3.
- Justify the choice of MOs, or call it a convenience choice.
- Change the title from "cortical" to "mouse brain" (or "secondary motor cortex and a brain-wide pool").
- Run A41 in the pool regions with the strongest prior decoding before generalising the capacity account.

### B5. Findling et al. (2025) is mischaracterised and under-credited. MAJOR (literature)

**Location:** s5, lines 171 to 172 ("a known property of prior decoding ... quantified here for this task"); s5, lines 206 to 209 (behaviour); NOTES.md (f) ("implicit in Findling et al. 2025").

**Evidence (verified against the open-access paper, PMC12408363).** Findling et al.:

- state that "the action kernel prior explains the choices of the mice better than the Bayes-optimal prior";
- explicitly discuss that "animals keep track of the last action or last stimulus", argue that the prior depends on the last 5 or 6 trials, and run an orthogonalisation analysis of past actions and stimuli;
- discuss slow drift from probe movement and control for it.

The manuscript's behavioural result (in 160 of 161 sessions, choices are better predicted by memories of past sides and choices) restates the action-kernel finding without citing it. The identifiability point (the ideal prior is about 90% a four-trial memory) is a sharper, quantitative version of a concern that Findling et al. *addressed*, not one they left implicit. The authors' argument also implies a pointed critique of Findling: their "5 to 6 trials, not just the last trial" argument does not separate a block belief from a five-trial memory. That critique should be made explicitly and politely, with the authors' reasons.

**Suggested fix.** Cite the action-kernel result at the behavioural claim. Describe Findling's orthogonalisation and drift controls, and say precisely what this paper adds: the task-only bound on the residual across 15 block tasks, and the structural non-identifiability argument.

### B6. Other literature that is missing or only partly engaged. MAJOR to MINOR

- **Self-supervised neural embeddings.** CEBRA (Schneider, Lee and Mathis, Nature 2023) compares time-contrastive (self-supervised) embeddings with behaviour-contrastive ones on neural data. It is the closest neuroscience precedent for "a self-supervised temporal objective captures whatever is temporally structured, including session time". It must be discussed alongside PSID, DPAD and TNDM.
- **PSID and DPAD in the implications.** Section 7's list of remedies ends with "supervision assumes the relevant variable is known". In this task the behaviour (choices) *is* known, so a PSID- or DPAD-style objective prioritised by choices is the obvious next step, and A23 is close to one. Say how A23 relates to PSID.
- **History coding in pre-stimulus activity.** Morcos and Harvey 2016; Akrami et al. 2018; Hwang et al. 2017; Urai et al. 2019; Lak et al. 2020. These ground the claim that "pre-stimulus activity in many regions tracks recent stimulus and choice history" and show that it is expected, not novel.
- **Within-session nonstationarity and engagement.** Hennig et al. 2021 (abrupt changes in neural engagement); Williams et al. 2018 (tensor component analysis separating within-trial from across-trial slow dynamics); Cowley et al. 2020 (already cited). Driscoll et al. 2017, Deitch et al. 2021 and Marks and Goard 2021 are needed only to distinguish across-day drift.
- **Motion registration.** Windolf et al. 2023 (DREDge) and Varol et al. 2021, beside Boussard et al. 2021 and Kilosort4.
- **Alignment across sessions** (relevant to A43's "neurons are not aligned across sessions"): Gallego et al. 2020; Degenhart et al. 2020.
- **Verified as correctly characterised:**
  - Boucher et al. 2023 does use cross-validated reduced-rank regression to predict future from prestimulus activity (PMC10579235).
  - The Findling and IBL Brain-Wide Map citations (Nature 645) are correct.
  - Harris 2020 is the right source for pseudo-session and session-permutation nulls.
  - Okun et al. 2019, Allen et al. 2019, Stringer et al. 2019 and Musall et al. 2019 are cited for what they show.

### B7. Detrending choices. MINOR to MAJOR

**Location:** s4, lines 79 to 82; Sections 5.3 and 5.4.

**Problems.**

- **The two detrends disagree, and the main text uses the one that supports its argument.** The quadratic and cosine detrends give opposite pictures. Quadratic detrending makes the prior vanish at every lag (−0.015 at 30 s). Cosine detrending leaves a flat 0.03 to 0.05. The argument that the subspace prior signal was "incidental rather than selected" (s4, line 82) uses only the cosine copy.
- **The 20 min cut is inherited rather than designed for the slow-state question.** The cut used for J0 dates from A16 and A17. It leaves the 4 to 20 min band, where 64-trial latents and GLM-HMM states live. A28 shows that shorter cuts destroy the positive controls, so this is a real limitation, not a fixable choice. The manuscript states this well.

**Suggested fix.** Say that the two detrends disagree and that the "incidental" argument rests on one of them. State explicitly that the band the detrend leaves in contains the most plausible confounds (B2).

### B8. Calling exploratory results "established". MINOR

**Location:** s1, lines 68 to 72.

**Problem.** "Established by post hoc analyses, as properties of this estimator and this dataset" is applied to results that are exploratory, single-analyst and partly simulation-based. The manuscript's own Section 3.1 calls these "pre-specified, exploratory".

**Suggested fix:** "Supported by exploratory analyses".

### B9. The safeguard against a narrative fitted after the fact is weaker than stated. MINOR

**Location:** s8, lines 48 to 53.

**Problem.** The simulation study tests the theory's own model (linear-Gaussian, mostly orthogonal). It largely verifies the mathematics, so it is not independent evidence that the theory explains the recordings. Several of its parts were adjusted after their pilots had been seen:

- the A41 oracle;
- the A42 secondary comparison;
- the A38 supplementary search;
- the A37 N* regularity;
- the A35 diagnostic rerun.

**Suggested fix.** Say that the simulations check that the theory is internally consistent, not that it explains the recordings. List the adjustments made after pilots were seen.

### B10. Not detected is treated as absent in a few places. MINOR

- **"The block probability beyond recent stimuli was at zero at every horizon"** (s4, line 118). The gate showed these residual targets have no power (K1 to K4: 0.01 to 0.36). Fix: "not detected (unpowered)".
- **"It is not explained by IBL's probe-motion estimate or pupil ... nor by engagement, satiety"** (s5, lines 362 to 363). These are null tests of correlation beyond a shared trend. They have unknown power, a single motion trace per probe and ramp-shaped series. One subset result is omitted: the fluctuating-engagement subset gave p = 0.049. Fix: "not detectably related".
- **Elsewhere the status vocabulary is applied correctly:** J1 and J2 are "inconclusive" and A31 is "not detected".

---

# Part C. Spot-check of quantitative statements against the records

A tick (✓) means the value matches the record. "Issue" means the value or its context differs; see the finding cited in the last column.

| # | Manuscript statement (location) | Record | Verdict |
|---|---|---|---|
| 1 | 16 sessions, 13 mice (abstract) | RESULTS; A41 part 1 | ✓ |
| 2 | P2 Holm p 0.89, 4 of 13 mice (abstract, Table 1) | RESULTS, line 199 | ✓ |
| 3 | P2 change −0.099 [−0.218, +0.002], median −0.041 | RESULTS, lines 199 and 234 to 235 | ✓ |
| 4 | P1 split-half 58.9°, 68.0°, cross 71.6°, chance 67.9° | RESULTS, lines 215 to 218 and 1132 | ✓ |
| 5 | P1 +12.7° and +3.6°, Holm 0.0026, 11 of 13 | CLAIMS 1 | ✓ |
| 6 | P3 AUC 0.218 down to 0.144 to 0.161; PCA 0.240; random 0.218 | RESULTS, lines 265 to 267 and 1118 to 1127 | ✓ (not monotone: 0.175 at 4 min) |
| 7 | P3 fails at d = 3, Holm 0.11 | RESULTS, line 262 | ✓ |
| 8 | Power: 80% at 0.19 (mean-centred, 16% false positives); 69% at 0.20 (median-centred) | RESULTS, lines 1150 to 1160 | ✓ |
| 9 | Elapsed-time R² 0.84, 0.82, 0.80, 0.64; ramp correlation 0.96 | RESULTS, lines 85, 288 and 299 | ✓ |
| 10 | Prior gate median 0.064, 5 of 16, Fisher p 1.2×10⁻⁵ | RESULTS, line 182; A15 table | ✓ (but sessions are dependent; B4) |
| 11 | Long horizons: raw p 0.95 and 0.85; prior −0.057, −0.002, −0.056 at 1, 2 and 4 min | RESULTS, lines 1112 to 1125 | ✓ |
| 12 | Prior ρ² 0.99, 0.88, 0.59, 0.27, 0.01 | RESULTS, line 729; A17 part 0 | ✓ |
| 13 | Timescale 67 s, "or 12.2 trials" | RESULTS, lines 730 to 735 | Issue: two estimators mixed (A10) |
| 14 | Slow 22.6%, trial-locked 8.6%, prior 0.20% | RESULTS, lines 753 to 756 | ✓ values; the caveat is dropped (A6) |
| 15 | Budget: reaches the 5th eigenvalue in 3 of 16 sessions, 0.26 in the median | RESULTS, line 845 | ✓ |
| 16 | A18: capture 41% [31, 50]; +0.050; 13 of 16 | RESULTS, line 898; AMENDMENTS, line 1079 | ✓ |
| 17 | A18: −0.006, 8 of 16; full population 0.167, 16 of 16 | RESULTS, lines 900, 920 and 1024 | ✓; omits the "misses discriminating features" result (A1) |
| 18 | A18 memory +0.078 [0.012, 0.154], 12 of 16, 55% to 69% | RESULTS, lines 907 and 945 to 947 | ✓ |
| 19 | History control 0.026 against 0.170; recordings −0.061, 6 of 16 | RESULTS, line 971 | ✓ |
| 20 | A29 stage 1: Spearman 0.12 (−0.21 to 0.46), 176 cells, 6 of 16 floored | AMENDMENTS A29 stage 1; NOTES (h)2 | ✓ |
| 21 | A29 stage 2: 0.21 and 0.33; entries in 2 and 5 of 16; 8 and 5 false entries; R² 0.065 and 0.081 | A29 stage 2 note | ✓ (Remark 1's "2.5 nats for the prior" should be 2.7; A10) |
| 22 | A41: 0, 0, 1, 6, 11, 15 of 16; oracle 12, 15, 16; 1% share = 1.55% V; 0.19% real; 3 of 48 null plants | METHODS_STUDY A41 note; `plant_summary.csv` | ✓ (oracle added post hoc; oracle null rate 10%; A2) |
| 23 | A41: 35° plateau; PCA 8° | A41 note | ✓ |
| 24 | A21 H2 −0.0006, 55 of 74, Holm 0.0008, interval −0.0009 to −0.0001 | AMENDMENTS Note 14 outcome | ✓ from the rerun; confirmatory run was 52 of 74, 0.002 (A7) |
| 25 | A21 H1 −0.0037, 24 of 74 (CAP) | Note 14 outcome | ✓, but depends on the decoder (A7) |
| 26 | A21 gate: rising "prior" in 87% to 99% with memory only | Note 14: CAP 0.865, D1 0.947, D0 0.994 | ✓ (post-fix; the first run had D1 at 0.69) |
| 27 | A22: stimulus memory 0.021 (59 of 74); choice memory 0.024 (62 of 74); prior 0.015 (57 of 74); 160 of 161; 0.94 and 0.71 | A22 result note | ✓ |
| 28 | A22: K5 74% false positives; 7 of 12, Holm 0.93; power 0.54 to 0.99 | A22 gate and result notes; Note 15 | ✓ |
| 29 | A23 J0 +0.097 (0.061 to 0.132), 11 of 12, Holm 0.002; power 0.70 and 0.91; J2 false positives 0.78 | A23 gate and result notes | ✓ |
| 30 | A24: rank −0.083, 3 of 12, p 0.98; centred +0.009 (0.37) and +0.034 (0.023); wheel +0.088, p 0.0007, −23% | A24 result note | ✓ |
| 31 | A26: 385 pairs; +0.065, 10 of 12, p 0.013; 0.021 to 0.010; 49 pairs dropped | A26 result note | ✓ |
| 32 | A27: "at most 0.6%" at the nearest state | A27 result note | Issue: holds only for amplitude 0.1 or less; 0.108 at 0.2 (A5) |
| 33 | A28: power 0.09 and 0.02 at 5 and 2.5 min; no-detrend centred +0.055, p 0.015 | A28 result note (0.088 and 0.015) | ✓ |
| 34 | A31: −0.001 (8), p 0.51; +0.030, p 0.099; −0.015, p 0.62; 8 sequences +0.053, p 0.008; +0.017, p 0.016; median 79 donors | A31 note | ✓ |
| 35 | A32: −0.003 (3 of 14) against +0.045; consistency −0.05 (5 of 14) | A32 note | ✓ (level comparison against the specification; A10) |
| 36 | A44: breakpoint −6.75 min; 0 of 14; slopes 0.035 and 0; last 10 min 0.008; 14 of 14, p 6×10⁻⁵; 8 of 14, p 0.40; 12 of 14, p 0.006 | A44 note | ✓ |
| 37 | A25: median gap −0.13; all 5 | A25 table | ✓ (DY_014 is a tie: 0.381 against 0.383) |
| 38 | Prior correlates 0.64 with the previous side; 41%, 81%, 86%; 0.93 with m(4); residual 2% to 11% | AMENDMENTS, lines 970 and 1568; Note 15 | ✓ |

**Pre-specified versus post hoc labels.**

- The labels for A21 (confirmatory), A22 (pre-specified, with "confirmatory" removed), A23, A24, A31 and the A31 eight-sequence restriction are correct in the main text.
- Errors and omissions:
  - The A41 oracle is not labelled as added after the pilot (A2).
  - The H1 sign interpretation in Section 4.3 is post hoc and is presented as theory-consistent (A7).
  - The A32 level comparison was excluded by its own specification (A10).
  - The appendix A23 reading's "mouse's own" (A9).
  - The A41 slow-mode time constant used in part 3 was chosen after part 1 had been seen. That is minor and not mentioned.

---

# Part D. The four framings in NOTES.md (g), from a neuroscience referee's point of view

**(i) An empirical neuroscience paper with a mathematical explanation of its limitations.** This is the only framing the evidence supports today. A neuroscience referee would value:

- the registered null, with an honest power analysis;
- the task-only identifiability bound, together with the argument that a block belief is structurally non-identifiable within one block structure (this is the most original neuroscience-facing point);
- the planting control as a template for "budgeting" a hypothesis;
- the careful status labelling.

The same referee would note that the positive empirical content is thin:

- H2 is a −0.0006 AUC-per-doubling brain-wide effect.
- J0 is an association that fails the swap null, is halved by a one-dimensional movement model, and is plausibly explained by GLM-HMM-type bias states that were not tested (B2).
- The session-mode question is unresolved. A cheap discriminating test is available (B3), and the A14 evidence has been left out (A4).

A neuroscience paper must also position itself against Findling et al. 2025, CEBRA and PSID/DPAD (B5, B6). If the authors take this route, I recommend making it a short methods-cautionary or registered-negative-result paper, with two centrepieces: (a) the registered test and why it was uninformative (A41, with the fixes in A1 and A2), and (b) belief-versus-memory identifiability, written as a constructive design recommendation for IBL-style tasks. The history and session-mode analyses should be reduced to clearly labelled exploratory sections.

**(ii) A methods paper motivated by the empirical case.** This is not supported from the neuroscience side. The real-data bridge (A41) does not separate the predictive objective from plain variance ranking: PCA does as well (A1). The simulation results are, by the authors' own account, mostly recognisable consequences of known theory, each in one or a few configurations. A neuroscience-methods referee would ask what is gained over "use behaviour to prioritise latents" (PSID, DPAD, CEBRA). Applying a behaviour-prioritised objective to these data would be the natural demonstration, and that has not been done.

**(iii) Two papers.** This is reasonable only if (ii) materialises. The empirical half alone would be a negative result, which is placeable only with the identifiability argument and the planting template given prominence.

**(iv) A neuroscience-centred paper driven by new results.** This is unlikely, as NOTES.md says. A30 and A33 are controls. Two analyses not yet planned could shift the empirical story: the cross-probe test of the session mode (B3), and J0 with GLM-HMM bias-state covariates (B2). Neither would make the belief question answerable.

**Bottom line:** framing (i), narrowed and with the headline claim corrected, is what a neuroscience referee would accept.
