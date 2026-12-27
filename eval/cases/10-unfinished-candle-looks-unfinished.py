"""Today and this week are still running, so their candle must not look like a final result."""
from chart import read_candles, render_svg

INPUT = "the mock series on 2026-12-24, all three modes"
EXPECTED = "only the last candle is see-through"
CRITICAL = False

def run():
    answers = {}
    for mode, count in (("year", 52), ("month", 24), ("daily", 180)):
        see_through = ["fill-opacity" in bar for bar in read_candles(render_svg(mode=mode))]
        answers[f"{mode}: {count} candles drawn (is {len(see_through)})"] = len(see_through) == count
        answers[f"{mode}: only the last candle is see-through"] = see_through == [False] * (count-1) + [True]
    return answers
