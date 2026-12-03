<div align="center">

# Is a 30% Cap Enough to Break UPI's Duopoly?

**What 76 months of NPCI data (June 2020 to September 2026) say about India's UPI market-share cap**

[![Verify](https://github.com/tyler-turnpike/upi-cap-analysis/actions/workflows/verify.yml/badge.svg)](.github/workflows/verify.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)

</div>

![Monthly share of UPI payments for PhonePe, Google Pay, Paytm and all other apps](figures/fig01_shares.png)

## In short

- **The problem.** Two apps, PhonePe and Google Pay, handle almost four in five UPI payments.
- **The rule.** In 2020 NPCI, which runs UPI, said no third-party app may handle more than 30% of UPI payments. Apps above 30% must stop signing up new users. The deadline has been pushed back twice and is now **31 December 2026**.
- **Our question.** *Can this 30% cap break the duopoly, and what else is needed if it cannot?*
- **Our answer.** **Not on its own.** Competition is slowly working, the cap has had no visible effect so far, enforcing it would mainly hit one company and partly help the other, and it leaves important problems untouched.

## The four sub-questions

| | Question | Short answer |
|---|---|---|
| **SQ1** | Is there a duopoly problem worth fixing? | Yes |
| **SQ2** | Can competition fix it on its own? | Partly, and slowly |
| **SQ3** | Does the cap work, now or if enforced? | No sign so far; slow if enforced |
| **SQ4** | Is the cap enough? | No |

## What we found

<!-- findings:start -->
**SQ1 · Is there a duopoly problem? Yes.**

- **PhonePe and Google Pay handle 77.8% of UPI payments** (45.6% and 32.2% in Sep 2026). Both have been above the 30% cap in every one of the 74 months measured.
- **Concentration is falling, but slowly, and less when measured in rupees.** The HHI is 3,211, down from 3,905 in May 2024 but still far above the 1,800 'highly concentrated' line. Since their peaks the top two lost 9.0 points of share by number of payments, but only 5.3 by rupee value; they still handle 81.4% of the money.

**SQ2 · Can competition fix it on its own? Partly, and slowly.**

- **The leaders grabbed Paytm's lost share first, then gave it back.** After RBI's action on Paytm, the two leaders had picked up 88% of it within months, 57% after a year and none by mid-2025 (-1%), always less than the 95% their size would predict.
- **New apps are growing, but with small payments.** Navi and super.money rose from 4.1% to 6.5% of payments in a year, but carry only 2.5% of the money: their average payment is ₹483 against ₹1,281 for the leaders.

**SQ3 · Does the cap work? No sign so far; slow if enforced.**

- **Delaying the deadline twice changed nothing we can detect.** After the Dec 2022 and Dec 2024 delays the leaders' combined trend moved no more than in an ordinary month (+0.15 and -0.19 points a month). The test can only spot changes above 0.37 points a month, so this means "no evidence", not "proof of no effect" (details in H4).
- **If enforced, a freeze would be slow for PhonePe and would partly help Google Pay.** Stopping PhonePe's new users from Jan 2027 brings it to 30% in about 47 months (Nov 2030), assuming existing users grow at half the market rate (anywhere from 14 months to never under other assumptions). About 31% of the business PhonePe turns away would go to Google Pay (39–60% under other assumptions). Under the rule as written, Google Pay is itself frozen until it reaches 30% (Aug 2027); after that, PhonePe's turned-away business keeps it at 28–30% until Dec 2030, instead of falling to 24%.

**SQ4 · Is the cap enough? No.**

- **The cap really bites on only one company.** Even with no cap, Google Pay falls to 30% on its own within about 10–11 months (12 on the last 6 months' growth); PhonePe would take at least 139 months, or never.
- **It only indirectly lowers outage risk.** PhonePe processes about 15.1 million payments an hour. Capping it at 30% would cut that by 34%, but two apps at 30% would still carry 19.9 million an hour (an argument from the numbers, not a measured effect).

**Verdict**

- **The 30% cap is not enough on its own.** It would bind on one company, partly shift business to the other (in the model), take years to work, and does not directly address value concentration, shallow entry or outage risk. The gap table ([`results/gaps.csv`](results/gaps.csv)) lists what else is needed.
<!-- findings:end -->

<sub>Every number above is filled in by code from [`results/key_numbers.json`](results/key_numbers.json), and every one is checked a second time by independent code (see [How the numbers are checked](#-how-the-numbers-are-checked)).</sub>

## Key charts

| | |
|:---:|:---:|
| [![Concentration](figures/fig02_hhi.png)](figures/fig02_hhi.png)<br/>**SQ1 · How concentrated the market is (HHI)** | [![Volume vs value](figures/fig08_volume_vs_value.png)](figures/fig08_volume_vs_value.png)<br/>**SQ1 · Share of payments vs share of money** |
| [![Paytm shift](figures/fig04_paytm_shift.png)](figures/fig04_paytm_shift.png)<br/>**SQ2 · Where Paytm's lost share went** | [![Event tests](figures/fig09_event_tests.png)](figures/fig09_event_tests.png)<br/>**SQ3 · Did the deadline delays change anything?** |
| [![Cap scenarios](figures/fig06_cap_scenarios.png)](figures/fig06_cap_scenarios.png)<br/>**SQ3 · How fast a freeze would work** | [![Real rule](figures/fig11_real_rule.png)](figures/fig11_real_rule.png)<br/>**SQ3 · The rule as written: what a freeze does to both leaders** |

All eleven charts are in [`figures/`](figures/) (PNG and SVG), and every table behind them is in [`results/`](results/).

## Words used here

- **Volume / value:** number of payments / rupees paid. The cap counts volume.
- **Share:** an app's part of all payments made through the apps NPCI lists each month.
- **3-month rolling share:** share over the last three months. This is how NPCI judges the cap.
- **HHI:** a standard measure of how concentrated a market is, from near 0 (many small firms) to 10,000 (one firm). Above 1,800 counts as "highly concentrated".
- **Freeze:** an app above 30% must stop adding new users; its existing users can keep paying.
- **Placebo months:** ordinary months used as a yardstick. If a deadline delay changed the trend no more than ordinary months do, we cannot say it had an effect.

## 🔁 How the numbers are checked

1. **Computed twice.** [`verify/independent_check.py`](verify/independent_check.py) works out every headline number again with separate code (it does not reuse the project's functions) and fails if anything differs. It also reads PhonePe's and Google Pay's figures straight from the raw NPCI files.
2. **Every number in the findings is traced** to its source in [`results/claims.csv`](results/claims.csv).
3. **Reviewed independently.** A separate reviewer recomputed every finding and challenged the methods; all of its points were fixed.
4. **Automatic.** [GitHub Actions](.github/workflows/verify.yml) reruns everything on each change and fails if any result moves.

## How to run it

```bash
git clone https://github.com/tyler-turnpike/upi-cap-analysis.git
cd upi-cap-analysis
pip install -r requirements.txt                                        # Python 3.11+
jupyter nbconvert --to notebook --execute --inplace notebooks/0*.ipynb  # run notebooks 01 to 06
python verify/independent_check.py                                      # the second, independent check
pytest                                                                  # unit tests
```

## ⚠️ Limits to keep in mind

- **Shares use NPCI's listed apps as the base.** The cap uses total UPI volume, which differs by under 3%.
- **No user counts.** NPCI publishes payments, not users, so "new users" in the freeze scenarios are inferred from growth.
- **The freeze scenarios are illustrative.** They assume existing users grow at half the market rate; other assumptions give anything from 14 months to never.
- **The deadline-delay test is weak.** With only 76 months it can only spot large changes, so "no evidence of an effect" is not proof of none.
- **Descriptive, not causal.** The data show net changes in share, not where individual users went.
- **No price data.** UPI is free for almost all payments, so market power cannot be measured through prices.

<details>
<summary><b>Hypotheses and their verdicts</b></summary>

Each hypothesis has an explicit rule, so the verdict can be checked. "Supported" means the rule is met in this data, not that a cause is proven; the rules were written during the analysis, not pre-registered.

<!-- hypotheses:start -->
| # | SQ | Hypothesis | Rule | Evidence | Verdict |
|---|---|---|---|---|---|
| H1 | SQ1 | Concentration has fallen since its 2024 peak but is still high, and it has fallen less on value than on volume | HHI below its peak and above 1,800; the top-two share fell fewer points on value than on volume, each measured from its own peak | HHI 3,905 (May 2024) → 3,211; top-two share −9.0 points on volume (from May 2024), −5.3 on value (from Feb 2025) | **Supported** |
| H2 | SQ2 | When Paytm lost share in 2024, most of it went to the two leaders, not to small apps | (a) the leaders gained more than half of Paytm's lost points (Oct–Dec 2024); (b) they gained at least their pre-shock share of the non-Paytm market, i.e. as much as their size predicts | (a) 57%; (b) size predicts 95%. Over time: Apr–Jun 2024 88%, Oct–Dec 2024 57%, Jul–Sep 2025 -1% | **Partly: most at first, but less than their size predicts, and none by Jul–Sep 2025** |
| H3 | SQ2 | New entrants' gains are real but concentrated in small payments | Navi and super.money's combined volume share rose over the last 12 months, and their value share is less than half their volume share | 4.1% → 6.5% of volume; 2.5% of value; average payment ₹483 against ₹1,281 | **Supported** |
| H4 | SQ3 | The threat of the cap did not restrain the leaders: moving the deadline left no visible change in their trend | A deferral counts as a change if its change in the top-two trend is larger than in 90% of placebo months (6-month window). No change at either deferral → no evidence of an effect; because the test can only see large changes, that verdict is Inconclusive. Results for each leader separately are reported alongside | Top two: Dec 2022 +0.15 points a month (9 of 21 placebo months as large); Dec 2024 -0.19 points a month (7 of 21 placebo months as large); smallest change that could stand out ≈ 0.37. Single leaders: PhonePe +0.35 after Dec 2022 (2 of 21); Google Pay -0.59 after the Nov 2020 announcement (0 of 21). Of 6 deferral tests (top two and each leader), 1 stands out, about what chance gives at the 10% level | **Inconclusive: no evidence of an effect, but the test can only detect large changes** |
| H5 | SQ3 | A freeze on PhonePe alone would partly feed Google Pay | Google Pay is the largest single recipient of the new business PhonePe gives up, under all three ways of splitting it | Google Pay 31–60% depending on the split (central 31%). Under the rule as written (any app above 30% frozen), Google Pay stays at 28–30% until PhonePe reaches 30% (Dec 2030), instead of 24% with no freeze | **Supported** |
| H6 | SQ4 | In practice the cap binds on one firm | With no cap, one leader reaches 30% within 12 months of Sep 2026 by all three methods and the other needs more than 60 months (or never) by all three | Google Pay 10–11 months; PhonePe 139 months to never. With growth measured over 6 months, Google Pay's own-growth time is 12 months | **Supported** |
<!-- hypotheses:end -->

</details>

<details>
<summary><b>Methods, notebook by notebook</b></summary>

| SQ | Notebook | What it does | Main outputs |
|---|---|---|---|
| – | [01 Data cleaning](notebooks/01_data_cleaning.ipynb) | Reads NPCI's 76 monthly files, merges 344 app spellings into one name per app, fixes known file errors, and cross-checks against an independent table (112 of 112 match) and news reports (41 of 41 match) | `data/processed/`, `data_checks.csv` |
| SQ1 | [02 Concentration](notebooks/02_concentration.ipynb) | Shares by volume and value; HHI and top-two share, with three robustness checks; 3-month rolling share against NPCI's alert bands; average payment size | fig01–03, fig08 |
| SQ2 | [03 Competition](notebooks/03_contestability.ipynb) | Paytm shock (shares before vs three later windows, with a size benchmark); new entrants; share of the last 12 months' growth; 12-month mobility index | fig04–05 |
| SQ3 | [04 Freeze scenarios](notebooks/04_cap_scenarios.ipynb) | Share path under a freeze from Jan 2027 (formula and month-by-month loop must agree); growth measured per day; 6/12/24-month growth windows; sensitivity grid; no-cap trend | fig06–07 |
| SQ3 | [05 Cap effect](notebooks/05_cap_effect.ipynb) | Trend-break tests at the 2020 announcement and both deadline delays, against placebo months with no event; whole-market model of where turned-away business goes, under three assumptions, and under the rule as written (any app above 30% frozen, checked monthly) | fig09–11 |
| SQ4 | [06 Gaps and verdict](notebooks/06_gaps_and_verdict.ipynb) | Whether the cap binds on one firm (three methods); payments per hour on the largest app; gap table; hypothesis verdicts; writes this README's findings | `gaps.csv`, `claims.csv` |

More detail on the limits: the event test has 21 placebo months (Jul 2021–Jun 2022 and Aug 2025–Apr 2026) and can only detect changes above about 0.4 points a month; in Dec 2024 the deadline delay and the lifting of WhatsApp Pay's user limit happened on the same day. With NPCI's national total as the base, HHI differs by at most about 170 points either way. NPCI counts a payment for the app that starts it, so apps strong on the receiving side look smaller.

</details>

<details>
<summary><b>Repository layout</b></summary>

```text
data/raw/              NPCI files as published, plus cross-check sources (see SOURCES.md)
data/processed/        clean monthly panel, national totals, app-name mapping
notebooks/01–06        the analysis, in order
src/                   shared code: metrics, scenarios, event test, chart style
verify/                the independent second computation
results/               every table (CSV), key_numbers.json, claims.csv
figures/               every chart (PNG and SVG)
tests/                 unit tests
```

</details>

## 📚 Sources

- **Data:** [NPCI UPI ecosystem statistics](https://www.npci.org.in/product/ecosystem-statistics/upi) (app-wise monthly volume and value) and [NPCI UPI product statistics](https://www.npci.org.in/product/upi/product-statistics) (national totals). NPCI blocks automated downloads, so the files come from public mirrors of the same tables; see [`data/raw/SOURCES.md`](data/raw/SOURCES.md).
- **The rule:** [NPCI circular OC-97, 5 Nov 2020](https://www.npci.org.in/PDF/npci/upi/circular/2020/OC-97-Guidelines-for-TPAPs-in-UPI.pdf) and the [standard operating procedure of 25 Mar 2021](https://www.npci.org.in/PDF/npci/upi/circular/2021/standard-operating-procedure-sop%E2%80%93market-share-cap-for-third-party-application-providers-tpap.pdf).
- **Policy context:** [Business Standard, 30 Nov 2026](https://www.business-standard.com/amp/industry/banking/mdr-delay-clouds-decision-on-dec-31-deadline-for-upi-market-share-cap-126113001181_1.html) on a likely third delay.
- **Cross-checks:** [India Dispatch, UPI app market share](https://data.indiadispatch.com/payments/upi-app-market-share) (CC BY 4.0) and news reports listed in `data/raw/external_checks.csv`.

## 📄 License

Code and text: [MIT License](LICENSE). NPCI data remain subject to NPCI's terms; the national-totals file and the India Dispatch table keep their own licences (see `data/raw/SOURCES.md`).

**Author:** Aryan Singh Rathore (Enrolment No. 23410009)
