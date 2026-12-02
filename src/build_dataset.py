"""Step 1: pull the data, build the portfolio, save daily P&L.

Run from the repo root:
    python -m src.build_dataset            # use cached prices if present
    python -m src.build_dataset --refresh  # download again
"""

import sys

from src import config
from src.data import clean_prices, download_prices, load_tbill_yields
from src.portfolio import build_pnl


def main(refresh=False):
    prices = clean_prices(download_prices(refresh=refresh))
    yields = load_tbill_yields()
    pnl = build_pnl(prices, yields)

    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    prices.to_csv(config.PROCESSED_DIR / "prices_clean.csv")
    pnl.to_csv(config.PROCESSED_DIR / "daily_pnl.csv")

    print(f"Prices: {prices.index.min():%Y-%m-%d} to {prices.index.max():%Y-%m-%d}, {len(prices)} days")
    print(f"Positions: {[c for c in pnl.columns if c != 'TOTAL']}")
    print(f"Worst day: {pnl['TOTAL'].idxmin():%Y-%m-%d}  EGP {pnl['TOTAL'].min():,.0f}")
    print(f"Best day:  {pnl['TOTAL'].idxmax():%Y-%m-%d}  EGP {pnl['TOTAL'].max():,.0f}")


if __name__ == "__main__":
    main(refresh="--refresh" in sys.argv)
