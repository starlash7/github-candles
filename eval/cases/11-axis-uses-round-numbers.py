"""268 / 536 / 804 is hard to read. 50 / 200 / 500 is not."""
import re
from browser import measure_charts
from chart import make_charts, make_days, render_svg

INPUT = "every chart of case 05 plus peaks of 1, 3, 40 and 20,000 a day, at 328 and 920 px wide"
EXPECTED = "every axis number is 0 or 1, 2, 5 times a power of ten; at least two heights are labelled, counting the last-price tag"
CRITICAL = False

def is_round(text):
    return re.fullmatch(r"0|[125]0*K?", text.replace(",", "")) is not None

def run():
    charts, answers = make_charts(), {}
    for peak in (1, 3, 40, 20000):
        charts[f"month-peak-{peak}"] = render_svg(make_days(lambda i: peak if i == 350 else peak // 2), mode="month")
    for width in (328, 920):
        for name, chart in measure_charts(charts, width).items():
            axis = chart["axis"]
            answers[f"{name} at {width}: round numbers only {axis}"] = all(map(is_round, axis))
            if "no-activity" not in name:
                answers[f"{name} at {width}: a number besides the tag {axis}"] = len(axis) >= 1
            answers[f"{name} at {width}: nothing under the tag {chart['bad'] or ''}"] = not chart["bad"]
    return answers
