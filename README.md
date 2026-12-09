# 📊 Market Data Analytics

> Turning market prices into clear risk and return insights — the core task of a Quantitative Analyst (Sales).

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-dashboard-3F4F75?logo=plotly&logoColor=white)
![yfinance](https://img.shields.io/badge/yfinance-market%20data-blueviolet)
![tests](https://github.com/mariatejedorg/market-data-analytics/actions/workflows/tests.yml/badge.svg)

---

## What it does

Downloads ~3 years of daily historical prices for a 10-asset basket via `yfinance`, computes return, volatility and drawdown metrics per asset and the full correlation matrix between them, and presents it all in an **interactive dashboard** alongside static charts.

## Dashboard preview

| Normalized performance | Correlation matrix | Return vs. volatility |
|---|---|---|
| ![Normalized prices](outputs/precios_normalizados.png) | ![Correlations](outputs/heatmap_correlaciones.png) | ![Risk-return](outputs/riesgo_rentabilidad.png) |

The full interactive version — with tooltips, zoom and KPI cards — is in [`outputs/dashboard.html`](outputs/dashboard.html): just double-click to open it, no server required.

## Assets analyzed

| Asset | Ticker | Type |
|---|---|---|
| IBEX 35 | `^IBEX` | Index |
| S&P 500 | `^GSPC` | Index |
| Banco Santander | `SAN.MC` | Stock |
| Inditex | `ITX.MC` | Stock |
| Iberdrola | `IBE.MC` | Stock |
| Repsol | `REP.MC` | Stock |
| ASML | `ASML.AS` | Stock |
| SAP | `SAP.DE` | Stock |
| LVMH | `MC.PA` | Stock |
| Airbus | `AIR.PA` | Stock |

## Project structure

```
market-data-analytics/
├── README.md
├── requirements.txt
├── data/               <- cached downloaded prices (prices.csv)
├── notebooks/          <- Jupyter exploration
├── src/
│   ├── data.py          <- price download & caching (yfinance)
│   ├── metrics.py        <- return, volatility, drawdown, correlation
│   ├── visualize.py       <- static charts (matplotlib/seaborn) -> outputs/*.png
│   ├── dashboard.py        <- interactive dashboard (Plotly) -> outputs/dashboard.html
│   └── main.py              <- orchestrates the whole pipeline
└── outputs/            <- generated charts and dashboard
```

## How to run it

```bash
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

On completion, the console prints the summary table and the correlation matrix, and the following are generated in `outputs/`:
- `precios_normalizados.png`, `heatmap_correlaciones.png`, `riesgo_rentabilidad.png` — static charts (for a LinkedIn post)
- `dashboard.html` — self-contained interactive dashboard

Downloaded prices are cached in `data/prices.csv` so the API isn't hit on every run; delete it to force a fresh download.

### A note on SSL certificates
If `yfinance` fails with a `CERTIFICATE_VERIFY_FAILED`-style error, it's usually caused by an antivirus that inspects HTTPS traffic (e.g. Norton). `src/data.py` automatically detects a custom certificate bundle at `.certs/cacert.pem` (not version-controlled, machine-specific) and uses it if present; otherwise it falls back to standard verification.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

They check every metric against a case that can be worked out by hand (log returns, CAGR, annualised volatility, maximum drawdown, correlation), the price-cache rules (fresh cache, stale cache, failed download) and that the charts and the dashboard are produced. The tests run offline on synthetic data: they never download anything and never write into `outputs/` or `data/`.

## Metrics computed

| Metric | Formula / definition |
|---|---|
| Daily log return | `log(P_t / P_t-1)` |
| Annualized return (CAGR) | `(P_final / P_initial)^(1/years) - 1` |
| Annualized volatility | `std. dev. of daily returns × √252` |
| Maximum drawdown | largest percentage decline from a historical peak to a subsequent trough |
| Correlation | Pearson correlation between daily returns, pairwise across assets |

## Correction (December 2026)

`metrics.annualized_return` measured the period as `len(series) / 252` years, but N daily observations contain only N − 1 daily returns, so the elapsed time was overstated by one session and every annualized return came out slightly low (exactly one year of +10% growth gave 9.96%). It now uses `(len(series) − 1) / 252`, and the test that pinned the bug passes as a normal test. On the same cached data (to 25 September 2026) the annualized returns move by 0.02 to 0.06 points (IBEX 35 +27.22% → +27.26%); nothing in the findings below changes.

## Key findings
_(over the last ~3 years of data, as of the run date)_

- **Banco Santander** had the best risk-adjusted return of the period: +56% annualized with volatility (29%) comparable to other IBEX names, and a contained maximum drawdown (-21%) versus similar banking/industrial peers.
- The indices (**IBEX 35** and **S&P 500**), as expected, showed the lowest volatility of the whole basket (15% and 14.8%) thanks to internal diversification — confirming why holding an index reduces risk relative to a single stock.
- **LVMH** was the only asset with a negative annualized return (-15%) and the largest drawdown in the basket (-48%), reflecting the cooling of the European luxury sector over the period.
- The correlation between **Banco Santander and the IBEX 35** is very high (0.85) — expected given its index weight — while **Repsol** moves almost independently from the rest of the basket (correlations near 0), which would make it a good diversification candidate within a portfolio of these assets.

## Concepts to be able to explain in an interview

- Logarithmic vs. simple returns, and why log returns are additive over time.
- Why volatility is annualized with `√252` (the variance of independent returns scales linearly with time).
- What a correlation matrix measures and why it matters for portfolio diversification.
