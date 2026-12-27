# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Automated daily `chart: YYYY-MM-DD` commits that only refresh SVG assets are
omitted from this log.

## [Unreleased]

### Added

- Phone text: shown narrower than 640 px, a chart switches to larger text (at
  least 8 px on a 360 px screen, was 3.6 px).
- `eval/`: thirteen pass/fail cases run by `python3 eval/run.py` and the `check`
  workflow, including real-browser layout checks and 360/390/1280 px
  screenshots.
- Eval and large-task rules in `RULES.md`; `AGENTS.md` and `CLAUDE.md` point
  coding agents to it.

### Changed

- Cleaner chart design for all modes:
  - The price axis is a square root from zero, marked `√ scale`, so one spike no
    longer flattens the rest. Axis numbers are round (0, 50, 200, 500).
  - The candle for today or this week is see-through until it is final.
  - Volume bars remain only in `daily` mode. In `year` and `month` they repeated
    the price.
  - The OHLC readout, candle count and watermark are gone.
- A rise from 0 is labelled `NEW` instead of `+0.0%`. A percentage from zero
  does not exist.
- An unknown `MODE` now stops with an error. It used to draw the month chart.

### Fixed

- A failed GitHub request (HTTP error, no network, timeout, unknown user, rate
  limit) stops with a one-line reason and what to check instead of a
  traceback, and the request has a 30-second limit. The previous chart is kept.
- Long user names no longer overlap other header text.

## [1.0.0] - 2026-12-14

First tagged release. Captures the feature set that has been running on `main`
since the daily-chart work landed (2026-10-08), plus ongoing daily chart
automation.

### Added

- Single-file `generate_chart.py` (Python stdlib only) that queries the GitHub
  GraphQL contributions calendar and renders exchange-style SVG candlestick
  charts.
- Three chart modes via `MODE` / `OUT` environment variables:
  - `year` — 52 weekly candles (rolling year); price and volume are the week
    total.
  - `month` — daily candles for the current calendar month (session resets on
    the 1st).
  - `daily` — last 180 daily candles; price is the trailing 7-day contribution
    total, volume is that day's count; y-axis uses 1/2/5 “nice” ticks.
- Candle semantics: `open = previous period price`, `close = current`,
  `high`/`low` = max/min of open and close (no synthetic intraday wicks).
- Zero-config GitHub Actions workflow (`.github/workflows/chart.yml`) that
  regenerates all three SVGs daily (cron `0 15 * * *`, 00:00 KST) and on
  pushes to `main`, using `GITHUB_TOKEN` and auto-detecting the repo owner.
- PR check workflow (`.github/workflows/check.yml`) that renders all modes with
  deterministic mock data (no token) and validates well-formed SVG.
- Profile-README quick start, configuration table, and honesty FAQ in
  `README.md`.
- `RULES.md` and `decisions/` log documenting data-honesty and design choices.
- MIT license.

### Changed

- Daily mode originally shipped with MA20/MA50 overlays; overlays were removed
  so the chart stays a pure price/volume view.
- Daily mode price switched from raw day total to trailing 7-day total so
  off-days do not collapse the series into a bar chart.
- Chart labels only: year-mode sum tag `YTD` → `52W` (rolling 52 weeks, not
  calendar YTD); header `COMMITS` → `CONTRIBUTIONS` (contribution-calendar
  total). No math or fetch changes.

### Notes

- Listed under **Tools** in
  [awesome-github-profile-readme](https://github.com/abhisheknaiidu/awesome-github-profile-readme)
  (merged via
  [PR #1754](https://github.com/abhisheknaiidu/awesome-github-profile-readme/pull/1754)).

[1.0.0]: https://github.com/starlash7/github-candles/releases/tag/v1.0.0
