import numpy as np
import pandas as pd

from pns.followups import add_lags, centred, phase_cell, pose_covariates, predicted_eigs, simulate_lapse


def test_centred_zero_mean_under_exchangeability():
    rng = np.random.default_rng(0)
    for n in (1, 2, 5):
        vals = [centred(*(lambda x: (x[0], x[1:]))(rng.standard_normal(n + 1))) for _ in range(20000)]
        assert abs(np.mean(vals)) < 0.01


def test_pose_speed_constant_motion():
    t = np.arange(0, 20, 1 / 60)
    n = len(t)
    df = {}
    for name in ("nose_tip", "paw_l", "paw_r"):
        df[f"{name}_x"], df[f"{name}_y"], df[f"{name}_likelihood"] = 3.0 * t, np.zeros(n), np.ones(n)
    for name in ("tongue_end_l", "tongue_end_r"):
        df[f"{name}_x"], df[f"{name}_y"], df[f"{name}_likelihood"] = np.zeros(n), np.zeros(n), np.zeros(n)
    cov, av = pose_covariates(np.array([5.0, 10.0]), t, pd.DataFrame(df))
    assert av["dlc"]
    assert np.allclose(cov["paw_l_speed_pre"], 3.0)
    assert np.allclose(cov["tongue_iti"], 0.0)
    assert np.allclose(cov["nose_tip_x_pre"], 3.0 * (np.array([5.0, 10.0]) - 0.35), atol=0.05)
    lag = add_lags(cov)
    assert np.isnan(lag["prev_paw_l_speed_pre"].iloc[0]) and lag["prev_paw_l_speed_pre"].iloc[1] == cov["paw_l_speed_pre"].iloc[0]


def test_simulate_lapse_limits():
    beh = {"levels": np.array([0.0]), "w_psych": np.array([0.0]), "bias": 5.0, "w_s": 0.0, "tau_s": 2.0,
           "w_a": 0.0, "tau_a": 2.0}
    side = np.ones(4000)
    rng = np.random.default_rng(1)
    c0 = simulate_lapse(beh, side, np.zeros(4000), np.zeros((1, 4000)), rng)
    c1 = simulate_lapse(beh, side, np.zeros(4000), np.ones((1, 4000)), rng)
    assert (c0 > 0).mean() > 0.98
    assert abs((c1 > 0).mean() - 0.5) < 0.05


def test_predicted_eigs_and_recovery_extremes():
    pe = predicted_eigs(20.0, 2.0, 20, 500, 1)
    assert pe["rrr"][0] > pe["rrr"][1] and pe["pca"][0] > pe["pca"][1]
    assert phase_cell(10.0, 20, 500, 1, 0.0, 4000, 0)["rec_rrr"] > 0.9
    assert phase_cell(0.001, 20, 500, 1, 0.0, 4000, 0)["rec_rrr"] < 0.1
