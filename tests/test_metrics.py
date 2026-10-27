"""A few small sanity tests for the metrics and the scenario maths."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from src import metrics as m  # noqa: E402
from src import scenarios as sc  # noqa: E402

PANEL = ROOT / "data" / "processed" / "upi_app_monthly.csv"


@pytest.mark.skipif(not PANEL.exists(), reason="run notebooks/01_data_cleaning.ipynb first")
def test_shares_of_listed_apps_and_others_add_up_to_100():
    panel = pd.read_csv(PANEL)
    share = m.shares(m.to_wide(panel, "volume_mn"))
    assert m.OTHERS in share.columns
    assert np.allclose(share.sum(axis=1), 100)


def test_hhi_two_equal_firms_is_5000():
    share = pd.DataFrame({"A": [50.0], "B": [50.0]})
    assert m.hhi(share).iloc[0] == pytest.approx(5000)


def test_hhi_monopoly_is_10000():
    share = pd.DataFrame({"A": [100.0]})
    assert m.hhi(share).iloc[0] == pytest.approx(10000)


@pytest.mark.parametrize("s0, g_e, g_m", [(0.46, 0.011, 0.022), (0.324, 0.0, 0.022), (0.40, 0.005, 0.015), (0.55, 0.02, 0.03)])
def test_months_to_cap_formula_matches_loop(s0, g_e, g_m):
    closed = sc.months_to_cap(s0, g_e, g_m)
    assert sc.simulate_months_to_cap(s0, g_e, g_m) == math.ceil(closed)
    assert sc.share_path(s0, g_e, g_m, math.ceil(closed))[-1] <= sc.CAP_SHARE < sc.share_path(s0, g_e, g_m, math.floor(closed))[-1]


def test_share_never_falls_when_existing_users_grow_as_fast_as_the_market():
    assert math.isinf(sc.months_to_cap(0.45, 0.02, 0.02))
    assert sc.simulate_months_to_cap(0.45, 0.02, 0.02) is None
