# Design and interpretation review, 7 December 2026

After the code-and-numbers audit (`reports/audit_2026-12-07.md`), four further read-only reviewers examined the
study's design, statistics and interpretation: inferential logic and construct validity; statistical design;
methodology of the planting analyses and simulations; and a devil's-advocate review of every main conclusion. The
coordinating session re-checked the premises marked "verified". Reviewer scratch scripts are in the session scratchpad
(`design_*` folders), not in the repository; numbers marked "scratch" are not yet reproduced by a saved script.

## Findings about the framing (verified premises)

1. **The registered outcome is the one the proposal pre-specified as a negative result.** The proposal's drift probe
   says "a slow subspace that encodes time but not the null-corrected prior is evidence of drift", and its risk table
   assigns that case the response "report it as a negative result on long-lag objectives" (verified in the proposal
   PDF). The drift flag fired in 14 of 16 sessions; the "prior too weak" case (full-population decoding fails) did not
   occur (gate Fisher p = 1.2e-5). The course report does not cite this rule.
2. **The registration foresaw that P2 might be null.** `AMENDMENTS.md` (before any data): a simulation of the planned
   setup "gave equal prior decoding at 0.5 s and 30 s", so P2 "can then be null even when the 30 s subspace is purely
   slow"; the expected-outcome note assigns a null P2's interpretation to nesting (A3) and complement decoding (A4)
   (verified). Applying that rule to the registered outputs: nesting 92%, complements do not differ on the prior
   (p = 0.39), neither subspace carries a detectable prior on its own (Fisher p 0.15 at 0.5 s, 0.12 at 30 s; verified
   in `results/stats/d5/secondary.csv`). The introduction's "this concern was not part of the original design" is
   inaccurate, and "the ranking rule that motivated the design" is wrong: the rule was developed after the null.
3. **The headline answers a question P2 did not ask.** P2 asked whether long-horizon prediction is a route to this
   variable; the registered gate had already shown the prior is decodable from the full population. The informative
   reading is a negative result about the method in these recordings. Weak identifiability and the ranking rule's
   failure are listed in the abstract and conclusion as reasons the null is uninformative, although the discussion
   itself says identifiability "does not make a null uninformative".
4. **A21 H1 was not a valid test, more specifically than stated.** Its positive control G0 was specified on raw O-RRR
   (drift-free prior rises, 0.93 to 1.00), while H1 used O-CCA-nr, under which the same prior gives 0 rejections and a
   falling slope (verified in `AMENDMENTS.md` and `gate_rates.csv`). Had G0 used the primary objective, H1 and H3
   would have stopped before the pool. Nuisance removal (event regressors) plausibly removes the fast competitors the
   hypothesis relies on; the slope window (0.5 to 60 s) also runs past the prior's 67 s timescale.

## Statistical design

5. **Pool-level mouse Wilcoxon on median-corrected scores is miscalibrated** (pseudo-as-real null, 400 replicates;
   scratch, method checked): false-positive rate 0.14 for H1's rise, 0.13 for H3, 0.015 to 0.018 for H2 (conservative);
   0.005 to 0.25 across combinations. The registered 13-mouse P2 and P3 are calibrated (0.042, 0.050). The audit's
   "coding-direction capture falls" is withdrawn as evidence (false-positive rate 0.13 to 0.18 for a fall; a history
   target falls too); corrected in commit `efaeccb`. Rank scores (A22 onwards) are symmetric and unaffected.
6. **Pseudo-sessions are drawn per session, but many mice share one real sequence** (crossed design). Registered
   prior quantities rest on about 3 to 5 independent units; in the pool the registered-style prior score has an
   intraclass correlation of about 0.13 by sequence (design effect about 3.7). Detrended metrics and side scores show
   no excess. The gate, P3's direction and A21 H2 survive sequence-level analysis (scratch).
7. **"Three to eight times" is not established at 95%.** A dose-response fit puts the 30 s subspace's 50% point at
   0.55% planted share (0.38% to 0.84%); the threshold-to-prior ratio's lower bound is about 1.1 (sessions) or 0.8
   (sequences) (scratch). A per-session inconsistency (CSHL060: prior V 3.2%, plants of 0.18% detected, real prior
   not) suggests the in-sample V scale is not validated for the real prior.
8. **The A21 gate's bootstrap rules are too noisy to decide** (a calibrated test meets G1 in all three conditions with
   probability 0.13 to 0.18; at true power 0.76 the estimate falls below 0.8 half the time).
9. FU-B's "less detectable" readings do not survive its 54 comparisons; H2's log-slope summarises a non-monotone
   profile (falls to about 4 s, then recovers); the registered P2 needed a rise of about twice the full-population
   prior score for 80% power.

## Planting and simulations

10. **A better-determined size estimate exists.** A cross-validated estimate (per-unit correlations in two halves,
    inner product) has null mean about 0 and SD about 0.1%: median 0.17%, interval 0.03% to 0.48%, 13 of 16 positive,
    7 individually significant (scratch). The prior-associated variance is not plausibly zero; the median agrees with
    0.19%.
11. **Most of the oracle's advantage is the cost of estimating a direction.** A full-population decode of A41's own
    plants reaches majority detection at 0.2% planted share (subspace 1%, oracle 0.05%); the real prior with that
    decoder matches a plant of about 0.05 to 0.1% (scratch). So "lost mainly in the subspace" overstates: the prior is
    near the limit of any linear decoder here, and the subspace costs a further factor of about 5. Near-silent units
    inflate per-fold standardised full-population scores; the registered full-population reference (A16, the 1.59
    outlier) should be rechecked.
12. **Inverting P2.** Real minus planted P2 at 0.5% planted share: median −0.47, 11 of 13 mice negative, p = 0.001; at
    0.2%: p = 0.46 (scratch). P2 rules out slow random-loading prior-like signals of 0.5% or more and says nothing below
    about 0.2%; single-realisation power at 0.5% is partial (2 of 3 replicates significant).
13. **A29 stage 2's entry rule fires by chance in about 11% of sessions** (pseudo-as-real, ranks 1 to 20; scratch), so
    2 of 16 prior entries is what chance gives (P(≥2) = 0.52). A29 neither supports nor refutes the rule; "did not
    work" overstates.
14. **The prior-associated signal is entangled with the previous trial.** The previous side alone has V about 0.22%
    (prior 0.21%); partialling previous side and choice out of activity and target alike leaves 0.014% (scratch). The
    planted slow, task-independent latent is a best-case stand-in for this structure.
15. Supplement E said the prior-associated variance is measured on pre-stimulus windows; it uses every valid bin
    before the last stimulus onset, assigned to the upcoming trial (verified in code; corrected).
16. Simulations: the one regime matching a measured feature of the data (rotating loadings) was not built into the
    calibrated synthetic; "no unsupervised variant helps" rests on one configuration; the simulations neither explain
    nor rescue a deficit of the size observed.
17. Third-round designs: FU-PSID2's corrected-R² comparisons across targets are biased by target-specific null
    overfitting; its residual arm has essentially no power; FU-B3's unit-level correlations pseudo-replicate. Passed to
    the running agent as post hoc additions; pre-specified readings unchanged.

## Other interpretive points

18. "Robust to movement covariates" (history association) overstates: halved by video covariates, not significant on
    the pre-specified pose-complete sample; carry-over of previous-trial events is not excluded (FU-D1's test is
    biased).
19. P1 is predicted by "the 30 s fit is noise" alone (30 s split-half at chance; output basis fails; 92% nesting).
20. The closing lesson is standard practice elsewhere (injection-recovery tests, hybrid ground truth for spike
    sorting); here it was knowable and partly known before registration.

## What the reviewers judged sound

Registration discipline and honest status labels; pseudo-session nulls with paired nulls shared across horizons;
covariance-matched random and PCA baselines; planting into real recordings with the pipeline unchanged; FU-B's
slow-versus-shuffled positive control; the deterministic identifiability calculation; rank scores and sequence-level
tests from A22 on; Holm under dependence; the simulations' exact covariances and validation gates.

## Reproduction of the scratch numbers (same day)

The numbers the course report now cites were recomputed by `scripts/91_design_review_checks.py` (outputs in
`results/design_review_2026-12-07/`), and the report was reframed accordingly (abstract, introduction, Sections 4.2 and
4.4, discussion, conclusion, Supplements A, C and E, CLAIMS claims 1, 3 and 4).

- Item 7 reproduced: 50% per-plant detection at 0.55% planted share (0.38% to 0.84%) for the 30 s subspace (0.73% for
  0.5 s, 0.85% for PCA); ratio to the in-sample median 3.7, lower bound 1.07 (sessions) or 0.76 (sequences); the upper
  bound is infinite (median estimate at or below zero in 27% to 28% of resamples).
- Item 10 reproduced: cross-validated median 0.17% (0.03% to 0.48%), 13 of 16 positive, 7 individually significant;
  0.14% (0.02% to 0.38%) in planted-share units.
- Item 12 reproduced with one change: at 0.5%, observed minus planted P2 −0.48, 11 of 13 mice, one-sided p = 0.0006,
  and each of the three plant replicates is significant on its own (p 0.003 to 0.029), not 2 of 3; at 0.2%, one-sided
  p = 0.21 (the scratch 0.46 was presumably two-sided).
- Item 13 reproduced: null entry rate 10.6%, P(at least A29's 2 entries in 16) = 0.52. With this check's own null
  draws the real prior entered in 3 sessions.
- Item 11 withdrawn. The full-population planting curve could not be reproduced reliably: a plant adds a continuous
  copy of the target to rarely firing units, and decoders that standardise units within folds (the scratch ridge, and
  the registered Lasso gate decoder, checked by hand) turn their rare held-out spikes into extreme values, so planted
  targets score far below their nulls in some sessions; a ridge without that standardisation overfits the slow targets
  even with nothing planted. The report no longer says the information is "lost mainly in the subspace" and cites no
  full-population planting number.

## Second round: review of the reframed draft (same day)

Eight read-only reviewers (numbers, methods, interpretation, cold referee, bibliography accuracy, literature,
thesis/framing, editing) reviewed commit 76b1e40. The coordinating session re-ran the decisive checks itself.
Errors found in that draft, corrected with `scripts/92_restructure_checks.py` (outputs `results/restructure_2026-12-07/`):

- The 1.29 conversion between measured variance and planted share was a median pooled over all shares, depressed by
  saturation at 5 to 10% (about 1.55 at 1%), and was never measured for the cross-validated estimator, which (as written
  in scripts/91) standardised units within halves and read plants at about 2.5 times their size. Now: whole-session
  z-scoring and per-session calibration on the plants (median factors 1.65 in-sample, 1.56 cross-validated). Prior's
  planted-share equivalent: 0.083% (0.040 to 0.20%) cross-validated, 0.14% (-0.01 to 0.35%) in-sample; 50% detection
  share / cross-validated equivalent 6.6 (2.1 to 17 over sessions; 2.5 to 10 over sequences).
- "P2 rules out 0.5%" was driven by the 0.5 s term: the real prior's fast stimulus-memory component raises its 0.5 s score
  above the plants'. On the 30 s score compared like for like (A41's nulls and correction), the real prior lies below
  plants of 1% (11 of 13 mice, p 0.024; 5 of 5 sequences, p 0.031) and 2% or more (p 0.0001), not 0.5% (p 0.42).
- The drift flag fires for the 0.5 s subspace in 15 of 16 sessions (30 s: 14), so the proposal's "no dissociation across
  lags" row applies as well as "the slow subspace is drift".
- "Neither subspace carries a detectable prior" holds at rank 5 only (rank 10: 0.5 s Fisher p 0.044, 30 s 0.19).
- Also: per-replicate P2 tests not calibrated (one replicate p 0.03 with nothing planted); post hoc labels dropped from the
  abstract; per-unit drift in the A21 gate does not make the prior rise (0.00 to 0.15); interval "factor 16" was 18.

The course report was then restructured (user decision) around the registered test, detection limits (sensitivity),
specificity (stimulus memory mimics the prior; failure to identify a belief with these methods, not a demonstration of
non-identifiability), the signals the recordings do carry, and the simulations; new title, summary figure (Figure 4),
literature integrated into introduction, methods and discussion; Figure 5 and the rank sweep moved to the supplement.
The version before restructuring is tagged `course-report-pre-restructure-2026-12-07` and its PDF archived in
`report_archive/2026-12-07_course_report_pre_restructure/`.

## Third round: final review of the refined report (same day)

Three independent reviewers (claims and chronology; numbers, statistics and mathematics; citations and readability)
reviewed commit 460b69d; earlier the same day an integrity reviewer and a numbers reviewer had reviewed 772f463. Applied:
PSID caveats in the main text (raw held-out R² positive in 4 of 16 sessions; corrected values are differences of negative
R²); the abstract labels the 1% comparison as group-level and conditional, gives the pre-specified estimate's interval,
and states the confirmatory pool's 118 regions; chronology (the proposal did anticipate a prior too weak for the full
population); "limitation belongs to low-dimensional summaries" narrowed to "shared by every summary tested"; necessity
language about block statistics softened (the task's opening unbiased trials noted as an unanalysed contrast); gate
calibration reworded (sharing widened the null, SD 9.3 vs 7.5; false-positive rate 0.04, 95% CI 0.02 to 0.08); blow-up
counts corrected and an unsupported "conservative" claim removed; sequence bootstraps described as under-covering;
citation misattributions fixed (von Bünau 2009; LFADS/TCA not per-latent timescales; Ashwood not linked to arousal;
pseudo-sessions credited to Harris and Findling); Supplement B margin condition completed; Figure 0 redrawn (neutral
colours, injection-recovery spanning selection and recovery); Figure S4 title overlap fixed. Not applied: the optional
previous-side partialling scratch result (unsaved; left out).
