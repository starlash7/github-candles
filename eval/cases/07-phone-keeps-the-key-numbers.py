"""Bigger text on a phone must not cost the numbers people look for."""
import concurrent.futures
from browser import measure_charts
from chart import render_svg

INPUT = "the mock series on 2026-12-24 at 328 px and at 920 px wide"
EXPECTED = "a phone shows name, timeframe, price, change, total, volume, axis; a desktop shows no phone text"
CRITICAL = True

WANT = {
    "year": ("OCTOCAT", "1W · LAST 52W", "18", "-14 (-43.8%)", "52W 1,580", "VOL 18", "JAN", "DEC"),
    "month": ("OCTOCAT", "DEC 2026", "18", "+18", "MTD 124", "VOL 18", "01", "20"),
    "daily": ("OCTOCAT", "7D TOTAL", "18", "+16 (+800.0%)", "180D 941", "VOL 18", "AUG", "DEC"),
}
DESKTOP_TEXTS = {"year": 23, "month": 16, "daily": 15}  # visible texts, counted before the phone layout existed

def run():
    charts = {mode: render_svg(mode=mode) for mode in WANT}
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        phone, desktop = pool.map(lambda w: measure_charts(charts, w), (328, 920))
    answers = {}
    for mode, wanted in WANT.items():
        joined = " | ".join(phone[mode]["texts"])
        for text in wanted: answers[f"{mode}: phone shows {text}"] = text in joined
        answers[f"{mode}: phone hides the small desktop text"] = phone[mode]["smallest"] >= 8
        shown = len(desktop[mode]["texts"])
        answers[f"{mode}: desktop shows its {DESKTOP_TEXTS[mode]} texts and no more (is {shown})"] = shown == DESKTOP_TEXTS[mode]
    return answers
