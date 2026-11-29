# CBAM product codes, default values and benchmarks for Egypt: an open dataset with a cost-per-tonne table

Data note. Version 2026-11-29.

Omar Hamdy

Independent researcher, Cairo, Egypt. ORCID 0009-0007-6613-8968. omarhamdy.com

Dataset: https://doi.org/10.5281/zenodo.23898571 (all versions). Code and checks: https://github.com/Omarhamdii87/cbam-egypt-data. Licence: data CC BY 4.0, code MIT.

## Abstract

Goods in six sectors imported into the EU since 1 January 2026 carry an obligation under the Carbon Border Adjustment Mechanism (CBAM): the authorised CBAM declarant, who is the importer or its indirect customs representative, surrenders certificates for the emissions embedded in the goods. For goods imported in 2026, certificates go on sale on 1 February 2027 and must be surrendered by 30 September 2027. An importer whose imports of iron and steel, aluminium, fertilisers and cement do not exceed 50 tonnes in a calendar year is exempt. Embedded emissions are declared either from verified data for the installation or from default values, which the European Commission publishes by country and product and to which a mark-up is added.

This note describes an open dataset that sets out the default-value method for Egypt. For each of the 260 product lines in five of the six sectors (electricity is left out), it gives the default value that applies to goods from Egypt, the table it comes from, the production route, the EU benchmark that is subtracted, and the EU's imports from Egypt in 2025. A second table works at the 8-digit level of the Combined Nomenclature (CN8): for each of the 231 CN8 goods imported from Egypt in 2025 and covered by a single default line, it gives certificates per tonne for 2026 to 2034 and euros per tonne at the certificate prices published for 2026. Three more goods, whose default lines exist only at the 10-digit TARIC level, are given as a range. Emission figures and benchmarks are the published ones. For years after the latest published benchmark, that benchmark is carried forward and flagged. A validation script reads the Official Journal, the Commission's workbooks and price page and the Eurostat download again; it checks every figure taken from them and recomputes every derived figure.

Keywords: CBAM; carbon border adjustment; embedded emissions; default values; benchmarks; Egypt; trade; open data. JEL: F14, F18, Q56, Q58.

## 1. Why this dataset

The number of certificates due on a tonne of imported goods rests on the embedded emissions declared for the good, the EU benchmark for it and the share of that benchmark still allocated free to EU producers (the CBAM factor). When an importer uses default values, all of these are public. They are spread over several legal acts. The default values sit in one annex, keyed by customs codes at four levels of detail. The benchmarks sit in another, keyed at eight digits and by production route. The CBAM factors sit in a directive. None of them sits next to the trade figures that show which lines matter for a given country.

The dataset joins them for Egypt in one table and names the source of every figure. It is meant for exporters in Egypt and their EU buyers, who need to know what a declaration using default values costs per tonne before deciding whether verified data are worth collecting; for customs brokers and advisers who are asked that question; and for researchers who compare Egypt's defaults with the table for "Other countries and territories" (here, the fallback table) or need a clean country file.

## 2. The rules the dataset applies

**Timing and scope.** Goods imported from 1 January 2026 fall under the definitive period. The declaration for a calendar year and the surrender of certificates are due by 30 September of the following year, first on 30 September 2027, for goods imported in 2026 (Regulation (EU) 2023/956, Articles 6(1) and 22(1), as amended by Regulation (EU) 2025/2083). Certificates are sold from 1 February 2027 (Article 20(1)). An importer is exempt while the net mass of its imports of iron and steel, aluminium, fertilisers and cement does not exceed 50 tonnes in a calendar year; once it passes that threshold, every import of the year counts. The threshold does not apply to hydrogen or electricity (Article 2a and Annex VII).

**Two methods.** Embedded emissions are determined from actual emissions or by reference to default values (Article 7(2), as replaced). The dataset covers the second method only.

**The calculation using default values.** Per tonne of a good:

    certificates = max(0, default × (1 + mark-up) − CBAM factor × correction factor × benchmark)

The default is the total default value in tCO2e per tonne. The benchmark is Column B of the benchmark table, the column used with default values (Implementing Regulation (EU) 2025/2620, Annex, point 4). Table 1 gives the other terms by year. Nothing is deducted here for a carbon price paid in the country of origin. The floor at zero for each good is a modelling choice: the regulation computes the adjustment per good and sets no floor on it. It does not bind for any of the 231 CN8 goods in the cost table. It binds only for calcined clay, a TARIC line, from 2026 to 2029.

Table 1. Terms of the calculation by import year. Sources: mark-up, Implementing Regulation (EU) 2025/2621, Annex I, as replaced by (EU) 2026/1740; factor in force, Directive 2003/87/EC, Article 10a(1a); proposal, COM(2026) 616 final of 17 July 2026; correction factor, Implementing Decision (EU) 2026/1862, Article 1. All read on 29 November 2026.

| Import year | Mark-up (fertilisers: 1% every year) | CBAM factor in force | Factor in the Commission's proposal (not law) | Correction factor | Benchmark |
|---|---|---|---|---|---|
| 2026 | 10% | 97.5% | 97.5% | 100% | In force |
| 2027 | 20% | 95% | 95% | 100% | In force, update foreseen |
| 2028 | 30% | 90% | 91.5% | 100% | In force, update foreseen |
| 2029 | 30% | 77.5% | 81% | 100% | In force, update foreseen |
| 2030 | 30% | 51.5% | 59% | 100% | In force, update foreseen |
| 2031 | 30% | 39% | 48% | Not set; taken as 100% | Carried forward |
| 2032 | 30% | 26.5% | 37.5% | Not set; taken as 100% | Carried forward |
| 2033 | 30% | 14% | 27% | Not set; taken as 100% | Carried forward |
| 2034 | 30% | None (no free allocation) | 15% (to 2037; none from 2038) | Not set; taken as 100% | Carried forward |

The dataset uses the factor in force. The proposal of 17 July 2026 would slow the phase-out from 2028 and bring the factor to zero in 2038 in place of 2034; it is shown so that readers can see what would change.

**How firm each year is.** For 2026 every term is in force. For 2027 to 2030 the benchmark table is in force, but recital 10 of Implementing Regulation (EU) 2025/2620 says that the 2026 benchmarks rest on estimates and that updated ones should apply to goods imported from 1 January 2027. No amending act had been published by 29 November 2026, so the current table is used; a change of 1% in every benchmark would move the 2027 total for the goods in Table 3 (a year the table does not show) by about 48.8 thousand certificates (0.8%). For 2031 to 2034 neither a benchmark nor a correction factor has been set. The latest benchmark is carried forward and the correction factor is taken as 100%; both are assumptions. The cost table labels each period: in force (2026); in force, update foreseen (2027 to 2030); carried forward (2031 to 2034).

**Certificate prices.** For 2026 the Commission publishes one price per quarter, which applies to goods imported in that quarter: EUR 75.36 for the first quarter (published 7 April 2026), EUR 75.28 for the second (6 July 2026) and EUR 82.32 for the third (5 October 2026). The fourth is due on 4 January 2027. From 2027 the price is published weekly.

## 3. Sources

| Source | Used for |
|---|---|
| Commission Implementing Regulation (EU) 2025/2621 of 16 December 2025, Annex I, as replaced by Implementing Regulation (EU) 2026/1740 of 20 July 2026 (OJ L, 31 July 2026; in force 3 August 2026; applies from 1 January 2026) | Default values for Egypt and for "Other countries and territories", production routes, mark-ups. The correcting act replaced Annexes I and IV and removed the mark-up columns |
| Commission Implementing Regulation (EU) 2025/2620 of 16 December 2025 (OJ L, 22 December 2025), Annex, points 4, 5.1 and 5.3 | The calculation using default values, the rule for choosing a benchmark and the benchmark table (570 CN8 rows, Column A and Column B) |
| Directive 2003/87/EC, Article 10a(1a), as inserted by Directive (EU) 2023/959 | CBAM factor |
| Commission Implementing Decision (EU) 2026/1862 of 23 July 2026, Article 1 | Cross-sectoral correction factor, 2026 to 2030 |
| Regulation (EU) 2023/956 as amended by Regulation (EU) 2025/2083 | Timing, threshold, the two methods |
| Commission Implementing Regulation (EU) 2025/2547 of 10 December 2025 (OJ L, 22 December 2025), Article 7(1) | The year of import taken as the year of production |
| European Commission, DG TAXUD, "Price of CBAM certificates" | Certificate prices for 2026 |
| European Commission workbooks "DV correcting act_final update_06.08.xlsx" (version 2, 6 August 2026) and "CBAM Benchmarks_20260206.xlsx" | Second reading of the default values and the benchmarks, for validation only |
| Eurostat Comext, dataset DS-045409, reporter EU, partner Egypt, imports, 2025, as updated on 13 November 2026 | Trade in euros and tonnes |

Legal texts were read from the EU Publications Office, which publishes the Official Journal.

## 4. Method

1. **Lines.** Every code that carries a figure in the Egypt table or in the table for "Other countries and territories" is listed once: 260 lines. They sit at four code levels: 165 at the 8-digit level of the Combined Nomenclature (CN8), 63 at the 6-digit level of the Harmonized System (HS6), 27 at its 4-digit level (HS4) and 5 at the 10-digit level of TARIC, the EU's integrated tariff. The level is a column in the file. Electricity is left out for two reasons: the regulation's electricity figures are International Energy Agency data under a non-commercial licence, and Comext records no EU imports of electricity from Egypt in 2025.
2. **Which table.** The Egypt table is read first. Where Egypt has no figure for a code, the figure for "Other countries and territories" (the fallback table) applies, as the opening text of Annex I provides. The table used is recorded for each line, and the fallback figure is kept beside the Egypt figure.
3. **Figures.** Direct, indirect and total default values are copied as published. The calculation uses the total. For iron and steel, aluminium and hydrogen the total is the direct figure and no indirect figure is given. The one exception is agglomerated iron ore (2601 12 00), which has an indirect figure included in its total. Cement and fertiliser lines carry an indirect figure included in the total.
4. **Route and benchmark.** The production route named by the default line is recorded, with its route indicator (a letter). For each CN8 good the Column B benchmark is read for that route. Where the table gives different alloy grades of steel for the same CN code, the highest benchmark for the production year applies (Implementing Regulation (EU) 2025/2620, Annex, point 5.1); for the goods in this dataset that rule and the route indicator lead to the same figure. Where no route is indicated, the benchmark does not depend on the route (opening text of Annex I to Implementing Regulation (EU) 2025/2621, as replaced). Some rows give one figure for production years 2026 and 2027 and another for 2028 to 2030. The tables treat the year of import as the year of production, which Implementing Regulation (EU) 2025/2547, Article 7(1), sets for 2026 and presumes for later years.
5. **Trade.** EU imports from Egypt in 2025, in euros and in 100 kg, come from one query to the Comext API and are matched to the lines by code. Comext publishes nothing below CN8, so the 5 TARIC lines have no trade figure and the figure for the parent CN8 code is given for reference.
6. **Cost table.** Each CN8 good with 2025 imports is assigned to the most detailed default line that covers its code, so each good appears once: 231 goods. The table gives the default, the benchmark and the rule used to choose it, certificates per tonne for 2026 to 2034 and euros per tonne at the three prices published for 2026. Three more CN8 goods with 2025 imports have default lines only at TARIC level: cement clinker (2523 10 00), other hydraulic cements (2523 90 00) and kaolinic clays (2507 00 80). Their trade cannot be split between the TARIC lines, so their certificates are given as a range, in section 6 and in `summary-2025-trade.json`.

## 5. What is in the files

| File | Content |
|---|---|
| `data/cbam-cn-codes-egypt-2026.csv` and `.json` | The 260 lines: code, level, description, sector, default values, table used, fallback figure, route, benchmark, certificates per tonne using the default, 2025 imports. The JSON adds sources and notes per line |
| `data/cbam-benchmarks-ir-2025-2620.csv` | The benchmark table: 570 CN8 rows, both columns |
| `data/cbam-egypt-cn8-cost-table-2025-trade.csv` | The cost table: 231 goods and 5 TARIC rows |
| `data/summary-2025-trade.json` | Totals by year and sector |
| `data/comext-ds-045409-eg-2025-extract.csv` | The Comext figures used |
| `data/DATA_DICTIONARY.md` | The columns and keys of each file |
| `cbam_egypt/`, `tests/`, `scripts/`, `validation/` | The formula as a Python module, 26 unit tests, the scripts that download the sources and check every figure, and the default tables as read from the Official Journal |

Table 2 counts the lines by sector.

Table 2. The 260 lines by sector: the table each default comes from, and the lines with 2025 imports.

| Sector | Lines | On the Egypt table | On the fallback table | Lines with 2025 imports from Egypt |
|---|---|---|---|---|
| Iron and steel | 200 | 3 | 197 | 78 |
| Fertilisers | 27 | 27 | 0 | 19 |
| Aluminium | 24 | 24 | 0 | 19 |
| Cement | 8 | 6 | 2 | 3 |
| Hydrogen | 1 | 1 | 0 | 0 |
| Total | 260 | 61 | 199 | 119 |

Of the 61 Egypt-specific defaults, 59 are below the fallback figure for the same code and 2 are equal to it.

## 6. What the tables show

The figures in this section answer one question: how many certificates would be due if the EU imported the same goods from Egypt as in 2025 and every tonne were declared using default values. Because a declarant may always use default values (Article 7(2)), the figure per tonne is the maximum number of certificates a declarant needs to surrender for a good under the rules in force, penalties aside. It is not a forecast: volumes change, small importers are exempt and a declarant with verified data may declare lower emissions. Table 3 gives the totals by sector and Table 4 the 12 goods with the most certificates. In both tables the 2034 column is the figure under current law, when free allocation has ended and the whole default with its mark-up is charged.

Table 3. CN8 goods with 2025 imports from Egypt, by sector, every tonne declared using the default value. Certificates in thousands. Sources: Comext DS-045409 (update of 13 November 2026); default values, benchmarks and factors as in section 3; computed on 29 November 2026.

| Sector | CN8 goods | Imports 2025, EUR million | Imports 2025, kt | Certificates 2026 | of which mark-up | Certificates 2028 | of which mark-up | Certificates 2034 |
|---|---|---|---|---|---|---|---|---|
| Iron and steel | 169 | 557.4 | 913.1 | 3,175.5 | 406.7 | 4,129.5 | 1,220.1 | 5,287.3 |
| Fertilisers | 19 | 1,525.0 | 3,764.3 | 2,019.3 | 51.3 | 2,262.4 | 51.3 | 5,180.5 |
| Aluminium | 40 | 615.3 | 231.3 | 314.8 | 58.4 | 456.7 | 175.1 | 758.7 |
| Cement | 3 | 31.9 | 296.8 | 216.3 | 39.8 | 313.0 | 119.5 | 518.0 |
| All 231 goods | 231 | 2,729.6 | 5,205.6 | 5,725.9 | 556.2 | 7,161.6 | 1,566.1 | 11,744.5 |

Cement clinker is not in Table 3. The EU imported 1,350.0 kt of it from Egypt in 2025 (EUR 58.4 million), and its default depends on a split between white and grey clinker that trade statistics do not show. For 2026 it would add 844.4 thousand certificates if all of it were white clinker and 1,009.3 thousand if all of it fell under the residual line, other clinker including grey. With clinker and the two other goods whose default lines exist only at TARIC level, the total for 2026 lies between 6.57 and 6.74 million certificates, for 2028 between 8.45 and 8.58 million, and for 2034, under current law and with the latest benchmark carried forward, between 13.97 and 14.08 million.

Four things stand out in the files.

- **The fallback table carries most of the steel.** Egypt has its own default for 3 of the 200 iron and steel lines. The other 197 use the figure for "Other countries and territories". Where a steel default on that table names a route, it is the blast-furnace route (route indicators C and F). With default values the route named in the table applies (Implementing Regulation (EU) 2025/2620, Annex, point 5.1), so a mill on another route would need to declare actual emissions. Lines on the fallback table account for 55.5% of the 2026 certificates in Table 3.
- **Two steel goods account for more than half of the steel certificates.** Hot-rolled bars and rods of alloy steel (7228 30 69) and ribbed bars of iron or non-alloy steel (7214 20 00) account for 36.3% and 20.3%, respectively, of the iron and steel certificates for 2026.
- **The mark-up grows.** It accounts for 556.2 thousand certificates in 2026 (9.7% of the Table 3 total) and 1,566.1 thousand in 2028 (21.9%).
- **Using the default, clinker certificates cost more than the clinker.** A tonne of clinker needs 0.6255 (white) or 0.7477 (other, including grey) certificates in 2026, which is EUR 51.49 or EUR 61.55 at the third-quarter price. Comext's figures give an average unit value of EUR 43.2 per tonne for the clinker the EU imported from Egypt in 2025.

Table 4. The 12 CN8 goods with the most certificates for 2026, every tonne declared using the default value. The 12 account for 77.0% of the certificates in Table 3. Benchmark B is in tCO2e per tonne; the euro column uses the third-quarter price of EUR 82.32. Sources as for Table 3.

| CN8 | Good | Default, tCO2e/t (table) | Benchmark B | Certificates per tonne, 2026 | Certificates per tonne, 2028 | Certificates per tonne, 2034 | EUR per tonne, 2026 | Imports 2025, kt | Certificates 2026, thousand |
|---|---|---|---|---|---|---|---|---|---|
| 3102 10 19 | Urea, over 45% nitrogen on the dry product | 1.39 (Egypt) | 0.902 | 0.5245 | 0.5921 | 1.4039 | 43.17 | 2,817.7 | 1,477.7 |
| 7228 30 69 | Hot-rolled bars and rods of alloy steel other than stainless, round, under 80 mm | 5.4 (fallback) | 1.613; 1.446 from 2028 | 4.3673 | 5.7186 | 7.0200 | 359.52 | 263.9 | 1,152.7 |
| 7214 20 00 | Ribbed bars and rods of iron or non-alloy steel | 3.996 (fallback) | 1.364 | 3.0657 | 3.9672 | 5.1948 | 252.37 | 210.6 | 645.6 |
| 7210 49 00 | Flat-rolled iron or non-alloy steel, 600 mm or wider, zinc-coated other than electrolytically, not corrugated | 4.101 (fallback) | 1.491 | 3.0574 | 3.9894 | 5.3313 | 251.68 | 72.5 | 221.7 |
| 3102 40 10 | Ammonium nitrate mixed with calcium carbonate or other inorganic non-fertilising substances, 28% nitrogen or less | 2.05 (Egypt) | 0.688 | 1.3997 | 1.4513 | 2.0705 | 115.22 | 99.1 | 138.7 |
| 7208 27 00 | Hot-rolled coil of iron or non-alloy steel, 600 mm or wider, under 3 mm, pickled | 4.049 (fallback) | 1.37 | 3.1182 | 4.0307 | 5.2637 | 256.69 | 42.8 | 133.3 |
| 7208 39 00 | Hot-rolled coil of iron or non-alloy steel, 600 mm or wider, under 3 mm, not pickled | 4.049 (fallback) | 1.37 | 3.1182 | 4.0307 | 5.2637 | 256.69 | 42.4 | 132.3 |
| 2523 29 00 | Portland cement, other than white | 1.29 (Egypt) | 0.666 | 0.7697 | 1.0776 | 1.6770 | 63.36 | 141.1 | 108.6 |
| 2523 21 00 | White Portland cement | 1.39 (Egypt) | 0.859 | 0.6915 | 1.0339 | 1.8070 | 56.92 | 155.7 | 107.6 |
| 7213 91 49 | Hot-rolled bars and rods in coils, iron or non-alloy steel, round, under 14 mm, over 0.06% and under 0.25% carbon | 3.996 (fallback) | 1.364 | 3.0657 | 3.9672 | 5.1948 | 252.37 | 32.5 | 99.7 |
| 7208 37 00 | Hot-rolled coil of iron or non-alloy steel, 600 mm or wider, 4.75 mm to under 10 mm, not pickled | 4.049 (fallback) | 1.37 | 3.1182 | 4.0307 | 5.2637 | 256.69 | 30.6 | 95.5 |
| 7208 38 00 | Hot-rolled coil of iron or non-alloy steel, 600 mm or wider, 3 mm to under 4.75 mm, not pickled | 4.049 (fallback) | 1.37 | 3.1182 | 4.0307 | 5.2637 | 256.69 | 29.8 | 92.9 |

Two worked examples. An import of 10,000 tonnes of unwrought aluminium, not alloyed (7601 10 90, Egypt default 1.87, benchmark 1.423 for primary aluminium, route indicator K) needs 6,696 certificates for 2026 and, under current law, 24,310 for 2034. Aluminium alloy plate of 6 mm or more (7606 12 99, Egypt default 3.624, benchmark 1.485, route indicator K) needs 2.5385 certificates per tonne for 2026. The default for both sits on a four-digit heading (7601 and 7606), but the benchmark belongs to the CN8 good and its route, so the cost table works at that level.

## 7. Technical validation

Each kind of figure was compared with its source of record and with a second reading (Table 5). The scripts are in the repository, and `VALIDATION.md` lists the commands.

Table 5. Validation checks run on 29 November 2026: the figures checked, what they were compared with and the result.

| Figures | Compared with | Result |
|---|---|---|
| Default values, table used, fallback figure and route, 260 lines | The Official Journal tables of Implementing Regulation (EU) 2026/1740 (Egypt: 67 rows; fallback table: 283 rows), read by script; and the Commission's default values workbook | No difference between the Official Journal and the workbook in 350 rows; no difference between the dataset and the Official Journal in 260 lines |
| Benchmarks, 570 rows, both columns | The Official Journal table of Implementing Regulation (EU) 2025/2620, read by script; and the Commission's benchmarks workbook | No difference |
| Trade, 255 lines with a Comext code | The raw response of the Comext API, compared product by product and joined again by script | Every line equal. Each heading equals the sum of its CN8 goods plus Comext's residual lines, which total EUR 389 |
| Mark-ups, CBAM factor, correction factor and certificate prices | The legal texts and the Commission's price page, read again by script | No difference |
| Certificates per tonne and euros per tonne, 236 rows | The arithmetic written a second time, outside the module; 26 unit tests | No difference to six decimal places; the totals in the summary file equal the sum of the table |
| The whole calculation, 231 goods | A second implementation written from the legal texts and the raw Comext response, without sight of the code in the repository | The same default line, table, route, benchmark and certificates per tonne for every good; yearly totals equal to the nearest certificate |

The first release used Eurostat's update of 16 October 2026. Eurostat has since revised its 2025 data: the figures for 16 lines changed, 3 of them by more than 2% (3102 10 12, 7214 30 00 and 7228 50). No default value changed between the two releases.

## 8. Usage notes and limits

- **Default values are one of two methods.** A declarant with verified data for the installation may declare actual emissions. That method uses Column A of the benchmark table and treats precursors separately; it is outside this dataset, which says nothing about the actual emissions of any producer.
- **What the calculation leaves out.** The 50-tonne threshold; any reduction for a carbon price paid in the country of origin (Implementing Regulation (EU) 2026/2498 sets the rules and does not mention Egypt); the rules on evidence for actual indirect emissions; and the certificate price after the third quarter of 2026.
- **Later years are less firm.** Benchmarks for goods imported from 1 January 2027 are due to be updated. Benchmarks and the correction factor after 2030 are not set. A proposal to change the factor from 2028 is before the co-legislators. The cost table labels each period.
- **Volumes are those of 2025.** The totals are calculated from one year of trade.
- **Code levels.** The 260 lines mix four levels, and a code and one of its sub-codes can both appear (7610 90 and 7610 90 90, for example). To avoid double counting, sum within one level only, or use the cost table, where each CN8 good appears once.
- **Classification.** Which line a shipment falls under is a customs question. The cement lines turn on a TARIC split that the trade data do not show.
- **Not advice.** The dataset compiles published figures. It is not legal or tax advice for any shipment.

## 9. Related work

The Commission publishes the default values for all countries, and the benchmarks, as workbooks, for information; the Official Journal holds the legal text. Open transcriptions for all countries exist; one, the repository `vedacta/cbam-default-values` (vedacta, 2026), describes itself as covering 121 countries and every CN code. Two bodies of work estimate exposure across countries. The World Bank's CBAM exposure indices (World Bank, 2023a, 2023b) combine emission intensities with trade at HS6 level for 2019 and an assumed carbon price of USD 100 per tonne. An IMF working paper on the Middle East and Central Asia (Abdou et al., 2025) puts the region's burden at USD 1.7 billion a year.

This dataset is narrower. It covers one country, keeps each default at the code level at which the regulation sets it and names the table each default comes from. It reads the benchmark for each CN8 good under the rule in the regulation, uses the latest full year of trade at CN8 level and includes the scripts that check each figure. It makes no claim about the wider economy.

## 10. Availability, versions and checksums

The version of record is on Zenodo under the DOI above, which resolves to the latest version; the first release is version 2026-11-02 (https://doi.org/10.5281/zenodo.23898572). The repository on GitHub holds the same files with the code, tests and scripts. A mirror of the data files is kept on Hugging Face (`omarhamdym/cbam-egypt-defaults`) and may lag behind Zenodo. A web version of the lines with the most trade is at omarhamdy.com/guides/cbam-egypt-exporters/codes/; it may also lag behind this version.

SHA-256 of the data files in version 2026-11-29:

| File | SHA-256 |
|---|---|
| `cbam-benchmarks-ir-2025-2620.csv` | `f68ec5900988c357e235a9725e72830de74960f85e9501a667c18fa3933b45d9` |
| `cbam-cn-codes-egypt-2026.csv` | `27951c9639f5f5ac8e1fd1a7550facadb532f25986c9263a26d3a7d526382d90` |
| `cbam-cn-codes-egypt-2026.json` | `ff91f0ba826d29a43c06d19afffae5eb72d26775a0be7fdca572ed66071f9449` |
| `cbam-egypt-cn8-cost-table-2025-trade.csv` | `bd834d80903dc69ca4ff064f7948dcd1a57b89b4574d3ba83bd4253e2c4fd28a` |
| `comext-ds-045409-eg-2025-extract.csv` | `6ad2f7b1d5383f20851469bcb6497a4a25cd1fa98a95cc60c7993a27d7d941ac` |
| `summary-2025-trade.json` | `90b20ba4d625764e22eebdc02209767bb6e79e7ffab372603ae97fe3b811b69a` |

Cite the dataset as: Hamdy, O. (2026). CBAM product codes and EU default values for Egypt, with 2025 EU imports from Egypt (version 2026-11-29) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.23898571

## Statements

**Use of AI tools.** The author used Anthropic's Claude (Fable 5.2 and other Claude models, Claude app, 2026) to read the legal texts, the Commission's workbooks and the trade data, write all the code, draft all the text, edit the language and run the checks, among them a second, independent implementation and a fact check. The author chose the area of work, approved the scope and set the rules on sources and checks. He read the whole note and every change made to it, read the formula functions and the check lines of the validation script, and checked a sample by hand against the Official Journal, the Commission's price page and Eurostat: about thirty values, one equation and one recital. The public repository holds `scripts/validate.py`, which checks every figure taken from the sources against them and recomputes every derived figure, and `scripts/plant_faults.py`, which plants 27 wrong figures to test that script; all 27 are caught. Anyone can run both scripts. The author is responsible for the content.

**Competing interests and funding.** The author works in sustainable finance for a bank in Egypt. The dataset was compiled in a personal capacity from public sources only, and no funding was received.

**Disclaimer.** The views expressed are the author's own and do not represent any institution.

**Source data.** © European Union. EU legal texts and the Commission's workbooks are reused under Commission Decision 2011/833/EU. Eurostat Comext data are reused with acknowledgement of the source.

## References

Abdou, M., Dudu, H., Gerling, K. and Kadissi, D. (2025). Macroeconomic Exposure to the EU's Carbon Border Adjustment Mechanism: The Case of the Middle East and Central Asia. IMF Working Paper WP/25/182. https://doi.org/10.5089/9798229025614.001

European Commission (2025). Commission Implementing Regulation (EU) 2025/2547 of 10 December 2025 laying down rules for the application of Regulation (EU) 2023/956 as regards the methods for the calculation of emissions embedded in goods. OJ L, 2025/2547, 22.12.2025. http://data.europa.eu/eli/reg_impl/2025/2547/oj

European Commission (2025). Commission Implementing Regulation (EU) 2025/2620 of 16 December 2025 laying down rules for the application of Regulation (EU) 2023/956 as regards the calculation of the free allocation adjustment to the number of CBAM certificates to be surrendered. OJ L, 2025/2620, 22.12.2025. http://data.europa.eu/eli/reg_impl/2025/2620/oj

European Commission (2025). Commission Implementing Regulation (EU) 2025/2621 of 16 December 2025 laying down rules for the application of Regulation (EU) 2023/956 as regards the establishment of default values. OJ L, 2025/2621, 31.12.2025. http://data.europa.eu/eli/reg_impl/2025/2621/oj

European Commission (2026). Commission Implementing Regulation (EU) 2026/1740 of 20 July 2026 correcting Implementing Regulation (EU) 2025/2621 as regards Annexes I and IV thereto. OJ L, 2026/1740, 31.7.2026. http://data.europa.eu/eli/reg_impl/2026/1740/oj

European Commission (2026). Commission Implementing Decision (EU) 2026/1862 of 23 July 2026 determining the uniform cross-sectoral correction factor for the adjustment of free allocations of emission allowances for the period 2026 to 2030. OJ L, 2026/1862, 24.7.2026. http://data.europa.eu/eli/dec_impl/2026/1862/oj

European Commission (2026). Commission Implementing Regulation (EU) 2026/2498 of 5 November 2026 laying down rules for the application of Regulation (EU) 2023/956 as regards the conversion of the carbon price paid in a third country into a corresponding reduction in the number of CBAM certificates to be surrendered, the evidence of payment of that carbon price, the qualifications of the independent person and conditions to ascertain its independence and qualifications. OJ L, 2026/2498, 16.11.2026. http://data.europa.eu/eli/reg_impl/2026/2498/oj

European Commission (2026). Proposal for a Directive amending Directive 2003/87/EC and Decision (EU) 2015/1814 as regards driving competitiveness and cost-effective decarbonisation. COM(2026) 616 final, 17.7.2026.

European Commission, DG TAXUD (2026). Price of CBAM certificates. https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/price-cbam-certificates_en

European Commission, DG TAXUD (2026). Workbooks "DV correcting act_final update_06.08.xlsx" (version 2, 6 August 2026) and "CBAM Benchmarks_20260206.xlsx", published for information. https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/cbam-legislation-and-guidance_en

European Union (2023). Regulation (EU) 2023/956 of 10 May 2023 establishing a carbon border adjustment mechanism. OJ L 130, 16.5.2023, p. 52. http://data.europa.eu/eli/reg/2023/956/oj

European Union (2023). Directive (EU) 2023/959 of 10 May 2023 amending Directive 2003/87/EC establishing a system for greenhouse gas emission allowance trading within the Union and Decision (EU) 2015/1814 concerning the establishment and operation of a market stability reserve for the Union greenhouse gas emission trading system. OJ L 130, 16.5.2023, p. 134. http://data.europa.eu/eli/dir/2023/959/oj

European Union (2025). Regulation (EU) 2025/2083 of 8 October 2025 amending Regulation (EU) 2023/956 as regards simplifying and strengthening the carbon border adjustment mechanism. OJ L, 2025/2083, 17.10.2025. http://data.europa.eu/eli/reg/2025/2083/oj

Eurostat (2026). EU trade since 1988 by HS2-4-6 and CN8 (Comext, DS-045409). Update of 13 November 2026. https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409

vedacta (2026). cbam-default-values. GitHub repository, last change 29 October 2026. https://github.com/vedacta/cbam-default-values

World Bank (2023a). Relative CBAM Exposure Index, 15 June 2023. https://www.worldbank.org/en/data/interactive/2023/06/15/relative-cbam-exposure-index

World Bank (2023b). Technical Note for the CBAM Exposure Index, 15 June 2023. https://www.worldbank.org/en/topic/trade/brief/technical-note-for-the-cbam-exposure-index
