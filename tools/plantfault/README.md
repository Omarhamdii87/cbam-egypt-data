# plantfault

Does your data check notice a wrong number?

`plantfault.py` copies your project to a temporary folder, changes one figure in the copy, runs your own check on it and writes down whether the check noticed. Then it does that again, as many times as you ask. Your own files are never touched. One file, Python 3.9 or later, nothing to install.

    python3 plantfault.py --data "data/*.csv" --check "python3 validate.py"

The check is any command that exits 0 when the data is fine and something else when it is not: a script, `pytest`, `dbt test`. Data can be CSV (comma separated, one header row) or JSON.

## The wrong figures it plants

| Kind | What happens | 1.87 can become |
|---|---|---|
| `swap` | two digits change places | 1.78 |
| `slip` | the decimal point moves one place | 18.7 |
| `nudge` | the figure moves by 1% | 1.89 |
| `neighbour` | the figure from another row of the same column | 2.35 |
| `blank` | the figure goes missing | |

Figures are picked at random, so you are not setting your own exam. The same `--seed` gives the same faults.

## Options

| Option | Use |
|---|---|
| `-n 500` | how many wrong figures to plant (default 100) |
| `--faults swap,nudge` | only these kinds |
| `--min 90` | exit 1 when fewer than 90% are caught, for CI |
| `--out results.csv` | every fault and whether it was caught |
| `--seed 7`, `--jobs 4`, `--timeout 60`, `--root .` | repeatability, speed, limits, the folder to copy |

## How to read the result

- It lists the columns where wrong figures got through. Start there.
- After you fix a gap, run it again with a new seed. A check tuned to yesterday's faults proves little.
- A high score says the check compares figures with something. It does not say that the something is right.
- A checksum catches every change too, but only after the figures were right once.
- Some misses are fine: a column nobody uses, or one checked by a slower job. Decide that yourself, on purpose.
- It changes numbers only. Wrong names, dates and labels are not covered.

## What it found here

2,000 faults, seed 2026, in the 19,345 figures of this repository's `data/` folder, on 24 December 2026. Every fault and its result: `results/2026-12-24_2000_faults.csv`.

![The same 2,000 wrong figures against the checks of early 29 November and the published version](results/pair.png)

| Check | Caught |
|---|---|
| The 26 unit tests | 236 (12%) |
| A shape check: columns, types, blanks, duplicates, and the lowest and highest figure of each column (`results/shape_check.py`) | 672 (34%) |
| `scripts/validate.py` as it stood early on 29 November 2026, 13 checks (commit `851da43`), alone or with the unit tests | 856 (43%) |
| `scripts/validate.py` as published in version 2026-11-29, 17 checks offline | 1,877 (94%) |
| `scripts/validate.py` now | 1,900 (95%) |

The published script did not read the column `comext_code` of the main CSV. It does now. With 2,000 fresh faults (seed 77) it catches 1,898. All of the misses that remain sit in the two tables copied from the EU (`cbam-benchmarks-ir-2025-2620.csv`, Column A, and the Comext extract), which are compared with the originals only when the script runs with `--sources`. That run was not repeated for this test.

To repeat it, from the root of the repository:

    python3 tools/plantfault/plantfault.py --data "data/*.csv" "data/*.json" --check "python3 scripts/validate.py" -n 2000 --seed 2026

The unit tests test the module and the cost table, not every data file, so a low figure for them is expected. The point is to know it.

Written with Anthropic's Claude. MIT licence, as the rest of the code.
