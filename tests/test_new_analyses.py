"""Tests for the v2 analyses: cap bands, payment size, share of growth, mobility, freeze fix,
diversion model and the event test."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from src import eventstudy as es  # noqa: E402
from src import metrics as m  # noqa: E402
from src import scenarios as sc  # noqa: E402


# ---------------------------------------------------------------- cap bands at the edges
@pytest.mark.parametrize("share, band", [
    (24.99, "below 25%"), (25.0, "25-27%"), (27.0, "25-27%"), (27.05, "27.1-30%"),
    (30.0, "27.1-30%"), (30.01, "above 30%"),
])
def test_cap_band_edges(share, band):
    assert m.cap_band(share) == band


def test_rolling_share_is_share_of_three_month_sums():
    idx = pd.date_range("2025-01", periods=3, freq="MS")
    wide = pd.DataFrame({"A": [10.0, 20.0, 30.0], "B": [90.0, 80.0, 70.0]}, index=idx)
    assert m.rolling_share(wide).loc[idx[-1], "A"] == pytest.approx(100 * 60 / 300)


def test_concentration_ratio_ignores_others():
    share = pd.DataFrame({"A": [40.0], "B": [30.0], "C": [10.0], m.OTHERS: [20.0]})
    assert m.concentration_ratio(share, 2).iloc[0] == pytest.approx(70)
    assert m.hhi(share).iloc[0] == pytest.approx(40**2 + 30**2 + 10**2)


# ---------------------------------------------------------------- payment size and share of growth
def test_ticket_size_in_rupees():
    volume = pd.DataFrame({"A": [10.0, 0.0]})  # million transactions
    value = pd.DataFrame({"A": [100.0, 5.0]})  # Rs crore
    out = m.ticket_size(volume, value)
    assert out.iloc[0, 0] == pytest.approx(100.0)  # Rs 100 crore / 10 million = Rs 100
    assert np.isnan(out.iloc[1, 0])


def test_growth_share_adds_to_100_and_can_be_negative():
    idx = pd.date_range("2025-01", periods=13, freq="MS")
    vol = pd.DataFrame({"A": np.linspace(50, 80, 13), "B": np.linspace(50, 40, 13)}, index=idx)
    g = m.growth_share(vol, 12)
    assert g.sum() == pytest.approx(100)
    assert g["A"] == pytest.approx(100 * 30 / 20) and g["B"] < 0


# ---------------------------------------------------------------- mobility uses full 12-month windows only
def test_mobility_uses_full_windows_counted_back_from_last_month():
    idx = pd.date_range("2020-06", periods=40, freq="MS")
    share = pd.DataFrame({"A": 50.0, "B": 50.0}, index=idx)
    mob = m.mobility_index(share)
    assert len(mob) == 40 // 12 - 1
    assert mob.index[-1] == idx[-1]
    assert (mob == 0).all()


def test_mobility_measures_share_that_changed_hands():
    idx = pd.date_range("2024-01", periods=24, freq="MS")
    share = pd.DataFrame({"A": [60.0] * 12 + [50.0] * 12, "B": [40.0] * 12 + [50.0] * 12}, index=idx)
    assert m.mobility_index(share).iloc[0] == pytest.approx(10.0)


# ---------------------------------------------------------------- freeze fix
def test_freeze_never_speeds_an_app_up():
    assert sc.freeze_growth(0.011, 0.02) == 0.011
    assert sc.freeze_growth(0.011, 0.0106) == 0.0106


def test_freeze_equals_no_cap_when_app_already_grows_slower_than_existing_users():
    s0, g_m, own = 0.324, 0.0223, 0.0106
    g = sc.freeze_growth(0.5 * g_m, own)
    assert sc.months_to_cap(s0, g, g_m) == pytest.approx(sc.months_to_cap(s0, own, g_m))


# ---------------------------------------------------------------- diversion model
def _setup():
    v0 = pd.Series({"P": 46.0, "G": 32.0, "N": 5.0, "R": 17.0})
    theta = pd.Series({"P": 0.42, "G": 0.19, "N": 0.13, "R": 0.26})
    return v0, theta


def test_diversion_market_always_grows_at_g_m():
    v0, theta = _setup()
    for frozen in ([], ["P"], ["P", "G"]):
        p = sc.diversion_paths(v0, theta, 0.02, 0.01, frozen, 24)
        assert np.allclose(p.sum(axis=1), v0.sum() * 1.02 ** np.arange(25))


def test_diversion_frozen_app_follows_freeze_formula():
    v0, theta = _setup()
    p = sc.diversion_paths(v0, theta, 0.02, 0.01, ["P"], 36)
    share = p["P"] / p.sum(axis=1)
    assert np.allclose(share.to_numpy(), sc.share_path(0.46, 0.01, 0.02, 36))


def test_diversion_freed_volume_goes_to_others_by_growth_share():
    v0, theta = _setup()
    base = sc.diversion_paths(v0, theta, 0.02, 0.01, [], 1)
    frz = sc.diversion_paths(v0, theta, 0.02, 0.01, ["P"], 1)
    extra = frz.iloc[1] - base.iloc[1]
    assert extra["G"] / extra[["G", "N", "R"]].sum() == pytest.approx(0.19 / (0.19 + 0.13 + 0.26))
    assert extra.sum() == pytest.approx(0)


# ---------------------------------------------------------------- event test
def _series(change_at=40, slope_change=0.5, n=76, noise=0.0, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    y = 50 + 0.1 * t + slope_change * np.clip(t - change_at, 0, None) + noise * rng.standard_normal(n)
    return pd.Series(y, index=pd.date_range("2020-06", periods=n, freq="MS"))


def test_slope_change_recovers_known_break():
    s = _series()
    r = es.slope_change(s, s.index[40], window=9)
    assert r["slope_change"] == pytest.approx(0.5) and r["slope_before"] == pytest.approx(0.1)


def test_slope_change_equals_two_separate_fits():
    s = _series(noise=1.0)
    T = 30
    r = es.slope_change(s, s.index[T], window=9)
    before = np.polyfit(np.arange(-9, 0), s.iloc[T - 9:T], 1)[0]
    after = np.polyfit(np.arange(0, 9), s.iloc[T:T + 9], 1)[0]
    assert r["slope_change"] == pytest.approx(after - before)


def test_placebo_flags_a_real_break_and_not_a_fake_one():
    s = _series(slope_change=1.0, noise=0.3)
    assert es.placebo_test(s, s.index[40], window=6)["p_placebo"] < 0.10
    flat = _series(slope_change=0.0, noise=0.3, seed=1)
    assert es.placebo_test(flat, flat.index[40], window=6)["p_placebo"] > 0.10


def test_event_test_refuses_breaks_too_close_to_the_edge():
    s = _series()
    with pytest.raises(ValueError):
        es.slope_change(s, s.index[3], window=9)


def test_placebo_reports_nan_when_too_few_placebo_months():
    s = _series(n=40)
    assert math.isnan(es.placebo_test(s, s.index[20], window=12)["p_placebo"])


# ---------------------------------------------------------------- per-day growth and freeze timing (v2 review fixes)
def test_daily_growth_ignores_month_length():
    idx = pd.date_range("2025-01", periods=13, freq="MS")
    flat_per_day = pd.Series(10.0 * idx.days_in_month, index=idx)  # same volume every day
    assert sc.daily_growth(flat_per_day, 12) == pytest.approx(0.0)
    assert sc.daily_growth(flat_per_day, 1) == pytest.approx(0.0)  # Dec -> Jan: 31 days both
    growing = flat_per_day * 1.02 ** np.arange(13)
    assert sc.daily_growth(growing, 12) == pytest.approx(0.02)


def test_share_at_freeze_carries_share_forward_three_months():
    assert sc.share_at_freeze(0.40, 0.01, 0.02) == pytest.approx(0.40 * (1.01 / 1.02) ** 3)


def test_diversion_freeze_starts_at_freeze_from():
    v0, theta = _setup()
    base = sc.diversion_paths(v0, theta, 0.02, 0.01, [], 6)
    late = sc.diversion_paths(v0, theta, 0.02, 0.01, ["P"], 6, freeze_from=4)
    assert np.allclose(late.iloc[:4], base.iloc[:4])
    assert not np.allclose(late.iloc[4], base.iloc[4])


def test_diversion_custom_split_weights():
    v0, theta = _setup()
    w = pd.Series({"P": 0.0, "G": 1.0, "N": 1.0, "R": 2.0})
    base = sc.diversion_paths(v0, theta, 0.02, 0.01, [], 1)
    frz = sc.diversion_paths(v0, theta, 0.02, 0.01, ["P"], 1, weights=w)
    extra = frz.iloc[1] - base.iloc[1]
    assert extra["G"] / extra[["G", "N", "R"]].sum() == pytest.approx(0.25)


def test_placebo_excludes_windows_touching_an_event_at_the_edge():
    s = _series(n=60)
    r_far = es.placebo_test(s, s.index[30], window=6, exclude=[])
    r_edge = es.placebo_test(s, s.index[30], window=6, exclude=[s.index[12]])
    assert r_edge["placebo_months"] < r_far["placebo_months"]


# ---------------------------------------------------------------- the rule as written: freeze while above 30%
def test_rule_paths_without_anyone_above_cap_equals_no_freeze():
    v0 = pd.Series({"P": 25.0, "G": 25.0, "N": 25.0, "R": 25.0})
    theta = pd.Series({"P": 0.25, "G": 0.25, "N": 0.25, "R": 0.25})
    rule, flags = sc.rule_paths(v0, theta, 0.02, 0.01, 12)
    base = sc.diversion_paths(v0, theta, 0.02, 0.01, [], 12)
    assert np.allclose(rule, base) and not flags.to_numpy().any()


def test_rule_paths_market_grows_at_g_m_and_app_above_cap_is_frozen():
    v0, theta = _setup()
    rule, flags = sc.rule_paths(v0, theta, 0.02, 0.01, 24, freeze_from=4)
    assert np.allclose(rule.sum(axis=1), v0.sum() * 1.02 ** np.arange(25))
    assert not flags.loc[1:3].to_numpy().any()
    assert flags.loc[4, "P"] and flags.loc[4, "G"]  # both start above 30%


def test_rule_paths_unfreezes_an_app_once_its_share_is_at_the_cap():
    v0 = pd.Series({"P": 31.0, "R": 69.0})
    theta = pd.Series({"P": 0.31, "R": 0.69})
    rule, flags = sc.rule_paths(v0, theta, 0.02, 0.0, 36, exempt=("R",))
    roll = rule["P"].rolling(3).sum() / rule.sum(axis=1).rolling(3).sum()
    assert flags["P"].iloc[0] and not flags["P"].all()  # frozen at first, released later
    assert roll.iloc[3:].max() < 0.312  # held near the cap, never back up to the start


def test_rule_paths_refuses_when_nobody_can_take_the_volume():
    v0 = pd.Series({"P": 40.0, "R": 60.0})
    theta = pd.Series({"P": 0.4, "R": 0.6})
    with pytest.raises(ValueError):
        sc.rule_paths(v0, theta, 0.02, 0.0, 3)
