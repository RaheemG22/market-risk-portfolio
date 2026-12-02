"""Portfolio and data settings. Every position is hypothetical, and all amounts are in EGP."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

START_DATE = "2015-01-01"  # covers the 2016 float, the 2022 shock and the 2024 devaluation

# Yahoo Finance tickers -> readable names
MARKET_TICKERS = {
    "EGP=X": "USD/EGP",      # EGP per 1 USD
    "EUREGP=X": "EUR/EGP",   # EGP per 1 EUR
    "COMI.CA": "CIB",
    "HRHO.CA": "EFG Holding",
    "TMGH.CA": "Talaat Moustafa",
    "EAST.CA": "Eastern Company",
    "ABUK.CA": "Abu Qir Fertilizers",
    "SWDY.CA": "Elsewedy Electric",
}

# Linear positions: P&L = notional x daily return.
# FX notionals are the EGP value of a long foreign-currency position.
LINEAR_POSITIONS = {
    "USD/EGP": 400_000_000,
    "EUR/EGP": 100_000_000,
    "CIB": 60_000_000,
    "EFG Holding": 25_000_000,
    "Talaat Moustafa": 25_000_000,
    "Eastern Company": 20_000_000,
    "Abu Qir Fertilizers": 20_000_000,
    "Elsewedy Electric": 20_000_000,
}

# Fixed income: P&L approx = -modified duration x notional x change in yield (decimal).
# The yield column names must match the T-bill CSV (see data/templates/).
FIXED_INCOME_POSITIONS = {
    "EGP T-bill 91d": {"yield_col": "tbill_91d", "notional": 800_000_000, "mod_duration": 0.23},
    "EGP T-bill 364d": {"yield_col": "tbill_364d", "notional": 600_000_000, "mod_duration": 0.85},
}

TBILL_FILE = RAW_DIR / "egp_tbill_yields.csv"
