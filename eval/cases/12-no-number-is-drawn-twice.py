"""In year and month mode the volume equals the price, and high/low repeat open/close."""
import re
from chart import read_candles, render_svg

INPUT = "the mock series on 2026-12-24, all three modes"
EXPECTED = "volume bars only in daily mode, where they are a different number; no O/H/L/C readout"
CRITICAL = False

def run():
    svgs = {mode: render_svg(mode=mode) for mode in ("year", "month", "daily")}
    answers = {f"{mode}: no volume bars": "candles" in svgs[mode] and not read_candles(svgs[mode], "volume") for mode in ("year", "month")}
    answers["daily: 180 volume bars"] = len(read_candles(svgs["daily"], "volume")) == 180
    for mode, svg in svgs.items():
        answers[f"{mode}: no O/H/L/C readout"] = not re.search(r">[OHLC]</tspan>", svg)
    return answers
