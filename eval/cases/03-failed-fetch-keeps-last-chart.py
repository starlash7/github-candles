"""When GitHub does not answer properly, stop with a reason and leave the old chart alone."""
import io, json, pathlib, tempfile, urllib.error
from chart import load_chart

INPUT = "HTTP 401, no network, timeout, unknown user, rate limit, a page that is not JSON"
EXPECTED = "a one-line reason, a failing exit code, the previous SVG untouched, no token in the message"
CRITICAL = True

TOKEN = "ghp_evalsecret"
OLD = "<svg>yesterday</svg>"

def raises(error):
    def reply(): raise error
    return reply

def replies(body):
    return lambda: io.BytesIO(body if isinstance(body, bytes) else json.dumps(body).encode())

REPLIES = {
    "HTTP 401": (raises(urllib.error.HTTPError("https://api.github.com/graphql", 401, "Unauthorized", {}, io.BytesIO(b"{}"))), "401"),
    "no network": (raises(urllib.error.URLError("Name or service not known")), "Name or service not known"),
    "timeout": (raises(TimeoutError("The read operation timed out")), "timed out"),
    "unknown user": (replies({"data": {"user": None}, "errors": [{"message": "Could not resolve to a User with the login of 'nobody'."}]}), "Could not resolve to a User"),
    "rate limit": (replies({"errors": [{"type": "RATE_LIMITED", "message": "API rate limit exceeded"}]}), "rate limit"),
    "not JSON": (replies(b"<html>Unicorn!</html>"), "JSON"),
}

def run_failure(reply):
    """Return (message, chart untouched, timeout). message is None unless it exits cleanly with a reason."""
    chart, seen = load_chart(token=TOKEN, user="nobody"), {}
    def urlopen(req, *args, timeout=None, **kw):
        seen["timeout"] = timeout
        return reply()
    real, chart.urllib.request.urlopen = chart.urllib.request.urlopen, urlopen
    try:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp, "chart.svg")
            out.write_text(OLD)
            chart.OUT, message = str(out), None
            try: chart.main()
            except SystemExit as e: message = e.code if isinstance(e.code, str) else None
            except Exception: pass
            return message, out.read_text() == OLD, seen.get("timeout")
    finally:
        chart.urllib.request.urlopen = real

def run():
    answers = {}
    for name, (reply, reason) in REPLIES.items():
        message, untouched, timeout = run_failure(reply)
        answers[f"{name}: stops with a one-line reason instead of a traceback"] = \
            bool(message) and reason in message and "\n" not in message
        answers[f"{name}: previous chart untouched"] = untouched
        if name in ("HTTP 401", "no network"):  # issue 3
            answers[f"{name}: says to check GH_TOKEN and the network"] = "GH_TOKEN" in (message or "") and "network" in (message or "")
        answers[f"{name}: token not printed"] = TOKEN not in (message or "")
    answers["the request has a time limit"] = bool(timeout)
    return answers
