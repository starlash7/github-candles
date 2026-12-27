"""Open pages in a real headless Chrome. Stdlib only."""
import html as html_text, json, os, pathlib, re, shutil, subprocess, tempfile
from chart import NotRun

NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
         "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

def find_chrome():
    for name in (os.environ.get("CHROME_PATH", ""), *NAMES):
        if name and shutil.which(name): return shutil.which(name)
    raise NotRun("Chrome not found. Install it or set CHROME_PATH")

def open_page(html, *flags):
    """Load the HTML in a fresh profile and return what Chrome prints."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = pathlib.Path(tmp, "page.html")
        page.write_text(html)
        cmd = [find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--disable-background-networking", f"--user-data-dir={tmp}/profile", *flags, page.as_uri()]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=45, check=True).stdout

def read_json(html):
    """Return the JSON that the page's script puts in <pre id="result">."""
    found = re.search(r'<pre id="result">(.*?)</pre>', open_page(html, "--dump-dom"), re.S)
    return json.loads(html_text.unescape(found[1]))

def take_screenshot(html, width, height, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    open_page(html, f"--window-size={width},{height}", f"--screenshot={path}")
    return path.exists() and path.stat().st_size > 5000

# Each chart sits in an iframe as wide as the image would be, so its media queries see that width.
# Compared: the header, the month/day labels, and the last-price tag against its own number and all other text.
MEASURE = """<pre id="result"></pre><script>
const hit = (a, b) => a.x < b.x + b.width - .5 && b.x < a.x + a.width - .5 && a.y < b.y + b.height - .5 && b.y < a.y + a.height - .5;
onload = () => {
  const out = {};
  for (const frame of document.querySelectorAll('iframe')) {
    const doc = frame.contentDocument, svg = doc.querySelector('svg'), box = svg.viewBox.baseVal;
    const shown = e => e.getClientRects().length > 0;
    const bad = [], items = [], texts = [], scale = svg.getBoundingClientRect().width / box.width;
    let smallest = Infinity, tagText = null;
    for (const t of svg.querySelectorAll('text')) {
      if (t.getAttribute('opacity') || !shown(t)) continue;
      const b = t.getBBox(), y = +t.getAttribute('y'), name = t.textContent.trim();
      texts.push(name);
      smallest = Math.min(smallest, parseFloat(doc.defaultView.getComputedStyle(t).fontSize) * scale);
      if (b.x < 0 || b.y < 0 || b.x + b.width > box.width || b.y + b.height > box.height) bad.push('outside: ' + name);
      const row = y < 82 ? 'header' : y > box.height - 20 ? 'labels' : null;
      if (row) items.push({row, name, b});
    }
    items.forEach((p, i) => items.slice(i + 1).forEach(q => {
      if (p.row === q.row && hit(p.b, q.b)) bad.push(p.name + ' <> ' + q.name);
    }));
    for (const tag of svg.querySelectorAll('rect[rx="5"], rect[rx="6"]')) {
      const text = tag.nextElementSibling;
      if (!shown(tag)) continue;
      if (text.getBBox().width > tag.getBBox().width) bad.push('wider than its box: ' + text.textContent);
      for (const t of svg.querySelectorAll('text'))
        if (t !== text && !t.getAttribute('opacity') && shown(t) && hit(t.getBBox(), tag.getBBox())) bad.push('under the tag: ' + t.textContent);
      tagText = text;
    }
    const axis = [...svg.querySelectorAll('text')].filter(t => {
      const b = t.getBBox(), y = +t.getAttribute('y');
      return shown(t) && t !== tagText && b.x + b.width / 2 > box.width - 64 && y > 82 && y < box.height - 20;
    }).map(t => t.textContent);
    out[frame.id] = {bad, texts, axis, smallest: Math.round(smallest * 100) / 100};
  }
  document.getElementById('result').textContent = JSON.stringify(out);
};
</script>"""

def measure_charts(charts, width, font=None):
    """{name: {bad: [layout problems], texts: [visible text], axis: [numbers on the price axis], smallest: px}} at `width` px wide.
    `font` replaces the sans-serif text, because viewers have different fonts."""
    frames = ""
    swap = f"text:not([font-family*=monospace]){{font-family:{font}}}" if font else ""
    for name, svg in charts.items():
        page = "<style>body{margin:0}svg{width:100%;height:auto;display:block}" + swap + "</style>" + svg
        frames += f'<iframe id="{name}" width="{width}" height="{round(width*430/920)}" srcdoc="{html_text.escape(page)}"></iframe>'
    return read_json(frames + MEASURE)
