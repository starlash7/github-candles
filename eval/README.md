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

Case 05 needs Chrome. Without it the case is `NOT RUN`, which is not a pass.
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
- Whether text is large enough to read on a phone
