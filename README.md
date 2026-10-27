<div align="center">

# Preventing monopoly in India's UPI app layer

**Evaluating NPCI's 30% market-share cap with NPCI's own monthly app-wise data**

[![Python 3.11](https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/jupyter-notebooks-F37626?logo=jupyter&logoColor=white)](notebooks/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)
[![Status: research](https://img.shields.io/badge/status-research-7957d5)](#-limitations)

</div>

![Monthly share of UPI transaction volume for PhonePe, Google Pay, Paytm and all other apps](figures/fig01_shares.png)

## 🔎 Key findings

<!-- findings:start -->
- **Two apps carry 77.8% of UPI payments.** In Sep 2026 PhonePe handled 45.6% and Google Pay 32.2% of listed-app volume. On NPCI's 3-month rolling measure both are above the 30% cap (45.9% and 32.4%), as they have been in all 74 months tracked.
- **Highly concentrated, though less than at the peak.** HHI is 3,211, the same as 3.1 equal-sized apps, down from 3,905 in May 2024 and far above the 1,800 'highly concentrated' line; it stays above that line on value (3,468), on third-party apps only (3,414) and with NPCI's national total as the base (3,176).
- **The Paytm shock mostly fed the leaders.** Paytm's average share fell from 13.1% (Oct–Dec 2023) to 7.0% (Oct–Dec 2024). PhonePe and Google Pay gained 3.5 of the 6.1 points (57%), Navi 1.1.
- **Entry works, slowly.** Navi reached 1% 14 months after its first month in the data and now holds 4.8%; super.money took 11 months and holds 1.7%. Together they picked up 69% of the 9.0 points the top two lost since May 2024. WhatsApp Pay is at 0.8% although its onboarding limit was lifted in Dec 2024.
- **A freeze would bind on PhonePe, hardly on Google Pay.** With the market growing 2.23% a month and existing users 1.11%, a freeze from Jan 2027 brings PhonePe to 30% in 39 months (Mar 2030) and Google Pay in 7 (Jul 2027). But Google Pay's own growth is already 1.06% a month, so it reaches 30% in about 7 months with no cap at all; at its current growth PhonePe would need 312 months. A straight-line trend of the last 24 months tells the same story: Google Pay around Jul 2027, PhonePe around Apr 2038.
<!-- findings:end -->

<sub>Every number above is written by `notebooks/04_cap_scenarios.ipynb` from [`results/key_numbers.json`](results/key_numbers.json).</sub>

## ❓ Research question

> **Is NPCI's 30% market-share cap an effective and proportionate way to prevent monopoly in UPI's app layer?**

- In **November 2020**, NPCI's circular OC-97 capped every third-party UPI app at 30% of UPI transaction volume (on a 3-month rolling basis); a procedure of **25 March 2021** added alert bands and an onboarding freeze for apps above the cap.
- Apps already above the cap were given until December 2022. The deadline was then **pushed back twice**, first to December 2024 and then to December 2026.
- The cap now falls due on **31 December 2026**. Bank apps are exempt.

## ✅ Hypotheses from the project brief

<!-- hypotheses:start -->
| # | Hypothesis | Rule | Evidence | Verdict |
|---|---|---|---|---|
| H1 | Concentration has fallen since mid-2024 but the market is still highly concentrated | HHI now below its peak and above 1,800 | HHI 3,905 in May 2024, 3,211 in Sep 2026 | **Supported** |
| H2 | When Paytm lost share in 2024, most of it went to the two leaders, not to small apps | PhonePe and Google Pay gained more than half of Paytm's lost points | Paytm −6.1 points; leaders +3.5 (57%) | **Supported** |
| H3 | New entrants with an existing user base (Navi, super.money) did more to reduce concentration than the threat of the cap | Navi and super.money gained more than half of the points the top two lost since their peak | Top two −9.0 points since May 2024; Navi and super.money +6.2 (69%) | **Consistent (descriptive only: the threat of the cap cannot be measured in this data)** |
| H4 | An onboarding freeze would cut the leaders' growth slowly, because existing users are protected | Central scenario takes more than 12 months to reach 30% | PhonePe 39 months; Google Pay 7 months | **Partly: slow for PhonePe, fast for Google Pay** |
<!-- hypotheses:end -->

## 🧭 Pipeline

```mermaid
flowchart LR
    A[("NPCI monthly<br/>app-wise files")] --> B["01 · Cleaning<br/>names, fixes, data checks"]
    B --> C[("Monthly panel<br/>data/processed")]
    C --> D["02 · 03 · Metrics<br/>shares, HHI, CR2–CR4,<br/>cap bands, Paytm shock, entrants"]
    D --> E["04 · Scenarios<br/>onboarding freeze,<br/>sensitivity grid, trend"]
    D --> F[["figures/ · results/"]]
    E --> F
    F --> G["key_numbers.json<br/>→ this README"]
```

## 🧪 Methods

| Question | Method | Notebook | Output |
|---|---|---|---|
| Can the data be trusted? | Internal consistency checks; cross-checks against an independent compilation and news reports | [01](notebooks/01_data_cleaning.ipynb) | `data_checks.csv` |
| How concentrated is the app layer, and which way is it moving? | Volume and value shares; HHI, CR2–CR4 and equivalent firms; robustness on value, third-party apps only and NPCI's national total | [02](notebooks/02_concentration.ipynb) | fig01, fig02, `concentration_monthly.csv` |
| Where do the leaders stand against the cap? | 3-month rolling share against the SOP alert bands; months in each band | [02](notebooks/02_concentration.ipynb) | fig03, `cap_band_months.csv` |
| Is the market contestable? | Paytm shock: average shares Oct–Dec 2023 against Oct–Dec 2024 | [03](notebooks/03_contestability.ipynb) | fig04, `paytm_shift.csv` |
| Can new apps grow? | Entrant share paths, months to 1% share, yearly share mobility index | [03](notebooks/03_contestability.ipynb) | fig05, `entrants.csv`, `mobility_index.csv` |
| What would enforcing the cap do? | Onboarding-freeze share path, half-rate onboarding variant, sensitivity grid, no-cap linear trend | [04](notebooks/04_cap_scenarios.ipynb) | fig06, fig07, `scenario_*.csv`, `no_cap_trend.csv` |

## 🖼️ Results

| | |
|:---:|:---:|
| [![Shares](figures/fig01_shares.png)](figures/fig01_shares.png)<br/>**Shares.** Monthly volume share of the three largest apps and of everyone else. | [![HHI](figures/fig02_hhi.png)](figures/fig02_hhi.png)<br/>**Concentration.** HHI with three robustness checks and the US guideline lines. |
| [![Cap bands](figures/fig03_cap_bands.png)](figures/fig03_cap_bands.png)<br/>**Cap tracker.** The leaders' 3-month rolling share against NPCI's alert bands. | [![Paytm shift](figures/fig04_paytm_shift.png)](figures/fig04_paytm_shift.png)<br/>**Paytm shock.** Where Paytm's lost share went after the RBI action. |
| [![Entrants](figures/fig05_entrants.png)](figures/fig05_entrants.png)<br/>**Entrants.** Share paths of Navi, super.money, BHIM and WhatsApp Pay. | [![Cap scenarios](figures/fig06_cap_scenarios.png)](figures/fig06_cap_scenarios.png)<br/>**Freeze scenarios.** Central case, half-rate variant and no-cap trend. |
| [![Scenario grid](figures/fig07_scenario_grid.png)](figures/fig07_scenario_grid.png)<br/>**Sensitivity.** Months to 30% across market and existing-user growth. | |

Every chart is also saved as SVG in [`figures/`](figures/), and every table behind it as CSV in [`results/`](results/).

## 🗂️ Repository structure

```text
upi-cap-analysis/
├── data/
│   ├── raw/                  NPCI files as published, plus cross-check sources (see SOURCES.md)
│   └── processed/            monthly app panel, national totals, app-name mapping
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_concentration.ipynb
│   ├── 03_contestability.ipynb
│   └── 04_cap_scenarios.ipynb
├── src/
│   ├── metrics.py            shares, rolling share, HHI, CR2/CR3/CR4, equivalent firms, mobility
│   ├── scenarios.py          cap projection maths
│   └── plotting.py           shared chart style and save helper
├── figures/                  PNG (200 dpi) and SVG for every chart
├── results/                  CSV tables and key_numbers.json
├── tests/test_metrics.py     small sanity tests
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

# run the notebooks 01 to 04 in order (or open them in Jupyter and use Restart & Run All)
jupyter nbconvert --to notebook --execute --inplace notebooks/0*.ipynb

pytest
```

## 📚 Data and sources

- **App-wise monthly data:** [NPCI UPI ecosystem statistics](https://www.npci.org.in/product/ecosystem-statistics/upi), *UPI Applications* tables, volume (million) and value (₹ crore) per app.
- **National UPI totals:** [NPCI UPI product statistics](https://www.npci.org.in/product/upi/product-statistics).
- **The rule:** [NPCI circular OC-97, 5 Nov 2020](https://www.npci.org.in/PDF/npci/upi/circular/2020/OC-97-Guidelines-for-TPAPs-in-UPI.pdf) and the [standard operating procedure of 25 Mar 2021](https://www.npci.org.in/PDF/npci/upi/circular/2021/standard-operating-procedure-sop%E2%80%93market-share-cap-for-third-party-application-providers-tpap.pdf).
- **Cross-checks:** [India Dispatch, UPI app market share](https://data.indiadispatch.com/payments/upi-app-market-share) (CC BY 4.0) and figures printed by news outlets, listed with links in `data/raw/external_checks.csv`.

NPCI's website blocks automated downloads, so the raw files come from public mirrors of the same NPCI tables. Where each file came from, and the problems found in it, are listed in [`data/raw/SOURCES.md`](data/raw/SOURCES.md); every check and its result is in [`results/data_checks.csv`](results/data_checks.csv).

## ⚠️ Limitations

- **Shares as reported.** Shares divide by the total of NPCI's listed apps, the base NPCI uses for app shares. The cap refers to total UPI volume, which differs slightly; the robustness check with NPCI's national total gives a slightly lower HHI.
- **Payer-side volume.** NPCI counts a payment for the app that starts it, so apps strong on the receiving or merchant side look smaller than they are.
- **Names and types.** App names are merged by rule, and an app counts as a bank app if its name says so; the full mapping is in `data/processed/app_names.csv`.
- **The scenarios are illustrative.** Existing-user growth is assumed, not observed; growth rates are held constant; users do not react (for example by moving to another app); and the formula uses a monthly share while NPCI judges a 3-month average.
- **Descriptive, not causal.** The Paytm comparison shows net share changes, not where individual users went, and no result here estimates what caused a change.
- **No price data.** UPI was free for users and almost all merchants until October 2026, so market power cannot be measured through prices.

## 📄 License

Code and text are released under the [MIT License](LICENSE). NPCI data remain subject to NPCI's terms; the national-totals file and India Dispatch table keep their own licences (see `data/raw/SOURCES.md`).

**Author:** Aryan Singh Rathore (Enrolment No. 23410009)
