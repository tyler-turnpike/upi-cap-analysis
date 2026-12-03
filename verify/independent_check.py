"""Second, independent computation of every headline number.

This script deliberately does NOT import anything from src/. It rebuilds each number from the data
with its own, separately written code (often by a different method, e.g. two separate line fits
instead of one segmented regression) and compares it with results/key_numbers.json. It then checks
that every number printed in the README's findings comes from key_numbers.json (results/claims.csv).

Run from the repository root:  python verify/independent_check.py
Exit code 0 = every check passed; 1 = at least one mismatch (each one is listed).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
KEY = json.loads((ROOT / "results" / "key_numbers.json").read_text())
README = (ROOT / "README.md").read_text()

results: list[tuple[str, bool, str]] = []


def check(name: str, ours, stored, tol: float = 0.0) -> None:
    """Record one comparison. Numbers must agree within `tol` (allowing for the rounding in the JSON)."""
    if isinstance(stored, (int, float)) and not isinstance(stored, bool) and ours is not None:
        ok = abs(float(ours) - float(stored)) <= tol + 1e-9
    else:
        ok = ours == stored
    results.append((name, ok, f"independent {ours!r} vs stored {stored!r}"))


R2, R1, R0 = 0.0051, 0.051, 0.51  # tolerances for values stored with 2, 1 and 0 decimals

# ---------------------------------------------------------------- data, built from the processed panel
panel = pd.read_csv(ROOT / "data" / "processed" / "upi_app_monthly.csv")
months = sorted(panel["month"].unique())
vol = {mo: dict(zip(g["app"], g["volume_mn"])) for mo, g in panel.groupby("month")}
val = {mo: dict(zip(g["app"], g["value_cr"])) for mo, g in panel.groupby("month")}
apps = sorted(panel["app"].unique())
last = months[-1]

check("data: number of months", len(months), KEY["data"]["months"])


def total(mo: str, src=vol) -> float:
    return sum(v for v in src[mo].values() if not (isinstance(v, float) and math.isnan(v)))


def share(app: str, mo: str, src=vol) -> float:
    return 100 * src[mo].get(app, 0.0) / total(mo, src)


def hhi(mo: str, src=vol) -> float:
    t = total(mo, src)
    return sum((100 * v / t) ** 2 for a, v in src[mo].items() if a != "Others")


def top2(mo: str, src=vol) -> float:
    t = total(mo, src)
    s = sorted((100 * v / t for a, v in src[mo].items() if a != "Others"), reverse=True)
    return s[0] + s[1]


def rolling(app: str, i: int) -> float:
    window = months[i - 2:i + 1]
    return 100 * sum(vol[mo].get(app, 0.0) for mo in window) / sum(total(mo) for mo in window)


# ---------------------------------------------------------------- SQ1 concentration
C = KEY["concentration"]
for app in ["PhonePe", "Google Pay", "Paytm", "Navi", "super.money"]:
    check(f"SQ1: {app} volume share {last}", share(app, last), C["volume_share_pct"][app], R2)
check("SQ1: CR2 volume", top2(last), C["cr2"], R2)
check("SQ1: HHI volume", hhi(last), C["hhi"], R0)
hhis = {mo: hhi(mo) for mo in months}
peak_month = max(hhis, key=hhis.get)
check("SQ1: HHI peak", hhis[peak_month], C["hhi_peak"], R0)
check("SQ1: HHI peak month", pd.Timestamp(peak_month).strftime("%b %Y"), C["hhi_peak_month"])
for app in ["PhonePe", "Google Pay"]:
    check(f"SQ1: {app} 3-month rolling share", rolling(app, len(months) - 1), C["rolling_share_pct"][app], R2)
    above = sum(rolling(app, i) > 30 for i in range(2, len(months)))
    check(f"SQ1: {app} months above 30%", above, C["months_above_cap"][app])
check("SQ1: months tracked", len(months) - 2, C["months_tracked"])
value_months_ok = [mo for mo in months if not any(isinstance(v, float) and math.isnan(v) for v in val[mo].values())]
check("SQ1: CR2 value", top2(last, val), C["cr2_value"], R2)
cr2s = {mo: top2(mo) for mo in months}
cr2_peak = max(cr2s, key=cr2s.get)
check("SQ1: CR2 volume fall since peak", cr2s[cr2_peak] - cr2s[last], C["cr2_fall_since_peak_points"]["volume"], R2)
check("SQ1: CR2 value fall since peak", top2(cr2_peak, val) - top2(last, val), C["cr2_fall_since_peak_points"]["value"], R2)
check("SQ1: HHI value", hhi(last, val), C["hhi_value"], R0)
cr2_val = {mo: top2(mo, val) for mo in value_months_ok}
val_peak = max(cr2_val, key=cr2_val.get)
check("SQ1: CR2 value peak month", pd.Timestamp(val_peak).strftime("%b %Y"), C["cr2_value_peak_month"])
check("SQ1: CR2 fall from own peak, volume", cr2s[cr2_peak] - cr2s[last], C["cr2_fall_from_own_peak_points"]["volume"], R2)
check("SQ1: CR2 fall from own peak, value", cr2_val[val_peak] - cr2_val[last], C["cr2_fall_from_own_peak_points"]["value"], R2)
for app in ["PhonePe", "Google Pay", "Navi", "super.money"]:
    check(f"SQ1: {app} average payment Rs", val[last][app] * 1e7 / (vol[last][app] * 1e6), C["ticket_size_rs"][app], R0)

# ---------------------------------------------------------------- SQ2 competition
K = KEY["contestability"]


def mean_share(app: str, start: str, end: str) -> float:
    chosen = [mo for mo in months if start <= mo <= end]
    return sum(share(app, mo) for mo in chosen) / len(chosen)


before = {a: mean_share(a, "2023-10", "2023-12") for a in ["Paytm", "PhonePe", "Google Pay"]}
after = {a: mean_share(a, "2024-10", "2024-12") for a in ["Paytm", "PhonePe", "Google Pay"]}
lost = before["Paytm"] - after["Paytm"]
gain = sum(after[a] - before[a] for a in ["PhonePe", "Google Pay"])
check("SQ2: Paytm share before", before["Paytm"], K["paytm_before_pct"], R2)
check("SQ2: Paytm share after", after["Paytm"], K["paytm_after_pct"], R2)
check("SQ2: Paytm points lost", lost, K["paytm_points_lost"], R2)
check("SQ2: leaders' gain", gain, K["leaders_gain_points"], R2)
check("SQ2: leaders' % of Paytm's loss", 100 * gain / lost, K["leaders_share_of_paytm_loss_pct"], R0)
non_paytm_leaders = 100 * (before["PhonePe"] + before["Google Pay"]) / (100 - before["Paytm"])
check("SQ2: leaders' size benchmark", non_paytm_leaders, K["leaders_size_benchmark_pct"], R0)
for start, end, label in [("2024-04", "2024-06", "Apr–Jun 2024"), ("2024-10", "2024-12", "Oct–Dec 2024"), ("2025-07", "2025-09", "Jul–Sep 2025")]:
    lost_w = before["Paytm"] - mean_share("Paytm", start, end)
    gain_w = sum(mean_share(a, start, end) - before[a] for a in ["PhonePe", "Google Pay"])
    check(f"SQ2: leaders' % of Paytm's loss by {label}", 100 * gain_w / lost_w, K["paytm_timing_leaders_pct"][label], R0)
year_ago = months[-13]
growth = total(last) - total(year_ago)
for app in ["PhonePe", "Google Pay", "Paytm", "Navi", "super.money"]:
    g = 100 * (vol[last].get(app, 0) - vol[year_ago].get(app, 0)) / growth
    check(f"SQ2: {app} share of 12-month growth", g, K["growth_share_pct"][app], R2)
new = ["Navi", "super.money"]
check("SQ2: entrants volume share", sum(share(a, last) for a in new), K["new_entrants_volume_share_pct"], R2)
check("SQ2: entrants volume share a year ago", sum(share(a, year_ago) for a in new), K["new_entrants_share_year_ago_pct"], R2)
check("SQ2: entrants value share", sum(share(a, last, val) for a in new), K["new_entrants_value_share_pct"], R2)
check("SQ2: entrants average payment", sum(val[last][a] for a in new) * 10 / sum(vol[last][a] for a in new),
      K["new_entrants_ticket_rs"], R0)
check("SQ2: leaders average payment", sum(val[last][a] for a in ["PhonePe", "Google Pay"]) * 10
      / sum(vol[last][a] for a in ["PhonePe", "Google Pay"]), K["leaders_ticket_rs"], R0)
navi_first = next(mo for mo in months if vol[mo].get("Navi", 0) > 0)
navi_1pct = next(mo for mo in months if share("Navi", mo) >= 1.0)
gap = (int(navi_1pct[:4]) - int(navi_first[:4])) * 12 + int(navi_1pct[5:]) - int(navi_first[5:])
check("SQ2: Navi months from entry to 1%", gap, K["entrants"]["Navi"]["months_from_entry_to_1pct"])

# ---------------------------------------------------------------- SQ3 freeze scenarios (own loop)
S = KEY["scenarios"]
days_in = {mo: pd.Timestamp(mo).days_in_month for mo in months}


def per_day_growth(series: dict, n: int) -> float:
    """Compound monthly growth of volume per day between the latest month and n months earlier."""
    a, b = months[-1 - n], months[-1]
    return (series[b] / days_in[b] / (series[a] / days_in[a])) ** (1 / n) - 1


totals = {mo: total(mo) for mo in months}
g_m_all = {n: per_day_growth(totals, n) for n in (6, 12, 24)}
for n, g in g_m_all.items():
    check(f"SQ3: market growth per day, {n}-month compound", 100 * g, S["g_m_by_window_pct"][str(n)], R2)
g_m = g_m_all[12]
g_e = 0.5 * g_m


def months_by_loop(s0: float, g_app: float, g_mkt: float, limit: int = 1000):
    share_now, t = s0, 0
    while share_now > 0.30:
        t += 1
        share_now *= (1 + g_app) / (1 + g_mkt)
        if t > limit:
            return None
    return t


start = pd.Timestamp(S["freeze_start"])
for app in ["PhonePe", "Google Pay"]:
    own = per_day_growth({mo: vol[mo].get(app, 0) for mo in months}, 12)
    check(f"SQ3: {app} own growth", 100 * own, S["own_growth_pct_per_month"][app], R2)
    frozen = own if own < g_e else g_e
    check(f"SQ3: {app} growth used in freeze", 100 * frozen, S["freeze_growth_pct_per_month"][app], 0.00051)
    s_now = rolling(app, len(months) - 1) / 100
    s_jan = s_now
    for _ in range(3):  # Oct, Nov, Dec 2026 with no cap
        s_jan *= (1 + own) / (1 + g_m)
    check(f"SQ3: {app} share at freeze start", 100 * s_jan, S["share_at_freeze_start_pct"][app], R2)
    loop = months_by_loop(s_jan, frozen, g_m)
    check(f"SQ3: {app} months of freeze to 30% (loop vs stored formula, rounded up)", loop, math.ceil(S["months_to_cap_central"][app] - 0.05))
    check(f"SQ3: {app} month at 30%", (start + pd.DateOffset(months=loop - 1)).strftime("%b %Y"), S["month_at_cap_central"][app])
    g6 = g_m_all[6]
    s6 = s_now * ((1 + own) / (1 + g6)) ** 3
    m6 = math.log(0.30 / s6) / math.log((1 + min(0.5 * g6, own)) / (1 + g6))
    check(f"SQ3: {app} months to 30% with 6-month growth", m6, S["months_to_cap_by_window"]["6"][app], R1)
    no_cap = math.log(0.30 / s_now) / math.log((1 + own) / (1 + g_m)) if own < g_m else None
    check(f"SQ3: {app} months from Sep 2026 to 30% at own growth, no cap", no_cap, S["months_from_latest_own_growth_no_cap"][app], R1)
    own6 = per_day_growth({mo: vol[mo].get(app, 0) for mo in months}, 6)
    check(f"SQ3: {app} no-cap months with 6-month growth", math.log(0.30 / s_now) / math.log((1 + own6) / (1 + g6)),
          S["months_from_latest_own_growth_no_cap_6m"][app], R1)

# straight-line trend: closed-form least squares on the last 24 rolling shares
for app in ["PhonePe", "Google Pay"]:
    y = np.array([rolling(app, i) for i in range(len(months) - 24, len(months))])
    x = np.arange(24)
    slope = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
    check(f"SQ3: {app} trend slope per year", 12 * slope, S["trend_slope_points_per_year"][app], R2)

# ---------------------------------------------------------------- SQ3 event tests: two separate line fits
E = KEY["cap_effect"]
cr2_series = [share("PhonePe", mo) + share("Google Pay", mo) for mo in months]


def slope_change_two_fits(series: list[float], first_after: str, w: int) -> float:
    T = months.index(first_after)
    before_slope = np.polyfit(np.arange(-w, 0), series[T - w:T], 1)[0]
    after_slope = np.polyfit(np.arange(0, w), series[T:T + w], 1)[0]
    return after_slope - before_slope


w = E["central_window_months"]
event_T = {x: months.index(x) for x in ["2020-12", "2023-01", "2025-01", "2024-02"]}
for label, first_after in [("Deadline moved to Dec 2024 (Dec 2022)", "2023-01"), ("Deadline moved to Dec 2026 (Dec 2024)", "2025-01")]:
    d = slope_change_two_fits(cr2_series, first_after, w)
    stored = E["deferral_cr2_central"][label]
    check(f"SQ3: CR2 slope change, {label}", d, stored["slope_change"], 0.00051)
    placebo = [abs(slope_change_two_fits(cr2_series, months[t], w)) for t in range(w, len(months) - w + 1)
               if all(abs(t - T) > w for T in event_T.values())]
    p = sum(x >= abs(d) for x in placebo) / len(placebo)
    check(f"SQ3: placebo months, {label}", len(placebo), stored["placebo_months"])
    check(f"SQ3: placebo p, {label}", p, stored["p_placebo"], R2)
    check(f"SQ3: smallest detectable change, {label}", float(np.quantile(placebo, 0.9)), stored["smallest_detectable"], 0.00051)
    check(f"SQ3: placebo months as large, {label}", sum(x >= abs(d) for x in placebo), stored["placebo_as_large"])

# single-leader results quoted in F5 / H4
for outcome, first_after, label in [("PhonePe", "2023-01", "Deadline moved to Dec 2024 (Dec 2022)"), ("Google Pay", "2020-12", "Cap announced (Nov 2020)")]:
    series = [share(outcome, mo) for mo in months]
    d = slope_change_two_fits(series, first_after, w)
    placebo = [abs(slope_change_two_fits(series, months[t], w)) for t in range(w, len(months) - w + 1)
               if all(abs(t - T) > w for T in event_T.values())]
    stored = E["events"][label][outcome][str(w)]
    check(f"SQ3: {outcome} slope change, {label}", d, stored["slope_change"], 0.00051)
    check(f"SQ3: {outcome} placebo months as large, {label}", sum(x >= abs(d) for x in placebo), stored["placebo_as_large"])

# ---------------------------------------------------------------- SQ3 diversion: separate dict-based simulation
theta = {a: (vol[last].get(a, 0) - vol[year_ago].get(a, 0)) / growth for a in apps}
v0 = {a: sum(vol[mo].get(a, 0) for mo in months[-3:]) / 3 for a in apps}
def gp_split(weights: dict) -> float:
    w = {a: max(x, 0) for a, x in weights.items() if a != "PhonePe"}
    return 100 * w["Google Pay"] / sum(w.values())


two_years = months[-25]
theta24 = {a: (vol[last].get(a, 0) - vol[two_years].get(a, 0)) / (total(last) - total(two_years)) for a in apps}
for split, weights in [("last 12 months' growth (central)", theta), ("last 24 months' growth", theta24), ("current market share", v0)]:
    check(f"SQ3: Google Pay % of PhonePe's forgone volume, split by {split}", gp_split(weights), E["diversion_gp_pct_by_split"][split], R2)


def simulate(frozen: set[str], months_ahead: int = 120, freeze_step: int = 4) -> list[dict]:
    v = dict(v0)
    weights = {a: (max(theta[a], 0) if a not in frozen else 0.0) for a in apps}
    wsum = sum(weights.values())
    path = [dict(v)]
    for step in range(1, months_ahead + 1):
        new_total = g_m * sum(v.values())
        add = {a: theta[a] * new_total for a in apps}
        freed = 0.0
        if step >= freeze_step:
            for a in frozen:
                allowed = min(g_e, add[a] / v[a]) * v[a]
                freed += add[a] - allowed
                add[a] = allowed
        for a in apps:
            v[a] += add[a] + freed * weights[a] / wsum
        path.append(dict(v))
    return path


def first_month_at_30(path: list[dict], app: str):
    for t, v in enumerate(path):
        if 100 * v[app] / sum(v.values()) <= 30:
            return (pd.Timestamp(last) + pd.DateOffset(months=t)).strftime("%b %Y"), t
    return None, None


for scenario, frozen in [("no freeze", set()), ("A: PhonePe frozen", {"PhonePe"}), ("B: both frozen", {"PhonePe", "Google Pay"})]:
    path = simulate(frozen)
    for app in ["PhonePe", "Google Pay"]:
        label, t = first_month_at_30(path, app)
        check(f"SQ3: diversion {scenario}, {app} month at 30%", label, E["diversion_month_at_cap"][scenario][app])
        check(f"SQ3: diversion {scenario}, {app} months from Sep 2026", t, E["diversion_months_from_latest"][scenario][app])

# ---------------------------------------------------------------- SQ3 the rule as written (scenario C), own simulation
R = E["real_rule"]
exempt = set(panel.loc[panel["app_type"] == "bank", "app"]) | {"Others"}
state = dict(v0)
past = [dict(v0)] * 3
path_c = [dict(state)]
for step in range(1, 121):
    new_total = g_m * sum(state.values())
    add = {a: theta[a] * new_total for a in apps}
    frozen = set()
    if step >= 4:
        tot3 = sum(sum(h.values()) for h in past[-3:])
        frozen = {a for a in apps if a not in exempt and sum(h[a] for h in past[-3:]) / tot3 > 0.30}
    freed = 0.0
    for a in frozen:
        allowed = min(g_e, add[a] / state[a]) * state[a]
        freed += add[a] - allowed
        add[a] = allowed
    wts = {a: (max(theta[a], 0) if a not in frozen else 0.0) for a in apps}
    wsum = sum(wts.values())
    state = {a: state[a] + add[a] + freed * wts[a] / wsum for a in apps}
    past.append(dict(state))
    path_c.append(dict(state))


def roll3(path: list[dict], app: str, t: int) -> float:
    window = [path[max(i, 0)] for i in range(t - 2, t + 1)]
    return 100 * sum(w[app] for w in window) / sum(sum(w.values()) for w in window)


def first_roll_at_30(path: list[dict], app: str):
    return next((t for t in range(len(path)) if roll3(path, app, t) <= 30), None)


path_none = simulate(set())
pp_c, gp_c = first_roll_at_30(path_c, "PhonePe"), first_roll_at_30(path_c, "Google Pay")
label = lambda t: (pd.Timestamp(last) + pd.DateOffset(months=t)).strftime("%b %Y")
check("SQ3: rule as written, PhonePe month at 30%", label(pp_c), R["pp_month_at_cap"])
check("SQ3: rule as written, Google Pay first month at 30%", label(gp_c), R["gp_first_month_at_cap"])
gp_band = [roll3(path_c, "Google Pay", t) for t in range(gp_c, pp_c + 1)]
check("SQ3: rule as written, Google Pay min while PhonePe frozen", min(gp_band), R["gp_share_min_while_pp_frozen_pct"], R2)
check("SQ3: rule as written, Google Pay max while PhonePe frozen", max(gp_band), R["gp_share_max_while_pp_frozen_pct"], R2)
check("SQ3: no freeze, Google Pay share when PhonePe reaches 30%", roll3(path_none, "Google Pay", pp_c), R["gp_share_at_pp_cap_no_freeze_pct"], R2)

# ---------------------------------------------------------------- SQ4 gaps
G = KEY["gaps"]
days = pd.Timestamp(last).days_in_month
check("SQ4: PhonePe payments per hour, million", vol[last]["PhonePe"] / days / 24, G["largest_per_hour_mn"], 0.00051)
check("SQ4: an app at 30%, payments per hour", 0.30 * total(last) / days / 24, G["at_cap_per_hour_mn"], R2)
check("SQ4: cut at 30%", 100 * (1 - 30 / share("PhonePe", last)), G["at_cap_cut_pct"], R0)
check("SQ4: two apps at 30%, payments per hour", 0.60 * total(last) / days / 24, G["two_at_cap_per_hour_mn"], R2)

# ---------------------------------------------------------------- raw NPCI files, read directly
def raw_volume(month: str, name_start: str) -> float:
    ws = load_workbook(ROOT / "data" / "raw" / "npci_app_wise" / f"upi_apps_{month}.xlsx", read_only=True).active
    rows = [[c for c in row if c is not None] for row in ws.iter_rows(values_only=True)]
    for row in rows:
        texts = [str(c) for c in row]
        if texts and any(t.strip().lower().replace(" ", "").startswith(name_start) for t in texts[:2]):
            numbers = [float(str(c).replace(",", "")) for c in row if re.fullmatch(r"[\d,]+(\.\d+)?", str(c).strip())]
            return numbers[-2]  # second-last number is total volume, last is total value
    raise LookupError(f"{name_start} not found in {month}")


for month in ["2021-06", "2024-05", "2026-09"]:
    for app, key in [("PhonePe", "phonepe"), ("Google Pay", "googlepay")]:
        check(f"RAW: {app} volume {month} straight from the NPCI file", raw_volume(month, key), vol[month][app], 0.011)

# ---------------------------------------------------------------- claims: README numbers come from key_numbers.json
claims = pd.read_csv(ROOT / "results" / "claims.csv", dtype=str)
block = README.split("<!-- findings:start -->")[1].split("<!-- findings:end -->")[0]
for row in claims.itertuples():
    value = KEY
    for part in row.key_path.split("|"):
        value = value[int(part)] if isinstance(value, list) else value[part]
    check(f"CLAIM {row.claim}: {row.key_path}", row.format.format(value), row.printed)
    results.append((f"CLAIM {row.claim}: '{row.printed}' printed in README", row.printed in block, row.key_path))

leftover = block
for printed in sorted(set(claims["printed"]), key=len, reverse=True):  # whole numbers only, never digits inside a longer number
    leftover = re.sub(r"(?<![\d.,])" + re.escape(printed) + r"(?![\d]|[.,]\d)", " ", leftover)
leftover = re.sub(r"\b(?:SQ|F|H)\d\b|\b(?:19|20)\d\d\b", " ", leftover)  # labels and calendar years
numbers_left = re.findall(r"\d+(?:[.,]\d+)*", leftover)
allowed = {"30", "1,800", "3", "6", "12"}  # the cap, the HHI threshold and fixed window lengths named in the text
untracked = [x for x in numbers_left if x not in allowed]
results.append(("CLAIMS: every number in the findings is tracked", not untracked, f"untracked: {untracked}"))

# ---------------------------------------------------------------- report
failed = [r for r in results if not r[1]]
for name, ok, detail in results:
    if not ok:
        print(f"FAIL  {name}: {detail}")
print(f"{len(results) - len(failed)} of {len(results)} checks passed")
sys.exit(1 if failed else 0)
