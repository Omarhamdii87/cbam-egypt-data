"""Check every figure in data/ against its source. Run from the repository root.

    python3 scripts/validate.py                 offline: the files in the repository against each other
    python3 scripts/validate.py --sources DIR   also re-read the Official Journal files and the Commission workbooks in DIR
                                                (scripts/fetch_sources.sh DIR downloads them; needs lxml and openpyxl)

Exit code 0 means every check passed. The arithmetic here is written out again on purpose and does not call
cbam_egypt, so a slip in the module cannot hide itself.
"""
import csv, hashlib, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
FAIL = []


def check(name, bad, detail=""):
    bad = list(bad)
    print(("PASS  " if not bad else "FAIL  ") + name + (" | " + detail if detail else ""))
    for b in bad[:15]:
        print("        ", b)
    if bad:
        FAIL.append(name)


def num(s):
    s = (s or "").strip().replace("–", "-").replace("−", "-")
    if s in ("", "-", "N/A", "see below"):
        return None
    return float(s.replace(",", "."))


def digits(s):
    return re.sub(r"\D", "", s or "")


def parse_cell(raw):
    """'1.613 (F)(1); 0.788 (G)(1)' or the Official Journal's '1,613  (F)(1) ; 0,788  (G)(1)' -> sorted tuples."""
    out = []
    for part in [x.strip() for x in (raw or "").split(";") if x.strip()]:
        m = re.match(r"^([0-9]+(?:[.,][0-9]+)?)\s*((?:\([A-Z0-9]\)\s*)*)$", part)
        if not m:
            raise ValueError("cannot read benchmark cell: %r" % part)
        tags = re.findall(r"\(([A-Z0-9])\)", m.group(2))
        out.append((float(m.group(1).replace(",", ".")), "".join(sorted(t for t in tags if t.isalpha())), "".join(sorted(t for t in tags if t.isdigit()))))
    return sorted(out)


ds = json.load(open(D("data", "cbam-cn-codes-egypt-2026.json"), encoding="utf-8"))
codes = ds["codes"]
by_code = {c["cn_code"]: c for c in codes}

# ---------------------------------------------------------------------------------------------------------------------
# 1. Default values against the Official Journal extraction (Implementing Regulation (EU) 2026/1740, Annex I)
oj = {}
for name in ("egypt", "other"):
    oj[name] = {r["code_digits"]: r for r in csv.DictReader(open(D("validation", "oj-defaults-%s.csv" % name), encoding="utf-8"))}
bad = []
for c in codes:
    k, dv = c["code_digits"], c["default_values"]
    e, o = oj["egypt"].get(k), oj["other"].get(k)
    use_egypt = bool(e) and num(e["total_raw"]) is not None
    src = e if use_egypt else o
    if src is None:
        bad.append((c["cn_code"], "no row in the Official Journal tables")); continue
    for f, col in (("direct_tco2e_per_t", "direct_raw"), ("indirect_tco2e_per_t", "indirect_raw"), ("total_tco2e_per_t", "total_raw")):
        a, b = dv.get(f), num(src[col])
        if (a is None) != (b is None) or (a is not None and abs(a - b) > 5e-7):
            bad.append((c["cn_code"], f, a, src[col]))
    if bool(dv["egypt_specific"]) != use_egypt or dv["table_used"] != ("Egypt" if use_egypt else "Other countries and territories"):
        bad.append((c["cn_code"], "table used", dv["table_used"]))
    fb = num(o["total_raw"]) if o else None
    if (dv.get("other_countries_total_tco2e_per_t") is None) != (fb is None) or (fb is not None and abs(dv["other_countries_total_tco2e_per_t"] - fb) > 5e-7):
        bad.append((c["cn_code"], "fallback total", dv.get("other_countries_total_tco2e_per_t"), o and o["total_raw"]))
    if ((c.get("production_route") or {}).get("code") or "") != (src["route_raw"] or "").strip():
        bad.append((c["cn_code"], "route", (c.get("production_route") or {}).get("code"), src["route_raw"]))
check("1. default values, table used, fallback and route of all %d lines equal the Official Journal extraction" % len(codes), bad,
      "Egypt table %d rows, fallback table %d rows" % (len(oj["egypt"]), len(oj["other"])))
with_total = {n: [k for k, r in t.items() if num(r["total_raw"]) is not None] for n, t in oj.items()}
want = set(with_total["egypt"]) | set(with_total["other"])
check("1b. the dataset holds every code that has a figure in either table, and nothing else",
      sorted(want ^ {c["code_digits"] for c in codes}), "%d codes with a figure" % len(want))

# 1c. direct-only sectors: total equals direct, no indirect counted
bad = []
for c in codes:
    dv = c["default_values"]
    if c["sector"] in ("Iron and steel", "Aluminium", "Hydrogen") and c["cn_code"] != "2601 12 00":
        if dv["indirect_tco2e_per_t"] is not None or abs(dv["total_tco2e_per_t"] - dv["direct_tco2e_per_t"]) > 5e-7:
            bad.append((c["cn_code"], dv["direct_tco2e_per_t"], dv["indirect_tco2e_per_t"], dv["total_tco2e_per_t"]))
check("1c. iron and steel, aluminium and hydrogen lines: total equals direct, except 2601 12 00", bad)

# ---------------------------------------------------------------------------------------------------------------------
# 2. Benchmarks (Implementing Regulation (EU) 2025/2620, Annex, point 5.3)
bm = {}
for r in csv.DictReader(open(D("data", "cbam-benchmarks-ir-2025-2620.csv"), encoding="utf-8")):
    bm[digits(r["cn8"])] = (parse_cell(r["column_a_bmg_star"]), parse_cell(r["column_b_bmg"]))
check("2. benchmark table has 570 rows of eight digits, no duplicate", [k for k in bm if len(k) != 8] + ([] if len(bm) == 570 else ["rows: %d" % len(bm)]))


def select(values, routes, year):
    """Column B figure under Annex point 5.1; written out again here, apart from the module."""
    period = "1" if year <= 2027 else "2"
    v = [x for x in values if not x[2] or period in x[2]]
    if len(v) == 1 and not v[0][1]:
        return v[0][0]
    if v and not any(x[1] for x in v):
        return max(x[0] for x in v)
    hit = [x[0] for x in v if set(x[1]) & routes]
    return max(hit) if hit else None


def routes_of(c):
    return set(re.findall(r"\(([A-Z])\)", (c.get("production_route") or {}).get("code") or ""))


bad = []
for c in codes:
    kids = [c["code_digits"][:8]] if len(c["code_digits"]) >= 8 else [k for k in bm if k.startswith(c["code_digits"])]
    if not kids:
        bad.append((c["cn_code"], "no benchmark row")); continue
    for label, year in (("production_years_2026_27", 2026), ("production_years_2028_30", 2028)):
        vals = [select(bm[k][1], routes_of(c), year) for k in kids]
        if None in vals:
            bad.append((c["cn_code"], label, "no figure for a CN8 row")); continue
        got = c["benchmark_b"][label]
        if abs(min(vals) - got["min"]) > 5e-7 or abs(max(vals) - got["max"]) > 5e-7:
            bad.append((c["cn_code"], label, got, (min(vals), max(vals))))
check("2b. every line has a Column B benchmark for both periods, and the range recorded for it is right", bad)

# ---------------------------------------------------------------------------------------------------------------------
# 3. Trade against the Comext extract (Eurostat DS-045409, EU imports from Egypt, 2025)
cx = {r["product"]: (float(r["value_in_euros"]), float(r["quantity_in_100kg"] or 0)) for r in csv.DictReader(open(D("data", "comext-ds-045409-eg-2025-extract.csv"), encoding="utf-8"))}
upd = {r["comext_dataset_updated"] for r in csv.DictReader(open(D("data", "comext-ds-045409-eg-2025-extract.csv"), encoding="utf-8"))}
bad, residual = [], 0.0
for c in codes:
    t = c["egypt_exports_to_eu"]
    if t.get("comext_code"):
        v, q = cx.get(t["comext_code"], (0.0, 0.0))
        if t["eur"] != int(round(v)) or abs(t["quantity_100kg"] - round(q, 2)) > 0.005 or t["tonnes"] != int(round(q / 10.0)) or c["egypt_exports_2025"] != (v > 0):
            bad.append((c["cn_code"], t["eur"], v, t["quantity_100kg"], q))
        kids = t.get("cn8_lines_with_trade")
        if kids is not None:
            want_kids = sorted(k for k in cx if len(k) == 8 and k.isdigit() and k.startswith(c["code_digits"]) and cx[k][0] > 0)
            if sorted(digits(k["cn8"]) for k in kids) != want_kids:
                bad.append((c["cn_code"], "CN8 children listed differ from the extract"))
            rest = sum(cx[k][0] for k in cx if k.endswith("XX") and k.startswith(c["code_digits"]))     # Comext residual lines
            residual += rest
            if abs(sum(cx[k][0] for k in want_kids) + rest - v) > 1.5:
                bad.append((c["cn_code"], "CN8 goods plus residual do not add up to the heading", sum(cx[k][0] for k in want_kids), rest, v))
    elif "parent_cn8" in t:
        v, q = cx.get(digits(t["parent_cn8"]["code"]), (0.0, 0.0))
        if t["parent_cn8"]["eur"] != int(round(v)):
            bad.append((c["cn_code"], "parent CN8", t["parent_cn8"]["eur"], v))
check("3. trade of every line equals the Comext extract; headings equal their CN8 goods plus Comext's residual lines", bad,
      "Comext update %s; residual trade not given at CN8: EUR %d" % (", ".join(sorted(upd)), round(residual)))
check("3b. the dataset names the same Comext update as the extract", [] if upd == {ds["comext_dataset_updated"]} else [ds["comext_dataset_updated"]])
check("3c. counts in the JSON header", [x for x in (
    ("codes", ds["counts"]["codes"], len(codes)),
    ("egypt_specific_defaults", ds["counts"]["egypt_specific_defaults"], sum(1 for c in codes if c["default_values"]["egypt_specific"])),
    ("with_egypt_exports_2025", ds["counts"]["with_egypt_exports_2025"], sum(1 for c in codes if c.get("egypt_exports_2025")))) if x[1] != x[2]])

# ---------------------------------------------------------------------------------------------------------------------
# 4. The CN8 cost table and the summary, recomputed from first principles
FACTOR = {2026: 0.975, 2027: 0.95, 2028: 0.90, 2029: 0.775, 2030: 0.515, 2031: 0.39, 2032: 0.265, 2033: 0.14, 2034: 0.0}   # Directive 2003/87/EC, Art. 10a(1a)
CSCF = 1.0                                                                                                              # Decision (EU) 2026/1862, Art. 1 (2026 to 2030)
PRICES = {"Q1": 75.36, "Q2": 75.28, "Q3": 82.32}
YEARS = range(2026, 2035)


def markup(sector, year):
    return 0.01 if sector == "Fertilisers" else {2026: 0.10, 2027: 0.20}.get(year, 0.30)


def rate(line, cn8, year):
    b = select(bm[cn8][1], routes_of(line), year)
    return round(max(0.0, line["default_values"]["total_tco2e_per_t"] * (1 + markup(line["sector"], year)) - FACTOR[year] * CSCF * b), 6)


def line_for(cn8):
    best = None
    for c in codes:
        d = c["code_digits"]
        if len(d) <= 8 and cn8.startswith(d) and (best is None or len(d) > len(best["code_digits"])):
            best = c
    return best


table = list(csv.DictReader(open(D("data", "cbam-egypt-cn8-cost-table-2025-trade.csv"), encoding="utf-8")))
bad, seen, tot = [], set(), {y: 0.0 for y in YEARS}
traded = [k for k in cx if len(k) == 8 and k.isdigit() and cx[k][0] > 0]
for r in table:
    has_trade = r["eu_imports_from_egypt_2025_eur"] != ""
    cn8 = digits(r["cn8_or_taric"])[:8]
    line = line_for(cn8) if has_trade else by_code[r["cn8_or_taric"]]
    if line is None or line["cn_code"] != r["default_line"]:
        bad.append((r["cn8_or_taric"], "default line", r["default_line"])); continue
    if has_trade:
        if cn8 in seen:
            bad.append((cn8, "listed twice"))
        seen.add(cn8)
        v, q = cx[cn8]
        if int(r["eu_imports_from_egypt_2025_eur"]) != int(round(v)) or abs(float(r["eu_imports_from_egypt_2025_tonnes"]) - round(q / 10.0, 3)) > 5e-4:
            bad.append((cn8, "trade", r["eu_imports_from_egypt_2025_eur"], v))
    for y in YEARS:
        want_rate = rate(line, cn8, y)
        if abs(float(r["certificates_per_t_%d" % y]) - want_rate) > 5e-7:
            bad.append((r["cn8_or_taric"], y, r["certificates_per_t_%d" % y], want_rate))
        if has_trade:
            tot[y] += want_rate * cx[cn8][1] / 10.0
    for k, p in PRICES.items():
        if abs(float(r["eur_per_t_2026_at_%s_price" % k]) - round(rate(line, cn8, 2026) * p, 2)) > 0.006:
            bad.append((r["cn8_or_taric"], "euro per tonne at the %s price" % k))
check("4. every row of the CN8 cost table recomputed: default line, trade, certificates per tonne 2026 to 2034, euro per tonne", bad, "%d rows" % len(table))
uncovered = [k for k in traded if k not in seen and line_for(k) is not None]
taric_only = sorted(k for k in traded if k not in seen and line_for(k) is None and any(len(c["code_digits"]) > 8 and c["code_digits"].startswith(k) for c in codes))
check("4b. every CN8 good with 2025 imports that a default line covers is in the table once", uncovered, "%d goods; %d more split only at TARIC level: %s" % (len(seen), len(taric_only), ", ".join(taric_only)))
summ = json.load(open(D("data", "summary-2025-trade.json"), encoding="utf-8"))
check("4c. summary totals equal the sum of the table", [(y, summ["certificates"][str(y)], round(tot[y])) for y in YEARS if summ["certificates"][str(y)] != int(round(tot[y]))],
      "2026: %s certificates on %d goods; with the TARIC-split goods %s to %s" % (format(summ["certificates"]["2026"], ","), len(seen), format(summ["total_range_with_taric_goods"]["2026"]["min"], ","), format(summ["total_range_with_taric_goods"]["2026"]["max"], ",")))
bad = []
for e in summ["cn8_goods_split_only_at_taric_level"]:
    k = digits(e["cn8"]); t = cx[k][1] / 10.0
    kids = [c for c in codes if len(c["code_digits"]) > 8 and c["code_digits"].startswith(k)]
    for y in YEARS:
        rs = [rate(c, k, y) for c in kids]
        lo = min(rs) * t if e["taric_lines_cover_the_whole_cn8"] else 0.0
        if e["certificates_min"][str(y)] != int(round(lo)) or e["certificates_max"][str(y)] != int(round(max(rs) * t)):
            bad.append((e["cn8"], y))
check("4d. ranges for the goods split only at TARIC level", bad)

# ---------------------------------------------------------------------------------------------------------------------
# 5. CSV and JSON say the same thing
rows = list(csv.DictReader(open(D("data", "cbam-cn-codes-egypt-2026.csv"), encoding="utf-8")))
bad = []
for r in rows:
    c = by_code.get(r["cn_code"])
    if c is None:
        bad.append((r["cn_code"], "not in JSON")); continue
    t = c["egypt_exports_to_eu"]
    if t.get("comext_code") and (str(t["eur"]) != str(r["eu_imports_from_egypt_2025_eur"]) or str(t["tonnes"]) != str(r["eu_imports_from_egypt_2025_tonnes"])):
        bad.append((r["cn_code"], "trade"))
    if abs(float(r["benchmark_b_2026_27_max"]) - c["benchmark_b"]["production_years_2026_27"]["max"]) > 5e-7 or abs(float(r["certificates_per_t_2026_max"]) - c["certificates_per_tonne_on_default"]["2026"]["max"]) > 5e-5:
        bad.append((r["cn_code"], "benchmark or certificates"))
check("5. CSV rows equal the JSON (%d rows)" % len(rows), bad + ([] if len(rows) == len(codes) else ["row count"]))

# ---------------------------------------------------------------------------------------------------------------------
# 6. Optional: back to the Official Journal files and the Commission workbooks
if "--sources" in sys.argv:
    src = sys.argv[sys.argv.index("--sources") + 1]
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, D("scripts", "extract_oj_defaults.py"), os.path.join(src, "r1740.xhtml"), tmp], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, D("scripts", "extract_oj_benchmarks.py"), os.path.join(src, "r2620.xhtml"), os.path.join(tmp, "bm.csv")], check=True, stdout=subprocess.DEVNULL)
    for n in ("egypt", "other"):
        same = open(os.path.join(tmp, "oj-defaults-%s.csv" % n), "rb").read() == open(D("validation", "oj-defaults-%s.csv" % n), "rb").read()
        check("6. fresh extraction of the %s table from the Official Journal file equals validation/oj-defaults-%s.csv" % (n, n), [] if same else ["files differ"])
    fresh = {r["code_digits"]: (parse_cell(r["col_a_raw"]), parse_cell(r["col_b_raw"])) for r in csv.DictReader(open(os.path.join(tmp, "bm.csv"), encoding="utf-8"))}
    check("6b. fresh extraction of the benchmark table equals data/cbam-benchmarks-ir-2025-2620.csv", [k for k in set(fresh) | set(bm) if fresh.get(k) != bm.get(k)], "%d rows" % len(fresh))
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(src, "taxud", "dv_correcting_act_2026-08-06.xlsx"), read_only=True, data_only=True)
    for n, sheet in (("egypt", "Egypt"), ("other", "_Other Countries and Territorie")):
        x = {}
        for i, r in enumerate(wb[sheet].iter_rows(values_only=True)):
            c = [("" if v is None else str(v).strip()) for v in r][:6] + [""] * 6
            if i >= 2 and c[0] and any(c[1:6]):
                x[digits(c[0])] = c
        bad = []
        for k in sorted(set(x) | set(oj[n])):
            a, b = oj[n].get(k), x.get(k)
            if a is None or b is None:
                bad.append((k, "missing on one side")); continue
            for f, i in (("direct_raw", 2), ("indirect_raw", 3), ("total_raw", 4)):
                if num(a[f]) != num(b[i]):
                    bad.append((k, f, a[f], b[i]))
            if (a["route_raw"] or "").strip() != (b[5] or "").strip():
                bad.append((k, "route", a["route_raw"], b[5]))
        check("6c. Official Journal %s table equals the Commission's default values workbook" % n, bad, "%d rows" % len(x))
    wb = openpyxl.load_workbook(os.path.join(src, "taxud", "cbam_benchmarks_20260206.xlsx"), data_only=True)
    xa, xb, cur, started = {}, {}, None, False
    for r in wb["Benchmarks"].iter_rows(values_only=True):
        c = [("" if v is None else str(v).strip()) for v in r] + [""] * 6
        if not started:
            started = any("CN" in v for v in c) and any("Column" in v for v in c)
            continue
        d = digits(c[0])
        if d and (c[2] != "" or c[4] != ""):
            cur = d; xa[cur] = []; xb[cur] = []
        elif c[0] and not d:
            cur = None; continue
        if cur is None:
            continue
        for store, vi, ti in ((xa, 2, 3), (xb, 4, 5)):
            if c[vi] != "":
                tags = re.findall(r"\(([A-Z0-9])\)", c[ti] or "")
                store[cur].append((float(c[vi].replace(",", ".")), "".join(sorted(t for t in tags if t.isalpha())), "".join(sorted(t for t in tags if t.isdigit()))))
    rnd = lambda vals: sorted((round(v, 4), a, p) for v, a, p in vals)
    check("6d. Official Journal benchmark table equals the Commission's benchmarks workbook, both columns",
          [k for k in set(bm) | set(xb) if k not in xb or k not in bm or rnd(bm[k][0]) != rnd(xa[k]) or rnd(bm[k][1]) != rnd(xb[k])], "%d rows" % len(xb))

# ---------------------------------------------------------------------------------------------------------------------
print()
for fn in sorted(f for f in os.listdir(D("data")) if f.endswith((".csv", ".json"))):
    b = open(D("data", fn), "rb").read()
    print("%-48s %9d bytes  sha256 %s" % (fn, len(b), hashlib.sha256(b).hexdigest()))
print()
print("ALL CHECKS PASSED" if not FAIL else "FAILED: " + "; ".join(FAIL))
sys.exit(1 if FAIL else 0)
