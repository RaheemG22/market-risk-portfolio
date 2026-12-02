"""Checks on the P&L maths using small made-up numbers (no real data)."""

import pandas as pd
import pytest

from src.data import align_yields, clean_prices
from src.portfolio import build_pnl, fixed_income_pnl, linear_pnl

DATES = pd.date_range("2024-03-03", periods=4, freq="D")


def test_linear_pnl_is_notional_times_return():
    prices = pd.DataFrame({"USD/EGP": [30.0, 45.0, 45.0, 49.5]}, index=DATES)
    pnl = linear_pnl(prices, {"USD/EGP": 100.0})
    # a 50% jump in USD/EGP on a 100 EGP long USD position -> +50
    assert pnl["USD/EGP"].iloc[1] == pytest.approx(50.0)
    assert pnl["USD/EGP"].iloc[3] == pytest.approx(10.0)


def test_rising_yields_lose_money():
    yields = pd.DataFrame({"tbill_91d": [25.0, 27.0]}, index=DATES[:2])
    pos = {"bill": {"yield_col": "tbill_91d", "notional": 1_000_000, "mod_duration": 0.25}}
    pnl = fixed_income_pnl(yields, pos)
    # +200bp x 0.25 duration x 1m = -5,000
    assert pnl["bill"].iloc[1] == pytest.approx(-5_000)


def test_clean_prices_fills_short_gaps_only():
    prices = pd.DataFrame({"A": [1.0, None, 3.0, 4.0]}, index=DATES)
    assert clean_prices(prices, max_gap_days=1)["A"].tolist() == [1.0, 1.0, 3.0, 4.0]
    long_gap = pd.DataFrame({"A": [1.0, None, None, 4.0]}, index=DATES)
    assert len(clean_prices(long_gap, max_gap_days=1)) == 3  # the uncovered day is dropped


def test_auction_yields_carry_forward():
    yields = pd.DataFrame({"tbill_91d": [25.0]}, index=[DATES[0]])
    assert align_yields(yields, DATES)["tbill_91d"].tolist() == [25.0] * 4


def test_total_column_sums_positions():
    prices = pd.DataFrame({"USD/EGP": [30.0, 33.0, 33.0, 30.0], "CIB": [80.0, 80.0, 88.0, 88.0]}, index=DATES)
    pnl = build_pnl(prices)
    assert (pnl["TOTAL"] == pnl.drop(columns="TOTAL").sum(axis=1)).all()
