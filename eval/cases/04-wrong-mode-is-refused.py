"""A typo in MODE must not silently draw a different chart."""
import pathlib, tempfile
from chart import load_chart

INPUT = "MODE=dayly, MODE=weekly, MODE=YEAR"
EXPECTED = "stops, names the wrong value and the valid modes, writes nothing"
CRITICAL = False

def try_mode(mode):
    chart = load_chart(mode=mode)
    with tempfile.TemporaryDirectory() as tmp:
        chart.OUT, message = f"{tmp}/chart.svg", ""
        try: chart.main()
        except SystemExit as e: message = str(e.code)
        return message, pathlib.Path(chart.OUT).exists()

def run():
    answers = {}
    for mode in ("dayly", "weekly", "YEAR"):
        message, wrote = try_mode(mode)
        answers[f"{mode}: message names it and lists year, month, daily"] = \
            all(word in message for word in (mode, "year", "month", "daily"))
        answers[f"{mode}: no chart written"] = not wrote
    for mode in ("year", "month", "daily"):
        answers[f"{mode}: still accepted"] = try_mode(mode) == ("", True)
    return answers
