# Contributing to github-candles

Thanks for taking an interest. This project is intentionally small: one Python
file (`generate_chart.py`), stdlib only, and two GitHub Actions workflows.

Please also read [RULES.md](RULES.md) (data honesty, design, and verification)
and the [Code of Conduct](CODE_OF_CONDUCT.md).

## Prerequisites

- Python **3.12+** (CI uses 3.12 via `actions/setup-python`; stdlib only — no
  `pip install`). On many Linux/macOS installs the binary is `python3`.
- A checkout of this repo
- Optional: a GitHub personal access token with `read:user` (or broader) scope
  if you want to render a live chart locally instead of mock data

## Local setup

```bash
git clone https://github.com/starlash7/github-candles.git
cd github-candles
```

No virtualenv or dependencies are required.

## Run (mock data)

Without `GH_TOKEN`, the script uses a deterministic mock series (`random.seed(11)`):

```bash
MODE=year  OUT=out/chart-year.svg  python3 generate_chart.py
MODE=month OUT=out/chart-month.svg python3 generate_chart.py
MODE=daily OUT=out/chart-daily.svg python3 generate_chart.py
```

## Run (live data)

```bash
export GH_TOKEN=ghp_...          # or a fine-grained token that can read the user
export GH_USER=your-username     # defaults to "octocat" when unset
MODE=year OUT=chart-year.svg python3 generate_chart.py
```

Do **not** commit charts rendered from mock data. Committed SVGs in this repo
are produced by the daily Actions job from real contribution data.

## Test / CI parity

The `check` workflow (`.github/workflows/check.yml`) runs on every pull request.
Reproduce it locally:

```bash
mkdir -p out
for m in year month daily; do
  MODE=$m OUT=out/chart-$m.svg python3 generate_chart.py
done

python3 - <<'PY'
import xml.etree.ElementTree as ET
for m in ("year", "month", "daily"):
    root = ET.parse(f"out/chart-{m}.svg").getroot()
    assert root.tag.endswith("svg"), m
    print(m, "ok")
PY
```

Then run the evals, which CI also runs. They need Chrome (set `CHROME_PATH` if
it is not found) and must end with 0 failed and 0 not run:

```bash
python3 eval/run.py
```

For new behavior, commit the eval cases before the code (see
[eval/README.md](eval/README.md)).

If you change chart behavior, also open the SVGs and check them visually
(exchange-style dark palette, no invented wicks — see RULES.md).

## Project layout

| Path | Role |
|------|------|
| `generate_chart.py` | All chart logic (keep single-file, stdlib-only) |
| `eval/` | Pass/fail cases that define done (`python3 eval/run.py`) |
| `.github/workflows/check.yml` | PR CI: render all modes with mock data, validate SVG, run the evals |
| `.github/workflows/chart.yml` | Daily/self-update job on `main` (do not break this) |
| `decisions/` | Dated TSV decision log for material choices |
| `RULES.md` | Working rules for humans and coding agents |

## Pull request conventions

1. Branch from `main`. One focused change per PR.
2. Open the PR against `main`. Do not merge until the `check` workflow is green.
3. Adding a mode or option must not change the output of existing modes.
4. Prefer the smallest change that solves the request. Clear verb+noun names.
5. Do not add third-party dependencies.
6. Keep `generate_chart.py` a single, copy-pasteable file.
7. Record material decisions in `decisions/` (see `decisions/README.md`).
8. Leave the daily chart automation (`.github/workflows/chart.yml` and the
   committed `chart-*.svg` update loop) working.

### Suggested PR checklist

- [ ] `check`-equivalent local render + SVG parse passed for `year` / `month` / `daily`
- [ ] `python3 eval/run.py`: 0 failed, 0 not run
- [ ] Existing modes unchanged unless the PR intentionally updates them
- [ ] No mock-generated charts committed
- [ ] Decision log updated when the change is material
- [ ] Visual check of changed SVGs

## Issues

Use the bug report or feature request templates. Search existing issues first.
Roadmap ideas are welcome as feature requests with a short rationale tied to
real gaps (accuracy, robustness, accessibility, configurability).

## License

By contributing, you agree that your contributions are licensed under the MIT
License (see [LICENSE](LICENSE)).
