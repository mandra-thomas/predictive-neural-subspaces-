# Predictive neural subspaces

**Course report.** The final course report is `course_report/main.pdf` (sources in `course_report/`; build
instructions in `course_report/README.md`), built from tag `course-report-final-v4-2026-12-08`:
[final report PDF at that tag](https://github.com/mandra-thomas/predictive-neural-subspaces-/blob/course-report-final-v4-2026-12-08/course_report/main.pdf).
Earlier versions are preserved at tags `course-report-final-2026-12-07` (first submission),
`course-report-final-2026-12-08` (uncompressed 35-page revision),
`course-report-final-v2-2026-12-08` (compressed version before the wording corrections) and
`course-report-final-v3-2026-12-08` (before the last ten wording fixes). The folder `report/` holds an earlier version of the report and is
superseded. The rest of this README describes the project record as it developed.

Does the prediction horizon of an objective determine what a neural population subspace encodes?

This project (CSE 8803, Georgia Tech, Fall 2026) fits lagged reduced-rank ridge regression to IBL Brain-Wide Map
recordings from mouse secondary motor cortex (MOs; 16 sessions from 13 mice) at lags of 0.5, 2, 8 and 30 s. It then
compares the resulting subspaces' geometry and what can be decoded from each: the Bayes-optimal block prior, stimulus
side, choice, feedback, wheel speed and elapsed time. The short answer is that the block prior shows no detectable rise
with horizon, and every low-dimensional summary, long-horizon or not, is dominated by a slow "session-time mode".
Post hoc follow-ups on the `pilot-timescale-fix` branch (the registered study is frozen on `master` and at tag
`freeze-2026-11-23-post-talk`):
- **A17** measures the timescales: the prior's own autocorrelation timescale is about 12 trials counted per trial
  (67 s counted per 0.5 s bin), far shorter than a block, and extending the lags to 4 minutes on detrended data
  selects no prior.
- **A18** is a calibrated simulation on the recorded tasks. Without drift, a prior of the recorded size is picked up
  by the 30 s subspace; drift of the recorded size removes it while the full population still decodes it. The pre-set
  reading is "intermediate": the horizon change did not fall to zero as the "drift sufficient" reading required, so
  drift is neither a sufficient explanation under the pre-set rule nor an established cause. A strong
  memory of the last stimulus, as strong as the recorded previous-stimulus decodability requires if there is no prior,
  produces a corrected prior score of 55 to 69% of the recorded session median (medians compared with medians), so that score alone cannot separate a block prior from
  stimulus memory. A latent
  state-space model with an explicit drift term failed its pre-set gate on simulated sessions and was not run on the
  recordings.
- **A19** checks one session with an implausible score (SWC_038): it does not drive the registered result, but did
  drive one post hoc reference value.
- **A20** tests the explanation at long horizons and runs checks that were proposed but never run:
  - *Long horizons.* No horizon up to 4 min selects the prior, in the raw recordings or in the calibrated simulation
    with drift. Without drift, simulated prior content falls beyond 30 s.
  - *Power.* The registered P2 test did not reach 80% power even for a rise of 0.20 by the better-calibrated
    (median-centred) estimate; the mean-centred estimate (80% at 0.19) overstates power. Either way the rise needed is
    larger than the full population's own prior score. The registered bootstrap interval covers about 90% rather than 95%.
  - *Stimulus memory.* A 6-trial memory with no prior can exceed the recorded prior score; the history control
    removes it.
  - *Latent model.* Without its trial-history inputs it keeps the prior without drift, but still loses it under
    calibrated drift.
  - *In-fold subspaces.* Fitting the subspaces inside the decoder's folds leaves P2 negative.

Two further follow-ups on the `redesign-a21` branch use a new sample: 456 (session, region) pairs from 74 mice that
share no data with the original 13. Each design and its simulation gate were committed before any outcome
(prospectively documented, post hoc relative to the registered study).
- **A21** re-asks the horizon question with directions ranked by persistence instead of variance.
  - The current stimulus fades with horizon. This is supported (55 of 74 mice, Holm p = 0.0008).
  - The prior-related signal does not rise with horizon, and the mean of the last six stimuli carries as much.
  - The gate showed that a horizon slope cannot tell a prior from a six-trial memory, so the prior readings are
    "inconclusive".
  - Two decoder bugs found afterwards were fixed and everything was rerun (notes 13 and 14); no reading changed.
- **A22** asks which function of the trial history the whole pre-stimulus population follows.
  - Memories of past stimuli and of past choices are decodable across the brain, peaking at 2 to 4 trials.
  - The mice's choices follow their own choice history, not the ideal prior (160 of 161 sessions).
  - After block switches the neural readout updates more slowly than the ideal observer.
  - The tests that would separate a block belief from a memory were unpowered by the gate. The reason is the task
    itself: the ideal prior is about 90% a linear memory of the last few stimuli, and in any block task of this kind
    the Bayesian-only part stays at about a tenth or less (note 15). What changes with block statistics is the
    memory's length.
- **A23** fits one latent history variable that drives both the choices and every unit's pre-stimulus activity, with
  352 candidate update rules compared by held-out likelihood.
  - Activity is associated with the latent the mouse's choices select more than with pseudo-session latents (11 of
    12 stimulus sequences, Holm p = 0.002). This is a null-relative association from an exploratory analysis: the
    pool had already been analysed by A21 and A22. In most pairs the latent does not improve raw held-out
    prediction over no latent (raw gain positive in 38% of pairs). The latents activity prefers are slow choice-bias
    variables, so a shared slow state or movement could produce the association (A24 to A28 test this).
  - Block filters, the ideal prior and short linear memories do about equally well. The Bayesian-versus-linear test
    is inconclusive, and the gate shows it has no power at this signal size, so the model change does not overcome
    the task's limit.
  - The report has an A23 appendix and the slides two A23 frames (5 December).
- **A24 to A29** (5 December, after two outside reviews; each specified before its outcome; exploratory).
  `CLAIMS.md` lists every claim with its evidence.
  - A23's association is largely shared with other mice on the same stimulus sequence (it fails a session-swap null).
  - It survives wheel and reaction-time control. With video-derived motion energy, pupil, licking and signed wheel
    movement it survives against pseudo-sessions but at about half its size.
  - A shared slow state could produce it only at strengths that would give the mice far more slow choice bias than
    they show (simulation gate).
  - A drift-removal sweep cannot tell whether removing drift removes a confound or the target.
  - The session-time mode is carried disproportionately by units whose spike amplitude drifts (stable-unit control).
  - Whether the variance budget predicts recovery across ranks is not yet testable with existing results.

All reviews of this repository so far were AI-agent reviews (Claude subagents), not independent human review. The
report (`report/main.tex`, `report/main.pdf`) was rewritten on 25 November to include A17 to A19, updated on 1 December with A20, and on
4 December with A21 (rerun with both decoder fixes) and A22 as appendices, with a summary paragraph in the discussion
and one added sentence each in the abstract and conclusion (draft; the AI-use statement is left for the author). The slides gained a
post-talk section on A21 and A22 the same day. On 5 December A23 was added: an appendix, a sentence in the abstract,
conclusion and limitations, a discussion paragraph extended to three follow-ups, an amendments-table row, and two
post-talk slides.

## Where to find what

| File or folder | Contents |
|---|---|
| `RESULTS.md` | Every reported number, with its source file, the averaging used, and the interpretation |
| `AMENDMENTS.md` | The dated pre-registration record: deviations from the proposal (D1 to D10), additions (A1 to A20), the post hoc robustness check (P1h) and dated correction notes. An index at the top gives each entry's date and status |
| `ANALYSIS_LOG.md` | Append-only log; every script run adds a row |
| `course_report/` | Submitted course report (`main.tex`, `main.pdf`, sections, supplements, figures) |
| `report/` | Earlier report (`main.tex`, `main.pdf`), superseded by `course_report/` |
| `slides/` | Final presentation (`slides.tex`, `slides.pdf`, `slides_notes.pdf`; the post-talk section after "Takeaways" was added on 4 December), the frozen submission copy as presented (`presentation_andra-thomas.pdf`), corrections to the presented slides (`ERRATA.md`) and the office-hours notes of 24 November (`office_hours_2026-11-24.md`) |
| `reports/` | Literature review on slow neural modes; `math_walkthrough/` (a mathematical explainer) and `project_briefing_2026-11-24.md` (a working briefing). Both were prepared by Claude (an AI assistant) for the author and are not part of the course report |
| `research_notes/` | Literature notes |

Three labels are used throughout. **Pre-registered** means written in a timestamped commit before the relevant data
were analysed; it applies to the primary tests, the deviations D1 to D9, and additions A1 to A12. **Prospectively documented
exploratory** applies to A13 to A15: each design and reading rule was committed before its data were analysed, but
after the 20 November analysis freeze. **Post hoc** applies to D10 (a bug fix), P1h, the two A14 post hoc checks, A16,
A17, A18, A19 and A20, which were designed after the relevant results were seen, and to notes 13 to 15. A21 and A22
are post hoc relative to the registered study but prospectively documented: each was committed before any of its own
outcomes, with a simulation gate that caps its readings.

## Setup

```bash
conda env create -f environment.yml && conda activate pns
git clone https://github.com/int-brain-lab/paper-brain-wide-map && pip install -e paper-brain-wide-map
pip install -e .
pytest -q                      # unit tests + synthetic end-to-end controls (about 2 min)
```

One-time IBL login with your own account (https://openalyx.internationalbrainlab.org/signup). Run this in your own
terminal; the password is typed at a prompt and only a token is cached in `~/.one`:

```bash
python -c "import one.params as p; p.setup('https://openalyx.internationalbrainlab.org', silent=True, username='YOUR_USERNAME')"
python -c "from one.api import ONE; ONE(base_url='https://openalyx.internationalbrainlab.org', silent=False)"
```

Scripts 01, 02, 09 and 12 download from the IBL servers. Script 17 goes through ONE but reads only files already in
the local ONE cache. Everything else reads the project's own cached files.

## Pipeline

All scripts run from the repository root. The numbered pipeline scripts (01 to 08, plus 09, 11, 12, 14, 16, 18, 22
and 23 to 25) share a command line from `src/pns/runner.py`: `--eids` (explicit sessions), `--subset checkpoint|all`, `--force`
(recompute cached per-session outputs), `--n-jobs`, `--config`, and `--residual` (the A11 trial-locked residual
analysis, which must write to a separate results root). Scripts that fit or decode also take `--d` (the subspace
dimension; default 5 from `config.yaml`). Paths come from `config.yaml` and can be overridden with the environment
variables `PNS_DATA`, `PNS_RESULTS`, `PNS_FIGURES` and `PNS_ONE_CACHE`; this is how every derived data copy below is
refit with the unchanged pipeline.

### Main analysis (pre-registered)

| Script | What it does | Writes |
|---|---|---|
| `01_census.py` | Applies the frozen region rule and freezes the session list and 10-session checkpoint subset. Run once only | `data/meta/frozen.json`, `census.csv`, `region_counts.csv` |
| `02_preprocess.py` | Downloads and bins each session (0.5 s bins over the task epoch), computes trial windows, wheel speed and the Bayes-optimal prior | `data/interim/` |
| `03_prior_gate.py` | Go/no-go gate: Findling-style prior decoding (Lasso, nested interleaved CV) from the full population against 200 pseudo-sessions | `results/gate/` |
| `04_fit_subspaces.py` | Lagged RRR subspaces (full session and halves), the estimator check and the geometry tables | `results/{subspaces,estimator,geometry}/` |
| `05_decode.py` | Decodes every variable from every subspace, with the shared pseudo-session null | `results/{decoding,null}/` |
| `06_stats.py` | Primary tests P1 to P3 and the secondary analyses | `results/stats/d{d}/` |
| `07_figures.py` | The proposal's three figures plus the nesting figure | `figures/` |
| `08_robustness.py` | Post hoc (P1h): leave-one-mouse-out and flagged-session checks of the primary tests | `results/robustness/d{d}.csv` |

The pre-registered sensitivity runs are `--d 3` and `--d 10` for scripts 04 to 08, and the trial-locked residual
rerun (A11):

```bash
PNS_RESULTS=results_residual PNS_FIGURES=figures/residual python scripts/04_fit_subspaces.py --residual
PNS_RESULTS=results_residual PNS_FIGURES=figures/residual python scripts/05_decode.py --residual
PNS_RESULTS=results_residual PNS_FIGURES=figures/residual python scripts/06_stats.py
PNS_RESULTS=results_residual PNS_FIGURES=figures/residual python scripts/07_figures.py
PNS_RESULTS=results_residual python scripts/08_robustness.py
```

Pre-fix outputs from before the D10 bug fix are kept in `results/prefix_D10/` and `results_residual/prefix_D10/`.

### What is the slow mode? Exploratory follow-ups (scripts 09 to 18) and post hoc checks (21, 22)

Each follow-up builds a modified copy of the data, refits scripts 04 to 06 on it unchanged, and then runs an analysis
script that applies the reading rule written in `AMENDMENTS.md`.

| Script | Amendment and status | What it does |
|---|---|---|
| `09_fetch_state_signals.py` | A12, pre-registered | Local (needs the IBL login): downloads IBL probe-motion estimates and pupil diameter to `data/interim/state/` |
| `10_stable_units.py` | A12, pre-registered | Builds `data_stable/`: only units at or above 0.1 Hz in every fifth of the session |
| `11_pilot_state.py` | A12, pre-registered | Slow mode against probe motion and pupil (session-permutation null), plus the stable-unit reading. Writes `results/pilot/` |
| `12_fetch_A13.py` | A13, prospectively documented exploratory | Local: extracts all detected spikes in the MOs depth span and per-unit spike amplitudes to `data/interim/a13/`, and downloads the IBL engagement table to `data/external/engage/` |
| `13_build_A13.py` | A13, prospectively documented exploratory | Builds `data_mua/` (sorting-free multi-unit activity in 50 µm depth channels) and `data_ampstable/` (units stable in rate and amplitude); writes per-unit amplitude trends to `results/a13/` |
| `14_pilot_A13.py` | A13, prospectively documented exploratory | Engagement and satiety beyond a quadratic trend, amplitude-loading test, rigid-shift test, multi-unit comparison. Writes `results/a13/` |
| `15_build_A14.py` | A14, prospectively documented exploratory (one copy post hoc) | Per-unit amplitude-rate coupling and three amplitude-corrected copies: `data_ampcorr_low/` (conservative), `data_ampcorr_high/` (maximal), `data_ampcorr_slow/` (post hoc slow-maximal) |
| `16_pilot_A14.py` | A14, prospectively documented exploratory | Coupling tests (including the post hoc isolated-spike check), corrected-refit readings, early-concentration test. Writes `results/a14/` |
| `17_build_region2.py` | A15, prospectively documented exploratory | Builds `data_region2/`: per session, the non-MOs area with the most good units on the same probes, from cached spikes |
| `18_pilot_A15.py` | A15, prospectively documented exploratory | Applies the A15 criteria to the second-area refit; cross-area slow-mode sharing and behaviour tests. Writes `results/a15/` |
| `21_build_detrend.py` | A16, post hoc | Builds `data_detrend_q/` (quadratic detrend) and `data_detrend_c/` (cosine detrend, periods of at least 20 min) |
| `22_pilot_A16.py` | A16, post hoc | Detrend-and-refit reading, same-scale prior reference, split-half reproducibility of the leading 30 s direction, step sessions. Writes `results/a16/` |

### Timescale follow-ups (A17, scripts 23 to 25), the calibrated simulation (A18, scripts 26 and 27), the sensitivity check (A19, script 28) and the long-horizon and open checks (A20, scripts 29 and 30); all post hoc

A17 asks whether any prediction horizon could have favoured the block prior over the slow drift. Everything in it is
post hoc (`AMENDMENTS.md`, A17, including the review note of 24 November). Results are summarised in `RESULTS.md`.

| Script | Amendment and status | What it does |
|---|---|---|
| `23_timescales_A17.py` | A17 part 0, post hoc; task data only | Session and block durations, the prior's autocorrelation and integrated timescale (per 0.5 s bin and per trial), and the prior's variance inside the cosine detrend span. Writes `results/a17/timescales.{csv,json}`, `blocks.csv`, `prior_acf.csv` |
| `24_budget_A17.py` | A17 part 1, post hoc; descriptive | Population-level variance shares (>= 20 min component, trial-locked GLM, pseudo-session-corrected prior), and a descriptive scale comparison of the prior's predictable variance with the RRR eigenvalues (not a bound; see the review note). Reads the raw and cosine-detrended fits. Writes `results/a17/budget_sessions.csv`, `budget.json` |
| `25_longlag_A17.py` | A17 part 2, post hoc | Reproduction check of the long-lag roots against A16, per-lag summary, and the four "band selection" tests (60 s against 0.5 s and against PCA, in each detrended copy). Writes `results/a17/longlag_{c,q}.csv`, `longlag.json` |
| `26_sim_A18.py` | A18 part A, post hoc | Calibrated simulation. Stages: `targets` (real-data calibration statistics), `calibrate`, `calibrate_neg`, `sweep` (11 conditions x 32 paired seeds through the registered pipeline), `summary` (pre-set readings and figure), `audit` and `task_intervals` (post hoc task-level counts and intervals, from committed outputs only). Writes `results/a18/` |
| `27_lds_sim_A18.py` | A18 part B, post hoc | The latent state-space model on simulated sessions only, with a pre-set gate and stopping rule (the gate failed; not run on real data). Writes `results/a18/lds_sim_seeds.csv`, `lds_gate.json` |
| `28_sensitivity_A19.py` | A19, post hoc | Stages: `sensitivity` (registered P2, the A16 reference and the A18 comparisons with and without session `4d8c7767`; reads committed results only), `derived` (A18 profile reading for every simulated condition; committed results only), `sources` (prior against previous stimulus sides; task data only). Writes `results/a19/` |

| `29_A20.py` | A20, post hoc | Stages: `longlag_summary` (raw, cosine and quadratic roots at horizons to 4 min, with reproduction check and geometry), `reanalysis` (P2 power, second interval methods and coverage; committed results only; `--reuse-power-curve` finishes from a saved curve), `sim_longlag` and `sim_longlag_summary` (A18 simulated sessions at long horizons), `infold` (subspaces refitted inside the decoder folds), `memory_calibrate`, `memory_sweep`, `memory_summary` (3- and 6-trial stimulus memory), `lds_refit`, `lds_summary`, `lds_real` (latent model without history inputs; `lds_real` runs only if the gate passes, and it did not). Writes `results/a20/` |
| `30_sources_A20.py` | post hoc, task data only (written after the A20 commit) | Timescales of the prior, the true block probability and the within-block prior; their correlations with recent sides; effective number of independent prior values. Writes `results/a20/task_sources.{csv,json}` |
| `run_A20_overnight.sh` | A20 | Runs every A20 stage in order (raw long-lag refit with scripts 04 and 05 into `results_a20_longlag_raw/`, then script 29), logging to `logs/a20/` |

A17 part 6 (block-switch alignment, planned as `28_switch_A17.py`) was never written and is dropped. Scripts 26 and 27
use no recorded spikes in the simulation itself, but they read each recorded session's task and unit firing rates
from `data/interim/` (and `targets` reads the recordings), so they need the downloaded data; `26_sim_A18.py` also
reads the committed `results/stats/d5/` and `results/a16/`.

Part 2 refits scripts 04 and 05 (not 06 to 08, whose first/last-lag logic would compare 0.5 s with 4 min) on both
detrended copies with the long-lag config, then runs script 25. Script 24 reads `results/a17/timescales.csv`, so run
23 first:

```bash
python scripts/23_timescales_A17.py
python scripts/24_budget_A17.py
for v in c q; do
  export PNS_DATA=data_detrend_$v PNS_RESULTS=results_a17_longlag_$v PNS_FIGURES=figures/a17_longlag_$v
  python scripts/04_fit_subspaces.py --config config_a17_longlag.yaml --d 5
  python scripts/05_decode.py --config config_a17_longlag.yaml --d 5
done
unset PNS_DATA PNS_RESULTS PNS_FIGURES
python scripts/25_longlag_A17.py
for s in targets calibrate calibrate_neg sweep summary audit task_intervals; do
  OMP_NUM_THREADS=1 python scripts/26_sim_A18.py --stage $s --n-jobs 14     # about 50 min in total on 14 cores
done
OMP_NUM_THREADS=1 python scripts/27_lds_sim_A18.py --n-jobs 14              # about 25 min
for s in sensitivity derived sources; do python scripts/28_sensitivity_A19.py --stage $s; done   # seconds
python scripts/30_sources_A20.py                                             # seconds
mkdir -p logs/a20 && nohup bash scripts/run_A20_overnight.sh > logs/a20/driver.log 2>&1 &   # A20; about 5.5 h, 5 h of it the power stage
```

Each long-lag refit takes about 15 to 20 minutes on a laptop. Do not run script 21 in a scratch setting: it writes
`data_detrend_*` relative to the working directory.

### Redesigned horizon test (A21, scripts 31 to 36 and 38) and audit clean-up (script 37); post hoc, prospectively documented

A21 (`AMENDMENTS.md`, pre-registered on 3 December before any A21 outcome) re-asks the horizon question with an
objective that ranks directions by persistence (lagged ridge CCA after nuisance removal), decoders built for slow
targets, a simulation gate and a new sample of 465 (session, region) pairs from 74 mice that excludes the 13
development mice. The method code is `src/pns/a21.py` (tests in `tests/test_a21.py`). The plan the overnight run
followed is `reports/overnight_plan_2026-12-03.md`.

| Script | Status | What it does |
|---|---|---|
| `31_census_pool.py` | A21; offline, no outcome | Builds the frozen confirmatory pool from the cached Brain-Wide Map tables (inclusion rules, development mice excluded, seeded session order, stimulus-sequence ids from the first 400 trials). Writes `data_pool/meta/pool.{json,csv}` (copy in `results_a21_pool/`) |
| `32_fetch_pool.py` | A21; no outcome | Downloads and preprocesses each pool pair exactly as `02_preprocess.py`, applies the inclusion checks, writes `data_pool/interim/{eid}__{region}.npz` and a `.status.json`. Resumable; `--reverse` walks the order from the end for a second downloader |
| `33_sim_gate_A21.py` | A21 gate | Stages `perunit_cal`, `sweep` (384 simulated sessions: 6 conditions x 16 recorded tasks x 4 seeds) and `gate` (rejection rates from 1,000 resampled sets of 74 simulated mice; the G0/G1 rules and metric selection). Writes `results_a21_sim/` |
| `34_run_A21.py` | A21 | The session analysis (`pns.a21.analyse_session`) on the development set (`--set dev`) or the pool (`--set pool`). Writes `results_a21_{set}/sessions/` |
| `35_confirm_A21.py` | A21 | H1 to H3 with Holm, sequence-level and mixed-model robustness, the readings, and secondaries S1 to S4. Refuses to run on the pool until every pair has a status and every included pair is analysed. Writes `results_a21_{set}/confirm.json` |
| `36_dev_posthoc_A21.py` | A21 Stage 4, post hoc | Registered P2 recomputed with the gate-selected decoder (with a reproduction check of the registered decoder) and at the level of the 5 stimulus sequences. Writes `results_a21_dev/posthoc.json` |
| `38_figures_A21.py` | A21 figure; reads committed results only | `report/figures/rfig_a21_profiles.pdf` (pool horizon profiles per target and objective) |
| `39_fix_check_A21.py` | post hoc (note 13) | Size of the D1 in-fold detrend bug: `screen` (task timing only), `rerun` (affected pairs with the fix, into `results_a21_fix/`), `summary` (tests with fixed pairs swapped in or susceptible pairs dropped; S1 with the mean). Writes `results_a21_fix/` |
| `run_A21_fixed_overnight.sh` | post hoc (notes 13 and 14) | Full rerun of the gate, development set and pool with both decoder fixes (detrend ridge, fold scaling) into `results_a21_*_fixed/` (`PNS_A21_SUFFIX=_fixed`; job count `NJ`, default 14); about 1.5 to 2 h on 14 cores |

| `37_isolated_per_unit_A14.py` | post hoc (audit of 3 December) | Per-unit isolated-spike fraction for A14 (the stored column is per session). Writes `results/a14/isolated_per_unit.csv` |

```bash
python scripts/31_census_pool.py                                             # minutes, offline
python scripts/32_fetch_pool.py --n-jobs 10                                  # hours; network-bound (about 3 MB/s here)
for s in perunit_cal sweep gate; do OMP_NUM_THREADS=1 python scripts/33_sim_gate_A21.py --stage $s --n-jobs 12; done  # about 1 h
OMP_NUM_THREADS=1 python scripts/34_run_A21.py --set dev --n-jobs 12 && python scripts/35_confirm_A21.py --set dev
python scripts/36_dev_posthoc_A21.py
OMP_NUM_THREADS=1 python scripts/34_run_A21.py --set pool --n-jobs 14 && python scripts/35_confirm_A21.py --set pool
```

`data_pool/` (raw pool sessions, preprocessed) is gitignored. `results_a21_sim/`, `results_a21_dev/` and
`results_a21_pool/` (the committed first run) and `results_a21_{sim,dev,pool}_fixed/` (the rerun with both decoder
fixes, which the report uses; `python scripts/38_figures_A21.py --suffix _fixed` draws its figure) are committed.

### History kernel of pre-stimulus activity (A22, scripts 40 to 43, and note 15, scripts 44 and 45); post hoc, prospectively documented

A22 (`AMENDMENTS.md`, written 4 December before any A22 pool outcome) asks which function of the trial history the
full pre-stimulus population follows: the ideal prior, the mouse's behaviour-fitted prior, or exponential memories of
past stimuli or past choices, with residual targets that separate them (`pns.a22`).

| Script | Role | What it does |
|---|---|---|
| `40_run_A22.py` | A22 | Session analysis (`pns.a22.analyse_session`): behaviour model, targets on the real sequence and 100 pseudo-sessions, cross-validated ridge decoder with inner-CV penalty. `--set dev` or `--set pool`; writes `results_a22_{set}/sessions/` |
| `41_gate_A22.py` | A22 gate | `library`: per pool pair, real activity rotated in trial order plus planted signals (6 conditions, 2 amplitudes; resumable, `--reverse` for a second process). `gate`: rejection rates from 1,000 resampled sets of 74 mice, eligibility and power per test. Writes `results_a22_gate/` |
| `42_confirm_A22.py` | A22 | K1 to K5 with Holm, readings capped by the gate, sequence-level and mixed-model robustness, secondaries S1 to S5. Refuses to run on the pool without the gate or with pairs missing. Writes `results_a22_{set}/confirm.json` and tables |
| `43_figures_A22.py` | A22 figure; reads results only | `report/figures/rfig_a22_kernel.pdf` (timescale profiles, residual targets, block-switch trajectories) |
| `44_task_identifiability.py` | post hoc (note 15, part 1); task only, no neural data | How far the ideal prior is from a linear mix of exponential memories in 15 block tasks (favoured-side probability 0.55 to 0.9, three block-length laws). Writes `results_task_kernel/` and `report/figures/rfig_task_kernel.pdf`; about 30 s |
| `45_gate_A22_matched.py` | post hoc (note 15, part 2) | K5's power when the planted signals match the pool's decoded size (amplitudes 0.025 to 0.035). `--stage library` then `--stage power`; writes `results_a22_gate/library_matched/` and `power_matched.json`; about 15 min on 12 cores |

Run: `python scripts/41_gate_A22.py --stage library --n-jobs 14 && python scripts/41_gate_A22.py --stage gate && python scripts/40_run_A22.py --set pool --n-jobs 14 && python scripts/42_confirm_A22.py --set pool && python scripts/43_figures_A22.py` (about 30 min for the gate library and 10 min for the pool on 14 cores).

### Joint latent model of choices and activity (A23, scripts 46 to 48); post hoc, prospectively documented

A23 (`AMENDMENTS.md`, written 5 December before any A23 outcome on unrotated activity) fits one latent history
variable that drives both the mouse's choices and every unit's pre-stimulus activity, and compares 352 candidate
update rules (stimulus and choice memories, their mixes, two-state Bayesian block filters, the ideal prior) by
held-out likelihood (`pns.a23`, tests in `tests/test_a23.py`).

| Script | Role | What it does |
|---|---|---|
| `46_gate_A23.py` | A23 gate | `library`: per pool pair, activity rotated in trial order plus 7 planted conditions at 5 amplitudes (0.035 to 0.1), 100 pseudo-sessions each. `gate`: rejection rates of J0 to J2 from 1,000 resampled sets of 74 mice, eligibility and power. Writes `results_a23_gate/` (the per-candidate `profiles/` folder is not committed) |
| `47_run_A23.py` | A23 | Session analysis (`pns.a23.analyse_session`) on every pool pair; refuses to run without the gate. Writes `results_a23_pool/sessions/` |
| `48_confirm_A23.py` | A23 | J0 to J2 with Holm, readings capped by the gate, power at the pool's own signal size, descriptive D1 to D5. Writes `results_a23_pool/confirm.json`, `profiles.csv`, `pairs.csv` and `report/figures/rfig_a23.pdf` |

Run: `python scripts/46_gate_A23.py --stage library --n-jobs 8 && python scripts/46_gate_A23.py --stage gate && python scripts/47_run_A23.py --set pool --n-jobs 8 && python scripts/48_confirm_A23.py` (about 4.7 h for the gate library and about 1.4 h for the pool on 8 workers).


### Robustness of A23, stable units, slow state, drift, movement, budget (A24 to A29, scripts 49 to 55); exploratory

Each analysis is specified in `AMENDMENTS.md` before its outcome. `pns.j0fast` computes A23's J0 only for the
candidates the choices select (identical to A23, much faster); `pns.a24`, `pns.a25`, `pns.slowstate` and
`pns.movement` hold the rest (tests in `tests/test_a24.py` and `tests/test_j0fast.py`).

| Script | Role | What it does |
|---|---|---|
| `49_robust_A23.py` | A24 | Session-swap null (other mice's real choices on the same stimulus sequence) and wheel/reaction-time control for J0; writes `results_a24/` |
| `50_stability_A25.py` | A25 | Elapsed-time decoding in the strict stable-unit subset against matched random subsets (all, rate-stable, unstable units); `--stage extra` adds the amplitude-stable-only and rate-stable-only subsets; writes `results/a25/` |
| `51_fetch_movement.py` | A26 data | Downloads left-camera motion energy, pupil, licks and wheel for the 161 pool sessions (public IBL data, about 1.7 GB) and inventories coverage and video QC |
| `52_movement_A26.py` | A26 | Builds per-trial movement and arousal covariates, then compares adjusted and unadjusted J0 on identical trials (nuisance fitted inside training folds); writes `results_a26/` |
| `53_gate_A27.py` | A27 | Simulation gate: rotated activity, simulated choices with a shared slow AR(1) state and/or planted history latents, at 5 drift-removal settings; writes `results_a27_gate/` |
| `54_drift_A28.py` | A28 | J0 on the real pool at 5 drift-removal settings, with the A27 controls alongside; writes `results_a28/` |
| `55_budget_A29.py` | A29 stage 1 | Variance-budget margin against the decoded prior score across sessions, lags and ranks (existing results only); writes `results/a29/` |

Run (16 cores): `python scripts/49_robust_A23.py --stage run --n-jobs 14`, `python scripts/50_stability_A25.py --stage run`, `--stage extra`, `python scripts/53_gate_A27.py --stage library --n-jobs 14 && python scripts/53_gate_A27.py --stage gate`, `python scripts/54_drift_A28.py --stage run --n-jobs 14`, `python scripts/51_fetch_movement.py && python scripts/52_movement_A26.py --stage build && python scripts/52_movement_A26.py --stage run --n-jobs 14`, then each script's `--stage analyse` (about 4 hours in all).

### Figures (scripts 19 and 20)

| Script | What it does |
|---|---|
| `19_talk_figures.py` | `figures/fig4_slowmode_controls` (elapsed-time decoding under each recording control) and `figures/fig5_slowmode_examples` (slow-mode time courses in six sessions chosen by a fixed rule). Reads results only |
| `20_slide_figures.py` | Slide-sized `figures/slide_fig5.pdf` (all 16 sessions) and `figures/slide_figS1.pdf` (nesting and complements). With the argument `timescales`, only `figures/slide_timescales.pdf` (A17 part 0). Reads results only |
| `make_synthetic_dataset.py` | Writes a synthetic frozen dataset so scripts 03 to 07 can be smoke-tested without IBL data |

## Derived data and results folders

The `data_*` folders are gitignored and are regenerated by the scripts shown. The `results*` folders are committed (all files are small) and can also be regenerated. Each `data_*` folder has the same layout as
`data/` (`interim/` and `meta/frozen.json`), so scripts 04 to 06 run on it unchanged with `PNS_DATA=data_X
PNS_RESULTS=results_X`. Region 2 also runs script 03.

| Data folder | Built by | Results folder | Read by |
|---|---|---|---|
| `data/interim/`, `data/meta/` | 01, 02 | `results/` | all |
| (same data, `--residual`) | 04 and 05 with `--residual` | `results_residual/` | report, RESULTS |
| `data_stable/` | 10 (A12) | `results_stable/` | 11 |
| `data_mua/` | 13 (A13) | `results_mua/` | 14 |
| `data_ampstable/` | 13 (A13) | `results_ampstable/` | 14 |
| `data_ampcorr_low/`, `data_ampcorr_high/`, `data_ampcorr_slow/` | 15 (A14) | `results_ampcorr_low/`, `results_ampcorr_high/`, `results_ampcorr_slow/` | 16 |
| `data_region2/` | 17 (A15) | `results_region2/` | 18 |
| `data_detrend_q/`, `data_detrend_c/` | 21 (A16) | `results_detrend_q/`, `results_detrend_c/` | 22 |
| `data_detrend_q/`, `data_detrend_c/`, refit with `config_a17_longlag.yaml` | 21 (A16) | `results_a17_longlag_q/`, `results_a17_longlag_c/` | 25 (A17) |

Pilot summaries are written into the main results root: `results/pilot/` (A12), `results/a13/`, `results/a14/`,
`results/a15/`, `results/a16/`, `results/a17/`, `results/a18/` and `results/a19/`. Runs on a copied data folder log into `results_X/ANALYSIS_LOG.md` (marked
`[results: results_X]`), and those rows were merged into the root log afterwards.

## Running on PACE ICE

`slurm/` holds the Slurm batch files used on the Georgia Tech PACE ICE cluster (partition `coc-cpu`). The pilot jobs
build a pinned Python virtual environment in `~/scratch/venvs/pns` on first use, run the tests, then run the whole
pilot. Downloads that need the IBL login (scripts 09 and 12) run locally first, and only derived arrays are synced.

| File | What it runs |
|---|---|
| `slurm/run_array.sbatch` | Any per-session step as a job array, one session per task: `sbatch --array=0-15 slurm/run_array.sbatch scripts/05_decode.py` with `eids.txt` holding one session id per line |
| `slurm/pilot_A12.sbatch` | Script 10, then 04 to 06 on `data_stable/`, then 11 |
| `slurm/pilot_A13.sbatch` | Script 13, then 04 to 06 on `data_mua/` and `data_ampstable/`, then 14 |
| `slurm/pilot_A14.sbatch` | Script 15, then 04 to 06 on the three `data_ampcorr_*` copies, then 16 |

A15 and A16 ran locally. For example, A16 is:

```bash
python scripts/21_build_detrend.py
for v in detrend_q detrend_c; do
  PNS_DATA=data_$v PNS_RESULTS=results_$v python scripts/04_fit_subspaces.py --d 5
  PNS_DATA=data_$v PNS_RESULTS=results_$v python scripts/05_decode.py --d 5
  PNS_DATA=data_$v PNS_RESULTS=results_$v python scripts/06_stats.py --d 5
done
python scripts/22_pilot_A16.py --d 5
```

## Rebuilding the report and slides

The report (`report/main.tex`) uses print-sized figures built from the result files, plus the slow-mode example
figure from script 19:

```bash
python scripts/19_talk_figures.py            # figures/fig5_slowmode_examples.pdf (and fig4)
(cd report && make figs)                      # copies figures/*.pdf used by the report into report/figures/
python report/scripts/make_figures.py         # report/figures/rfig_{geometry,content,controls,estimator,nesting}.pdf
python report/scripts/make_figures.py timescales   # report/figures/rfig_timescales.pdf (A17 part 0)
(cd report && make)                           # latexmk -> report/main.pdf
```

The slides read their two image figures from `figures/` (gitignored), so build those first:

```bash
python scripts/20_slide_figures.py           # figures/slide_fig5.pdf, figures/slide_figS1.pdf
python scripts/20_slide_figures.py timescales   # figures/slide_timescales.pdf (A17 part 0)
(cd slides && make)                           # slides.pdf, slides_notes.pdf, speaker_script.pdf
```

The report's A21 to A23 appendices and the slides' post-talk section use `report/figures/rfig_a21_profiles.pdf`,
`rfig_a22_kernel.pdf`, `rfig_task_kernel.pdf` and `rfig_a23.pdf`, from scripts 38 (`--suffix _fixed`), 43, 44 and 48.
`slides/presentation_andra-thomas.pdf` is the frozen submission copy of the talk as presented (23 November) and is no
longer rebuilt; `slides.tex` has since gained a post-talk section on A21 to A23.

## Smoke test without IBL data

```bash
export PNS_DATA=/tmp/pns_syn/data PNS_RESULTS=/tmp/pns_syn/results PNS_FIGURES=/tmp/pns_syn/fig
python scripts/make_synthetic_dataset.py --n-sessions 8
python scripts/03_prior_gate.py --n-pseudo 20 && python scripts/04_fit_subspaces.py
python scripts/05_decode.py --n-pseudo 50 && python scripts/06_stats.py && python scripts/07_figures.py
```

On a laptop this takes about 3 minutes.

## Layout

| Path | Contents |
|---|---|
| `src/pns/` | Library modules: `prior`, `binning`, `transform`, `lagged`, `rrr`, `geometry`, `decode`, `stats`, `pipeline`, `analysis`, `slowmode` (slow-mode definition used by A12 to A16), `ampcorr` (A14 amplitude helpers), `timescales` (A17: task timescales, prior per bin, in-memory detrend, variance-share helpers), `sim_a18` (A18 part A: calibration statistics and the simulated-session analysis), `lds` (A18: linear-Gaussian state-space model with explicit drift inputs, EM and Kalman smoothing; tested on synthetic data only), `synth` (with the A18 drift modes; default output unchanged), `plotting`, `io_ibl` (the only IBL-importing module), `runner`, `config` |
| `scripts/` | Numbered pipeline, pilot and figure scripts (above) |
| `config.yaml` | Frozen constants. Change them only through a logged amendment |
| `config_a17_longlag.yaml` | A17 part 2: `config.yaml` with lags extended to 0.5 s to 4 min and `model.alpha_lags` fixed to the registered four lags. Pass it with `--config`; never export `PNS_CONFIG` |
| `tests/` | Unit tests and synthetic positive and negative controls. `tests/reference/` holds the original `optimal_Bayesian` (MIT licence, IBL) for comparison |
| `slurm/` | PACE ICE batch files |
| `course_report/` | Submitted course report |
| `report/`, `slides/` | Earlier report (superseded) and presentation |
