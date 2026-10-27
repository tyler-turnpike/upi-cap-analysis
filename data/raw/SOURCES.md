# Raw data and where it comes from

Nothing in this folder is edited. `notebooks/01_data_cleaning.ipynb` reads these files and writes `data/processed/`.

| File | What it is | Source | Licence |
|---|---|---|---|
| `npci_app_wise/upi_apps_YYYY-MM.xlsx` | NPCI monthly "UPI Apps" tables, Jun 2020 to Sep 2026 (76 files): volume (million) and value (₹ crore) per app | [NPCI UPI ecosystem statistics](https://www.npci.org.in/product/ecosystem-statistics/upi), as mirrored in [koushikxy/upi-payments-dashboard](https://github.com/koushikxy/upi-payments-dashboard) (commit `fb58076`) | NPCI public statistics |
| `npci_upi_national_monthly.csv` | NPCI national UPI totals per month (all UPI, not only listed apps) | [NPCI UPI product statistics](https://www.npci.org.in/product/upi/product-statistics), as compiled in [DevashishK-cloud/upi-npci-analysis](https://github.com/DevashishK-cloud/upi-npci-analysis) (commit `3761336`) | MIT, see `LICENSE-national-totals.txt` |
| `indiadispatch_upi_app_market_share.csv` | Independent compilation of NPCI app data for Mar 2026 and Sep 2026, used only as a cross-check | [India Dispatch, UPI app market share](https://data.indiadispatch.com/payments/upi-app-market-share) | CC BY 4.0 |
| `external_checks.csv` | Figures published in news reports, copied as printed, used only as a cross-check | Links in the file | Quoted for verification |

## Known issues in the NPCI files (all handled and reported in notebook 01)

- **Mar, May and Jun 2026** were typed in by the mirror's author from the table on NPCI's website, because NPCI's download links were broken. They are checked against the India Dispatch table (Mar 2026), Outlook Business (May 2026) and the national totals.
- **Three file titles name the wrong month** (Dec 2020 and Apr 2025 files say "Dec'24", Jan 2021 says "Jan 24"). Their numbers match NPCI's national totals and news reports for the month in the file name, so only the titles are wrong.
- **Jul and Aug 2025:** the "On-us" columns hold a copy of May 2025's totals. The Total columns leave them out and on-us is zero in every nearby month, so totals are correct.
- **Aug 2025** lists "Others" twice; the second row is an exact copy of Jul 2025's "Others" row.
- **Jan to Mar 2022:** PhonePe and Google Pay value is printed as `########`.
