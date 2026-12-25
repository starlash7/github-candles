"""Charts stay readable in a real browser, also with extreme accounts."""
import base64, concurrent.futures
from browser import find_chrome, read_json, take_screenshot
from chart import ROOT, make_days, render_svg

INPUT = "all modes x (normal, no activity, very busy, 39-character name), plus the 1st of a month"
EXPECTED = "no text leaves the chart or covers other text; screenshots at 360, 390 and 1280 px in out/eval/"
CRITICAL = False

MODES = ("year", "month", "daily")
WIDTHS = (360, 390, 1280)
SHOTS = ROOT / "out" / "eval"
LONGEST_NAME = "wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww"  # GitHub allows 39 characters

# Text over the watermark and axis numbers under the last-price tag are part of the design,
# so only the header, the month/day labels and the tag's own number are compared.
MEASURE = """<pre id="result"></pre><script>
const hit = (a, b) => a.x < b.x + b.width - .5 && b.x < a.x + a.width - .5 && a.y < b.y + b.height - .5 && b.y < a.y + a.height - .5;
const out = {};
for (const svg of document.querySelectorAll('svg')) {
  const bad = [], box = svg.viewBox.baseVal, items = [];
  for (const t of svg.querySelectorAll('text')) {
    if (t.getAttribute('opacity')) continue;
    const b = t.getBBox(), y = +t.getAttribute('y'), name = t.textContent.trim();
    if (b.x < 0 || b.y < 0 || b.x + b.width > box.width || b.y + b.height > box.height) bad.push('outside: ' + name);
    const row = y < 82 ? 'header' : y > box.height - 20 ? 'labels' : null;
    if (row) items.push({row, name, b});
  }
  items.forEach((p, i) => items.slice(i + 1).forEach(q => {
    if (p.row === q.row && hit(p.b, q.b)) bad.push(p.name + ' <> ' + q.name);
  }));
  const tag = [...svg.querySelectorAll('rect')].find(r => r.getAttribute('rx') === '5');
  if (tag) {
    const text = tag.nextElementSibling;
    if (text.getBBox().width > tag.getBBox().width) bad.push('wider than its tag: ' + text.textContent);
  }
  out[svg.parentNode.id] = bad;
}
document.getElementById('result').textContent = JSON.stringify(out);
</script>"""

BROKEN = ('<svg width="920" height="430" viewBox="0 0 920 430" xmlns="http://www.w3.org/2000/svg">'
          '<text x="20" y="34">first header</text><text x="30" y="34">second header</text>'
          '<text x="900" y="200">leaves the chart</text></svg>')

def make_charts():
    charts = {}
    for mode in MODES:
        charts[f"{mode}-normal"] = render_svg(mode=mode)
        charts[f"{mode}-no-activity"] = render_svg(make_days(0), mode=mode)
        charts[f"{mode}-very-busy"] = render_svg(make_days(lambda i: 900 + i % 7 * 90), mode=mode)
        charts[f"{mode}-longest-name"] = render_svg(mode=mode, user=LONGEST_NAME)
        charts[f"{mode}-long-name-very-busy"] = render_svg(make_days(lambda i: 900 + i % 7 * 90), mode=mode, user="the-quick-brown-fox-jumps-over")
    charts["month-first-day"] = render_svg(make_days(3, last="2026-12-01"), mode="month", today="2026-12-01")
    return charts

def make_readme_page(charts, width):
    """Three charts as <img width="100%">, the way the README embeds them, in a column `width` px wide."""
    images = "".join('<p><img width="100%" src="data:image/svg+xml;base64,'
                     + base64.b64encode(charts[f"{m}-normal"].encode()).decode() + '"></p>' for m in MODES)
    return f'<body style="margin:0;background:#fff"><div style="width:{width}px;padding:16px;box-sizing:border-box">{images}</div>'

def run():
    find_chrome()
    charts = make_charts()
    page = "".join(f'<div id="{name}">{svg}</div>' for name, svg in {**charts, "broken": BROKEN}.items()) + MEASURE
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        measured = pool.submit(read_json, page)
        shots = {w: pool.submit(take_screenshot, make_readme_page(charts, w), w, round((w-32)*430/920+20)*3+20,
                                SHOTS / f"readme-{w}.png") for w in WIDTHS}
        found = measured.result()
        answers = {f"screenshot at {w} px saved": shot.result() for w, shot in shots.items()}
    answers["the check itself catches a deliberately broken chart"] = len(found.pop("broken")) == 2
    answers["every chart was measured"] = set(found) == set(charts)
    for name, bad in found.items():
        answers[f"{name}: text fits" + (f" ({'; '.join(bad)})" if bad else "")] = not bad
    return answers
