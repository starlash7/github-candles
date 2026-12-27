"""Bigger text on a phone must not cost the numbers people look for."""
import concurrent.futures
from browser import measure_charts
from chart import render_svg

INPUT = "the mock series on 2026-12-24 at 328 px and at 920 px wide"
EXPECTED = "both show name, timeframe, scale, price, change, total and dates; each shows only its own text"
CRITICAL = True

WANT = {
    "year": ("octocat", "Weekly · 52 weeks", "√ scale", "18", "-14 (-43.8%)", "1,580", "Jan", "Dec"),
    "month": ("octocat", "Daily · December 2026", "√ scale", "18", "+18 (NEW)", "124", "1", "20"),
    "daily": ("octocat", "7-day total · 180 days", "√ scale", "18", "+16 (+800.0%)", "941", "Vol 18", "Aug", "Dec"),
}
TOTAL = {"year": "1,580", "month": "124", "daily": "941"}

def run():
    charts = {mode: render_svg(mode=mode) for mode in WANT}
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        phone, desktop = pool.map(lambda w: measure_charts(charts, w), (328, 920))
    answers = {}
    for mode, wanted in WANT.items():
        for screen, found in (("phone", phone[mode]), ("desktop", desktop[mode])):
            joined = " | ".join(found["texts"])
            for text in wanted: answers[f"{mode}: {screen} shows {text}"] = text in joined
            answers[f"{mode}: {screen} shows the total once, so the other layer is hidden"] = joined.count(TOTAL[mode]) == 1
        answers[f"{mode}: phone hides the small desktop text"] = phone[mode]["smallest"] >= 8
    return answers
