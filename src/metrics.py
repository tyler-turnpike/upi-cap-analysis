"""Market shares, concentration and mobility metrics for the monthly UPI app panel."""
from __future__ import annotations

import numpy as np
import pandas as pd

# NPCI cap rule: circular OC-97 (5 Nov 2020) and SOP of 25 Mar 2021. Shares in %.
CAP_LEVELS = (25.0, 27.0, 30.0)
CAP = CAP_LEVELS[-1]
BANDS = ("below 25%", "25-27%", "27.1-30%", "above 30%")
ROLL_MONTHS = 3

# US DOJ/FTC Merger Guidelines (2023): above 1,000 moderately, above 1,800 highly concentrated.
HHI_LINES = (1000, 1800)

# NPCI's bucket of very small apps. It is not one firm, so it is left out of HHI and CRk.
OTHERS = "Others"

# Dates shown on charts. "YYYY-MM" where only the month is confirmed.
EVENTS = {
    "NPCI circular OC-97": "2020-11-05",
    "SOP with alert bands": "2021-03-25",
    "Deadline moved to Dec 2024": "2022-12",
    "RBI action on Paytm Payments Bank": "2024-01-31",
    "Deadline moved to Dec 2026; WhatsApp Pay limit lifted": "2024-12-31",
    "Cap deadline": "2026-12-31",
}

# Paytm shock: average shares in these windows, before and after the RBI action.
PAYTM_BEFORE = ("2023-10", "2023-12")
PAYTM_AFTER = ("2024-10", "2024-12")

LEADERS = ("PhonePe", "Google Pay")
TRACKED = ("PhonePe", "Google Pay", "Paytm")
ENTRANTS = ("Navi", "super.money", "BHIM", "WhatsApp Pay")
ENTRY_LEVEL = 1.0  # % share an entrant has to reach

# Sanity check given in the project brief (approximate values for Sep 2026).
BRIEF_CHECK = {"month": "2026-09", "PhonePe": 45.6, "Google Pay": 32.2, "HHI": 3200}


def to_wide(panel: pd.DataFrame, col: str = "volume_mn") -> pd.DataFrame:
    """Month x app table of one column; an app not listed in a month counts as 0."""
    wide = panel.pivot(index="month", columns="app", values=col)
    listed = panel.pivot(index="month", columns="app", values="app").notna()
    return wide.mask(~listed, 0.0)


def shares(wide: pd.DataFrame, total: pd.Series | None = None) -> pd.DataFrame:
    """Each app's share of the monthly total in %; a month with any missing value gives NaN."""
    if total is None:
        total = wide.sum(axis=1, min_count=wide.shape[1])
    return 100 * wide.div(total, axis=0)


def rolling_share(wide: pd.DataFrame, total: pd.Series | None = None, window: int = ROLL_MONTHS) -> pd.DataFrame:
    """Share of the trailing `window`-month volume in % (NPCI's cap metric)."""
    if total is None:
        total = wide.sum(axis=1)
    return 100 * wide.rolling(window).sum().div(total.rolling(window).sum(), axis=0)


def drop_others(share: pd.DataFrame) -> pd.DataFrame:
    """Remove the 'Others' bucket so that only real apps remain."""
    return share.drop(columns=[OTHERS], errors="ignore")


def hhi(share: pd.DataFrame) -> pd.Series:
    """Herfindahl-Hirschman index (0-10,000) from % shares, leaving out 'Others'."""
    return (drop_others(share) ** 2).sum(axis=1, min_count=1)


def concentration_ratio(share: pd.DataFrame, k: int) -> pd.Series:
    """Combined % share of the k largest apps in each month (CRk), leaving out 'Others'."""
    s = drop_others(share)
    top_k = s.apply(lambda row: row.nlargest(k).sum(), axis=1)
    return top_k.where(s.notna().any(axis=1))


def equivalent_firms(hhi_values: pd.Series) -> pd.Series:
    """Number of equal-sized apps that would give the same HHI (10,000 / HHI)."""
    return 10_000 / hhi_values


def cap_band(share: float) -> str:
    """NPCI alert band for a 3-month rolling share in %."""
    if share > CAP:
        return BANDS[3]
    if share > CAP_LEVELS[1]:
        return BANDS[2]
    if share >= CAP_LEVELS[0]:
        return BANDS[1]
    return BANDS[0]


def months_in_bands(rolling: pd.DataFrame, apps: list[str]) -> pd.DataFrame:
    """Number of months each app's rolling share spent in each alert band."""
    counts = {app: rolling[app].dropna().map(cap_band).value_counts() for app in apps}
    return pd.DataFrame(counts).T.reindex(columns=list(BANDS)).fillna(0).astype(int)


def period_mean(share: pd.DataFrame, start: str, end: str) -> pd.Series:
    """Average share of each app over the months start..end, inclusive."""
    return share.loc[start:end].mean()


def share_shift(share: pd.DataFrame, before: tuple[str, str], after: tuple[str, str], apps: list[str]) -> pd.Series:
    """Change in average share (points) between two windows for `apps`; the rest are pooled."""
    change = period_mean(share, *after) - period_mean(share, *before)
    named = change.reindex(apps).fillna(0.0)
    named["All other apps"] = change.drop(apps, errors="ignore").sum()
    return named


def first_month_at(share: pd.Series, level: float) -> pd.Timestamp | None:
    """First month in which the share is at or above `level`, or None."""
    hit = share[share >= level]
    return hit.index[0] if len(hit) else None


def run_start(share: pd.Series, level: float) -> pd.Timestamp | None:
    """First month of the latest unbroken run at or above `level` (None if the last month is below)."""
    below = (share < level).to_numpy()
    if below[-1]:
        return None
    return share.index[below.nonzero()[0][-1] + 1] if below.any() else share.index[0]


def months_between(start: pd.Timestamp, end: pd.Timestamp) -> int:
    """Whole months from `start` to `end`."""
    return (end.year - start.year) * 12 + (end.month - start.month)


def mobility_index(share: pd.DataFrame) -> pd.Series:
    """Mobility between consecutive 12-month windows: 0.5 x sum over apps of |change in average share|.

    Windows are counted back from the last month, so every window holds exactly 12 months
    (with data ending in Sep 2026 they run Oct-Sep). Leftover months at the start are not used,
    so a part-year is never compared with a full year. Each value is labelled with the last
    month of its window.
    """
    n_windows = len(share) // 12
    rows = share.iloc[len(share) - 12 * n_windows:]
    window_id = np.repeat(np.arange(n_windows), 12)
    averages = rows.groupby(window_id).mean()
    averages.index = rows.index[11::12]
    return 0.5 * averages.diff().abs().sum(axis=1, min_count=1).iloc[1:]


def ticket_size(volume: pd.DataFrame, value: pd.DataFrame) -> pd.DataFrame:
    """Average payment size in rupees: value (Rs crore) / volume (million) x 10; NaN where volume is 0."""
    return 10 * value / volume.where(volume > 0)


def growth_share(volume: pd.DataFrame, months: int = 12) -> pd.Series:
    """Each app's % share of the market's volume growth over the last `months` months.

    (app volume now - app volume `months` ago) / (total now - total `months` ago) x 100.
    Shares add up to 100; an app that shrank has a negative share.
    """
    change = volume.iloc[-1] - volume.iloc[-1 - months]
    return 100 * change / change.sum()


def months_per_year(index: pd.DatetimeIndex) -> pd.Series:
    """Number of months of data in each calendar year."""
    return pd.Series(1, index=index).groupby(index.year).sum()
