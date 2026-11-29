#!/usr/bin/env bash
# Download the public sources this dataset is checked against.
#   scripts/fetch_sources.sh DIR
# Legal texts come from the EU Publications Office (the same Official Journal text that EUR-Lex shows).
set -euo pipefail
D="${1:?give a folder for the downloads}"
mkdir -p "$D/taxud" "$D/comext"
celex() { curl -sSL -H "Accept: application/xhtml+xml" -H "Accept-Language: eng" "http://publications.europa.eu/resource/celex/$1" -o "$D/$2.xhtml"; }
celex 32025R2620 r2620   # Implementing Regulation (EU) 2025/2620: free allocation adjustment and benchmarks
celex 32026R1740 r1740   # Implementing Regulation (EU) 2026/1740: Annexes I and IV of 2025/2621 replaced (default values)
celex 32025R2621 r2621   # Implementing Regulation (EU) 2025/2621: default values, as first adopted
celex 32026D1862 d1862   # Implementing Decision (EU) 2026/1862: cross-sectoral correction factor
celex 32025R2083 r2083   # Regulation (EU) 2025/2083: threshold, timing, choice between actual and default values
celex 32026R2498 r2498   # Implementing Regulation (EU) 2026/2498: carbon price paid in a third country
celex 32023L0959 l0959   # Directive (EU) 2023/959: Article 10a(1a) of Directive 2003/87/EC, the CBAM factor
celex 32023R0956 r0956   # Regulation (EU) 2023/956: the CBAM regulation
# The Commission's own workbooks, published for information on the DG TAXUD page "CBAM legislation and guidance"
curl -sSL "https://taxation-customs.ec.europa.eu/document/download/1c05d211-80cb-4aaa-8ef0-e08005a95d7e_en?filename=DV%20correcting%20act_final%20update_06.08.xlsx" -o "$D/taxud/dv_correcting_act_2026-08-06.xlsx"
curl -sSL "https://taxation-customs.ec.europa.eu/document/download/9877523c-2a02-4926-a211-aefae7cf6d0d_en?filename=CBAM%20Benchmarks_20260206.xlsx" -o "$D/taxud/cbam_benchmarks_20260206.xlsx"
# The Commission's page with the quarterly certificate prices
curl -sSL "https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/price-cbam-certificates_en" -o "$D/taxud/price_page.html"
# Eurostat Comext, DS-045409: EU imports from Egypt, 2025, value in euros and quantity in 100 kg, every product code
curl -sSL "https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?format=JSON&freq=A&reporter=EU&partner=EG&flow=1&indicators=VALUE_IN_EUROS&indicators=QUANTITY_IN_100KG&time=2025" -o "$D/comext/eg_2025.json"
ls -l "$D" "$D/taxud" "$D/comext"
