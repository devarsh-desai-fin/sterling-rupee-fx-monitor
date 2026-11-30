# 💷 GBP/INR Macro-Finance Dashboard

**Author:** Devarsh Desai · Christ University — CIA 1A: AI Assisted Financial Modelling

An interactive Streamlit dashboard analysing the sterling–rupee exchange rate through three
international-finance lenses:

1. **Purchasing power parity** — relative-PPP fair value for INR/GBP with an adjustable anchor year
   and fair-value band, plus a valuation-gap signal.
2. **Carry trade & interest parity** — India–UK rate gap vs realised rupee depreciation, an unhedged
   carry equity curve (borrow GBP, lend INR) and rolling 12m carry edge, as an ex-post test of
   uncovered interest parity.
3. **International Fisher effect** — OLS of the nominal rate gap on the inflation gap with
   Newey–West (HAC, 12 lags) standard errors, testing β = 1.

## Data

All series are pulled from FRED (see `build_data.py`), monthly, Jan 1999 → latest:

| Series | FRED code | Use |
| --- | --- | --- |
| INR per USD | EXINUS | spot cross |
| USD per GBP | EXUSUK | spot cross |
| India CPI (2015=100) | INDCPIALLMINMEI | PPP / Fisher |
| UK CPI (2015=100) | GBRCPIALLMINMEI | PPP / Fisher |
| India call money rate | IRSTCI01INM156N | short-rate gap |
| Bank of England rate | IRSTCI01GBM156N | short-rate gap |
| India 10y yield | INDIRLTLT01STM | long-rate gap |
| UK 10y yield | IRLTLT01GBM156N | long-rate gap |

`INR per GBP = EXINUS × EXUSUK`. YoY CPI inflation proxies expected inflation.

## Files

- `app.py` — Streamlit dashboard (dark theme)
- `analysis.py` — PPP / carry / Fisher computations
- `build_data.py` — re-download and rebuild `gbp_inr_dataset.csv` from FRED
- `gbp_inr_dataset.csv` — compiled monthly dataset

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
