# Changes

## Unreleased

- `tools/plantfault/`: a small script that plants random wrong figures in a copy of a dataset and counts how many a check notices, with the result for this repository.
- `scripts/validate.py`: check 5 now reads the column `comext_code` too. `plantfault` found that no check did. No figure in the data changed.
- 3 new tests (29 in all).

## 2026-11-29

Reason for the release: a review of the 2 November release asked for the benchmark side of the formula to be traceable, for the trade join to be reproducible by script, and for a cost table at CN 8-digit level. No default value changed.

Added
- `data/cbam-benchmarks-ir-2025-2620.csv`: the whole benchmark table of Implementing Regulation (EU) 2025/2620, Annex, point 5.3 (570 CN8 rows, Column A and Column B), read from the Official Journal text and checked row by row against the Commission's own workbook.
- `data/cbam-egypt-cn8-cost-table-2025-trade.csv`: one row for each of the 231 CN8 goods the EU imported from Egypt in 2025 that one default line covers, with the default, the benchmark, certificates per tonne for 2026 to 2034 and euro per tonne at the three certificate prices published for 2026. Five more rows give the TARIC lines whose trade is published only for the CN8 above them.
- `data/summary-2025-trade.json`: the totals of that table, by year and sector, with the range for the three CN8 goods that are split only at TARIC level.
- `data/comext-ds-045409-eg-2025-extract.csv`: the slice of Eurostat Comext the trade figures rest on.
- `scripts/`: `fetch_sources.sh` (downloads every source), `extract_oj_defaults.py` and `extract_oj_benchmarks.py` (read the Official Journal tables), `build_release.py` (trade refresh and derived columns), `validate.py` (checks every figure taken from a source and recomputes every derived one), `plant_faults.py` (plants wrong figures and expects `validate.py` to catch each), `note_tables.py` (the tables in the data note).
- `validation/`: the default value tables for Egypt and for "Other countries and territories" as read from the Official Journal, for the offline check.
- In the module: `load_benchmarks`, `benchmark_b`, `line_for`, `for_cn8`, `basis` and the correction factor table `CSCF`. `for_cn8` works for any CN8 good the tables cover, not only the 59 lines of `BENCHMARK_B`.
- New columns in the main CSV and JSON: the gap between the fallback default and the Egypt default, the Column B benchmark for both periods (lowest and highest across the CN8 rows under a line), and certificates per tonne on the default for 2026 (exact to six decimals).
- `data/DATA_DICTIONARY.md`: the columns and keys of each file.
- `note/`: the data note for this version, in Markdown and PDF.
- `VALIDATION.md`: what was checked against what, and how to repeat it.
- 12 new tests (26 in all).

Changed
- Trade figures refreshed to Eurostat's update of 13 November 2026 (the 2 November release used the update of 16 October). 16 lines moved. The largest revisions by Eurostat: 3102 10 12 from EUR 2,308,668 to EUR 6,476,284 (5,534 t to 15,534 t), 7214 30 00 from EUR 44,297 to EUR 111,214, 7228 50 from EUR 191,537 to EUR 215,449. The count of lines with 2025 imports stays at 119.
- `retrieved` is now 2026-11-29: every source was read again on that date.
- The module docstring and the README say plainly what is in force and what is carried forward (see "How firm each year is" in the README).

Not changed
- All 260 default values, the table each comes from, and the production routes: identical to the 2 November release and to the Official Journal.
- The 59 benchmark constants in `BENCHMARK_B` and the three in `BENCHMARK_B_2028`: each one now has a test against the full table.

## 2026-11-02

First release: 260 lines, default values for Egypt, 2025 EU imports from Egypt, the certificate formula and 14 tests.
