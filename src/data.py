"""Download, cache and clean the public market data."""

import warnings

import pandas as pd

from src import config


def download_prices(start=config.START_DATE, refresh=False):
    """Daily close prices from Yahoo Finance, cached to data/raw/prices.csv."""
    cache = config.RAW_DIR / "prices.csv"
    if cache.exists() and not refresh:
        return pd.read_csv(cache, index_col=0, parse_dates=True)

    import yfinance as yf  # imported here so the rest works without it

    raw = yf.download(list(config.MARKET_TICKERS), start=start, auto_adjust=True, progress=False)
    prices = raw["Close"].rename(columns=config.MARKET_TICKERS)

    missing = [name for name in prices if prices[name].dropna().empty]
    if missing:
        warnings.warn(f"No data returned for: {missing}. Check the tickers in config.py.")
        prices = prices.drop(columns=missing)

    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    prices.to_csv(cache)
    return prices


def load_tbill_yields(path=config.TBILL_FILE):
    """T-bill yields in percent (e.g. 27.5), filled in by hand from CBE auction results.

    Returns None if the file isn't there yet, so the pipeline can still run.
    """
    if not path.exists():
        warnings.warn(f"{path.name} not found: fixed income is skipped. See data/templates/.")
        return None
    yields = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    return yields


def clean_prices(prices, max_gap_days=5):
    """Line up FX (traded Mon-Fri) and EGX stocks (traded Sun-Thu) on one calendar.

    Carry the last price forward over short gaps only, so long data holes
    stay visible instead of being hidden as fake zero-return days.
    """
    prices = prices.sort_index()
    prices = prices[~prices.index.duplicated(keep="last")]
    prices = prices.ffill(limit=max_gap_days)
    return prices.dropna(how="any")


def align_yields(yields, index, max_gap_days=40):
    """Put auction yields (weekly or less often) onto the daily price calendar.

    Between auctions the last known yield is carried forward, so most days show
    no yield change and the P&L falls on auction days. That's the honest
    limit of auction-based data, and the README notes it.
    """
    return yields.reindex(yields.index.union(index)).ffill(limit=max_gap_days).reindex(index)
