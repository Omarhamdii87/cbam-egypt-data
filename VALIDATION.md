# Validation, version 2026-11-29

Every figure in `data/` was checked against its source on 29 November 2026. This page says what was compared with what, and how to repeat it.

## Repeat it

    python3 -m unittest discover -s tests          # 26 tests on the module and the cost table
    python3 scripts/validate.py                    # 13 checks on the files, offline
    scripts/fetch_sources.sh sources               # the Official Journal texts, the Commission workbooks, Comext
    python3 scripts/validate.py --sources sources  # 19 checks, back to the sources (needs lxml and openpyxl)

`validate.py` writes the certificate arithmetic out again and does not call the module, so the two can be compared.

## What was compared

| Figures | Source of record | Second reading | Result |
|---|---|---|---|
| Default values (direct, indirect, total), table used, fallback total and route for all 260 lines | Implementing Regulation (EU) 2026/1740, Annex I, Official Journal text from the EU Publications Office: the Egypt table (67 rows, 61 with a figure) and "Other countries and territories" (283 rows, 260 with a figure) | The Commission's workbook "DV correcting act_final update_06.08.xlsx", version 2 of 6 August 2026 | Official Journal against workbook: no difference in 350 rows. Dataset against Official Journal: no difference in 260 lines. |
| Benchmarks, Column A and Column B, 570 CN8 rows | Implementing Regulation (EU) 2025/2620, Annex, point 5.3, Official Journal text | The Commission's workbook "CBAM Benchmarks_20260206.xlsx" | No difference in either column. |
| The 59 benchmark constants in the module and the three second-period figures | The benchmark table above, read under Annex point 5.1 | Unit test | All agree, for every CN8 row under each line. |
| Trade in euros and tonnes for 255 lines with a Comext code | Eurostat Comext DS-045409, EU imports from Egypt, 2025, update of 13 November 2026 | The join is rebuilt by script from the raw answer of the API | Every line equals the extract. Each heading equals its CN8 goods plus Comext's residual lines (EUR 389 in all). |
| Certificates per tonne, 2026 to 2034, and euro per tonne, 236 rows | The formula in the README | Recomputed in `validate.py` without the module; unit tests against the module | No difference at six decimals. Totals in `summary-2025-trade.json` equal the sum of the table. |

A second implementation, written from the legal texts and the raw Comext answer without sight of the code in this repository, was run once on 29 November 2026. It arrived at the same default line, table, route, benchmark and certificates per tonne for all 231 goods, and at the same total for every year to the nearest certificate. It is not part of the repository.

The two rules of Annex point 5.1 never pull apart here: no steel row of the benchmark table holds both carbon steel and alloy steel figures, and in no alloy steel row is a figure for another grade above the figure for the route the default line names.

## Parameters and where each was read

| Parameter | Figure | Read in |
|---|---|---|
| Mark-up on the default | 10% (2026), 20% (2027), 30% (from 2028); 1% for fertilisers | Implementing Regulation (EU) 2025/2621, Annex I, opening text, as replaced by (EU) 2026/1740 |
| CBAM factor | 97.5%, 95%, 90%, 77.5%, 51.5%, 39%, 26.5%, 14% for 2026 to 2033; none from 2034 | Directive 2003/87/EC, Article 10a(1a), as inserted by Directive (EU) 2023/959 |
| Cross-sectoral correction factor | 100% for each year 2026 to 2030 | Implementing Decision (EU) 2026/1862, Article 1 |
| Equation on default values | CBAM factor x correction factor x Column B benchmark, per tonne | Implementing Regulation (EU) 2025/2620, Annex, point 4 |
| Route and alloy grade rule | Route of the default line; where the table gives several alloy grades of steel for the CN code, the highest for the production year | Implementing Regulation (EU) 2025/2620, Annex, point 5.1 |
| Certificate prices, 2026 | EUR 75.36 (first quarter), 75.28 (second), 82.32 (third) | European Commission, DG TAXUD, "Price of CBAM certificates" |

## What changed against the first release

Eurostat revised its 2025 figures between the update of 16 October 2026, used for the first release, and the update of 13 November 2026. Of the 255 lines with a Comext code, 136 had no trade in either, 103 were identical, 13 moved by under 2% and three by more (3102 10 12, 7214 30 00 and 7228 50). No default value changed.

## Limits of these checks

- The checks show that the files repeat their sources. They do not show that a given shipment falls under a given line: that is a customs classification question.
- Two readings of the same published table can share an error in the publication itself. The Official Journal text is the legal one.
- Benchmarks for 2027 onward may change: recital 10 of Implementing Regulation (EU) 2025/2620 foresees an update for goods imported from 1 January 2027. No amending act was found on 29 November 2026.
