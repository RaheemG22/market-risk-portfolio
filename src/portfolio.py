"""Turn market data into daily P&L per position: the input for every VaR method."""

import pandas as pd

from src import config


def linear_pnl(prices, positions=config.LINEAR_POSITIONS):
    """FX and equity P&L: notional x simple daily return."""
    held = {name: amt for name, amt in positions.items() if name in prices}
    returns = prices[list(held)].pct_change()
    return returns * pd.Series(held)


def fixed_income_pnl(yields, positions=config.FIXED_INCOME_POSITIONS):
    """Bond/T-bill P&L from yield moves: -mod. duration x notional x change in yield.

    Yields come in percent, so we divide by 100 to get decimals.
    """
    pnl = {}
    for name, pos in positions.items():
        if pos["yield_col"] not in yields:
            continue
        dy = yields[pos["yield_col"]].diff() / 100
        pnl[name] = -pos["mod_duration"] * pos["notional"] * dy
    return pd.DataFrame(pnl, index=yields.index)


def build_pnl(prices, yields=None):
    """Daily P&L for every position, in EGP, with a TOTAL column."""
    pnl = linear_pnl(prices)
    if yields is not None:
        from src.data import align_yields

        pnl = pnl.join(fixed_income_pnl(align_yields(yields, prices.index)))
    pnl = pnl.dropna(how="any")
    pnl["TOTAL"] = pnl.sum(axis=1)
    return pnl
