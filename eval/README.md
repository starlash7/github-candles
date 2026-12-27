# Eval

Yes/no checks that decide whether a change is done. Stdlib only, no token, no
network, a few seconds. The rules are in [RULES.md](../RULES.md).

```bash
python3 eval/run.py        # all cases
python3 eval/run.py 03     # cases whose file name contains "03"
```

The exit code is 0 only when nothing failed and nothing was left unrun.

| Case | Protects | Critical |
|------|----------|----------|
| 01-candles-use-real-counts | OHLC and volume match a hand-worked answer, no invented wicks | yes |
| 02-existing-charts-stay-the-same | `year`, `month` and `daily` are byte-identical for a fixed input | yes |
| 03-failed-fetch-keeps-last-chart | A failed request gives a reason, keeps the old chart, hides the token | yes |
| 04-wrong-mode-is-refused | A typo in `MODE` stops instead of drawing another chart | |
| 05-charts-fit-on-screen | No overlapping or cut-off text in real Chrome; screenshots at 360/390/1280 px | |
| 06-phone-text-is-readable | All text is at least 8 px at 328 px wide, nothing overlaps | |
| 07-phone-keeps-the-key-numbers | Phones and desktops both show price, change, total and scale, each only its own text | yes |
| 08-rise-from-zero-says-new | No percentage is printed when the previous value is 0 | yes |
| 09-one-spike-does-not-flatten-the-rest | An ordinary week stays visible next to a spike; heights follow the square root; the scale is named | |
| 10-unfinished-candle-looks-unfinished | Only the last candle is see-through | |
| 11-axis-uses-round-numbers | Axis numbers are 0 or 1, 2, 5 times a power of ten | |
| 12-no-number-is-drawn-twice | Volume bars only in `daily`, no OHLC readout | |
| 13-fits-with-wide-fonts | Nothing overlaps in a font about 15% wider than the Mac one, as on Linux | |

Cases 05, 06, 07, 11 and 13 need Chrome. Without it they are `NOT RUN`, which is not a pass.
Set `CHROME_PATH` if Chrome is not found. Screenshots go to `out/eval/` (not
committed).

## Add a case

One file, `cases/NN-name.py`, is one case. It defines `INPUT`, `EXPECTED`,
`CRITICAL` and `run()`, which returns `{question: True or False}`. Ask only
questions code can answer: counts, order, values, presence. Run it before the
fix and see it fail.

## Not judged here

- Whether the live GitHub API still answers as expected (cases use canned replies)
- Whether the design looks good: open the screenshots
- Browsers other than Chrome
