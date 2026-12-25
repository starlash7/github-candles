"""Charts stay readable in a real browser, also with extreme accounts."""
import base64, concurrent.futures
from browser import find_chrome, measure_charts, take_screenshot
from chart import ROOT, make_charts

INPUT = "all modes x (normal, no activity, very busy, long names), plus the 1st and 31st of a month"
EXPECTED = "no text leaves the chart or covers other text; screenshots at 360, 390 and 1280 px in out/eval/"
CRITICAL = False

WIDTHS = (360, 390, 1280)
SHOTS = ROOT / "out" / "eval"
BROKEN = ('<svg width="920" height="430" viewBox="0 0 920 430" xmlns="http://www.w3.org/2000/svg">'
          '<text x="20" y="34">first header</text><text x="30" y="34">second header</text>'
          '<text x="900" y="200">leaves the chart</text></svg>')

def make_readme_page(charts, width):
    """Three charts as <img width="100%">, the way the README embeds them, in a column `width` px wide."""
    images = "".join('<p><img width="100%" src="data:image/svg+xml;base64,'
                     + base64.b64encode(charts[f"{m}-normal"].encode()).decode() + '"></p>' for m in ("year", "month", "daily"))
    return f'<body style="margin:0;background:#fff"><div style="width:{width}px;padding:16px;box-sizing:border-box">{images}</div>'

def run():
    find_chrome()
    charts = make_charts()
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        measured = pool.submit(measure_charts, {**charts, "broken": BROKEN}, 920)
        shots = {w: pool.submit(take_screenshot, make_readme_page(charts, w), w, round((w-32)*430/920+20)*3+20,
                                SHOTS / f"readme-{w}.png") for w in WIDTHS}
        found = measured.result()
        answers = {f"screenshot at {w} px saved": shot.result() for w, shot in shots.items()}
    answers["the check itself catches a deliberately broken chart"] = len(found.pop("broken")["bad"]) == 2
    answers["every chart was measured"] = set(found) == set(charts)
    for name, chart in found.items():
        answers[f"{name}: text fits {chart['bad'] or ''}"] = not chart["bad"]
    return answers
