"""Checks on reading Yahoo's raw chart data, especially around Egypt's 2023 clock change."""

import pandas as pd

from src.data import parse_yahoo_chart


def _payload(timestamps, closes, adjclose=None):
    indicators = {"quote": [{"close": closes}]}
    if adjclose is not None:
        indicators["adjclose"] = [{"adjclose": adjclose}]
    return {"chart": {"result": [{"timestamp": timestamps, "indicators": indicators}]}}


def _utc(s):
    return int(pd.Timestamp(s, tz="UTC").timestamp())


def test_cairo_dst_day_does_not_crash_and_dates_are_right():
    # Local midnight in Cairo is 22:00 UTC in winter and 21:00 UTC in summer.
    # 28 Apr 2023 is the day the clocks jumped; yfinance crashes on it.
    stamps = [
        _utc("2023-04-26 22:00"),  # 27 Apr 00:00 Cairo (winter time)
        _utc("2023-04-27 22:00"),  # 28 Apr 01:00 Cairo: midnight didn't exist
        _utc("2023-04-29 21:00"),  # 30 Apr 00:00 Cairo (summer time)
    ]
    s = parse_yahoo_chart(_payload(stamps, [10.0, 11.0, 12.0]))
    assert list(s.index) == list(pd.to_datetime(["2023-04-27", "2023-04-28", "2023-04-30"]))
    assert s.tolist() == [10.0, 11.0, 12.0]


def test_prefers_adjusted_close_and_drops_gaps():
    stamps = [_utc("2024-01-01 22:00"), _utc("2024-01-02 22:00")]
    s = parse_yahoo_chart(_payload(stamps, [10.0, 11.0], adjclose=[9.5, None]))
    assert s.tolist() == [9.5]  # adjusted price used, empty day removed
