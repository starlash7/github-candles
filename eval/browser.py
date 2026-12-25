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
