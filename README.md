<p align="center"><img src="assets/banner.png" alt="CBAM defaults for Egypt, line by line. cbam-egypt-data." width="100%"></p>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23898571.svg)](https://doi.org/10.5281/zenodo.23898571) ![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-0F251E) ![Code: MIT](https://img.shields.io/badge/code-MIT-0F251E) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-2D6B57)

# cbam-egypt-data

CBAM product codes, EU default values and benchmarks for Egypt, with 2025 EU imports from Egypt and a cost-per-tonne table at CN 8-digit level. The certificate formula ships as a small tested Python module, and every figure taken from a source can be checked against it, and every derived figure recomputed, with one script.

- DOI for all versions: https://doi.org/10.5281/zenodo.23898571
- Data note: `note/cbam-egypt-data-note.md` (PDF beside it)
- Web version: https://omarhamdy.com/guides/cbam-egypt-exporters/codes/
- [Try the calculator](https://omarhamdy.com/cbam-calculator/) or [read the exporter guide](https://omarhamdy.com/guides/cbam-egypt-exporters/).
- [Ask a question or share a worked example](https://github.com/Omarhamdii87/cbam-egypt-data/discussions). Use a product code, year and fictional weight. Keep company records private.
- [Check a 100-tonne example](https://github.com/Omarhamdii87/cbam-egypt-data/discussions/5) against the published total and the rounded components.

Version 2026-11-29. Changes since the first release: `CHANGELOG.md`. Checks and how to repeat them: `VALIDATION.md`.

## Files
| File | What it holds |
|---|---|
| `data/cbam-cn-codes-egypt-2026.csv` and `.json` | The dataset: 260 lines of the default value tables, with the default that applies to goods from Egypt, the route, the benchmark and 2025 EU imports. The JSON also carries sources and notes per line. |
| `data/cbam-benchmarks-ir-2025-2620.csv` | The benchmark table of Implementing Regulation (EU) 2025/2620, Annex, point 5.3: 570 CN8 rows, Column A and Column B. |
| `data/cbam-egypt-cn8-cost-table-2025-trade.csv` | 231 CN8 goods the EU imported from Egypt in 2025: default, benchmark, certificates per tonne for 2026 to 2034, euro per tonne at the 2026 certificate prices. Five extra rows for TARIC lines. |
| `data/summary-2025-trade.json` | Totals of the cost table by year and sector. |
| `data/comext-ds-045409-eg-2025-extract.csv` | The Eurostat Comext figures the trade columns rest on. |
| `data/DATA_DICTIONARY.md` | The columns and keys of each file. |
| `cbam_egypt/` | The certificate formula (no dependencies, Python 3.9 or later). |
| `scripts/` | Download the sources, read the Official Journal tables, build the derived files, check everything. |
| `validation/` | The two default value tables as read from the Official Journal. |
| `tests/` | 29 unit tests. |
| `tools/plantfault/` | Plants random wrong figures in a copy of any CSV or JSON data and counts how many your own check notices. Works on any project. |

## Coverage
- [I Turned the EU's Carbon Border Rules Into Code. Per Tonne, 2026 Is the Cheapest Year](https://hackernoon.com/i-turned-the-eus-carbon-border-rules-into-code-per-tonne-2026-is-the-cheapest-year), HackerNoon, 7 December 2026. Plain-language walkthrough of the certificate formula, the 2026 to 2034 schedule and the worked numbers from this repository.

## The formula
For an import year from 2026 to 2034, on the EU default value:

    certificates = max(0, tonnes x (default x (1 + mark-up) - CBAM factor x correction factor x benchmark_B))

- default: total default value, tCO2e per tonne (column `total_tco2e_per_t`): Implementing Regulation (EU) 2025/2621, Annex I, as replaced by Implementing Regulation (EU) 2026/1740.
- mark-up: 10% in 2026, 20% in 2027 and 30% from 2028 for cement, iron and steel, aluminium and hydrogen; 1% every year for fertilisers.
- benchmark_B: Column B of the benchmark table, for the production route the default line names. Where the table gives different alloy grades of steel for the same CN code, the highest applies (Annex, point 5.1); for the goods here both rules give the same figure.
- CBAM factor: Directive 2003/87/EC, Article 10a(1a): 97.5% (2026), 95% (2027), 90% (2028), 77.5% (2029), 51.5% (2030), 39% (2031), 26.5% (2032), 14% (2033), none from 2034.
- correction factor: 100% for each year 2026 to 2030 (Implementing Decision (EU) 2026/1862, Article 1).

The floor at zero for each good is a modelling choice: the regulation computes the adjustment per good and sets no floor on it. It never binds for the 231 goods of the cost table; it binds only for calcined clay (TARIC 2507 00 80 80) from 2026 to 2029.

No certificate price is assumed in the module: cost is certificates times the price you supply. The cost table also shows euro per tonne at the three prices the Commission has published for 2026 (EUR 75.36, 75.28 and 82.32 for the first three quarters). No carbon price paid in Egypt is deducted.

```python
import cbam_egypt as C
C.for_cn8("3102 10 19", 10_000, 2026)     # 5244.5 certificates, urea
C.for_cn8("7601 10 90", 10_000, 2026)     # 6695.75, unwrought aluminium, not alloyed
C.for_cn8("7228 30 69", 1, 2026)          # 4.367325 per tonne, on the fallback default
C.benchmark_b("7228 30 69", "(C)/(F)", 2026)   # (1.613, 'route F')
C.basis(2027)                              # 'in force, update foreseen'
```

### How firm each year is
- 2026: every input is in force.
- 2027 to 2030: default values, mark-ups, factor and correction factor are in force. The benchmark table is in force too, but recital 10 of Implementing Regulation (EU) 2025/2620 foresees updated benchmarks for goods imported from 1 January 2027. None had been published on 29 November 2026, so these years use the current table and are flagged `in force, update foreseen`.
- 2031 to 2034: no benchmark and no correction factor has been set. The latest benchmark is carried forward and the correction factor is taken as 1. Flagged `carried forward`.
- A Commission proposal of 17 July 2026, COM(2026) 616, would slow the factor from 2028 and end free allocation in 2038 in place of 2034. It is a proposal. The module uses the Directive in force.

## Check it yourself
    python3 -m unittest discover -s tests          # offline test suite
    python3 scripts/validate.py                    # every figure, offline
    scripts/fetch_sources.sh sources               # download the Official Journal texts, the Commission's workbooks and price page, and Comext
    python3 scripts/validate.py --sources sources  # the same checks, back to the sources (needs lxml and openpyxl)
    python3 scripts/plant_faults.py --sources sources  # 22 data tests and up to five source tests

For the full replay use the Eurostat download used for the release. A newer download leaves one comparison untested. The script lists both dates and returns exit code 2. See [how to read the result](VALIDATION.md#when-eurostat-updates-the-download).

## What it is
One row for each of the 260 CN or TARIC lines in the EU Carbon Border Adjustment Mechanism (CBAM) default value tables, covering cement, iron and steel, aluminium, fertilisers and hydrogen. For each line:
- the official description, sector and aggregated goods category;
- the default value that applies to goods from Egypt (direct, indirect and total, tCO2e per tonne), and whether it comes from the Egypt table or the "Other countries and territories" table;
- the production route, where the default depends on it;
- the Column B benchmark and the certificates per tonne using the default;
- EU imports from Egypt in 2025 (tonnes and EUR), from Eurostat Comext.

61 lines have an Egypt-specific default; 119 lines had EU imports from Egypt in 2025. The lines sit at four code levels (165 CN8, 63 HS6, 27 HS4 and 5 TARIC), so compare or sum within one level only, or use the CN8 cost table, where each good appears once.

## Sources
- Default values: Commission Implementing Regulation (EU) 2025/2621, Annex I, as replaced by Implementing Regulation (EU) 2026/1740 of 20 July 2026 (OJ, 31 July 2026; applies from 1 January 2026).
- Benchmarks and the equation: Commission Implementing Regulation (EU) 2025/2620 (OJ, 22 December 2025), Annex, points 4, 5.1 and 5.3.
- CBAM factor: Directive 2003/87/EC, Article 10a(1a), as inserted by Directive (EU) 2023/959. Correction factor: Commission Implementing Decision (EU) 2026/1862.
- Certificate prices: European Commission, DG TAXUD, "Price of CBAM certificates".
- Trade: Eurostat Comext, dataset DS-045409, EU imports with partner Egypt, 2025, as updated on 13 November 2026.
- Legal base: Regulation (EU) 2023/956 as amended by Regulation (EU) 2025/2083.

All sources were read on 29 November 2026 from the EU Publications Office, the DG TAXUD website and the Eurostat API.

## Notes
- Emission figures and benchmarks are the published ones. Nothing was estimated; blanks are left blank. For years after the latest published benchmark, that benchmark is carried forward and flagged.
- Totals are as published in the regulation. Direct plus indirect can differ from the total by rounding (for example urea, 3102 10 19: 1.32 plus 0.08, total 1.39). The certificate calculation uses the total. For iron and steel, aluminium and hydrogen the total is the direct figure; only agglomerated iron ore (2601 12 00) carries an indirect figure there.
- Trade figures are at CN 8-digit level. The 5 TARIC (10-digit) lines have blank trade, because Comext does not publish below CN8. Three CN8 goods with 2025 imports sit above such lines (cement clinker 2523 10 00 is the large one); the summary gives their certificates as a range.
- Comext headings include small residual lines that are not given at CN8 (EUR 389 across the headings used here).
- The cost table assumes that 2025 volumes repeat and that every tonne is declared using the default value. A declarant may use verified actual emissions instead, and an importer whose imports of iron and steel, aluminium, fertilisers and cement do not exceed 50 tonnes in a calendar year is exempt. Per tonne it is the maximum number of certificates a declarant needs to surrender under the rules in force on 29 November 2026, penalties aside. It is not a forecast.
- Electricity is excluded: the regulation's electricity figures are IEA data under a non-commercial licence and are not republished here, and Comext records no EU imports of electricity from Egypt in 2025.
- This is a compilation of published figures for information. It is not legal or tax advice for any shipment. Check the 8-digit code with your customs broker.

## Licence and credit
Data and compilation: CC BY 4.0 (`LICENSE-DATA`). Code in `cbam_egypt/`, `scripts/` and `tests/`: MIT (`LICENSE`). Cite as: Omar Hamdy, "CBAM product codes and EU default values for Egypt, with 2025 EU imports from Egypt", version 2026-11-29, Zenodo, https://doi.org/10.5281/zenodo.23898571. Web version of the lines with the most trade: omarhamdy.com/guides/cbam-egypt-exporters/codes/ (it may lag behind this version). Underlying EU and Eurostat data follow their own reuse terms (Commission Decision 2011/833/EU; Eurostat copyright notice).

Compiled by Omar Hamdy (ORCID 0009-0007-6613-8968), omarhamdy.com.

**Use of AI tools.** The author used Anthropic's Claude (Fable 5.2 and other Claude models, Claude app, 2026) to read the legal texts, the Commission's workbooks and the trade data, write the original release code, draft the original text, edit the language and run the checks, among them a second, independent implementation and a fact check. The author chose the area of work, approved the scope and set the rules on sources and checks. He read the whole note and every change made to it, read the formula functions and the check lines of the validation script, and checked a sample by hand against the Official Journal, the Commission's price page and Eurostat: about thirty values, one equation and one recital. The public repository holds `scripts/validate.py`, which checks every figure taken from the sources against them and recomputes every derived figure, and `scripts/plant_faults.py`, which tested 27 changes with the original source files. All 27 were caught on 29 November 2026. ChatGPT assisted with a later change to distinguish a newer Eurostat download from a missed test. Anyone can run both scripts. The author is responsible for the content.

The views expressed are the author's own and do not represent any institution.

Source data: © European Union. EU legal texts and the Commission's Excel files, reuse authorised under Commission Decision 2011/833/EU. Eurostat Comext, reuse with acknowledgement of the source under Eurostat's copyright notice.
