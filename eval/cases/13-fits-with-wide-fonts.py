"""Linux draws the text wider than a Mac. PR 10 passed on a Mac and overlapped on Linux."""
import concurrent.futures
from browser import measure_charts
from chart import make_charts

INPUT = "every chart of case 05 in Verdana (Mac, Windows) or DejaVu Sans (Linux), at 328 and 920 px wide"
EXPECTED = "nothing overlaps or is cut off"
CRITICAL = False

def run():
    charts, answers = make_charts(), {}
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        found = pool.map(lambda w: measure_charts(charts, w, "Verdana, 'DejaVu Sans'"), (328, 920))
    for width, measured in zip((328, 920), found):
        for name, chart in measured.items():
            answers[f"{name} at {width}: text fits {chart['bad'] or ''}"] = not chart["bad"]
    return answers
