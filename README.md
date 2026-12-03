<div align="center">

# Is a 30% Cap Enough to Break UPI's Duopoly?

**Evidence from NPCI's monthly app-wise data, June 2020 to September 2026**

[![Python 3.11](https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/jupyter-notebooks-F37626?logo=jupyter&logoColor=white)](notebooks/)
[![Verify](https://github.com/tyler-turnpike/upi-cap-analysis/actions/workflows/verify.yml/badge.svg)](.github/workflows/verify.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)

</div>

![Monthly share of UPI transaction volume for PhonePe, Google Pay, Paytm and all other apps](figures/fig01_shares.png)

## ❓ Research question

> **Can NPCI's 30% market-share cap break the PhonePe–Google Pay duopoly in UPI, and what else would be needed if it cannot?**

PhonePe and Google Pay process close to four in five UPI payments. In **November 2020** NPCI's circular OC-97 capped
every third-party UPI app at 30% of UPI transaction volume (3-month rolling basis); a procedure of **25 March 2021**
added alert bands and an onboarding freeze for apps above the cap. Bank apps are exempt. The compliance deadline was
moved from December 2022 to December 2024 and then to **31 December 2026**, and a third deferral is reported to be
under consideration.

The question is answered in four steps, each building on the one before:

| | Sub-question | What it establishes |
|---|---|---|
| **SQ1** | How concentrated is UPI's app layer, and is concentration really falling, on value as well as volume? | Whether there is a problem worth fixing |
| **SQ2** | Can competition reduce concentration without the cap? (Paytm shock, entrants, size of payments) | Whether the market can fix it alone |
| **SQ3** | Has the cap changed the leaders' behaviour so far, and what would enforcing it do? (deferral event tests, freeze scenarios, where frozen users go) | Whether the cap is **effective** |
| **SQ4** | Where does the cap fall short, and what should complement it? (one-firm binding, operational risk, gap table) | Whether the cap is **enough** |

## 🔎 Key findings

<!-- findings:start -->
**SQ1 · Is there a duopoly problem?**

- **Two apps carry 77.8% of UPI payments.** In Sep 2026 PhonePe handled 45.6% and Google Pay 32.2% of the volume of NPCI's listed apps; on NPCI's 3-month measure both have been above 30% in all 74 months tracked.
- **Concentration is easing, but less on value.** HHI is 3,211, down from 3,905 in May 2024 and far above the 1,800 'highly concentrated' line. From their peaks, the top two lost 9.0 points of volume share but only 5.3 points of value share; they still hold 81.4% of value.

**SQ2 · Can competition fix it without the cap?**

- **The leaders took Paytm's lost share at first; their net gain was gone by Jul–Sep 2025, as entrants grew.** Measured against Paytm's lost share after the RBI action, PhonePe and Google Pay had gained 88% by Apr–Jun 2024, 57% by Oct–Dec 2024 and -1% (nothing) by Jul–Sep 2025, always less than the 95% their size would predict. Smaller apps did better than their size.
- **Entrants are growing, in small payments.** Navi and super.money went from 4.1% to 6.5% of volume in a year (super.money has dipped since its Jun 2026 peak), but hold only 2.5% of value: their average payment is ₹483 against ₹1,281 for the leaders.

**SQ3 · Does the cap work?**

- **No clear evidence that the threat has worked, either way.** The top-two trend did not change unusually at either deferral: +0.15 and -0.19 points a month, matched or exceeded in 9 and 7 of 21 placebo months. Of the 6 deferral tests (top two and each leader), only one stands out, PhonePe gaining faster after Dec 2022, which is about what chance alone gives. Google Pay's share fell unusually fast after the Nov 2020 announcement, but the data start only six months before it. The test can only see changes above about 0.37 points a month, so this is inconclusive, not proof of no effect.
- **Enforced, a freeze would be slow for PhonePe and would partly feed Google Pay.** Assuming existing users grow at half the market rate, a freeze from Jan 2027 brings PhonePe to 30% in about 47 months (Nov 2030); 54 months with the last 6 months' slower growth, and anywhere from 14 months to never across the sensitivity grid. If frozen-out demand splits like recent growth, Google Pay gets 31% of it (39–60% under other splits), which delays its own fall to 30% from Aug 2027 to Jun 2028.

**SQ4 · Is the cap enough?**

- **In practice it binds on one firm.** On current trends, with no cap, Google Pay reaches 30% within 10–11 months of Sep 2026 by three methods (12 if growth is measured over the last 6 months); PhonePe needs at least 139 months, or never.
- **It reaches outage risk only indirectly (an argument, not a measured effect).** PhonePe carries about 15.2 million payments an hour on average. At 30% the largest app would carry 10.0 million, 34% fewer, but two apps at 30% would still carry 19.9 million.

**Verdict**

- On this evidence the cap alone is **not enough**: it would bind on one firm, partly move business to the other (in the model), take years to work, and does not directly address value concentration, shallow entry or outage risk. The gap table (`results/gaps.csv`) lists what it leaves out.
<!-- findings:end -->

<sub>Every number above is written by `notebooks/06_gaps_and_verdict.ipynb` from [`results/key_numbers.json`](results/key_numbers.json), logged in [`results/claims.csv`](results/claims.csv) and recomputed independently by [`verify/independent_check.py`](verify/independent_check.py).</sub>

## ✅ Hypotheses

Each hypothesis has an explicit rule, so the verdict can be checked. "Supported" means the rule is met in this data, not that a cause is proven; the rules were written during the analysis, not pre-registered.

<!-- hypotheses:start -->
| # | SQ | Hypothesis | Rule | Evidence | Verdict |
|---|---|---|---|---|---|
| H1 | SQ1 | Concentration has fallen since its 2024 peak but is still high, and it has fallen less on value than on volume | HHI below its peak and above 1,800; the top-two share fell fewer points on value than on volume, each measured from its own peak | HHI 3,905 (May 2024) → 3,211; top-two share −9.0 points on volume (from May 2024), −5.3 on value (from Feb 2025) | **Supported** |
| H2 | SQ2 | When Paytm lost share in 2024, most of it went to the two leaders, not to small apps | (a) the leaders gained more than half of Paytm's lost points (Oct–Dec 2024); (b) they gained at least their pre-shock share of the non-Paytm market, i.e. as much as their size predicts | (a) 57%; (b) size predicts 95%. Over time: Apr–Jun 2024 88%, Oct–Dec 2024 57%, Jul–Sep 2025 -1% | **Partly: most at first, but less than their size predicts, and none by Jul–Sep 2025** |
| H3 | SQ2 | New entrants' gains are real but concentrated in small payments | Navi and super.money's combined volume share rose over the last 12 months, and their value share is less than half their volume share | 4.1% → 6.5% of volume; 2.5% of value; average payment ₹483 against ₹1,281 | **Supported** |
| H4 | SQ3 | The threat of the cap did not restrain the leaders: moving the deadline left no visible change in their trend | A deferral counts as a change if its change in the top-two trend is larger than in 90% of placebo months (6-month window). No change at either deferral → no evidence of an effect; because the test can only see large changes, that verdict is Inconclusive. Results for each leader separately are reported alongside | Top two: Dec 2022 +0.15 points a month (9 of 21 placebo months as large); Dec 2024 -0.19 points a month (7 of 21 placebo months as large); smallest change that could stand out ≈ 0.37. Single leaders: PhonePe +0.35 after Dec 2022 (2 of 21); Google Pay -0.59 after the Nov 2020 announcement (0 of 21). Of 6 deferral tests (top two and each leader), 1 stands out, about what chance gives at the 10% level | **Inconclusive: no evidence of an effect, but the test can only detect large changes** |
| H5 | SQ3 | A freeze on PhonePe alone would partly feed Google Pay | Google Pay is the largest single recipient of the new business PhonePe gives up, under all three ways of splitting it | Google Pay 31–60% depending on the split (central 31%); its fall to 30% moves from Aug 2027 to Jun 2028 | **Supported** |
| H6 | SQ4 | In practice the cap binds on one firm | With no cap, one leader reaches 30% within 12 months of Sep 2026 by all three methods and the other needs more than 60 months (or never) by all three | Google Pay 10–11 months; PhonePe 139 months to never. With growth measured over 6 months, Google Pay's own-growth time is 12 months | **Supported** |
<!-- hypotheses:end -->

## 🧭 Pipeline

```mermaid
flowchart LR
    A[("NPCI files")] --> B["01 Cleaning"]
    B --> C["02 SQ1<br/>Concentration"]
    C --> D["03 SQ2<br/>Competition"]
    D --> E["04–05 SQ3<br/>Cap effect"]
    E --> F["06 SQ4<br/>Gaps and verdict"]
    F --> G[["README · claims.csv"]]
    G --> H{{"verify/<br/>independent check"}}
```

## 🧪 Methods

| SQ | Question | Method | Notebook | Output |
|---|---|---|---|---|
| – | Can the data be trusted? | Internal consistency checks; cross-checks against an independent compilation and news reports | [01](notebooks/01_data_cleaning.ipynb) | `data_checks.csv` |
| SQ1 | How concentrated, and which way is it moving? | Volume and value shares; HHI, CR2–CR4, equivalent firms; robustness on value, third-party apps only and NPCI's national total; average payment size | [02](notebooks/02_concentration.ipynb) | fig01–03, fig08, `concentration_monthly.csv`, `ticket_sizes.csv` |
| SQ2 | Can competition fix it? | Paytm shock (average shares Oct–Dec 2023 against three later windows, with a size benchmark); entrant paths; share of the last 12 months' volume growth; value against volume; 12-month mobility index | [03](notebooks/03_contestability.ipynb) | fig04–05, `paytm_shift.csv`, `entrants.csv`, `growth_share.csv`, `mobility_index.csv` |
| SQ3 | What would enforcement do? | Onboarding-freeze share path from Jan 2027 (shares carried forward from Sep 2026; per-day compound growth; frozen growth capped at the app's own growth), half-rate variant, 6/12/24-month growth windows, sensitivity grid, no-cap trend | [04](notebooks/04_cap_scenarios.ipynb) | fig06–07, `scenario_*.csv`, `no_cap_trend.csv` |
| SQ3 | Has the threat worked; where do frozen users go? | Segmented-trend tests at the Nov 2020 announcement and both deferrals, judged against placebo months with no event in their window; whole-market diversion model under three ways of splitting frozen-out demand | [05](notebooks/05_cap_effect.ipynb) | fig09–10, `event_tests.csv`, `diversion_*.csv` |
| SQ4 | Is it enough? | No-cap timing by three methods; payments per hour on the largest app; gap table; hypothesis verdicts | [06](notebooks/06_gaps_and_verdict.ipynb) | `no_cap_methods.csv`, `outage_exposure.csv`, `gaps.csv`, `hypotheses.csv`, `claims.csv` |

## 🖼️ Results

| | |
|:---:|:---:|
| [![Shares](figures/fig01_shares.png)](figures/fig01_shares.png)<br/>**SQ1 · Shares.** Monthly volume share of the three largest apps and of everyone else. | [![HHI](figures/fig02_hhi.png)](figures/fig02_hhi.png)<br/>**SQ1 · Concentration.** HHI with three robustness checks and the US guideline lines. |
| [![Volume vs value](figures/fig08_volume_vs_value.png)](figures/fig08_volume_vs_value.png)<br/>**SQ1 · Volume against value.** The top two's share by transactions and by rupees. | [![Cap bands](figures/fig03_cap_bands.png)](figures/fig03_cap_bands.png)<br/>**SQ1 · Cap tracker.** The leaders' 3-month rolling share against NPCI's alert bands. |
| [![Paytm shift](figures/fig04_paytm_shift.png)](figures/fig04_paytm_shift.png)<br/>**SQ2 · Paytm shock.** Where Paytm's lost share went after the RBI action. | [![Entrants](figures/fig05_entrants.png)](figures/fig05_entrants.png)<br/>**SQ2 · Entrants.** Share paths of Navi, super.money, BHIM and WhatsApp Pay. |
| [![Event tests](figures/fig09_event_tests.png)](figures/fig09_event_tests.png)<br/>**SQ3 · Deferrals.** The top-two trend either side of each deferral, against placebo months. | [![Cap scenarios](figures/fig06_cap_scenarios.png)](figures/fig06_cap_scenarios.png)<br/>**SQ3 · Freeze scenarios.** Central case, half-rate variant and no-cap trend. |
| [![Diversion](figures/fig10_diversion.png)](figures/fig10_diversion.png)<br/>**SQ3 · Where frozen users go.** Leaders' shares with no freeze, PhonePe frozen, both frozen. | [![Scenario grid](figures/fig07_scenario_grid.png)](figures/fig07_scenario_grid.png)<br/>**SQ3 · Sensitivity.** Months to 30% across market and existing-user growth. |

Every chart is also saved as SVG in [`figures/`](figures/), and every table behind it as CSV in [`results/`](results/). The gap table is [`results/gaps.csv`](results/gaps.csv).

## 🔁 How every number is checked twice

1. **Computed twice, by different code.** [`verify/independent_check.py`](verify/independent_check.py) rebuilds every headline number from the data **without importing `src/`** (its own shares, HHI, rolling shares, freeze loop, event regressions and diversion simulation) and fails if any result differs from `results/key_numbers.json`. It also reads PhonePe's and Google Pay's volumes straight from the raw NPCI Excel files for three months.
2. **Every claim traced.** Each number in *Key findings* is inserted from `key_numbers.json` and logged in [`results/claims.csv`](results/claims.csv); the check confirms each printed number appears in this README and matches the JSON.
3. **Tests.** `tests/` covers the metrics, the freeze formula against a month-by-month loop, the event test, the diversion model and edge cases such as a share of exactly 30%.
4. **Automatic.** [GitHub Actions](.github/workflows/verify.yml) reruns all notebooks, the independent check and the tests on every push, and fails if the rerun changes any committed result.
5. **External.** The data are cross-checked against India Dispatch's independent table and against figures printed in news reports (notebook 01).

## 🗂️ Repository structure

```text
upi-cap-analysis/
├── data/
│   ├── raw/                  NPCI files as published, plus cross-check sources (see SOURCES.md)
│   └── processed/            monthly app panel, national totals, app-name mapping
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_concentration.ipynb        SQ1
│   ├── 03_contestability.ipynb       SQ2
│   ├── 04_cap_scenarios.ipynb        SQ3
│   ├── 05_cap_effect.ipynb           SQ3
│   └── 06_gaps_and_verdict.ipynb     SQ4, hypotheses, README
├── src/
│   ├── metrics.py            shares, rolling share, HHI, CRk, mobility, payment size, share of growth
│   ├── scenarios.py          freeze maths and the market-wide diversion model
│   ├── eventstudy.py         segmented trend test with placebo months
│   └── plotting.py           shared chart style and save helper
├── verify/independent_check.py   second, independent computation of every headline number
├── figures/                  PNG (200 dpi) and SVG for every chart
├── results/                  CSV tables, key_numbers.json and claims.csv
├── tests/                    unit tests
├── .github/workflows/verify.yml
├── requirements.txt
├── LICENSE
└── README.md
```

## 🚀 Quickstart

```bash
git clone https://github.com/tyler-turnpike/upi-cap-analysis.git
cd upi-cap-analysis
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# run the notebooks 01 to 06 in order (or open them in Jupyter and use Restart & Run All)
jupyter nbconvert --to notebook --execute --inplace notebooks/0*.ipynb

python verify/independent_check.py
pytest
```

## 📚 Data and sources

- **App-wise monthly data:** [NPCI UPI ecosystem statistics](https://www.npci.org.in/product/ecosystem-statistics/upi), *UPI Applications* tables, volume (million) and value (₹ crore) per app. The latest month in the public mirror is September 2026.
- **National UPI totals:** [NPCI UPI product statistics](https://www.npci.org.in/product/upi/product-statistics).
- **The rule:** [NPCI circular OC-97, 5 Nov 2020](https://www.npci.org.in/PDF/npci/upi/circular/2020/OC-97-Guidelines-for-TPAPs-in-UPI.pdf) and the [standard operating procedure of 25 Mar 2021](https://www.npci.org.in/PDF/npci/upi/circular/2021/standard-operating-procedure-sop%E2%80%93market-share-cap-for-third-party-application-providers-tpap.pdf).
- **Policy context:** [Business Standard, 30 Nov 2026](https://www.business-standard.com/amp/industry/banking/mdr-delay-clouds-decision-on-dec-31-deadline-for-upi-market-share-cap-126113001181_1.html), on a likely third deferral while the merchant discount rate on UPI has yet to return.
- **Cross-checks:** [India Dispatch, UPI app market share](https://data.indiadispatch.com/payments/upi-app-market-share) (CC BY 4.0) and figures printed by news outlets, listed with links in `data/raw/external_checks.csv`.

NPCI's website blocks automated downloads, so the raw files come from public mirrors of the same NPCI tables. Where each file came from, and the problems found in it, are listed in [`data/raw/SOURCES.md`](data/raw/SOURCES.md); every check and its result is in [`results/data_checks.csv`](results/data_checks.csv).

## ⚠️ Limitations

- **Shares as reported.** Shares divide by the total of NPCI's listed apps, the base NPCI uses for app shares. The cap refers to total UPI volume, which differs slightly; with NPCI's national total as the base, HHI differs by at most about 170 points either way (higher in 45 of 76 months).
- **Payer-side volume.** NPCI counts a payment for the app that starts it, so apps strong on the receiving or merchant side look smaller than they are.
- **No user counts.** NPCI publishes transactions, not users, so "new users" in the scenarios are inferred from volume growth.
- **Names and types.** App names are merged by rule, and an app counts as a bank app if its name says so; the full mapping is in `data/processed/app_names.csv`.
- **The scenarios are illustrative.** Existing-user growth is assumed (half the market rate), not observed, and drives the result: the sensitivity grid runs from 14 months to never. Growth rates are held constant, users do not react, and how frozen-out demand is shared is an assumption (three splits are shown).
- **The event tests are weak.** There are only 76 months, so after excluding every event only 21 placebo months remain, all from Jul 2021–Jun 2022 and Aug 2025–Apr 2026, and only changes above roughly 0.4 points a month could stand out. In Dec 2024 the deferral and the lifting of WhatsApp Pay's onboarding limit fell on the same day. "No evidence of an effect" is not proof of none.
- **Descriptive, not causal.** The Paytm comparison and the share-of-growth figures show net changes, not where individual users went.
- **No price data.** UPI carries no merchant discount rate for almost all payments, so market power cannot be measured through prices, and apps' payment revenue is outside this data.

## 📄 License

Code and text are released under the [MIT License](LICENSE). NPCI data remain subject to NPCI's terms; the national-totals file and India Dispatch table keep their own licences (see `data/raw/SOURCES.md`).

**Author:** Aryan Singh Rathore (Enrolment No. 23410009)
