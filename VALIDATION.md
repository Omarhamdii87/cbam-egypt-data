# Validation, version 2026-11-29

Every figure in `data/` was checked against its source on 29 November 2026. This page says what was compared with what, and how to repeat it.

## Repeat it

    python3 -m unittest discover -s tests          # the module, cost table and test tools
    python3 scripts/validate.py                    # 17 checks on the files, offline
    scripts/fetch_sources.sh sources               # the Official Journal texts, the Commission's workbooks and price page, Comext
    python3 scripts/validate.py --sources sources  # compare the sources (needs lxml and openpyxl)
    python3 scripts/plant_faults.py --sources sources  # 22 data tests and up to five source tests

`validate.py` writes the certificate arithmetic out again and does not call the module, so the two can be compared.

## What was compared

| Figures | Source of record | Second reading | Result |
|---|---|---|---|
| Default values (direct, indirect, total), table used, fallback total and route for all 260 lines | Implementing Regulation (EU) 2026/1740, Annex I, Official Journal text from the EU Publications Office: the Egypt table (67 rows, 61 with a figure) and "Other countries and territories" (283 rows, 260 with a figure) | The Commission's workbook "DV correcting act_final update_06.08.xlsx", version 2 of 6 August 2026 | Official Journal against workbook: no difference in 350 rows. Dataset against Official Journal: no difference in 260 lines. |
| Benchmarks, Column A and Column B, 570 CN8 rows | Implementing Regulation (EU) 2025/2620, Annex, point 5.3, Official Journal text | The Commission's workbook "CBAM Benchmarks_20260206.xlsx" | No difference in either column. |
| The 59 benchmark constants in the module and the three second-period figures | The benchmark table above, read under Annex point 5.1 | Unit test | All agree, for every CN8 row under each line. |
| Trade in euros and tonnes for 255 lines with a Comext code | Eurostat Comext DS-045409, EU imports from Egypt, 2025, update of 13 November 2026 | The download is compared with the extract product by product, in euros and in 100 kg (check 7a); the join is rebuilt by script from the raw response of the API | Every line equals the extract, and the extract equals the download. Each heading equals the sum of its CN8 goods plus Comext's residual lines (EUR 389 in all). |
| Mark-ups, CBAM factor, correction factor, certificate prices | The texts and the page named under "Parameters" below | Read again from the downloaded texts and page by `validate.py` (checks 7b to 7e) | Equal to the figures used. |
| What the line file derives from a default: the default with its mark-up, the gap to the fallback figure, the benchmark range, certificates per tonne for 2026 to 2030 | The default values and benchmarks above | Recomputed in `validate.py` (checks 1d, 2b and 2c) | No difference. |
| Certificates per tonne, 2026 to 2034, and euro per tonne, 236 rows | The formula in the README | Recomputed in `validate.py` without the module (checks 4 to 4e); unit tests against the module | No difference to six decimal places. Every figure in `summary-2025-trade.json` is recomputed: totals, the part due to the mark-up, sectors and the largest goods from the table, and the ranges from the TARIC lines. |
| The CSV against the JSON, 260 rows | The JSON | Every figure compared (check 5) | Equal. |

A second implementation, written from the legal texts and the raw Comext response without sight of the code in this repository, was run once on 29 November 2026. It arrived at the same default line, table, route, benchmark and certificates per tonne for all 231 goods, and at the same total for every year to the nearest certificate. It is not part of the repository.

Each check added on 29 November 2026 was tried against a fault: one figure was changed in a copy of the data or of a source, 27 changes in all, and the script failed on the right check every time (`scripts/plant_faults.py`).

### When Eurostat updates the download

Check the `updated` field in the Eurostat file against `comext_dataset_updated` in the release. This release used the update of 13 November 2026. With a newer download, `validate.py` reports differences in a note. It keeps the release figures.

`plant_faults.py` checks the unchanged files first. With the matching download, it changes one trade figure in a copy and requires check 7a to catch it. With a newer download, it checks for the note and skips only that change. The four other source tests still run.

| Exit | Result |
|---|---|
| 0 | All requested changes were caught. Expect 22 offline or 27 with matching sources. |
| 1 | A check failed, a change slipped through, the validator stopped unexpectedly or the inputs were invalid. |
| 2 | The Eurostat download was newer. All 26 available changes were caught and one was skipped. |

To repeat all 27, use an original download matching the release timestamp. Keep its date intact. An older file or a missing or invalid timestamp fails the source run.

The two rules of Annex point 5.1 never pull apart here: no steel row of the benchmark table holds both carbon steel and alloy steel figures, and in no alloy steel row is a figure for another grade above the figure for the route the default line names.

## Parameters and where each was read

| Parameter | Figure | Read in |
|---|---|---|
| Mark-up on the default | 10% (2026), 20% (2027), 30% (from 2028); 1% for fertilisers | Implementing Regulation (EU) 2025/2621, Annex I, opening text, as replaced by (EU) 2026/1740 |
| CBAM factor | 97.5%, 95%, 90%, 77.5%, 51.5%, 39%, 26.5%, 14% for 2026 to 2033; none from 2034 | Directive 2003/87/EC, Article 10a(1a), as inserted by Directive (EU) 2023/959 |
| Cross-sectoral correction factor | 100% for each year 2026 to 2030 | Implementing Decision (EU) 2026/1862, Article 1 |
| Equation for default values | CBAM factor x correction factor x Column B benchmark, per tonne | Implementing Regulation (EU) 2025/2620, Annex, point 4 |
| Route and alloy grade rule | Route of the default line; where the table gives several alloy grades of steel for the CN code, the highest for the production year | Implementing Regulation (EU) 2025/2620, Annex, point 5.1 |
| Certificate prices, 2026 | EUR 75.36 (first quarter), 75.28 (second), 82.32 (third) | European Commission, DG TAXUD, "Price of CBAM certificates" |

## What changed against the first release

Eurostat revised its 2025 figures between the update of 16 October 2026, used for the first release, and the update of 13 November 2026. Of the 255 lines with a Comext code, 136 had no trade in either, 103 were identical, 13 moved by under 2% and three by more (3102 10 12, 7214 30 00 and 7228 50). No default value changed.

## Limits of these checks

- The script checks every figure taken from a source and recomputes every derived figure. It does not check the fields that describe the web version (`page`, `page_threshold_eur`): they follow the web version's own data date, and after Eurostat's revision one line above the threshold, 7214 30 00, has no page yet. If the price page is missing from the download folder, or Eurostat has published a later update, the script says so in a line starting NOTE and its last line counts the checks that ran.
- The checks show that the files repeat their sources. They do not show that a given shipment falls under a given line: that is a customs classification question.
- Two readings of the same published table can share an error in the publication itself. The Official Journal text is the legal one.
- Benchmarks for 2027 onward may change: recital 10 of Implementing Regulation (EU) 2025/2620 foresees an update for goods imported from 1 January 2027. No amending act was found on 29 November 2026.
