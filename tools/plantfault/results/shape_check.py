"""A typical shape check: columns, types, missing figures, key duplicates, and min/max learned from the clean file.
   schema_check.py learn FILE   writes the profile;   schema_check.py FILE   checks data/ against it."""
import csv, glob, json, os, re, sys
def table(path):
    if path.endswith(".csv"):
        return [r for r in csv.DictReader(open(path, encoding="utf-8-sig", newline=""))]
    rows = []
    def walk(x, k):
        if isinstance(x, dict):
            for a, b in x.items(): walk(b, k + "." + a)
        elif isinstance(x, list):
            for b in x: walk(b, k + "[]")
        else: rows.append({k: "" if x is None else str(x)})
    walk(json.load(open(path, encoding="utf-8")), "")
    return rows
def num(v):
    try: return float(v)
    except ValueError: return None
def profile():
    P = {}
    for f in sorted(glob.glob("data/*.csv") + glob.glob("data/*.json")):
        col = {}
        for r in table(f):
            for k, v in r.items(): col.setdefault(k, []).append(v)
        P[f] = {}
        for k, vs in col.items():
            ns = [num(v) for v in vs if v != ""]
            allnum = bool(ns) and None not in ns
            P[f][k] = dict(n=len(vs), blanks=vs.count(""), numeric=allnum, lo=min(ns) if allnum else None, hi=max(ns) if allnum else None, unique=len(set(vs)) == len(vs))
    return P
now = profile()
if sys.argv[1] == "learn": json.dump(now, open(sys.argv[2], "w")); sys.exit()
ref = json.load(open(sys.argv[1])); bad = 0
for f, cols in ref.items():
    if set(cols) != set(now[f]): bad += 1; continue
    for k, r in cols.items():
        c = now[f][k]
        bad += c["n"] != r["n"] or c["blanks"] > r["blanks"] or c["numeric"] < r["numeric"] or (r["unique"] and not c["unique"])
        if r["numeric"] and c["numeric"]: bad += c["lo"] < r["lo"] or c["hi"] > r["hi"]
sys.exit(bool(bad))
