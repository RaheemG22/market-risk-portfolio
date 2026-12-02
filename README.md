# Market Risk Portfolio

VaR, Expected Shortfall and EGP stress testing on an Egyptian treasury portfolio, built in Python.

> **The question this project answers:** how much could this portfolio lose tomorrow, and is it within its limits?

## The portfolio

An illustrative treasury book like one an Egyptian bank might hold. Positions are invented. Prices come from public market data.

| Asset class | Instruments |
|---|---|
| Fixed income | EGP Treasury bills and government bonds |
| FX | USD/EGP, EUR/EGP |
| Equities | EGX30 constituents |

## What it covers

| Step | Method | Status |
|---|---|---|
| 1 | Data pipeline and portfolio construction | 🔧 Code done, real data pending |
| 2 | Historical VaR (1-day, 99%) | ⏳ Planned |
| 3 | Parametric and Monte Carlo VaR, Expected Shortfall | ⏳ Planned |
| 4 | Backtesting with the Basel traffic-light test | ⏳ Planned |
| 5 | Stress testing: 2016 float, March 2022, 2024 devaluation | ⏳ Planned |
| 6 | Limit monitoring dashboard and risk memo | ⏳ Planned |

## Key results

_Coming soon._

## Repository layout

```
data/        raw and processed market data (raw files not committed)
src/         reusable Python modules: data loading, VaR, backtesting, stress tests
notebooks/   step-by-step analysis notebooks
reports/     charts, dashboard and the final risk memo
```

## How to run

```bash
pip install -r requirements.txt
python -m src.build_dataset      # downloads prices, builds the portfolio, saves daily P&L
python -m pytest tests           # checks the P&L maths
```

**T-bill yields:** there's no free API for these, so copy CBE auction results (91-day and 364-day average accepted yields) into `data/raw/egp_tbill_yields.csv`, using the format in `data/templates/`. Without the file, the pipeline still runs on FX and equities only.

## Data notes and limits

- FX and EGX equity prices come from Yahoo Finance. Some EGX tickers have gaps, and the pipeline warns if one returns nothing.
- FX trades Mon–Fri and the EGX trades Sun–Thu. Prices are carried forward over short gaps only, so long data holes stay visible.
- T-bill yields come from auctions, not daily trading, so fixed-income P&L falls on auction days. Real desks use daily secondary-market curves.
- Fixed-income P&L uses a duration approximation: −modified duration × notional × Δyield.

## Disclaimer

Built for learning and portfolio purposes. It uses **public data only**. It contains no confidential, proprietary or client information from any employer. Positions are hypothetical and nothing here is investment advice.
