"""Refresh the trade figures and add the benchmark and cost columns. Run from the repository root:

    python3 scripts/build_release.py comext_eg_2025.json 2026-11-29

comext_eg_2025.json is the answer to the query named in source S7 (Eurostat Comext DS-045409, reporter EU, partner EG,
imports, annual 2025, value in euros and quantity in 100 kg). The script changes nothing in the default values: those
are checked against the Official Journal by scripts/validate.py."""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cbam_egypt as C

comext_path, version = sys.argv[1], sys.argv[2]
JSON = os.path.join(ROOT, "data", "cbam-cn-codes-egypt-2026.json")
CSV = os.path.join(ROOT, "data", "cbam-cn-codes-egypt-2026.csv")
CN8 = os.path.join(ROOT, "data", "cbam-egypt-cn8-cost-table-2025-trade.csv")
EXTRACT = os.path.join(ROOT, "data", "comext-ds-045409-eg-2025-extract.csv")
PRICES_2026 = {"Q1": 75.36, "Q2": 75.28, "Q3": 82.32}     # DG TAXUD, Price of CBAM certificates (Q4 due 4 January 2027)
YEARS = list(range(2026, 2035))

d = json.load(open(comext_path, encoding="utf-8"))
ids, size = d["id"], d["size"]
pi, ii = ids.index("product"), ids.index("indicators")
pidx = d["dimension"]["product"]["category"]["index"]; iidx = d["dimension"]["indicators"]["category"]["index"]
plab = d["dimension"]["product"]["category"].get("label", {})
stride = [1] * len(size)
for k in range(len(size) - 2, -1, -1):
    stride[k] = stride[k + 1] * size[k + 1]
val = d["value"]
get = (lambda k: val.get(str(k))) if isinstance(val, dict) else (lambda k: val[k])


def trade(code):
    if code not in pidx:
        return None, None
    return (get(pidx[code] * stride[pi] + iidx["VALUE_IN_EUROS"] * stride[ii]),
            get(pidx[code] * stride[pi] + iidx["QUANTITY_IN_100KG"] * stride[ii]))


def fmt(code):
    return code[:4] + " " + code[4:6] + " " + code[6:] if len(code) == 8 else code


ds = json.load(open(JSON, encoding="utf-8"))
table = C.load_benchmarks()
rows_by_digits = {c["code_digits"]: c for c in ds["codes"]}
rows_by_code = {c["cn_code"]: c for c in ds["codes"]}

# ---- 1. trade refresh and new blocks, line by line
for c in ds["codes"]:
    t = c["egypt_exports_to_eu"]; dg = c["code_digits"]
    if t.get("comext_code"):
        v, q = trade(t["comext_code"])
        t["eur"] = int(round(v)) if v else 0
        t["quantity_100kg"] = round(q, 2) if q else 0
        t["tonnes"] = int(round((q or 0) / 10.0))
        t["recorded"] = bool(v)
        if "cn8_lines_with_trade" in t:
            kids = []
            for code in pidx:
                if len(code) == 8 and code.isdigit() and code.startswith(dg):
                    kv, kq = trade(code)
                    if kv and kv > 0:
                        kids.append({"cn8": fmt(code), "comext_label": plab.get(code, ""), "eur": int(round(kv)), "tonnes": int(round((kq or 0) / 10.0))})
            t["cn8_lines_with_trade"] = sorted(kids, key=lambda k: -k["eur"])
        c["egypt_exports_2025"] = t["eur"] > 0
    elif "parent_cn8" in t:
        pc = t["parent_cn8"]; code = pc["code"].replace(" ", "")
        v, q = trade(code)
        pc["eur"] = int(round(v)) if v else 0; pc["quantity_100kg"] = round(q, 2) if q else 0
        pc["tonnes"] = int(round((q or 0) / 10.0)); pc["recorded"] = bool(v)
    # benchmark block
    dv = c["default_values"]; route = (c.get("production_route") or {}).get("code")
    kids8 = [dg[:8]] if len(dg) >= 8 else sorted(k for k in table if k.startswith(dg))
    b1, b2, rules = set(), set(), set()
    for k in kids8:
        x1, r1 = C.benchmark_b(k, route, 2026, table); x2, r2 = C.benchmark_b(k, route, 2028, table)
        if x1 is None or x2 is None:
            raise SystemExit("no benchmark for %s under line %s: %s" % (k, c["cn_code"], r1))
        b1.add(x1); b2.add(x2); rules.add(r1)
    c["benchmark_b"] = {
        "source": ["S8"], "cn8_rows": len(kids8), "status": "one value" if len(b1) == 1 and len(b2) == 1 else "varies by CN8",
        "production_years_2026_27": {"min": min(b1), "max": max(b1)}, "production_years_2028_30": {"min": min(b2), "max": max(b2)},
        "rule": "; ".join(sorted(rules)),
        "note": "Column B of Implementing Regulation (EU) 2025/2620, Annex, point 5.3, chosen under point 5.1. Updated benchmarks are foreseen for goods imported from 1 January 2027 (recital 10); none had been published on %s." % version}
    cp = {}
    for y in range(2026, 2031):
        lo = max(0.0, dv["total_tco2e_per_t"] * (1 + C.markup(c["sector"], y)) - C.CBAM_FACTOR[y] * C.CSCF[y] * (max(b1) if y <= 2027 else max(b2)))
        hi = max(0.0, dv["total_tco2e_per_t"] * (1 + C.markup(c["sector"], y)) - C.CBAM_FACTOR[y] * C.CSCF[y] * (min(b1) if y <= 2027 else min(b2)))
        cp[str(y)] = {"min": round(lo, 6), "max": round(hi, 6)}      # exact: the inputs have at most three decimals each
    c["certificates_per_tonne_on_default"] = cp
    c["fallback_minus_egypt_tco2e_per_t"] = (round(dv["other_countries_total_tco2e_per_t"] - dv["total_tco2e_per_t"], 3)
                                             if dv["egypt_specific"] and dv.get("other_countries_total_tco2e_per_t") is not None else None)

# ---- 2. top-level metadata
ds["version"] = version
ds["retrieved"] = version
ds["comext_dataset_updated"] = d.get("updated")
for s in ds["sources"]:
    if s["id"] == "S7":
        s["dataset_updated"] = d.get("updated")
have = {s["id"] for s in ds["sources"]}
new_sources = [
    {"id": "S8", "title": "Commission Implementing Regulation (EU) 2025/2620 of 16 December 2025 on the calculation of the free allocation adjustment, Annex, points 4, 5.1 and 5.3 (Column B)", "published": "Official Journal of the European Union, L series, 22 December 2025", "used_for": "Column B benchmarks, the default-case equation and the selection rule; recital 10 on the update foreseen for goods imported from 1 January 2027", "url": "http://data.europa.eu/eli/reg_impl/2025/2620/oj", "retrieved_from": "http://publications.europa.eu/resource/celex/32025R2620"},
    {"id": "S9", "title": "Directive 2003/87/EC, Article 10a(1a), second subparagraph, as inserted by Directive (EU) 2023/959", "used_for": "CBAM factor: 97.5% (2026), 95% (2027), 90% (2028), 77.5% (2029), 51.5% (2030), 39% (2031), 26.5% (2032), 14% (2033), none from 2034", "url": "http://data.europa.eu/eli/dir/2023/959/oj", "retrieved_from": "http://publications.europa.eu/resource/celex/32023L0959"},
    {"id": "S10", "title": "Commission Implementing Decision (EU) 2026/1862 of 23 July 2026, Article 1", "used_for": "Cross-sectoral correction factor: 100% for each year 2026 to 2030", "url": "http://data.europa.eu/eli/dec_impl/2026/1862/oj", "retrieved_from": "http://publications.europa.eu/resource/celex/32026D1862"},
    {"id": "S11", "title": "European Commission, DG TAXUD, 'Price of CBAM certificates'", "used_for": "Certificate prices: Q1 2026 EUR 75.36 (published 7 April 2026), Q2 2026 EUR 75.28 (6 July 2026), Q3 2026 EUR 82.32 (5 October 2026); Q4 2026 due 4 January 2027", "url": "https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/price-cbam-certificates_en"},
    {"id": "S12", "title": "European Commission, 'CBAM Benchmarks' workbook (file 'CBAM Benchmarks_20260206.xlsx'), for information only", "used_for": "Second transcription of the benchmark table, used to check the Official Journal extraction row by row", "url": "https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/cbam-legislation-and-guidance_en"},
]
ds["sources"] += [s for s in new_sources if s["id"] not in have]
ds["cbam_factor"] = {str(y): C.CBAM_FACTOR[y] for y in YEARS}
ds["cross_sectoral_correction_factor"] = {str(y): C.CSCF[y] for y in C.CSCF}
ds["certificate_prices_2026_eur"] = PRICES_2026
ds["counts"]["with_egypt_exports_2025"] = sum(1 for c in ds["codes"] if c.get("egypt_exports_2025"))
json.dump(ds, open(JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- 3. CSV: refresh trade columns, append the new ones
rows = list(csv.DictReader(open(CSV, encoding="utf-8", newline="")))
fields = list(rows[0].keys())
new_cols = ["fallback_minus_egypt", "benchmark_b_2026_27_min", "benchmark_b_2026_27_max", "benchmark_b_2028_30_min", "benchmark_b_2028_30_max",
            "benchmark_status", "certificates_per_t_2026_min", "certificates_per_t_2026_max"]
fields += [f for f in new_cols if f not in fields]
for r in rows:
    c = rows_by_code[r["cn_code"]]; t = c["egypt_exports_to_eu"]
    if t.get("comext_code"):
        r["eu_imports_from_egypt_2025_eur"] = t["eur"]; r["eu_imports_from_egypt_2025_tonnes"] = t["tonnes"]
    b = c["benchmark_b"]
    r["fallback_minus_egypt"] = "" if c["fallback_minus_egypt_tco2e_per_t"] is None else c["fallback_minus_egypt_tco2e_per_t"]
    r["benchmark_b_2026_27_min"] = b["production_years_2026_27"]["min"]; r["benchmark_b_2026_27_max"] = b["production_years_2026_27"]["max"]
    r["benchmark_b_2028_30_min"] = b["production_years_2028_30"]["min"]; r["benchmark_b_2028_30_max"] = b["production_years_2028_30"]["max"]
    r["benchmark_status"] = b["status"]
    r["certificates_per_t_2026_min"] = c["certificates_per_tonne_on_default"]["2026"]["min"]; r["certificates_per_t_2026_max"] = c["certificates_per_tonne_on_default"]["2026"]["max"]
with open(CSV, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

# ---- 4. CN8 cost table for goods the EU imported from Egypt in 2025
SUMMARY = os.path.join(ROOT, "data", "summary-2025-trade.json")


def per_tonne(line, code, year):
    route = (line.get("production_route") or {}).get("code")
    b, _ = C.benchmark_b(code, route, year, table)
    return round(C.certificates(1, line["default_values"]["total_tco2e_per_t"], b, year, line["sector"]), 6)


def markup_part(line, code, year):
    """Certificates per tonne that exist only because of the mark-up (never more than the certificates themselves)."""
    return round(min(per_tonne(line, code, year), line["default_values"]["total_tco2e_per_t"] * C.markup(line["sector"], year)), 6)


out, taric_parents = [], {}
for code in pidx:
    if len(code) != 8 or not code.isdigit():
        continue
    v, q = trade(code)
    if not v or v <= 0:
        continue
    line = C.line_for(code, rows_by_code)
    if line is None:
        kids = [c for c in ds["codes"] if len(c["code_digits"]) > 8 and c["code_digits"].startswith(code)]
        if kids:            # TARIC lines: the split below CN8 is not published, so the trade stays with the CN8 parent
            taric_parents[code] = (v, q, kids)
            for k in kids:
                out.append((v, 0, code, k, q))
        continue
    out.append((v, 1, code, line, q))
out.sort(key=lambda x: (-x[0], x[3]["cn_code"]))
cols = (["cn8_or_taric", "comext_label", "default_line", "code_level_of_default_line", "sector", "default_table_used", "default_total_tco2e_per_t", "production_route",
         "benchmark_b_2026_27", "benchmark_b_2028_30", "benchmark_rule", "eu_imports_from_egypt_2025_eur", "eu_imports_from_egypt_2025_tonnes"]
        + ["certificates_per_t_%d" % y for y in YEARS] + ["benchmark_basis_%d" % y for y in (2026, 2027, 2031)]
        + ["eur_per_t_2026_at_%s_price" % k for k in PRICES_2026]
        + ["markup_share_of_2026_certificates", "parent_cn8", "parent_cn8_imports_2025_eur", "parent_cn8_imports_2025_tonnes", "note"])
with open(CN8, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for v, has_trade, code, line, q in out:
        dv = line["default_values"]; route = (line.get("production_route") or {}).get("code")
        b26, rule = C.benchmark_b(code, route, 2026, table); b28, _ = C.benchmark_b(code, route, 2028, table)
        r = {"cn8_or_taric": fmt(code) if has_trade else line["cn_code"], "comext_label": plab.get(code, ""), "default_line": line["cn_code"], "code_level_of_default_line": line["code_level"],
             "sector": line["sector"], "default_table_used": dv["table_used"], "default_total_tco2e_per_t": dv["total_tco2e_per_t"], "production_route": route or "",
             "benchmark_b_2026_27": b26, "benchmark_b_2028_30": b28, "benchmark_rule": rule,
             "eu_imports_from_egypt_2025_eur": int(round(v)) if has_trade else "", "eu_imports_from_egypt_2025_tonnes": round((q or 0) / 10.0, 3) if has_trade else "",
             "parent_cn8": "" if has_trade else fmt(code), "parent_cn8_imports_2025_eur": "" if has_trade else int(round(v)),
             "parent_cn8_imports_2025_tonnes": "" if has_trade else round((q or 0) / 10.0, 3),
             "note": "" if has_trade else "Trade is published for the CN8 parent as a whole; the split between the TARIC lines under it is not published."}
        for y in YEARS:
            r["certificates_per_t_%d" % y] = round(per_tonne(line, code, y), 6)       # exact: the inputs have at most three decimals each
        for y in (2026, 2027, 2031):
            r["benchmark_basis_%d" % y] = C.basis(y)
        for k, p in PRICES_2026.items():
            r["eur_per_t_2026_at_%s_price" % k] = round(r["certificates_per_t_2026"] * p, 2)
        r["markup_share_of_2026_certificates"] = round(markup_part(line, code, 2026) / per_tonne(line, code, 2026), 3) if per_tonne(line, code, 2026) > 0 else ""
        w.writerow(r)

# ---- 4b. totals, so that every aggregate quoted anywhere is machine-made
assigned = [x for x in out if x[1]]
sectors = sorted({x[3]["sector"] for x in out})
summ = {"what": "Certificates the EU importers of Egyptian CBAM goods would surrender if 2025 volumes repeated and every tonne were declared on default values. "
                "A ceiling per tonne under the rules in force, not a forecast: no 50-tonne exemption, no actual emissions, no change in volumes.",
        "version": version, "comext_dataset_updated": d.get("updated"), "trade_year": 2025,
        "cn8_goods_assigned_to_one_default_line": {"count": len(assigned), "imports_eur": int(round(sum(x[0] for x in assigned))), "imports_tonnes": int(round(sum((x[4] or 0) / 10.0 for x in assigned)))},
        "certificates": {}, "certificates_from_markup": {}, "by_sector": {}, "cn8_goods_split_only_at_taric_level": [], "total_range_with_taric_goods": {}}
for y in YEARS:
    summ["certificates"][str(y)] = int(round(sum(per_tonne(x[3], x[2], y) * (x[4] or 0) / 10.0 for x in assigned)))
    summ["certificates_from_markup"][str(y)] = int(round(sum(markup_part(x[3], x[2], y) * (x[4] or 0) / 10.0 for x in assigned)))
for sct in sectors:
    xs = [x for x in assigned if x[3]["sector"] == sct]
    summ["by_sector"][sct] = {"cn8_goods": len(xs), "imports_eur": int(round(sum(x[0] for x in xs))), "imports_tonnes": int(round(sum((x[4] or 0) / 10.0 for x in xs))),
                              "certificates": {str(y): int(round(sum(per_tonne(x[3], x[2], y) * (x[4] or 0) / 10.0 for x in xs))) for y in YEARS},
                              "certificates_from_markup": {str(y): int(round(sum(markup_part(x[3], x[2], y) * (x[4] or 0) / 10.0 for x in xs))) for y in YEARS}}
lo_tot = {y: 0.0 for y in YEARS}; hi_tot = {y: 0.0 for y in YEARS}
for code, (v, q, kids) in sorted(taric_parents.items()):
    t = (q or 0) / 10.0
    covers_all = all(k["egypt_exports_to_eu"].get("note", "").find("outside CBAM") < 0 for k in kids)
    e = {"cn8": fmt(code), "comext_label": plab.get(code, ""), "imports_eur": int(round(v)), "imports_tonnes": int(round(t)), "taric_lines": [k["cn_code"] for k in kids],
         "taric_lines_cover_the_whole_cn8": covers_all, "certificates_min": {}, "certificates_max": {}}
    for y in YEARS:
        rates = [per_tonne(k, code, y) for k in kids]
        lo = 0.0 if not covers_all else min(rates) * t     # part of the CN8 may be outside CBAM altogether
        hi = max(rates) * t
        e["certificates_min"][str(y)] = int(round(lo)); e["certificates_max"][str(y)] = int(round(hi)); lo_tot[y] += lo; hi_tot[y] += hi
    summ["cn8_goods_split_only_at_taric_level"].append(e)
for y in YEARS:
    summ["total_range_with_taric_goods"][str(y)] = {"min": summ["certificates"][str(y)] + int(round(lo_tot[y])), "max": summ["certificates"][str(y)] + int(round(hi_tot[y]))}
summ["all_cn8_goods_with_imports"] = {"count": len(assigned) + len(taric_parents),
                                      "imports_eur": summ["cn8_goods_assigned_to_one_default_line"]["imports_eur"] + int(round(sum(v for v, q, k in taric_parents.values()))),
                                      "imports_tonnes": summ["cn8_goods_assigned_to_one_default_line"]["imports_tonnes"] + int(round(sum((q or 0) / 10.0 for v, q, k in taric_parents.values())))}
summ["certificate_prices_2026_eur"] = PRICES_2026
top = sorted(assigned, key=lambda x: -per_tonne(x[3], x[2], 2026) * (x[4] or 0))[:15]
summ["top_cn8_goods_by_2026_certificates"] = [
    {"cn8": fmt(x[2]), "default_line": x[3]["cn_code"], "default_table_used": x[3]["default_values"]["table_used"], "default_total_tco2e_per_t": x[3]["default_values"]["total_tco2e_per_t"],
     "benchmark_b_2026_27": C.benchmark_b(x[2], (x[3].get("production_route") or {}).get("code"), 2026, table)[0], "certificates_per_t_2026": per_tonne(x[3], x[2], 2026),
     "imports_tonnes": int(round((x[4] or 0) / 10.0)), "imports_eur": int(round(x[0])), "certificates_2026": int(round(per_tonne(x[3], x[2], 2026) * (x[4] or 0) / 10.0)),
     "eur_per_t_2026_at_Q3_price": round(per_tonne(x[3], x[2], 2026) * PRICES_2026["Q3"], 2), "import_unit_value_eur_per_t": round(x[0] / ((x[4] or 0) / 10.0), 0) if x[4] else None} for x in top]
json.dump(summ, open(SUMMARY, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- 5. the slice of Comext the dataset rests on, so the join can be rerun offline
keep = set()
for c in ds["codes"]:
    dg = c["code_digits"][:8]
    for code in pidx:
        if code.isdigit() and (code.startswith(dg) or dg.startswith(code)) and len(code) in (4, 6, 8):
            keep.add(code)
        elif len(code) == 8 and code[:6].isdigit() and code.endswith("XX") and code.startswith(dg[:6] if len(dg) >= 6 else dg):
            keep.add(code)      # Comext's residual lines, "trade of subheading ..., not elsewhere specified"
with open(EXTRACT, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["product", "label", "value_in_euros", "quantity_in_100kg", "comext_dataset_updated"])
    for code in sorted(keep):
        v, q = trade(code)
        if v:
            w.writerow([code, plab.get(code, ""), v, q, d.get("updated")])
print("lines", len(ds["codes"]), "| lines with 2025 imports", ds["counts"]["with_egypt_exports_2025"], "| CN8 goods on one default line", len(assigned), "| CN8 goods split only at TARIC level", len(taric_parents), "| Comext update", d.get("updated"))
