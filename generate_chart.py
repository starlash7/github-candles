#!/usr/bin/env python3
"""github-candles — contributions as a trading chart.
MODE=year (default): 52 weekly candles, rolling 1 year.
MODE=month: daily candles, current month session.
MODE=daily: 180 daily candles, price = trailing 7-day total.
Zero config in Actions: GH_USER auto = repo owner.
"""
import os, sys, json, datetime, urllib.request

GH_USER  = os.environ.get("GH_USER", "octocat")
GH_TOKEN = os.environ.get("GH_TOKEN", "")
MODE     = os.environ.get("MODE", "year")
OUT      = os.environ.get("OUT", "chart.svg")

BG, FRAME   = "#0B0E11", "#1B2130"
GRID        = "#161C26"
TEXT, SUB   = "#EAECEF", "#6E7887"
GREEN, RED  = "#0ECB81", "#F6465D"
DAILY_N, DAILY_W = 180, 7
SANS = "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"
MONO = "ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,monospace"

def fetch_days():
    today = datetime.date.today()
    frm = (today - datetime.timedelta(days=364)).isoformat() + "T00:00:00Z"
    to  = today.isoformat() + "T23:59:59Z"
    q = {"query": """query($login:String!,$from:DateTime!,$to:DateTime!){
        user(login:$login){contributionsCollection(from:$from,to:$to){
        contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
        "variables": {"login": GH_USER, "from": frm, "to": to}}
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps(q).encode(),
        headers={"Authorization": f"bearer {GH_TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    except OSError as e:  # HTTP error, no network, timeout
        sys.exit(f"GitHub API request failed: {e}. Check GH_TOKEN and the network")
    except ValueError:
        sys.exit("GitHub API did not return JSON")
    user = (data.get("data") or {}).get("user")
    if data.get("errors") or not user:
        reasons = "; ".join(e["message"] for e in data.get("errors") or []) or "no such user"
        sys.exit(f"GitHub API returned no contributions for {GH_USER!r}: {reasons}")
    return sorted((d["date"], d["contributionCount"])
        for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"])

def mock_days():
    import random, math; random.seed(11)
    today = datetime.date.today()
    days = []
    d = today - datetime.timedelta(days=364)
    i = 0
    while d <= today:
        base = 3 + 5 * (i / 364)                    
        weekly = 1.0 + 0.5 * math.sin(i / 7 * math.pi)  
        sprint = 8 if (i // 7) % 9 == 7 else 0       
        rest = 0.15 if (i // 7) % 13 == 12 else 1.0  
        weekend = 0.4 if d.weekday() >= 5 else 1.0   
        v = (base * weekly + sprint) * rest * weekend
        days.append((d.isoformat(), max(0, int(v + random.gauss(0, 1.2)))))
        d += datetime.timedelta(days=1); i += 1
    return days

def weekly_candles(days):
    """ISO week buckets -> 52 candles. o=prev close, c=week total."""
    buckets = {}
    for date, c in days:
        d = datetime.date.fromisoformat(date)
        key = d - datetime.timedelta(days=d.weekday())  # week start (Mon)
        buckets[key] = buckets.get(key, 0) + c
    keys = sorted(buckets.keys())[-52:]
    out, prev = [], None
    for k in keys:
        tot = buckets[k]
        o = prev if prev is not None else tot
        out.append({"key": k, "o": o, "h": max(o,tot), "l": min(o,tot), "c": tot, "v": tot})
        prev = tot
    return out

def daily_candles(days, since):
    """One candle per day from `since` (ISO date). o=prev day, c=day total."""
    prev, out = None, []
    for date, c in days:
        if date < since: prev = c; continue
        o = prev if prev is not None else c
        out.append({"key": datetime.date.fromisoformat(date), "o": o,
                    "h": max(o,c), "l": min(o,c), "c": c, "v": c})
        prev = c
    return out

def rolling_candles(days, since, w=DAILY_W):
    """Price = trailing w-day total. o = yesterday's price, c = today's, v = day count."""
    vals, prev, out = [c for _, c in days], None, []
    for i, (date, v) in enumerate(days):
        p = sum(vals[max(0, i-w+1):i+1])
        if date >= since:
            o = prev if prev is not None else p
            out.append({"key": datetime.date.fromisoformat(date), "o": o,
                        "h": max(o,p), "l": min(o,p), "c": p, "v": v})
        prev = p
    return out

def sqrt_ticks(hi, gap=0.15):
    """0 and the 1/2/5 x 10^k values up to hi, at least `gap` of the axis apart on a square-root scale."""
    out = [0]
    for v in (m * 10**e for e in range(9) for m in (1, 2, 5)):
        if v <= hi and v**.5 - out[-1]**.5 >= gap * hi**.5: out.append(v)
    return out

def render(cd, path, mode):
    W, H, PAD, AXIS_W, TOP = 920, 430, 26, 64, 104
    VOL_H, VOL_GAP = (44, 26) if mode == "daily" else (0, 0)  # elsewhere volume equals price
    right, vol_bot = W - AXIS_W, H - 40
    bot = vol_bot - VOL_H - VOL_GAP

    n, last = len(cd), cd[-1]
    hi   = max(max(c["h"] for c in cd), 1) * 1.12
    vmax = max(max(c["v"] for c in cd), 1)
    slot = (right - PAD - 6) / n
    bw   = min(20, slot * 0.72)
    def y(v): return bot - (v/hi)**.5 * (bot-TOP)  # square root: one spike does not flatten the rest
    def x(i): return PAD + slot*i + slot/2
    def color(c): return GREEN if c["c"] >= c["o"] else RED

    prevc = cd[-2]["c"] if n >= 2 else last["o"]
    chg   = last["c"] - prevc
    col   = GREEN if chg >= 0 else RED
    pct   = "NEW" if chg and not prevc else f"{chg/max(prevc,1)*100:+.1f}%"  # no percentage from zero
    total = f'{sum(c["v"] for c in cd):,}'
    span  = {"year": f"Weekly · {n} weeks", "month": f"Daily · {last['key']:%B %Y}",
             "daily": f"{DAILY_W}-day total · {n} days"}[mode]
    ticks, ly = sqrt_ticks(hi), y(last["c"])
    if mode == "month":
        labels = [(x(i), c["key"].day) for i, c in enumerate(cd) if c["key"].day in (1,5,10,15,20,25,30)]
    else:
        labels, seen = [], set()
        for i, c in enumerate(cd):
            m = c["key"].strftime("%b")
            if c["key"].day <= (7 if mode == "year" else 1) and m not in seen:
                seen.add(m)
                labels.append((x(i), m))

    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    s.append('<style>@media (max-width:640px){.wide{display:none}.phone{display:inline}}</style>')
    s.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{BG}" stroke="{FRAME}"/>')

    # grid + last price line
    for tv in ticks:
        s.append(f'<line x1="{PAD}" y1="{y(tv):.1f}" x2="{right}" y2="{y(tv):.1f}" stroke="{GRID}"/>')
    s.append(f'<line x1="{PAD}" y1="{ly:.1f}" x2="{right}" y2="{ly:.1f}" stroke="{col}" stroke-dasharray="2 4" opacity="0.55"/>')

    # candles: the last one is still running, so it is see-through
    s.append('<g id="candles">')
    for i, c in enumerate(cd):
        top, h = y(c["h"]), max(y(c["l"]) - y(c["h"]), 2)
        look = f'fill="{color(c)}"'
        if i == n-1: look += f' fill-opacity="0.25" stroke="{color(c)}" stroke-width="{min(2, bw/4):.1f}"'
        s.append(f'<rect x="{x(i)-bw/2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="{min(3, bw/4):.1f}" {look}/>')
    s.append('</g>')
    if VOL_H:
        s.append('<g id="volume">')
        for i, c in enumerate(cd):
            h = (c["v"]/vmax)**.5 * VOL_H
            s.append(f'<rect x="{x(i)-bw/2:.1f}" y="{vol_bot-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{SUB}" opacity="0.6"/>')
        s.append('</g>')

    # text, once for wide images and once, larger, for images narrower than 640px
    def text(tx, ty, t, fill, size, anchor="start", weight=500, font=SANS, more=""):
        s.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}"{more}>{t}</text>')
    def text_layer(phone):
        base, small = (23, 23) if phone else (14, 11)
        def width(t, em): return base * sum(em*1.35 if ch in "mwMW" else em for ch in t)
        # name, then as much of the span as fits; the scale is always named, a very long name is squeezed
        room = W - 2*PAD - (0 if phone else 110)
        note = next((t for t in (f"{span} · √ scale", "√ scale") if width(GH_USER, .62) + width(t, .52) + 20 <= room), "√ scale")
        free = room - width(note, .65) - 20  # wide-font estimates, so the name also fits on Linux
        fit  = f' textLength="{free:.0f}" lengthAdjust="spacingAndGlyphs"' if width(GH_USER, .72) > free else ""
        text(PAD, 36, f'<tspan{fit}>{GH_USER}</tspan>' + ("" if phone else f'<tspan dx="8" font-weight="500" fill="{SUB}">{note}</tspan>'), TEXT, base, weight=700)
        if phone: text(W-PAD, 36, note, SUB, base, "end")
        text(PAD, 76, f'{last["c"]:,}<tspan dx="12" font-size="{23 if phone else 15}" font-weight="600" fill="{col}">{chg:+,} ({pct})</tspan>', TEXT, 34, weight=700)
        if phone: text(W-PAD, 76, f'<tspan fill="{SUB}" font-weight="500">Total</tspan> {total}', TEXT, base, "end", 600)
        else:
            text(W-PAD, 36, "Contributions", SUB, 12, "end")
            text(W-PAD, 58, total, TEXT, 16, "end", 600)
        # axis
        tag_h, mid = (32, right + AXIS_W/2) if phone else (22, right + AXIS_W/2 - 2)
        def short(v): return f"{v/1000:.0f}K" if v >= 10000 else f"{v}"
        for tv in ticks:
            if abs(y(tv) - ly) > (tag_h + small)/2: text(mid, y(tv) + small*.36, short(tv), SUB, small, "middle", font=MONO)
        s.append(f'<rect x="{right+2}" y="{ly-tag_h/2:.1f}" width="{AXIS_W-8}" height="{tag_h}" rx="6" fill="{col}"/>')
        text(right + AXIS_W/2 - 2, ly + (8 if phone else 4.3), short(last["c"]), BG, base if phone else 12, "middle", 700, MONO)
        if VOL_H: text(PAD, vol_bot - VOL_H - 5, f'Vol <tspan fill="{TEXT}">{last["v"]:,}</tspan>', SUB, small)
        for lx, t in labels: text(max(lx, PAD + len(str(t))*small*.3), H - 15, t, SUB, small, "middle")
    s.append('<g class="wide">')
    text_layer(phone=False)
    s.append('</g>\n<g class="phone" display="none">')
    text_layer(phone=True)
    s.append('</g>\n</svg>')
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(s))

def main():
    if MODE not in ("year", "month", "daily"):
        sys.exit(f"unknown MODE {MODE!r}: use year, month or daily")
    days = fetch_days() if GH_TOKEN else mock_days()
    today = datetime.date.today()
    if MODE == "year":
        cd = weekly_candles(days)
    elif MODE == "daily":
        cd = rolling_candles(days, (today - datetime.timedelta(days=DAILY_N-1)).isoformat())
    else:
        cd = daily_candles(days, today.strftime("%Y-%m-01"))
    if not cd:
        cd = [{"key": today,"o":0,"h":0,"l":0,"c":0,"v":0}]
    render(cd, OUT, MODE)
    print(f"rendered {len(cd)} candles · mode={MODE}")

if __name__ == "__main__":
    main()
