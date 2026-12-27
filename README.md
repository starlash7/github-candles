<div align="center">

# 🕯️ github-candles

**Your GitHub contributions, rendered as a trading chart.**

Every commit is a trade. Every week prints a candle. Green weeks you shipped, red weeks you didn't.

Featured in [awesome-github-profile-readme](https://github.com/abhisheknaiidu/awesome-github-profile-readme) (Tools).

<img src="chart-year.svg" width="100%" alt="52-week contribution candlestick chart"/>

*52-week view — one candle per week, rolling year*

<img src="chart-month.svg" width="100%" alt="daily contribution candles, current month"/>

*Session view — one candle per day, resets monthly like a real trading session*

<img src="chart-daily.svg" width="100%" alt="180-day daily contribution candles"/>

*Daily view — 180 daily candles; price = your trailing 7-day commit total, volume = that day's commits*

</div>

---

## How it reads

| Chart element | Meaning |
|---------------|---------|
| 🟢 Green candle | You committed more than the previous period |
| 🔴 Red candle | You committed less |
| See-through candle | Today or this week, still running |
| `√ scale` | Square-root price axis, so one spike does not flatten the rest |
| Gray bars (daily view) | That day's commits, also on a square-root scale |
| Last-price tag | Your latest period's commits |
| Contributions / Total | Total contributions in range |
| `NEW` | Up from zero, so there is no percentage |

Clean trading-app look: right-side price axis with round numbers, last-price line, Binance-style palette. On phones the text grows so it stays readable. No stats cards. No trophies. Just price action.

## Quick start (2 minutes)

Works on your **profile repo** (`yourname/yourname`):

1. Copy two files into your profile repo:
   - [`generate_chart.py`](generate_chart.py)
   - [`.github/workflows/chart.yml`](.github/workflows/chart.yml)
2. Add to your `README.md`:
   ```html
   <img src="chart-year.svg" width="100%"/>
   <img src="chart-month.svg" width="100%"/>
   <img src="chart-daily.svg" width="100%"/>
   ```
3. Repo **Settings → Actions → General → Workflow permissions** → check **Read and write permissions**
4. **Actions → github candles → Run workflow** once.

Done. It self-updates daily on the default `GITHUB_TOKEN` — no PAT, no config. The workflow auto-detects the repo owner.

## Configuration

| Option | Where | Values |
|--------|-------|--------|
| `MODE` | env in `chart.yml` | `year` (52 weekly candles) / `month` (daily, resets on the 1st) / `daily` (last 180 days, price = 7-day total) |
| `OUT` | env in `chart.yml` | output filename |
| Update time | `cron` in `chart.yml` | default `0 15 * * *` = 00:00 KST |
| Colors | constants in `generate_chart.py` | `GREEN` / `RED` / `BG` etc. |

Run all modes in one job (the default workflow already does):

```yaml
run: |
  MODE=year  OUT=chart-year.svg  python generate_chart.py
  MODE=month OUT=chart-month.svg python generate_chart.py
  MODE=daily OUT=chart-daily.svg python generate_chart.py
```

## How it works

One Python file, stdlib only — no dependencies. It queries the GitHub GraphQL contributions API with the built-in Actions token, buckets days into weekly or daily candles (open = previous period's count, close = current), and writes a hand-rolled SVG. The chart is just text.

The API only returns one total per day, so there is no real intraday high/low. Candles have no wicks beyond open and close — nothing is invented to look more like a market.

In `daily` mode the price is your trailing 7-day total (open = yesterday's 7-day total, close = today's). A raw daily count drops back to zero on every day off, which reads like a bar chart; a rolling total behaves like a price level, while volume still shows each day's real commits.

## FAQ

**Why is my chart mostly red?**
That's on you.

**Private contributions?**
The default token sees what your profile shows. Enable "Private contributions" in your GitHub profile settings if you want them counted.

**Can I use it outside the profile repo?**
Yes — set `GH_USER` env to any username.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, local checks, and PR conventions.
Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Release history is in
[CHANGELOG.md](CHANGELOG.md).

## License

MIT — do whatever.
