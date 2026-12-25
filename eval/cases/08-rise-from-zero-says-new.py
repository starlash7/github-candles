"""Percent change from zero does not exist, so the chart must not print one."""
from chart import make_days, render_svg

INPUT = "yesterday 0 and today 5; both 0; yesterday 4 and today 5; yesterday 4 and today 0"
EXPECTED = "+5 (NEW); +0 (+0.0%); +1 (+25.0%); -4 (-100.0%)"
CRITICAL = True

def draw(yesterday, today):
    return render_svg(make_days(lambda i: {363: yesterday, 364: today}.get(i, 1)), mode="month")

def run():
    rise = draw(0, 5)
    return {
        "0 to 5 shows +5 (NEW)": "+5 (NEW)" in rise,
        "0 to 5 shows no percentage": "%)" not in rise,
        "0 to 0 shows no change": "+0 (+0.0%)" in draw(0, 0),
        "4 to 5 shows +25.0%": "+1 (+25.0%)" in draw(4, 5),
        "4 to 0 shows -100.0%": "-4 (-100.0%)" in draw(4, 0),
    }
