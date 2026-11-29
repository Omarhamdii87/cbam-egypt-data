# Data dictionary, version 2026-11-29

Units: tCO2e per tonne of good for default values and benchmarks; certificates per tonne (one certificate is one tonne of CO2e); euros; tonnes. Blank means the source gives no figure.

## cbam-cn-codes-egypt-2026.csv (260 lines; the JSON holds the same lines with sources and notes)

| Column | Meaning |
|---|---|
| `cn_code` | The code as printed in the default value tables: 4, 6, 8 or 10 digits |
| `code_digits` | The same code, digits only |
| `code_level` | `CN8`, `HS6 (all CN8 lines under it)`, `HS4 heading (all CN8 lines under it)` or `TARIC (10 digits)` |
| `sector` | Cement, Iron and steel, Aluminium, Fertilisers or Hydrogen |
| `aggregated_goods_category` | The aggregated goods category of the good |
| `description_official` | Official description of the code |
| `heading` | The four-digit heading and its description, where the line sits below one |
| `default_table_used` | `Egypt` or `Other countries and territories` (the fallback table) |
| `egypt_specific` | True where the figure comes from the Egypt table |
| `direct_tco2e_per_t`, `indirect_tco2e_per_t`, `total_tco2e_per_t` | Default values as published. The certificate calculation uses the total |
| `other_countries_total_tco2e_per_t` | The fallback table's total for the same code |
| `markup_2026`, `markup_2027`, `markup_2028_onwards` | Mark-up as a fraction |
| `default_with_markup_2026`, `default_with_markup_2027`, `default_with_markup_2028_onwards` | Total times one plus the mark-up |
| `production_route` | Route indicator of the default line, for example `(C)`, `(C)/(F)`, `(K)`; blank where none is given |
| `eu_imports_from_egypt_2025_eur`, `eu_imports_from_egypt_2025_tonnes` | EU imports from Egypt in 2025 for the code (Comext DS-045409). Blank for TARIC lines |
| `comext_code` | The Comext product code the trade figure was read from |
| `trade_note` | Note on the trade figure |
| `page` | Address of the line's page on the web version, where one exists. The web version follows its own data date: after Eurostat's revision, 7214 30 00 is above the page threshold and has no page yet |
| `fallback_minus_egypt` | Fallback total minus Egypt total, for lines with an Egypt-specific default |
| `benchmark_b_2026_27_min`, `benchmark_b_2026_27_max` | Lowest and highest Column B benchmark across the CN8 goods under the line, production years 2026 and 2027 |
| `benchmark_b_2028_30_min`, `benchmark_b_2028_30_max` | The same for production years 2028 to 2030 |
| `benchmark_status` | `one value` where every CN8 good under the line has the same benchmark, else `varies by CN8`. For a heading, the range is read across every CN8 row under it, including goods that have a line of their own (7610 90 is the one case) |
| `certificates_per_t_2026_min`, `certificates_per_t_2026_max` | Certificates per tonne using the default for 2026, at the highest and the lowest benchmark under the line |

## cbam-benchmarks-ir-2025-2620.csv (570 rows)

| Column | Meaning |
|---|---|
| `cn8` | CN 8-digit code |
| `description` | Description as printed in the benchmark table |
| `column_a_bmg_star` | Column A: benchmark used with actual emissions |
| `column_b_bmg` | Column B: benchmark used with default values |

A cell can hold several figures separated by semicolons. A letter in brackets is a production route: (A) grey clinker or cement, (B) white clinker or cement, (C) carbon steel from BF/BOF, (D) carbon steel from DRI/EAF, (E) carbon steel from scrap/EAF, (F) low alloy steel from BF/BOF, (G) low alloy steel from DRI/EAF, (H) low alloy steel from scrap/EAF, (J) high alloy steel from EAF, (K) primary aluminium, (L) secondary aluminium. A number in brackets is a period: (1) production years 2026 and 2027, (2) production years 2028 to 2030. A figure without a number holds for both periods.

## cbam-egypt-cn8-cost-table-2025-trade.csv (231 CN8 goods, then 5 TARIC rows)

| Column | Meaning |
|---|---|
| `cn8_or_taric` | The CN8 good; for the five TARIC rows, the 10-digit line |
| `comext_label` | Comext's label for the CN8 code |
| `default_line` | The line of the main table whose default applies: the longest code the good's code starts with |
| `code_level_of_default_line` | Level of that line |
| `sector` | Sector |
| `default_table_used` | `Egypt` or `Other countries and territories` |
| `default_total_tco2e_per_t` | The total default value that applies |
| `production_route` | Route indicator of the default line |
| `benchmark_b_2026_27`, `benchmark_b_2028_30` | Column B benchmark for the good and that route, by period |
| `benchmark_rule` | How the benchmark was chosen: by route, or one figure that does not depend on the route |
| `eu_imports_from_egypt_2025_eur`, `eu_imports_from_egypt_2025_tonnes` | EU imports from Egypt in 2025 for the good. Blank for TARIC rows |
| `certificates_per_t_2026` to `certificates_per_t_2034` | Certificates per tonne using the default, by import year. Exact to six decimals |
| `benchmark_basis_2026`, `benchmark_basis_2027`, `benchmark_basis_2031` | `in force`; `in force, update foreseen` (2027 to 2030); `carried forward` (2031 to 2034) |
| `eur_per_t_2026_at_Q1_price`, `eur_per_t_2026_at_Q2_price`, `eur_per_t_2026_at_Q3_price` | Certificates per tonne for 2026 times the certificate price published for that quarter (EUR 75.36, 75.28, 82.32) |
| `markup_share_of_2026_certificates` | Share of the 2026 certificates that exists only because of the mark-up |
| `parent_cn8`, `parent_cn8_imports_2025_eur`, `parent_cn8_imports_2025_tonnes` | For TARIC rows only: the CN8 code above the line and its trade, which is not split between the TARIC lines |
| `note` | Note |

## summary-2025-trade.json

| Key | Meaning |
|---|---|
| `what` | One sentence on what the totals mean |
| `version`, `trade_year`, `comext_dataset_updated` | Version of the dataset, year of the trade figures, update stamp of the Comext dataset |
| `cn8_goods_assigned_to_one_default_line` | Count, euros and tonnes of the 231 goods of the cost table |
| `certificates`, `certificates_from_markup` | Totals of the cost table by year, and the part that exists only because of the mark-up |
| `by_sector` | The same by sector, with the number of goods, euros and tonnes |
| `cn8_goods_split_only_at_taric_level` | The three CN8 goods whose default lines exist only at TARIC level, with the lowest and highest number of certificates for each year |
| `total_range_with_taric_goods` | Lowest and highest total by year once those three goods are added |
| `all_cn8_goods_with_imports` | Count, euros and tonnes of all 234 goods |
| `certificate_prices_2026_eur` | The three certificate prices published for 2026 |
| `top_cn8_goods_by_2026_certificates` | The fifteen goods with the most certificates for 2026 |

## Header of cbam-cn-codes-egypt-2026.json

`dataset`, `version`, `retrieved`, `trade_year`, `comext_dataset_updated`: what the file is and when its sources were read. `sources`: the numbered sources (S1 to S12) that the lines refer to. `markup_schedule`, `cbam_factor`, `cross_sectoral_correction_factor`, `certificate_prices_2026_eur`: the terms of the calculation. `route_codes`, `route_note`: the meaning of the route indicators. `egypt_exports_flag_rule`, `units`, `excluded`, `page_threshold_eur`: notes on the trade flag, units, what is left out, and when a line has a page on the web version. `counts`: number of lines, of Egypt-specific defaults, of lines with 2025 imports and of lines with a page. `licence`, `licence_url`, `compiled_by`. `codes`: the 260 lines.

## comext-ds-045409-eg-2025-extract.csv

| Column | Meaning |
|---|---|
| `product` | Comext product code: 4, 6 or 8 digits; codes ending in `XX` are Comext's residual lines |
| `label` | Comext's label |
| `value_in_euros` | EU imports from Egypt, 2025, euros |
| `quantity_in_100kg` | The same in 100 kg |
| `comext_dataset_updated` | Update stamp of the Comext dataset when read |
