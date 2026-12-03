"""Cap scenario maths: a capped app keeps only the growth of its existing users."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

CAP_SHARE = 0.30
FREEZE_START = "2027-01"  # first month with no new-user onboarding
GROWTH_WINDOW = 12  # months used to estimate market growth g_m
CENTRAL_GE_RATIO = 0.5  # central case: existing users grow at half the market rate
MODERATED_MONTHS = 6  # SOP: NPCI may allow up to 6 months of moderated onboarding ...
MODERATED_RATE = 0.5  # ... at up to 50% of the normal rate
TREND_MONTHS = 24  # window for the no-cap linear trend
SLOW_MONTHS = 12  # H4: a fall to the cap that takes longer than this counts as slow
G_E_GRID = (0.0, 0.005, 0.010, 0.015, 0.020)  # existing-user growth per month
G_M_GRID = (0.010, 0.015, 0.020, 0.025, 0.030)  # market growth per month (the estimates are added)
GROWTH_WINDOWS = (6, 12, 24)  # windows for the market-growth estimate; 12 is the central case
MAX_MONTHS = 600


def median_growth(total: pd.Series, months: int = GROWTH_WINDOW) -> float:
    """Median month-on-month growth rate over the last `months` months (kept for comparison only:
    it is distorted by months having 28 to 31 days)."""
    return float(total.pct_change().iloc[-months:].median())


def daily_growth(volume: pd.Series, months: int = GROWTH_WINDOW) -> float:
    """Compound monthly growth of volume per day over the last `months` months.

    Volume is divided by the number of days in each month first, so a 31-day month does not look
    like growth after a 30-day one: ((V_t / d_t) / (V_t-n / d_t-n)) ** (1 / n) - 1.
    """
    per_day = volume / volume.index.days_in_month
    return float((per_day.iloc[-1] / per_day.iloc[-1 - months]) ** (1 / months) - 1)


PRE_FREEZE_MONTHS = 3  # Oct-Dec 2026: months between the latest data (Sep 2026) and the freeze (Jan 2027)


def share_at_freeze(s_latest: float, own_growth: float, g_m: float, months: int = PRE_FREEZE_MONTHS) -> float:
    """Share when the freeze starts: the latest share carried forward on the app's own (no-cap) growth."""
    return s_latest * ((1 + own_growth) / (1 + g_m)) ** months


def share_path(s0: float, g_e: float, g_m: float, months: int) -> np.ndarray:
    """Share after t = 0..months months of freeze: s0 * ((1 + g_e) / (1 + g_m)) ** t."""
    t = np.arange(months + 1)
    return s0 * ((1 + g_e) / (1 + g_m)) ** t


def months_to_cap(s0: float, g_e: float, g_m: float, cap: float = CAP_SHARE) -> float:
    """Closed form: ln(cap / s0) / ln((1 + g_e) / (1 + g_m)); inf if the share never falls."""
    if s0 <= cap:
        return 0.0
    ratio = (1 + g_e) / (1 + g_m)
    if ratio >= 1:
        return math.inf
    return math.log(cap / s0) / math.log(ratio)


def freeze_growth(g_e: float, own_growth: float) -> float:
    """Growth of a frozen app: its existing users' growth, but never faster than the app grows now.

    A freeze stops new users; it cannot make an app grow faster than it already does.
    """
    return min(g_e, own_growth)


def moderated_growth(g_e: float, g_normal: float, rate: float = MODERATED_RATE) -> float:
    """Growth while onboarding runs at `rate` of normal: existing users plus part of the new ones."""
    return g_e + rate * max(g_normal - g_e, 0.0)


def simulate_months_to_cap(
    s0: float,
    g_e: float,
    g_m: float,
    cap: float = CAP_SHARE,
    g_normal: float | None = None,
    moderated_months: int = 0,
    max_months: int = MAX_MONTHS,
) -> int | None:
    """Month-by-month loop: first whole month in which the share is at or below the cap."""
    if s0 <= cap:
        return 0
    app, market = s0, 1.0
    for month in range(1, max_months + 1):
        moderated = g_normal is not None and month <= moderated_months
        app *= 1 + (moderated_growth(g_e, g_normal) if moderated else g_e)
        market *= 1 + g_m
        if app / market <= cap:
            return month
    return None


def moderated_path(s0: float, g_e: float, g_m: float, g_normal: float, months: int, moderated_months: int = MODERATED_MONTHS) -> np.ndarray:
    """Share path with a moderated-onboarding phase before the full freeze."""
    t = np.arange(1, months + 1)
    growth = np.where(t <= moderated_months, moderated_growth(g_e, g_normal), g_e)
    app = s0 * np.concatenate([[1.0], np.cumprod(1 + growth)])
    market = (1 + g_m) ** np.arange(months + 1)
    return app / market


def scenario_grid(s0: float, g_e_values: list[float], g_m_values: list[float]) -> pd.DataFrame:
    """Months to reach the cap for each pair; rows are g_e, columns are g_m."""
    rows = [[months_to_cap(s0, g_e, g_m) for g_m in g_m_values] for g_e in g_e_values]
    return pd.DataFrame(rows, index=list(g_e_values), columns=list(g_m_values))


def linear_trend(series: pd.Series, months: int = TREND_MONTHS) -> tuple[float, float]:
    """Slope (points per month) and intercept of a straight line through the last `months` values."""
    y = series.dropna().iloc[-months:]
    slope, intercept = np.polyfit(np.arange(len(y)), y.to_numpy(), 1)
    return float(slope), float(intercept)


def trend_months_to_level(series: pd.Series, level: float, months: int = TREND_MONTHS) -> float:
    """Months after the last observation until the fitted trend reaches `level` (inf if never)."""
    slope, intercept = linear_trend(series, months)
    last_fit = intercept + slope * (min(months, series.dropna().size) - 1)
    if last_fit <= level:
        return 0.0
    if slope >= 0:
        return math.inf
    return (level - last_fit) / slope


def add_months(month: str | pd.Timestamp, n: float) -> pd.Timestamp:
    """The month that lies `n` whole months (rounded up) after `month`."""
    return pd.Timestamp(month) + pd.DateOffset(months=math.ceil(n))


def diversion_paths(
    volume0: pd.Series,
    growth_share: pd.Series,
    g_m: float,
    g_e: float,
    frozen: list[str],
    months: int,
    freeze_from: int = 1,
    weights: pd.Series | None = None,
) -> pd.DataFrame:
    """Monthly volumes of every app when the apps in `frozen` stop onboarding new users.

    The market grows by g_m a month. Without a freeze, each app takes its `growth_share`
    (fractions that add up to 1) of each month's new volume. A frozen app instead grows only at
    freeze_growth(g_e, its baseline growth that month). The new volume it would have taken
    and no longer can is shared among the apps that are not frozen, in proportion to their
    positive growth shares (or in proportion to `weights`, if given). The freeze applies from
    step `freeze_from` onwards (step 1 is the first month after the start). Returns volumes for
    t = 0..months (rows) by app (columns).
    """
    apps = list(volume0.index)
    v = volume0.astype(float).to_numpy().copy()
    theta = growth_share.reindex(apps).fillna(0.0).to_numpy()
    is_frozen = np.isin(apps, frozen)
    split = theta if weights is None else weights.reindex(apps).fillna(0.0).to_numpy()
    weights = np.where(~is_frozen, np.clip(split, 0, None), 0.0)
    weights = weights / weights.sum()
    out = [v.copy()]
    for step in range(1, months + 1):
        new = g_m * v.sum()
        baseline = theta * new
        add = baseline.copy()
        if step >= freeze_from:
            for i in np.flatnonzero(is_frozen):
                add[i] = freeze_growth(g_e, baseline[i] / v[i]) * v[i]
        freed = (baseline - add)[is_frozen].sum()
        v = v + add + freed * weights
        out.append(v.copy())
    return pd.DataFrame(out, columns=apps)


def rule_paths(
    volume0: pd.Series,
    growth_share: pd.Series,
    g_m: float,
    g_e: float,
    months: int,
    freeze_from: int = 1,
    cap: float = 0.30,
    window: int = 3,
    exempt: tuple[str, ...] = (),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The rule as NPCI wrote it: any app whose 3-month share is above the cap is frozen.

    Same market as diversion_paths (the market grows by g_m; each unfrozen app takes its
    growth_share of new volume), but who is frozen is decided every month from the apps'
    shares over the previous `window` months, from step `freeze_from` onwards. A frozen app
    grows at freeze_growth(g_e, its baseline growth); what it gives up is shared among the
    apps not frozen that month, in proportion to their positive growth shares. An app whose
    share falls to the cap is unfrozen and can grow again. The months before the start count
    as volume0. Apps in `exempt` (bank apps, NPCI's "Others" bucket) are never frozen.
    Returns (volumes for t = 0..months, frozen flags for t = 1..months).
    """
    apps = list(volume0.index)
    v = volume0.astype(float).to_numpy().copy()
    theta = growth_share.reindex(apps).fillna(0.0).to_numpy()
    can_freeze = ~np.isin(apps, list(exempt))
    history = [v.copy()] * window
    out, flags = [v.copy()], []
    for step in range(1, months + 1):
        new = g_m * v.sum()
        baseline = theta * new
        if step >= freeze_from:
            recent = np.sum(history[-window:], axis=0)
            frozen = (recent / recent.sum() > cap) & can_freeze
        else:
            frozen = np.zeros(len(apps), dtype=bool)
        add = baseline.copy()
        for i in np.flatnonzero(frozen):
            add[i] = freeze_growth(g_e, baseline[i] / v[i]) * v[i]
        freed = (baseline - add)[frozen].sum()
        weights = np.where(~frozen, np.clip(theta, 0, None), 0.0)
        if weights.sum() == 0:
            raise ValueError("every app that takes new volume is frozen; mark the rest of the market as exempt")
        v = v + add + freed * weights / weights.sum()
        history.append(v.copy())
        out.append(v.copy())
        flags.append(frozen.copy())
    return pd.DataFrame(out, columns=apps), pd.DataFrame(flags, columns=apps, index=range(1, months + 1))
