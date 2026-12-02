"""Download, cache and clean the public market data."""

import warnings

import pandas as pd

from src import config


YAHOO_CHART_URL = "https://query2.finance.yahoo.com/v8/finance/chart/{ticker}"


def parse_yahoo_chart(payload, exchange_tz="Africa/Cairo"):
    """Turn Yahoo's raw chart JSON into a daily close series (dividend/split adjusted).

    Why not yfinance for EGX stocks: Egypt restarted summer time on 28 Apr 2023,
    so local midnight that day never existed. Yahoo stamps EGX daily bars at
    local midnight, and yfinance crashes trying to build that time
    (NonExistentTimeError). Here we read the raw UTC timestamps and *convert*
    them to Cairo time, which never fails, then keep just the date.
    """
    result = payload["chart"]["result"][0]
    timestamps = result.get("timestamp") or []
    indicators = result["indicators"]
    closes = (indicators.get("adjclose") or [{}])[0].get("adjclose") or indicators["quote"][0]["close"]

    dates = (
        pd.to_datetime(timestamps, unit="s", utc=True)
        .tz_convert(exchange_tz)
        .tz_localize(None)
        .normalize()
    )
    series = pd.Series(closes, index=dates, dtype=float)
    return series[~series.index.duplicated(keep="last")].dropna()


def fetch_yahoo_chart(ticker, start=config.START_DATE):
    """Download one ticker's daily history straight from Yahoo's chart endpoint."""
    import requests

    params = {
        "period1": int(pd.Timestamp(start, tz="UTC").timestamp()),
        "period2": int(pd.Timestamp.now(tz="UTC").timestamp()),
        "interval": "1d",
        "events": "div,split",
        "includeAdjustedClose": "true",
    }
    resp = requests.get(
        YAHOO_CHART_URL.format(ticker=ticker),
        params=params,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30,
    )
    resp.raise_for_status()
    return parse_yahoo_chart(resp.json())


def _to_naive_dates(index):
    """Plain calendar dates with no timezone, so FX and EGX rows line up."""
    index = pd.DatetimeIndex(index)
    if index.tz is not None:
        index = index.tz_localize(None)
    return index.normalize()


def download_prices(start=config.START_DATE, refresh=False):
    """Daily close prices from Yahoo Finance, cached to data/raw/prices.csv.

    FX goes through yfinance. EGX stocks (.CA) go through the raw chart
    endpoint because of the Cairo summer-time bug (see parse_yahoo_chart).
    """
    cache = config.RAW_DIR / "prices.csv"
    if cache.exists() and not refresh:
        return pd.read_csv(cache, index_col=0, parse_dates=True)

    import yfinance as yf  # imported here so the rest works without it

    egx = [t for t in config.MARKET_TICKERS if t.endswith(".CA")]
    others = [t for t in config.MARKET_TICKERS if t not in egx]

    raw = yf.download(others, start=start, auto_adjust=True, progress=False)
    prices = raw["Close"].rename(columns=config.MARKET_TICKERS)
    prices.index = _to_naive_dates(prices.index)

    for ticker in egx:
        name = config.MARKET_TICKERS[ticker]
        try:
            prices = prices.join(fetch_yahoo_chart(ticker, start).rename(name), how="outer")
        except Exception as err:  # one bad ticker shouldn't kill the whole run
            warnings.warn(f"{ticker} ({name}) failed: {err}")

    missing = [name for name in config.MARKET_TICKERS.values() if name not in prices or prices[name].dropna().empty]
    if missing:
        warnings.warn(f"No data returned for: {missing}. Check the tickers in config.py.")
        prices = prices.drop(columns=missing, errors="ignore")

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
