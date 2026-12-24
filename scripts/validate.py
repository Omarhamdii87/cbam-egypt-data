"""Check every figure in data/ against its source. Run from the repository root.

    python3 scripts/validate.py                 offline: the files in the repository against each other and against the
                                                two default value tables as read from the Official Journal (validation/)
    python3 scripts/validate.py --sources DIR   also go back to the sources themselves in DIR: the Official Journal files,
                                                the Commission's workbooks and price page, and the Eurostat Comext download
                                                (scripts/fetch_sources.sh DIR downloads them; needs lxml and openpyxl)

VALIDATION.md lists which figure is checked against what. Exit code 0 means every check passed. The arithmetic here is
written out again on purpose and does not call cbam_egypt, so a slip in the module cannot hide itself.
"""
import csv, hashlib, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
FAIL, RUN, NOTES = [], [], []


def check(name, bad, detail=""):
    bad = list(bad)
    RUN.append(name)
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


def fmt(code):
    return code[:4] + " " + code[4:6] + " " + code[6:] if len(code) == 8 else code


def note(name, detail=""):
    """Something the reader should know that is not a failure of this release (a check that could not be run, for one)."""
    NOTES.append(name)
    print("NOTE  " + name + (" | " + detail if detail else ""))


# The terms of the calculation. With --sources they are read again from the legal texts and from the Commission's price page
# (checks 7b to 7e).
FACTOR = {2026: 0.975, 2027: 0.95, 2028: 0.90, 2029: 0.775, 2030: 0.515, 2031: 0.39, 2032: 0.265, 2033: 0.14, 2034: 0.0}   # Directive 2003/87/EC, Art. 10a(1a)
CSCF = {2026: 1.0, 2027: 1.0, 2028: 1.0, 2029: 1.0, 2030: 1.0}                                                           # Decision (EU) 2026/1862, Art. 1; not set after 2030, taken as 100%
MARKUP = {"other": {2026: 0.10, 2027: 0.20, 2028: 0.30}, "Fertilisers": {2026: 0.01, 2027: 0.01, 2028: 0.01}}               # Annex I to (EU) 2025/2621 as replaced, opening text
PRICES = {"Q1": 75.36, "Q2": 75.28, "Q3": 82.32}                                                                          # DG TAXUD, Price of CBAM certificates
YEARS = range(2026, 2035)


def markup(sector, year):
    return MARKUP["Fertilisers" if sector == "Fertilisers" else "other"][min(year, 2028)]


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

# 1d. what is derived from the default alone: the mark-up, the default with its mark-up, the gap to the fallback figure
bad = []
for c in codes:
    dv = c["default_values"]; total = dv["total_tco2e_per_t"]
    for key, year in (("2026", 2026), ("2027", 2027), ("2028_onwards", 2028)):
        m = markup(c["sector"], year)
        if abs(c["markup"][key] - m) > 1e-9 or abs(c["derived_default_with_markup"][key] - total * (1 + m)) > 5e-5:
            bad.append((c["cn_code"], "mark-up " + key, c["markup"][key], c["derived_default_with_markup"][key], round(total * (1 + m), 6)))
    fb = dv.get("other_countries_total_tco2e_per_t")
    want_gap = round(fb - total, 3) if dv["egypt_specific"] and fb is not None else None
    got_gap = c.get("fallback_minus_egypt_tco2e_per_t")
    if (want_gap is None) != (got_gap is None) or (want_gap is not None and abs(want_gap - got_gap) > 5e-7):
        bad.append((c["cn_code"], "fallback minus Egypt", got_gap, want_gap))
check("1d. mark-up, default with its mark-up and the gap to the fallback figure, every line", bad)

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


bad, bad_c = [], []
for c in codes:
    kids = [c["code_digits"][:8]] if len(c["code_digits"]) >= 8 else [k for k in bm if k.startswith(c["code_digits"])]
    if not kids:
        bad.append((c["cn_code"], "no benchmark row")); continue
    rng = {}
    for label, year in (("production_years_2026_27", 2026), ("production_years_2028_30", 2028)):
        vals = [select(bm[k][1], routes_of(c), year) for k in kids]
        if None in vals:
            bad.append((c["cn_code"], label, "no figure for a CN8 row")); continue
        got = c["benchmark_b"][label]
        rng[year] = (min(vals), max(vals))
        if abs(min(vals) - got["min"]) > 5e-7 or abs(max(vals) - got["max"]) > 5e-7:
            bad.append((c["cn_code"], label, got, (min(vals), max(vals))))
    if len(rng) < 2:
        continue
    one = rng[2026][0] == rng[2026][1] and rng[2028][0] == rng[2028][1]
    if c["benchmark_b"]["cn8_rows"] != len(kids) or c["benchmark_b"]["status"] != ("one value" if one else "varies by CN8"):
        bad.append((c["cn_code"], "CN8 rows or status", c["benchmark_b"]["cn8_rows"], len(kids), c["benchmark_b"]["status"]))
    total = c["default_values"]["total_tco2e_per_t"]
    for y in range(2026, 2031):                      # the line file gives certificates per tonne for 2026 to 2030, as a range
        lo_b, hi_b = rng[2026 if y <= 2027 else 2028]
        lo = round(max(0.0, total * (1 + markup(c["sector"], y)) - FACTOR[y] * CSCF[y] * hi_b), 6)
        hi = round(max(0.0, total * (1 + markup(c["sector"], y)) - FACTOR[y] * CSCF[y] * lo_b), 6)
        got = c["certificates_per_tonne_on_default"][str(y)]
        if abs(got["min"] - lo) > 5e-7 or abs(got["max"] - hi) > 5e-7:
            bad_c.append((c["cn_code"], y, got, (lo, hi)))
check("2b. every line has a Column B benchmark for both periods, and the range recorded for it is right", bad)
check("2c. certificates per tonne of every line, 2026 to 2030, recomputed from its default and its benchmark range", bad_c)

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
            else:
                for k in kids:
                    v8, q8 = cx[digits(k["cn8"])]
                    if k["eur"] != int(round(v8)) or k["tonnes"] != int(round(q8 / 10.0)):
                        bad.append((c["cn_code"], "trade of CN8 child", k["cn8"], k["eur"], v8))
            rest = sum(cx[k][0] for k in cx if k.endswith("XX") and k.startswith(c["code_digits"]))     # Comext residual lines
            residual += rest
            if abs(sum(cx[k][0] for k in want_kids) + rest - v) > 1.5:
                bad.append((c["cn_code"], "CN8 goods plus residual do not add up to the heading", sum(cx[k][0] for k in want_kids), rest, v))
    elif "parent_cn8" in t:
        v, q = cx.get(digits(t["parent_cn8"]["code"]), (0.0, 0.0))
        if t["parent_cn8"]["eur"] != int(round(v)) or t["parent_cn8"]["tonnes"] != int(round(q / 10.0)) or abs(t["parent_cn8"]["quantity_100kg"] - round(q, 2)) > 0.005:
            bad.append((c["cn_code"], "parent CN8", t["parent_cn8"]["eur"], v))
check("3. trade of every line equals the Comext extract; headings equal their CN8 goods plus Comext's residual lines", bad,
      "Comext update %s; residual trade not given at CN8: EUR %d" % (", ".join(sorted(upd)), round(residual)))
check("3b. the dataset names the same Comext update as the extract", [] if upd == {ds["comext_dataset_updated"]} else [ds["comext_dataset_updated"]])
check("3c. counts in the JSON header", [x for x in (
    ("codes", ds["counts"]["codes"], len(codes)),
    ("egypt_specific_defaults", ds["counts"]["egypt_specific_defaults"], sum(1 for c in codes if c["default_values"]["egypt_specific"])),
    ("with_egypt_exports_2025", ds["counts"]["with_egypt_exports_2025"], sum(1 for c in codes if c.get("egypt_exports_2025"))),
    ("with_a_page", ds["counts"]["with_a_page"], sum(1 for c in codes if c.get("page"))),
    ("trade_year", {ds["trade_year"]}, {c["egypt_exports_to_eu"]["year"] for c in codes})) if x[1] != x[2]])
sched = ds["markup_schedule"]
check("3d. the terms of the calculation in the JSON header are the ones used here", [x for x in (
    ("cbam_factor", ds["cbam_factor"], {str(y): FACTOR[y] for y in YEARS}),
    ("cross_sectoral_correction_factor", ds["cross_sectoral_correction_factor"], {str(y): v for y, v in CSCF.items()}),
    ("certificate_prices_2026_eur", ds["certificate_prices_2026_eur"], PRICES),
    ("markup_schedule", [sched[g][k] for g in ("cement_iron_steel_aluminium_hydrogen", "fertilisers") for k in ("2026", "2027", "2028_onwards")],
     [MARKUP[g][y] for g in ("other", "Fertilisers") for y in (2026, 2027, 2028)])) if x[1] != x[2]])

# ---------------------------------------------------------------------------------------------------------------------
# 4. The CN8 cost table and the summary, recomputed from first principles
def rate(line, cn8, year):
    b = select(bm[cn8][1], routes_of(line), year)
    return round(max(0.0, line["default_values"]["total_tco2e_per_t"] * (1 + markup(line["sector"], year)) - FACTOR[year] * CSCF.get(year, 1.0) * b), 6)


def markup_part(line, cn8, year):
    """Certificates per tonne that exist only because of the mark-up (never more than the certificates themselves)."""
    return round(min(rate(line, cn8, year), line["default_values"]["total_tco2e_per_t"] * markup(line["sector"], year)), 6)


def line_for(cn8):
    best = None
    for c in codes:
        d = c["code_digits"]
        if len(d) <= 8 and cn8.startswith(d) and (best is None or len(d) > len(best["code_digits"])):
            best = c
    return best


table = list(csv.DictReader(open(D("data", "cbam-egypt-cn8-cost-table-2025-trade.csv"), encoding="utf-8")))
bad, seen, tot, tot_m, goods, sec = [], set(), {y: 0.0 for y in YEARS}, {y: 0.0 for y in YEARS}, [], {}
traded = [k for k in cx if len(k) == 8 and k.isdigit() and cx[k][0] > 0]
for r in table:
    has_trade = r["eu_imports_from_egypt_2025_eur"] != ""
    cn8 = digits(r["cn8_or_taric"])[:8]
    line = line_for(cn8) if has_trade else by_code[r["cn8_or_taric"]]
    if line is None or line["cn_code"] != r["default_line"]:
        bad.append((r["cn8_or_taric"], "default line", r["default_line"])); continue
    dv = line["default_values"]
    b26, b28 = select(bm[cn8][1], routes_of(line), 2026), select(bm[cn8][1], routes_of(line), 2028)
    if (abs(float(r["default_total_tco2e_per_t"]) - dv["total_tco2e_per_t"]) > 5e-7 or r["default_table_used"] != dv["table_used"]
            or r["code_level_of_default_line"] != line["code_level"] or r["sector"] != line["sector"]
            or r["production_route"] != ((line.get("production_route") or {}).get("code") or "")
            or abs(float(r["benchmark_b_2026_27"]) - b26) > 5e-7 or abs(float(r["benchmark_b_2028_30"]) - b28) > 5e-7
            or (r["benchmark_basis_2026"], r["benchmark_basis_2027"], r["benchmark_basis_2031"]) != ("in force", "in force, update foreseen", "carried forward")):
        bad.append((r["cn8_or_taric"], "default, table, level, sector, route, benchmark or label"))
    r26 = rate(line, cn8, 2026)
    share = "" if r26 <= 0 else round(markup_part(line, cn8, 2026) / r26, 3)
    if (r["markup_share_of_2026_certificates"] == "") != (share == "") or (share != "" and abs(float(r["markup_share_of_2026_certificates"]) - share) > 5e-4):
        bad.append((r["cn8_or_taric"], "share of the mark-up", r["markup_share_of_2026_certificates"], share))
    if has_trade:
        if cn8 in seen:
            bad.append((cn8, "listed twice"))
        seen.add(cn8)
        v, q = cx[cn8]
        if int(r["eu_imports_from_egypt_2025_eur"]) != int(round(v)) or abs(float(r["eu_imports_from_egypt_2025_tonnes"]) - round(q / 10.0, 3)) > 5e-4:
            bad.append((cn8, "trade", r["eu_imports_from_egypt_2025_eur"], v))
        goods.append((cn8, line, v, q))
        s_ = sec.setdefault(line["sector"], {"n": 0, "eur": 0.0, "t": 0.0, "c": {y: 0.0 for y in YEARS}, "m": {y: 0.0 for y in YEARS}})
        s_["n"] += 1; s_["eur"] += v; s_["t"] += q / 10.0
        for y in YEARS:
            s_["c"][y] += rate(line, cn8, y) * q / 10.0; s_["m"][y] += markup_part(line, cn8, y) * q / 10.0
            tot_m[y] += markup_part(line, cn8, y) * q / 10.0
    else:
        v, q = cx[cn8]                                # a TARIC row: the trade shown is that of its CN8 parent
        if r["parent_cn8"] != fmt(cn8) or int(r["parent_cn8_imports_2025_eur"]) != int(round(v)) or abs(float(r["parent_cn8_imports_2025_tonnes"]) - round(q / 10.0, 3)) > 5e-4:
            bad.append((r["cn8_or_taric"], "parent CN8 trade", r["parent_cn8_imports_2025_eur"], v))
    for y in YEARS:
        want_rate = rate(line, cn8, y)
        if abs(float(r["certificates_per_t_%d" % y]) - want_rate) > 5e-7:
            bad.append((r["cn8_or_taric"], y, r["certificates_per_t_%d" % y], want_rate))
        if has_trade:
            tot[y] += want_rate * cx[cn8][1] / 10.0
    for k, p in PRICES.items():
        if abs(float(r["eur_per_t_2026_at_%s_price" % k]) - round(rate(line, cn8, 2026) * p, 2)) > 0.006:
            bad.append((r["cn8_or_taric"], "euro per tonne at the %s price" % k))
check("4. every row of the CN8 cost table recomputed: default line, default, benchmark, trade, certificates per tonne 2026 to 2034, euro per tonne, share of the mark-up", bad, "%d rows" % len(table))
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
# 4e. every other figure of the summary: counts, trade, the part due to the mark-up, sectors, the largest goods
bad = []
A = summ["cn8_goods_assigned_to_one_default_line"]
if (A["count"], A["imports_eur"], A["imports_tonnes"]) != (len(goods), int(round(sum(g[2] for g in goods))), int(round(sum(g[3] / 10.0 for g in goods)))):
    bad.append(("goods on one default line", A))
for y in YEARS:
    if summ["certificates_from_markup"][str(y)] != int(round(tot_m[y])):
        bad.append(("mark-up part", y, summ["certificates_from_markup"][str(y)], round(tot_m[y])))
if sorted(summ["by_sector"]) != sorted(sec):
    bad.append(("sectors", sorted(summ["by_sector"]), sorted(sec)))
for name, s_ in sec.items():
    e = summ["by_sector"].get(name, {})
    if (e.get("cn8_goods"), e.get("imports_eur"), e.get("imports_tonnes")) != (s_["n"], int(round(s_["eur"])), int(round(s_["t"]))):
        bad.append((name, "goods or trade"))
    for y in YEARS:
        if e.get("certificates", {}).get(str(y)) != int(round(s_["c"][y])) or e.get("certificates_from_markup", {}).get(str(y)) != int(round(s_["m"][y])):
            bad.append((name, y))
B = summ["all_cn8_goods_with_imports"]
if (B["count"], B["imports_eur"], B["imports_tonnes"]) != (len(goods) + len(taric_only), A["imports_eur"] + int(round(sum(cx[k][0] for k in taric_only))),
                                                             A["imports_tonnes"] + int(round(sum(cx[k][1] / 10.0 for k in taric_only)))):
    bad.append(("all goods with imports", B))
for e in summ["cn8_goods_split_only_at_taric_level"]:
    k = digits(e["cn8"])
    if (e["imports_eur"], e["imports_tonnes"]) != (int(round(cx[k][0])), int(round(cx[k][1] / 10.0))):
        bad.append((e["cn8"], "trade of a TARIC-split good"))
for y in YEARS:
    lo = summ["certificates"][str(y)] + sum(e["certificates_min"][str(y)] for e in summ["cn8_goods_split_only_at_taric_level"])
    hi = summ["certificates"][str(y)] + sum(e["certificates_max"][str(y)] for e in summ["cn8_goods_split_only_at_taric_level"])
    if abs(summ["total_range_with_taric_goods"][str(y)]["min"] - lo) > 1 or abs(summ["total_range_with_taric_goods"][str(y)]["max"] - hi) > 1:
        bad.append(("range with the TARIC-split goods", y))
top = sorted(goods, key=lambda g: -rate(g[1], g[0], 2026) * g[3])[:len(summ["top_cn8_goods_by_2026_certificates"])]
for e, (cn8, line, v, q) in zip(summ["top_cn8_goods_by_2026_certificates"], top):
    r26 = rate(line, cn8, 2026)
    want = (fmt(cn8), line["cn_code"], line["default_values"]["table_used"], line["default_values"]["total_tco2e_per_t"], select(bm[cn8][1], routes_of(line), 2026), r26,
            int(round(q / 10.0)), int(round(v)), int(round(r26 * q / 10.0)), round(r26 * PRICES["Q3"], 2), round(v / (q / 10.0), 0))
    got = (e["cn8"], e["default_line"], e["default_table_used"], e["default_total_tco2e_per_t"], e["benchmark_b_2026_27"], e["certificates_per_t_2026"],
           e["imports_tonnes"], e["imports_eur"], e["certificates_2026"], e["eur_per_t_2026_at_Q3_price"], e["import_unit_value_eur_per_t"])
    if got != want:
        bad.append((e["cn8"], "largest goods", got, want))
if summ["certificate_prices_2026_eur"] != PRICES or summ["comext_dataset_updated"] != ds["comext_dataset_updated"] or summ["trade_year"] != ds["trade_year"] or summ["version"] != ds["version"]:
    bad.append(("prices, Comext update, trade year or version",))
check("4e. the other figures of the summary: counts, trade, the part due to the mark-up, sectors, the largest goods", bad)

# ---------------------------------------------------------------------------------------------------------------------
# 5. CSV and JSON say the same thing
rows = list(csv.DictReader(open(D("data", "cbam-cn-codes-egypt-2026.csv"), encoding="utf-8")))


def same(text, value):
    """A CSV cell against the JSON value it was written from."""
    if value is None:
        return text == ""
    if isinstance(value, bool):
        return text == str(value)
    if isinstance(value, (int, float)):
        return text != "" and abs(float(text) - value) <= 5e-7
    return text == value


bad = []
for r in rows:
    c = by_code.get(r["cn_code"])
    if c is None:
        bad.append((r["cn_code"], "not in JSON")); continue
    dv, t, b, mk, dm = c["default_values"], c["egypt_exports_to_eu"], c["benchmark_b"], c["markup"], c["derived_default_with_markup"]
    pairs = [("code_digits", c["code_digits"]), ("sector", c["sector"]), ("default_table_used", dv["table_used"]), ("egypt_specific", bool(dv["egypt_specific"])),
             ("direct_tco2e_per_t", dv["direct_tco2e_per_t"]), ("indirect_tco2e_per_t", dv["indirect_tco2e_per_t"]), ("total_tco2e_per_t", dv["total_tco2e_per_t"]),
             ("other_countries_total_tco2e_per_t", dv.get("other_countries_total_tco2e_per_t")),
             ("markup_2026", mk["2026"]), ("markup_2027", mk["2027"]), ("markup_2028_onwards", mk["2028_onwards"]),
             ("default_with_markup_2026", dm["2026"]), ("default_with_markup_2027", dm["2027"]), ("default_with_markup_2028_onwards", dm["2028_onwards"]),
             ("production_route", (c.get("production_route") or {}).get("code") or ""),
             ("comext_code", t.get("comext_code")),
             ("eu_imports_from_egypt_2025_eur", t["eur"] if t.get("comext_code") else None), ("eu_imports_from_egypt_2025_tonnes", t["tonnes"] if t.get("comext_code") else None),
             ("fallback_minus_egypt", c.get("fallback_minus_egypt_tco2e_per_t")),
             ("benchmark_b_2026_27_min", b["production_years_2026_27"]["min"]), ("benchmark_b_2026_27_max", b["production_years_2026_27"]["max"]),
             ("benchmark_b_2028_30_min", b["production_years_2028_30"]["min"]), ("benchmark_b_2028_30_max", b["production_years_2028_30"]["max"]),
             ("benchmark_status", b["status"]),
             ("certificates_per_t_2026_min", c["certificates_per_tonne_on_default"]["2026"]["min"]), ("certificates_per_t_2026_max", c["certificates_per_tonne_on_default"]["2026"]["max"])]
    for col, value in pairs:
        if not same(r[col], value):
            bad.append((r["cn_code"], col, r[col], value))
check("5. every figure of the CSV equals the JSON (%d rows)" % len(rows), bad + ([] if len(rows) == len(codes) else ["row count"]))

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

    # 7. Trade, and the terms of the calculation, read again from where they are published
    import html as _html

    def text_of(path):
        raw = open(path, encoding="utf-8", errors="ignore").read()
        return _html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw))).replace("\xa0", " ")

    pc = lambda x: float(x.replace(",", ".")) / 100.0
    # 7a. Eurostat Comext: the download itself against the extract kept in data/
    dl = json.load(open(os.path.join(src, "comext", "eg_2025.json"), encoding="utf-8"))
    ids, size = dl["id"], dl["size"]
    pi, ii = ids.index("product"), ids.index("indicators")
    if any(n != 1 for k, n in enumerate(size) if k not in (pi, ii)):
        check("7a. the Comext download has one reporter, partner, flow and year", ["sizes: %s" % dict(zip(ids, size))])
    pidx, iidx = dl["dimension"]["product"]["category"]["index"], dl["dimension"]["indicators"]["category"]["index"]
    stride = [1] * len(size)
    for k in range(len(size) - 2, -1, -1):
        stride[k] = stride[k + 1] * size[k + 1]
    val = dl["value"]
    cell = (lambda k: val.get(str(k))) if isinstance(val, dict) else (lambda k: val[k])
    diff = []
    for code, (v, q) in cx.items():
        fv = cell(pidx[code] * stride[pi] + iidx["VALUE_IN_EUROS"] * stride[ii]) if code in pidx else None
        fq = cell(pidx[code] * stride[pi] + iidx["QUANTITY_IN_100KG"] * stride[ii]) if code in pidx else None
        if fv is None or abs(fv - v) > 0.5 or abs((fq or 0) - q) > 0.005:
            diff.append((code, v, fv, q, fq))
    more = [k for k in pidx if k in {c["egypt_exports_to_eu"].get("comext_code") for c in codes} and k not in cx
            and (cell(pidx[k] * stride[pi] + iidx["VALUE_IN_EUROS"] * stride[ii]) or 0) > 0]
    if dl.get("updated") == ds["comext_dataset_updated"]:
        check("7a. the Comext extract equals the Eurostat download, product by product, in euros and in 100 kg", diff + more, "%d products; Eurostat update %s" % (len(cx), dl.get("updated")))
    else:
        note("7a. Eurostat has updated the dataset since this release (download: %s; release: %s)" % (dl.get("updated"), ds["comext_dataset_updated"]),
             "%d of %d products differ from the extract; the release keeps the figures of its own date" % (len(diff), len(cx)))
    # 7b. CBAM factor: Directive 2003/87/EC, Article 10a(1a), as inserted by Directive (EU) 2023/959
    law = text_of(os.path.join(src, "l0959.xhtml"))
    at = law.find("The CBAM factor shall be equal to 100 %")
    seg = law[at:at + 700] if at >= 0 else ""
    read = {int(y): pc(p) for p, y in re.findall(r"(\d+(?:,\d+)?) % in (20\d\d)", seg)}
    end = re.search(r"From (20\d\d), no CBAM factor shall apply", seg)
    if end:
        read.update({y: 0.0 for y in YEARS if y >= int(end.group(1))})
    check("7b. the CBAM factor of every year equals Directive 2003/87/EC, Article 10a(1a)", [(y, FACTOR[y], read.get(y)) for y in YEARS if read.get(y) is None or abs(read[y] - FACTOR[y]) > 1e-9],
          ", ".join("%d: %g%%" % (y, 100 * read[y]) for y in sorted(read) if y in FACTOR))
    # 7c. cross-sectoral correction factor: Implementing Decision (EU) 2026/1862, Article 1
    m = re.search(r"For each year in the allocation period (20\d\d) to (20\d\d), the uniform cross-sectoral correction factor .{0,200}? shall be (\d+(?:,\d+)?) %", text_of(os.path.join(src, "d1862.xhtml")))
    read = {y: pc(m.group(3)) for y in range(int(m.group(1)), int(m.group(2)) + 1)} if m else {}
    check("7c. the correction factor equals Implementing Decision (EU) 2026/1862, Article 1", [] if read == CSCF else [("read", read, "used", CSCF)],
          "%g%% for %s to %s" % (100 * pc(m.group(3)), m.group(1), m.group(2)) if m else "")
    # 7d. mark-ups: opening text of Annex I to Implementing Regulation (EU) 2025/2621 as replaced by (EU) 2026/1740
    annex = text_of(os.path.join(src, "r1740.xhtml"))
    m1 = re.search(r"cement, iron and steel, aluminium and hydrogen sectors, the mark-up shall be (\d+) % for the year (20\d\d), (\d+) % for the year (20\d\d) and (\d+) % for the year (20\d\d) and onwards", annex)
    m2 = re.search(r"fertiliser sector, the mark-up shall be (\d+) % for the year (20\d\d) and onwards", annex)
    read = {}
    if m1 and m2:
        read = {"other": {int(m1.group(2)): pc(m1.group(1)), int(m1.group(4)): pc(m1.group(3)), int(m1.group(6)): pc(m1.group(5))},
                "Fertilisers": {y: pc(m2.group(1)) for y in (2026, 2027, 2028) if y >= int(m2.group(2))}}
    check("7d. the mark-ups equal the opening text of Annex I as replaced by Implementing Regulation (EU) 2026/1740", [] if read == MARKUP else [("read", read, "used", MARKUP)])
    # 7e. certificate prices: the Commission's page "Price of CBAM certificates"
    page = os.path.join(src, "taxud", "price_page.html")
    if os.path.exists(page):
        read = {"Q" + qn: float(p.replace(",", ".")) for qn, p in re.findall(r"Q([1-4]) 2026\s+\d{1,2} [A-Za-z]+ 20\d\d\s+(\d+[.,]\d\d)\b", text_of(page))}
        check("7e. the certificate prices equal the Commission's page", [(k, PRICES[k], read.get(k)) for k in PRICES if read.get(k) != PRICES[k]], ", ".join("%s: EUR %.2f" % kv for kv in sorted(read.items())))
        if set(read) - set(PRICES):
            note("7e. the page now carries a price this release does not use", ", ".join(sorted(set(read) - set(PRICES))))
    else:
        note("7e. certificate prices not checked", "no taxud/price_page.html in %s; scripts/fetch_sources.sh downloads it" % src)

# ---------------------------------------------------------------------------------------------------------------------
print()
for fn in sorted(f for f in os.listdir(D("data")) if f.endswith((".csv", ".json"))):
    b = open(D("data", fn), "rb").read()
    print("%-48s %9d bytes  sha256 %s" % (fn, len(b), hashlib.sha256(b).hexdigest()))
print()
print(("ALL %d CHECKS PASSED" % len(RUN)) + ("; %d NOTE (see above)" % len(NOTES) if NOTES else "") if not FAIL else "FAILED: " + "; ".join(FAIL))
sys.exit(1 if FAIL else 0)
