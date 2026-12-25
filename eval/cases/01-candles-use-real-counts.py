"""Data honesty: every candle value comes from a real contribution count."""
from chart import load_chart

INPUT = "15 days of hand-written counts, Mon 2026-12-07 to Mon 2026-12-21"
EXPECTED = "open = previous price, close = current price, high/low = max/min of the two"
CRITICAL = True

COUNTS = [1, 2, 3, 4, 5, 0, 0,  2, 0, 0, 0, 0, 0, 7,  4]
DAYS = [(f"2026-12-{7+i:02d}", c) for i, c in enumerate(COUNTS)]

def ohlcv(candles):
    return [tuple(c[k] for k in "ohlcv") for c in candles]

def run():
    chart = load_chart()
    week = chart.weekly_candles(DAYS)
    day = chart.daily_candles(DAYS, "2026-12-19")
    roll = chart.rolling_candles(DAYS, "2026-12-19")
    return {
        "weekly candles match the hand-worked answer":
            ohlcv(week) == [(15, 15, 15, 15, 15), (15, 15, 9, 9, 9), (9, 9, 4, 4, 4)],
        "month candles match the hand-worked answer":
            ohlcv(day) == [(0, 0, 0, 0, 0), (0, 7, 0, 7, 7), (7, 7, 4, 4, 4)],
        "daily candles (trailing 7-day total) match the hand-worked answer":
            ohlcv(roll) == [(2, 2, 2, 2, 0), (2, 9, 2, 9, 7), (9, 11, 9, 11, 4)],
        "no candle has a wick beyond its open and close":
            all(c["h"] == max(c["o"], c["c"]) and c["l"] == min(c["o"], c["c"]) for c in week + day + roll),
    }
