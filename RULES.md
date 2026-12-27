# RULES.md - github-candles Working Rules

These rules apply to the whole repository, for humans and coding agents alike.

## Workflow

- One workspace and one branch per task. Do not rename an existing branch
  unless the user requests it.
- Read `generate_chart.py` and `.github/workflows/chart.yml` before changing
  chart behavior.
- Record material decisions in `decisions/` (see `decisions/README.md`).
- Report commands and actual results. An unrun check remains unverified.
- Open a PR against `main`; merge only after the PR check passes.

## Data Honesty

- The GitHub contributions API returns one total per day. True intraday OHLC
  does not exist.
- Candles use `open = previous period price`, `close = current period price`,
  `high = max(open, close)`, `low = min(open, close)`.
- Price is the period total for `year` (week) and `month` (day). For `daily`
  it is the trailing 7-day total; volume is the day's own count.
- Never synthesize wicks, intraday highs/lows, or any value not derived from
  real contribution counts. Derived indicators (e.g. moving averages) are fine.
- The price axis is a square root from zero. The chart must always say
  `√ scale`, because a reader assumes a linear axis.
- Mock data is only for local runs and CI checks without a token. Never commit
  a mock-generated chart.

## Code

- Python stdlib only. Do not add dependencies.
- Keep `generate_chart.py` a single, copy-pasteable file.
- Adding a mode must not change the output of existing modes.
- Prefer the smallest code that solves the request. Use clear verb+noun names.
- Do not edit files outside the requested scope.

## Design

- Do not draw the same number twice. The unfinished candle stays see-through.
- Exchange-style dark UI using the palette constants in `generate_chart.py`.
- New colors must sit with the existing palette and stay legible on `BG`.
- Check each changed SVG visually before opening a PR.

## Eval (definition of done)

- Run `python3 eval/run.py`. Work is done only at 0 failed and 0 not run.
  The `check` workflow runs the same on every PR. See `eval/README.md`.
- Cases first: commit 3-5 cases before new behavior and watch them fail, then
  implement. A case that never failed proves nothing. Typos and docs are exempt.
- One failed `critical` case rejects the whole change. The pass rate cannot
  offset it.
- Not run is not a pass. Report what was not run and why.
- Never loosen or delete a case to make it pass, and never add code that only
  satisfies a case. If a case is wrong, give the evidence in the commit message.
- Every new mistake becomes a case before it is fixed.
- After a visual change, look at the 360, 390 and 1280 px screenshots in
  `out/eval/`. The checks find overlap and overflow, not awkward design.

## Large Tasks

- Delegate a goal, not a single bug or feature: "bring this whole area up to
  this bar and keep it there".
- A request states four things: the goal, a numeric bar, the scope that may be
  touched, and what must stop for approval. If one of the first three is
  missing, choose it and write it in `decisions/`.
- Always stop for approval before deploying, publishing (including pushing and
  merging in this public repo), paying, or deleting.
- Before starting, commit the success criteria as 3-5 eval cases and confirm
  they fail.
- Set up the means to verify your own work first (real browser, 360/390/1280
  screenshots, the full eval), then repeat until everything passes.
- Work to the end without progress reports. The final report has only: result,
  eval pass rate, what was not verified, and what needs approval.
- Stop after 3 failures in a row on the same case, or at any other hard limit.
  Record the cause and what was tried in `decisions/`. Retry the same goal in a
  month or two, when a stronger model is available.
