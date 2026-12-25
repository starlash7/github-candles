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
GRID, AXIS  = "#161C26", "#242B38"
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

def nice_ticks(lo, hi, count=4):
    """Round axis bounds and a 1/2/5 x 10^k step covering [lo, hi]."""
    raw = max(hi - lo, 1) / count
    mag = 10 ** len(str(int(raw))) / 10
    step = next(m * mag for m in (1, 2, 5, 10) if m * mag >= raw)
    lo = int(lo // step) * step
    hi = max(-int(-hi // step) * step, lo + step)
    return lo, hi, [lo + step*k for k in range(1, int((hi-lo)/step) + 1)]

def render(cd, path, mode):
    W, H = 920, 430
    PL, AXIS_W, HEAD, VOL_H, XAX, GAP = 18, 64, 88, 56, 30, 12
    plot_w  = W - PL - AXIS_W
    price_h = H - HEAD - VOL_H - XAX - GAP
    vol_top = HEAD + price_h + GAP

    n = len(cd)
    hi   = max(max(c["h"] for c in cd), 1) * 1.15
    vmax = max(max(c["v"] for c in cd), 1)
    slot = plot_w / max(n, 1)
    bw   = slot * 0.7 if mode == "daily" else max(4, min(13, slot * 0.6))

    lo, ticks = 0, [hi*gv for gv in (0.25, 0.5, 0.75, 1.0)]
    if mode == "daily":
        lo, hi, ticks = nice_ticks(min(c["l"] for c in cd), max(c["h"] for c in cd) * 1.05)
    def y(v):  return HEAD + price_h - ((v-lo)/(hi-lo))*price_h
    def x(i):  return PL + slot*i + slot/2

    last  = cd[-1]
    prevc = cd[-2]["c"] if n >= 2 else last["o"]
    chg   = last["c"] - prevc
    up    = chg >= 0
    pct   = "NEW" if chg and not prevc else f"{chg/max(prevc,1)*100:+.1f}%"  # no percentage from zero
    pill_t = f"{chg:+} ({pct})"
    lc    = GREEN if last["c"] >= last["o"] else RED
    total = sum(c["v"] for c in cd)

    if mode == "year":
        tf_label = "1W · LAST 52W"
        sum_label = ("52W", f"{total:,}")
    elif mode == "daily":
        tf_label = f"1D · {DAILY_W}D TOTAL · LAST {n}D"
        sum_label = (f"{n}D", f"{total:,}")
    else:
        mname = datetime.date.today().strftime("%b %Y").upper()
        tf_label = f"1D · {mname}"
        sum_label = ("MTD", f"{total:,}")

    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{BG}" stroke="{FRAME}"/>')

    # header (a long name shrinks to stay clear of the OHLC readout; widths are px per character)
    name, rx = GH_USER.upper(), W - AXIS_W - 12
    room  = rx - (PL+8) - 12 - 7*len("O  H  L  C " + "".join(str(last[k]) for k in "ohlc"))
    need  = sum(14.2 if ch in "MW" else 10.5 for ch in name) + 8*len(f" · CONTRIBUTIONS {tf_label}")
    k     = min(1, room/need)
    fit   = f' textLength="{room}"' if k < 1 else ""
    s.append(f'<text class="wide" x="{PL+8}" y="34" font-family="{SANS}" font-size="{13*k:.3g}" font-weight="700" letter-spacing="{1.2*k:.2g}" fill="{TEXT}"{fit}>{name} · CONTRIBUTIONS'
             f'<tspan fill="{SUB}" font-weight="500" letter-spacing="{0.6*k:.2g}">  {tf_label}</tspan></text>')
    price_str = str(last["c"])
    s.append(f'<text class="wide" x="{PL+8}" y="70" font-family="{MONO}" font-size="32" font-weight="800" fill="{GREEN if up else RED}" letter-spacing="-0.5">{price_str}</text>')
    pill_x = PL + 8 + len(price_str)*20 + 14
    pill_w = len(pill_t)*7.4 + 20
    s.append(f'<rect class="wide" x="{pill_x}" y="50" width="{pill_w:.0f}" height="24" rx="6" fill="{GREEN if up else RED}" opacity="0.14"/>')
    s.append(f'<text class="wide" x="{pill_x+pill_w/2:.0f}" y="66" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{GREEN if up else RED}">{pill_t}</text>')
    s.append(f'<text class="wide" x="{rx}" y="34" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="0.3">'
             f'<tspan fill="{SUB}">O</tspan> <tspan fill="{lc}">{last["o"]}</tspan>'
             f'  <tspan fill="{SUB}">H</tspan> <tspan fill="{lc}">{last["h"]}</tspan>'
             f'  <tspan fill="{SUB}">L</tspan> <tspan fill="{lc}">{last["l"]}</tspan>'
             f'  <tspan fill="{SUB}">C</tspan> <tspan fill="{lc}">{last["c"]}</tspan></text>')
    s.append(f'<text class="wide" x="{rx}" y="54" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="0.3">'
             f'<tspan fill="{SUB}">{sum_label[0]}</tspan> <tspan fill="{TEXT}">{sum_label[1]}</tspan>'
             f'  <tspan fill="{SUB}">CANDLES</tspan> <tspan fill="{TEXT}">{n}</tspan></text>')
    s.append(f'<line x1="{PL}" y1="{HEAD-6}" x2="{W-PL}" y2="{HEAD-6}" stroke="{FRAME}" stroke-width="1"/>')

    # watermark
    s.append(f'<text x="{PL+plot_w/2}" y="{HEAD+price_h/2+12}" text-anchor="middle" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="6" fill="{TEXT}" opacity="0.035">{GH_USER.upper()}</text>')

    # grid + right axis
    for tv in ticks:
        gy = y(tv)
        s.append(f'<line x1="{PL}" y1="{gy:.1f}" x2="{PL+plot_w}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'<text class="wide" x="{W-AXIS_W+10}" y="{gy+3.5:.1f}" font-family="{MONO}" font-size="10.5" fill="{SUB}">{tv:.0f}</text>')
    s.append(f'<line x1="{W-AXIS_W}" y1="{HEAD-6}" x2="{W-AXIS_W}" y2="{vol_top+VOL_H}" stroke="{AXIS}" stroke-width="1"/>')

    # last price tag
    ly = y(last["c"])
    s.append(f'<line x1="{PL}" y1="{ly:.1f}" x2="{W-AXIS_W}" y2="{ly:.1f}" stroke="{lc}" stroke-width="1" stroke-dasharray="2 4" opacity="0.55"/>')
    s.append(f'<rect class="wide" x="{W-AXIS_W+4}" y="{ly-10:.1f}" width="{AXIS_W-14}" height="20" rx="5" fill="{lc}"/>')
    s.append(f'<text class="wide" x="{W-AXIS_W+4+(AXIS_W-14)/2}" y="{ly+3.8:.1f}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="800" fill="{BG}">{last["c"]}</text>')

    # candles
    for i, c in enumerate(cd):
        cx, col = x(i), (GREEN if c["c"] >= c["o"] else RED)
        top, bot = y(max(c["o"],c["c"])), y(min(c["o"],c["c"]))
        if bot - top < 1.4: bot = top + 1.4
        s.append(f'<line x1="{cx:.1f}" y1="{y(c["h"]):.1f}" x2="{cx:.1f}" y2="{y(c["l"]):.1f}" stroke="{col}" stroke-width="1"/>')
        s.append(f'<rect x="{cx-bw/2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{bot-top:.1f}" rx="1" fill="{col}"/>')

    # volume
    s.append(f'<text class="wide" x="{PL+8}" y="{vol_top+11}" font-family="{MONO}" font-size="10" letter-spacing="0.5" fill="{SUB}">VOL <tspan fill="{lc}">{last["v"]}</tspan></text>')
    for i, c in enumerate(cd):
        cx, col = x(i), (GREEN if c["c"] >= c["o"] else RED)
        vh = (c["v"]/vmax)*(VOL_H-16)
        s.append(f'<rect x="{cx-bw/2:.1f}" y="{vol_top+VOL_H-vh:.1f}" width="{bw:.1f}" height="{max(vh,1):.1f}" rx="1" fill="{col}" opacity="{0.7 if mode == "daily" else 0.42}"/>')

    # x labels
    if mode == "month":
        labels = [(x(i), f'{c["key"].day:02d}') for i, c in enumerate(cd) if c["key"].day in (1,5,10,15,20,25,30)]
    else:
        labels, seen = [], set()
        for i, c in enumerate(cd):
            m = c["key"].strftime("%b").upper()
            if c["key"].day <= (7 if mode == "year" else 1) and m not in seen:
                seen.add(m)
                labels.append((x(i), m))
    for lx, t in labels:
        s.append(f'<text class="wide" x="{lx:.1f}" y="{H-12}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{SUB}">{t}</text>')

    # phone text: replaces the desktop text when the image is shown narrower than 640px
    def text(tx, ty, t, fill, anchor="start", size=23, more=f'font-family="{MONO}"'):
        s.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" {more}>{t}</text>')
    def short(v): return f"{v:.0f}" if v < 9999.5 else f"{v/1000:.0f}K"
    s.append('<style>@media (max-width:640px){.wide{display:none}.phone{display:inline}}</style>')
    s.append('<g class="phone" display="none">')
    bold, char_w = f'font-family="{SANS}" font-weight="700"', 23*0.6
    room  = W - 2*(PL+8)
    name_w = sum(23 if ch in "MW" else 17 for ch in name)
    side_w = 14.5*len(tf_label) + 12
    title, title_w = name, name_w
    if name_w + 210 + side_w <= room: title, title_w = f"{name} · CONTRIBUTIONS", name_w + 210
    if title_w > room: bold += f' textLength="{room}" lengthAdjust="spacingAndGlyphs"'
    text(PL+8, 34, title, TEXT, more=bold)
    if title_w + side_w <= room: text(W-PL-8, 34, tf_label, SUB, "end", more=f'font-family="{SANS}"')
    text(PL+8, 72, price_str, GREEN if up else RED, size=34, more=f'font-family="{MONO}" font-weight="800"')
    px, pw = PL + 8 + len(price_str)*20.4 + 14, len(pill_t)*char_w + 20
    s.append(f'<rect x="{px:.1f}" y="46" width="{pw:.1f}" height="32" rx="6" fill="{GREEN if up else RED}" opacity="0.14"/>')
    text(px + pw/2, 70, pill_t, GREEN if up else RED, "middle", more=f'font-family="{MONO}" font-weight="700"')
    text(W-PL-8, 70, f'<tspan fill="{SUB}">{sum_label[0]}</tspan> {sum_label[1]}', TEXT, "end")
    for tv in ticks:
        ty = max(y(tv) + 8, HEAD + 14)
        if abs(ty - 8 - ly) > 28: text(W-AXIS_W/2, ty, short(tv), SUB, "middle")
    s.append(f'<rect x="{W-AXIS_W+2}" y="{ly-16:.1f}" width="{AXIS_W-4}" height="32" rx="5" fill="{lc}"/>')
    text(W-AXIS_W/2, ly + 8, short(last["c"]), BG, "middle", more=f'font-family="{MONO}" font-weight="800"')
    text(PL+8, vol_top + 10, f'VOL <tspan fill="{lc}">{last["v"]}</tspan>', SUB)
    for lx, t in labels: text(max(lx, PL + 4 + len(t)*char_w/2), H-9, t, SUB, "middle")
    s.append('</g>')

    s.append('</svg>')
    with open(path,"w") as f: f.write("\n".join(s))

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
