"""On a phone the chart is about a third of its full size, so its text must grow."""
from browser import measure_charts
from chart import make_charts

INPUT = "every chart of case 05, 328 px wide (a 360 px screen with 16 px margins)"
EXPECTED = "all visible text is at least 8 px tall, and nothing overlaps or is cut off"
CRITICAL = False

MIN_PX = 8

def run():
    answers = {}
    for name, chart in measure_charts(make_charts(), 328).items():
        answers[f"{name}: smallest text is at least {MIN_PX} px (is {chart['smallest']})"] = chart["smallest"] >= MIN_PX
        answers[f"{name}: text fits {chart['bad'] or ''}"] = not chart["bad"]
    return answers
