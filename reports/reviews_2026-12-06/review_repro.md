# Reproducibility and research-integrity review of the provisional manuscript at commit ada6c1b

Reviewer report, 6 December 2026. The manuscript reviewed is the frozen snapshot at
`/private/tmp/claude-501/s/721220577614/scratchpad/review_ada6c1b/manuscript/`. It was committed at
2026-12-06 07:42:55 on branch `manuscript-rewrite`. The record is the repository at
`/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces` on branch `redesign-a21`. I opened that
repository read-only. Nothing in the snapshot or the repository was modified.

## What was done

The review asks one question: does the provisional manuscript faithfully represent its analysis record? I checked it
in six ways.

1. **Numbers.** I traced 121 quantitative statements to committed outputs or result notes. 72 are from the empirical
   sections (abstract, Sections 3 to 5, Discussion, Appendices C to E) and 49 from the simulation sections (Section 6,
   the abstract's simulation sentences, Sections 7 and 8, Appendices B and F). Where possible I recomputed them from
   CSV or JSON with the `pns` environment. The scripts are in
   `/private/tmp/claude-501/s/721220577614/scratchpad/review_repro/`, in the `emp/` folder and the `sim_check*.py`
   files.
2. **Status of each analysis.** For each analysis I compared the status the manuscript gives it with the status in the
   record, using git commit times for specifications against results.
3. **Selective reporting.** I checked whether failed or null results get the same prominence as positive ones. I also
   checked for material in the archived report or `CLAIMS.md` that was dropped without explanation, and whether the
   identifier map is complete.
4. **Figures.** I re-ran the figure script into a scratch copy and compared the output with the captions and the text.
5. **Framing.** I checked the provisional labels, any novelty claims against `NOTES.md` and
   `research/predictive_relevance/NOVELTY_AUDIT.md`, and the handling of pending analyses.
6. **Build.** I built the manuscript from a clean copy.

Two parts of the work were delegated to parallel sub-reviews: empirical number tracing, and simulation numbers plus
figures. Their full tables are appended at the end of this report. I re-verified the load-bearing findings myself:
- the A21 rerun-versus-confirmatory values;
- the A37 threshold table;
- the A41 plant summary;
- the A44 breakpoints;
- the G1 gate file.

**A note on the record's timing.** The record kept changing during the review. After the snapshot (07:42:55), the
record gained:
- the A33 results (`265ecd4`, 07:46);
- an A30 failure note (`d681d4b`, 07:53);
- an A41 addendum (`05b6454`, 07:55).

The snapshot is judged against the record as it stood when the snapshot was made. Later developments are listed
separately because the next revision must take them in.

## Overall verdict

Most numbers are faithful. Of the 121 traced statements:
- 98 match a committed output exactly or to stated rounding;
- about 20 match but are worded or selected in a way that changes emphasis;
- 4 are outright mismatches (the A38 denominator, the A22 power floor, the A32 timing range, the A44 count at the
  search limit).

Every cited source file is committed. The untracked uncompressed CSVs under `results_sim/` are byte-identical to their
committed `.csv.gz` copies.

The manuscript compiles cleanly. It reports most nulls with care: P2, A22, A23's J1 and J2, A25, A28, A31 and A34 are
all handled well.

The serious problems are elsewhere:
- **One critical problem.** The redesigned confirmatory test (A21) is reported in the main text with numbers from a
  post hoc bug-fix rerun. A theoretical reading is built on them that the confirmatory run does not support.
- **A cluster of major framing problems.** The abstract and introduction state the capacity explanation more strongly
  than the record allows. They omit the confirmatory null for the main hypothesis (A21's prior hypothesis) and the
  inconclusive pre-specified test of the variance budget (A29).
- **An undisclosed post-pilot addition.** The planting analysis (A41) relies on a reference that was added after a
  pilot result had been seen, and the manuscript does not say so.
- **A selectively stated post hoc regularity** in the A37 sample-size threshold.
- **A figure that plots the wrong rows** (the A37 figure).
- **A status taxonomy that merges** pre-specified and post hoc analyses.
- **Stale "pending" or "pilot only" text** that contradicts the manuscript's own later sections.

---

## Findings, most severe first

### C1 (critical). A21 is reported with post hoc rerun numbers, attributed to the pre-data gate, and given a directional reading the confirmatory run does not support

**Where.**
- Section 4.3, `sections/s4_horizons.tex` lines 106 to 117.
- `sections/s5_interpretation.tex` line 170.
- `sections/s8_discussion.tex` lines 8 to 10 ("inconclusive in the same direction").

**The problem.** A21 is the only analysis besides the registered study that the record treats as confirmatory. Its
first run is the confirmatory result. After that run, two decoder bugs were found (Notes 13 and 14) and everything was
rerun. The rerun changed the gate's false-positive rates. Because those rates set which decoder is selected, the
selected decoder changed from D1 to CAP. The main text reports only the rerun, and it does so in three ways.

1. **Gate numbers.** It says the gate, "run on 384 simulated sessions before any real A21 number", showed false rises
   in "87 to 99%" of datasets. Those are the rerun's numbers. The gate that actually ran before the real data gave
   0.69 to 0.99.
2. **Outcome numbers.** It gives H1 as a median slope of −0.0037 (24 of 74 mice, Holm p 1.0) and H2 as −0.0006 (55 of
   74, Holm 0.0008), without saying these are rerun values. The confirmatory run gave:
   - H1: median +0.0002, mean +0.008, 38 of 74 mice, Holm 0.91, mouse interval −0.0018 to +0.0208;
   - H2: median −0.0005, 52 of 74, Holm 0.002.
3. **A new reading.** It adds a directional interpretation: "the mouse-level interval, −0.0060 to −0.0016, lies below
   zero, so the prior's coding direction was if anything captured less at longer horizons, as Section [entry] would
   lead one to expect." This exists only in the rerun with the switched decoder. With the fixed D1 decoder the slope is
   −0.0004 (34 of 74). In the confirmatory run the median is positive and the interval spans zero.

The Discussion's "inconclusive in the same direction" inherits the error.

Appendix D (`appendices/_extracted/a21.tex` lines 8 to 10 and 73 to 77) does disclose the rerun and the first-run
values. The main text, the place readers will look, does not. The sentence linking the rerun interval to the theory
was added on 6 December at 04:30 (`6242acb`, "A21 H1 interval"), long after the outcome was known.

**Evidence.**
- `results_a21_pool/confirm.json` (committed `6ebd93c`, 2026-12-04 03:56). Selected metric D1; H1
  `mouse_median` 0.000156, `mouse_mean` 0.0081, `mouse_ci` [−0.0018, 0.0208], `n_predicted_sign` 38, `p_holm` 0.908.
  H2 median −0.00053, 52 of 74, Holm 0.002. Gate `max_fpr_cca_by_metric` D0 0.994, D1 0.688, D2 0.985, CAP 0.885.
- `results_a21_pool_fixed/confirm.json` (`c09f89a`, 2026-12-04 17:38). Selected metric CAP; H1 median −0.00367,
  interval [−0.00597, −0.00159], 24 of 74, Holm 1.0. Gate false-positive rates 0.865 to 0.994.
- `AMENDMENTS.md` lines 1424 to 1450 (A21 result note: gate 0.69 to 0.99; H1 +0.0002 with 38 of 74; H2 −0.0005 with
  52 of 74).

**Suggested fix.**
- In the main text, report the confirmatory run first: gate 0.69 to 0.99, D1 selected, H1 +0.0002 (38 of 74, Holm
  0.91), H2 −0.0005 (52 of 74, Holm 0.002).
- Then say that a post hoc rerun after two bug fixes changed no reading, and give its values as such.
- Remove the "lies below zero … as Section [entry] would lead one to expect" sentence, or move it to the appendix,
  labelled as a post hoc observation from the rerun with a different selected decoder.
- Change the Discussion's "in the same direction" to "inconclusive (capped by its gate)".

### M1 (major). A41's planted-direction reference was added after a pilot result had been seen, the manuscript does not say so, and its null rate is not reported

**Where.**
- Abstract ("although its own direction revealed it at the prior's size").
- `s5_interpretation.tex` lines 112 to 114 and the Figure 7 caption.
- `s8_discussion.tex` line 13.
- `s6_simulation.tex` line 96 ("supplementary searches and regularities found afterwards are labelled post hoc").

**The problem.** The planting analysis (A41) uses a privileged reference: decoding the planted latent from its own
planted direction (`oracle_dir`). This reference was added after the pilot had been seen. The record states that by
then two sessions at share 0 and one session-plant at 1% had been inspected, and that the 30 s subspace's decoded
score at 1% was far below the null. The manuscript presents the reference as part of the design. It carries weight in
the abstract and Discussion: the claim that "the decoder, window and null are adequate … the predictive subspace is
the bottleneck" rests on it. The text reports the 30 s subspace's share-0 calibration (3 of 48 plants, 6%) but not the
reference's own share-0 false-positive rate, which is 10.4% (5 of 48).

The same paragraph says the fast code path was "verified to be bitwise identical to the registered fit". The
verification file covers one planted session (`a4000c2f`), while 134 of 432 cells used the fast path. Its timing is
disclosed correctly: the switch was made after interim results up to 1% had been seen.

**Evidence.**
- `METHODS_STUDY.md` lines 686 to 689, the A41 implementation decision "*After the pilot* (seen: …) a privileged
  reference was added". It was committed in `2c9609c` (04:38), before the main A41 run at `e7738c4` (06:21).
- `results_sim/a41/plant_summary.csv`, share 0 row: `oracle_dir_share_all` 0.104 against `rrr_30s_share_all` 0.0625.
- `results_sim/a41/verify_fast.json`: one session.
- `METHODS_STUDY.md` lines 1186 to 1196: the fast path started at 05:47 and was used for 134 cells.
- The record's own post-snapshot addendum (`05b6454`, 07:55) now states both qualifications.

**Suggested fix.**
- State that the planted-direction reference was added after the pilot had been seen.
- Report its share-0 false-positive rate (10.4%) next to the 30 s subspace's 6%.
- Say that the fast path was verified on one session.
- Amend the Section 6 sentence about post hoc labelling, or label this reference there.

### M2 (major). The abstract and introduction state the capacity explanation more strongly than the record supports

**Where.**
- Abstract, final sentence: "here that allocation suffices to explain the null".
- Abstract: "a variance-ranked objective would not select it even if it were represented".
- Introduction (`s1_intro.tex` lines 69 to 72): "*Established by post hoc analyses* … a planted prior-like latent
  shows that the registered subspace would have missed a represented prior of the recorded size".
- Section 7, line 12: the prior "loses at every horizon".

**The problem.** Three parts of the record limit what the capacity account can claim.

1. **The pre-specified quantitative test of the variance budget failed to support it.** That test is A29, which asks
   whether the budget margin predicts recovery across rank and horizon. Stage 1 was inconclusive (Spearman 0.12,
   interval −0.21 to 0.46). Stage 2 was inconclusive for both targets. The registered margin also predicted 8 false
   entries for the prior. Section 5.1 reports this candidly ("the variance budget remains a heuristic"), but the
   abstract and introduction do not mention it.
2. **The planting does not isolate temporal prediction.** At every planted share, the 0.5 s subspace and PCA detect
   the plant about as often as the 30 s subspace. At 1% the fractions of plants above the null are 0.73, 0.67 and 0.60.
   The planting therefore supports variance ranking in general, not the horizon-specific allocation of a temporal
   prediction objective. Yet the abstract's last sentence attributes the null to "a temporal prediction objective".
   Section 5.1 mentions the "no consistent advantage" observation; the abstract does not.
3. **The plants used random loadings**, which Section 5.1 itself names as a limit. "Would have missed a represented
   prior" is therefore stronger than "is consistent with", the pre-specified reading.

Calling post hoc results "Established" in the contributions paragraph also conflicts with the record's own status
vocabulary. `CLAIMS.md` claim 4 reads "Supported as a property of this estimator on these data".

**Evidence.**
- `AMENDMENTS.md`: A29 stage-1 note (line 2404) and stage-2 note (lines 3137 to 3197).
- `results/a29/stage1.csv`, `results/a29/stage2.json`, `stage2_corrected.json`.
- `results_sim/a41/plant_summary.csv`: shares 0.005 to 0.02, columns `rrr_30s_*`, `rrr_0.5s_*`, `pca_*`.
- `METHODS_STUDY.md`: A41 consistency rule ("quantitatively consistent").
- `CLAIMS.md` line 32 (claim 4).
- The record's own addendum `05b6454`: "It does not say that the horizon-specific (temporal-prediction) allocation
  explains the P2 null, as opposed to variance ranking in general."

**Suggested fix.**
- Replace "suffices to explain" with the pre-specified wording ("is quantitatively consistent with").
- Add a clause that the budget's pre-specified quantitative test (A29) was inconclusive.
- Say that the planting implicates variance ranking in general: the 0.5 s subspace and PCA behave alike.
- Relabel "Established by post hoc analyses" as "Supported by post hoc analyses, as properties of this estimator on
  these data".

### M3 (major). The abstract reports the confirmatory replication's positive result but not its null for the main hypothesis

**Where.** Abstract; also the introduction's contributions paragraph.

**The problem.** The abstract says the fall in current-stimulus content was "confirmed on 74 further mice", which is
A21's H2. It does not say that the same confirmatory test of the study's main hypothesis was inconclusive. That
hypothesis is H1, that long horizons carry more of the prior; together with H3 it was capped by a gate that failed
before any real data were seen. The gate also showed that a six-trial stimulus memory alone produces false "rising
prior" readings in most datasets.

The negative confirmatory outcome is as informative as the positive one, and arguably more central. Only the positive
one appears in the abstract. A29 is also absent from the abstract (see M2).

**Evidence.** `AMENDMENTS.md` lines 1424 to 1450; `results_a21_pool/confirm.json`; `CLAIMS.md` claim 3 ("inconclusive,
capped by its gate (A21)").

**Suggested fix.** Add to the abstract: "… confirmed on 74 further mice, where a redesigned test of the prior was
inconclusive because its pre-registered gate showed that stimulus memory alone mimics a rising prior."

### M4 (major). The A37 sample-size threshold regularity is post hoc, its stated range omits settings that contradict it, and the Discussion drops the post hoc label

**Where.**
- `s6_simulation.tex` lines 170 to 179.
- `s8_discussion.tex` line 21 ("a latent the optimum does include needed of the order of 2p divided by its eigenvalue
  samples to be estimated").
- Appendix A, A37 row.

**The problem.** The manuscript describes a regularity fitted after the results were seen. The sample size at which
median recovery crosses 0.5 satisfies

$$N^\ast \approx \frac{2p}{\mu_z},$$

where $p$ is the number of units and $\mu_z$ is the relevant latent's population eigenvalue. The manuscript says the
constant is 1.7 to 2.1 across "ten settings". The record's note goes further and claims this range holds "across every
sweep setting in which the population optimum recovers z".

The committed threshold table contradicts that claim. In two settings where the optimum does recover the latent, the
constant is well outside the range: 3.30 at ratio 0.67 with rank 2, and 3.03 at ratio 0.67 with rank 4. With strong
ridge the constant is 0.96. The note mentions the ridge case but not the other two; the manuscript mentions none of
them.

The Discussion then states the regularity as a finding, with no post hoc label. Section 6 also uses it to extrapolate
to the recordings: about $2\times 10^4$ bins needed against about 8,000 available.

**Evidence.** `results_sim/a37/table_a37_threshold.csv` (`9d70371`): rows with finite N* and opt = 1 have constants
1.72 to 2.13 at ratios 0.01 to 0.1, but 3.30 and 3.03 at ratio 0.67 (k = 2, 4) and 0.96 at `lam_frac` = 1.
`METHODS_STUDY.md` lines 1064 to 1074 and 1093 ("fitted post hoc across 10 settings").

**Suggested fix.**
- State the full range, or name the excluded settings and the reason for excluding them (for example, the small-N
  window effect at ratio 0.67).
- Restore the post hoc label in Section 8.
- Correct the record's note, which says "every sweep setting".

### M5 (major). The A37 figure plots rows from the ridge sweep, so its curves do not show the configuration the caption describes

**Where.** Figure `mfig_a37.pdf` (Figure 9, Section 6); `scripts/make_figures.py`, A37 function.

**The problem.** Panel a selects rows with `kind == "base"`, `centering == "pooled"` and `m == 1`. In
`results_sim/a37/summary.csv` the "base" rows also include the ridge-penalty sweep (`lam_frac` 1e-4, 1e-2 and 1). Each
sample size therefore has four rows, so the lines zig-zag and the interquartile band mixes configurations. For case 4
at N = 250 and 500, the extra rows give 0.54 and 0.68, against 0.29 and 0.48 for the base configuration. Panel b has
the same problem.

The jumps are visible in both the committed PDF and a fresh regeneration. The caption implies a single base
configuration ("one trajectory, joint centring", four designated cases).

**Evidence.** Regenerated into `/private/tmp/claude-501/s/721220577614/scratchpad/review_repro/figs/figures/`; details
in the appended simulation table, Figures section.

**Suggested fix.** Add `& (s.lam_frac == 0.001) & (s.p == 60) & (s.tau_z == 20)` to both panels' filters and
regenerate.

### M6 (major). The status taxonomy merges pre-specified and post hoc analyses, and blanket statements overstate how much was fixed in advance

**Where.**
- Appendix A (`a_idmap.tex` lines 7 to 9, the "Expl." category).
- Appendix G, Table `tab:amend3` caption: "All are exploratory; each was written down before its own outcome was
  computed".
- Appendix F (`f_simulations.tex` line 46): "implementation decisions recorded before each run".
- `s6_simulation.tex` line 96.
- `s8_discussion.tex` lines 51 to 52.

**The problem.** The identifier map has a single status, "Expl.", defined as "pre-specified but exploratory *or* post
hoc". That puts in one category:
- A12 to A15, pre-registered pilots;
- A16 to A20, labelled post hoc in the record;
- A22 to A44, pre-specified exploratory, which the record originally called "confirmatory on the A21 pool" and later
  corrected.

So the map cannot show the distinction the review is meant to verify. The blanket statements are also contradicted by
the record. Several components were decided after some output had been seen:
- the G1 tenfold diagnostic;
- the A38 widening of the demonstration search;
- A41's planted-direction reference and its fast path;
- A42's matched-history secondary comparison;
- A43's reduction from 20 to 10 draws, and its leave-one-out on 5 of 10 environments, after a smoke test had been
  seen;
- A31's restriction to 8 sequences;
- A29 stage 2's corrected margin. This one was post hoc, although written before the stage-2 outputs were read.

Several of these are labelled in the main text. The appendix captions say none of them exist.

The Discussion also says the simulation study "was specified … before its results were seen". In fact the A36 to A43
specification (`f7ddbc7`, 03:44) was written after the A35 pilot's results had been committed (`62b80fb`, 03:22).

**Evidence.**
- `AMENDMENTS.md` status table, lines 41 to 65.
- `METHODS_STUDY.md` lines 470 to 480 (G1), 1095 to 1105 (A38), 686 to 689 and 1186 to 1196 (A41), 1197 to 1200
  (A42), 716 to 718 (A43).
- `AMENDMENTS.md` lines 3054 to 3070 (A31) and 3102 (A29 stage 2).
- `CLAIMS.md`, Provenance section.

**Suggested fix.**
- Give the map four statuses: Registered; Confirmatory on fresh data; Pre-specified exploratory; Post hoc. Add a
  marker for components decided after output was seen.
- Reword the three blanket sentences to name the exceptions.

### M7 (major). The abstract implies that a nuisance measurement was tested in finite samples, but it was only tested in the population

**Where.** Abstract: "whitening, multi-horizon prediction and other unsupervised modifications gave no gain that
survived finite samples, whereas a near-perfect nuisance measurement or labels did".

**The problem.** A40 ran no proxy-residualisation method in finite samples. Its finite-sample file contains only plain
RRR, innovations, differences, label-supervised and label-only fits. The proxy gains (boundary −1.41 at correlation
0.9, −3.33 at 0.99) are population results. Section 7 states this correctly; the abstract does not.

**Evidence.** `results_sim/a40/summary_finite.csv` and `finite_mt.csv` (`2c9609c`): the methods listed contain no
proxy variant. Also the `METHODS_STUDY.md` A40 note.

**Suggested fix.** "… whereas, in the population, a near-perfect nuisance measurement helped, and labels helped also
in finite samples."

### M8 (major). Text describing completed work as pending or pilot-only contradicts the manuscript's own later sections

**Where.**
- `s1_intro.tex` lines 75 to 76: "*Ongoing:* a controlled simulation study … of which only a pilot has results at the
  time of writing".
- `s9_conclusion.tex` lines 13 to 15: "with a two-latent simulation pilot. Whether they hold for … nonstationary
  nuisance … is the subject of work in progress". A39 already covers nonstationary nuisance.
- `s8_discussion.tex` lines 55 to 58: Future work lists "the simulation study's pending parts" and presents the
  planting analysis (A41) as future work, although both are reported in Sections 5 and 6.
- `s7_implications.tex` lines 5 to 6: "once the simulation study is complete".
- Appendix G table: A29 stage 2, A31 and A36 to A43 marked "pending".
- `s5_interpretation.tex` line 242: A31 described as "up to 80 donors", left over from the pending box. The actual
  median is 79 donors per pair, range 2 to 91.

**The problem.** The commit message says "methods study complete" and the abstract reports A36 to A43. Yet the
Introduction, Conclusion, Future work and Chronology still describe that work as unfinished. A reader of the
Conclusion would underrate the evidence base. A reader of the Chronology would think A31 had no result.

**Evidence.** `NOTES.md` section (e) records each of these as incorporated by 07:45. Result notes: `METHODS_STUDY.md`
lines 905 to 1406; `AMENDMENTS.md` lines 3043 and 3137.

**Suggested fix.** Update these passages and the Appendix G table. Keep "pending" only for A30 and A33. A33 has since
been completed (see "Record developments" below).

---

### Minor findings

**m1. "5 to 8 times" mixes measurement units.** Location: abstract, `s5` line 111, `s6` line 322, `s8` line 13. The
pre-specified like-for-like comparison is the planted latent's budget variance (1.55%) against the real prior's
(0.19%), about 8 times. The lower figure, about 5, divides the planted *share* (1%) by the budget figure (0.21%),
which is measured differently. The A41 figure also places the 0.19 to 0.21% band on the planted-share axis, although
0.19% is in budget units: about 1.5 times the planted share, so in share units the prior would sit near 0.13%.
Evidence: `results_sim/a41/summary.json`, `plant_summary.csv` (`median_V_planted_share`); `METHODS_STUDY.md` lines
672 to 678. Fix: say "about 8 times in like-for-like units", and convert the band.

**m2. "About 90% a linear memory of the last few stimuli" is generous.** Location: abstract. The 10% residual is after
regression on seven memories with time constants of 1 to 64 trials, which is not "the last few stimuli". The last 5 and
10 sides explain 81% and 86%; a 4-trial memory explains about 87% (squared correlation 0.93). Evidence:
`results_task_kernel/identifiability.json`, `results/a19/prior_history.json`. Fix: "about 90% a combination of linear
memories of past stimuli (about 80 to 87% from the last few)".

**m3. "Pooling helped only when observation coordinates were aligned" is too strong.** Location: abstract, `s7` line
30, `s8` line 22. With loadings rotated 30 degrees, most of the gain survived: shared head −0.63 to −0.67, normalised
pooling −0.29 to −0.35 at 10 environments, with held-out environments matching training. Only 60 degrees failed.
Section 6 itself says most of the gain survived at 30 degrees. Evidence: `results_sim/a43/boundaries.csv`. Fix: "only
when loadings were aligned or modestly misaligned (30 degrees)".

**m4. A38 details.**
- At `s6` line 203, "152 to 213 conditions of 800" is wrong: 152, 157 and 176 are out of 1,600, and only 213 (separate
  subspaces) is out of 800. As written, the rate for the joint methods is doubled.
- The first, pre-declared demonstration search found no case. Only the widened search's 84 of 181,170 is reported.
- "Recovered … down to $10^{-6}$" holds only for relevant time constants of 20 and above; at a time constant of 5 the
  boundary is $10^{-4.16}$.
- The finite-sample agreement range omits h = 16 (92%).

Evidence: `results_sim/a38/population.csv.gz`, `boundaries.csv`, `finite_sample.csv.gz`; `METHODS_STUDY.md` lines
1116 to 1120 and 1095 to 1101.

**m5. A35 near-boundary agreement is quoted for orthogonal loadings only.** At cosine 0.5 the RRR agreement is 0.44
and 0.22 (at T = 20,000 and 5,000), and the sentence just before quotes cosine-0.5 overall agreement. Evidence:
`results/a35/cells.csv`, recomputed.

**m6. A37's raw-versus-effective sample size comparison omits case 4**, which favoured the effective sample size by 6%.
Evidence: `results_sim/a37/logistic.json`; the `METHODS_STUDY.md` A37 note.

**m7. A42 wording.**
- "Relative recovery above 1" holds for linear data only; for square-root-Poisson data it is 0.89.
- "Contained the relevant latent's direction in at most 1 of 3 seeds": strictly, 0 of 3 seeds were recovered (0.25,
  just above chance at 0.21).
- The matched-history secondary was added after the 15-epoch pilot's output had been *seen*; "after the pilot" should
  say so.

Evidence: `results_sim/a42/runs.csv`; `METHODS_STUDY.md` lines 1197 to 1200.

**m8. A43.**
- The reduction from 20 to 10 environment draws, and leave-one-out on the first 5 of 10 environments, were decided
  after a smoke-test result had been seen. Neither is disclosed.
- The note's gains differ from the committed `boundaries.csv` by up to 0.04, which is within the stated grid
  resolution.
- The note's drift comparison (−0.70 against −0.69) does not reproduce; the committed values are −0.85 and −0.80. The
  manuscript says only that drift "changed little", which still holds.

Evidence: `METHODS_STUDY.md` lines 714 to 718; `results_sim/a43/boundaries.csv`.

**m9. Empirical wording and selection issues** (details in the empirical table, rows 13, 26, 34, 45, 51, 56, 62, 63
and 71).
- "67 s, or 12.2 trials" again treats the per-bin and per-trial timescales as equivalent, which Note 8 had corrected.
- A22 power is "0.01 to 0.36" but should be 0.00 to 0.36, because K4's power is 0.000.
- A32's rest period is said to start "1 to 2 min after the task"; the range is 0.7 to 13.3 min (median 1.2).
  Appendix E is right.
- A44 has "five [breakpoints] at the search limit". There are 3 at −10 min and 2 at −8.5 and −8.0;
  `results/a44/sessions.csv` confirms this.
- For A25, Appendix E gives only the favourable "3 of 5" count. The script's count is 1 of 5; the two differ by ties.
- A29 stage 2: the corrected margin *formally met* the "predicts" criterion for the prior. The manuscript calls it a
  "formally positive correlation" that "rested entirely" on double-censored sessions, but the note says that of the
  within-3 agreements, not of the correlation. The formal pass should be stated before it is discounted.
- A29 stage 1: the methods-theory review found that excluding the 6 floored sessions gives a Spearman correlation of
  −0.01. This is not mentioned. Source: `research/predictive_relevance/MATHEMATICAL_FRAMEWORK.md` line 385.
- A24's swap-corrected J0 (+0.005, 8 of 12) is given without its p of 0.043.
- A26's "halved" refers to the pseudo-corrected median. The mean rank fell by about 30% (0.093 to 0.065).
- The full-population reference (0.108) is a session median, set beside subspace *mouse means*. The figure caption
  says so, but the comparison is not like for like (the mouse mean is 0.159).

**m10. Figure provenance.**
- The 12 `rfig_*` and `fig5_*` files are byte-identical to `report_archive/2026-12-06_pre_rewrite/figures/`. They are
  built by the archived report's script, not by `manuscript/scripts/make_figures.py`, so the Code-availability
  sentence is wrong for 12 of 22 figures.
- `make_figures.py` reads the working tree of the main checkout (`PNS_REPO`), not a pinned commit.
- The `mfig_history_controls` panel c values are hard-coded. They match the A28 note, and the caption discloses this,
  but they should be read from `results_a28/summary.json`, which contains them.

**m11. Record-keeping inconsistencies that weaken timing evidence.**
- G1's tenfold diagnostic is called "pre-declared" in commit `c9fbd77`'s message, the A36 result note
  (`METHODS_STUDY.md` line 908) and the `sim_gates.py` docstring. The amendment (lines 474 to 479) says it was added
  after the failure. The manuscript correctly follows the amendment; the record should be reconciled.
- Several note headers give times later than their commits:
  - the A44 note says "~04:30", but its results were committed at 04:04:58 (`9b7108f`);
  - the A29 corrected-margin specification says "~07:20", but was committed at 07:03:50 (`0f66319`);
  - `NOVELTY_AUDIT.md` says "Written 2026-12-07", but was committed 2026-12-06 04:50 (`d25ce5d`).

  Git commit times are the authoritative evidence; the headers should be corrected.
- `CLAIMS.md` was last changed at `2b2b542` (5 December 22:43). It is stale on:
  - claim 4 (A29 stage 2);
  - claim 8c (A31: the A31 note says the claim "stays … the post hoc lean is recorded", but the file was not edited,
    and it still says the mouse-specific part looks drift-related, which A31 contradicts);
  - claim 8d (A34 tested the nonstationary and lapse states it lists as untested).

  The manuscript cites `CLAIMS.md` as the claim-to-evidence matrix.

**m12. Novelty: no explicit claims, but some results are presented as findings without credit to existing work.** The
manuscript makes no explicit novelty claim. Section 2.7 explicitly disclaims one for the reliability-weighted
eigenvalue, consistent with `NOTES.md`. However, several results are presented as findings without saying that
`NOVELTY_AUDIT.md` rates them "Established":
- the A37 sentence "More data made the representation worse … because the estimate converged to an objective that
  ignores it" (audit claim 4: consistency under misspecification, order-reduction bias);
- A42's "the most informative observation … matching the objective value does not imply matching the representation"
  (audit claim 5: Robinson et al. 2021, Tschannen et al. 2020).

The closest formal precedents that `NOTES.md` flags are not cited: Misra et al. 2024, Efroni et al. 2022, Xue et al.
2023, Robinson et al. 2021, and Paul 2007 for the N* threshold. Fix: add a sentence of credit at each place.

**m13. Provisional labelling.** The abstract, Introduction and Sections 6 to 9 carry a provisional marker. Sections 2
to 5 and the appendices do not, although Section 5 contains results incorporated within the previous three hours
(A29 stage 2, A31, A41, A44). The global notice covers only "sections marked". Fix: mark Section 5, or reword the
notice.

**m14. A dropped limitation from the archived report.** The archive's Discussion said that slow feature analysis and
dynamical components analysis were not run as empirical baselines. The manuscript discusses both as theory (Section
2.7), but no longer says they were not applied to the data. Nothing else of substance in the archived report's
abstract, discussion or limitations, or in `CLAIMS.md`, was found to be dropped. The A14, A18 part B, A19 and A20
material, claim 7 (120 of 161) and claim 8a (27%) are all in the appendices.

---

## Status check for the analyses the review was asked to examine

The table gives specification and result commit times from `git log --date=iso` on `redesign-a21`.

| Analysis | Record status | When decided relative to output | What the manuscript says | Verdict |
|---|---|---|---|---|
| A37 sample-size threshold regularity | Post hoc, "after seeing the results" | In the result note, `9d70371` 05:30 | "post hoc regularity" in Section 6 and the map; unlabelled in Section 8; range selective | Partly faithful (M4) |
| A38 widened search | First search pre-declared (core decisions, `c9fbd77` 04:04); widened after the first search returned nothing (amendment "05:55", `0735025` 05:54) | After some A38 output | "widened after the specified grid had been seen and therefore exploratory" | Faithful in substance; the null first search is not reported (m4) |
| G1 gate diagnostic | Added after the primary Monte Carlo check failed (4.1% against 3%) | After the failure, `c9fbd77` 04:04 | Correctly "added after the first run had failed; both results are recorded" | Faithful; the record contradicts itself (m11) |
| A41 fast fit path | Decided mid-run at 05:47, after interim results up to 1% had been seen; verified on one session | After interim output | Disclosed; "verified bitwise identical" | Mostly faithful; verification scope overstated (M1) |
| A41 planted-direction reference | Added after the pilot output had been seen (`2c9609c` 04:38) | After pilot output | Presented as part of the design, with no disclosure; relied on in the abstract | Not faithful (M1) |
| A42 matched-history reading | Added after the 15-epoch pilot had been seen | After pilot output | "secondary comparison added after the pilot" | Faithful; should say the output had been seen (m7) |
| A29 stage 2 corrected margin | Post hoc secondary, committed `0f66319` 07:03:50, before results `9e890cc` 07:33:46; motivated by the review's stage-1 recomputation (`a350869`) | Before the stage-2 outputs were read (self-attested) | "post hoc secondary, specified before any stage-2 output was read" | Faithful; the formal pass of the corrected margin is understated (m9) |
| A31 restriction to 8 sequences | Post hoc in the result note (`c1fa36e` 07:02); the primary 12-sequence test was pre-specified (`37740cc` 03:09) | After output | "Restricted post hoc …", primary reading "not detected" given first | Faithful |
| A44 | Specified `f7ddbc7` 03:44:03, after A32's results `62b80fb` 03:22:34; script `3cb7a21` 03:47; results `9b7108f` 04:04:58 | After A32's outcome, before A44's own | Called a "post hoc follow-up" in Section 5.4; its own "abrupt" rule reported; the change in A32's interpretation disclosed in Appendix G | Faithful; the map's "Expl." hides that it was designed in response to A32 (M6) |
| A21 | Confirmatory on fresh data (gate and pool `3e98426`, `6ebd93c`); bug-fix rerun post hoc (`c09f89a`) | Rerun after the confirmatory outcome | Main text gives rerun values as if confirmatory | Not faithful (C1) |
| A22, A23 | Originally recorded as "confirmatory on the A21 pool"; corrected to pre-specified exploratory (`CLAIMS.md` Provenance) | Before their own outcomes | "Expl."; A23 explicitly exploratory | Faithful |
| A36 to A43 | Specified `f7ddbc7` 03:44, after A35's results `62b80fb` 03:22 | Each before its own run, after the A35 pilot | "specified … before its results were seen" | Slightly overstated (M6) |

## Selective-reporting check

| Result | Prominence in the manuscript | Verdict |
|---|---|---|
| P2 failure | Abstract, introduction, Table 1, Section 4.2, Discussion | Reported prominently |
| A21 H1 and H3 inconclusive (capped) | Section 4.3 (with rerun numbers); absent from the abstract | Under-reported (C1, M3) |
| A23 J1 powerless, J2 failed its gate | Section 5.2: "J1 and J2 were inconclusive", with the gate numbers; `CLAIMS.md` claims 9 and 10 | Adequate |
| A29 stages 1 and 2 inconclusive | Section 5.1 in full, Figure 6, Appendix A; absent from the abstract and introduction | Under-reported at the top level (M2) |
| A31 not detected | Section 5.2, Appendix A; the primary result stated first | Adequate |
| A34 verdict empty | Section 5.3 ("empty in the strict sense"), Appendix A | Adequate |
| A28 "cannot distinguish" | Section 5.3, Figure 8, Appendix A | Adequate |
| A25 "mixed" | Section 5.4, Appendix E | Adequate; one favourable count (m9) |
| A22 K1 to K4 underpowered, K5 not supported | Section 5.2 | Adequate |
| A18 part B failed its gate | Appendix F only | Acceptable (an appendix-level method) |

**Identifier map completeness.** Every identifier from A1 to A44 appears, some grouped (A3 to A4, A6 to A8, A9 to
A10), along with P1 to P3, P1h, D1 to D10 and Notes 1 to 15. The descriptions of A1 to A11 match the `AMENDMENTS.md`
table (lines 28 to 38 and 109 to 118). The map is complete but its status column is too coarse (M6).

## Pending analyses

At the snapshot time, A30 and A33 were correctly boxed as pending in Section 5 and Appendix E, and neither is used as
a finding. A30's outputs existed only as untracked files (`results_a30/`), so "pending" was correct.

## Build

I copied `manuscript/` to `/private/tmp/claude-501/s/721220577614/scratchpad/review_repro/build/` and ran
`latexmk -pdf` there. It ran pdflatex, then bibtex, then pdflatex again, finishing with exit code 0 and a 67-page PDF.
The log has:
- no undefined references or citations;
- no LaTeX warnings;
- 0 bibtex warnings;
- 1 overfull hbox.

All 22 figure files were present, so no "figure not yet available" placeholder was triggered. The committed `main.pdf`
was committed together with the sources in `ada6c1b`.

## Record developments after the snapshot (to incorporate, not errors in the snapshot)

- **A33 results** (`265ecd4`, 07:46:20). The session-time mode reproduces in the original sorting (median correlation
  0.976). The amplitude-stable concentration does *not* reproduce. This bears directly on the manuscript's repeated
  statement that "A25 leans towards a recording contribution": Sections 5.4 and 8, `NOTES.md` and `CLAIMS.md` claim 5.
- **A30** (`d681d4b`, 07:53). The full version is invalid: squared covariates blow up on held-out folds. A post hoc
  no-squares version has been specified.
- **A41 addendum** (`05b6454`, 07:55). It records the 10.4% reference null rate and states that A41 does not isolate
  temporal prediction (see M1 and M2).

---

## Appendix 1: empirical number table (72 statements)

Produced by the empirical sub-review and spot-checked by me (rows 22 to 24 re-verified against both A21 JSON files).
Source file: `/private/tmp/claude-501/s/721220577614/scratchpad/review_repro/empirical_numbers.md`.

Snapshot: review_ada6c1b/manuscript (commit ada6c1b, 2026-12-06 07:42:55). Record repo on branch redesign-a21.
"R" = /Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces. Scratch scripts in
review_repro/emp/ (t1.py recomputes Table 1 counts and content means, t2.py elapsed-time R2; others run inline).
Every source below is git-tracked in R unless noted. Commit ids are the last commit touching the source file.

| # | Manuscript location | Statement / value | Source (commit) | Recomputed / quoted value | Verdict | Comment |
|---|---|---|---|---|---|---|
| 1 | s0 abstract; s3:24 | 16 sessions, 13 mice | results/gate/summary.json; results/a17/budget.json (1a32b05 / A17 commits) | n_sessions 16, n_mice 13 | match | |
| 2 | s0; s4:32; Tab 1 | P2 Holm p = 0.89 | results/stats/d5/primary.csv (1a32b05) | p_holm 0.8918 | match | |
| 3 | Tab 1 P1 raw | +12.7 [10.2,15.1], +3.6 [2.2,4.9], Holm 0.0026, 11/13 | primary.csv; results/robustness/d5.csv | 12.68 [10.16,15.12]; 3.59 [2.17,4.92]; 0.00256; 11 | match | recomputed 11 mice from geometry_sessions.csv |
| 4 | Tab 1 P1 residual | +11.4 [8.9,13.9], +2.1 [0.7,3.3], 0.013, 10/13 | results_residual/stats/d5/primary.csv | 11.39 [8.89,13.89]; 2.06 [0.74,3.33]; 0.0134; 10 | match | |
| 5 | Tab 1 P2 raw | -0.099 [-0.218,+0.002], 4/13 | primary.csv; robustness/d5.csv | -0.0986 [-0.2179, 0.0017]; 4 | match | |
| 6 | Tab 1 P2 residual | -0.093 [-0.154,-0.038], 0.996, 3/13 | results_residual primary.csv + robustness | -0.0927 [-0.154,-0.038]; 0.996; 3 | match | naive recompute from session_scores gives 2/13 and -0.092; the committed robustness file says 3, so source matches |
| 7 | Tab 1 P3 raw/resid | +0.061 [0.028,0.094] 0.0061 10/13; +0.063 [0.032,0.097] 0.0051 11/13 | primary.csv (both); robustness/d5.csv (both) | 0.0613, 0.0061, 10; 0.0632, 0.0051, 11 | match | naive recompute swaps the counts (11 raw, 10 resid); committed robustness CSVs agree with manuscript |
| 8 | s4:43-44 | split-half angles 58.9, 68.0, 71.6; chance 67.9 | results/stats/d5/geometry_sessions.csv; RESULTS.md | 58.9, 68.0, 71.6 (mouse means, t1.py) | match | |
| 9 | s4:48 | nesting index 92% | results/stats/d5/secondary.csv | 0.920 | match | |
| 10 | s4:52-53 | current-side AUC 0.218 at 0.5 s, 0.144-0.161 longer, random 0.218, PCA 0.240 | session_scores.csv (t1.py) | 0.218; 0.161/0.144/0.158; 0.218; 0.240 | match | |
| 11 | s4:54 | P3 fails at d=3 (Holm 0.11) | results/stats/d3/primary.csv | 0.1099 | match | |
| 12 | s4:57-60 | P2 median -0.041; prior 0.054, -0.046, PCA 0.013 | primary.csv; session_scores.csv | -0.0414; 0.054, -0.046, 0.013 | match | |
| 13 | s4:60; s3:93 | full-population score 0.108 (session median) | RESULTS.md l.877/908 (A16 post hoc reference) | 0.108 | match | compared against subspace mouse means (mixed summaries; mouse mean is 0.159). Labelled, but the contrast is not like for like |
| 14 | s4:61-63 | 80% power at rise 0.19 (mean-centred, 16% at no rise); 69% at 0.20 (median-centred) | results/a20/power_curve.csv; AMENDMENTS Note 12 | 0.8349 at 0.19, 0.1563 at 0; median-centred 69% at 0.20 per Note 12 | match | wording follows Note 12's correction |
| 15 | s4:65-66 | quadratic/cosine detrend P2 Holm 0.58 and 0.29 | RESULTS.md l.665 (A16) | 0.58, 0.29 | match | |
| 16 | s4:65 | Findling decoder median +0.001, 7/13 | RESULTS.md l.237/688 | 0.001, 7 of 13 | match | |
| 17 | s4:66 | in-fold refit change -0.212, 4/13 | results/a20/infold.json | mean -0.2122 | match | mouse count not re-derived |
| 18 | s4:71 | elapsed-time R2 0.84/0.82/0.80/0.64 | session_scores.csv (t2.py) | mouse means 0.841, 0.821, 0.800, 0.641 | match | |
| 19 | s4:73 | median correlation with time 0.96 | RESULTS.md l.299 | 0.96 | match | |
| 20 | s4:78-80 | long-lag raw p 0.95, 0.85; prior -0.057, -0.002, -0.056 at 1/2/4 min; R2 ~0.84 | results/a20/longlag_roots.json; RESULTS.md l.1117-1127 | p 0.9529, 0.8473; -0.057, -0.002, -0.056; 0.842 | match | |
| 21 | s4:80 | cosine copy flat 0.03-0.05 | RESULTS.md l.783-791 | 0.031-0.051 | match | |
| 22 | s4:106-107 | A21 gate (run "before any real A21 number") false positives 87-99% | results_a21_sim_fixed/gate.json (c09f89a, post hoc bug-fix rerun, after the confirmatory pool) | 0.865-0.994 in the rerun; the pre-data gate (3e98426) gave 0.69-0.99 | mismatch (timing) | Numbers are from the post hoc rerun but attributed to the gate run before real data. Appendix D discloses this; the main text does not |
| 23 | s4:113-115 | H2 median -0.0006, 55/74, Holm 0.0008, seq. interval -0.0009 to -0.0001 | results_a21_pool_fixed/confirm.json (c09f89a) | -0.00057, 55, 0.00081, [-0.00094,-0.00014] | match to rerun | Confirmatory first run (6ebd93c): -0.0005, 52/74, Holm 0.002. Main text gives only rerun values, unlabelled |
| 24 | s4:115-116 | H1 (selected decoder) -0.0037, 24/74, Holm 1.0, mouse interval -0.0060 to -0.0016 "lies below zero" | confirm.json (rerun, CAP selected) | -0.00367, 24, 1.0, [-0.00597,-0.00159] | match to rerun; framing issue | Confirmatory run: D1 selected, H1 +0.0002, 38/74, Holm 0.91. The fixed D1 gives -0.0004 (34/74). The "below zero, as Sec. entry would expect" reading rests on the post hoc rerun with the selected decoder switched from D1 to CAP |
| 25 | s5:17-18 | squared autocorrelation 0.99, 0.88, 0.59, 0.27, ~0.01 | RESULTS.md l.783-789 (A17) | 0.99, 0.88, 0.59, 0.27, 0.01 | match | |
| 26 | s5:18-19 | integrated timescale "67 s, or 12.2 trials" | results/a17/timescales.json; AMENDMENTS Note 8 (l.1043) | 67 s per bin (16.9 trials at median interval); 12.2 trials on the trial sequence | minor wording | Note 8 says text mixing the two bases was corrected; "or" reintroduces the equivalence. Note 11 (l.1270) says that with the mean interval 67 s is about 13 trials |
| 27 | s5:22-23; s0 | slow 22.6%, trial-locked 8.6%, prior 0.20% | results/a17/budget.json | 0.2261, 0.0860, 0.00197 (trial windows) | match | per-bin prior share is 0.09% (prior_bin_corr). The abstract's "0.2% of activity variance" uses the trial-window measure |
| 28 | s5:28-30 | autocorrelation at 30 s 0.77; share 0.21%; reached lambda_5 in 3/16, 0.26 median | AMENDMENTS l.527; RESULTS.md l.841-845 | 0.77; 0.21%; 3 of 16; 0.26 | match | |
| 29 | s5:49-52 | A18: 41% [31,50]; P2-contrast +0.050, 13/16; drift: -0.006, 8/16; full 0.167, 16/16 | RESULTS.md l.897-930; results/a18/audit_checks.json | 0.41 [0.31,0.50]; +0.050; nodrift p2_change 13; lowrank_x1 rrr_60 -0.006, 8; full 0.167, 16 | match | |
| 30 | s5:57 | profile match 6 and 5 of 8 (no prior) vs 6 of 8 | RESULTS.md l.958-962 | 6/8, 5/8 vs 6/8 | match | |
| 31 | s5:62-63 | A29 st.1 Spearman 0.12 (-0.21 to 0.46); 0.10 demeaned; 176 cells | results/a29/stage1.csv (2d9a787); AMENDMENTS l.2404 | 0.1238 recomputed, n=176 | match | |
| 32 | s5:64 | 6 of 16 sessions with V <= 0 | stage1.csv | 6 of 16 | match | |
| 33 | s5:72-77 | A29 st.2: Spearman 0.21 (-0.08,0.56), 0.33 (-0.13,0.76); entries 2/16 and 5/16; predicted 10/16; false 8 and 5; errors 1-5 ranks | AMENDMENTS l.3137 note; results/a29/stage2.json (9e890cc) | as quoted | match | |
| 34 | s5:79-81 | decodability-term medians 0.065/0.081; overstated 2.5-2.7 nats; corrected: 3-15 ranks late, one missed; prior 0.35 (0.05-0.77) | stage2_corrected.json; note | 0.348 [0.053,0.771]; prior entries 7 and 10 late; stim 3-15 late, one missed | match, minor wording | "its formally positive correlation ... rested entirely on sessions in which both ranks were censored": the note says the within-3 agreements (not the correlation) were all double-censored |
| 35 | s5:107-113 | A41: null 3/48 (6%); 30 s detects in 0,0,1,6,11,15 at 0.05-2%; 1%; V/p 1.55%; own direction 12,15,16 | results_sim/a41/plant_summary.csv, summary.json (e7738c4) | 0.0625; units-majority x16 = 0,0,1,6,11,15; 0.01; 0.01551; oracle 0.75/0.9375/1.0 x16 = 12,15,16 | match | |
| 36 | s5:110-111; s0; s8:13 | prior 0.19% (recomp.), 0.21%; "factor of 5 to 8" | summary.json; METHODS_STUDY l.1219-1257 | 1.55/0.19 = 8.2 (primary, like for like); 1.55/0.21 = 7.4; 1/0.21 = 4.8 | match (range) | The low end (5) compares the planted share with the budget V (not like for like). The pre-specified primary comparison is about 8x |
| 37 | s5:116-117 | 6 vs 1 and 3 sessions at 0.5%; angle plateau ~35 deg, PCA 8 deg | METHODS_STUDY l.1233-1243 | 6 / PCA 1 / 0.5 s 3; 33-36; 8 | match | |
| 38 | s5:119 | fast path "verified to be bitwise identical" | results_sim/a41/verify_fast.json | max diffs 0.0 for one session (a4000c2f) only | partial | The verification covers one session. METHODS_STUDY says "fast path for 134 cells (verified identical)". Out of my scope (pre-spec); flagged for the parent |
| 39 | s5:153 | ideal prior corr 0.93 with m(4) | RESULTS.md l.1487 | 0.93 | match | |
| 40 | s5:154; s0 "about 90%" | 7 memories leave ~10% (tau 1-64) | results_task_kernel/identifiability.json; Note 15 | IBL 10% residual | match | The abstract's "about 90% a linear memory of the last few stimuli" conflates two things. 90% needs seven memories up to 64 trials; the last 5/10 sides give 81/86% (results/a19/prior_history.json). Slight upward rounding |
| 41 | s5:156-158 | 15 tasks: residual 2-11%; best tau 1.5-20 | identifiability.json; Note 15 | 2.2%-11%; 1.5-20 | match | |
| 42 | s5:165-166 | +0.078 [0.012,0.154], 12/16; 55-69%; 0.037, 0.171 | RESULTS.md l.907, 947, 1199-1200; audit_checks (neg_history_strong 12) | as quoted | match | |
| 43 | s5:168-169 | history-controlled 0.026 vs 0.170; recordings -0.061, 6/16 | RESULTS.md l.971-972, 1003 | as quoted | match | |
| 44 | s5:170 | A21 gate false positives 0.87-0.99 | results_a21_sim_fixed/gate.json | rerun 0.865-0.994; pre-data gate 0.69-0.99 | mismatch (timing) | Same issue as #22 |
| 45 | s5:199-203 | A22: K5 null rejection 74%; K1-K4 power 0.01-0.36; K5 7/12, Holm 0.93; power 0.54-0.99 | AMENDMENTS A22 gate/result notes; results_a22_gate/gate.json | 0.736; revised K1 0.009, K2 0.058, K3 0.363, K4 0.000; 7/12, 0.93; 0.54-0.99 | minor mismatch | K4 power is 0.000, so the range is 0.00-0.36, not 0.01-0.36 |
| 46 | s5:201-202 | planted prior "about seven times" left K1 at zero | report_archive/.../main.tex l.1451 | quoted from the archive | traced (archive only) | not re-derived from gate.json |
| 47 | s5:205-209 | stim mem 4 tr 0.021 (59/74); choice 2 tr 0.024 (62/74); prior 0.015 (57/74); 160/161; 0.94, 0.71 | AMENDMENTS A22 result note | as quoted | match | |
| 48 | s5:219-221 | A23 gate: J0 power 0.70/0.91; J1 0.01; J2 FP 0.78 | A23 gate and result notes; results_a23_gate/gate.json | 0.701; 0.91; 0.01; 0.777 | match | |
| 49 | s5:223 | J0 +0.097 (0.061-0.132), 11/12, Holm 0.002 | results_a24/summary.json (J0_a23); A23 note | 0.0967 [0.0598,0.1312], 11, Holm 0.0022 | match | |
| 50 | s5:225-229 | 38% of pairs, -0.014; 187 and 165 pairs; 0.036/0.033/0.037/0.032 | results_a24/summary.json; AMENDMENTS l.2025-2029; A23 note D1 | 0.379, -0.0136; 187, 165; as quoted | match | |
| 51 | s5:235-238 | swap rank -0.083, 3/12, p 0.98; centred +0.009 (p 0.37), +0.034 (p 0.023) | results_a24/summary.json; A24 note | -0.0833, 3, 0.980; centred as quoted | match | The secondary swap-corrected J0 (+0.005, 8/12, p 0.043) is given only as a size, without its p |
| 52 | s5:239-240; s8:41-43 | swap-corrected mouse median 0.0007 vs 0.023; seq mean 0.005; "about 3%" | results_a24/summary.json | 0.000728 / 0.0231 = 3.2%; 0.00513 | match | |
| 53 | s5:242 | A31 "up to 80 donors per pair drawn from 298 BWM sessions outside the pool" | A31 spec (37740cc), result note | actual median 79, range 2-91 | stale | Leftover from the pending text; contradicts the next paragraph and the result (max 91) |
| 54 | s5:246-251 | A31: -0.001 (8), p 0.51; no detrend +0.030 (p 0.099); A26 -0.015 (p 0.62); 8-seq +0.053 (7/8, p 0.008); A26 +0.017 (p 0.016); no detrend -0.004 | results_a31/summary.json (c1fa36e); A31 note | as quoted | match | |
| 55 | s5:284 | A24 wheel/RT: J0 +0.088, 11/12, p 0.0007; median 0.023 to 0.018 (23%) | results_a24/summary.json | 0.0880, 11, 0.00073; 0.0231 to 0.0178 (-23%) | match | |
| 56 | s5:287-290; s0 "roughly halved" | A26: 385 pairs; +0.065, 10/12, p 0.013; 0.021 to 0.010; 49 pairs | A26 result note; results_a26/summary.json | as quoted | match | "Halved" refers to the pseudo-corrected median. The mean rank fell 0.093 to 0.065 (about 30%) |
| 57 | s5:298-300 | A27: ratio 0.99; 1.5-5.8; at most 0.6%; 3-6 times | A27 note; results_a27_gate/gate.json | 0.99; 1.54-5.82; 0.006; as quoted | match | |
| 58 | s5:303-313 | A34: <=0.03; 0.74, 1.00; 0.21, 0.32; 1.03, 0.62; 2.4-7.8, 2.7-6.5; power 0.84-0.89 | A34 note; results_a34_gate/ (279b507) | as quoted | match | |
| 59 | s5:319, 323 | A28: power 0.09 and 0.02 at 5 and 2.5 min; no-detrend centred +0.055, p 0.015 | A28 note; results_a28/summary.json | H_short 0.088, 0.015; +0.055, 0.015 | match | 0.015 rounded to 0.02 |
| 60 | s5:360-365 | stable-unit R2 0.77 vs 0.83; MUA 0.74, corr 0.96; p >= 0.14; p >= 0.12; 0.94; 0.006, p 0.48 | RESULTS.md l.452, 490-491, 515, 626-630, 635 | as quoted | match | |
| 61 | s5:368-372 | A13 p 0.029; A25 all 5 below matched median, gap -0.13; half of drop | RESULTS.md l.506; A25 note | 0.029; -0.134; roughly half | match | |
| 62 | s5:376-379 | A32: rest 1-2 min after task (5-10 min long); slope -0.003 (3/14) vs +0.045; consistency -0.05 (5/14) | A32 note; results/a32/summary.json (62b80fb) | start median 1.2 min, range 0.7-13.3; -0.003, 3; +0.045; -0.05, 5 | minor mismatch | "1 to 2 min after the task" misstates the range (up to 13.3 min). App. E correctly says "median 1.2 min" |
| 63 | s5:382-388 | A44: breakpoint 6.75 min before end; 0/14 within 2 min; five at limit; 0.035/~0; last 10 min 0.008; 14/14 p 6e-5; 8/14 p 0.40; corr -0.01; 12/14 p 0.006 | METHODS_STUDY A44 note; results/a44/summary.json (9b7108f) | as quoted | match | The note says "at or near the search limit" |
| 64 | s3:12-14 | median stimulus interval 3.9 s; block 46 trials (3.6 min); 5 and 12 sequences | RESULTS.md l.733-736 | as quoted | match | |
| 65 | s3:19-20 | corr 0.64 with previous side; last 1/5/10 sides 41/81/86% | results/a19/prior_history.json | 0.644; 0.415, 0.807, 0.859 | match | |
| 66 | s3:25 | 22-128 units (median 48.5); 413-700 trials | METHODS_STUDY l.1212 (A41 part 1) | as quoted | match | "54 to 99 min" not traced |
| 67 | s3:49; App C | alpha 0.1 in 9 of 16 (0.32 in 3, 0.032 in 2, 0.01 in 1, 0.001 in 1) | results/subspaces/*_d5.json | 9, 3, 2, 1, 1 | match | |
| 68 | s3:62; s8:34 | one session scores 1.59 | RESULTS.md l.123, 1036 | 1.59 | match | |
| 69 | s4:13-14 | gate median 0.064; 5/16 significant; Fisher p 1.2e-5 | results/gate/summary.json | 0.0642; 0.3125 x 16 = 5; 1.23e-5 | match | |
| 70 | App C tab | d=3 Holm 0.032/0.21/0.11; d=10 0.0029/0.88/0.0059; LOMO worst 0.0051/0.95/0.012; resid LOMO 0.027/0.998/0.010; drop DY_014 0.0051/0.87/0.0051 | results/stats/d3, d10 primary.csv; results*/robustness/d5.csv | 0.0322/0.207/0.110; P2 0.884, P3 0.0059; 0.00513/0.954/0.0122; 0.0269/0.998/0.0103; 0.00513/0.867/0.00513 | match | |
| 71 | App E tab A25 | 15 table cells | A25 and addendum notes | identical | match | App E text says 3 of 5 sessions met "stability matters"; the note says 3 numerically but 1 by the script's count (ties). Only the favourable count is given |
| 72 | s5:426; App E:78; idmap | A33 pending | results/a33 committed 265ecd4 at 07:46:20, after the snapshot (07:42:55) | correct at the snapshot; now stale | note | A30 outputs exist only untracked (results_a30/), so "pending" is still right for A30 |

## Appendix 2: simulation number table (49 statements) and figure checks

Produced by the simulation and figures sub-review; I re-verified rows 21 (A37 threshold table) and 39 (A41 plant summary) directly. Source file: `/private/tmp/claude-501/s/721220577614/scratchpad/review_repro/sim_numbers_figs.md`.

Scope: s6_simulation.tex (A35 to A43), the abstract's simulation claims, s7/s8 simulation statements,
appendices f_simulations.tex and b_derivations.tex. Record: repo branch redesign-a21 at HEAD 3ecc274.
All recomputation reads committed blobs via `git show HEAD:<path>`; scripts in
/private/tmp/claude-501/s/721220577614/scratchpad/review_repro/sim_check*.py.

### Provenance of cited source files

Every cited source is committed. The untracked files in `git status` (results_sim/a36/cells.csv,
a37/fits.csv, a38/population.csv, a38/finite_sample.csv) are byte-identical to the decompressed committed
`.csv.gz` (checked with `git show HEAD:...gz | gunzip | cmp`). Untracked pilot outputs and chunk folders
(a37/fits_pilot.csv, a37/population_pilot.csv, a38/boundaries_pilot.csv, a38/population_pilot.csv, chunks/,
a37/testsets/) are not cited by the manuscript. Source commits: a35 62b80fb; a36 22e11dc; a37 9d70371; a38
0735025 / 6d455e8; a39, a40 2c9609c; a41 e7738c4; a42 3ecc274; a43 1a9dc33; gates c9fbd77.

Note: make_figures.py reads the working tree of the main checkout (PNS_REPO), not a pinned commit. For the
files it reads, working tree = HEAD, so this is a reproducibility weakness, not a discrepancy.

### Number table

| # | Location | Statement | Source (commit) | Recomputed / quoted | Verdict | Comment |
|---|---|---|---|---|---|---|
| 1 | s6:52 | A35: 432 cells, 10 seeds | results/a35/summary.json (62b80fb) | n_cells 432, n_rows 4320 | match | |
| 2 | s6:57-59 | A35 agreement 97/99/91% (c=0,T=20k); 94/96/89% (c=0.5,T=5k) | a35/summary.json | 0.972/0.991/0.907; 0.935/0.963/0.889 | match | |
| 3 | s6:60-62; f:37-38 | Near-boundary agreement RRR 0.67/0.33 (9 cells), CCA 0.97/0.91 (33), PCA 0.17/0 (12) | a35/cells.csv, recomputed | c=0 only: 0.67/0.33, 0.97/0.91, 0.17/0. At c=0.5: RRR 0.44/0.22, CCA 0.91/0.88, PCA 0/0 | match, but selective | Text silently reports the c=0 rows only; the sentence before quotes c=0.5,T=5k agreement (94%), whose near-boundary agreement for RRR is 0.22. |
| 4 | s6:65 | CCA recovered fewer cells than RRR (12% vs 18%) | a35/summary.json | 0.120 vs 0.176 | match | |
| 5 | s6:63-65 | RRR/CCA never recover below ratio 1; lost at h=60 at ratio 3.2 unless tau 80 | a35/cells.csv | 0 cells with rec>0.5 below ratio 1; at 3.16,h=60 only tau 80 ≥0.48 | match | |
| 6 | s6:71 | Proxy raised recovered share by 0.11-0.13 in 3 of 4 settings (0.09 in fourth) | a35/summary.json | +0.120, +0.130, +0.111; +0.093 | match | (AMENDMENTS A35 note says +0.13,+0.13,+0.11: its first value is 0.120, a small record rounding error; manuscript is right.) |
| 7 | s6:104-106 | A36 10,800 cells/method; orthogonal max diff 0 (RRR,CCA), 6e-5 (PCA) | a36/cells.csv.gz, summary.json (22e11dc) | 32,400 rows; 0.0, 0.0, 6.1e-5 | match | |
| 8 | s6:108-110 | Non-orth RRR median 0.09, 95th 0.29, max 1.13; exact below rule in 88% | a36/cells.csv.gz | 0.0867, 0.286, 1.125; 88.3% | match | |
| 9 | s6:113 | Exact recovery at rule's boundary about 0.7 | a36/cells.csv.gz | discrepant cells: RRR 0.68/0.70, CCA 0.70/0.72; all finite non-orth RRR 0.61/0.65 | match (discrepant cells) | |
| 10 | s6:114 | A35 form off >0.1 in "several hundred" orthogonal cells | a36/summary.json | RRR 401, CCA 637 | match | |
| 11 | s6:117-119 | Reference slice tau 20: log10 ratios 0.03, 0.55, 2.45, never at h=128 | a36/cells.csv.gz | 0.031, 0.547, 2.453, inf | match | |
| 12 | s6:121; s8:21; idmap | No recovery below ratio about 0.14 (a seventh) | a36/cells.csv.gz | min log10 ratio -0.839, i.e. 0.145 | match | Qualified "on the A36 grid" in s8; A38/A40 contain population recoveries far lower (h=64 at 1e-6; differences -2.7), so the qualifier is load-bearing. |
| 13 | s6:124 | Chance ≥0.5 at 39% of non-trivial RRR boundaries at p=20 | a36/cells.csv.gz | 38.9% (CCA 36.6%; p=100 16.3%) | match | |
| 14 | s6:125 | 143 strong-ridge cells | a36/cells.csv.gz | 143 (60 RRR, 83 CCA) | match | |
| 15 | s6:149 | A37 exact rank-1 boundary 1.343 | a37 config/note; verify_equations.py | 1.342 (verify script), 0.672 = half | match | |
| 16 | s6:152 | c4: 0.48-0.59 at N≤1,000 to 0 at 200,000 | a37/summary.csv (9d70371), base p60 tau20 lam1e-3 | 0.482, 0.586, 0.000 | match | |
| 17 | s6:155 | c3 rank 2: 0.04 at 5k, 0.50 at 20k, 0.95 at 200k | a37/summary.csv | 0.036, 0.502, 0.954 | match | |
| 18 | s6:156 | c1: 0.075 at 200k, 0 of 200 fits | a37/summary.csv, fits.csv.gz | 0.075; 0/200 (1/180 at m=64) | match | |
| 19 | s6:163-164 | single 1,000-step trajectory 0.59, chance 0.14, vs 0.01 for 64 trajectories | a37/summary.csv, fits.csv.gz | 0.586; 0.141; 0.014 | match | |
| 20 | s6:170 | Deviance 174 (N) vs 449 (effective N) | a37/logistic.json | 173.5 vs 449.0 (c3r2) | match, selective | c4 favours effective N (352.6 vs 375.7, 6%); the manuscript says only that raw N predicted better "where estimable". The result note dismisses c4 as a window effect; the manuscript does not mention it. |
| 21 | s6:171-172 | Post hoc threshold (N-star about 2p over the latent eigenvalue), constant 1.7-2.1 across p 20-200, tau 5-80, ranks 2 and 4, "ten settings" | a37/table_a37_threshold.csv | The ten settings are ratios 0.05/0.1 (1.72-2.13). Other settings where the optimum recovers z and N* is finite: ratio 0.67 k=2 → 3.30, k=4 → 3.03; lam_frac=1 → 0.96; ratio 0.01 p=20 → 1.95 | range is selective | Result note claims the range holds "across every sweep setting in which the population optimum recovers z", which the committed table contradicts (3.0, 3.3, 0.96). Manuscript repeats the range without the exclusions. Order of magnitude unaffected. |
| 22 | s6:176-178 | Illustration: eigenvalue about 0.005, 50 units → ~2×10^4 bins; session ~8,000 bins | s5 illustrative calc; a41/params.csv | 2 x 50 / 0.005 = 20,000; median valid bins 7,978 | match | Applies a post hoc regularity; s6 says "illustration only", s8:21 restates it without the post hoc label. |
| 23 | s6:198-203 | A38: 1,600 conditions; 0 multi-only recoveries; finite 0 of 144 | a38/population.csv.gz (6d455e8) | 1,600; 0 for all four methods | match | |
| 24 | s6:203 | "The reverse was common (152 to 213 conditions of 800, by method)" | a38/population.csv.gz | uniform{1,4,16,64} 152 of 1,600; log-set 157 of 1,600; inv-var 176 of 1,600; separate rank-k/4 213 of 800 | MISMATCH (denominator) | Three of four counts are out of 1,600 (77-89 of 800 per loading type), so the stated rate is doubled for the joint methods. Result note gets this right. |
| 25 | s6:204 | Multi above best single by up to 0.33 (uniform) and 0.78 (inv-var) | a38/boundaries.csv | 0.33, 0.78 (three nuisances, orth, k=1, tau 5) | match | |
| 26 | s6:206-208 | Fast nuisance: single long horizon recovers down to a log10 ratio of -6; multi needs log10 ratios of -0.85 to -0.4 | a38/boundaries.csv (two, orth, k=2) | h=64: -inf for tau 20/80/300 but -4.16 for tau 5; multi -0.42 to -0.85 | match with caveat | "At every ratio down to 1e-6" holds for tau_z ≥ 20 only. |
| 27 | s6:209-210 | Widened search: 84 of 181,170; margin ≤18% | a38/demo_search_hits.csv, demo json | 84 hits; max sum_margin 1.18 | match | Only the widened search's hits are stored; the first (null) search is recorded only in prose. |
| 28 | s6:214 | Finite status match 79% at h=64 vs 97-98% short and multi | a38/finite_sample.csv.gz | h64 79.4%; h1 98.5, h2 97.9, h4 98.1, uniform 98.0, log 98.3, inv-var 96.6; h16 91.9 | approx. match | Range 96.6-98.5; h=16 (92%) omitted. |
| 29 | s6:223-227 | A39: 266 cells; 0 of 42 differ; 105 fail; 2,030 of 2,071; 803 | a39/summary_cases.csv (2c9609c) | 266; 0 (e,f,h); 105; 2,071 / 2,030 / 41; 803 | match | |
| 30 | s6:242 | Rotating loading: rule too optimistic by up to 2.3 | a39/summary_cases.csv | max abs diff 2.33 (g) | match | |
| 31 | s6:257; tab:a40 | A40 boundaries 0.128, 0.128, 0.179, 0.322, 0.070, -2.714; proxy 0.022, -0.184, -0.558, -1.413, -3.327 | a40/boundaries.csv | identical to 3 d.p. | match | |
| 32 | s6:260-261; s7:27 | Innovations +0.06; differences -2.8 | a40/boundaries.csv | 0.058; 2.84 | match | |
| 33 | s6:262 | Differences 0 of 20 seeds at 0.01, 0.1, 1 | a40/summary_finite.csv | share ≥0.5 = 0 at all three | match | |
| 34 | s6:268 | Contamination 0.5: recovery 0.67-0.74 at ratio 10 | a40/grid.csv | 0.674-0.738 | match | |
| 35 | s6:272 | Label weights 0.01, 0.1 move boundary ≤0.07 | a40/boundaries.csv | 0.006, 0.067 | match | |
| 36 | abstract; s7:28-29 | Near-perfect nuisance measurement "gave [a] gain that survived finite samples" (abstract) | a40/summary_finite.csv, finite_mt.csv | No proxy method was run in finite samples (methods: rrr, innov, diff, mt_*, oracle) | OVERSTATED | Proxy gains are population-only. s7 is worded correctly ("every large gain needed privileged information"); the abstract's sentence construction implies a finite-sample test of the proxy that does not exist. |
| 37 | s6:324-327 | A41 descriptive: slow share 20-51% (median 34%); acf at 30 s 0.73-0.98; tau 7-602 min; effective N 105-1,060 and 21-50; prior V>0 in 9 of 16, median 0.19% | a41/params.csv (e7738c4) | 0.198/0.338/0.511; 0.730-0.984; 6.7/129.7/601.6 min; 104.8-1,060; 21.5-50.2; 9/16; 0.189% | match | |
| 38 | s6:328 | Synthetic recovery strength 0.5% | a41/summary.json synth | ar1 0.005; mix 0.005 | match | |
| 39 | s5:107-113; s6:321-322; abstract | A41 counts 0,0,1,6,11,15; recovery strength 1%; V/p 1.55%; own direction 12, 15, 16; 5 to 8 times; null 3 of 48 | a41/plant_summary.csv, summary.json | identical; 1.5515%; 1.55/0.189 = 8.2, 1/0.21 = 4.8 | match | |
| 40 | s5:116-117 | 6 vs 1 and 3 sessions at 0.5%; plateau ~35°, PCA 8° | a41/plant_summary.csv | 6/1/3; 33.5-36.0°; PCA 8.0° | match | |
| 41 | s5:119 | Fast path "verified to be bitwise identical to the registered fit" | a41/verify_fast.json | max diff 0 on one planted session (eid a4000c2f) | match, scope | Verified on one session; 134 of 432 cells use it (38/48 at 2%, all 5% and 10%). |
| 42 | s6:358-366 | A42: no network recovered z; RRR 0.68 at linear k=2; networks at most 0.25; lin-MLP within 0.03% of RRR loss | a42/runs.csv (3ecc274) | none recovered; 0.685; max 0.250; 0.9635 vs 0.9632 | match | |
| 43 | s6:366 | Lin+MLP "contained the relevant latent's direction in at most 1 of 3 seeds" | a42/runs.csv | 0.25, 0.08, 0.00; recovered_z False in all 3 (0.25 is just above chance 0.21) | wording | Strictly 0 of 3 recovered; "contained the direction" for 0.25 is generous. |
| 44 | s6:368-369 | Matched-history RRR recovered z ("relative recovery above 1") | a42/runs.csv | linear 2.11; Poisson 0.89 | partial | Above 1 only for linear data. The secondary was added after the 15-epoch pilot had been seen (amendment 06:20); the manuscript says "added after the pilot" but does not say the pilot's output had been seen. |
| 45 | s6:345-348 | A43 gains: analytic -0.15/-0.35/-0.50; norm/common -0.10,-0.25,-0.39; sum -0.22 at E=10; shared head -0.81 | a43/boundaries.csv (1a9dc33), recomputed paired medians | analytic arithmetic correct; pooled_norm -0.06/-0.27/-0.43; common -0.07/-0.26/-0.41; sum -0.20; shared -0.80 | approx. (not exactly reproducible) | Note values differ from the committed boundaries by up to 0.04 (within the stated 0.21 grid resolution). The note's drift comparison "-0.70 vs -0.69" does not reproduce (committed: -0.85 with drift vs -0.80 without at rot 0). The manuscript uses only the qualitative "changed little". |
| 46 | s6:351-352 | 60°: held-out 0.2-0.85 vs training 0.0-0.25 | a43/summary_boundaries.csv | held-out 0.20-0.86; training -0.04-0.25 | match | |
| 47 | abstract; s8:22; s7:30 | "pooling ... helped only when observation coordinates were aligned" | a43/boundaries.csv | at 30° rotation, shared head -0.63 to -0.67 and pooled_norm -0.29 to -0.35 at E=10, held-out matching training | OVERSTATED | Pooling kept most of its gain at 30° misalignment; it failed at 60°. s6 itself says "most of the gain survived" at 30°. |
| 48 | s6:42-45; f:46-51 | Gates: G1 2.0/2.2/4.1% then 0.54%; G2 1e-11 over 2,592 cells, 162 excluded; G3 ≤0.003; chance >0.5 in 119 of 414 | results_sim/gates.json (c9fbd77) | 4.1% fail recorded; G2 1.05e-11, 162; G3 max 0.0032; 119/414 | match | The manuscript correctly says the 10× diagnostic was added after the failure, following the amendment. The record contradicts itself: commit c9fbd77's message, the A36 result note (METHODS_STUDY.md:908) and the sim_gates.py docstring call it "pre-declared". |
| 49 | b_derivations:54-57 | Multi-nuisance example (0.28/tau 3; 0.12/tau 1000; 0.15/tau 20; {1,2,4,8}); none for {1,4,16,64} on the same grid | verify_equations.py (run: ALL PASS) | 0.281, 0.119, 0.147; none found for the two sets | match | At h=4 the relevant and slow eigenvalues tie to 4 d.p. (0.0126 vs 0.0126). |

Out of scope but noticed: s5:383 says "five [breakpoints] at the search limit of -10 min"; results/a44/sessions.csv has 3 at -10.0 and 2 at -8.5/-8.0, and the A44 note says "at or near". Median -6.75 matches.

### Figures

The script is /private/tmp/claude-501/s/721220577614/scratchpad/review_ada6c1b/manuscript/scripts/make_figures.py. I re-ran
it into /private/tmp/claude-501/s/721220577614/scratchpad/review_repro/figs/figures/ (copy with PNG output added). Committed
PDFs were rendered with sips to /private/tmp/claude-501/s/721220577614/scratchpad/review_repro/figs/committed/.

- **mfig_a37: wrong rows plotted (defect).** Panel a filters `kind=="base" & centering=="pooled" & m==1`.
  In summary.csv the base kind also holds the lam_frac sweep rows (1e-4, 1e-2, 1) at m=1, so each case
  has 4 rows per N. The lines zig-zag through the lam_frac variants and the IQR band mixes them. Panel b has the
  same problem for c4 at m=1. Visible in both the committed and the regenerated figure: vertical jumps at N = 250
  and 500 for c4 (lam_frac=1 gives 0.54 and 0.68 against 0.29 and 0.48 at the base 1e-3). The caption ("one
  trajectory, joint centring", four designated cases) implies the base configuration only. Fix: add
  `& (s.lam_frac==0.001) & (s.p==60) & (s.tau_z==20)`.
- **mfig_a41**: reads committed plant_summary.csv. `share_units_majority` x 16 reproduces the
  0/0/1/6/11/15/16/16 counts, and "≥2 of 3 plants" matches the amendment. Unit problem: the grey "recorded
  prior" band (0.19-0.21%) is on the planted-share axis, but 0.19% is in budget-V units, and the note says
  measured V is about 1.5 times the planted share. In planted-share units the prior would sit near 0.13%. The
  conclusion is unaffected (it would sit further left). Cosmetic: the "recorded prior" label overlaps the legend.
  The privileged "planted direction" reference was added after a pilot result had been seen (METHODS_STUDY.md
  686-689, committed 2c9609c 04:38, before the main A41 run at e7738c4). The manuscript (s5, abstract) does not
  disclose that it was a post-pilot addition.
- **mfig_a36**: reads committed cells.csv.gz. Filters match the caption. Panel b reproduces n=2,998 non-orthogonal
  and 1,793 orthogonal cells, with the orthogonal cells all 0. Matches the text.
- **mfig_a40**: reads committed boundaries.csv and summary_finite.csv. The caption's values (CCA 0.32,
  innovations 0.07) match.
- **mfig_a35**: reads committed results/a35/cells.csv. Cell means at c=0 and T=20k, as the caption says.
- **mfig_budget**: reads committed results/a29/stage1.csv (2d9a787). 176 rows, 16 sessions, 6 with V ≤ 0,
  Spearman 0.124; all match. The "176 cells" in the title is hard-coded but correct.
- **mfig_history_controls**: panels a and b read committed results_a24/a26/a28 summary.json. Panel c is
  **hard-coded** (`power_sel = [0.038, 0.893, 0.749, 0.130, 0.012]`, `power_short = [0.019, 0.840, 0.604,
  0.088, 0.015]`). The values match the A28 result-note table (AMENDMENTS.md ~2555-2559), and the caption says
  "panel c from the A28 result note", so this is disclosed. It would be better read from results_a28/summary.json,
  which contains them. Cosmetic: overlapping axis labels and a clipped panel-c title.
- **mfig_a44**: reads committed results/a44/windows.csv and sessions.csv (9b7108f). The median breakpoint in the
  panel-b title is computed (-6.75) and matches the text.
- **mfig_spont**: reads committed results/a32/sessions.csv and task_windows.csv (62b80fb). Runs.
- **rfig_* and fig5_slowmode_examples**: all 12 files are byte-identical to
  report_archive/2026-12-06_pre_rewrite/figures/. They are not built by manuscript/scripts/make_figures.py
  (they come from report/scripts/make_figures.py), so the Code availability sentence "The figures of this draft
  are built by manuscript/scripts/make_figures.py" is inaccurate for 12 of the 22 figures.
