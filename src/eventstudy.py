"""Did a share trend change at a given month? Segmented regression with a placebo test."""
from __future__ import annotations

import numpy as np
import pandas as pd

WINDOWS = (6, 9, 12)  # months on each side of a break; the central window is chosen by central_window()
WINDOW = 9  # default for single fits
PLACEBO_LEVEL = 0.10  # a real break counts as a change if fewer than 10% of placebo months show a larger one
MIN_PLACEBO = 20  # with fewer placebo months the test is reported as not possible


def slope_change(series: pd.Series, first_after: str | pd.Timestamp, window: int = WINDOW) -> dict:
    """Fit share = a + b*t + c*after + d*(t - T)*after on `window` months either side of the break.

    `first_after` is the first month after the event. Returns the slope before (b), the jump (c)
    and the change in slope (d), all in percentage points (per month for slopes).
    """
    T = series.index.get_loc(pd.Timestamp(first_after))
    if T - window < 0 or T + window > len(series):
        raise ValueError("not enough months on both sides of the break")
    y = series.iloc[T - window:T + window].to_numpy(dtype=float)
    t = np.arange(-window, window)
    after = (t >= 0).astype(float)
    X = np.column_stack([np.ones_like(t, dtype=float), t, after, t * after])
    (a, b, c, d), *_ = np.linalg.lstsq(X, y, rcond=None)
    return {"slope_before": b, "jump": c, "slope_change": d, "slope_after": b + d}


def placebo_test(series: pd.Series, first_after: str | pd.Timestamp, window: int = WINDOW,
                 exclude: list[str | pd.Timestamp] = ()) -> dict:
    """Compare the real break with the same fit at every other month that has `window` months each side.

    A placebo month is left out if its window [T - window, T + window) would contain the real break
    or any month in `exclude`, so no placebo straddles a real event. p = share of placebo months whose
    |slope change| is at least as large as the real one (two-sided).
    """
    real = slope_change(series, first_after, window)
    events = [series.index.get_loc(pd.Timestamp(x)) for x in [first_after, *exclude]]
    placebo = []
    for T in range(window, len(series) - window + 1):
        if any(abs(T - e) <= window for e in events):
            continue
        placebo.append(slope_change(series, series.index[T], window)["slope_change"])
    placebo = np.array(placebo)
    enough = placebo.size >= MIN_PLACEBO
    p = float((np.abs(placebo) >= abs(real["slope_change"])).mean()) if enough else float("nan")
    return {**real, "placebo_months": int(placebo.size), "p_placebo": p}


def minimum_detectable(series: pd.Series, first_after: str | pd.Timestamp, window: int,
                       exclude: list[str | pd.Timestamp] = (), level: float = PLACEBO_LEVEL) -> float:
    """Smallest |slope change| that would stand out: the (1 - level) quantile of placebo |slope changes|."""
    events = [series.index.get_loc(pd.Timestamp(x)) for x in [first_after, *exclude]]
    placebo = [abs(slope_change(series, series.index[T], window)["slope_change"])
               for T in range(window, len(series) - window + 1)
               if not any(abs(T - e) <= window for e in events)]
    return float(np.quantile(placebo, 1 - level)) if len(placebo) >= MIN_PLACEBO else float("nan")
