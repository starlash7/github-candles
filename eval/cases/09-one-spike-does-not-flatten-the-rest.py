"""One huge week must not press the rest of the year onto the floor."""
import math
from chart import make_days, read_candles, render_svg

INPUT = "365 days of about 7 a day, with 130 a day in the last 4 days (weeks of about 50, then 520)"
EXPECTED = "an ordinary week closes at least 20% up the chart, and heights follow the square root exactly"
CRITICAL = False

def run():
    answers = {}
    days = make_days(lambda i: 130 if i > 360 else 6 + i % 3)
    for mode in ("year", "month", "daily"):
        svg = render_svg(days, mode=mode)
        bars = read_candles(svg)
        if not bars:
            answers[f"{mode}: candles found"] = False
            continue
        floor = max(b["y"] + b["height"] for b in read_candles(render_svg(make_days(0), mode=mode)))
        peak = min(b["y"] for b in bars)
        ordinary = floor - bars[len(bars)//2]["y"]
        answers[f"{mode}: an ordinary candle is at least 20% as high as the spike"] = ordinary >= .2 * (floor - peak)
        answers[f"{mode}: the scale is named in the chart"] = "√ scale" in svg
    counts = {363: 25, 364: 100}
    bars = read_candles(render_svg(make_days(lambda i: counts.get(i, 0)), mode="month"))
    if len(bars) > 1:
        floor = max(b["y"] + b["height"] for b in bars[:-2]) - 2  # a flat candle is drawn 2 units tall
        answers["100 is drawn twice as high as 25"] = math.isclose((floor - bars[-1]["y"]) / (floor - bars[-2]["y"]), 2, abs_tol=.05)
    return answers
