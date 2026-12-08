# Course report figures: manifest

Built by `course_report/scripts/make_figures.py` (one function per figure;
`/opt/miniconda3/envs/pns/bin/python course_report/scripts/make_figures.py [fig1 fig2 ... figS3]`).
Every panel re-plots saved result files. Nothing was refitted and no analysis was rerun. The only computations done
here are small summaries: medians, means, percentile bootstrap intervals (10,000 resamples, seed 0), a log-log
interpolation, and the per-pair pseudo-session correction of saved A21 slopes, which reproduces `confirm.json`
exactly. The whole script runs in under a minute on the laptop with one thread per library.

Each figure is saved as a vector PDF and a 200 dpi PNG preview. All PNGs were opened and checked for overlapping
text, legibility at print size, axis units and colour consistency after the last build.

## Current figure map (authoritative; supersedes the per-figure sections below where they differ)

The per-figure sections below record how each figure was first built and later changed; several describe panels that
have since moved or been replaced. This map gives the current printed number, file, panels and sources.

| Printed | File | Panels and sources |
|---|---|---|
| Figure 1 | `fig1_design.pdf` | a schematic; b task timescales (`results/a17/timescales.json`); c predictable share of the prior (`results/a17`) |
| Figure 2 | `fig2_horizons.pdf` | a P1 angles (`results/stats/d5/geometry_sessions.csv`; y axis from 25 deg so all 13 mice show); b P2 prior scores (`results/stats/d5/session_scores.csv`), dashed line = full population, session median 0.108 (`results/a16/sessions_d5.csv`); c P3; d elapsed-time R^2 (raw, no null) |
| Figure 3 | `fig4_sensitivity.pdf` | a A41 detection frequency (`results_sim/a41/plant_summary.csv`); b prior equivalents (`results/restructure_2026-12-07/summary.json` calib), probit thresholds without floor (`results/design_review_2026-12-07/summary.json` ed50), conditional exclusion (restructure `bound`) |
| Figure 4 | `fig3_identifiability.pdf` | a task-only identifiability (`results_task_kernel/identifiability.csv`); b A21 gate rates at alpha 0.05, 10,000 resamples (`results/final_checks_2026-12-07/summary.json` `gate`, scripts/94); c PSID null percentiles (`results_fu/psid2/cells.csv.gz`, sup_all) |
| Figure S1 | `figS2_a21_confirmatory.pdf` | A21 confirmatory per-mouse slopes (`results_a21_pool/`) |
| Figure S2 | `figS5_history.pdf` | history association: raw gains and rank scores with movement controls (`results_a23_pool`, `results_a24`, `results_a26`, `results_a30/nosq`, `results_a31`) |
| Figure S3 | `figS4_ranksweep.pdf` | A29 stage 2 entry ranks (`results/a29/`) |
| Figure S4 | `fig5_simulation.pdf` | a A36 exact vs rule; b A37 finite samples; c A38 multi-horizon (`results_sim/a36`, `a37`, `a38`) |
| Figure S5 | `figS3_rule_errors.pdf` | A39 rule errors by departure (`results_sim/a39`) |
| Figure S6 | `figS1_session_mode.pdf` | session-time mode: a around task end (offset to 0 over the last 2 min of task), b breakpoints, c sortings, d slopes (`results/a32`, `a33`, `a44`) |

`fig0_concept.pdf` is built but not used in the report.

## Conventions used in every figure

- **Size and type.** Width is 5.5 in. Text is 7 to 7.5 pt Arial, with 9 pt bold panel letters.
- **Colours.** Each colour has one meaning throughout:
  - blue `#2a6fdb`: the 30 s RRR subspace;
  - teal `#1b9e77`: the 0.5 s RRR subspace;
  - dark grey `#5c5c5c`: PCA;
  - orange dashed `#e66101`: a privileged reference (planted direction, full population, population optimum);
  - light grey thin lines or dots: individual mice or sessions;
  - black dotted: nulls, chance and zero;
  - purple `#7b3294`: the one added hue. It marks CCA, overlapping loadings in the simulations, and the A21
    lagged-CCA objective.
- **Two changes to the colours in the brief:**
  - *PCA grey.* It was darkened from `#7f7f7f` to `#5c5c5c`. The brief's grey failed the dataviz validator against
    the teal: the colour difference was 3.3 for deuteranopes, against a minimum of 8. With all pairs checked, the
    final set of blue, teal, `#5c5c5c`, orange and purple passes. The worst pair under simulated colour blindness
    scores 10.9, and under normal vision 16.4.
  - *How the check was run.* `node` is not installed on this laptop. I ported the validator's checks to Python, with
    the same simulation matrices and thresholds, in a scratch file outside the repository.
- **Identity is never shown by colour alone.** Marker shapes also differ (circle, triangle, square, diamond), and
  every panel has a legend, direct labels or tick labels.
- **Summary statistics.** Each panel uses the statistic of the analysis it re-plots, as listed per panel below:
  - The registered study (Figure 2) used means over mice with percentile bootstrap intervals over mice, so Figure 2
    plots those.
  - The pool history analyses (Figure 3b) are summarised over the 12 stimulus sequences, with bootstrap intervals
    and one-sided sign-flip p values over sequences.
  - Medians appear where the analysis reported medians (A41, A44, A33, A32 and the A21 mouse medians).

---

## fig1_design.pdf: design and timescales (5.5 × 3.45 in)

The caption draft names panels a and b only, but **the figure has three panels: a, b and c**. Please add c to the
caption.

**(a) Schematic.** It is drawn with matplotlib patches and contains no data.
- The stimulus trace, block shading, prior curve and raster are illustrative random numbers.
- The four boxes are: the task (80/20 blocks of 20 to 100 trials, leading to the Bayes-optimal prior), MOs activity
  (0.5 s bins, square-root counts, z-scored; 16 sessions, 13 mice), predictive RRR (a rank-5 encoder W predicting
  activity Δ ahead, Δ = 0.5, 2, 8 and 30 s), and the read-outs (block prior R², current side AUC, elapsed time R²;
  linear decoders, with prior and side scored against pseudo-sessions).
- The bottleneck is drawn in neutral grey, so that it does not imply the 30 s colour.

**(b) Timescales on one log clock.**
- Sources: `results/a17/timescales.csv`, `results/a17/blocks.csv` and `results/a17/timescales.json`.
- Light grey dots are sessions (or blocks), and a black tick marks each median. The plotted medians are:
  - stimulus interval: 3.9 s (16 sessions);
  - prior timescale: 66.9 s, the integrated autocorrelation time of the Bayes prior;
  - block duration: 3.6 min (214 blocks with a duration, of 215);
  - session: 66.5 min.
- The tested horizons are drawn as points at 0.5 (teal), 2, 8 and 30 s (blue).

**(c) Predictable share of the prior's variance against horizon.**
- Source: `results/a17/prior_acf.csv`.
- The black line is the median over 16 sessions of the squared autocorrelation, with its interquartile range in
  grey. The dashed line at 1 is a session-long ramp. Vertical lines mark the tested horizons.
- Labelled points: 0.59 at 30 s, 0.27 at 60 s and **0.02 at 2 min**.
- **Discrepancy, small.** The value at 2 min depends on how the median is taken:
  - the median over sessions of the squared autocorrelation is 0.021 (shown as "0.02");
  - the square of the median autocorrelation is 0.0095² ≈ 0.009 (from `timescales.json`), which is the "about 0.01"
    in the text.
  - At 30 s and 60 s the two agree (0.593 against 0.592; 0.272 against 0.272). Either say "about 0.02", or say that
    the text value is the squared median.

---

## fig2_horizons.pdf: the registered study across horizons (5.5 × 3.5 in, 2 × 2)

The study used rank 5, 16 sessions and 13 mice. Sessions are averaged within each mouse. Grey lines and dots are
the 13 mice. Coloured markers are the means over mice with 95% percentile bootstrap intervals over mice (from
`matrix.csv`). The x-axis gives the horizon in seconds; PCA (grey square) and covariance-matched random subspaces
(open diamond) are the baselines.

**(a) Geometry.**
- Sources: `results/stats/d5/geometry_sessions.csv` (per-mouse means) and `results/stats/d5/primary.csv` (P1).
  Chance comes from `results/subspaces/*_d5.json`, field `floor_mean_deg_mean`.
- Mean principal angle between subspaces, with the bootstrap 95% interval over mice computed here:
  - 0.5 s against 0.5 s (split halves): 58.9° [52.8, 63.9];
  - 0.5 s against 30 s: 71.6° [66.4, 75.2];
  - 30 s against 30 s (split halves): 68.0° [62.1, 72.5].
- Chance (covariance-matched random subspaces, mean over mice) is 67.9°, drawn as a black dotted line.
- The brackets show P1: +12.7° over the 0.5 s floor and +3.6° over the 30 s floor. The registered intervals in
  `primary.csv` are [10.2, 15.1] and [2.2, 4.9]. The Holm p is 0.0026, shown as 0.003 in the title, and 11 of 13
  mice exceed both floors.

**(b) Block prior.**
- Sources: `results/stats/d5/session_scores.csv` (mice) and `matrix.csv` (means and intervals).
- Pseudo-session-corrected R², mean over mice:

  | Feature set | Mean [95% CI] |
  |---|---|
  | 0.5 s | 0.054 [0.006, 0.105] |
  | 2 s | −0.027 [−0.119, 0.059] |
  | 8 s | −0.057 [−0.179, 0.055] |
  | 30 s | −0.046 [−0.156, 0.061] |
  | PCA | 0.013 [−0.027, 0.046] |
  | random | −0.030 [−0.062, 0.000] |

- Orange dashed: the full population with the same decoder.
  - Source: `results/a16/sessions_d5.csv`.
  - Value: **0.108, the session median over 16 sessions** (A19 post hoc convention). The mean over mice would be
    0.159, inflated by one session.
- **Caption note.** The draft caption says "dotted line" for the full population. In this figure it is
  **orange dashed**; black dotted is zero.
- P2 (in the title): Holm p 0.89. The paired-null difference has mean −0.099, median −0.041 and interval
  [−0.218, 0.002]. 4 of 13 mice go in the predicted direction.

**(c) Current stimulus side.**
- Corrected AUC, mean over mice:

  | Feature set | Mean [95% CI] |
  |---|---|
  | 0.5 s | 0.218 [0.169, 0.268] |
  | 2 s | 0.161 [0.130, 0.193] |
  | 8 s | 0.144 [0.108, 0.186] |
  | 30 s | 0.158 [0.110, 0.210] |
  | PCA | 0.240 [0.181, 0.297] |
  | random | 0.218 [0.165, 0.276] |

- P3 (in the title): Holm p 0.0061, shown as 0.006. The paired-null difference has mean 0.061 [0.028, 0.094].
- **Note on the mouse count.** The registered P3 uses a paired-difference null and finds 10 of 13 mice in the
  predicted direction. Differencing the plotted per-horizon corrected AUCs instead gives 11 of 13. Quote 10 of 13.

**(d) Elapsed time.**
- R², mean over mice:

  | Feature set | Mean [95% CI] |
  |---|---|
  | 0.5 s | 0.821 [0.730, 0.888] |
  | 2 s | 0.834 |
  | 8 s | 0.839 |
  | 30 s | 0.841 [0.751, 0.906] |
  | PCA | 0.800 [0.712, 0.864] |
  | random | 0.641 [0.510, 0.751] |

---

## fig3_identifiability.pdf: identifiability and the history association (5.5 × 3.55 in)

Panel a is at top left, panel b (the forest plot) fills the right column, and panel c is at bottom left.

**(a) Task only, no neural data.**
- Source: `results_task_kernel/identifiability.csv`, written by `scripts/44_task_identifiability.py`. This is the
  source of the manuscript's "Identifiability of the prior" figure.
- What is plotted: the share of the ideal prior's variance explained by stimulus memories, against the probability
  that the stimulus falls on the block's side. Each value is the median over 200 simulated sessions of 600 trials.
  - Solid line: all seven memories (time constants 1 to 64 trials). The grey band is the IQR for the IBL block
    lengths.
  - Dashed line with open markers: the best single memory, as its squared correlation with the prior.
  - Light grey lines: the other two block-length laws.
- At the IBL task (probability 0.8, blocks of 20 to 100 trials):
  - the best single memory has a 4.0-trial time constant, with r = 0.934, so r² = **87.3%**;
  - the seven memories explain **90.0%** (IQR 89.2 to 91.0%).
- Over all 15 tasks, the residual share is 2.2% to 10.6%, and the best single time constant runs from 1.5 to 19.8
  trials.

**(b) Forest plot of the null-relative history association.**
Each row shows the mean over 12 stimulus sequences with its bootstrap 95% interval over sequences. The text at
the right of each row gives the number of sequences with a positive mean and the one-sided exact sign-flip p over
sequences, **uncorrected**. Open circles show the same pairs without movement covariates. The two sub-axes have
separate scales and labels: rank scores on top, centred swap scores below. The registered A30 "full" version is
not plotted, because it is numerically invalid. Rows, with their source and sample:

| Row (plain words) | Source and sample | Mean [95% CI] | Positive sequences | p |
|---|---|---|---|---|
| Own choice-selected latent vs pseudo-session latents (A23) | `results_a23_pool/confirm.json` tests.J0; 456 pairs, 74 mice | +0.097 [0.061, 0.132] | 11/12 | 0.0007 |
| + wheel speed and previous reaction time (A24) | `results_a24/summary.json` control.J0_control.rank; 456 pairs | +0.088 [0.054, 0.124] | 11/12 | 0.0007 |
| + video motion energy, pupil, licks, wheel (A26) | `results_a26/summary.json` primary.adj.rank_pseudo; **A26's own primary sample: 385 pairs, 139 sessions, 70 mice** | +0.065 [0.015, 0.108] | 10/12 | 0.013 |
| + pose and previous-trial movement, no squared terms (A30, post hoc) | `results_a30/nosq/summary.json` secondary.full.rank_pseudo; **all 456 pairs, 74 mice** | +0.048 [0.005, 0.094] | 8/12 | 0.036 |
| Own vs other mice's choices on the same sequence (A24 swap null, rank score) | `results_a24/summary.json` swap.rank; 456 pairs, median 26 donors | −0.083 [−0.158, −0.017] | 3/12 | 0.98 |
| Many-donor swap, 20 min detrend (A31 primary; centred score) | `results_a31/summary.json` p20.c_swap; 456 pairs, median 79 donors (range 2 to 91) | −0.001 [−0.086, 0.066] | 8/12 | 0.51 |
| Same, no detrend (A31) | p0.c_swap; 456 pairs | +0.030 [−0.007, 0.073] | 7/12 | 0.099 |
| Same, with A26 movement covariates (A31) | adj.c_swap; 385 pairs | −0.015 [−0.089, 0.040] | 8/12 | 0.62 |

Notes on panel b:

- **Open circles.** On the A26 row the open circle is +0.093: A26's 385 pairs without adjustment
  (primary.unadj). On the A30 row it is +0.065: A30's 456 fits without adjustment (secondary.unadj).
- **A30 with A26's covariates.** This version is not drawn: +0.043, p 0.044.
- **A30's own primary sample.** It is the 275 pose-complete pairs (58 mice), with +0.043 and p 0.074. That sample
  is not plotted, because the brief asked for all pairs.
- **The A23 p value.** The plotted 0.0007 is the uncorrected sign-flip p. The text quotes Holm p 0.002.

**(c) Raw predictive improvement.**
- Source: `results_a23_pool/sessions/*_stats.parquet`, rows with stat J0. Column `real` is the held-out
  log-likelihood gain over a model without a latent; `null_median` is the pseudo-session median.
- Grey histogram: the choice-selected latent's gain over 456 session–region pairs (74 mice). It is positive in
  **37.9%** of pairs, with median **−0.0136 nats per trial** (dashed line).
- Black dotted outline: the median gain of the pseudo-session latents in each pair. Its median over pairs is
  −0.034. The real gain exceeds its own pseudo median in 61.4% of pairs.
- The axis is clipped at ±0.4. The 22 pairs with a value beyond that are drawn in the edge bins.

---

## fig0_concept.pdf: three problems between a predictive subspace and a cognitive interpretation (5.5 × 1.75 in)

Schematic, no data panels, neutral colours (not the series colours). Three boxes (representation selection, statistical
recovery, computational identifiability) and a grey band under the first two stating that injection-recovery measures
both together and does not separate them. The numbers printed in it are read from saved results: 50% per-plant detection shares from
`results/design_review_2026-12-07/summary.json` (`ed50`: 0.55%, 0.73%, 0.85%) and the prior's planted-share equivalent
from `results/restructure_2026-12-07/summary.json` (`calib.cv`: median 0.083%, 95% session-bootstrap 0.040% to 0.198%).

## fig4_sensitivity.pdf: detection limits (5.5 × 2.6 in; rebuilt 7 December)

**(a) Injected prior-like latent, session-level detection.**
- Sources: `results_sim/a41/plant_summary.csv` (column `*_share_units_majority`) and, for the band,
  `results/restructure_2026-12-07/summary.json` (`calib.cv.median_eq`, `calib.cv.boot95_eq`).
- Y axis: fraction of the 16 sessions in which at least 2 of 3 plants exceed the 95th percentile of 50 unplanted
  pseudo-priors. X axis: planted share (log), share 0 left of an axis break.

| Planted share | 0.05% | 0.1% | 0.2% | 0.5% | 1% | 2% | 5% | 10% |
|---|---|---|---|---|---|---|---|---|
| 30 s RRR | 0 | 0 | 1 | 6 | 11 | 15 | 16 | 16 |
| 0.5 s RRR | 0 | 0 | 0 | 3 | 12 | 13 | 16 | 16 |
| PCA | 0 | 0 | 1 | 1 | 10 | 14 | 16 | 16 |
| planted direction (privileged) | 12 | 15 | 16 | 16 | 16 | 16 | 16 | 16 |

- Per-plant null exceedance at share 0 (not drawn; in the caption): 6.25% (30 s), 4.2% (0.5 s), 2.1% (PCA), 10.4%
  (planted direction).
- Grey band and tick: the prior's planted-share equivalent from the cross-validated estimate with per-session
  calibration, 0.040% to 0.198% (median 0.083%). The band used until 7 December (0.125% to 0.140%, from the in-sample
  estimate's point values) is superseded.

**(b) Summary on one planted-share axis.**
- Rows 1 and 2: the prior's planted-share equivalent, cross-validated (0.083%, 0.040% to 0.198%) and pre-specified
  in-sample (0.142%, −0.013% to 0.350%; the arrow marks a lower end below the axis), from `calib`.
- Rows 3 to 6: 50% per-plant detection shares (probit on log share, all sessions and plants) with session-bootstrap
  intervals, from `results/design_review_2026-12-07/summary.json` `ed50`: planted direction 0.029% (0.012% to
  0.057%), 30 s 0.55% (0.38% to 0.84%), 0.5 s 0.73% (0.48% to 1.10%), PCA 0.85% (0.66% to 1.08%).
- Row 7: for each planted share, whether the real prior's 30 s corrected score (recomputed with A41's 50 nulls and
  correction) is lower than the plants' across mice at p < 0.05 (filled) or not (open); from `bound` in
  `results/restructure_2026-12-07/summary.json`: filled at 1%, 2%, 5% and 10%.

## figS4_ranksweep.pdf: rank sweep (A29 stage 2; supplement)

Moved from the former Figure 4b without change. Sources `results/a29/stage2_corrected.json` and
`results/a29/stage2.json`. Prior: 2 of 16 entries (ranks 6 and 8); pre-specified margin predicted 10, corrected 6;
Spearman 0.21 [−0.08, 0.56] and 0.35 [0.05, 0.77]. Stimulus memory: 5 of 16 entries; Spearman 0.33 and 0.37.

## fig5_simulation.pdf: simulation (5.5 × 2.2 in, three panels; in Supplement F since 7 December, panel titles without identifiers)

The A39 panel was moved to Supplementary Figure S3, because the caption draft has three panels.

**(a) A36: rule against exact population boundary (RRR).**
- Source: `results_sim/a36/cells.csv`.
- Axes: x is the rule's boundary; y is the exact boundary minus the rule's, both in log10 variance-ratio units.
- **What the n's count.**
  - Each point is one A36 grid cell for RRR in which the rank is below the number of latents (non-trivial), and in
    which **both** the exact and the rule boundary are finite, so that z is recovered above some ratio and not at
    every ratio on the grid.
  - Orthogonal is n = 1,793: designs `nd1_c0` and `nd3_orth`.
  - Overlapping is n = 2,998: designs `nd1_c0.5`, `nd3_c0` and `nd3_c0.5`. In these, the loadings of the relevant
    latent and the nuisances are not mutually orthogonal.
  - Cells in which either boundary is infinite ("always" or "never" on the grid) are excluded. For the overlapping
    RRR cells, the categories agree in 99.1% of cells (`summary.json`).
- **Orthogonal cells.** All lie exactly on 0; the maximum absolute difference is 0.
- **Overlapping cells.**
  - The exact boundary is below the rule's in **88.3%** of cells.
  - The median difference is −0.087 and the most extreme is **−1.13** log10 units; the largest positive difference
    is +0.09.
- **Not plotted:** CCA overlapping cells (2,492): 84.6% below, largest absolute difference **1.71**. PCA (3,600):
  83.3% below, largest 0.28. These give the text's "83 to 88%" and "1.1 (RRR) and 1.7 (CCA)".

**(b) A37: learning curves.**
- Source: `results_sim/a37/summary.csv`.
- Filter: base configuration, pooled centring, one trajectory, ridge fraction 0.001, p = 60, τz = 20. One row per
  case and N was checked.
- What is plotted: the median over 20 seeds of the estimated encoder's population recovery, with the IQR as a band.
  - Orange dashed at 1: the population optimum for cases 1 and 3. Case 2's optimum is 0.
  - Black dotted: chance (95th percentile, rank 2) at 0.088.

| Case | N = 1,000 | N = 20,000 | N = 200,000 | Recovered at 200,000 |
|---|---|---|---|---|
| Case 1 (ratio 0.01, rank 2) | 0.018 | 0.006 | **0.075** (IQR 0.009 to 0.193) | 0 of 20 seeds; 0 at every N, so 0 of 200 fits |
| Case 3 (ratio 0.05, rank 2) | 0.022 | **0.50** | **0.954** | 20 of 20 |
| Case 2 (ratio 0.1, rank 1) | 0.002 | 0.000 | 0.000 | — |

- Case 4 is not drawn. It is the centring and estimand case.

**(c) A38: multi-horizon objectives against the best single horizon at matched rank.**
- Sources: `results_sim/a38/boundaries.csv`, with non-trivial conditions taken from `population.csv` (field
  `trivial_k_ge_K`).
- Each point is one non-trivial condition (nuisance set, loading type, τz and rank). The y value is the
  multi-horizon boundary minus the best (lowest) single-horizon boundary at the same rank, in log10 units. There
  are 32 conditions for each of three weightings: uniform over 4 horizons, uniform over log-spaced horizons, and
  inverse-variance over 4 horizons.
- **No point is below 0.** Over the 72 finite comparisons the excess runs from +0.021 to +1.39, with median +0.142.
- In 0 conditions does the multi-horizon objective never recover z while a single horizon does.
- In 8 conditions (24 comparisons) no single horizon recovers z; the multi-horizon objectives do not either. These
  are not drawn.
- The text's "0 of 1,600 population conditions" comes from the A38 result note over `population.csv`. It is not
  recomputed here.

---

## figS1_session_mode.pdf: the session-time mode (5.5 × 3.7 in)

**(a) A44: the slow mode around the end of the task.**
- Source: `results/a44/windows.csv`.
- Each session's slow mode is offset so that its last 2 min of task are 0. The light grey lines are the 14
  sessions. Blue is the median over sessions in 1 min bins: solid during the task, dashed after the task (the
  spontaneous period, shaded).
- The solid black line is the task end. The dashed line is the median hinge breakpoint, −6.75 min.

**(b) Hinge breakpoints.**
- Sources: `results/a44/sessions.csv` and `results/a44/summary.json`.
- The breakpoints, in minutes from task end: −10, −10, −10, −8.5, −8, −8, −7, −6.5, −6.5, −6, −3, −2.5, +2.5, +4.5.
  - The median is **−6.75 min**.
  - None of the 14 lies within ±2 min of the task end (shaded).
  - **Three sit at the search limit of −10 min** (dotted line), so the true breakpoint may be earlier in those.
- Other A44 numbers, which are not plotted:
  - slope before the breakpoint 0.035 and after it −0.00006 SD per minute;
  - time term positive in 14 of 14 (p = 6e-5);
  - trial term positive in 8 of 14 (p = 0.40);
  - pseudo-boundaries: real breakpoint below in 12 of 14 (p = 0.0065).

**(c) A33: original against re-sorted spikes.**
- Source: `results/a33/sessions.csv`, column `slow_mode_corr`.
- Correlation of the two sortings' slow-mode time courses over 15 sessions (one session had no usable
  original-sorting units). The median is **0.976**, at least 0.9 in 14 of 15, with a minimum of 0.823.

**(d) A32: slope during the task and at rest.**
- Sources: `results/a32/sessions.csv` and `results/a32/summary.json`.
- For each of 14 sessions (12 mice): the whole-task slope (filled) and the spontaneous-period slope (open), in task
  SD per minute.
- The spontaneous slope is positive in **3 of 14**, with median −0.003, against a whole-task median of +0.045.
  Sign test p = 0.99.

---

## figS2_a21_confirmatory.pdf: A21 confirmatory run, per-mouse slopes (5.5 × 2.1 in; optional)

- **Data.** Only the CONFIRMATORY run, `results_a21_pool/` (`confirm.json` and `sessions/*_slopes.parquet`), is
  used. The post hoc rerun (`results_a21_pool_fixed/`) is not.
- **How the slopes were obtained.** Per pair, the corrected slope is the real slope minus the median of the
  pseudo-session slopes, the same computation as `corrected_slopes()` in `scripts/35_confirm_A21.py`. These are
  averaged within each mouse. The script checks that the recomputed mouse median equals `confirm.json`. It does
  (H1 +0.000156, H2 −0.000528), and the figure is refused if it does not.
- **What a slope is.** The least-squares slope of a content score on log2 of the horizon over 0.5 to 60 s, for the
  lagged ridge CCA objective on nuisance-removed data (the A21 primary objective, drawn in purple). So the unit is
  "per doubling of horizon".
- **What is drawn.** Grey dots are the 74 mice, sorted. The purple line is the median over mice, with a bootstrap
  95% interval of the median as a band. Mice outside the plotted range are drawn as triangles at the edge: 4 in a
  and 2 in b.

**(a) H1, block prior content (selected decoder metric: chunked out-of-fold R²).**
- Median **+0.0002**, interval [−0.0010, +0.0016].
- 38 of 74 mice go in the predicted direction (a rise).
- Holm p **0.91**; the reading is inconclusive, capped by the gate. The gate's worst-case false-positive rates were
  0.69 for the selected metric and 0.89 to 0.99 for the others.

**(b) H2, current side (AUC gained over a choice model).**
- Median **−0.0005**, interval [−0.0008, −0.0003].
- 52 of 74 mice go in the predicted direction (a fall).
- Holm p **0.002**; the reading is supported.

The panel letter b was moved left so that it no longer overlaps the y-axis label.

---

## figS3_rule_errors.pdf: where the ranking rule fails (A39; 5.5 × 3.3 in; optional)

- **Source.** `results_sim/a39/boundaries.csv`. These are population-optimum boundaries for RRR, CCA and PCA at
  horizons 1, 4 and 16 and ranks 1 and 2. The base cell (overlapping-loadings case at cos 0) is omitted.
- **What is plotted.** Each row is a departure from the base model, with one dot per cell. The x value is the exact
  boundary minus the rule's, in log10 variance-ratio units.
  - Negative means the rule is pessimistic: the latent is recovered earlier than the rule says.
  - Arrows at the left edge are infinite differences, with their cell counts. Each means the exact optimum recovers
    z at every tested ratio, down to 1e-4, where the rule gives a finite boundary, or the rule says "never" where
    the exact optimum recovers z.
  - There are no +∞ cells.
- **Values by row.**

| Departure | Finite range (log10) | Infinite cells | Comment |
|---|---|---|---|
| Overlapping loadings (cos 0.3 to 0.9) | −0.27 to +0.33 | 14 at −∞ | All at cos 0.9 |
| Correlated innovations | −0.08 to +0.05 | 4 at −∞ | |
| Relevant latent drives nuisance | −0.10 to +0.03 | 6 at −∞ | |
| Nuisance drives relevant latent ("inherited predictability") | −0.28 to +0.10 | 30 at −∞ | |
| Relevant latent drives an observable | −0.80 to −0.02 | 16 at −∞ | 14 at strength 0.9, where z is recovered at every ratio: "more than 2 log10 units" pessimistic. 2 at strength 0.5: CCA at h = 16, where the rule says "never" |
| Rotating nuisance loading | −0.13 to **+2.33** | none | CCA, h = 16, rank 2; RRR's maximum is +2.04 |
| Intermittent relevance, switching time constant, random-walk nuisance | 0 exactly | none | |

- **Sign convention.** The brief quoted "rotating loading −2.3, downstream observable > +2", which is rule minus
  exact. The data, and this figure, use exact minus rule: rotating +2.33, downstream observable −∞.
- **Recovery without identifiability.** Some −∞ cells, especially at cos 0.9, are cases of high normalised recovery
  at negligible absolute R² (the A39 caveat).
- **Fixes.** Infinite-count labels are now offset vertically by method (RRR above, CCA in the middle, PCA below). The
  "rule pessimistic / rule optimistic" annotations sit inside the panel above the rows, clear of the tick labels.

---

## Panels dropped or substituted

- **Figure 5, A39 panel.** Not in the main figure, which keeps the three panels a to c the caption draft expects. It
  is available as Supplementary Figure S3.
- **Figure 3a.** It shows the saved 15-task table (share explained against the block-side probability, with the IBL
  task marked), not a curve against memory time constant k. A curve over k would require re-simulating the task,
  which the brief excluded.
- **Figure 4b.** It is drawn as one row per session (observed and both predictions), not as a predicted-against-
  observed scatter. In the scatter, the 14 censored sessions overlapped at the "none" corner and could not be read.
  The censored "none" position is kept as a separate column.
- **Figure 2.** It is laid out 2 × 2 at 3.5 in tall, not as a 1 × 4 row. In the 1 × 4 version the tick labels
  (PCA, random) and the titles collided at 7 pt.

## Discrepancies with the numbers quoted in the brief

> Status on 7 December: items about the 2-minute predictability value, the Figure 2b full-population statistic, the
> Figure 4 band and recovery strength, and the dropped Figure 4b panel are obsolete; see "Changes of 7 December" at the
> end and the current fig2, fig4 and figS4 sections. Figure 0 and Figure S4 are built by `make_figures.py fig0 figS4`.

1. **ρ² at 2 min.** The plotted median is 0.02. The text's "about 0.01" is the square of the median ρ (figure 1c,
   above).
2. **P3 mice.** The registered statistic gives 10 of 13 mice. Differencing the plotted per-horizon AUCs gives 11 of
   13 (figure 2c).
3. **A39 sign convention.** It is reversed relative to the brief (figure S3).
4. **Full-population reference.** It is drawn orange dashed, not dotted. Its value is the session median 0.108, not
   the mean over mice 0.159 (figure 2b).
5. **The 10.4% line in figure 4a.** It is a per-plant rate, not a per-session rate; at share 0, every method detects
   in 0 of 16 sessions.

Everything else matches `CLAIMS.md` and the overnight report:

| Quantity | Value |
|---|---|
| P1 | +12.7° and +3.6°, Holm p 0.0026, 11 of 13 mice |
| P2 | Holm p 0.89, 4 of 13 mice |
| Prior timescale | 66.9 s |
| Session | 66.5 min |
| Block | 3.6 min |
| Stimulus interval | 3.9 s |
| ρ² at 30 s and 60 s | 0.59 and 0.27 |
| 4-trial memory | 87% |
| Seven memories | 90% |
| A23 | +0.097, 38% of pairs positive, median −0.014 |
| A24 | +0.088; swap −0.083 |
| A26 | +0.065 |
| A30 (no squares) | +0.048 |
| A31 | −0.001, p 0.51 |
| A41 | 0, 0, 1, 6, 11, 15 of 16 sessions; 73%, 67%, 60%; 10.4% |
| A29 | 2 of 16 entries; 8 false predicted entries; corrected 7 and 10 ranks late; ρ 0.21 |
| A36 | 83 to 88%; 1.13 and 1.71 |
| A37 | 0.075 at 200,000, 0 of 200 fits; case 3: 0.50 and 0.95 |
| A44 | −6.75 min, 0 of 14 abrupt |
| A33 | 0.976 |
| A32 | 3 of 14 |
| A21 | H1 +0.0002, 38 of 74, Holm 0.91; H2 −0.0005, 52 of 74, Holm 0.002 |


## Changes of 7 December (restructure)

- Figure 2b: the full-population line is now the mean over mice (0.159, from `results/a16/sessions_d5.csv`), matching
  the markers; the session median (0.108) is given in the caption. P-values in panel titles use two significant figures.
- Figure 3b: analysis identifiers removed from row labels.
- Figure 4 rebuilt (above); the former panel b is Figure S4.
- Figure 5 moved to the supplement; titles "Rule vs exact optimum", "Finite samples", "Multi-horizon objectives".
- Figure 0 (concept) added.


## Changes of 7 December (final revision)

- Figure 0 (concept) removed from the report; its distinctions are stated in the introduction. The function and files
  remain for reference.
- Figure 3 rebuilt as a specificity figure: (a) task-only identifiability (unchanged; `results_task_kernel/identifiability.csv`);
  (b) the redesigned test's simulation gate, rate of a significantly rising "prior" slope by condition for the selected
  decoder D1 under the CCA objective after nuisance removal (`results_a21_sim/gate_rates.csv`, column `rate_cca_nr`:
  no-drift prior 0.000, per-unit drift prior 0.022, low-rank drift prior 0.640, drift only 0.072, one-trial memory 0.667,
  six-trial memory 0.688); (c) supervised PSID on the registered recordings, per-mouse mean null percentile (1 − p) by
  target (`results_fu/psid2/cells.csv.gz`, method `sup_all`; medians over 13 mice: prior 0.930, four-trial memory 0.970,
  prior beyond past stimuli 0.438, previous side 0.836).
- Figure S5 (supplement D): the former Figure 3 panels on the history association (raw held-out gain; rank-score forest),
  unchanged in content.


## Final review fixes (7 December)

- Figure 3 (printed Figure 4) panel b now plots every condition at a common alpha of 0.05, recomputed from the saved
  simulated slopes (`scripts/93_dependence_audit.py gate_alpha`; `results/dependence_audit_2026-12-07/summary.json`):
  prior no drift 0.000, prior + per-unit drift 0.077, prior + low-rank drift 0.850, drift only 0.092, one-trial memory
  0.668, six-trial memory 0.677. The saved `gate_rates.csv` mixes alpha 0.05/3 (prior conditions) and 0.05 (no-prior).
  Bars are neutral greys (light: prior present; dark: no prior). Panel a legend moved below the axes.
- Figure 4 (printed Figure 3) panel a: the 0.05 tick is unlabelled to avoid overlapping labels.
- Figure 2a: "chance" label moved; Figure 1b: horizon label raised; Figure S2 (history): legend removed (caption
  explains markers), long row label shortened; Figure S4b: legend moved; Figure S6a: medians drawn only where at least
  5 sessions contribute; Figure S3: title clear of the panel letter.

## Final corrections (7 December, last revision)

- fig2: y axis of panel a starts at 25 deg (one mouse, DY_014, with angles 29 to 44 deg, was previously off the axis);
  panel b's dashed line is now the full-population session median (0.108), not the mouse mean (0.159, raised by one
  session in which the decoder was unstable).
- fig3_identifiability (printed Figure 4): panel b now reads `results/final_checks_2026-12-07/summary.json` (`gate`,
  scripts/94: 10,000 resamples per condition, alpha 0.05): prior no drift 0.000, prior + per-unit drift 0.081, prior +
  low-rank drift 0.828, drift only 0.082, one-trial memory + drift 0.659, six-trial memory + drift 0.693 (Monte Carlo
  SE at most 0.005). The earlier scripts/93 `gate_alpha` values (1,000 resamples) are superseded for the figure. Panel
  a text shortened (it overlapped the axis); panel c label "block prior"; tick and legend text at 7 pt.
- fig4_sensitivity (printed Figure 3): 0.05 tick labelled; tick labels at 7 pt; panel b label "prior, in-sample";
  x label "planted share or prior equivalent (%)".
- fig1: horizon label moved beside the horizon row (it was struck through by the stimulus-interval tick); white
  backgrounds behind the panel c labels.
- fig5: legend of panel b moved below the axes (it overlapped the case 3 curve); y label shortened.
- figS4_ranksweep: panel titles offset from the panel letters.
- figS1: x range extended to 23.5 min so the longest spontaneous period is shown; breakpoint label moved right of its
  line; identifiers removed from panel titles; tick labels at 7 pt.
- figS2_a21: zero line drawn above the median band. figS5_history: reference lines stop below the legend.
  figS3_rule_errors: identifier removed from the title.
