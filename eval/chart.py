"""Load generate_chart.py with a fixed date so every eval run sees the same input."""
import datetime, importlib.util, pathlib, re, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parent.parent

class NotRun(Exception):
    """Raised by a case that cannot run here, e.g. no browser. Never counts as a pass."""

def load_chart(today="2026-12-24", mode="year", user="octocat", token=""):
    spec = importlib.util.spec_from_file_location("generate_chart", ROOT / "generate_chart.py")
    chart = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chart)

    class FixedDate(datetime.date):
        @classmethod
        def today(cls): return cls.fromisoformat(today)

    chart.datetime = types.SimpleNamespace(date=FixedDate, timedelta=datetime.timedelta)
    chart.MODE, chart.GH_USER, chart.GH_TOKEN = mode, user, token
    return chart

def render_svg(days=None, **options):
    """Run the real main() and return the SVG text. `days` replaces the mock series."""
    chart = load_chart(**options)
    if days is not None: chart.mock_days = lambda: days
    with tempfile.TemporaryDirectory() as tmp:
        chart.OUT = f"{tmp}/chart.svg"
        chart.main()
        return pathlib.Path(chart.OUT).read_text()

def read_candles(svg, group="candles"):
    """The bars in <g id="candles"> or <g id="volume">, left to right, as attribute dicts of numbers and text."""
    found = re.search(rf'<g id="{group}">(.*?)</g>', svg, re.S)
    if not found: return []
    number = lambda v: float(v) if re.fullmatch(r"-?[\d.]+", v) else v
    return [{k: number(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', bar)} for bar in re.findall(r"<rect[^>]*>", found[1])]

def make_days(count, last="2026-12-24", length=365):
    """`count` is a number, or a function of the day index."""
    end = datetime.date.fromisoformat(last)
    return [((end - datetime.timedelta(days=length-1-i)).isoformat(),
             count(i) if callable(count) else count) for i in range(length)]

LONGEST_NAME = "w" * 39  # GitHub allows 39 characters

def make_charts():
    """Every mode with ordinary and extreme accounts, as {name: svg}."""
    charts, busy = {}, make_days(lambda i: 900 + i % 7 * 90)
    for mode in ("year", "month", "daily"):
        charts[f"{mode}-normal"] = render_svg(mode=mode)
        charts[f"{mode}-no-activity"] = render_svg(make_days(0), mode=mode)
        charts[f"{mode}-very-busy"] = render_svg(busy, mode=mode)
        charts[f"{mode}-longest-name"] = render_svg(mode=mode, user=LONGEST_NAME)
        charts[f"{mode}-long-name-very-busy"] = render_svg(busy, mode=mode, user="the-quick-brown-fox-jumps-over")
    charts["month-first-day"] = render_svg(make_days(3, last="2026-12-01"), mode="month", today="2026-12-01")
    charts["month-31-days"] = render_svg(make_days(lambda i: i % 12, last="2026-12-31"), mode="month", today="2026-12-31")
    return charts
