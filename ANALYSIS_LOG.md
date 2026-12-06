# Analysis log (append-only)

Scripts append a row automatically. Add manual notes for any config change, with the amendment number.

| date | git | config | step | note |
|---|---|---|---|---|
| 2026-11-16 | - | - | setup | Repo created; AMENDMENTS.md pre-registered before any real-data fit. Synthetic smoke test of scripts 03-07 passed (8 synthetic sessions). |
| 2026-11-16 08:16 | 1c3b991-dirty | fac6882b34 | 01_census | region=MOs; 16 sessions / 13 subjects; checkpoint 10 sessions / 10 subjects |
| 2026-11-16 08:55 | c1193f8-dirty | fa1a9a7190 | 02_preprocess | 10 sessions requested; 10 included |
| 2026-11-16 08:59 | c1193f8-dirty | fa1a9a7190 | 03_prior_gate | GO: {'n_sessions': 10, 'median_corrected_r2': 0.07666797688600324, 'frac_sessions_p05': 0.4, 'fisher_p': 7.384381253053937e-05, 'n_pseudo': 200, 'decision': 'GO'} |
| 2026-11-16 09:00 | c1193f8-dirty | fa1a9a7190 | 04_fit_subspaces | d=5; 10/10 ok |
| 2026-11-16 | - | - | config | Renamed config section `null:` -> `pseudo_null:` (YAML parsed the key as None, crashing 05_decode). No values changed; config hash changes for this reason only. |
| 2026-11-16 09:02 | c1193f8-dirty | fa1a9a7190 | 02_preprocess | 16 sessions requested; 16 included |
| 2026-11-16 09:04 | c1193f8-dirty | 3d83323a46 | 05_decode | d=5; n_pseudo=200; 10/10 ok |
| 2026-11-16 09:04 | c1193f8-dirty | 3d83323a46 | 06_stats | d=5; 10 sessions/10 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00293; P2 prior p_holm=0.884; P3 cur_side p_holm=0.0488 |
| 2026-11-16 09:09 | 3d808e1 | 3d83323a46 | 03_prior_gate | GO: {'n_sessions': 16, 'median_corrected_r2': 0.06424744950058905, 'frac_sessions_p05': 0.3125, 'fisher_p': 1.2266414803038271e-05, 'n_pseudo': 200, 'decision': 'GO'} |
| 2026-11-16 09:10 | 3d808e1-dirty | 3d83323a46 | 04_fit_subspaces | d=5; 16/16 ok |
| 2026-11-16 09:12 | 3d808e1-dirty | 3d83323a46 | 05_decode | d=5; n_pseudo=200; 16/16 ok |
| 2026-11-16 09:12 | 3d808e1-dirty | 3d83323a46 | 06_stats | d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00256; P2 prior p_holm=0.892; P3 cur_side p_holm=0.0061 |
| 2026-11-16 09:15 | e8a277f | 3d83323a46 | 02_preprocess | 16 sessions requested; 16 included |
| 2026-11-16 09:17 | e8a277f-dirty | 3d83323a46 | 04_fit_subspaces | d=5; 16/16 ok |
| 2026-11-16 09:25 | e8a277f-dirty | 3d83323a46 | 05_decode | d=5; n_pseudo=200; 16/16 ok |
| 2026-11-16 09:25 | e8a277f-dirty | 3d83323a46 | 06_stats | d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.0479; P2 prior p_holm=0.999; P3 cur_side p_holm=0.0121 |
| 2026-11-16 09:27 | e8a277f-dirty | 3d83323a46 | 04_fit_subspaces | d=3; 16/16 ok |
| 2026-11-16 09:31 | e8a277f-dirty | 3d83323a46 | 05_decode | d=3; n_pseudo=200; 16/16 ok |
| 2026-11-16 09:31 | e8a277f-dirty | 3d83323a46 | 06_stats | d=3; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.0491; P2 prior p_holm=0.227; P3 cur_side p_holm=0.11 |
| 2026-11-16 09:33 | e8a277f-dirty | 3d83323a46 | 04_fit_subspaces | d=10; 16/16 ok |
| 2026-11-16 09:36 | e8a277f-dirty | 3d83323a46 | 05_decode | d=10; n_pseudo=200; 16/16 ok |
| 2026-11-16 09:36 | e8a277f-dirty | 3d83323a46 | 06_stats | d=10; 12 sessions/10 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00293; P2 prior p_holm=0.812; P3 cur_side p_holm=0.00586 |
| 2026-11-16 | - | - | note | The 09:15 02_preprocess row regenerated interim files (adds movement/feedback times; counts unchanged). The 09:17 04_fit_subspaces and 09:25 05_decode/06_stats rows are the trial-locked residual add-on (A11), written to results_residual/. |
| 2026-11-16 10:44 | 7820535 | 3d83323a46 | 08_robustness | POST HOC d=5; LOAO max p_holm P1=0.00513, P2=0.954, P3=0.0122 |
| 2026-11-16 10:44 | 7820535-dirty | 3d83323a46 | 08_robustness | [results: results_residual] POST HOC d=5; LOAO max p_holm P1=0.0923, P2=1, P3=0.0242 |
| 2026-11-16 10:47 | c6893b1-dirty | 3d83323a46 | 04_fit_subspaces | d=5; 16/16 ok |
| 2026-11-16 10:51 | c6893b1-dirty | 3d83323a46 | 05_decode | d=5; n_pseudo=200; 16/16 ok |
| 2026-11-16 10:51 | c6893b1-dirty | 3d83323a46 | 06_stats | d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00256; P2 prior p_holm=0.892; P3 cur_side p_holm=0.0061 |
| 2026-11-16 10:52 | c6893b1-dirty | 3d83323a46 | 04_fit_subspaces | d=3; 16/16 ok |
| 2026-11-16 10:56 | c6893b1-dirty | 3d83323a46 | 05_decode | d=3; n_pseudo=200; 16/16 ok |
| 2026-11-16 10:56 | c6893b1-dirty | 3d83323a46 | 06_stats | d=3; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.0322; P2 prior p_holm=0.207; P3 cur_side p_holm=0.11 |
| 2026-11-16 10:58 | c6893b1-dirty | 3d83323a46 | 04_fit_subspaces | d=10; 16/16 ok |
| 2026-11-16 11:01 | c6893b1-dirty | 3d83323a46 | 05_decode | d=10; n_pseudo=200; 16/16 ok |
| 2026-11-16 11:02 | c6893b1-dirty | 3d83323a46 | 06_stats | d=10; 12 sessions/10 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00293; P2 prior p_holm=0.884; P3 cur_side p_holm=0.00586 |
| 2026-11-16 11:02 | c6893b1-dirty | 3d83323a46 | 08_robustness | POST HOC d=5; LOAO max p_holm P1=0.00513, P2=0.954, P3=0.0122 |
| 2026-11-16 11:03 | c6893b1-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_residual] d=5; 16/16 ok |
| 2026-11-16 11:07 | c6893b1-dirty | 3d83323a46 | 05_decode | [results: results_residual] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-16 11:07 | c6893b1-dirty | 3d83323a46 | 06_stats | [results: results_residual] d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.0134; P2 prior p_holm=0.996; P3 cur_side p_holm=0.00513 |
| 2026-11-16 11:08 | c6893b1-dirty | 3d83323a46 | 08_robustness | [results: results_residual] POST HOC d=5; LOAO max p_holm P1=0.0269, P2=0.998, P3=0.0103 |
| 2026-11-16 | - | - | note | Rows from 10:47 to 11:08 are the full rerun after amendment D10 (z-score SD floor; commit c6893b1). The "-dirty" flag on those rows is only the in-progress Fig 1b label fix in scripts/07_figures.py; no analysis code was uncommitted. Raw d=5 primary p-values are unchanged. Residual P1 Holm p went from 0.048 to 0.013. d=3 P1 went from 0.049 to 0.032. Earlier 08_robustness rows (before 10:47) are pre-fix. Pre-fix outputs are in results*/prefix_D10/. |
| 2026-11-17 03:03 | e965b42-dirty | 3d83323a46 | 09_fetch_state_signals | A12 pilot inputs; 1/1 ok |
| 2026-11-17 03:06 | e965b42-dirty | 3d83323a46 | 09_fetch_state_signals | A12 pilot inputs; 16/16 ok |
| 2026-11-17 03:32 | 540be37 | 3d83323a46 | 04_fit_subspaces | [results: results_stable] d=5; 13/13 ok |
| 2026-11-17 03:33 | 540be37 | 3d83323a46 | 05_decode | [results: results_stable] d=5; n_pseudo=200; 13/13 ok |
| 2026-11-17 03:33 | 540be37 | 3d83323a46 | 06_stats | [results: results_stable] d=5; 13 sessions/12 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.0022; P2 prior p_holm=0.974; P3 cur_side p_holm=0.0269 |
| 2026-11-17 03:33 | 540be37 | 3d83323a46 | 11_pilot_state | A12 pilot d=5: motion p=0.3934326171875, pupil p=0.419677734375, test1=survives, overall=mixed or undetermined |
| 2026-11-17 | - | - | note | Rows above marked [results: results_stable] and the 11_pilot_state row ran on PACE ICE (Slurm job 7133088, coc-cpu, 3 min; 45 tests passed there first). Stable-units copy: 13/16 sessions, 12 animals (KS023 22-unit session, SWC_038 46-unit session, SWC_043 excluded with < 20 stable units). |
| 2026-11-21 17:07 | fd5f3d4 | 3d83323a46 | 12_fetch_A13 | A13 inputs; 1/1 ok |
| 2026-11-22 06:21 | 3bc25d1 | 3d83323a46 | 12_fetch_A13 | A13 inputs; 16/16 ok |
| 2026-11-22 07:27 | 3bc25d1-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_mua] d=5; 15/15 ok |
| 2026-11-22 07:28 | 3bc25d1-dirty | 3d83323a46 | 05_decode | [results: results_mua] d=5; n_pseudo=200; 15/15 ok |
| 2026-11-22 07:28 | 3bc25d1-dirty | 3d83323a46 | 06_stats | [results: results_mua] d=5; 15 sessions/12 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.0103; P2 prior p_holm=1; P3 cur_side p_holm=1 |
| 2026-11-22 07:28 | 3bc25d1-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_ampstable] d=5; 5/5 ok |
| 2026-11-22 07:29 | 3bc25d1-dirty | 3d83323a46 | 05_decode | [results: results_ampstable] d=5; n_pseudo=200; 5/5 ok |
| 2026-11-22 07:29 | 3bc25d1-dirty | 3d83323a46 | 06_stats | [results: results_ampstable] d=5; 5 sessions/5 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.188; P2 prior p_holm=1; P3 cur_side p_holm=1 |
| 2026-11-22 07:29 | 3bc25d1-dirty | 3d83323a46 | 14_pilot_A13 | A13 pilot d=5: overall=sorting artifact |
| 2026-11-22 | - | - | note | Rows above marked [results: results_mua] / [results: results_ampstable] and the 14_pilot_A13 row ran on PACE ICE (Slurm job 7240337, coc-cpu, 5.5 min; 45 tests passed first). Multi-unit copy: 15/16 sessions, 12 animals (DY_014 had 8 channels < 10). Amplitude-stable copy: 5/16 sessions, 5 animals (most units have |amplitude trend| >= 0.5). |
| 2026-11-22 | - | - | note | The "-dirty" flag on the ICE rows reflects only files not synced to ICE (literature-review notes) and the log itself; the ICE code tree matched commit 3bc25d1. |
| 2026-11-22 10:28 | 7d0172d-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_ampcorr_low] d=5; 16/16 ok |
| 2026-11-22 10:29 | 7d0172d-dirty | 3d83323a46 | 05_decode | [results: results_ampcorr_low] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-22 10:29 | 7d0172d-dirty | 3d83323a46 | 06_stats | [results: results_ampcorr_low] d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.000366; P2 prior p_holm=0.729; P3 cur_side p_holm=0.0061 |
| 2026-11-22 10:30 | 7d0172d-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_ampcorr_high] d=5; 16/16 ok |
| 2026-11-22 10:31 | 7d0172d-dirty | 3d83323a46 | 05_decode | [results: results_ampcorr_high] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-22 10:31 | 7d0172d-dirty | 3d83323a46 | 06_stats | [results: results_ampcorr_high] d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00183; P2 prior p_holm=0.706; P3 cur_side p_holm=0.0134 |
| 2026-11-22 10:31 | 7d0172d-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_ampcorr_slow] d=5; 16/16 ok |
| 2026-11-22 10:32 | 7d0172d-dirty | 3d83323a46 | 05_decode | [results: results_ampcorr_slow] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-22 10:32 | 7d0172d-dirty | 3d83323a46 | 06_stats | [results: results_ampcorr_slow] d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00366; P2 prior p_holm=0.632; P3 cur_side p_holm=0.0105 |
| 2026-11-22 10:32 | 7d0172d-dirty | 3d83323a46 | 16_pilot_A14 | A14 pilot d=5: overall=amplitude cannot account for the mode |
| 2026-11-22 | - | - | note | Rows above marked [results: results_ampcorr_*] and the 16_pilot_A14 row ran on PACE ICE (Slurm job 7241313, coc-cpu, 6 min; 50 tests passed first; code tree matched commit 7d0172d, "-dirty" reflects unsynced documents only). All 16 sessions / 13 animals in every corrected copy. A local smoke run of 15_build_A14 (all sessions, results in the scratchpad) preceded the ICE run and motivated the two post hoc checks recorded in AMENDMENTS (A14 post hoc additions). |
| 2026-11-22 11:25 | 0d4b1a0 | 3d83323a46 | 18_pilot_A15 | A15 d=5: replication=replicates; shared p=0.485; RT p=0.122; acc p=0.342 |
| 2026-11-22 10:57 | 30d2c3f-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_region2] d=5; 15/15 ok |
| 2026-11-22 11:02 | 9385d5a | 3d83323a46 | 05_decode | [results: results_region2] d=5; n_pseudo=200; 15/15 ok |
| 2026-11-22 11:02 | 9385d5a | 3d83323a46 | 06_stats | [results: results_region2] d=5; 15 sessions/12 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00366; P2 prior p_holm=0.515; P3 cur_side p_holm=0.0122 |
| 2026-11-22 11:25 | 0d4b1a0 | 3d83323a46 | 03_prior_gate | [results: results_region2] GO: {'n_sessions': 15, 'median_corrected_r2': 0.0010954173393297184, 'frac_sessions_p05': 0.4, 'fisher_p': 0.0019458608951450434, 'n_pseudo': 200, 'decision': 'GO'} |
| 2026-11-22 | - | - | note | Rows above marked [results: results_region2] and the 18_pilot_A15 row ran locally on cached data (A15). 17_build_region2 ran locally before them (15/16 sessions, 12 animals; ZM_2245 has no non-MOs region with >= 20 good units). The first 03_prior_gate call failed on an unsupported --d flag and was rerun without it. |
| 2026-11-22 18:03 | a1b2efc | 3d83323a46 | 22_pilot_A16 | A16 d=5: detrend q=not masked by a smooth trend, c=not masked by a smooth trend; step sessions=1 |
| 2026-11-22 17:30 | 2cc9386-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_detrend_q] d=5; 16/16 ok |
| 2026-11-22 17:33 | 73ffa82-dirty | 3d83323a46 | 05_decode | [results: results_detrend_q] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-22 17:33 | 73ffa82-dirty | 3d83323a46 | 06_stats | [results: results_detrend_q] d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.00256; P2 prior p_holm=0.58; P3 cur_side p_holm=0.216 |
| 2026-11-22 17:34 | 73ffa82-dirty | 3d83323a46 | 04_fit_subspaces | [results: results_detrend_c] d=5; 16/16 ok |
| 2026-11-22 17:43 | 73ffa82-dirty | 3d83323a46 | 05_decode | [results: results_detrend_c] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-22 17:43 | 73ffa82-dirty | 3d83323a46 | 06_stats | [results: results_detrend_c] d=5; 16 sessions/13 animals; P1 geometry IUT (cross > same at both lags) p_holm=0.000732; P2 prior p_holm=0.294; P3 cur_side p_holm=0.0061 |
| 2026-11-22 | - | - | note | A16 (post hoc) ran locally: 21_build_detrend then 04-06 on data_detrend_q / data_detrend_c (rows marked [results: results_detrend_*]); 22_pilot_A16 above. A --skip-lasso smoke run preceded the full run (its log row was discarded). |
| 2026-11-22 | - | - | note | Row order: some rows above are out of time order because runs on copied data folders log into their own results_*/ANALYSIS_LOG.md (log_run rule), and those rows were merged into this file afterwards. The A15 rows (10:57–11:25) and the A16 rows (17:30–18:03) are examples. Timestamps and commit hashes in each row are as written at run time; no row was edited. |
| 2026-11-22 | - | - | note | Documentation pass, no analysis rerun. README.md rewritten for scripts 01-22, derived data/results folders, slurm/ files, and report/slide rebuilds. RESULTS.md made consistent with the final report (4928ad2) and slides (b3b60d2): averaging labelled (mouse vs session means), terminology (pre-registered / prospectively documented exploratory / post hoc), stale slide outline removed; every number re-checked against the result files. Corrected: session-mean cross-lag angle 71.9 -> 72.1 deg and first angle 52.6 -> 53.3 (both pairings averaged, as geometry_sessions.csv); A16 cosine-detrend P2 change +0.021 -> +0.020; A14 isolated-spike share 47% -> 46.5%; A13 multi-unit comparison now against the same-session original 0.88 (was the all-session 0.84); DY_014 rate loss restated (57% in spikes/s, 40% on the sqrt scale); 30 s windows per session about 120 -> about 130 (median 133). AMENDMENTS.md: index added at the top, no entry changed. Docstring-only fixes in scripts 11, 14, 16, 19, 22 and src/pns/slowmode.py. pytest: 50 passed, 1 skipped. |
| 2026-11-22 | - | - | note | Deviation found in the documentation audit: A15's pre-registration excludes 'root, void and fiber tracts', but scripts/17_build_region2.py excludes only MOs, root and void. None of the 15 chosen second-region areas is a fiber tract, so no result is affected. Also corrected: the report's unverifiable 'mean 5.1 s' stimulus interval was removed (median 3.9 s kept), and the slides' DY_014 rate loss now reads 164 to 71 Hz (57%; the earlier '40%' was on the sqrt scale). |
| 2026-11-23 18:34 | 4dee202 | 3d83323a46 | 23_timescales_A17 | A17 part 0: 16 sessions, 215 blocks; tau_pi median 67 s (16.9 trials); rho_pi 30 s 0.77, 120 s 0.10 |
| 2026-11-23 18:44 | 0dbca28-dirty | 3d83323a46 | 24_budget_A17 | A17 part 1: 16 sessions; median lowfreq_cos 0.226, prior_trial_corr 0.0020, prior_bin_corr 0.0009 |
| 2026-11-23 18:48 | 0dbca28-dirty | 3d83323a46 | 25_longlag_A17 | A17 part 2: reading=no band selection; reproduction c=True, q=True; 60 s vs 0.5 s p: c=0.294, q=0.554 |
| 2026-11-23 18:41 | 0dbca28-dirty | 249a048f17 | 04_fit_subspaces | [results: results_a17_longlag_c] d=5; 16/16 ok |
| 2026-11-23 18:44 | 0dbca28-dirty | 249a048f17 | 05_decode | [results: results_a17_longlag_c] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-23 18:46 | 0dbca28-dirty | 249a048f17 | 04_fit_subspaces | [results: results_a17_longlag_q] d=5; 16/16 ok |
| 2026-11-23 18:48 | 0dbca28-dirty | 249a048f17 | 05_decode | [results: results_a17_longlag_q] d=5; n_pseudo=200; 16/16 ok |
| 2026-11-23 | - | - | note | Rows above marked [results: results_a17_longlag_c/q] ran locally (A17 part 2: scripts 04 and 05 with config_a17_longlag.yaml on data_detrend_c/q) and were merged here from those roots' own logs. Reproduction check in 25_longlag_A17 passed: alpha and rrr_1/4/16/60, pca, random scores equal results_detrend_c/q (max abs diff < 2e-14). |
| 2026-11-23 | - | - | note | The 24_budget_A17, 25_longlag_A17 and A17 part 2 04/05 rows above ran at 0dbca28-dirty; the code they used (pipeline alpha_lags/check_lags, scripts 24 and 25, config_a17_longlag.yaml) is committed unchanged in 8486770. A18 code in 8486770 has run on synthetic data only; no real-data A18 analysis has run. |
| 2026-11-24 05:00 | 1a32b05-dirty | 3d83323a46 | 23_timescales_A17 | A17 part 0: 16 sessions, 215 blocks; tau_pi median 67 s (16.9 trials); rho_pi 30 s 0.77, 120 s 0.10 |
| 2026-11-24 | - | - | note | Documentation pass (README, RESULTS A17 section): every A17 number re-read from results/a17/{timescales,budget,longlag}.json and longlag_{c,q}.csv; office-hours note corrected (prior still predictable at 2 min is 0.013, not 0.02). No analysis rerun. |
| 2026-11-24 18:18 | 3a81ba1 | 3d83323a46 | 26_sim_A18 targets | A18 real calibration targets: 16 sessions |
| 2026-11-24 18:38 | 3a81ba1-dirty | 3d83323a46 | 26_sim_A18 calibrate | A18 calibration: lowrank accepted {'prior_gain': True, 'drift_gain': True, 'drift_mid': True, 'history_gain': True, 'evoked_gain': True, 'stim_gain': True}; per_unit accepted {'drift_gain': True, 'drift_mid': True} |
| 2026-11-24 18:42 | 2f7611d-dirty | 3d83323a46 | 26_sim_A18 calibrate_neg | A18 addendum: history-only gain 0.061, ratio 1.019 |
| 2026-11-24 19:40 | 2f7611d-dirty | 3d83323a46 | 26_sim_A18 sweep | A18 sweep: 11 cells x 32 seeds, 480 rows |
| 2026-11-24 19:41 | 2f7611d-dirty | 3d83323a46 | 26_sim_A18 summary | A18 readings: G1 True; A lowrank 'intermediate', per-unit 'drift sufficient'; B leakage False, hist control valid True; proceed to LDS True |
| 2026-11-24 19:43 | 2f7611d-dirty | 3d83323a46 | 26_sim_A18 summary | A18 readings: G1 True; A lowrank 'intermediate', per-unit 'drift sufficient'; B leakage False, hist control valid True; proceed to LDS True |
| 2026-11-24 | - | - | note | A18 part A: the two 26_sim_A18 summary rows above are the same deterministic summary run twice (the second after the figure was redrawn); readings identical. Ground-truth capture metric withdrawn (see AMENDMENTS, A18 notes). |
| 2026-11-24 19:53 | a42056b-dirty | 3d83323a46 | 26_sim_A18 audit | A18 post hoc audit checks: task-level counts, task-resampled intervals, median-of-16 comparison |
| 2026-11-24 | - | - | note | A18 independent audit (two reviewers): no leak found; wording, pairing and comparison-level corrections in RESULTS and AMENDMENTS (A18 audit note); 26_sim_A18 --stage audit adds task-level checks. |
| 2026-11-24 20:58 | 1a233eb | 3d83323a46 | 27_lds_sim_A18 | A18 part B gate: does not retain the prior under calibrated drift: stop; reproduction diff 9.7e-17 |
| 2026-11-24 | - | - | note | A18 part B gate ran at 1a233eb (code committed unchanged); reading "does not retain the prior under calibrated drift: stop". No real-data latent-model fit. |
| 2026-11-25 08:36 | 9cd4a62 | 3d83323a46 | 28_sensitivity_A19 sensitivity | A19: P2 mouse-mean p with/without 4d8c7767 = 0.892/0.793; A16 full ridge mouse mean 0.159/0.101 |
| 2026-11-25 08:36 | 9cd4a62-dirty | 3d83323a46 | 28_sensitivity_A19 sources | A19 sources: prior vs previous sides, median corr 0.64, R2 last 1/5/10 = 0.41/0.81/0.86 |
| 2026-11-25 08:42 | 97b272b-dirty | 3d83323a46 | 28_sensitivity_A19 derived | A19 derived: reading C profile counts for every simulated condition |
| 2026-11-25 | - | - | note | The two 28_sensitivity_A19 rows at 9cd4a62 ran with the script untracked; it was committed unchanged in 97b272b. The `derived` stage was added afterwards (reads committed A18 files only). All reviews referred to in this log as independent were AI-agent reviews (Claude subagents), not human review. A17 part 6 was not run and is dropped. |
| 2026-11-25 11:00 | 3518b9f-dirty | 3d83323a46 | 26_sim_A18 task_intervals | A18 post hoc presentation fix: task-resampled 95% intervals for the report's simulation figure and table (reads sim_seeds.csv only) |
| 2026-11-25 11:00 | 3518b9f-dirty | 3d83323a46 | 26_sim_A18 task_intervals | A18 post hoc presentation fix: task-resampled 95% intervals for the report's simulation figure and table (reads sim_seeds.csv only) |
| 2026-11-25 | - | - | note | The two 26_sim_A18 task_intervals rows: the first run lacked the capture row, the second added it; the committed task_intervals.csv is the second. Both read the committed sim_seeds.csv only; no simulation was run. The stage was committed unchanged afterwards. |
| 2026-12-01 00:08 | 0efbd5f-dirty | 3d83323a46 | 29_A20 sim_longlag | A20 part 1: 6 cells x 1 seeds, 8 rows -> smoke_sim_longlag_seeds.csv |
| 2026-12-01 00:09 | 0efbd5f-dirty | 3d83323a46 | 29_A20 lds_refit | A20 part 5: 6 latent-model fits -> smoke_lds_refit_seeds.csv |
| 2026-12-01 | - | - | note | The two 29_A20 rows above were smoke tests on seed 990 (outside the A20 sweep seeds 1000-1031), run before the A20 entry was committed; their outputs were deleted unread. pytest: 84 passed, 1 skipped. |
| 2026-12-01 00:12 | 9cdd449 | 3d83323a46 | 30_sources_A20 | A20 sources (task data only): timescales of prior, block probability and within-block prior; correlations with the last-5-sides mean; effective n |
| 2026-12-01 00:12 | 9cdd449-dirty | 3d83323a46 | 30_sources_A20 | A20 sources (task data only): timescales of prior, block probability and within-block prior; correlations with the last-5-sides mean; effective n |
| 2026-12-01 00:12 | 9cdd449-dirty | 249a048f17 | 04_fit_subspaces | [results: results_a20_longlag_raw] d=5; 16/16 ok |
| 2026-12-01 00:14 | 9cdd449-dirty | 249a048f17 | 05_decode | [results: results_a20_longlag_raw] d=5; n_pseudo=200; 16/16 ok |
| 2026-12-01 00:15 | 9cdd449-dirty | 3d83323a46 | 29_A20 longlag_summary | A20 part 2: raw reproduction True; raw reading 'no band selection' |
| 2026-12-01 05:15 | 9cdd449-dirty | 3d83323a46 | 29_A20 reanalysis | A20 part 3: power and intervals (reads committed results only); min delta for 80% power (raw, mean-centred) 0.19 |
| 2026-12-01 | - | - | note | The first 29_A20 reanalysis run (00:15-05:14) wrote power_curve.csv and then crashed on a summary lookup at delta 0.025, which is not on the 0.01 grid; no JSON was written. The lookup was changed to the grid values 0.05-0.20, a --reuse-power-curve option was added, and the 05:15 row above finished the stage from the saved curve (same code and seeds; curve file unchanged, checked by cmp). The intervals and coverage were recomputed in that run. The overnight driver's status file reports exit=0 for every stage (its $? is read after a command substitution), so stage success was judged from each stage's log. |
| 2026-12-01 05:28 | 9cdd449-dirty | 3d83323a46 | 29_A20 sim_longlag | A20 part 1: 6 cells x 32 seeds, 256 rows -> sim_longlag_seeds.csv |
| 2026-12-01 05:29 | 9cdd449-dirty | 3d83323a46 | 29_A20 sim_longlag_summary | A20 part 1: reproduction True; R2 'supported: no long horizon carries the prior under calibrated drift'; R3 'supported: without drift, prior content falls from 30 s to 2 and 4 min' |
| 2026-12-01 05:29 | 9cdd449-dirty | 3d83323a46 | 29_A20 infold | A20 part 6: whole-session fitting does not explain the negative P2 (p = 0.971) |
| 2026-12-01 05:29 | 9cdd449-dirty | 3d83323a46 | 29_A20 memory_calibrate | A20 part 4: {'target_prev_side_auc_minus_half': 0.0631711559813033, 'tau_3': {'history_gain': 0.06053289369661116, 'ratio': 0.9437431431592599, 'accepted': True}, 'tau_6': {'history_gain': 0.08869398289184666, 'ratio': 0.9630844850416244, 'accepted': True}} |
| 2026-12-01 05:32 | 9cdd449-dirty | 3d83323a46 | 29_A20 memory_sweep | A20 part 4: 64 rows -> memory_seeds.csv |
| 2026-12-01 05:32 | 9cdd449-dirty | 3d83323a46 | 29_A20 memory_summary | A20 part 4: tau 3: {'calibrated': True, 'M1_memory_alone_mimics': False, 'M2_escapes_history_control': False}; tau 6: {'calibrated': True, 'M1_memory_alone_mimics': True, 'M2_escapes_history_control': False} |
| 2026-12-01 05:42 | 9cdd449-dirty | 3d83323a46 | 29_A20 lds_refit | A20 part 5: 192 latent-model fits -> lds_refit_seeds.csv |
| 2026-12-01 05:42 | 9cdd449-dirty | 3d83323a46 | 29_A20 lds_summary | A20 part 5: positive control passed but the prior is not retained under calibrated drift: stop |
| 2026-12-01 05:42 | 9cdd449-dirty | 3d83323a46 | 29_A20 lds_real | A20 part 5: not run (positive control passed but the prior is not retained under calibrated drift: stop) |
| 2026-12-03 23:24 | 1d50c49-dirty | 3d83323a46 | 31_census_pool | A21 pool: {'n_pairs': 465, 'n_sessions': 162, 'n_mice': 74, 'n_regions': 119, 'n_sequences': 157, 'n_sessions_before_dev_exclusion': 204, 'dev_subjects_excluded': ['CSHL049', 'CSHL058', 'CSHL060', 'CSH_ZAD_024', 'DY_014', 'KS023', 'KS046', 'NR_0027', 'NYU-30', 'SWC_038', 'SWC_043', 'ZM_2241', 'ZM_2245'], 'pairs_dropped_more_than_2_probes': 0} |
| 2026-12-03 23:24 | 1d50c49-dirty | 3d83323a46 | 31_census_pool | A21 pool: {'n_pairs': 465, 'n_sessions': 162, 'n_mice': 74, 'n_regions': 119, 'n_sequences': 12, 'n_sessions_before_dev_exclusion': 204, 'dev_subjects_excluded': ['CSHL049', 'CSHL058', 'CSHL060', 'CSH_ZAD_024', 'DY_014', 'KS023', 'KS046', 'NR_0027', 'NYU-30', 'SWC_038', 'SWC_043', 'ZM_2241', 'ZM_2245'], 'pairs_dropped_more_than_2_probes': 0} |
| 2026-12-03 23:26 | 1d50c49-dirty | 3d83323a46 | 32_fetch_pool | A21 pool fetch: 1 sessions, 1 pairs: 1 newly included, 0 already done, 0 excluded or failed; 72 s |
| 2026-12-03 23:53 | 4043dba-dirty | 3d83323a46 | 37_isolated_per_unit_A14 | per-unit isolated fraction: median over 842 units 0.686; median of session medians 0.696 |
| 2026-12-03 23:53 | 4043dba-dirty | 3d83323a46 | 33_sim_gate_A21 perunit_cal | A21: per-unit prior gain 0.227, ratio 1.66 |
| 2026-12-04 00:52 | 4043dba-dirty | 3d83323a46 | 33_sim_gate_A21 sweep | A21 sweep: 384 simulated sessions |
| 2026-12-04 00:55 | 4043dba-dirty | 3d83323a46 | 33_sim_gate_A21 gate | A21 gate: G0 True; eligible []; selected D1; power 0.64 |
| 2026-12-04 00:58 | 4043dba-dirty | 3d83323a46 | 34_run_A21 dev | A21 dev: 16 pairs available; {'done': 16, 'skipped': 0, 'error': 0} |
| 2026-12-04 00:58 | 4043dba-dirty | 3d83323a46 | 35_confirm_A21 dev | A21 H1: (development set, descriptive) inconclusive (no metric passed the false-positive gate); H2: (development set, descriptive) supported; H3: (development set, descriptive) inconclusive (no metric passed the false-positive gate) |
| 2026-12-04 00:58 | 4043dba-dirty | 3d83323a46 | 36_dev_posthoc_A21 | A21 dev post hoc: reproduction ok True; metric D1 |
| 2026-12-04 01:13 | 3a057b2 | 3d83323a46 | 34_run_A21 pool | A21 pool: 128 pairs available; {'done': 128, 'skipped': 0, 'error': 0} |
| 2026-12-04 01:28 | 3a057b2-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 183 pairs available; {'done': 55, 'skipped': 128, 'error': 0} |
| 2026-12-04 01:55 | 3a057b2-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 219 pairs available; {'done': 36, 'skipped': 183, 'error': 0} |
| 2026-12-04 02:40 | 3a057b2-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 287 pairs available; {'done': 68, 'skipped': 219, 'error': 0} |
| 2026-12-04 03:23 | 3a057b2-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 366 pairs available; {'done': 79, 'skipped': 287, 'error': 0} |
| 2026-12-04 03:42 | 3a057b2-dirty | 3d83323a46 | 32_fetch_pool | A21 pool fetch: 162 sessions, 461 pairs: 305 newly included, 151 already done, 5 excluded or failed; 15028 s |
| 2026-12-04 03:43 | 3a057b2-dirty | 3d83323a46 | 32_fetch_pool | A21 pool fetch: 162 sessions, 455 pairs: 184 newly included, 267 already done, 4 excluded or failed; 14578 s |
| 2026-12-04 03:44 | 3a057b2-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 451 pairs available; {'done': 85, 'skipped': 366, 'error': 0} |
| 2026-12-04 03:55 | 3a057b2-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 456 pairs available; {'done': 5, 'skipped': 451, 'error': 0} |
| 2026-12-04 03:55 | 3a057b2-dirty | 3d83323a46 | 35_confirm_A21 pool | A21 H1: inconclusive (no metric passed the false-positive gate); H2: supported; H3: inconclusive (no metric passed the false-positive gate) |
| 2026-12-04 12:00 | fc68f99-dirty | 3d83323a46 | 39_fix_check_A21 screen | A21 fix screen: susceptible pairs dev 4/16, pool 76/456 |
| 2026-12-04 12:04 | fc68f99-dirty | 3d83323a46 | 39_fix_check_A21 rerun | A21 fix rerun: 25 pairs (25 done) |
| 2026-12-04 12:15 | fc68f99-dirty | 3d83323a46 | 39_fix_check_A21 summary | A21 fix check summary written |
| 2026-12-04 13:48 | dffbbf2-dirty | 3d83323a46 | 40_run_A22 dev | A22 dev: 16 pairs available; {'done': 16, 'skipped': 0, 'error': 0} |
| 2026-12-04 14:13 | d013db5 | 3d83323a46 | 40_run_A22 dev | A22 dev: 16 pairs available; {'done': 16, 'skipped': 0, 'error': 0} |
| 2026-12-04 14:46 | d013db5-dirty | 3d83323a46 | 41_gate_A22 library | A22 gate library: 456 pairs; 192 done, 0 errors |
| 2026-12-04 14:46 | d013db5-dirty | 3d83323a46 | 41_gate_A22 library | A22 gate library: 456 pairs; 128 done, 0 errors |
| 2026-12-04 14:47 | d013db5-dirty | 3d83323a46 | 41_gate_A22 gate | {"K1_bayes_resid": [true, false], "K2_act_resid": [true, false], "K3_stim_resid": [true, false], "K4_long_resid": [true, false], "K5_beh_minus_prior": [false, true]} |
| 2026-12-04 14:53 | d013db5-dirty | 3d83323a46 | 41_gate_A22 gate | {"registered": {"K1_bayes_resid": [0.0, 0.0, true, false], "K2_act_resid": [0.0, 0.001, true, false], "K3_stim_resid": [0.0, 0.129, true, false], "K4_long_resid": [0.002, 0.001, true, false], "K5_beh_minus_prior": [0.736, 1.0, false, true]}, "revised": {"K1_bayes_resid": [0.044, 0.009, true, false], "K2_act_resid": [0.024, 0.058, true, false], "K3_stim_resid": [0.052, 0.363, true, false], "K4_long_resid": [0.0, 0.0, true, false], "K5_beh_minus_prior": [0.094, 0.988, true, true]}} |
| 2026-12-04 14:53 | d013db5-dirty | 3d83323a46 | 42_confirm_A22 dev | {"registered": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}, "revised": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}} |
| 2026-12-04 14:58 | c22b23d | 3d83323a46 | 40_run_A22 pool | A22 pool: 456 pairs available; {'done': 456, 'skipped': 0, 'error': 0} |
| 2026-12-04 14:59 | c22b23d-dirty | 3d83323a46 | 42_confirm_A22 pool | {"registered": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}, "revised": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}} |
| 2026-12-04 15:14 | c22b23d-dirty | 3d83323a46 | 40_run_A22 pool | A22 pool: 456 pairs available; {'done': 456, 'skipped': 0, 'error': 0} |
| 2026-12-04 15:32 | c22b23d-dirty | 3d83323a46 | 42_confirm_A22 pool | {"registered": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}, "revised": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}} |
| 2026-12-04 15:35 | c22b23d-dirty | 3d83323a46 | 40_run_A22 dev | A22 dev: 16 pairs available; {'done': 16, 'skipped': 0, 'error': 0} |
| 2026-12-04 15:36 | c22b23d-dirty | 3d83323a46 | 42_confirm_A22 dev | {"registered": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}, "revised": {"K1_bayes_resid": "inconclusive (not detected; the test is underpowered)", "K2_act_resid": "inconclusive (not detected; the test is underpowered)", "K3_stim_resid": "inconclusive (not detected; the test is underpowered)", "K4_long_resid": "inconclusive (not detected; the test is underpowered)", "K5_beh_minus_prior": "not supported"}} |
| 2026-12-04 15:52 | f1cf47a | 3d83323a46 | 33_sim_gate_A21 sweep | A21 sweep: 384 simulated sessions |
| 2026-12-04 15:55 | f1cf47a-dirty | 3d83323a46 | 33_sim_gate_A21 gate | A21 gate: G0 True; eligible []; selected CAP; power 0.36 |
| 2026-12-04 15:57 | f1cf47a-dirty | 3d83323a46 | 34_run_A21 dev | A21 dev: 16 pairs available; {'done': 16, 'skipped': 0, 'error': 0} |
| 2026-12-04 15:57 | f1cf47a-dirty | 3d83323a46 | 35_confirm_A21 dev | A21 H1: (development set, descriptive) inconclusive (no metric passed the false-positive gate); H2: (development set, descriptive) supported; H3: (development set, descriptive) inconclusive (no metric passed the false-positive gate) |
| 2026-12-04 17:35 | f1cf47a-dirty | 3d83323a46 | 34_run_A21 pool | A21 pool: 456 pairs available; {'done': 456, 'skipped': 0, 'error': 0} |
| 2026-12-04 17:37 | f1cf47a-dirty | 3d83323a46 | 35_confirm_A21 pool | A21 H1: inconclusive (no metric passed the false-positive gate); H2: supported; H3: inconclusive (no metric passed the false-positive gate) |
| 2026-12-05 00:00 | f5dc67a-dirty | 3d83323a46 | 45_gate_A22_matched library | A22 matched-size gate library: 456 pairs; 456 done, 0 errors |
| 2026-12-05 00:00 | f5dc67a-dirty | 3d83323a46 | 45_gate_A22_matched power | [{"version": "registered", "condition": "beh", "amp": 0.025, "reject_pos": 0.569, "reject_neg": 0.0, "planted_prior_mouse_median": -0.0013308233969301364, "planted_beh_prior_mouse_median": -0.0016017920745736345}, {"version": "registered", "condition": "beh", "amp": 0.03, "reject_pos": 0.957, "reject_neg": 0.0, "planted_prior_mouse_median": -0.0028353946697036543, "planted_beh_prior_mouse_median": 0.0016701717641882108}, {"version": "registered", "condition": "beh", "amp": 0.035, "reject_pos": 1.0, "reject_neg": 0.0, "planted_prior_mouse_median": -0.0021320336955570006, "planted_beh_prior_mouse_median": 0.0071257374206218915}, {"version": "registered", "condition": "ideal", "amp": 0.025, "reject_pos": 0.016, "reject_neg": 0.029, "planted_prior_mouse_median": -0.0023823614564054407, "planted_beh_prior_mouse_median": -0.0016394261132919898}, {"version": "registered", "condition": "ideal", "amp": 0.03, "reject_pos": 0.001, "reject_neg": 0.205, "planted_prior_mouse_median": 0.00013481342190389546, "planted_beh_prior_mouse_median": -0.00052255503924666}, {"version": "registered", "condition": "ideal", "amp": 0.035, "reject_pos": 0.0, "reject_neg": 0.985, "planted_prior_mouse_median": 0.00416292291269324, "planted_beh_prior_mouse_median": 0.0010365719050331236}, {"version": "revised", "condition": "beh", "amp": 0.025, "reject_pos": 0.007, "reject_neg": 0.001, "planted_prior_mouse_median": -0.0013308233969301364, "planted_beh_prior_mouse_median": -0.0016017920745736345}, {"version": "revised", "condition": "beh", "amp": 0.03, "reject_pos": 0.307, "reject_neg": 0.0, "planted_prior_mouse_median": -0.0028353946697036543, "planted_beh_prior_mouse_median": 0.0016701717641882108}, {"version": "revised", "condition": "beh", "amp": 0.035, "reject_pos": 0.54, "reject_neg": 0.0, "planted_prior_mouse_median": -0.0021320336955570006, "planted_beh_prior_mouse_median": 0.0071257374206218915}, {"version": "revised", "condition": "ideal", "amp": 0.025, "reject_pos": 0.004, "reject_neg": 0.007, "planted_prior_mouse_median": -0.0023823614564054407, "planted_beh_prior_mouse_median": -0.0016394261132919898}, {"version": "revised", "condition": "ideal", "amp": 0.03, "reject_pos": 0.0, "reject_neg": 0.019, "planted_prior_mouse_median": 0.00013481342190389546, "planted_beh_prior_mouse_median": -0.00052255503924666}, {"version": "revised", "condition": "ideal", "amp": 0.035, "reject_pos": 0.0, "reject_neg": 0.605, "planted_prior_mouse_median": 0.00416292291269324, "planted_beh_prior_mouse_median": 0.0010365719050331236}] |
| 2026-12-05 09:39 | 6c6ffcc | 3d83323a46 | 46_gate_A23 library | A23 gate library: 456 pairs; 456 done, 0 errors |
| 2026-12-05 09:40 | 6c6ffcc-dirty | 3d83323a46 | 46_gate_A23 gate | {"J0": {"pos": [0.002, 0.701, true, false]}, "J1": {"pos": [0.02, 0.0, true, false], "neg": [0.154, 0.072, false, false]}, "J2": {"pos": [0.777, 0.016, false, false]}} |
| 2026-12-05 11:05 | b6a7767-dirty | 3d83323a46 | 47_run_A23 pool | A23 pool: 456 pairs available; {'done': 456, 'skipped': 0, 'error': 0} |
| 2026-12-05 11:05 | b6a7767-dirty | 3d83323a46 | 48_confirm_A23 pool | {"J0": "supported", "J1": "inconclusive (no difference detected; underpowered)", "J2": "inconclusive (not detected; the test is underpowered)"} |
| 2026-12-05 11:06 | b6a7767-dirty | 3d83323a46 | 48_confirm_A23 pool | {"J0": "supported", "J1": "inconclusive (no difference detected; underpowered)", "J2": "inconclusive (not detected; the test is underpowered)"} |
| 2026-12-05 11:06 | b6a7767-dirty | 3d83323a46 | 48_confirm_A23 pool | {"J0": "supported", "J1": "inconclusive (no difference detected; underpowered)", "J2": "inconclusive (not detected; the test is underpowered)"} |
| 2026-12-05 11:06 | b6a7767-dirty | 3d83323a46 | 48_confirm_A23 pool | {"J0": "supported", "J1": "inconclusive (no difference detected; underpowered)", "J2": "inconclusive (not detected; the test is underpowered)"} |
| 2026-12-05 19:57 | 8dabfd3-dirty | 3d83323a46 | 50_stability_A25 run | 5 sessions |
| 2026-12-05 19:57 | 8dabfd3-dirty | 3d83323a46 | 50_stability_A25 analyse | {"rrr_60": -0.13446880289695046, "pca": -0.08800026281665319} |
| 2026-12-05 20:08 | cb190aa-dirty | 3d83323a46 | 55_budget_A29 stage1 | {"spearman": 0.12381025753907111, "spearman_ci": [-0.20934561599278767, 0.4604542167502854]} |
| 2026-12-05 21:45 | 2d9a787-dirty | 3d83323a46 | 49_robust_A23 run | A24 run: 456 pairs; 364 done, 0 errors |
| 2026-12-05 21:45 | 2d9a787-dirty | 3d83323a46 | 49_robust_A23 analyse | {"swap_p": 0.980224609375, "control_J0_p": 0.000732421875} |
| 2026-12-05 21:49 | fa24890-dirty | 3d83323a46 | 50_stability_A25 extra | 5 sessions |
| 2026-12-05 22:08 | fa24890-dirty | 3d83323a46 | 53_gate_A27 library | A27 gate library: 161 pairs; 161 done, 0 errors |
| 2026-12-05 22:08 | fa24890-dirty | 3d83323a46 | 50_stability_A25 analyse | {"rrr_60": -0.13446880289695046, "pca": -0.08800026281665319} |
| 2026-12-05 22:24 | 486ddb6-dirty | 3d83323a46 | 54_drift_A28 run | A28 run: 456 pairs; 456 done, 0 errors |
| 2026-12-05 22:24 | 486ddb6-dirty | 3d83323a46 | 54_drift_A28 analyse | {"0": [0.00341796875, 0.985595703125], "2.5": [0.579833984375, 0.999755859375], "5": [0.136474609375, 0.975830078125], "10": [0.010498046875, 0.93359375], "20": [0.000732421875, 0.980224609375]} |
| 2026-12-05 22:25 | 486ddb6-dirty | 3d83323a46 | 52_movement_A26 build | 161 sessions; all four modalities in 154 |
| 2026-12-05 22:26 | 486ddb6-dirty | 3d83323a46 | 53_gate_A27 gate | {"max_false_positive_at_20min": 0.548, "eligible": false, "power_H_sel_a0.05_at_20min": 0.721, "powered": false} |
| 2026-12-05 22:27 | 486ddb6-dirty | 3d83323a46 | 54_drift_A28 analyse | {"0": [0.00341796875, 0.985595703125], "2.5": [0.579833984375, 0.999755859375], "5": [0.136474609375, 0.975830078125], "10": [0.010498046875, 0.93359375], "20": [0.000732421875, 0.980224609375]} |
| 2026-12-05 22:38 | 9443424-dirty | 3d83323a46 | 52_movement_A26 run | A26 run: 456 pairs; 456 done, 0 errors |
| 2026-12-05 22:38 | 9443424-dirty | 3d83323a46 | 52_movement_A26 analyse | {"primary": [0.013427734375, 0.998046875], "secondary": [0.009765625, 0.98779296875]} |
| 2026-12-06 03:17 | 3677ca4 | 3d83323a46 | 63_phase_A35 | {"rrr": "rule predicts finite-sample recovery", "cca": "rule predicts finite-sample recovery", "pca": "rule predicts finite-sample recovery", "rrr_proxy": "rule predicts finite-sample recovery"} |
| 2026-12-06 03:18 | 0557ad9-dirty | 3d83323a46 | 60_spont_A32 | it does not continue |
| 2026-12-06 04:01 | 3cb7a21-dirty | 3d83323a46 | 62_gate_A34 library | A34 gate library: 161 pairs; 161 done, 0 errors |
| 2026-12-06 04:04 | 3cb7a21-dirty | 3d83323a46 | 72_a44_spont_followup | {"1": "not abrupt at task end (rule)", "2": "advances with time"} |
| 2026-12-06 04:06 | 9b7108f-dirty | 3d83323a46 | 62_gate_A34 gate | {"rank_pseudo": false, "rank_swap": false, "c_swap": false} |
| 2026-12-06 06:49 | e7738c4-dirty | 3d83323a46 | 59_swap_A31 run | A31 run: 456 pairs; 456 done, 0 errors |
| 2026-12-06 06:49 | e7738c4-dirty | 3d83323a46 | 59_swap_A31 analyse | {"p20": 0.506591796875, "p0": 0.09912109375, "adj": 0.61572265625} |
| 2026-12-06 07:32 | 1a9dc33-dirty | 3d83323a46 | 57_budget_A29_stage2 run | 320 session x rank files |
| 2026-12-06 07:32 | 1a9dc33-dirty | 3d83323a46 | 57_budget_A29_stage2 analyse | {"prior": "inconclusive", "stim4": "inconclusive"} |
| 2026-12-06 07:45 | c402c60-dirty | 3d83323a46 | 61_sort0_A33 | {"mode_reproduces": true, "amp_finding": "does not reproduce"} |
| 2026-12-06 07:46 | c402c60-dirty | 3d83323a46 | 58_pose_A30 build | 161 sessions; DLC in 155 |
| 2026-12-06 07:51 | c188a6b-dirty | 3d83323a46 | 58_pose_A30 run | A30 run: 456 pairs; 456 done, 0 errors |
| 2026-12-06 07:51 | c188a6b-dirty | 3d83323a46 | 58_pose_A30 analyse | {"primary": [false, true], "secondary": [false, true]} |
| 2026-12-06 07:57 | aff8166-dirty | 3d83323a46 | 58_pose_A30 analyse | {"primary": [false, true], "secondary": [true, true]} |
