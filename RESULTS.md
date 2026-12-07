# Results summary: prediction horizon and the content of MOs population subspaces

**Status as of 2026-12-04.** The main analysis was completed on 16 November (D10 bug fix in commit `c6893b1`; the
post-fix rerun logged in `8a15552`)
and has not changed since. The exploratory pilots ran on 17 November (A12) and 21 to 22 November (A13 to A15), and
the post hoc checks (A16) on 22 November (commit `439e7dc`). On the `pilot-timescale-fix` branch: the post hoc
timescale follow-ups (A17 parts 0 to 2) ran on 23 November; the calibrated simulation (A18 part A) and the latent-model
gate on simulated sessions (A18 part B, which failed and stopped that line) on 24 November; a post hoc sensitivity
analysis for one session (A19) on 25 November. A17 part 6 was not done and is dropped. On 25 November six AI-agent
reviews (Claude subagents; not independent human review) audited the repository; the corrections they led to are
recorded at the end of `AMENDMENTS.md` and applied below. The report (`report/main.tex`) was rewritten on 25
November to include A17 to A19 (draft; the AI-use statement is left for the author), and revised the same day after
an outside review (P2 wording, latent-model limits, task-resampled simulation intervals; `AMENDMENTS.md` note 10). Numbers for the
registered analysis were re-checked against the result files on 2026-11-22; numbers from A17 to A19 were re-checked
by an AI-agent number audit on 2026-11-25. A20 ran on 1 December. On 3 December a further AI-agent audit
independently recomputed the registered results and A12 to A20 from the per-session files; it found no error that
changes a registered result and the corrections it led to are applied below and listed in `AMENDMENTS.md`, note 11. On the
night of 3 to 4 December the redesigned horizon test (A21; pre-registered in `AMENDMENTS.md` before any outcome,
commit `4043dba`) ran on the `redesign-a21` branch: simulation gate, development set and the confirmatory pool of
74 new mice (section "Redesigned horizon test" below). On 4 December two decoder bugs in A21 were fixed and measured
(`AMENDMENTS.md` notes 13 and 14), and the history-kernel test (A22; pre-registered before any pool outcome,
commit `d013db5`, gate `c22b23d`) ran on the same pool. Later the same day a task-only calculation and a
supplementary power check for A22 were added (`AMENDMENTS.md`, note 15), and the report (appendices on A21 and A22,
a summary paragraph in the discussion) and the slides (a post-talk section) were updated. On 5 December a joint
latent model of choices and activity (A23; pre-registered before any outcome on unrotated activity, commit
`6c6ffcc`, gate `b6a7767`) ran on the same pool (section "Joint latent model" below), and the report (an appendix) and slides (two
post-talk frames) were updated with it. Later on 5 December, after two outside reviews, A23's claims were restated as
an exploratory null-relative association, and A24 to A29 (robustness of A23, the stable-unit control, a slow-state
simulation gate, a drift-removal sweep, video-based movement adjustment and the variance budget across ranks) were
specified and run (section "Robustness of A23" below; `CLAIMS.md` lists every claim with its evidence).

Primary tables live in `results/stats/d5/` (d = 3 and d = 10 in `results/stats/d3/` and `d10/`). Results with
trial-locked responses removed are in `results_residual/stats/d5/`. Robustness checks are in `results*/robustness/`.
Pilot and post hoc summaries are in `results/pilot/`, `results/a13/` to `results/a16/`, with the refits on modified
data copies in the matching `results_*/` folders (see `README.md` for where each comes from). Figures are
generated into `figures/` and `report/figures/` (both gitignored; rebuilt by the figure scripts).

## How to read this file

**Averaging.** The primary tests average sessions within each mouse first and then compare the 13 mouse values; the
report and slides use these **mouse means** throughout, and so does `matrix.csv`. Some earlier versions of this file
quoted **session means** (a plain mean over the 16 sessions), which differ slightly because three mice contribute two
sessions each. Every table below says which it uses; where both appear they are labelled. Intervals are 95%
percentile bootstraps over mice. With 13 mice these under-cover, so they are descriptive.

**Corrected scores.** For variables the experimenter generated (the block prior, previous and current stimulus side),
each decoding score is compared with the same decoder applied to 200 pseudo-sessions, which are block sequences
redrawn from the task's own generative process. The corrected score is the real score minus the median pseudo-session
score. A corrected prior $R^2$ of 0.054 therefore means the real score exceeds the null median by 0.054 on that
decoder's scale; it is not 5.4% of variance explained. Raw subspace prior $R^2$ is negative with contiguous folds
(session means from $-0.126$ at 0.5 s to $-0.287$ at 30 s; PCA $-0.108$), which is why only corrected scores are
interpreted.

**Elapsed-time decoding.** Elapsed time is decoded from each subspace's projected activity, with 20 contiguous chunks
of the session assigned round-robin to five folds. Because the subspaces are fit on the whole session and every test
chunk lies between training chunks, elapsed-time $R^2$ measures how much of a fitted representation's activity varies
smoothly with session time, interpolated within the session. It is not end-to-end held-out prediction.

**Inference tiers.** *Pre-registered* means written in a timestamped commit (in the author's repository, not a public
registry) before the relevant data were analysed. That covers the three primary tests, the deviations D1 to D9, the
additions A1 to A11 and the first pilot A12. A13 to A15 are *prospectively documented exploratory follow-ups*: each
design and reading rule was committed before its data were analysed, but after the 20 November analysis freeze. D10
(a bug fix), P1h (robustness), the two A14 post hoc checks, A16, A17, A18, A19 and A20 are *post hoc*: designed after the relevant results
were seen, as are notes 13 to 15. A21 and A22 are post hoc relative to the registered study but *prospectively
documented*: each design, simulation gate and reading rule was committed before any of its own outcomes. *AI-agent review* means a review by Claude subagents; no independent human review has taken place. Nothing outside the three primary tests is corrected for multiplicity. `AMENDMENTS.md` has an index of
every entry.

## Summary

The proposal hypothesized that predicting further ahead would pull out different population dimensions: long horizons
(30 s) would isolate a slow subspace carrying the Bayes-optimal block prior, the ideal observer's running estimate of
which block the task is in, and short horizons (0.5 s) would isolate a fast subspace carrying sensorimotor variables.

In secondary motor cortex (MOs: 16 sessions, 13 mice) the prior half of the hypothesis was not supported and the rest
held only in qualified form. The prior is decodable from the full population with the registered decoder, as in
Findling et al. (whether that reflects a belief about the block or memory of recent stimuli is not separable here;
see the A18 section), but its decoding shows **no detectable rise with horizon**: not under the registered decoder, and not in post hoc checks with
a second decoder or after removing the session trend. Subspace-level prior estimates sit at the noise floor and their
ordering depends on the decoder. Long-lag subspaces carry less current-stimulus information, but because they lose it,
not because short-lag subspaces specialize in it. The long- and short-lag subspaces differ geometrically, but only in
one of the two bases tested.

What dominates every five-dimensional summary is a slow **session-time mode**: a population direction whose activity
changes steadily over the session. It is present in the 30 s subspace (elapsed-time $R^2$ 0.84), and nearly as much in
the 0.5 s subspace (0.82), in PCA (0.80) and even in covariance-matched random subspaces (0.64). Its time course is
consistent across sessions, but which units carry it appears to change between session halves (post hoc). Of the
recording causes tested, none accounts for most of it alone. A matched-unit-count control (A25, exploratory) found the
mode carried disproportionately by units whose spike amplitude drifts, which leans towards a recording contribution.
One candidate explanation for why the hypothesis failed, tested only partly (A18), is variance ranking: lagged RRR keeps the
directions that predict the most variance, and a large slow signal wins those dimensions before a small one like the
prior. The registered P2 test shows no evidence of a rise: the bootstrap interval for the mean change (−0.218 to
0.002) lies almost entirely below zero, so the data give no sign of a rise; but the test had little power (below 80%
even for a rise of 0.20 by the median-centred estimate, A20), whether the upper end is just above or below zero
depends on the bootstrap seed, 13 mice under-cover
and the upper end depends on one session (−0.205 to 0.032 without `4d8c7767`; A19). An earlier wording here ("wider
than the reference, so modest rises are not excluded") read the interval backwards and was corrected on 25 November.

The post hoc timescale follow-ups (A17) sharpen this. The prior's own memory is short: its autocorrelation timescale
is about 12 trials counted per trial (67 s counted per 0.5 s bin, which is about 13 trials at the mean stimulus
interval of 5.1 s, so the two measures agree), and only about 1% of its variance is still predictable 2 minutes ahead (median $\rho_\pi^2$), whereas
a session-long ramp stays predictable at every lag tested. Under a simple two-component picture (each component's
predictable variance is its variance times its squared autocorrelation), the prior's share relative to such a drift
only falls with lag; that is a heuristic, not a property of the RRR objective. Extending the lags to 4 minutes on
detrended data selects no prior (the quadratic copy still keeps a median 4.8% of variance in periods of 20 min
or longer, so only the cosine copy is close to drift-free), and the small prior signal in the subspaces is flat across lags and about what
PCA carries. A calibrated simulation (A18 part A) then showed that a prior of the recorded strength *is* picked up by
the 30 s subspace when there is no drift, and that drift of the recorded strength removes the 30 s subspace's prior
score (and the 0.5 s, PCA and random ones) while the full population still decodes it. At the recorded drift the
horizon change is near zero (median +0.015 over 32 seeds and +0.007 over the 16 tasks; positive in 9 of 16 tasks),
so the pre-set reading is "intermediate": drift removes the 30 s prior score in the model, but the pre-set
"drift sufficient" reading, which also required the horizon change to fall to zero or below, was not reached. The
recordings' own horizon change does not discriminate: it is −0.099 as a mouse mean, −0.041 as a median and +0.001
under the Lasso decoder, and the no-prior conditions match the recordings' feature profile about as well as
recorded-size drift. In this model, drift removes the 30 s prior score, but it is not a sufficient explanation of
the recorded result under the pre-set rule (which rated it "intermediate"), and it is not an established cause in the
recordings, and the A17 outcome table had no row for an intermediate reading,
so framing the project around drift is a post hoc choice. Stimulus memory: if there were no block prior and the population only remembered the last stimulus as strongly as the recordings require (the recorded previous-stimulus decodability, one-trial memory), the corrected prior score would be +0.078 as a mean (12 of 16 tasks, p = 0.038); its median, 0.075 over 32 seeds
or 0.059 over the 16 tasks, is 55 to 69% of the recordings' session median (0.108). An earlier version said 72%,
which divided the simulated mean by the recorded median. A
small memory trace of the size fitted alongside the prior adds nothing on its own (−0.012). So the recorded prior
score cannot by itself separate a block prior from memory of recent stimuli, a known concern rather than a new
finding. One session
(SWC_038, `4d8c7767`) has an implausible corrected score (1.59); A19 shows it does not drive the registered P2 result
but does drive the earlier mouse-mean reference of 0.159 (0.101 without it).

A redesigned, pre-registered test (A21, post hoc, prospectively documented; 456 region-sessions from 74 new mice)
asked the horizon question again with an objective that ranks directions by persistence rather than variance,
decoders built for slow targets and a simulation gate fixed in advance. The current stimulus side is carried less at
longer horizons, which is now supported in a confirmatory sample. The prior-related signal in the subspaces is small,
the same at every horizon from 0.5 s to 4 min and carried at least as well by the mean of the last six stimuli, while
the block belief beyond recent stimuli is at zero. The gate had already shown that a horizon slope cannot tell a block
prior from a six-trial stimulus memory, so the prior readings are "inconclusive" by the pre-set rule; horizon
selection does not isolate the prior because the signal has no horizon dependence to exploit.

Two further post hoc analyses on the same pool, each specified before its own outcome but not independent confirmations (the pool had already been analysed), asked what the history signal is. A22 found that
memories of the last 2 to 4 stimuli and choices are decodable across the brain, but its tests separating a block
belief from a memory had no power, because in this task the two differ in about a tenth of the prior's variance
(note 15). A23 fitted one latent history variable that drives both the choices and every unit's activity. The latent
the mouse's own choices select is associated with pre-stimulus activity more than pseudo-session latents are (11 of
12 stimulus sequences, Holm p = 0.002; exploratory, since the pool had been analysed before). In most pairs it does
not improve raw held-out prediction over no latent. Block filters, the ideal prior and short linear memories do
about equally well, and the class comparison is inconclusive with no power at this signal size. Behaviour prefers
linear memories (120 of 161 sessions).

## Data and design

The table lists the fixed design. Session and trial counts come from `results/gate/*.json`; the median task epoch and
trial duration from `results/subspaces/*_d5.json`; the census from `data/meta/region_counts.csv`.

| Item | Value |
|---|---|
| Region | MOs (Beryl parcellation). The frozen census rule picks, among candidate regions with at least 15 sessions from at least 8 mice meeting inclusion, the one with the largest published prior effect. MOs was the only eligible region (MOp had 14 sessions from 12 mice, VISp 10 from 8, ACAd 4 from 4) |
| Sessions and mice | 16 sessions from 13 mice; sessions are averaged within each mouse before every test |
| Units per session | 22 to 128 (median 48.5; 842 in total), IBL good units firing at least 0.1 Hz over the task epoch |
| Trials per session | 413 to 700 (median 534), all passing the BWM trial mask |
| Task epoch and trial duration | median about 66 minutes; median trial duration 3.9 s |
| Lags | 0.5, 2, 8 and 30 s, on 0.5 s bins of square-root spike counts, z-scored per unit |
| Subspace | lagged reduced-rank ridge regression with 5 dimensions (3 and 10 as pre-registered sensitivity analyses), one cross-validated ridge penalty per session shared by all lags |
| Null | 200 pseudo-sessions, shared across lags so that lag contrasts get a paired null |
| Tests | one-sided Wilcoxon signed-rank across mice, Holm-corrected over the three primary tests |

Lagged reduced-rank ridge regression (RRR) finds the rank-$d$ linear map from activity now to activity $\Delta$
later. For z-scored population vectors $x_t$, with $X$ and $Y$ holding $x_t$ and $x_{t+\Delta}$,

$$
\hat B_\Delta = \arg\min_{\operatorname{rank}(B)\le d} \lVert Y - XB \rVert_F^2 + \lambda \lVert B \rVert_F^2 .
$$

The *readout basis* is the $d$-dimensional space of current activity that the fit uses to predict the future, and the
*loading basis* is the space of predicted activity. Because the loading basis holds the directions along which the fit
predicts the most variance, the subspace is ranked by predicted variance.

**Prior gate (full population, Findling et al.'s decoder).** Before any subspace analysis, the prior was decoded from
the full MOs population with the Findling decoder (Lasso, nested interleaved cross-validation) against the
pseudo-session null. The table gives the gate statistics from `results/gate/summary.json`.

| Gate statistic | Value |
|---|---|
| Median null-corrected prior R-squared (session median) | 0.064 |
| Mouse mean of the same | 0.070 |
| Sessions individually significant | 5 of 16 |
| Fisher-combined p | 1.2e-5 |

The prior is decodable from MOs, so the pre-registered GO criterion was met.

## Primary results (pre-registered)

The three primary tests are: P1, the mean principal angle between the 0.5 s and 30 s subspaces (fit on opposite
session halves) exceeds the same-lag split-half angle at both lags; P2, corrected prior $R^2$ rises from 0.5 s to
30 s; P3, corrected current-side AUC falls from 0.5 s to 30 s. The table gives effects as mouse means with bootstrap
intervals, Holm-corrected p-values, and the number of mice whose effect has the predicted sign, for the raw data and
for the trial-locked residual rerun (A11). Sources: `results/stats/d5/primary.csv`, `results_residual/stats/d5/primary.csv`,
and `results*/robustness/d5.csv` for the mouse counts.

| Test | Data | Effect (mouse mean) [95% CI] | Holm p | Mice in predicted direction |
|---|---|---|---|---|
| P1 geometry | raw | +12.7° [10.2, 15.1] over the 0.5 s floor and +3.6° [2.2, 4.9] over the 30 s floor | 0.0026 | 11 of 13 |
| P1 geometry | residual | +11.4° [8.9, 13.9] and +2.1° [0.7, 3.3] | 0.013 | 10 of 13 |
| P2 prior rises | raw | −0.099 [−0.218, +0.002] | 0.89 | 4 of 13 |
| P2 prior rises | residual | −0.093 [−0.154, −0.038] | 0.996 | 3 of 13 |
| P3 current side falls | raw | +0.061 [0.028, 0.094] | 0.0061 | 10 of 13 |
| P3 current side falls | residual | +0.063 [0.032, 0.097] | 0.0051 | 11 of 13 |

### P1: geometry

The principal angles between two subspaces measure how far apart they are, from 0° (shared direction) to 90°
(orthogonal); the summary is the mean over the five angles. The table gives the angle between fits on opposite
session halves in the readout basis, both as mouse means (the test's and the report's convention) and as session means.
"First" is the smallest angle, the closest pair of directions. Chance is the mean angle between independent
covariance-matched random subspaces. Sources: `results/stats/d5/geometry_sessions.csv`, `results/geometry/*_d5.pqt`
and the chance levels in `results/subspaces/*_d5.json`.

| Comparison | Mean angle, mouse mean | First angle, mouse mean | Mean angle, session mean | First angle, session mean |
|---|---|---|---|---|
| 0.5 s vs 0.5 s (same lag) | 58.9° | 31.9° | 59.7° | 32.8° |
| 30 s vs 30 s (same lag) | 68.0° | 48.2° | 69.1° | 50.0° |
| 0.5 s vs 30 s (cross lag) | 71.6° | 52.3° | 72.1° | 53.3° |
| Covariance-matched chance | 67.9° | 47.0° | 67.8° | 46.7° |

The cross-lag angle averages the two pairings (0.5 s on the first half with 30 s on the second, and the reverse), as
the test does. After residualization the mouse means are 58.1°, 67.5°, 69.5° and 68.8° (first angles 31.0°, 43.7°,
46.8° and 48.6°).

The test passes, with three qualifications. First, most of the effect is the short-lag side: the 30 s split-half floor
is itself at chance, so "cross exceeds the 30 s floor" compares against a noise-level baseline, and that margin is only
3.6°. Second, the result holds for the readout basis but not the loading basis, where the cross-lag angle is 1.0°
*below* the 30 s floor (p = 0.96). Third, chance is not a neutral null here: with the small penalties selected, the
readout basis is pushed toward low-variance input directions, while covariance-matched random subspaces favour
high-variance ones. The 30 s floor sitting at chance is consistent with the post hoc A16 finding that the leading 30 s
direction is not spatially reproducible across halves.

### P2: prior

The paired, null-corrected change in prior $R^2$ from 0.5 s to 30 s was $-0.099$ (mouse mean; 95% CI $-0.218$ to
$+0.002$; median over mice $-0.041$). The predicted rise was not supported. That conclusion does not rest on the
bootstrap upper bound alone. Under the Findling decoder (post hoc, A16) the 30 s minus 0.5 s difference was positive
in 7 of 13 mice (median 0.001, two-sided p = 0.34), against 4 of 13 under the registered ridge decoder (median
$-0.042$, p = 0.22), so neither decoder shows a detectable rise. After residualization the change was $-0.093$ ($-0.154$
to $-0.038$), an interval that excludes zero on the negative side; but no test in that direction was registered, the
apparent fall is decoder-dependent, and no fall is claimed.

Per subspace, the null-corrected prior $R^2$ (mouse means, `matrix.csv`) was as follows.

| Subspace | Raw | Residual |
|---|---|---|
| RRR 0.5 s | 0.054 | 0.053 |
| RRR 2 s | −0.027 | −0.017 |
| RRR 8 s | −0.057 | −0.034 |
| RRR 30 s | −0.046 | −0.038 |
| PCA | 0.013 | 0.041 |
| Random (covariance-matched) | −0.030 | 0.004 |

These estimates sit at the noise floor. None of the per-lag Fisher-combined session p-values reaches 0.05 in the raw
data (0.5 s: 0.15; the smallest is 0.12, at 30 s). The part of the 30 s subspace orthogonal to the 0.5 s subspace
carries a corrected prior $R^2$ of 0.005. Across decoders and detrending choices (A16) the subspace-level values move
by about ±0.05, and the ordering above (0.5 s highest) does not survive the second decoder or either detrend. Only "no
detectable rise with horizon" holds in every variant.

### P3: current stimulus side

On nonzero-contrast trials, the null-corrected current-side AUC drops by 0.061 (0.028 to 0.094) from 0.5 s to 30 s,
and by 0.063 (0.032 to 0.097) after residualization. The test holds at d = 10 but not at d = 3 (Holm p = 0.11), and
fails after the post hoc quadratic detrend (0.22).

The 0.5 s subspace is not *specialized* for the stimulus. Its corrected AUC (0.218, mouse mean) equals that of a
covariance-matched random subspace (0.218) and is below PCA (0.240). The effect is that long-lag subspaces *lose*
stimulus information (0.144 to 0.161 at 2 to 30 s), as evoked responses lasting under a second would predict, not that
short-lag subspaces gain it. The drop persists after controlling for block information: the AUC gained over a
prior-only model (null-corrected: real gain minus the pseudo-session median) is 0.074 at 0.5 s and 0.028 to 0.044 at longer lags.

## Secondary results

All values in this section are mouse means from `results/stats/d5/matrix.csv` and `secondary.csv` unless stated.

**Nesting.** The nesting index is the fraction of one subspace's leading direction that lies inside another subspace
(1 means fully inside). The 0.5 s subspace contains 92% (90 to 94%) of the 30 s subspace's leading direction; the
reverse figure is 76%. After residualization the two figures are 94% and 89%. The slow signal is shared rather than
split off.

**The session-time mode.** Elapsed time is strongly decodable from every five-dimensional summary, as the table shows
(mouse means, raw and residual reruns).

| Subspace | Elapsed-time R-squared, raw | Elapsed-time R-squared, residual |
|---|---|---|
| RRR 30 s | 0.84 | 0.73 |
| RRR 0.5 s | 0.82 | 0.72 |
| PCA | 0.80 | 0.70 |
| Random (covariance-matched) | 0.64 | 0.56 |

Long lags add only a little over PCA, though the increase with lag is consistent (per-session Spearman correlation of
elapsed-time $R^2$ with lag, mouse mean 0.88). The proposal's drift flag (the 30 s subspace decodes elapsed time
better than both PCA and the random subspace while its prior decoding is not significant) fires in 14 of 16 sessions,
12 of 16 after residualization. That is a lenient criterion, since the 0.5 s subspace also beats PCA on elapsed time.
The directions unique to the 30 s subspace carry little of the signal (elapsed-time $R^2$ 0.12 raw, 0.03 residual).

I call the leading direction of the full-session 30 s readout subspace the *session-time mode* (earlier sections and
the pilots call it the "slow mode"; they are the same thing). The name describes its association with time and does
not imply a neural or cognitive origin. Averaged in 30 s windows it is close to a straight line in most sessions: its
correlation with elapsed time has a session median of 0.96 and is at least 0.9 in 12 of 16 sessions
(`results/pilot/sessions_d5.csv`).

**Unit turnover.** Recomputed from `data/interim/` with explicit definitions (fifths are five equal parts of each
session's valid task-epoch bins): 257 of 842 units fall below 0.1 Hz in some fifth of the session (in 15 of 16
sessions), and 68 units are completely silent for a fifth (in 13 sessions). An earlier figure of "118 units, 14 of 16
sessions" used an unrecorded definition and is superseded. Turnover like this is a classic signature of probe drift or
sorting instability, and it is what exposed the bug fixed in D10.

**Estimator check.** This asks how well each method predicts future population activity, as held-out $R^2$ with
contiguous folds. The table gives mouse means as in the report, where RRR uses the session's shared penalty and the
other methods their best penalty (source: `results/estimator/*_d5.pqt`).

| Method | 0.5 s lag | 2 s | 8 s | 30 s lag |
|---|---|---|---|---|
| Full-rank ridge | 0.373 | 0.223 | 0.200 | 0.176 |
| Lagged RRR, 5 dimensions | 0.246 | 0.192 | 0.183 | 0.172 |
| PCA + ridge, 5 dimensions | 0.235 | 0.171 | 0.161 | 0.150 |
| Random, 5 dimensions | 0.162 | 0.133 | 0.121 | 0.118 |

As session means of each method's score at the session's shared penalty, the 0.5 s and 30 s values are 0.371 and
0.178 (ridge), 0.246 and 0.176 (RRR), 0.232 and 0.152 (PCA), and 0.163 and 0.121 (random); the conclusions are the same.
RRR beats PCA at every lag, by 0.011 at 0.5 s up to 0.022 at 30 s (all p at most 0.0053). At 30 s five dimensions
recover 96% of full-rank predictability, so what is predictable 30 s ahead is very low-dimensional. After removing
trial-locked responses, RRR's margin over PCA shrinks to 0.005 to 0.008, with intervals including zero at every lag: much
of what makes the predictive objective better than plain variance is task structure that recurs every trial.

**Other secondary measures.** Corrected previous-side AUC is roughly flat across lags (0.037 to 0.050). Current-side
decoding from the part of the 0.5 s subspace orthogonal to the 30 s subspace exceeds that from the reverse complement
(0.259 against 0.220; p = 0.016, uncorrected); prior decoding from the two complements does not differ (p = 0.39). The
chosen penalty multiplier was 0.1 in 9 sessions, 0.32 in 3, 0.032 in 2, 0.01 in 1 and 0.001 (the grid edge) in 1.

## Robustness

The d = 3 and d = 10 runs and the residual rerun were pre-registered sensitivity analyses; leave-one-mouse-out and
dropping DY_014 are post hoc (P1h). The table gives Holm-corrected p-values (sources: `results*/robustness/d5.csv` and
`results/stats/d{3,10}/primary.csv`).

| Variant | P1 geometry | P2 prior | P3 current side |
|---|---|---|---|
| Primary (5 dimensions, raw) | 0.0026 | 0.89 | 0.0061 |
| Trial-locked residuals | 0.013 | 0.996 | 0.0051 |
| 3 dimensions | 0.032 | 0.21 | 0.11 |
| 10 dimensions (12 sessions, 10 mice) | 0.0029 | 0.88 | 0.0059 |
| Leave one mouse out, worst case (raw) | 0.0051 | 0.95 | 0.012 |
| Leave one mouse out, worst case (residual) | 0.027 | 0.998 | 0.010 |
| Drop DY_014 (raw) | 0.0051 | 0.87 | 0.0051 |

The prior test is never significant in any variant, the current-side test fails only at d = 3, and the geometry test
survives every variant.

**DY_014** is the low outlier in the geometry figure. Its readouts are dominated by one cluster firing at about 141 Hz,
likely multi-unit, with a lag-1 autocorrelation of 0.95 in square-root counts (the session median is 0.39). In the last
quarter of the session that cluster's spike rate falls from about 164 Hz to 71 Hz (a 57% drop, or 40% on the
square-root scale the analysis uses), along with several other units. The cluster makes all of DY_014's subspaces
unusually reproducible. The mouse's effects point the same way as everyone else's, and dropping it changes nothing
material. The post hoc A16 step analysis (below) found that DY_014's session-time mode has one abrupt step at 43
minutes, coinciding with an amplitude event in a contributing unit.

## What changed after the first run (amendment D10)

While diagnosing two sessions with held-out $R^2$ near zero for every method, I found a bug. The z-score standard
deviation floor ($10^{-3}$) let a unit that was silent across a training fold but active in its test fold reach a
held-out z-variance of about $10^5$, so that one unit made up more than 99% of the pooled test variance. That corrupted
the cross-validated $R^2$ and, through it, the session ridge penalty. The floor is now the standard deviation of the
square-root count of a unit firing exactly at the 0.1 Hz inclusion threshold, 0.218 (every session's smallest
whole-session standard deviation is already 0.22 or more, so no unit's whole-session z-score is affected). The fix
changed the chosen penalty in 2 sessions in the raw run and 4 in the residual run at d = 5 (and in 4 of 16 sessions
at d = 3 and 4 of 12 at d = 10).

Raw d = 5 primary p-values and raw leave-one-mouse-out p-values did not move. These Holm p-values did: residual P1
0.048 to 0.013 and P3 0.012 to 0.0051; residual worst leave-one-mouse-out P1 0.092 to 0.027 and P3 0.024 to 0.010;
d = 3 P1 0.049 to 0.032. P2 changed slightly (residual 0.999 to 0.996, d = 3 0.23 to 0.21, d = 10 0.81 to 0.88) and
stayed far from significance. An earlier estimator result, "RRR beats full-rank ridge at 30 s" (ratio 1.13), was an
artifact of the bug. Pre-fix outputs are kept in `results/prefix_D10/` and `results_residual/prefix_D10/`.

## How strong is this, and what does it mean?

**The prior: no detectable rise.** The predicted rise of the prior with horizon does not appear in any variant: raw or
residual, any d, any left-out mouse, either decoder, or either detrend. The claim is limited to that. A modest rise
remains possible: the raw bootstrap upper bound is +0.002 (+0.032 without session `4d8c7767`, A19), the cosine-detrend rerun gives +0.020 [−0.025, 0.068], and
the prior is a small signal in MOs to begin with. Subspace-level prior estimates sit at the noise floor and are
decoder-dependent, so nothing is claimed about where in the population the prior lives, and no decrease with horizon is
claimed either. Comparisons of subspace scores with the full-population gate are only meaningful on a common decoder
scale; A16 provides one.

**P3: moderately strong, qualified.** It is robust to residualization and leave-one-out, but sensitive to d (fails at
d = 3) and to detrending (fails after the quadratic detrend), and its interpretation is weaker than the hypothesis:
long lags lose the stimulus; short lags are not specialized for it. That is close to what evoked responses lasting
under a second would produce.

**P1: significant but thin.** Most of it is "short-lag subspaces are reproducible across halves and long-lag ones are
not". It holds in the readout basis only, and the long-lag side of the contrast is a few degrees against a floor at
chance.

**What is interesting.**

1. At every horizon, the predictable structure in MOs is dominated by one direction associated with session time,
   which PCA, 0.5 s RRR and random subspaces also carry, rather than by the latent variable the mouse must track. The
   most plausible account is variance ranking: RRR keeps the directions that predict the most variance, the
   session-time mode is large and slow, and the prior is small, so with five dimensions the slow signal is selected first; if
   many units drift independently, slow variance can fill the other dimensions too. This account is a mechanistic
   interpretation of the selection pattern, not an experimentally identified cause, and the detrending check fits it
   only in part (see A16). A17 measures the sizes and timescales involved but does not establish the cause either.
   An earlier "static code" reading is superseded by the next point.
2. The design could not have distinguished a dynamical from a static code for the prior. A 30 s lag spans about six to
   eight trials (median stimulus-to-stimulus interval 3.9 s), while blocks last tens of trials (median 46 completed
   trials, from the interim trial tables). Any persistent representation of the prior is therefore predictable 30 s
   ahead whether or not it evolves; predictability at these horizons tests persistence and size, not dynamics.
3. A methodological lesson, specific to these acute recordings. Every low-dimensional summary (30 s RRR 0.84, 0.5 s
   RRR 0.82, PCA 0.80, random 0.64) is dominated by session-scale variation, long horizons only slightly more.
   Elapsed-time decoding next to PCA and covariance-matched baselines, pseudo-session nulls, split-half reliability
   against a covariance-matched chance level, and care with fold-wise normalization (the D10 bug) are all needed
   before reading such subspaces as cognition.

**Overall.** This is a carefully controlled negative result with a plausible but untested mechanism, which suits a
course project. It is not, on its own, a publishable discovery: it is one region in 13 mice, and the positive primary
findings are either expected (P3) or modest (P1). The open question is what the session-time mode is; the pilots below
address it.

## Limitations

The study has one dataset of acute recordings in 13 mice; the smallest attainable one-sided Wilcoxon p with 13 mice is
$2^{-13} \approx 1.2\times10^{-4}$. The neighbouring areas used in A15 share probes, sessions and mice with MOs. The
remaining limitations are these:

- Splitting sessions into halves confounds reproducibility with nonstationarity: a drifting signal looks unreliable
  partly because the halves differ in time.
- Ramp-shaped signals inflate correlations with anything that trends, and elapsed-time decoding interpolates on
  representations fit to the whole session.
- The drift flag cannot separate electrode drift from slow internal-state change.
- With a median task epoch of about 66 minutes, the 30 s lag leaves only about 130 non-overlapping windows per session
  (median 132), so long-lag fits are noisy by construction.
  **Erratum (2026-11-23, A17):** this is wrong. RRR uses every overlapping pair of 0.5 s bins (about 7,900 per session;
  a 240 s lag gives up 480 of them). The real limit on any slow signal is the number of blocks per session (about 13),
  the same at every lag.
- Decoders are linear, and the prior is read from one pre-stimulus window.
- Bootstrap intervals over 13 mice under-cover; the pilots and post hoc checks are exploratory and uncorrected; the
  detrended tests have limited power.
- One analysis decision (D10) was made after results were seen. It is a bug fix and is reported in full above.
- The 16 sessions replay only 5 distinct IBL pre-generated stimulus sequences (groups of 6, 5, 3, 1 and 1 sessions),
  so for the prior the 13 mice are not independent replicates. With the sequence as the unit (post hoc, A21 Stage 4),
  the registered P2 change is positive in 1 of 5 sequences (mean −0.039; exact sign-flip p = 0.78 for a rise).

## Pilot: is the slow mode recording drift or brain state? (amendment A12, pre-registered, run on PACE ICE)

The slow mode is the leading direction of the 30 s subspace, followed through the session in 30 s windows and
sign-aligned to increase with time. Three tests were written down on 17 November, before any probe-motion or pupil data
was downloaded, along with the rule for reading them. All values are mouse means from `results/pilot/summary_d5.json`
unless stated.

**Test 1: remove drifting units.** I kept only units firing at least 0.1 Hz in every fifth of the session. That left 13
of 16 sessions from 12 mice; three sessions fell below 20 stable units. Refitting from scratch, the 30 s subspace still
decodes elapsed time with $R^2$ 0.77, against 0.83 for the original fits in the same 13 sessions (0.84 over all 16;
PCA 0.72, random 0.50 in the refit). The drift flag still fires in 12 of 13 sessions, and the 0.5 s subspace still
contains 91% of the slow direction. The primary results are unchanged, as the table shows (Holm p).

| Primary test | Stable units | Original |
|---|---|---|
| Geometry | 0.002 | 0.003 |
| Prior | 0.97 | 0.89 |
| Current side | 0.027 | 0.006 |

Units entering and leaving the recording do not create the slow mode; by the pre-registered rule it "survives".

**Test 2: probe motion.** IBL's spike-sorting motion estimate for these insertions is small: the median range across a
session is 7.9 µm (1 to 19 µm at the extremes). The slow mode correlates strongly with each session's own motion trace
(mean absolute correlation 0.74 over sessions, 0.73 over mice), but just as strongly with *other* sessions' motion traces, so the session-permutation
correction is $-0.006$ (p = 0.39). After removing linear trends from both, the correction is +0.062 (p = 0.14). The
slow mode follows probe motion no more than any slowly trending signal would.

**Test 3: pupil.** 15 sessions had usable pupil traces. The real correlation (mean absolute 0.35 over sessions, 0.34 over mice) is again no larger
than with other sessions' pupil traces: correction $-0.001$ (p = 0.42), and $-0.004$ (p = 0.55) after detrending.

**Reading.** The pre-registered overall reading is "mixed or undetermined". The mode survives removal of drifting
units, but neither probe motion nor pupil explains its session-specific shape. The limitation that matters most became
visible only here: the slow mode is close to a straight ramp in most sessions, and any two slowly trending signals
correlate about equally well with a ramp, so a session-permutation test has little power to tell candidate causes
apart unless they produce different shapes. The pilot does make the simplest artifact story, units dropping out,
unlikely as the main cause. The literature review (`reports/Slow neural modes literature review.md`) motivated the
ramp-independent tests that followed.

## Second pilot: what produces the slow mode? (amendment A13, prospectively documented exploratory, run on PACE ICE)

This pilot used three lines of evidence that do not depend on matching one ramp to another. The tests and the rule for
reading them were committed on 21 November, before the engagement table or the full spike files were downloaded.
Values are from `results/a13/summary_d5.json` and the refits in `results_mua/` and `results_ampstable/`.

**Multi-unit activity, independent of spike sorting.** Every detected spike in the MOs depth span, whatever cluster or
quality label it was given, was binned into 50 µm depth channels, and the unchanged pipeline was refit with those
channels in place of units (15 sessions, 12 mice; one session had too few channels). The slow mode reappears almost
exactly: the median correlation between the multi-unit slow mode and the unit-based one, over 30 s windows, is 0.96.
The 30 s subspace decodes elapsed time with $R^2$ 0.74, against 0.88 for the unit-based fits in the same 15 sessions,
and the drift flag fires in all 15. So I found no evidence that cluster assignment produces the mode. In this
representation the stimulus-side effect disappears (Holm p = 1.0), which is expected when each channel mixes neurons
with opposite preferences; the geometry effect remains (p = 0.010).

**No signature of a rigid probe shift.** If the probe moved as a whole, the multi-unit loadings should follow the slope
of the depth profile. They do not detectably: the mean absolute rank correlation is 0.19, and the Fisher-combined p over
15 sessions is 0.25. That is absence of evidence for a rigid shift, in line with IBL's small motion estimates.

**Spike amplitudes change, in step with the mode.** Spike amplitudes are far from stable over a session. Of the 840
units with an amplitude estimate, 59% have a consistent amplitude trend (absolute rank correlation with time of at least
0.5). Among the 678 units with finite amplitude medians in both the first and last fifth, the median unit's amplitude changes by 15.6% in absolute value between the first and last fifth of the session (a
descriptive measure, not pre-registered), more often downward (median trend $-0.26$; a quarter of units lose 21% or
more). The documented test asked whether units whose amplitude shrinks are the units whose rate falls along the slow
mode. They tend slightly to be: across units within a session, the loading and the amplitude trend are positively
correlated (mean Fisher z 0.15, one-sided p = 0.029 across 13 mice).

**The strictest filter.** Only 5 sessions (5 mice) kept 20 or more units that are stable in both rate and amplitude. In
those, elapsed-time $R^2$ falls to 0.49, against 0.73 for the original fits in the same 5 sessions, and the drift flag
fires in 3 of 5; the rule reads this as "intermediate". PCA falls too (0.68 to 0.43), so part of the drop reflects
having fewer units, but part may reflect the mode living in unstable units. This is the main unresolved challenge to the
recording-cause analysis (see "Where the session-time mode stands").

**Engagement and satiety beyond the trend.** After removing a quadratic trend in time from each signal, the slow mode is
not tied to IBL's per-trial engagement probability (session-permutation p = 0.19) or to cumulative rewards (p = 0.12).
Two secondary hints are weak: in the 11 sessions (9 mice) where engagement genuinely fluctuates p = 0.049, uncorrected,
but the sign of the relationship is not consistent across mice (p = 0.95), and the satiety relationship leans positive
(sign-consistency p = 0.068).

**Documented reading, and its later correction.** The rule outputs "sorting artifact". It reaches that label through
its second branch: the amplitude-stable refit is not "survives", and the amplitude-loading test is significant. The
label is a misnomer, because the most direct sorting test, the multi-unit refit, reproduced the mode; the rule had not
anticipated amplitude loss acting through spike *detection* rather than cluster assignment. At the time I read the
evidence as a slow change at the electrode–tissue interface costing spikes at the detection threshold. **That reading
is superseded by A14**, which tested detection loss directly: the moment-to-moment amplitude-rate coupling has the
opposite sign to detection loss, correcting every unit for its own amplitude change leaves the mode largely intact, and
amplitude change is not concentrated early. The A13 amplitude-loading correlation is real but small.

## Third pilot: does amplitude loss account for the slow mode? (amendment A14, prospectively documented exploratory, run on PACE ICE)

**Question and design.** A13 left open whether shrinking spike amplitudes are enough to produce the slow mode. The
obvious correction, regressing each unit's rate on its amplitude over time and removing the fit, cannot fail: both
quantities are near-ramps, so it removes any ramp in any unit whose amplitude drifts, whatever the cause. The
documented design (`f3008e7`, committed before any of it was computed) instead estimates the coupling only from
co-fluctuations around the time trend, brackets the answer between a conservative and a maximal correction, and tests
whether amplitude change is concentrated early in the session. A local smoke run exposed two weaknesses, so two post hoc
checks were added and recorded before the ICE run (job 7241313; all 16 sessions and 13 mice). Values are from
`results/a14/summary_d5.json` (mouse means unless stated).

**Part 1: coupling beyond the trend.** Each unit gets a Poisson regression of its spike count in each 30 s window on its
relative spike amplitude in that window, with a quadratic in time as nuisance terms. Spike-detection loss predicts a
positive coefficient: smaller spikes, fewer detected. The coefficient is negative instead: the mean across mice is
$-1.54$ (median $-1.43$), only 27% of units are positive (session median), and the one-sided p for a positive coupling
is 0.99. With a degree-5 time polynomial it is $-1.92$ (p = 0.995). A coefficient of $-1.5$ means that in a window
where a unit's spikes are 10% smaller than usual, it fires about 16% more, since $e^{0.15} \approx 1.16$.

One known mechanism that could produce this sign is burst attenuation: spikes shrink during bursts and fast firing,
an effect of rate on amplitude. The post hoc check therefore used only isolated spikes, each at least 50 ms after the same unit's previous
spike (a median of 51% of each session's spikes, range 40 to 67%; per unit, a median of 69% of each unit's spikes,
`results/a14/isolated_per_unit.csv`, script 37; an earlier version said "46.5% of each unit's
spikes", but the stored fraction is one value per session, and 46.5% was the value of the session with the most
units). The coupling is still negative (mean $-1.32$, median $-0.97$, p = 0.98), so burst attenuation does not hide a
positive detection coupling, and it also does not explain the negative sign, which remains unexplained.

**Part 2: amplitude-corrected refits.** Each unit's counts were multiplied, window by window, by the factor

$$
f_u(t) = \exp\!\left(-\beta\, \tilde a_u(t)\right),
$$

where $\tilde a_u(t)$ is the unit's smoothed relative amplitude and $\beta$ a coupling coefficient, clipped to between
0.5 and 2, and the full pipeline was refit. The main measure is how well the 30 s subspace decodes elapsed time
relative to the original $R^2$ of 0.84 (all 16 sessions are kept, so this is also the same-session original). The
"residual ramp" column needs no refit: it projects the corrected data onto the original slow direction and gives the
session-median fraction of the original slope that remains.

| Correction | Coupling used | Elapsed-time R-squared (fraction of original) | Residual ramp | Drift flags | Reading |
|---|---|---|---|---|---|
| Conservative (prospectively specified) | session median of the fluctuation coupling | 0.85 (101%) | 1.00 | 13 of 16 | survives |
| Maximal (prospectively specified) | each unit's coupling with no time terms | 0.80 (95%) | 0.86 | 14 of 16 | survives |
| Slow-maximal (post hoc) | each unit's coupling on a 5.5 min smoothed amplitude | 0.78 (93%) | 0.85 | 14 of 16 | survives |

The conservative correction is not a test of detection loss: its coefficient is the session-median coupling, which is
negative, so it corrects in the wrong direction. The informative rows are the maximal ones. Removing from every unit
everything that moves with its own amplitude takes away about a seventh of the ramp, and the 30 s subspace still
decodes elapsed time at 93 to 95% of its original level. The primary tests are unchanged in every corrected copy
(geometry Holm p 0.0004 to 0.004; prior 0.63 to 0.73; current side 0.006 to 0.013).

**Part 3: timing.** For units with a consistent amplitude trend, an index compares the change in the first third of the
session with the change in the last third, from $-1$ (all late) to $+1$ (all early). Settling after insertion predicts
early change. The observed index is $-0.12$ (p = 0.75 for "early"): if anything, the change is later. The slow mode's
own index averages $-0.02$ across mice, but session values range from $-1$ to $+1$ (7 of 16 with a magnitude of 0.73
or more; several sessions are step-shaped), so this shows no consistent early or late concentration, not linearity.

**Reading.** The documented rule outputs "amplitude cannot account for the mode", because even the maximal correction
"survives". All three parts agree: the coupling has the wrong sign, even with isolated spikes; correction removes a
session median of about 15% of the ramp (mouse means 18 and 21%; up to 41% in single sessions, CSHL060 and DY_014); and the timing does not match settling. The A13 link between amplitude trend and slow-mode
loading is real but small, and is not the mechanism.

**Caveats.** Correction factors were clipped to between 0.5 and 2; about a third of units hit the clip in at least one
window in the maximal copies, so a unit that lost more than half its detected spikes to amplitude would be
under-corrected. Kilosort amplitudes are template scalings, not calibrated voltages, and the detection threshold acts
on whitened data. The task starts some minutes after insertion, so settling that ended before the task is invisible
here.

## Fourth pilot: other areas on the same probes, cross-area sharing and behaviour (amendment A15, prospectively documented exploratory, run locally)

**What was done.** Every frozen session's probes also pass through other brain areas, and their spikes were already
cached. For each session, the non-MOs area with the most good units was taken, and the unchanged pipeline (prior gate,
fits, decoding, statistics) was rerun on it. That gave 15 sessions from 12 mice (ZM_2245 had no other area with 20 or
more units) and nine areas: frontal cortex in 10 sessions (ACAd 1, ILA 2, PL 1, ORBl 1, ORBvl 3, AIv 1, MOp 1) and
lateral septum (LSr, 3) or striatum (CP, 2) in 5. All 15 were recorded on the same probes as the MOs units. The
criteria, the cross-area test and the behaviour tests were committed (`30d2c3f`) before any of this data was binned.
Values are from `results/a15/summary_d5.json` and `results_region2/stats/d5/`.

**Part 1: the core pattern is corroborated.** All four criteria written in advance hold (P1 and P3 significant, P2 not
significant, 30 s elapsed-time $R^2$ at least 0.5), as the table shows. The rule's label for this outcome is
"replicates", but because two criteria are lenient ("P2 not significant" is a null, and the elapsed-time threshold is
passed even by random subspaces, 0.56) and the areas share probes, sessions and mice with MOs, it is corroboration, not
replication.

| Measure | MOs (16 sessions, 13 mice) | Neighbouring areas (15 sessions, 12 mice) |
|---|---|---|
| Prior gate: median corrected R-squared (Fisher p) | 0.064 (1.2e-5) | 0.001 (0.002) |
| P1 geometry, Holm p | 0.0026 | 0.0037 |
| P1 cross-lag minus floor, 0.5 s and 30 s | 12.7° and 3.6° | 15.0° and 3.7° |
| P2 prior rises with lag, Holm p | 0.89 | 0.52 |
| P3 current side falls with lag, Holm p | 0.0061 | 0.012 |
| Elapsed-time R-squared: 30 s, 0.5 s, PCA, random (mouse means) | 0.84, 0.82, 0.80, 0.64 | 0.82, 0.78, 0.71, 0.56 |
| Drift flags | 14 of 16 | 14 of 15 |
| Nesting of the 30 s leading direction in the 0.5 s subspace | 0.92 | 0.92 |

The prior is barely present in these populations: the Fisher-combined gate p is 0.002, with 40% of sessions significant
on their own, but the median corrected $R^2$ is 0.001 against 0.064 in MOs. So these areas speak to "no detectable rise
with horizon" but not to where the prior lives.

**Part 2: the slow modes ramp together but do not share fluctuations.** Before detrending, the MOs and neighbouring-area
slow modes correlate strongly (median 0.94); two ramps always do. After a quadratic trend is removed from each, the
remaining fluctuations are not shared beyond the cross-session null: the corrected score averages 0.006 (one-sided
p = 0.48 across 12 mice) and the median detrended correlation is 0.07. Because the areas share a probe with MOs, a shared
fluctuation would not have shown a brain-wide state; its absence argues against a probe-level artifact about as much as
against a shared state, though these detrended tests have limited power.

**Part 3: no behavioural link beyond the trend.** Beyond a quadratic trend, the MOs slow mode does not track log reaction
time (p = 0.12) or accuracy (p = 0.34), and the signs are not consistent across mice (p = 0.50 and 0.38).

**Reading.** The project's main findings are not specific to MOs: in other areas on the same probes in the same mice,
long- and short-lag subspaces differ, the long-lag subspace is no better for the prior and worse for the current
stimulus, and a slow session-time mode dominates, nested inside the short-lag subspace. The pipeline also runs on
other areas without changes. Because the probes are shared, finding the mode again does not count against a
probe-level artifact, and this is not an independent replication.

## Post hoc follow-ups (amendment A16, run locally)

Four questions were added after all primary and pilot results were known. Each was written into `AMENDMENTS.md`
(`246fddb`) before it ran; all four are post hoc and exploratory. Values are mouse means from
`results/a16/summary_d5.json`, `results/a16/sessions_d5.csv`, `results/a16/steps_d5.csv` and the refits in
`results_detrend_q/` and `results_detrend_c/`.

**1. Remove the trend and refit: was the prior masked by the ramp?** Each unit's square-root activity was detrended,
either by a least-squares quadratic in time (removing a median 21% of binned variance) or by a cosine basis with periods
of at least 20 minutes (removing 26%), and the whole pipeline was refit unchanged. The trend is gone afterwards:
elapsed-time $R^2$ is negative for every subspace and no session is drift-flagged. The table gives the corrected prior
$R^2$ per subspace and the primary tests in each rerun.

| Subspace or test | Quadratic detrend | Cosine detrend |
|---|---|---|
| RRR 0.5 s | −0.002 | 0.031 |
| RRR 2 s | −0.054 | 0.043 |
| RRR 8 s | −0.003 | 0.037 |
| RRR 30 s | −0.015 | 0.051 [−0.000, 0.101] |
| PCA | 0.006 | 0.028 [0.004, 0.053] |
| Random | 0.006 | 0.020 |
| P2 change, 0.5 s to 30 s [95% CI] | −0.015 [−0.090, 0.047] | +0.020 [−0.025, 0.068] |
| Holm p for P1, P2, P3 | 0.0026, 0.58, 0.22 | 0.0007, 0.29, 0.0061 |
| Elapsed-time R-squared, 30 s and 0.5 s | −0.30 and −0.12 | −0.22 and −0.10 |

The reading rule written before running gave **not masked** for both: removing the trend does not make the prior rise
detectably with horizon. The two detrends disagree, however. With the cosine basis a small prior appears about equally
in every summary and P3 holds; with the quadratic the prior vanishes even at 0.5 s and P3 fails. So a modest rise is not
excluded by the cosine rerun, subspace-level prior estimates are fragile (moving by about ±0.05 across decoders and
detrends), and only "no detectable rise" holds in every variant. The cosine result fits the variance-ranking account
(once the ramp is gone, the prior is a small signal spread across directions). The quadratic result does not
contradict it: after the quadratic detrend, periods of 20 min or longer still carry a median 4.8% of z-scored
variance (IQR 2.9 to 5.9%), about 50 times the per-bin prior share, so that copy is still dominated by slow
variance (correction of 3 December 2026).

**2. A same-scale reference for the prior.** The full-population gate used a different decoder (Lasso, interleaved
nested cross-validation) from the subspace analysis, so subspace prior scores had no reference on their own scale. With
the subspace decoder (ridge, contiguous folds, the identical pseudo-sessions), the full population gives a corrected
prior $R^2$ of 0.159 (mouse mean; session median 0.108). On that scale the 0.5 s subspace scores 0.054, PCA 0.013 and
the 30 s subspace $-0.046$ (mouse means). *Corrected by A19 (25 November):* the mouse mean 0.159 is driven by one
session (`4d8c7767`, SWC_038, corrected score 1.59; without it 0.101), so the ratios first quoted here ("about a third",
"8%", "none") are not robust. By session medians, the summary A19 fixed in advance, the full population scores 0.108
(0.087 without that session) and the 0.5 s subspace, 30 s subspace and PCA capture 0.62, 0.06 and 0.18 of it (0.72,
0.17 and 0.25 without). See the A19 section. With the Findling decoder the full population scores 0.070
(mouse mean) and the subspaces 0.026 (0.5 s), 0.038 (30 s, about half) and 0.019 (PCA). The 30 s minus 0.5 s difference
is positive in 7 of 13 mice under the Findling decoder (median 0.001, two-sided p = 0.34) and in 4 of 13 under the ridge
decoder (median $-0.042$, p = 0.22). So "no detectable rise" holds under both decoders, while the fraction captured and
the ordering of subspaces depend on the decoder.

**3. Is the leading 30 s direction spatially reproducible?** For each session, the leading 30 s direction fit on each
half was compared across halves by absolute cosine, against chance from covariance-proportional random directions. The
table gives mouse means and one-sided Wilcoxon p-values for cosine above chance.

| Representation | Mean absolute cosine | Chance | p (above chance) |
|---|---|---|---|
| Readout (filter) weights | 0.21 | 0.15 | 0.32 |
| Loading weights | 0.19 | 0.15 | 0.37 |
| Activation pattern (Haufe et al. 2014) | 0.19 | 0.27 | 0.97 |
| Capture by the other half's 5-D subspace (descriptive addendum) | 0.21 | 0.15 | 0.21 |

None exceeds chance. (The activation-pattern baseline is covariance-proportional and itself biased toward high-variance
directions; the capture row, added after the cosines were seen, guards against leading directions swapping order between
halves.) The time course is a consistent ramp, but which units carry it appears to change within a session. That
points to unit-level nonstationarity rather than one coherent population state, and is consistent with the 30 s
split-half floor sitting at chance.

**4. The step sessions.** By the rule written in advance (a single 30 s window-to-window jump of at least 30% of the
mode's range), only DY_014 is a step session (a jump of 80% at 43 minutes); CSHL049's largest jump is 20%. At DY_014's
step, IBL's motion estimate barely changes (0.13 µm, 65th percentile of that session's changes), the three units
contributing most carry 48% of the jump, and one of them shows its largest window-to-window amplitude change of the
session at exactly that time (100th percentile). Reading: **artifact-consistent**. The step coincides with an abrupt
spike-amplitude change in a contributing unit, not with probe motion.

## Timescale follow-ups (amendment A17, post hoc, run locally)

After the talk, the instructor's questions ("trials or blocks?", "why not minutes?") and outside reviews pointed at
the timescale logic of the design. A17 was written into `AMENDMENTS.md` (`0dbca28`) before any of its neural-data
analyses ran; it is post hoc and exploratory, and its four tests are uncorrected. A dated review note (24 November,
`2b27bb6`) corrects two claims made on 23 November; the corrected versions are given here. Values are session medians
from `results/a17/timescales.json` and `results/a17/budget.json`, and mouse means from `results/a17/longlag_c.csv`,
`longlag_q.csv` and `longlag.json`, unless stated.

**Part 0: how long the prior stays predictable (task data only).** The question is how long the Bayes-optimal prior
remembers itself, compared with the lags tested and the block length. Its autocorrelation $\rho_\pi(\Delta)$ is the
correlation between the prior now and $\Delta$ later, and $\rho_\pi(\Delta)^2$ is the fraction of its variance that
could be predicted that far ahead. Per 0.5 s bin (the prior of trial $t$ assigned to the bins before stimulus $t$),
the fraction still predictable is 0.99 at 0.5 s, 0.88 at 8 s, 0.59 at 30 s, 0.27 at 60 s, 0.01 at 2 min and 0.04 at
4 min (where the correlation is slightly negative, because blocks alternate). The integrated timescale is 67 s (IQR
55 to 75 s across sessions). Counted per trial instead (one value per trial, added after the review so the result
does not depend on how the prior is spread over bins), it is 12.2 trials (IQR 10.9 to 13.8), and the
autocorrelation reaches zero after 27 trials. Converted with the median stimulus interval (3.9 s) the per-bin value is 16.9 trials, but with the mean interval
(5.1 s) it is about 13 trials, so the two measures agree; an earlier explanation (the prior being constant through
long inter-trial gaps) was an artefact of the conversion. For comparison, the median stimulus interval is 3.9 s, completed blocks last
a median of 46 trials (3.6 min; 215 blocks, but the 16 sessions use only 5 distinct pre-generated stimulus
sequences, so these are largely the same blocks counted again), and sessions last 66.5 min. The ≥ 20 min cosine detrend of A16 removes
a median 12% (range 4 to 45%) of the prior's own variance.

**Reading.** The prior forgets itself within one to two minutes, far less than a block, while a session-long ramp
stays predictable at every lag tested. Under a simple two-component picture (predictable variance as variance times
squared autocorrelation), the prior's predictable share relative to such a drift only falls with lag, so longer lags
should not help. This is a heuristic, not a property of the RRR objective; the calibrated simulation (A18 part A)
shows long lags can still favour the prior over short ones when moderate drift is present. The earlier claim
that blocks outlast the longest horizon still holds (a 30 s lag is about 8 trials), but the relevant timescale for
prediction is the prior's own, about 12 trials.

**Part 1: how large each source of activity is (descriptive).** On whole-session z-scored square-root activity, at
the population level (sums over units):

| Component | Session median [IQR] | How it is measured |
|---|---|---|
| ≥ 20 min component (cosine basis) | 22.6% [12.2, 28.3] | In-sample fit on all bins; not null-corrected |
| Same, quadratic trend | 17.2% [10.4, 22.5] | In-sample fit on all bins |
| Trial-locked responses (A11 GLM) | 8.6% [6.0, 10.3] | In-sample fit on all bins |
| Block prior, pre-stimulus windows (primary) | 0.20% [0.06, 0.34] | Cosine span removed; real minus pseudo-session median; positive in 14 of 16 |
| Block prior, per bin (secondary) | 0.09% [0.06, 0.17] | Cosine span and signed event kernels removed; pseudo-corrected; positive in 14 of 16 |

The prior is genuinely present but tiny. The shares are measured differently (all bins against pre-stimulus windows;
uncorrected against null-corrected), so they are not one additive budget. On the same bins, the per-session ratio of
the slow share to the per-bin prior share has a median of 124 (two sessions with a negative corrected prior share give
negative ratios); the honest summary is "about two orders of magnitude larger, under the
respective measurements".

A descriptive entry check compared the prior's predictable variance, estimated as its corrected per-bin sum of
squares times $\rho_\pi(\Delta)^2$, with the 5th eigenvalue of the ridge-RRR matrix in the same fit. The ratio has a
median of 0.05 (raw, 0.5 s), 0.14 (raw, 30 s), 0.13 (cosine-detrended, 0.5 s) and 0.66 (cosine-detrended, 30 s); it
is below 1 in 16, 16, 16 and 12 of 16 sessions. This was first described as an upper bound showing that the prior
"could not have entered" a rank-5 subspace. That claim is withdrawn (review note): $\rho_\pi^2$ is not an upper limit
on the prior's predictability from past activity, fitted directions mix components, the eigenvalues describe the
output side while the prior is decoded from the input side, and the corrected sum of squares is a noisy estimate. The
comparison only says the prior's predictable variance is small next to the dominant modes. The direction the prior
loads on is itself often strongly predictable: its total predicted variance exceeds the 5th eigenvalue in 8 to 14 of
16 sessions before correction, and in 2 to 7 after.

**Part 2: does any lag select the prior once the drift is removed?** Scripts 04 and 05 were refit with lags of 0.5 s
to 4 min on both A16 detrended copies, with each session's ridge penalty fixed to its A16 value. A reproduction check
passed first: per-session penalties, and real and null scores at the original lags, equal the A16 roots (largest
difference $2 \times 10^{-14}$). The table gives the corrected prior $R^2$ by lag (mouse means [95% bootstrap CI]).

| Lag | Prior still predictable (median) | Cosine-detrended copy | Quadratic-detrended copy | Fewest test pairs per fold |
|---|---|---|---|---|
| 0.5 s | 0.99 | 0.031 [−0.009, 0.073] | −0.002 [−0.035, 0.033] | 1291 |
| 2 s | 0.97 | 0.043 [0.002, 0.085] | −0.054 [−0.156, 0.027] | 1288 |
| 8 s | 0.88 | 0.037 [−0.004, 0.076] | −0.003 [−0.085, 0.059] | 1276 |
| 30 s | 0.59 | 0.051 [−0.000, 0.100] | −0.015 [−0.101, 0.053] | 1232 |
| 60 s | 0.27 | 0.049 [0.008, 0.091] | −0.018 [−0.128, 0.064] | 1172 |
| 2 min | 0.01 | 0.032 [−0.007, 0.072] | −0.010 [−0.061, 0.035] | 1052 |
| 4 min | 0.04 | 0.038 [0.002, 0.074] | 0.008 [−0.080, 0.074] | 812 |
| PCA | | 0.028 [0.004, 0.054] | 0.006 [−0.030, 0.042] | |
| Random | | 0.020 [−0.002, 0.042] | 0.006 [−0.016, 0.029] | |

Test-pair counts only confirm that every fold has data; consecutive pairs are strongly dependent, and inference is
over mice. Elapsed-time $R^2$ is negative for every subspace at every lag in both copies, so the trend stays removed.

The rule written in advance reads "band selection" only if, in both copies, the 60 s subspace beats both the 0.5 s
subspace and PCA (paired-null differences, one-sided Wilcoxon over 13 mice, p < 0.05). None of the four tests passes:

- cosine copy, 60 s over 0.5 s: 6 of 13 mice, p = 0.29;
- cosine copy, 60 s over PCA: 9 of 13 mice, p = 0.12;
- quadratic copy, 60 s over 0.5 s: 5 of 13 mice, p = 0.55;
- quadratic copy, 60 s over PCA: 6 of 13 mice, p = 0.53.

The reading is **no band selection**.

**Current side per lag (requested by A17 part 2, not reported until the audit of 3 December).** Corrected
current-side AUC (mouse means, 95% intervals; `results/a17/longlag_{c,q}.csv`). As in the registered data, it is
highest at 0.5 s, falls by about 0.05 by 2 s, and then stays flat to 4 min, below PCA and the random subspace.

| Subspace | Cosine detrend | Quadratic detrend |
|---|---|---|
| RRR 0.5 s | 0.260 [0.192, 0.326] | 0.218 [0.159, 0.276] |
| RRR 2 s | 0.214 [0.163, 0.268] | 0.180 [0.137, 0.223] |
| RRR 8 s | 0.211 [0.146, 0.281] | 0.167 [0.111, 0.232] |
| RRR 30 s | 0.200 [0.138, 0.268] | 0.182 [0.128, 0.240] |
| RRR 60 s | 0.189 [0.136, 0.243] | 0.169 [0.119, 0.221] |
| RRR 2 min | 0.190 [0.124, 0.258] | 0.153 [0.075, 0.227] |
| RRR 4 min | 0.204 [0.143, 0.266] | 0.171 [0.112, 0.233] |
| PCA | 0.265 [0.201, 0.327] | 0.224 [0.154, 0.294] |
| Random | 0.249 [0.180, 0.316] | 0.254 [0.196, 0.313] |

**A prediction not confirmed at this precision.** A17 predicted that the corrected prior would fall with lag, roughly following the fraction
still predictable, and reach about zero by 2 minutes. It did not. In the cosine copy it is flat at 0.03 to 0.05 from
0.5 s to 4 min (rank correlation with the predictable fraction −0.14, p = 0.76; quadratic copy −0.11), including at
lags where almost none of the prior is predictable, and close to PCA and random subspaces. The most plausible reading
is that the small prior signal in these subspaces is incidental, carried by any reasonable five-dimensional summary,
rather than selected through its predictability. The intervals (about ±0.05) cannot tell a flat line from a small
decline, and the two detrends still disagree about whether any prior survives at all.

**What A17 does and does not show.** It shows that the prior's memory is short (about 12 trials, or 67 s per bin), that its variance
is about two orders of magnitude smaller than the slow component under these measurements, and that lags up to
4 minutes on detrended data do not select it. It does not show that variance competition is the cause of the
original failure, or that the prior was mathematically excluded from the subspaces. The simulation and latent
model that followed are A18 (next section). The block-switch alignment (part 6) was not done and is dropped
(`AMENDMENTS.md`, notes of 25 November).

**Variance budget for the registered P2 test (added 5 December; from an outside review, reproduced here; post
hoc).** Under the same two-component heuristic (a signal with total variance V and lag autocorrelation rho adds about
rho² V to the ridge-RRR objective at that lag; not a bound when components mix), the prior could hardly have been
selected at 30 s:
- After subtracting what pseudo-session priors give by chance, the prior explains a median 0.21% of the variance of
  the z-scored activity over continuous bins.
- Its autocorrelation at 30 s is about 0.77 (median over sessions).
- Its contribution rho² V reaches the fifth eigenvalue of the population 30 s objective (same penalty as the
  registered fit) in only 3 of 16 sessions. In the median session it reaches 0.26 of it.

So the P2 null was close to predictable from the variance and persistence of the prior and the drift, before any
subspace was fitted. A positive P2 would likewise have shown only that the prior is persistent and large, not that a
prediction horizon shapes neural coding. P2 is therefore weak evidence about the hypothesis in either direction.
The calculation reads only the cached session files.

## Calibrated simulation: prior against drift (amendment A18 part A, post hoc, run locally)

A17 showed the prior is small and short-lived next to the slow component, but not that this causes the failure. A18
part A asks the causal question where the answer is known. Simulated sessions reuse each recorded session's task
(trial timing, stimulus sides, choices, outcomes, block probabilities, trial mask), its number of units and each
unit's firing rate, and encode a block prior, a slow drift, stimulus history, evoked and stimulus responses and noise
in Poisson spiking. The registered pipeline (rank-5 lagged RRR at 0.5 to 30 s, PCA, random subspaces, the same
z-scoring, folds, decoder and 200 pseudo sessions) is then run unchanged. The design, calibration rule and readings
were committed (`3a81ba1`) before any calibration or simulation outcome was computed; one control was added
(`2f7611d`) after calibration and before the sweep. Values are from `results/a18/` (`real_targets.json`,
`calibration.json`, `sim_seeds.csv`, `sim_cells.csv`, `sim_summary.json`); the figure is
`results/a18/a18_simulation.pdf`. Each condition has 32 seeds; seeds s and s + 16 reuse the same recorded task,
so there are 16 distinct tasks, and the two seeds of a task are correlated (for the full-population prior score, the
correlation ranges from −0.34 to 0.92 depending on the condition). Across conditions a seed shares its task, latent noise, most loadings,
pseudo sessions and fit seed; spike-level Poisson noise is not shared, and the no-history null condition draws
different evoked-response loadings. Task-level checks (averaging the two seeds of each task) are in
`results/a18/audit_checks.json` (stage `audit`, added after the AI-agent audit of 24 November).

**Calibration.** Six gains were tuned so that the medians of 16 simulated sessions (one per recorded task) match six
recorded session medians. All six were matched within 10%. Six gains fitted to six targets leave no degrees of
freedom, so the match holds by construction and does not test the model; the fixed settings (a slow noise with a
timescale of about 50 s, drift rank 3, drift spectrum decay 0.3, a one-trial stimulus memory) were not varied.

| Target (session median) | Recordings | Simulation |
|---|---|---|
| Full-population corrected prior R² | 0.108 | 0.111 |
| ≥ 20 min share | 22.6% | 22.5% |
| 5 to 20 min share | 4.7% | 4.7% |
| Trial-locked share | 8.6% | 8.6% |
| Previous-side AUC, full population | 0.563 | 0.558 |
| Current-side AUC, full population | 0.869 | 0.866 |

The per-unit drift regime matched its two drift targets within 10% as well. Not matched, reported: the leading
principal component carries 21% of variance in simulation (calibrated low-rank drift) and 16% in the recordings
(five components: 44% and 43%).
The calibrated history trace is tiny (gain 0.036 against 0.29 for the prior), because the prior alone already makes
the previous stimulus as decodable as in the recordings.

**Results.** Corrected prior $R^2$, raw pipeline: mean over the 16 tasks (the two seeds of each task averaged; equal to
the mean over 32 seeds) [95% interval resampling tasks, from `results/a18/task_intervals.csv`, script 26 stage
`task_intervals`, added 25 November; earlier versions of this table resampled seeds, which gives intervals that are
too narrow because the two seeds of a task are correlated].

| Condition | Full population | 30 s subspace | 0.5 s subspace | 30 s minus 0.5 s (P2-style) |
|---|---|---|---|---|
| Strong prior (x3), no drift | 0.632 [0.525, 0.741] | 0.537 [0.456, 0.615] | 0.449 [0.368, 0.533] | +0.089 [0.053, 0.130] |
| Calibrated prior, no drift | 0.170 [0.123, 0.221] | 0.069 [0.043, 0.097] | 0.019 [0.009, 0.031] | +0.050 [0.028, 0.072] |
| Low-rank drift x 1/3 | 0.174 [0.125, 0.228] | 0.047 [0.022, 0.071] | 0.019 [0.007, 0.033] | +0.027 [0.009, 0.046] |
| Low-rank drift x 1 (calibrated) | 0.167 [0.097, 0.252] | −0.006 [−0.047, 0.041] | −0.033 [−0.066, −0.002] | +0.027 [−0.009, 0.069] |
| Low-rank drift x 3 | 0.268 [−0.243, 0.948] | −0.205 [−0.518, 0.080] | −0.172 [−0.482, 0.113] | −0.036 [−0.107, 0.024] |
| Per-unit drift x 1/3 | 0.154 [0.093, 0.226] | 0.046 [0.017, 0.080] | 0.011 [−0.014, 0.034] | +0.036 [0.012, 0.062] |
| Per-unit drift x 1 | 0.063 [−0.080, 0.195] | −0.088 [−0.243, 0.048] | −0.038 [−0.107, 0.025] | −0.052 [−0.153, 0.037] |
| Per-unit drift x 3 | 0.084 [−0.373, 0.476] | 0.136 [−0.123, 0.371] | 0.028 [−0.267, 0.288] | +0.097 [0.027, 0.177] |
| No prior, no history (null) | −0.043 [−0.097, 0.008] | −0.036 [−0.073, 0.004] | −0.053 [−0.099, −0.010] | +0.017 [−0.010, 0.044] |
| No prior, history at calibrated strength | −0.012 [−0.060, 0.040] | −0.044 [−0.088, −0.003] | −0.056 [−0.093, −0.020] | +0.015 [−0.012, 0.045] |
| No prior, history alone matching the recordings | 0.078 [0.012, 0.154] | −0.010 [−0.063, 0.043] | −0.023 [−0.057, 0.010] | +0.016 [−0.026, 0.061] |
| Recordings (mouse means; full population from the post hoc A16 reference) | 0.159 (session median 0.108; 0.101 and 0.087 without `4d8c7767`) | −0.046 | 0.054 | −0.099 [−0.218, 0.002] |

**What it shows.**

1. *The positive control passes.* A strong prior is found by the full population and the 30 s subspace in all 32
   seeds, and the 30 s subspace keeps 85% of it.
2. *Without drift, the original hypothesis works in simulation.* At the recorded prior strength and no drift, the 30
   s subspace carries about 40% of the full-population prior score (capture 0.41 [0.31, 0.50], task-resampled) and beats the 0.5 s
   subspace (+0.050). A slow prior is preferred by long-lag prediction when nothing slower competes.
3. *Drift at the recorded strength removes the 30 s subspace's prior score, but not the long-lag advantage.* With
   low-rank drift calibrated to the recorded slow share, the 30 s subspace's prior falls to about zero (−0.006
   [−0.047, 0.041], task-resampled), and so do the 0.5 s, PCA and random scores, while the full population still decodes the prior
   (0.167, positive in 27 of 32). Post hoc, not a pre-set reading: the paired drop from no drift is positive in 23 of
   32 seeds; at the task level the 30 s score is positive in 14 of 16 tasks without drift and 8 of 16 at the
   recorded drift (`audit_checks.json`). (A Wilcoxon p = 0.002 quoted earlier treated the 32 seeds as independent; at the
   task level, averaging the two seeds of each task, the drop is positive in 13 of 16 tasks, one-sided Wilcoxon
   p = 0.003, so the drop survives the correct unit; correction of 3 December 2026.) A third of the drift cuts the 30 s
   score by about a third (0.069 to 0.047). But the 30 s subspace still beats the 0.5 s subspace in 21 of 32 seeds
   (9 of 16 tasks, chance level; P2-style change median +0.015 over the 32 seeds, +0.007 over the 16 tasks, mean +0.027
   [−0.009, 0.069] task-resampled, about the same as at a third of the drift), whereas
   in the recordings the change was −0.099. The pre-specified reading for the low-rank regime is therefore
   **"intermediate"**: the capture criterion is met, the change criterion is not. The A17 outcome table had no row
   for this reading, so any framing of the report around drift is a post hoc choice, and drift is not established
   as the cause of the recorded result. For the per-unit regime the reading
   is **"drift sufficient"**, but it is fragile: the capture ratio's interval is [−20.2, 18.2] (task-resampled) because the
   full-population score itself becomes unreliable (positive in only 19 of 32), the median change is −0.003 (16 of 32
   positive), the regime fits the recordings' profile poorly (point 5), and at three times the drift the 30 s
   advantage returns (+0.097 [0.027, 0.177], task-resampled). The per-unit regime's prior gain was not refitted when its
   drift gains were (`26_sim_A18.py`), so its prior is not of the recorded size: the full-population score was 0.240 at
   calibration (2.2 times the 0.108 target; `calibration.json`) and 0.063 in the sweep (note added 3 December 2026).
4. *Stimulus memory alone can mimic the prior score.* The pre-set reading B came out negative: at the history
   strength fitted jointly with the prior (gain 0.036), memory with the prior removed gives no leak (−0.012, positive in 16 of 32), and
   the null is calibrated (no prior, no history: −0.043, positive in 13 of 32; the baseline is below zero because raw
   out-of-fold R² is strongly negative and the pseudo-session distribution is skewed). The added reading B2 (written
   after calibration, before the sweep) asks the no-prior case: no prior at all, and a one-trial stimulus memory strong enough to give
   *all* of the recordings' previous-side decodability on its own (gain 0.061; in the calibrated model with a prior,
   the prior accounts for most of it). This is the case the recordings would be in if MOs carried no prior. That
   gives a corrected full-population prior score of 0.078 [0.012, 0.154; task-resampled], positive in 24 of 32 seeds (12 of 16
   tasks, p = 0.038, borderline; one post hoc condition among many uncorrected readings). Against the recordings'
   session median (0.108), the like-for-like comparison is the simulated median: 0.075 over 32 seeds (69%) or 0.059
   over the 16 tasks (55%). An earlier version quoted 72%, which divided the simulated mean (0.078) by the recorded
   median; simulated means run above medians (at calibrated drift the prior condition has mean 0.167 and median 0.137 over tasks). Against the
   simulation's own calibrated-prior condition (0.167) it is 47%. Against the mouse mean it was quoted as 49% of 0.159,
   a reference A19 shows is inflated by one session. Reading B2: **history alone can mimic the prior score**. The
   pseudo-session null redraws the block sequence, so it does not protect against neurons that remember the real
   stimuli; memory raises the corrected score relative to the null baseline, and makes it positive only when strong
   enough. This is a known concern for prior decoding (the ideal observer's prior is itself a function of past
   stimuli, and subjective priors are commonly modelled as kernels over past events), not a new finding. It depends on
   the memory kernel: the one-trial memory assumed here lies inside the control's five-trial window, and a longer real
   memory would both mimic the prior more and escape the control.
5. *The profile comparison does not show that a prior is needed.* At calibrated low-rank drift, 6 of 8 pre-set
   features fall inside the recordings' 95% intervals (7 of 8 without session `4d8c7767`, A19), including
   elapsed-time decoding (30 s 0.79 against 0.84; PCA 0.75 against 0.80; random 0.65 against 0.64) and the near-zero
   30 s, PCA and random prior scores. But conditions with no prior match about as well (strong history alone 6 of 8;
   calibrated history 5 of 8; no prior and no history 5 of 8; `results/a19/profile_all_cells.json`), and every condition misses the two features that discriminate: the recordings'
   positive 0.5 s prior score (0.054) and their negative P2 change. Per-unit drift matches 2 of 8 (its elapsed-time
   decoding is too high, 0.92). A match shows the mechanism *can* produce much of the recorded pattern, not that it
   *does*.
6. *The history-controlled score removes stimulus memory, but also most of a genuine prior.* Regressing each target
   on its own previous 5 sides removes the history leak (calibrated history: positive in 13 of 32, the cell the
   pre-set validity rule uses; history alone: −0.017, positive in 17 of 32), and by the pre-set rule the score is
   valid (23 of 32 positive with the prior and no drift). It has little power because the ideal observer's prior is
   largely a linear function of the last 5 sides (in-sample R² 0.81, median over sessions; `results/a19/prior_history.json`):
   with a genuine prior and no drift the controlled score is 0.026 against 0.170 uncontrolled (about 85% removed), and
   at recorded drift it is positive in only 18 of 32. In the recordings it is −0.061 (session median; 6 of 16
   sessions positive, one-sided Wilcoxon p = 0.70; −0.050 without `4d8c7767`), **indistinguishable from zero**.
   Medians of 16 simulated sessions rarely fall that low at the calibrated drift (`audit_checks.json`: probability
   0.002 to 0.01 when drawing 16 of the 32 seeds at random, and below 0.001 when drawing one seed per task, except
   per-unit drift, 0.12 and 0.015), but this mainly reflects that the simulator varies less across sessions than the
   recordings on this score (interquartile range −0.135 to 0.125 recorded, −0.04 to 0.06 simulated at calibrated
   low-rank drift), so it is not evidence of anything the recordings do. (An AI-agent check outside the repository
   found a small negative bias in the control from fitting the history regression on the whole session; it was not
   committed and is not quantified here.)
7. *Detrending partly restores the 30 s prior* (cosine detrend, calibrated low-rank drift: 0.021 [−0.015, 0.059], seed-resampled, so too narrow;
   per-unit 0.045), at magnitudes like the recordings' cosine copy in A16/A17 (0.03 to 0.05).

**Recommendation for the latent model.** The pre-set rule says proceed (positive control passed, history control
valid with 23 of 32, and the full population decodes the prior in 27 of 32 seeds at recorded drift, so there is
something for a model to find). The results qualify that. A stimulus memory alone, in the no-prior case, produces a
prior score of comparable size to the recorded one; the only control that removes it also removes most of a genuine
prior; and the recordings' controlled score is indistinguishable from zero. A real-data latent-model result
would therefore be hard to read either way. A18 already requires part B's own simulation gate first; in addition
(post hoc, proposed here), the model should go to the recordings only if its readout separates "prior with drift"
from "history alone" in simulation. That gate was then run (below) and failed, so the latent model stops here.

**Latent state-space model on the simulated sessions (A18 part B).** One bounded test, specified and committed
before any result (`1a233eb`), with a stopping rule: a trial-indexed linear-Gaussian latent model (8 latents with
their own timescales; known inputs: the slow cosine drift basis and the previous trial's stimulus, choice and reward)
was fitted to the pre-stimulus windows, and the prior was decoded from each trial's own latent estimate with the same
decoder and pseudo sessions. Gate, at the task level (16 tasks): B1, with calibrated drift the score must be positive
in at least 12 tasks and at least half the full-population score; B2, with stimulus memory alone it must not be. Values
from `results/a18/lds_gate.json` and `lds_sim_seeds.csv`.

| Condition | Latent-model score (mean) | Tasks positive | Full population |
|---|---|---|---|
| Calibrated prior, no drift | 0.026 | 13 of 16 | 0.170 |
| Low-rank drift x 1 | −0.003 | 8 of 16 | 0.167 |
| No prior, memory alone matching the recordings | −0.020 | 6 of 16 | 0.078 |
| No prior, no memory | −0.025 | 6 of 16 | −0.043 |

B1 fails, so the reading is **"does not retain the prior under calibrated drift: stop"**. The model is not fooled by
stimulus memory, but it also keeps little of a genuine prior even without drift (0.026 against 0.170, about 15%), so
its failure under drift says little about drift specifically. No positive control was run for this model, and B1's
threshold (half the full-population score) is above what lagged RRR itself captures at 30 s without drift (0.41). The
conclusion is limited to this specification (these inputs and the single-trial readout). An explanation offered in the
result note (the previous-stimulus input absorbing prior-related activity) is **untested**: an AI-agent diagnostic
outside the repository subtracted only the drift inputs at readout and recovered little, but the latents were fitted
with the previous-side input present, so that check cannot detect the mechanism (this file said "not supported" until
25 November; see `AMENDMENTS.md`, note 10). The readout also discards the per-latent dynamics, by design (smoothing
could manufacture a prior from stimulus memory), so the test is close to factor analysis with regressors. No latent model is run on the recordings and no variant is tried. See
`AMENDMENTS.md` (A18 part B result note and the notes of 25 November).

**AI-agent audit (24 November).** Two AI-agent reviewers (Claude subagents, briefed without the main session's
conclusions; not human review) audited the part A code and claims.
They found no leak of the current trial's stimulus into the pre-stimulus window and no decoder or target leakage, and
they reproduced every number except those corrected above. Counting at the task level (16 tasks, one-sided binomial)
the pre-set readings stand: positive control 16 of 16 tasks; full-population prior at calibrated drift 16 of 16;
history control with a prior and no drift 13 of 16 (p = 0.011), with calibrated history and no prior 7 of 16; history
alone mimicking the prior 12 of 16 (p = 0.038, borderline). Task-resampled intervals for the full-population score are 19 to 39% wider than the seed-resampled ones in most
conditions with a prior (not at three times the drift, where the widths are about equal), and narrower in some
others (for history alone, 0.012 to 0.154 as in the table). Wording that overstated the drift result, the
history result and the pairing was corrected after the audit (`AMENDMENTS.md`, A18 audit note).

**Withdrawn metric.** The ground-truth "capture" of the true prior direction is uninterpretable (it reports 0.53 in
the no-prior condition; see the A18 notes in `AMENDMENTS.md`) and is not used.

## Sensitivity to one session (amendment A19, post hoc, run locally)

Session `4d8c7767` (SWC_038, 128 units) has corrected scores outside any plausible range: 1.59 for the
full-population prior in the post hoc ridge reference and −6.30 for the history-controlled score. The corrected score
(real R² minus the median R² of 200 pseudo sessions) has no upper bound of 1 when both terms are strongly negative,
which happens when a weakly regularised decoder extrapolates across contiguous folds. A19 was specified and committed
(`9cd4a62`) before any number was computed; it fixed in advance that the registered P2 result is not changed, that
every variant is reported, and that session medians become the primary summary for post hoc descriptive quantities
built on the corrected score. Values are from `results/a19/sensitivity.json`.

| Quantity | With the session | Without it |
|---|---|---|
| Registered P2, mouse-mean change (30 s minus 0.5 s) | −0.099 | −0.079 |
| Registered P2, one-sided Wilcoxon p over mice (Holm-adjusted the same) | 0.892 | 0.793 |
| Registered P2, mice with a positive change | 4 of 13 | 5 of 13 |
| Post hoc ridge reference, full population, mouse mean | 0.159 | 0.101 |
| Post hoc ridge reference, full population, session median | 0.108 | 0.087 |
| 0.5 s subspace as a fraction of the full population (session medians) | 0.62 | 0.72 |
| 30 s subspace as a fraction (session medians) | 0.06 | 0.17 |
| PCA as a fraction (session medians) | 0.18 | 0.25 |
| Strong history-alone score as a fraction of the session-median reference | 72% | 89% |
| Recordings' history-controlled session median | −0.061 | −0.050 |
| Low-rank profile features within the recordings' intervals | 6 of 8 | 7 of 8 |

The registered conclusion does not depend on the session (its own P2 value, −0.27, is the fourth lowest of 16, not
extreme). The post hoc reference and the ratios built on its mouse mean do. On session medians the 0.5 s subspace
carries most of the full-population score and the 30 s subspace little. Dropping the session would move the
simulation's calibration target for the full-population prior score from 0.108 to 0.087 (−19%; the other five
targets move by 10% or less); the simulation was not re-run. Only this session exceeds 1 in absolute value in the
files checked.

## Long horizons and the open checks (amendment A20, post hoc, run locally)

A20 was committed (`9cdd449`) before any of its outcomes was computed. It tests the report's explanation of the
failed P2 at horizons where it could be tested, and runs checks proposed earlier but never run. It changes no
registered result and no earlier reading. Everything below ran unattended overnight on 1 December
(`scripts/run_A20_overnight.sh`). All outputs are in `results/a20/` unless stated. Every reproduction check passed
before anything was read.

### Part 1: the calibrated simulation at horizons to 4 min

Source: `sim_longlag.json`, `sim_longlag_cells.csv` (per-seed rows in `sim_longlag_seeds.csv`). The A18 simulated
sessions (seeds 1000 to 1031, two per recorded task) were reanalysed at horizons 0.5, 2, 8, 30 s and 1, 2, 4 min.
At the registered horizons, all 256 rows equal `results/a18/sim_seeds.csv` exactly. Values are task means of the
corrected prior R², with the tasks positive (of 16) in parentheses.

| Horizon | No drift | Drift 1/3 | Drift 1x | No prior, strong memory | No prior, no memory | 3x prior, no drift |
|---|---|---|---|---|---|---|
| 0.5 s | 0.019 (11) | 0.019 (11) | −0.033 (5) | −0.023 (6) | −0.053 (7) | 0.449 (16) |
| 2 s | 0.074 (15) | 0.048 (14) | −0.003 (7) | −0.007 (8) | −0.028 (7) | 0.543 (16) |
| 8 s | 0.086 (15) | 0.048 (13) | −0.010 (7) | −0.014 (8) | −0.041 (5) | 0.542 (16) |
| 30 s | 0.069 (14) | 0.047 (13) | −0.006 (8) | −0.010 (8) | −0.036 (5) | 0.537 (16) |
| 1 min | 0.053 (15) | 0.053 (14) | −0.008 (7) | −0.004 (9) | −0.035 (5) | 0.505 (16) |
| 2 min | 0.033 (15) | 0.036 (14) | −0.004 (9) | −0.001 (9) | −0.022 (6) | 0.280 (16) |
| 4 min | 0.031 (13) | 0.039 (14) | 0.009 (9) | 0.001 (9) | −0.012 (9) | 0.316 (16) |
| Full population | 0.170 | 0.174 | 0.167 | 0.078 | −0.043 | 0.632 |

Readings fixed in advance:

- **R1 (validity).** With no prior and no memory, at most 9 of 16 tasks are positive at any horizon, so every
  horizon is valid to read.
- **R2 (drift 1x).** No long horizon (1, 2 or 4 min) carries the prior. "Supported: no long horizon carries the
  prior under calibrated drift."
- **R3 (no drift).** The 30 s score exceeds the 2 min and the 4 min scores in 13 of 16 tasks each. "Supported:
  without drift, prior content falls from 30 s to 2 and 4 min."

Descriptive results:

- **The no-drift profile.** It rises from 0.5 s to a peak near 8 s, then falls. Its Spearman correlation with the
  prior's squared autocorrelation is therefore only 0.18 (0.64 for the 3x prior).
- **The cosine-detrended copies.** With drift 1x, these score 0.002 to 0.021 at every horizon (7 to 10 tasks
  positive). The recordings' cosine-detrended copy scores 0.03 to 0.05 (A17).

### Part 2: the raw recordings at horizons to 4 min

Sources: `longlag_roots.csv`, `longlag_roots.json` and `longlag_geometry.csv`; the fits are in
`results_a20_longlag_raw/`. Reproduction against `results/` passed: the alphas are equal, and the largest score
difference is 4e-14.

The pre-set reading is "no band selection". At 60 s, the prior minus its 0.5 s value is −0.106 (one-sided Wilcoxon
p = 0.95), and the prior minus PCA is −0.081 (p = 0.85).

All values are mouse means. Corrected prior R² is given with its 95% CI.

| Horizon | Corrected prior R² | Current-side AUC gain | Elapsed-time R² | Mice above 0.5 s |
|---|---|---|---|---|
| 0.5 s | 0.054 [0.005, 0.105] | 0.218 | 0.821 | |
| 2 s | −0.027 [−0.121, 0.058] | 0.161 | 0.834 | 5 |
| 8 s | −0.057 [−0.179, 0.055] | 0.144 | 0.839 | 6 |
| 30 s | −0.046 [−0.156, 0.060] | 0.158 | 0.841 | 4 |
| 1 min | −0.057 [−0.168, 0.047] | 0.150 | 0.842 | 5 |
| 2 min | −0.002 [−0.067, 0.060] | 0.155 | 0.842 | 2 |
| 4 min | −0.056 [−0.163, 0.038] | 0.175 | 0.840 | 2 |
| PCA | 0.013 [−0.028, 0.046] | 0.240 | 0.800 | |
| Random | −0.030 [−0.062, 0.001] | 0.218 | 0.641 | |

Geometry, as mean principal angles:

- **Split-half angle within a horizon.** 58.9° at 0.5 s, 65.3° at 2 s, and 68.0° to 68.6° from 8 s to 4 min.
- **Angle from each horizon to the 0.5 s subspace.** 67.2° to 72.4°.
- **References.** Uniformly random 5-dimensional subspaces sit 73.5° apart. The covariance-matched chance used for
  P1 is 67.9°, and it is the relevant floor.

The detrended copies' current-side gain is 0.19 to 0.21 (cosine) and 0.15 to 0.18 (quadratic) at long horizons.
Their elapsed-time R² is negative there, because detrending removed the time signal.

### Part 3: power and intervals for the registered P2

Sources: `power_intervals.json` and `power_curve.csv`. The 13 registered mouse values were reproduced exactly.

**Power.** Each draw resamples 13 mice with replacement, after the recorded values are centred and a true rise δ is
added; there are 10,000 draws. The test is the registered one-sided Wilcoxon, at p < 0.05. Holm correction gives
identical numbers, because P2 has the largest p.

| True rise δ | Power, centred at mean (primary) | Power, centred at median |
|---|---|---|
| 0 | 15.6% | 4.3% |
| 0.05 | 27.4% | 16.2% |
| 0.10 | 48.5% | 25.3% |
| 0.15 | 75.3% | 41.1% |
| 0.20 | 86.8% | 69.1% |

Power first reaches 80% at δ = 0.19 when the values are centred at the mean. Centred at the median, it does not
reach 80% by 0.20 (69%); centred at the Hodges–Lehmann estimate (the pseudo-median the Wilcoxon test targets; audit
of 3 December) it rejects 5.1% at δ = 0 and gives 68% at 0.20. The headline is therefore "below 80% up to 0.20". The recorded values are skewed: centring at the mean leaves their median positive, so that version
rejects 15.6% of the time at δ = 0. The median-centred version is the better-calibrated of the two.

For comparison, the full population's own prior score is 0.108 as a session median.

The simulated per-session changes (13 distinct tasks per draw) give:

| Simulated condition | Mean change | SD of the per-session change | Power |
|---|---|---|---|
| No drift | +0.050 | 0.049 | 100% |
| 3x prior | +0.089 | 0.104 | 100% |
| Drift 1/3 | +0.027 | 0.050 | 58% |
| Drift 1x | +0.027 | 0.112 | 15% |

The recorded SD over mice is 0.211.

**Intervals for the mean change:**

| Interval | Lower | Upper |
|---|---|---|
| Percentile bootstrap (registered) | −0.218 | 0.002 |
| t | −0.226 | 0.029 |
| BCa | −0.243 | −0.012 |

The Hodges–Lehmann estimate of the median change is −0.045, with interval [−0.223, 0.027].

**Coverage.** A double bootstrap (2,000 by 2,000) treated the 13 recorded values as the population. The percentile
interval covered the true mean 90.5% of the time, and the t interval 92.3%.

**Crash and deviation.** The first run crashed after writing `power_curve.csv`, on a lookup at δ = 0.025 (the
amendment named that value, but it is not on the 0.01 grid). The stage was finished from the saved curve; see the
`ANALYSIS_LOG.md` note of 1 December.

### Part 4: longer stimulus memory

Sources: `memory_calibration.json`, `memory_calibration_trace.csv`, `memory_seeds.csv` and `memory.json`. Each
condition has no prior, and the memory gain was refitted so that previous-side decodability matches the recordings.

| Memory length | Calibrated gain | Fraction of target | Full-population prior score (tasks positive) | Fraction of recorded 0.108 | History-controlled score (tasks positive) | M1 mimics | M2 escapes control |
|---|---|---|---|---|---|---|---|
| 1 trial (A18) | 0.061 | — | 0.078 (12) | 72% | −0.017 (8) | (A18: yes) | no |
| 3 trials | 0.061 | 94% | 0.037 (10) | 34% | −0.011 (5) | no | no |
| 6 trials | 0.089 | 96% | 0.171 (13) | 158% | 0.003 (8) | yes | no |

- **What the history control can exclude.** The history control (the last five sides regressed out of the target)
  removes memories up to six trials long (a post hoc inference from M2 not being met, at the calibrated gains only).
- **A recorded value the simulation does not match.** The recordings' history-controlled median is −0.061. In no
  simulated condition, with or without a prior, did a median over 16 sessions fall that low (probability 0 in 20,000
  draws).

### Part 5: the latent model without trial-history inputs

Sources: `lds_refit.json` and `lds_refit_seeds.csv`. This is the A18 part B model with only the cosine drift
inputs. Values are task means of the all-latent readout, with tasks positive (of 16) and the full population.

| Condition | Inputs | Latent readout | Tasks positive | Full population |
|---|---|---|---|---|
| 3x prior, no drift | drift only | 0.489 | 16 | 0.632 |
| 3x prior, no drift | drift + history (original) | 0.418 | 16 | 0.632 |
| No drift | drift only | 0.113 | 15 | 0.170 |
| Drift 1x | drift only | 0.022 | 10 | 0.167 |
| No prior, strong memory | drift only | −0.002 | 7 | 0.078 |
| No prior, no memory | drift only | −0.018 | 7 | −0.043 |

- **Readings.** The positive control passed, the null check passed and B2 passed. B1 failed (0.022, against a
  threshold of 12 tasks and half of 0.167), so the stage `lds_real` stopped. The model was not applied to the
  recordings.
- **What changed from A18.** With the history inputs, A18 kept 0.026 without drift. So the inputs did absorb most of
  the prior, but removing them does not rescue the model under drift of the recorded size.

### Part 6: subspaces fitted inside the decoder's folds

Sources: `infold.json` and `infold_sessions.csv`. The same code with the whole-session subspaces reproduced
`results/decoding` (largest difference 4e-15). All values are mouse means with 95% CI.

| Feature set | Whole session | In fold |
|---|---|---|
| 0.5 s | 0.054 [0.005, 0.105] | 0.007 [−0.060, 0.074] |
| 30 s | −0.046 [−0.154, 0.060] | −0.210 [−0.543, −0.003] |
| PCA | 0.013 [−0.028, 0.045] | 0.024 [−0.007, 0.055] |
| 30 s minus 0.5 s (paired null) | −0.099 [−0.217, −0.001]* | −0.212 [−0.509, −0.029] |

\* The registered interval for the same 13 values is [−0.218, 0.002]; the upper end falls just above or just below
zero depending only on the bootstrap seed, so "includes zero" is not a stable property of this interval.

- **Reading.** "Whole-session fitting does not explain the negative P2": the in-fold change has 4 of 13 mice
  positive (one-sided p = 0.97).
- **One session dominates the in-fold mean.** NYU-30 scores −1.83, an example of the unbounded corrected score. The
  session median of the change is −0.070.

### Task-data sources of the prior's memory (script 30, post hoc, written after the A20 commit)

Sources: `task_sources.json` and `task_sources.csv`. These are session medians.

| Quantity | Value |
|---|---|
| Prior's integrated timescale | 12.2 trials |
| True block probability's integrated timescale | 13.6 trials |
| Prior with the block regressed out: timescale | 2.8 trials |
| Prior with the block regressed out: share of the prior's variance | 24% |
| Correlation, prior with block probability | 0.87 |
| Correlation, prior with mean of the last 5 sides | 0.89 |
| Correlation, block probability with mean of the last 5 sides | 0.77 |
| Effectively independent prior values per session (trials divided by twice the timescale) | 30 (all trials; about 22 over the decoded trials) |

The prior's short memory therefore comes mainly from blocks alternating, not from updating after each stimulus.

## Redesigned horizon test (A21, post hoc, prospectively documented)

**Question and why it was asked.** An independent review on 3 December argued that the registered design could not
have detected the hypothesised effect even if it exists. Lagged RRR keeps the directions that predict the most
variance, and the prior is a tiny share of the population's variance (a median 0.27% of pre-stimulus variance after
the pseudo-session correction, against 25% for a cubic trend in elapsed time). The registered decoder applied to a
five-dimensional subspace is noisier than the signal it is meant to measure (the pseudo-session interquartile range is
0.16 to 0.23, against a full-population prior score of 0.064). And 13 mice on 5 shared stimulus sequences are too few
replicates. A21 therefore asks the horizon question again with every one of those problems addressed in advance, and
fixes the rules before any outcome (`AMENDMENTS.md`, A21 pre-registration, commit `4043dba`). The registered P1 to P3
results are not re-tested and stand.

**Design in brief.**
- *Nuisance removal.* Each unit's activity is first regressed on slow functions of elapsed time (cosines with periods
  of 20 min or more) and on the stimulus, movement and feedback events. This removes a median 40% of the variance in
  the development sessions.
- *Objective.* Lagged ridge canonical correlation (O-CCA-nr) replaces lagged RRR. It ranks directions by how well the
  present predicts the future relative to each direction's own variance, that is by persistence, so a small but
  long-lasting signal can outrank a large but short-lived one. The registered RRR, on the raw data (O-RRR) and on the
  nuisance-removed data (O-RRR-nr), is kept for comparison.
- *Horizons.* 0.5 s to 4 min (ten values).
- *Decoders.* Four ways to score how much of a target a subspace carries: D0, the registered decoder; D1, the same
  ridge decoder with interleaved chunked folds, a 3-trial gap and slow trends removed inside each training fold;
  D2, the correlation between the D1 predictions and the target within each test fold; and CAP, the share of the
  target's population coding direction that lies inside the subspace.
- *Targets.* The Bayes-optimal prior; the mean of the last six stimulus sides (a pure stimulus memory); the block
  probability after removing what the last six sides explain (block information beyond recent memory); and the
  current side, scored as the gain in AUC over a model that knows only the mouse's choice.
- *Outcome per pair.* For each target, objective and decoder, the slope of the pseudo-corrected score against log2
  of the horizon over 0.5 to 60 s.
- *Hypotheses.* H1, the prior's slope under O-CCA-nr is positive; H2, the current side's slope is negative; H3, the
  prior's slope is larger under O-CCA-nr than under O-RRR. Each is a one-sided Wilcoxon test over mouse means, with
  Holm correction over the three. A reading of "supported" also needs a 95% interval over stimulus sequences that
  excludes zero.
- *Sample.* A new pool of 465 (session, region) pairs from 162 sessions and 74 mice in 119 regions. No mouse from the
  development set is included, and the pool uses 12 distinct stimulus sequences.

### Simulation gate

**What was done.** Before any real-data A21 number was computed, the full analysis was run on 384 simulated sessions
built from the A18 simulator. Each simulated session copies one of the 16 recorded tasks; 4 seeds were run for each
task in each of 6 conditions:
- a calibrated prior with no drift;
- a calibrated prior with low-rank drift of the recorded size;
- a calibrated prior with per-unit drift;
- no prior, but a strong one-trial stimulus memory;
- no prior, but a six-trial stimulus memory at the A20 gain;
- neither a prior nor a memory.

Every drift-bearing condition except the first carries the same low-rank drift. Rejection rates of the H1 test come
from 1,000 resampled datasets of 74 simulated mice each. The rules, fixed in advance:
- G0, the positive control: O-RRR must detect the prior's rise without drift for at least one decoder.
- G1, eligibility: a decoder qualifies only if its O-CCA-nr false-positive rate is at most 0.07 in each of the three
  no-prior conditions.

**Findings.**

| Decoder | G0: O-RRR detects a rise without drift | O-CCA-nr false positives: six-trial memory | one-trial memory | nothing | O-CCA-nr power: prior with low-rank drift | prior with per-unit drift |
|---|---|---|---|---|---|---|
| D0 (registered) | 1.00 | 0.99 | 0.64 | 0.04 | 0.94 | 0.01 |
| D1 (chunked, detrended) | 0.93 | 0.69 | 0.67 | 0.07 | 0.64 | 0.02 |
| D2 (fold-centred correlation) | 1.00 | 0.99 | 0.63 | 0.07 | 0.89 | 0.15 |
| CAP (coding-direction capture) | 0.98 | 0.89 | 0.48 | 0.00 | 0.37 | 0.00 |

G0 passed. No decoder passed G1. When the population carries only a memory of the last six stimuli and no block
prior at all, every decoder reports a "rising prior" in 69% to 99% of simulated 74-mouse datasets. By the
pre-registered rule, the decoder with the lowest worst-case false-positive rate (D1) was used for H1 and H3, and their
readings are capped at "inconclusive" whatever the data show. The gate's power for H2 (current side) is 1.00, and its
power for H3 is 0.07.

Two features of the gate are post hoc observations, not pre-set readings. First, with a genuine prior and no drift,
the O-CCA-nr prior slope is never significantly positive (rate 0.00 for every decoder) and its median over simulated
sessions is negative (−0.003 under D1), while the O-RRR slope is positive (rate 0.93 under D1). A likely reading is
that the persistence-ranked objective already captures the prior at short horizons, so its score can only fall once
the horizon exceeds the prior's own memory (about 12 trials). Positive O-CCA-nr slopes appear only when drift is
present, and they appear as readily with a six-trial memory and no prior as with the prior. So H1's predicted
direction was not what the generating model produces without drift, and a positive slope would not have identified
a block prior. Second, a prior of the calibrated size is almost undetectable
under per-unit drift with any decoder (power 0.00 to 0.15). The per-unit calibration also did not converge in 4
updates: its final full-population prior score was 1.66 times the recorded 0.108, so this condition's prior is, if
anything, too strong.

The block target (block probability beyond what the last six sides explain) was built to separate a belief about the
block from recent-stimulus memory. Under O-CCA-nr its false-positive rate in the six-trial-memory condition is low
(0.00 to 0.15), but so is its power in the prior conditions (0.00 to 0.16). The block information beyond recent
memory is too small to measure with these subspaces.

**Interpretation.** The gate answers the design question on its own. With linear predictive subspaces at the
recorded signal sizes, the horizon slope of a prior-like target cannot tell a block prior from a six-trial stimulus
memory, which explains 81% of the prior's variance. That is true under the registered objective and under the
persistence-ranked one, whichever decoder is used.

### Development set (16 MOs sessions, 13 mice; descriptive)

**Reproduction.** The registered decoder, re-run through the A21 code on the registered subspaces and pseudo-sessions,
reproduces the registered scores to within $2\times10^{-14}$.

**Findings (decoder D1, O-CCA-nr unless stated).**
- *Prior (H1).* The median corrected slope over mice is −0.004 per doubling of the horizon. It is positive in 5 of 13
  mice, with one-sided p = 0.83. The registered RRR objective gives a median of −0.008 (4 of 13 positive).
- *Current side (H2).* The slope is negative, as predicted: median −0.0015 AUC per doubling, negative in 10 of 13 mice,
  p = 0.013 (Holm 0.040). The sequence-level interval excludes zero.
- *Persistence ranking against variance ranking (H3).* Median +0.006, positive in 8 of 13 mice, p = 0.11
  (Holm 0.22).
- *Secondary analyses.* The prior's score at 4 min is below its best value between 8 and 60 s (S1, p = 0.002). The
  block-beyond-memory target's slope has a median of +0.0007 (9 of 13 positive, p = 0.21), and the six-trial-memory
  target's slope has a median of −0.0009 (5 of 13 positive, p = 0.77).

One session (SWC_038, `1e45d992`) gives D1 scores between −10 and −160 at every horizon, so means and the mixed model
are dominated by it. The medians and the rank tests above are not. The cause is in the implementation, not in the
data. D1 removes slow trends inside each training fold with an unpenalised least-squares fit on 7 cosines. When the
held-out chunk is the session's last stretch, that fit extrapolates beyond the training trials: the training design's
condition number is 1,380, against 14 for the whole session, and the fitted trend reaches 190 standard deviations at
the final trial. The problem appears in 36 of the 384 simulated sessions, all built on two of the 16 recorded tasks (this one and `2e6e179c`), and in 3 of the 456 pool pairs. The registered pipeline was not changed after the gate (see the A21 result
note in `AMENDMENTS.md`). **Update, 4 December (post hoc, `AMENDMENTS.md` note 13).** The bug was fixed (a ridge
on the in-fold trend fit) and its reach measured: 76 of the 456 pool pairs were susceptible to some degree. Re-running
the 20 worst pairs with the fix, or dropping all 76 susceptible pairs, leaves every reading unchanged (H1 Holm 0.77
or 0.70; H2 Holm 0.001 or 0.007 with the sequence interval still excluding zero; H3 Holm 0.77 or 0.70). Only the
means and mixed-model estimates moved.

**Registered P2, re-examined (post hoc).**
- *With D1 in place of the registered decoder.* The registered 30 s minus 0.5 s change has a median of −0.073 over mice
  (5 of 13 positive, p = 0.94), against −0.041 (4 of 13) with the registered decoder.
- *With the 5 stimulus sequences as the unit.* The sequence means are −0.186, −0.020, −0.041, +0.141 and −0.088; their
  mean is −0.039, with an exact sign-flip p of 0.78 for a rise.

Neither changes the registered reading.

### Confirmatory pool

**What was done.** All 465 pre-listed pairs were downloaded and checked. Nine were excluded by the pre-set inclusion
rule, each having 17 to 19 units after the firing-rate filter against a minimum of 20, and none failed to download.
The confirmatory analysis therefore covers 456 pairs from 161 sessions (corrected 6 December from 162, the pre-listed census; the nine excluded pairs remove one session, 193fe7a8, whose only listed pair was SPA), 74 mice, 118 regions and 12 stimulus
sequences. It was run once, after every pair was accounted for, with decoder D1 as the gate required.

**Primary results.**

| Hypothesis | Mouse median of the corrected slope | Mice in the predicted direction | One-sided p (Holm) | 95% interval over the 12 sequences | Gate power | Reading |
|---|---|---|---|---|---|---|
| H1: prior rises with horizon under O-CCA-nr | +0.0002 | 38 of 74 | 0.45 (0.91) | −0.0007 to 0.0083 | 0.64 | inconclusive (capped by the gate) |
| H2: current side falls with horizon under O-CCA-nr | −0.0005 AUC | 52 of 74 | 0.0007 (0.002) | −0.0009 to −0.0001 | 1.00 | **supported** |
| H3: prior slope larger under O-CCA-nr than O-RRR | −0.0001 | 36 of 74 | 0.75 (0.91) | −0.0075 to 0.0116 | 0.07 | inconclusive (capped by the gate) |

Slopes are changes in the pseudo-corrected score per doubling of the horizon, fitted over 0.5 to 60 s. The mixed
models agree: the H2 estimate is −0.0006, two-sided p below $10^{-6}$; H1 gives +0.006, p = 0.19; and H3 gives
+0.006, p = 0.33. Under the registered objective (O-RRR) the prior slope is also flat, with a median of −0.0001 and 36
of 74 mice positive.

**The horizon profiles.** For each horizon, the corrected D1 score was averaged within each mouse, and the median over
mice was taken.
- *Prior.* Under O-CCA-nr the score is small but above the pseudo-session null at every horizon: between 0.013 and
  0.024, positive in 59% to 69% of mice. It has no trend from 0.5 s to 4 min (0.024 at 0.5 s, 0.022 at 60 s, 0.020 at
  4 min). O-RRR gives the same picture (0.024, 0.020, 0.012).
- *Six-trial stimulus memory.* The mean of the last six sides is carried at least as well as the prior (0.017 to
  0.030), and it is just as flat.
- *Block beyond recent memory.* The block probability after removing what the last six sides explain is at zero at
  every horizon (median −0.005 to +0.0004, positive in 43% to 50% of mice).
- *Current side.* The gain in AUC over a choice-only model is largest at 0.5 s (0.012, positive in 85% of mice),
  falls to about 0.007 by 8 to 15 s, and then stays near 0.008 to 0.009.

**Secondary results (uncorrected).**
- *S1, inverted U.* The prior's score at 4 min is below its best value between 8 and 60 s (p = $6\times10^{-9}$). This
  test turned out to be uninformative by construction (noticed after the run, post hoc). The maximum of four noisy
  values exceeds a single further value most of the time even when the profile is flat, which is what the profiles
  above show. It should not be read as evidence of a peak. Recomputed with the mean over 8 to 60 s in place of the maximum, there is no inverted U (40 of 74 mice below zero, p = 0.40; note 13).
- *S2, which content is there.* The block-beyond-memory slope has a median of +0.0005 (40 of 74 mice, p = 0.12). The
  six-trial-memory slope has a median of −0.0006 (36 of 74, p = 0.59; the sequence-level sign-flip p is 0.046, one
  of several uncorrected tests).
- *S3, regions.* None of the 9 regions with at least 10 mice has an interval that excludes zero. They are APN, CA1,
  CP, IRN, LP, MRN, PO, SCm and VISa.
- *S4, feasibility budget.* Across pairs, the prior's share of variance relative to the fifth predicted-variance
  share is unrelated to the slope (Spearman ρ = −0.03 for O-RRR and +0.04 for O-CCA-nr; p ≥ 0.43).
- *Budget sizes.* In the pool the prior is a median 0.09% of pre-stimulus variance on the raw data (0.16% after
  nuisance removal), smaller than in MOs.

Only 3 of the 456 pairs show the D1 extrapolation problem described above. The rank-based tests that set the
readings are unaffected by them.

### A21 rerun with both decoder fixes (notes 13 and 14)

Two bugs in the A21 decoders were found and fixed after the confirmatory run: the in-fold detrend extrapolated at
session ends, and per-fold feature scaling inflated held-out values of features nearly constant in a training fold
(which also explained the outlier session a7763417). Everything was rerun with both fixes into
`results_a21_*_fixed/`. No reading changes. The gate still finds no eligible decoder, so H1 and H3 stay capped. By
the registered rule the selected decoder becomes CAP: with it, H1 is -0.0037 (24 of 74 mice in the predicted
direction), and with the fixed D1 it is -0.0004 (34 of 74). H2 is supported more firmly (55 of 74 mice, Holm
p = 0.0008, sequence interval excluding zero).

### What A21 shows

The redesigned test answers the original question as far as these data can. In 74 new mice across 118 regions, the
current stimulus side is carried most strongly at short horizons and less at longer ones. This is the fast half of
the original hypothesis, now supported in a confirmatory sample (H2). The prior half is not.
- *No horizon dependence.* The prior-like signal in a five-dimensional predictive subspace is small (a corrected R²
  of about 0.02) and is the same at every horizon from 0.5 s to 4 min. That holds whether directions are ranked by
  predicted variance or by persistence, and after slow trends and task events are removed.
- *No separable block belief.* What is there is carried at least as well by the mean of the last six stimuli. The
  part of the block belief that recent stimuli do not explain is at zero at every horizon.

Two qualifications set how far this goes. First, the readings for the prior are "inconclusive" by the pre-set rule,
not "not supported". The simulation gate showed beforehand that a positive horizon slope could come from a six-trial
memory alone, and that without drift a real prior gives a flat-to-falling slope under the persistence-ranked
objective. So a flat slope is what a block prior and a short stimulus memory would both produce, and this test
cannot tell them apart. Second, the decoders had two bugs (in-fold detrending that extrapolated at session ends,
and per-fold feature scaling that inflated nearly silent features). Both were fixed and everything was rerun (notes 13
and 14; section above): no reading changed.

What the A21 results support saying is narrower than the proposal's hypothesis but firmer than the registered
result:
- *Where the prior-related signal sits.* Across many regions, it is a small, horizon-independent component that is
  indistinguishable from recent-stimulus memory.
- *What horizon selection does.* It does not isolate it. That is because the signal has no horizon dependence to
  exploit, not only because variance ranking hides it.

Separating a block belief from stimulus memory needs a design that changes the two independently. Horizon selection
is not that design. Block-switch alignment and a behaviour-fitted prior (S6 and S7, not run overnight) were run as
part of A22 (next section).

## Which history kernel does pre-stimulus activity carry? (A22, post hoc, prospectively documented)

**Why.** A21 could not separate a block belief from recent-stimulus memory. A task-only calculation shows why: in
this task the Bayes-optimal block prior is itself close to a short memory of past stimuli. Its correlation with an
exponential memory of the last few sides (time constant 4 trials) is 0.93. A linear mix of such memories with time
constants from 1 to 64 trials leaves only about 10% of its variance. So "block belief or stimulus memory?" is mostly
a question about the shape of the history kernel. Horizon selection is blind to that. A22 (`AMENDMENTS.md`, written
before any pool outcome) asks directly which function of the trial history the full pre-stimulus population follows.

**Design.** Each of the 456 pool pairs is decoded with a ridge decoder whose penalty is chosen by inner
cross-validation (20 contiguous chunks, slow-trend removal inside each training fold, features clipped at 4 SD).
There is no subspace. The targets are:
- *Priors.* The ideal prior, and a behaviour prior: the history term of a choice model fitted to the mouse's own
  choices.
- *Memories.* Exponential memories of past stimulus sides and of the mouse's past choices, at time constants of 1 to
  64 trials.
- *Residual targets* that separate the accounts:
  - K1: the Bayesian part of the ideal prior that no linear memory explains.
  - K2: choice memory beyond stimulus memory.
  - K3: stimulus memory beyond choice memory.
  - K4: memory longer than about 8 trials beyond the short ones.

K5 compares the behaviour prior with the ideal prior. Every target is scored against 100 pseudo-sessions.

**Simulation gate first.** Known signals were planted into pool activity rotated in trial order, which destroys its
alignment with the task, at a realistic and a strong amplitude.
- *Residual tests can't see realistic signals.* None of the residual targets is detectable at the realistic amplitude,
  even when planted. Power was 0.00 to 0.36 under every version of the test.
- *The registered mouse-level test is miscalibrated.* Its score is skewed. Also, the 74 mice ran only 12 stimulus
  sequences, and mice sharing a sequence share its quirks.
- *The fix.* A revised test was fixed before the pool run: a rank score per pair and an exact sign-flip test over the
  12 sequences. It is calibrated, with a largest false-positive rate of 0.094. Only K5 is powered (0.99).

| Test | Registered: mouse median, mice in predicted direction | Revised: sequences in predicted direction, Holm p | Reading |
|---|---|---|---|
| K1 Bayesian beyond memories | -0.0046, 21 of 74 | 6 of 12, 0.93 | inconclusive (underpowered) |
| K2 choices beyond stimuli | -0.0008, 33 of 74 | 6 of 12, 0.93 | inconclusive (underpowered) |
| K3 stimuli beyond choices | -0.0001, 36 of 74 | 9 of 12, 0.93 | inconclusive (underpowered) |
| K4 beyond 8 trials | +0.0003, 38 of 74 | 7 of 12, 0.62 | inconclusive (underpowered) |
| K5 behaviour prior minus ideal prior | +0.0019, 44 of 74 (Holm 0.63) | 7 of 12, 0.93 | not supported (no difference detected; power at the pool's signal size 0.54 to 0.99, note 15) |

**What else the pool shows** (secondary; figure `report/figures/rfig_a22_kernel.pdf`):
- *Timescale.* Memories of past stimuli and of past choices are both decodable across the 74 mice. They peak at 2 to
  4 trials (median corrected R² 0.021 for stimuli, 0.024 for choices) and fall to about a third by 16 to 32 trials.
  The neural history signal therefore has the ideal prior's own effective timescale, and the behavioural timescale
  (median 4 trials). Per mouse, though, neural and behavioural timescales are unrelated (Spearman 0.07).
  A direct choice-against-stimulus contrast was dropped before the run because the gate showed a false-positive
  excess for short choice memories.
- *Behaviour.* The mice themselves do not use the ideal prior. In 160 of 161 sessions their choices are better
  predicted by memories of past sides and of their own past choices (time constants mostly 2 to 8 trials).
- *After block switches.* The decoded readout moves towards the new block more slowly than the ideal observer
  (descriptive, noisy per pair). Over 30 trials it tracks slower memories and the behaviour prior (correlation 0.90 to
  0.94) better than the ideal prior (0.71).

**What A22 shows.** The history signal in pre-stimulus activity is real, widespread and short: it reflects the last
few trials. At the signal sizes present, though, these data cannot say whether it is a Bayesian block belief or a
linear memory, nor whether it is a memory of stimuli or of the mouse's own choices. The gate shows that this holds
even when the answer is planted. The one comparison the gate rated as powered detects no difference in how well
activity follows the mouse's fitted prior and the ideal observer's. Note 15 found that power at the pool's own signal
size is between 0.54 and 0.99, so this is "not detected" rather than evidence of no difference. So the question is not unanswerable in principle, but answering it needs
either much stronger single-session signals or designs that manipulate the two candidates independently, for
example sessions with different block statistics or hazard rates. More sessions from the same task could separate
them in principle, because the accounts are not exactly equivalent, but the number needed at this signal size is
impractical: A23's gate found almost no power for the class comparison with all 456 pairs (an earlier version said
more sessions "would not help", which overstated it).

### Task statistics and K5's power at the pool's signal size (note 15, post hoc)

**Would another block task separate belief from memory?** This is a task-only calculation, with no neural data
(`scripts/44_task_identifiability.py`, `results_task_kernel/`, figure `report/figures/rfig_task_kernel.pdf`). It used
15 block tasks generated like the IBL one, with 200 simulated sessions of 600 trials each. Two things varied:
- the probability that the stimulus is on the favoured side: 0.55, 0.6, 0.7, 0.8 (IBL) or 0.9;
- the block lengths: 10 to 50, 20 to 100 (IBL) or 40 to 200 trials.

For each task, the ideal prior was computed with the project's own filter, generalised to these settings (identical
output for IBL), and regressed on the seven A22 stimulus memories.

| Block lengths | Favoured side 0.55 | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|---|
| 10 to 50 trials: share no memory explains; best single memory (trials) | 2.2%; 5.0 | 3.3%; 4.5 | 7.9%; 3.2 | 9.0%; 2.4 | 6.5%; 1.5 |
| 20 to 100 (IBL): same | 2.8%; 9.4 | 5.5%; 8.4 | 10.6%; 5.5 | 10.0%; 4.0 | 6.5%; 2.4 |
| 40 to 200: same | 5.3%; 19.8 | 7.4%; 16.0 | 10.4%; 9.4 | 9.5%; 6.1 | 6.1%; 3.6 |

Each cell gives two medians over sessions: the share of the prior's variance that no memory explains (the A22 K1
target), and the time constant of the single most correlated memory. That memory's correlation with the prior is 0.86
to 0.96 in every task (IBL 0.93).

The Bayesian-only part never exceeds about a tenth of the prior in any task, and IBL's settings are already near the
maximum. So changing the block statistics does not by itself make the residual test feasible. What changes is the
memory's length, from 1.5 to 20 trials. A block belief predicts that the effective memory adapts when the statistics
change, and a fixed memory predicts that it does not. That comparison needs the same animals under different block
statistics.

**K5's power at the pool's own signal size.** The registered "realistic" gate amplitude produced planted signals two
to three times the pool's. Medians over mice of the planted corrected R² were 0.041 for the ideal prior and 0.038 for
the behaviour prior, against 0.015 and 0.018 decoded from the pool. A supplementary gate planted the two priors at
smaller amplitudes (`scripts/45_gate_A22_matched.py`, `results_a22_gate/power_matched.json`; specified in note 15
before it ran).

The planted size depends very steeply on the amplitude. At 0.025, 0.03 and 0.035 the planted behaviour prior decodes
at medians of −0.002, 0.002 and 0.007, below the pool's 0.018; the registered 0.045 gave 0.038, above it. So the
pool's size falls between 0.035 and 0.045. Power of the calibrated (revised) K5 test against a planted behaviour prior
is 0.54 at 0.035 and 0.99 at 0.045. Against a planted ideal prior, in the opposite direction, it is 0.61 and 0.93.

**Consequence for the K5 reading.** By the rule fixed before this run, the reading stays "not supported", but its
meaning is weakened. No difference was detected between how well activity follows the mouse's fitted prior and the
ideal prior. Power at the pool's own signal size lies between about 0.54 and 0.99, so a real difference of that size
could have been missed. The 24-pair calibration of the "realistic" amplitude did not represent the full pool: near the
decoder's detection threshold, a small change in amplitude moves the decoded size several-fold.

## Joint latent model of choices and activity (A23, post hoc, prospectively documented, exploratory)

*Revised on 5 December after two outside reviews (`AMENDMENTS.md` A24 and the specifications that follow). The
pool had already been analysed by A21 and A22 when A23 was specified, so A23's pre-specified tests are exploratory,
not an independent confirmation. Three kinds of claim are kept apart below:*
- *raw predictive improvement: the latent improves held-out prediction over the no-latent model;*
- *null-relative association: the real latent does better than latents built from pseudo-sessions or other mice;*
- *mechanistic identification: which computation produces the signal.*

**Question and design.** A22 decoded each candidate history variable with its own decoder, so each candidate spent
the data separately, and the tests that would separate a block belief from a linear memory were unpowered. After
A22 the question was whether a different *kind* of model could do better. A23 (`AMENDMENTS.md`, written before any
outcome on unrotated activity) builds the model that was proposed: on each trial one scalar latent variable,
computed from the trials before it, enters both
- the choice model, as an extra term in a logistic psychometric model of the mouse's choice, and
- the activity model, in which every unit's pre-stimulus activity (square-root spike counts 0.6 to 0.1 s before the
  stimulus) is its own mean plus its own weight on the latent plus slow drift plus independent Gaussian noise.

The weights are shrunk towards zero across units by empirical Bayes, which stops weak latents from costing held-out
likelihood. The latent's update rule is chosen from 352 candidates:
- exponential memories of past stimulus sides;
- exponential memories of past choices;
- mixes of the two;
- two-state Bayesian block filters with 30 combinations of switch probability and evidence strength;
- the task's ideal prior.

Every comparison uses held-out log-likelihood (5 folds of contiguous trial chunks), and each pair is scored against
100 pseudo-sessions with regenerated stimulus sequences and simulated choices. Three tests were fixed in advance:
- **J0:** the held-out activity log-likelihood of the latent selected by the mouse's choices, minus that of no
  latent, scored against the pseudo-sessions (a null-relative score; see below for the raw values);
- **J1:** in activity, does the best Bayesian latent beat the best linear one (or the reverse)?
- **J2:** does activity prefer a different latent from the one the choices select?

A simulation gate was run on rotated pool activity (alignment with the task destroyed) with known latents planted
at five amplitudes, before the pool run.

**Gate.** J0 is calibrated (false-positive rate 0.002) and has power 0.70 at the reference amplitude, 0.85 at the
next. J1 has essentially no power in its positive direction: a planted ideal prior is not told apart from the best
linear latent below amplitude 0.1 (power 0.03 at 0.06), because mixes of stimulus and choice memories approximate it
closely. J1's negative direction (0.15 false positives with nothing planted) and J2 (0.78 with a strong choice latent
planted) failed their false-positive gate.

**Pool** (456 pairs, 74 mice; `results_a23_pool/confirm.json`, figure `report/figures/rfig_a23.pdf`).

| Test | Sequence mean rank (95% interval) | Sequences > 0 | Holm p | Reading |
|---|---|---|---|---|
| J0, choice latent relative to pseudo-sessions | +0.097 (+0.061 to +0.132) | 11 / 12 | 0.002 | supported as a null-relative association (exploratory) |
| J1, Bayesian against linear | -0.033 (-0.094 to +0.019) | 6 / 12 | 0.32 | inconclusive |
| J2, activity's latent differs from the choices' | +0.042 (-0.006 to +0.104) | 8 / 12 | 0.18 | inconclusive |

The pool's J0 signal matches a planted amplitude of about 0.051, where J0's power is 0.91 and J1's is 0.01 (positive)
and 0.10 (negative). J1's pool value lies where the gate's null condition sits (median rank -0.04).

**Raw against null-relative.** A positive J0 rank is not improved prediction.
- The choice-selected latent improves held-out prediction of activity over the no-latent model in only 38% of pairs
  (median raw J0 -0.014 nats per trial). The latent selected by activity itself does so in 27% (median -0.080).
- J0 is positive only relative to the pseudo-sessions: their latents lose more held-out likelihood (median -0.034)
  than the real one (-0.014).
- So the finding is that activity is *associated* with the mouse's real choice-history variable more than with
  matched artificial ones. In a typical pair, that latent still does not predict activity better than no latent. The
  gate's 0.2% false-positive rate was measured with activity rotated in time, which removes any slow trend shared by
  choices and activity. The A24 to A28 checks address that.

**Which latents.** The latents that activity selects are mostly slow:
- a 64-trial choice memory in 187 of 456 pairs;
- the weighting "choice memory minus stimulus memory" in 165 pairs. On correct trials the choice equals the side, so
  this weighting is close to a running average of the side the mouse errs towards, its slow choice bias.

That fits an internal bias variable, and equally a shared slow state such as engagement, arousal or posture. J0 is
broad: its mean rank is positive in 13 of 14 regions with at least 9 pairs, and it survives dropping any one
stimulus sequence (sign-flip p at most 0.0015 each time). The strongest regions are brainstem and midbrain motor
areas (pontine reticular nucleus, periaqueductal grey, gigantocellular and intermediate reticular nuclei, superior
colliculus), which is also what a movement-related account predicts.

Descriptively, the *null-corrected* held-out gain in activity is flat across the plausible latents. Medians over
mice, in nats per trial, with the raw gain of the same candidate in brackets:
- the best stimulus memory (2 to 3 trials): +0.036 (raw -0.001);
- the best choice memory (1.5 to 2 trials): +0.033 (raw -0.003);
- the best Bayesian filter: +0.037 (raw -0.006);
- the ideal prior: +0.032 (raw -0.032);
- the best mix: +0.047 (raw -0.005).

The best raw gain in any family is at most +0.011, positive in 26 to 41 of 74 mice.

All memories of 32 trials or more give about zero. The choices alone prefer a linear latent to a Bayesian one in 120
of 161 sessions; their best single memory is of the mouse's own last 2 to 3 choices. Per mouse, the activity's best
choice-memory time constant (median 6 trials) is unrelated to the choices' (median 3; Spearman 0.07), as in A22, but
with a profile this flat each mouse's activity optimum is poorly determined.

**What A23 shows** (revised). Pre-stimulus activity is associated with the mouse's own choice-history variable more
than with the same variable computed from pseudo-sessions: a null-relative association, found in an exploratory
analysis of a pool already analysed twice. It is not raw predictive improvement, and it does not identify a
mechanism. A slow choice bias represented in activity, a slow state shared by activity and behaviour, and movement
are all compatible with it. A24 to A28 test the last two. A joint model, the model change proposed after A22, does
not separate a block belief from a linear memory in this task. The gate shows that it could
not have done so at the pool's signal size, and the descriptive profile shows why: every short memory and every
block filter explains activity about equally well. This confirms, now by measurement, the answer given after A22:
more statistical machinery cannot resolve what the task design does not contrast. The remaining route is data in
which the candidates come apart, such as the same animals under different block statistics (note 15).

## Robustness of A23, the session-time mode and the variance budget (A24 to A29, exploratory)

These analyses followed two outside reviews of A23 and written instructions from the author on 5 December. Each was
specified in `AMENDMENTS.md` before its outcome, including its question, competing explanations, readings and the
cases it cannot distinguish, and each is exploratory: it runs on data already analysed. A fast implementation of
A23's J0 (`pns.j0fast`) reproduces A23 exactly. The claims are summarised in `CLAIMS.md`.

### A24: two checks of A23's J0

- *Session-swap null.* The 161 sessions use 12 stimulus sequences, with identical sides and contrasts across sessions
  of the same sequence. Other mice's real choices on the same sequence therefore make a null that has real choice
  statistics and identical stimuli. J0 does not survive it (pre-specified rank -0.083, p = 0.98). The pre-specified
  rank turned out to be biased with few donors: four sequences have only 1 or 2 donors per pair. A post hoc centred
  score gives +0.009 (p = 0.37) over all sequences, and +0.034 (p = 0.023) over the 8 sequences with at least 9
  donors. The swap-corrected J0 is +0.005 nats per trial, about a fifth of A23's pseudo-corrected +0.023. Most of
  A23's association is reproduced by other mice's choices on the same stimuli.
- *Wheel and reaction-time control.* Partialled out inside training folds: wheel speed before the stimulus and in
  the 2 s before that, and the previous trial's log reaction time. J0 survives (+0.088, 11 of 12 sequences,
  p = 0.0007). The corrected median is 23% lower (0.018).

### A26: video-derived movement and arousal

Video-derived covariates were downloaded for all 161 pool sessions:
- left-camera motion energy and pupil (155 sessions, 3 of them from the right camera);
- licks (154);
- signed wheel velocity (161).

They were added to the A24 covariates and removed inside each training fold. Adjusted and unadjusted J0 were computed
on identical trials. In the primary sample (all four modalities: 385 pairs, 139 sessions, 70 mice):
- *Against pseudo-sessions,* J0 survives the adjustment (+0.065, 10 of 12 sequences, p = 0.013, against +0.093 and
  p = 0.008 unadjusted).
- *But it is substantially reduced:* the corrected median falls from 0.021 to 0.010, and raw J0 is positive in 29%
  of pairs instead of 37%.
- *Against swap donors* it fails, as it did unadjusted.
- *Skipped pairs:* 49 pairs from 15 sessions, whose pupil files hold almost no usable values, were dropped under the
  identical-sample rule. This is a limitation of the rule as written.
- *Video quality:* a post hoc split shows that poor video quality does not drive the result.

So measured movement and arousal account for about half of the null-relative association. Adjustment cannot tell
whether that half was a confound or a history signal expressed through movement.

### A27: could a shared slow state produce J0?

Real activity was rotated in time, and choices were simulated with a slow AR(1) state added to their bias and to the
activity, with no history representation. Real mice show no excess slow choice bias over their own behaviour model
(variance ratio 0.99). Every simulated slow state adds 1.5 to 5.8 times as much. At the nearest plausible strength
(ratio 1.54), J0 rejects in at most 0.6% of resamples against pseudo-sessions and 0% against swap donors. It rejects
often (51 to 73%) only for states that give the mice 3 to 6 times the slow choice bias real mice show and that
are large in activity. Planted history representations are detected (84 to 89% at amplitude 0.05).

A proposed time-asymmetry statistic, J0 from past choices minus J0 from future choices, was miscalibrated (13%
false positives with nothing planted, up to 55% under slow states). It is not interpreted.

The slow state tested is a stationary AR(1) process acting on choice bias. Nonstationary trends and states that act
on lapses were not tested.

### A28: how J0 depends on drift removal

| Drift removed (shortest period) | J0 vs pseudo: rank, p | Planted history detected (a = 0.05) |
|---|---|---|
| none | +0.114, 0.003 | 4% / 2% |
| 20 min (A23) | +0.097, 0.0007 | 89% / 84% |
| 10 min | +0.104, 0.011 | 75% / 60% |
| 5 min | +0.045, 0.14 | 13% / 9% |
| 2.5 min | -0.006, 0.58 | 1% / 2% |

J0 disappears with drift removal at 5 and 2.5 minutes, but so do planted history signals. So the sweep cannot
distinguish removing a confound from removing the target. Below 10 minutes the in-fold cosine detrend (up to about
40 columns, extrapolated across held-out chunks) damages any signal. Without drift removal, J0 is significant but
the planted controls are almost undetectable, which is a drift-dominated regime. The mouse-specific part (centred
swap score) is significant only there (+0.055, p = 0.015), consistent with drift rather than choice history.

### A25 and addendum: the session-time mode in stable units

In the 5 original MOs sessions with at least 20 units stable in both rate and amplitude, the stable subset decodes
elapsed time worse than random subsets of the same size in all 5 sessions. The median gap is -0.13 for the 30 s
subspace and -0.09 for PCA, and the one-sided sign test gives p = 0.031. Unit count accounts for roughly half of the
original drop and the choice of units for the rest.

Random subsets of rate-stable units decode as well as random subsets of all units. All amplitude-stable units decode
worse than matched random subsets, even when there are more of them. The strict subset is essentially the
amplitude-stable subset.

By the pre-specified 4-of-5 rule, both readings are "mixed" (3 of 5 sessions fall below the 5th percentile, and one
session is uninformative). The direction is consistent: the mode lives disproportionately in units whose spike
amplitude drifts. That points towards a recording contribution, without establishing one.

### A29: does the variance budget predict recovery across ranks?

The budget margin (the prior's predictable variance relative to the d-th eigenvalue of the population RRR objective)
was compared with the observed corrected prior score over 16 sessions x 4 lags x d in {3, 5, 10}. The Spearman
correlation is 0.12 (95% interval -0.21 to 0.46). The reading is inconclusive: these existing results are too noisy
to test the heuristic. A sharper second stage, which needs new fits at ranks 1 to 20 with a higher-variance target,
is specified but deferred.

### What A24 to A29 change

- A23's J0 is a null-relative association, not improved prediction.
- It survives wheel and reaction-time control and survives, at about half its size, adjustment for video-derived motion energy, pupil, licking and signed wheel movement, and a slow state of the tested kind cannot produce it at
  strengths consistent with the choices.
- It is not shown to be specific to the mouse's own choices. Most of it is shared with other mice on the same
  stimulus sequence, which points to stimulus history and shared choice tendencies.
- Whether drift removal eliminates a confound or the target cannot be decided below 10-minute periods.
- The session-time mode leans towards a recording contribution.

## Where the session-time mode stands

Taking A12 to A16 together:

- **Recording causes.** No single recording cause tested accounts for most of the mode: unit turnover (A12),
  cluster assignment and rigid probe motion (A13), spike-amplitude change and detection loss (A14). The
  session-permutation tests (probe motion, pupil) had little power against ramp-shaped signals, so for those the
  accurate statement is that the tests could not tell, not that the causes explain little. Whether `spikes.depths`
  are in drift-registered coordinates, which A13 said it would check and report, was checked on 3 December from
  source code and remains unresolved: the ALF export (phylib `EphysAlfCreator.make_depths`, called by ibllib
  `ks2_to_alf`) computes depths from static channel positions weighted by each spike's first principal-component
  features and never applies `drift.um.npy`; but Kilosort 2.5-style registration ("datashift") shifts the raw
  data before detection, so those features, and hence the depths, may already be in registered coordinates. The
  ibl-sorter source and the IBL white paper were not read. If the depths are registered, the rigid-shift test may
  be blind to motion that was already corrected.
- **The main unresolved challenge.** In the 5 sessions that keep 20 or more units stable in both rate and amplitude,
  elapsed-time decoding falls from 0.73 to 0.49 in the same sessions, while PCA falls from 0.68 to 0.43. Separating "fewer
  units" from "the mode lives in unstable units" needed matched-unit-count resampling, done on 5 December as A25 and its
  addendum. The stable subset decodes elapsed time worse than matched random subsets in 5 of 5 sessions (median gap
  -0.13), so unit count explains about half the drop. Rate-stable units decode as well as random units, while
  amplitude-stable units decode worse. The pre-specified readings are "mixed" (4-of-5 rule not reached), but the
  direction points towards a recording contribution through units whose amplitude drifts.
- **Spatial carrier.** The time course is consistent, but the spatial carrier appears to change across session halves
  (post hoc, A16).
- **Steps.** The one abrupt step (DY_014) is artifact-consistent (post hoc, A16).
- **State and behaviour.** Beyond a linear (pupil, A12) or quadratic (engagement and behaviour, A13 and A15) trend, the mode's fluctuations do not track pupil, engagement, cumulative
  reward, reaction time or accuracy, and are not shared with neighbouring areas on the same probes.
- **Other areas.** The pattern is corroborated in other areas on the same probes, which is corroboration, not
  replication.

The mode is a consistent association between population activity and session time. It is not established as neural or
cognitive, and it is not explained by any single recording artifact tested.

## Possible next steps

1. **Matched-unit-count, stability-stratified resampling**: done as A25 and addendum (above). It leans towards a
   recording contribution, without settling it. What would settle it is a spike-sorting comparison: re-sorting with
   drift correction, or units tracked across sessions.
2. **Spontaneous-activity epochs** (not registered). IBL sessions include spontaneous periods outside the task. Does
   the mode continue through them (not tied to doing the task) or reset or flatten (task-linked)?
3. **Independent sessions and regions**, which need new downloads. MOp has 14 sessions from 12 mice under the census
   rule.
4. **Testing the variance-ranking account directly**: comparisons with Dynamical Components Analysis and slow feature
   analysis, a ground-truth simulation with known drift and a known prior, and a drift-robust objective. The
   simulation is done (A18 part A). The explicit-drift latent state-space model was tested on the simulated sessions
   (A18 part B) and failed its gate: it does not retain the prior under calibrated drift, so it was not run on the
   recordings. Refitted without its trial-history inputs (A20 part 5), it passed a positive control and kept
   most of the prior without drift, but still lost it under calibrated drift, so it was again not run on the
   recordings.
5. **Separating a block belief from stimulus memory**: done as A22, inconclusive by its own gate (above). Note 15
   sharpens what could still separate them. Within any block task of this family the Bayesian-only part of the ideal
   prior is at most about a tenth of its variance, so other block statistics do not by themselves make the residual
   test feasible. What they change is the length of the memory that best matches the ideal prior (1.5 to 20 trials).
   The decisive design is therefore the same animals under two or more block statistics: a block belief must change
   its effective memory with them, and a fixed memory need not. The IBL release has one block structure, so this
   needs other data. The A21 decoder fixes (notes 13 and 14) are in `pns.a21`.
6. **Is a different kind of model needed?** Mostly no, for the belief-versus-memory question, and A23 has now
   tested this (section above): the first two model changes listed below, combined into one joint latent model,
   show that the choice latent is carried by activity (J0 supported), but do not separate the model classes (J1
   inconclusive; no power at the pool's signal size). The text below is the reasoning written after A22. The models used so far
   are lagged reduced-rank regression, PCA, ridge canonical correlation, one linear-Gaussian state-space model,
   linear ridge decoders, and a logistic choice model with exponential history terms. A different model cannot
   create information the task does not contain. Here the accounts differ in about a tenth of the prior's variance,
   and the A22 gate shows that tenth is not detectable even at two to three times the recorded signal size (K1
   power 0.01). Three model changes could use that information more efficiently, and each should be gated the same
   way before use:
   - *A parametric history model fitted to all neurons at once.* Activity would be modelled as a low-rank readout of
     one latent history variable whose update rule is a parametric family (Bayesian with a hazard rate and evidence
     strength; linear with a time constant; inputs from stimuli, choices or outcomes). Families would be compared by
     held-out likelihood. One shared latent pools evidence that A22 spends on separate decoders, one per target.
   - *A joint model of choices and activity.* The same latent would also drive the choice bias, so the mouse's
     choices constrain the latent trial by trial instead of being fitted separately (S2) and correlated afterwards (S3).
   - *A state-switching behaviour model (a GLM-HMM).* The behaviour model assumed one stationary history kernel
     per session. Mice switch between engaged and biased states, which could explain why neural and behavioural
     time constants are unrelated per mouse (S3, Spearman 0.07).

   For the original horizon question, the answer is clearer: no unsupervised predictive objective can select a
   variable that has no horizon dependence (A21). A behaviour-aware dynamical method (for example preferential
   subspace identification with the choice bias as the behaviour) would find where the history signal lives, but not
   what kind of signal it is.
7. **A block-transition-aligned analysis**: done descriptively as A22 S4 (above).
8. **A coherent direction from here** (after the 5 December reviews). The work on these data has reached its limit
   on the belief-versus-memory question (A22, A23) and on the A23 association (A24 to A28), and J1 and J2 are not to
   be rescued. Two directions remain worth the effort:
   - *Predictive representation learning.* When does a temporal-prediction objective recover a weak, behaviourally
     relevant latent rather than a large persistent nuisance? A controlled synthetic benchmark (variance, persistence,
     overlap, rank, sample length), with the variance budget tested as a predictor (A29 stage 2), and only then a
     behaviour-aware or nuisance-aware objective.
   - *A discriminating design.* Data in which the candidate computations come apart, such as the same animals under
     different block statistics.

   More analyses of the same IBL sessions are unlikely to change the readings above.

Done already: the stationarity control (A12), the engagement, satiety, amplitude and multi-unit checks (A13), the
amplitude-corrected refits (A14), the same-session second-area run (A15), the detrended refits (A16), and the
timescale measurements and long-lag sweep (A17 parts 0 to 2), the calibrated simulation and latent-model gate (A18),
the one-session sensitivity analysis (A19), and the long-horizon, power, memory, latent-model and in-fold checks
(A20),
the redesigned horizon test with a simulation gate on 74 new mice (A21) and its rerun with both decoder fixes (notes 13
and 14), the history-kernel test (A22), the task-statistics calculation and supplementary power check (note 15), and the
joint latent model of choices and activity (A23), and its robustness checks, the stable-unit control, the slow-state
gate, the drift sweep, the movement adjustment and the first budget-across-ranks test (A24 to A29).

The presented talk is `slides/presentation_andra-thomas.pdf` (frozen; `slides/slides.tex` at tag
`freeze-2026-11-23-post-talk`). `slides/slides.tex` now also has a post-talk section on A21 to A23, after
"Takeaways". The earlier suggested slide outline in this file was superseded and has been removed.

## Corrections from the 7 December audit

Seven read-only reviews (`reports/audit_2026-12-07.md`; checks in `scripts/90_audit_checks.py`, outputs in
`results/audit_2026-12-07/`) found the following; the text above is left as written.

- **P3 is not a stimulus measure.** On the decoded trials movement starts inside the 0 to 0.5 s window in a median 90%
  of trials and 90% are correct. Choice decodes as well as side and falls as much with horizon (AUC 0.74 to 0.65,
  p 0.005); side beyond choice is small (0.019 at 0.5 s; fall p 0.064); on error trials the side decoder is at chance
  (median AUC 0.51). The registered reading stands; "current-stimulus information" should read "early post-stimulus
  task information, largely choice and movement".
- **A21 gate.** Every no-prior condition contained drift. With a real prior and no drift the H1 slope under O-CCA-nr
  was never significantly positive (rejection 0 for every decoder; medians −0.003 to −0.006); with drift it rose (0.64
  for D1); under raw O-RRR the drift-free prior rose (0.93 to 1.0). H1's sign was set by drift and nuisance removal.
  D1's power (0.64 < 0.8) alone makes H1 "inconclusive". The G1 rule bootstraps 74 pseudo-mice from 64 sessions and
  fails calibrated decoders often; no condition could show H2 failing. Coding-direction capture falls with horizon in
  the pool, but this is not interpreted: a later design review found that median-corrected scores tested over 74 mice
  are miscalibrated at pool size (pseudo-as-real false-positive rates 0.13 to 0.18 for a fall with this decoder, 0.14
  for D1's H1 rise), and a history target without a prior falls the same way.
- **Prior-associated variance.** The 0.19% median has a session-bootstrap 95% interval of −0.03% to 0.55%; with nothing
  planted the estimator's SD is 0.51%; single-session values are dominated by chance alignment with drift. Ratios to
  it ("8 times", "4.4 times") need this interval; at its upper end detection thresholds are about 2 to 3 times.
- **Session-time mode (A44).** The time-versus-trials test is uninformative (centred regressors make the time term the
  mode's mean change, positive by construction). Per-trial and per-minute models each fit better in 7 of 14 sessions.
  3 of 14 breakpoints are at the search limit.
- **Behaviour.** "The mice do not use the ideal prior" compares memory models with choice history against the ideal
  prior alone. A stimulus memory alone beats the ideal prior in 132 of 161 sessions by a median 0.006 nats per trial.
- **Registered extras not to omit.** The P1 sensitivity in the output basis fails (p 0.96); the registered drift flag
  fired in 14 of 16 sessions; the residual P2 interval below zero is unregistered and decoder-dependent (no fall is
  claimed, as stated above).
