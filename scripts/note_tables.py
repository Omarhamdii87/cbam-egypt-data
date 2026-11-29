"""Print every figure and table quoted in the data note, straight from the files in data/. Run from the repository root:

    python3 scripts/note_tables.py
"""
import csv, json, os, statistics
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ds = json.load(open(os.path.join(ROOT, "data", "cbam-cn-codes-egypt-2026.json"), encoding="utf-8"))
codes = ds["codes"]
summ = json.load(open(os.path.join(ROOT, "data", "summary-2025-trade.json"), encoding="utf-8"))
table = list(csv.DictReader(open(os.path.join(ROOT, "data", "cbam-egypt-cn8-cost-table-2025-trade.csv"), encoding="utf-8")))
traded = [r for r in table if r["eu_imports_from_egypt_2025_eur"] != ""]
f = lambda x: format(int(round(x)), ",")
SECT = ["Iron and steel", "Fertilisers", "Aluminium", "Cement", "Hydrogen"]

print("## A. Lines by sector")
print("| Sector | Lines | Egypt-specific default | Fallback table | Lines with 2025 imports |\n|---|---|---|---|---|")
for s in SECT + ["Total"]:
    cs = [c for c in codes if s == "Total" or c["sector"] == s]
    print("| %s | %d | %d | %d | %d |" % (s, len(cs), sum(c["default_values"]["egypt_specific"] for c in cs), sum(not c["default_values"]["egypt_specific"] for c in cs), sum(bool(c.get("egypt_exports_2025")) for c in cs)))
print("\nLines by code level:", dict(Counter(c["code_level"] for c in codes)))
print("Benchmark status:", dict(Counter(c["benchmark_b"]["status"] for c in codes)))
eg = [c for c in codes if c["default_values"]["egypt_specific"]]
gap = [c["fallback_minus_egypt_tco2e_per_t"] for c in eg if c["fallback_minus_egypt_tco2e_per_t"] is not None]
print("Egypt-specific lines: %d; fallback higher %d, equal %d, lower %d; median gap %.3f; largest gap %.3f (%s)" % (
    len(eg), sum(g > 1e-9 for g in gap), sum(abs(g) <= 1e-9 for g in gap), sum(g < -1e-9 for g in gap), statistics.median(gap), max(gap),
    max(eg, key=lambda c: c["fallback_minus_egypt_tco2e_per_t"] or -9)["cn_code"]))
for s in SECT:
    g = [c["fallback_minus_egypt_tco2e_per_t"] for c in eg if c["sector"] == s]
    if g:
        print("   %s: %d lines, fallback higher on %d, equal on %d, lower on %d" % (s, len(g), sum(x > 1e-9 for x in g), sum(abs(x) <= 1e-9 for x in g), sum(x < -1e-9 for x in g)))

print("\n## B. CN8 goods with 2025 imports, by sector (every tonne on the default)")
print("| Sector | CN8 goods | Imports, EUR m | Imports, kt | Certificates 2026 | of which mark-up | Certificates 2028 | of which mark-up | Certificates 2034 |\n|---|---|---|---|---|---|---|---|---|")
for s in SECT[:4]:
    b = summ["by_sector"][s]
    print("| %s | %d | %.1f | %.1f | %s | %s | %s | %s | %s |" % (s, b["cn8_goods"], b["imports_eur"] / 1e6, b["imports_tonnes"] / 1e3, f(b["certificates"]["2026"]), f(b["certificates_from_markup"]["2026"]), f(b["certificates"]["2028"]), f(b["certificates_from_markup"]["2028"]), f(b["certificates"]["2034"])))
a = summ["cn8_goods_assigned_to_one_default_line"]
print("| Total | %d | %.1f | %.1f | %s | %s | %s | %s | %s |" % (a["count"], a["imports_eur"] / 1e6, a["imports_tonnes"] / 1e3, f(summ["certificates"]["2026"]), f(summ["certificates_from_markup"]["2026"]), f(summ["certificates"]["2028"]), f(summ["certificates_from_markup"]["2028"]), f(summ["certificates"]["2034"])))
print("\nBy year:", {y: f(v) for y, v in summ["certificates"].items()})
print("Mark-up by year:", {y: f(v) for y, v in summ["certificates_from_markup"].items()})
print("Mark-up share 2026 %.1f%%, 2028 %.1f%%" % (100 * summ["certificates_from_markup"]["2026"] / summ["certificates"]["2026"], 100 * summ["certificates_from_markup"]["2028"] / summ["certificates"]["2028"]))
print("With the goods split only at TARIC level:", {y: (f(v["min"]), f(v["max"])) for y, v in summ["total_range_with_taric_goods"].items()})
print("All CN8 goods with imports:", summ["all_cn8_goods_with_imports"])
for e in summ["cn8_goods_split_only_at_taric_level"]:
    print("  ", e["cn8"], e["comext_label"][:50], "EUR", f(e["imports_eur"]), "t", f(e["imports_tonnes"]), "| 2026:", f(e["certificates_min"]["2026"]), "to", f(e["certificates_max"]["2026"]), "| 2028:", f(e["certificates_min"]["2028"]), "to", f(e["certificates_max"]["2028"]), "| 2034:", f(e["certificates_min"]["2034"]), "to", f(e["certificates_max"]["2034"]))
by_tab = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
for r in traded:
    k = (r["sector"], r["default_table_used"]); t = float(r["eu_imports_from_egypt_2025_tonnes"])
    by_tab[k][0] += 1; by_tab[k][1] += t; by_tab[k][2] += t * float(r["certificates_per_t_2026"]); by_tab[k][3] += int(r["eu_imports_from_egypt_2025_eur"])
print("\nBy sector and table used (goods, tonnes, certificates 2026, EUR):")
for k, v in sorted(by_tab.items()):
    print("  ", k, v[0], f(v[1]), f(v[2]), f(v[3]))
fb = sum(v[2] for k, v in by_tab.items() if k[1] != "Egypt")
print("Share of 2026 certificates on the fallback table: %.1f%%" % (100 * fb / summ["certificates"]["2026"]))
st = [r for r in traded if r["sector"] == "Iron and steel"]; stc = sum(float(r["certificates_per_t_2026"]) * float(r["eu_imports_from_egypt_2025_tonnes"]) for r in st)
for code in ("7228 30 69", "7214 20 00"):
    r = [x for x in st if x["cn8_or_taric"] == code][0]; c = float(r["certificates_per_t_2026"]) * float(r["eu_imports_from_egypt_2025_tonnes"])
    print("   %s: %s certificates in 2026, %.1f%% of iron and steel, %.1f%% of all" % (code, f(c), 100 * c / stc, 100 * c / summ["certificates"]["2026"]))

print("\n## C. Largest CN8 goods by 2026 certificates")
print("| CN8 | Default line (level) | Table | Default | Route | Benchmark B | Cert./t 2026 | Cert./t 2028 | Cert./t 2034 | EUR/t 2026 at Q1, Q2, Q3 price | 2025 imports, t | 2025 unit value, EUR/t | Certificates 2026 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
top = sorted(traded, key=lambda r: -float(r["certificates_per_t_2026"]) * float(r["eu_imports_from_egypt_2025_tonnes"]))[:12]
for r in top:
    t = float(r["eu_imports_from_egypt_2025_tonnes"])
    print("| %s | %s (%s) | %s | %s | %s | %s | %.4f | %.4f | %.4f | %s, %s, %s | %s | %s | %s |" % (
        r["cn8_or_taric"], r["default_line"], r["code_level_of_default_line"].split(" ")[0], "Egypt" if r["default_table_used"] == "Egypt" else "Fallback", r["default_total_tco2e_per_t"], r["production_route"] or "none",
        r["benchmark_b_2026_27"] + ("" if r["benchmark_b_2026_27"] == r["benchmark_b_2028_30"] else " (%s from 2028)" % r["benchmark_b_2028_30"]),
        float(r["certificates_per_t_2026"]), float(r["certificates_per_t_2028"]), float(r["certificates_per_t_2034"]),
        r["eur_per_t_2026_at_Q1_price"], r["eur_per_t_2026_at_Q2_price"], r["eur_per_t_2026_at_Q3_price"], f(t), f(int(r["eu_imports_from_egypt_2025_eur"]) / t), f(float(r["certificates_per_t_2026"]) * t)))
    print("    label:", r["comext_label"][:150])
print("\nTop 12 share of 2026 certificates: %.1f%%" % (100 * sum(float(r["certificates_per_t_2026"]) * float(r["eu_imports_from_egypt_2025_tonnes"]) for r in top) / summ["certificates"]["2026"]))
print("\nTARIC rows:")
for r in table:
    if r["eu_imports_from_egypt_2025_eur"] == "":
        print("  ", r["cn8_or_taric"], r["default_table_used"], r["default_total_tco2e_per_t"], r["production_route"], r["benchmark_b_2026_27"], r["certificates_per_t_2026"], r["certificates_per_t_2028"], r["certificates_per_t_2034"], r["eur_per_t_2026_at_Q3_price"], "| parent", r["parent_cn8"], r["parent_cn8_imports_2025_tonnes"], r["parent_cn8_imports_2025_eur"])
ex = [c for c in codes if c["cn_code"] == "7601"][0]
import sys
sys.path.insert(0, ROOT)
import cbam_egypt as C
print("\nExamples: 10,000 t of 7601 10 90:", {y: round(C.for_cn8("7601 10 90", 10000, y)) for y in (2026, 2028, 2030, 2034)}, "| urea 3102 10 19:", {y: round(C.for_cn8("3102 10 19", 10000, y)) for y in (2026, 2028, 2030, 2034)})
print("7606 12 examples:", [(r["cn8_or_taric"], r["production_route"], r["benchmark_b_2026_27"], r["certificates_per_t_2026"], r["eu_imports_from_egypt_2025_tonnes"]) for r in traded if r["cn8_or_taric"].startswith("7606 12")][:6])

# ---- The tables exactly as printed in the data note (decimal arithmetic, rounded half up)
from decimal import Decimal as Dec, ROUND_HALF_UP
q = lambda x, n: str(Dec(str(x)).quantize(Dec(1).scaleb(-n), rounding=ROUND_HALF_UP))
NAMES = {
    "3102 10 19": "Urea, over 45% nitrogen", "7228 30 69": "Hot-rolled bars and rods of alloy steel, round, under 80 mm",
    "7214 20 00": "Ribbed bars and rods of iron or non-alloy steel", "7210 49 00": "Flat-rolled steel, 600 mm or wider, zinc-coated other than electrolytically",
    "3102 40 10": "Ammonium nitrate mixed with calcium carbonate, 28% nitrogen or less", "7208 27 00": "Hot-rolled coil, 600 mm or wider, under 3 mm, pickled",
    "7208 39 00": "Hot-rolled coil, 600 mm or wider, under 3 mm, not pickled", "2523 29 00": "Portland cement, other than white", "2523 21 00": "White Portland cement",
    "7213 91 49": "Hot-rolled wire rod of iron or non-alloy steel, round, under 14 mm", "7208 37 00": "Hot-rolled coil, 600 mm or wider, 4.75 mm to under 10 mm, not pickled",
    "7208 38 00": "Hot-rolled coil, 600 mm or wider, 3 mm to under 4.75 mm, not pickled"}
print("\n\n===== NOTE TABLE 4 =====")
print("| CN8 | Good | Default, tCO2e/t (table) | Benchmark B | Certificates per tonne, 2026 | 2028 | 2034 | EUR per tonne, 2026, at the third-quarter price | Imports 2025, kt | Certificates 2026, thousand |\n|---|---|---|---|---|---|---|---|---|---|")
for r in top:
    t = Dec(r["eu_imports_from_egypt_2025_tonnes"]); c26 = Dec(r["certificates_per_t_2026"])
    bm = r["benchmark_b_2026_27"] + ("" if r["benchmark_b_2026_27"] == r["benchmark_b_2028_30"] else "; %s from 2028" % r["benchmark_b_2028_30"])
    print("| %s | %s | %s (%s) | %s | %s | %s | %s | %s | %s | %s |" % (r["cn8_or_taric"], NAMES[r["cn8_or_taric"]], r["default_total_tco2e_per_t"], "Egypt" if r["default_table_used"] == "Egypt" else "fallback", bm,
          q(c26, 4), q(r["certificates_per_t_2028"], 4), q(r["certificates_per_t_2034"], 4), q(c26 * Dec("82.32"), 2), q(t / 1000, 1), q(c26 * t / 1000, 1)))
print("\n===== NOTE TABLE 3 =====")
print("| Sector | CN8 goods | Imports 2025, EUR million | Imports 2025, kt | Certificates 2026, thousand | of which mark-up | Certificates 2028, thousand | of which mark-up | Certificates 2034, thousand |\n|---|---|---|---|---|---|---|---|---|")
for s in SECT[:4]:
    b = summ["by_sector"][s]
    print("| %s | %d | %s | %s | %s | %s | %s | %s | %s |" % (s, b["cn8_goods"], q(b["imports_eur"] / 1e6, 1), q(b["imports_tonnes"] / 1e3, 1), q(b["certificates"]["2026"] / 1e3, 1), q(b["certificates_from_markup"]["2026"] / 1e3, 1), q(b["certificates"]["2028"] / 1e3, 1), q(b["certificates_from_markup"]["2028"] / 1e3, 1), q(b["certificates"]["2034"] / 1e3, 1)))
print("| All 231 goods | %d | %s | %s | %s | %s | %s | %s | %s |" % (a["count"], q(a["imports_eur"] / 1e6, 1), q(a["imports_tonnes"] / 1e3, 1), q(summ["certificates"]["2026"] / 1e3, 1), q(summ["certificates_from_markup"]["2026"] / 1e3, 1), q(summ["certificates"]["2028"] / 1e3, 1), q(summ["certificates_from_markup"]["2028"] / 1e3, 1), q(summ["certificates"]["2034"] / 1e3, 1)))
print("\n===== NOTE TABLE 5 (goods split only at TARIC level) =====")
for r in table:
    if r["eu_imports_from_egypt_2025_eur"] == "":
        c26 = Dec(r["certificates_per_t_2026"])
        print("| %s | %s (%s) | %s | %s | %s | %s | %s | parent %s: %s kt, EUR %s million |" % (r["cn8_or_taric"], r["default_total_tco2e_per_t"], "Egypt" if r["default_table_used"] == "Egypt" else "fallback", r["benchmark_b_2026_27"], q(c26, 4), q(r["certificates_per_t_2028"], 4), q(r["certificates_per_t_2034"], 4), q(c26 * Dec("82.32"), 2), r["parent_cn8"], q(Dec(r["parent_cn8_imports_2025_tonnes"]) / 1000, 1), q(Dec(r["parent_cn8_imports_2025_eur"]) / 1000000, 1)))
print("\n===== YEARS =====")
print("| | " + " | ".join(str(y) for y in range(2026, 2035)) + " |")
print("| 231 goods, million | " + " | ".join(q(summ["certificates"][str(y)] / 1e6, 2) for y in range(2026, 2035)) + " |")
print("| with TARIC-split goods, low | " + " | ".join(q(summ["total_range_with_taric_goods"][str(y)]["min"] / 1e6, 2) for y in range(2026, 2035)) + " |")
print("| with TARIC-split goods, high | " + " | ".join(q(summ["total_range_with_taric_goods"][str(y)]["max"] / 1e6, 2) for y in range(2026, 2035)) + " |")
print("clinker avg import price EUR/t:", q(Dec(58352975) / Dec("1350005.011"), 1), "| clinker 2026 low/high thousand:", q(Dec("0.625475") * Dec("1350005.011") / 1000, 1), q(Dec("0.74765") * Dec("1350005.011") / 1000, 1))
import hashlib
print("\n===== CHECKSUMS =====")
for fn in sorted(f for f in os.listdir(os.path.join(ROOT, "data")) if f.endswith((".csv", ".json"))):
    print("| `%s` | `%s` |" % (fn, hashlib.sha256(open(os.path.join(ROOT, "data", fn), "rb").read()).hexdigest()))
