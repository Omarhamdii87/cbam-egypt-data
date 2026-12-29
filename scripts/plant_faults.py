"""Does validate.py notice a wrong figure? One figure at a time is changed in a copy of the data (and, with --sources DIR,
in a copy of a source), validate.py is run on the copy, and the check named for that figure has to fail.
Run from the repository root:

    python3 scripts/plant_faults.py                  22 faults in the data files
    python3 scripts/plant_faults.py --sources DIR    also test the available source comparisons

Nothing in the repository or in DIR is changed: every fault is planted in a temporary copy. Exit codes: 0 complete, 1 failed,
2 incomplete because the Eurostat download is newer than the release."""
from datetime import datetime
import argparse
import csv, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J, C = "data/cbam-cn-codes-egypt-2026.json", "data/cbam-cn-codes-egypt-2026.csv"
T, S = "data/cbam-egypt-cn8-cost-table-2025-trade.csv", "data/summary-2025-trade.json"


def source_date_order(download, release):
    """Allow a newer release only as a dated comparison, never as a substitute."""
    try:
        dates = [datetime.strptime(t, "%Y-%m-%dT%H:%M:%S%z") for t in (download, release)]
    except (TypeError, ValueError) as exc:
        raise ValueError("Missing or invalid Eurostat timestamp. Use the original dated files.") from exc
    if download == release:
        return "matching"
    if dates[0] > dates[1]:
        return "newer"
    raise ValueError("Expected an exact Eurostat update stamp or a newer download. "
                     f"Download {download}, release {release}.")


def run(repo, sources=None):
    cmd = [sys.executable, "-B", "-X", "utf8", os.path.join(repo, "scripts", "validate.py")]
    if sources:
        cmd.extend(["--sources", sources])
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", cwd=repo)
    lines = result.stdout.splitlines()
    failures = [line for line in lines if line.startswith("FAIL  ")]
    # A traceback after a failure line is still a broken run.
    success = result.returncode == 0 and not failures and lines and lines[-1].startswith("ALL ")
    failed = result.returncode == 1 and failures and lines[-1].startswith("FAILED:")
    if not (success or failed):
        raise RuntimeError("Validator did not finish normally. " + (result.stderr or result.stdout)[-800:])
    return failures, lines


def copy_of_repo(dest):
    for sub in ("scripts", "data", "cbam_egypt", "validation"):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(dest, sub),
                        ignore=shutil.ignore_patterns("__pycache__"))


def in_json(repo, rel, change):
    p = os.path.join(repo, rel)
    d = json.load(open(p, encoding="utf-8"))
    change(d)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def in_csv(repo, rel, change):
    p = os.path.join(repo, rel)
    rows = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    fields = list(rows[0].keys())
    change(rows)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)


def line(d, code):
    return next(c for c in d["codes"] if c["cn_code"] == code)


def first(rows, col):
    return next(x for x in rows if x[col])


DATA_FAULTS = [   # (check that has to fail, what is changed, the change)
    ("1d", "mark-up of a line", lambda r: in_json(r, J, lambda d: line(d, "7214 20 00")["markup"].__setitem__("2027", 0.25))),
    ("1d", "default with its mark-up", lambda r: in_json(r, J, lambda d: line(d, "3102 10 19")["derived_default_with_markup"].__setitem__("2026", 1.41))),
    ("1d", "gap to the fallback figure", lambda r: in_json(r, J, lambda d: line(d, "3102 10 19").__setitem__("fallback_minus_egypt_tco2e_per_t", 0.5))),
    ("2c", "certificates per tonne of a line", lambda r: in_json(r, J, lambda d: line(d, "7214 20 00")["certificates_per_tonne_on_default"]["2029"].__setitem__("max", 3.9))),
    ("2b", "number of CN8 rows under a line", lambda r: in_json(r, J, lambda d: line(d, "7601")["benchmark_b"].__setitem__("cn8_rows", 99))),
    ("3.", "trade of a CN8 child", lambda r: in_json(r, J, lambda d: next(c for c in d["codes"] if c["egypt_exports_to_eu"].get("cn8_lines_with_trade"))["egypt_exports_to_eu"]["cn8_lines_with_trade"][0].__setitem__("eur", 1))),
    ("3.", "tonnes of a TARIC line's parent", lambda r: in_json(r, J, lambda d: line(d, "2507 00 80 80")["egypt_exports_to_eu"]["parent_cn8"].__setitem__("tonnes", 1))),
    ("3c", "count of lines with a page", lambda r: in_json(r, J, lambda d: d["counts"].__setitem__("with_a_page", 61))),
    ("3d", "CBAM factor in the header", lambda r: in_json(r, J, lambda d: d["cbam_factor"].__setitem__("2029", 0.8))),
    ("3d", "certificate price in the header", lambda r: in_json(r, J, lambda d: d["certificate_prices_2026_eur"].__setitem__("Q3", 82.3))),
    ("4.", "default in the cost table", lambda r: in_csv(r, T, lambda rows: rows[0].__setitem__("default_total_tco2e_per_t", "1.4"))),
    ("4.", "benchmark in the cost table", lambda r: in_csv(r, T, lambda rows: rows[1].__setitem__("benchmark_b_2028_30", "1.613"))),
    ("4.", "share of the mark-up in the cost table", lambda r: in_csv(r, T, lambda rows: rows[2].__setitem__("markup_share_of_2026_certificates", "0.5"))),
    ("4.", "parent trade of a TARIC row", lambda r: in_csv(r, T, lambda rows: first(rows, "parent_cn8").__setitem__("parent_cn8_imports_2025_eur", "1"))),
    ("4.", "label of a benchmark period", lambda r: in_csv(r, T, lambda rows: rows[3].__setitem__("benchmark_basis_2027", "in force"))),
    ("4e", "certificates of a sector in the summary", lambda r: in_json(r, S, lambda d: d["by_sector"]["Cement"]["certificates"].__setitem__("2028", 1))),
    ("4e", "part due to the mark-up in the summary", lambda r: in_json(r, S, lambda d: d["certificates_from_markup"].__setitem__("2026", d["certificates_from_markup"]["2026"] + 1))),
    ("4e", "largest goods in the summary", lambda r: in_json(r, S, lambda d: d["top_cn8_goods_by_2026_certificates"][1].__setitem__("certificates_2026", 5))),
    ("4e", "tonnes of all goods with imports", lambda r: in_json(r, S, lambda d: d["all_cn8_goods_with_imports"].__setitem__("imports_tonnes", d["all_cn8_goods_with_imports"]["imports_tonnes"] - 1))),
    ("5.", "mark-up column of the CSV", lambda r: in_csv(r, C, lambda rows: rows[10].__setitem__("markup_2027", "0.3"))),
    ("5.", "fallback gap column of the CSV", lambda r: in_csv(r, C, lambda rows: first(rows, "fallback_minus_egypt").__setitem__("fallback_minus_egypt", "9"))),
    ("5.", "indirect column of the CSV", lambda r: in_csv(r, C, lambda rows: first(rows, "indirect_tco2e_per_t").__setitem__("indirect_tco2e_per_t", "0.5"))),
]


def copy_of_sources(src, dest):
    # Real copies also work on Windows without permission to create symlinks.
    for name in ("d1862.xhtml", "l0959.xhtml", "r1740.xhtml", "r2620.xhtml",
                 "comext/eg_2025.json", "taxud/dv_correcting_act_2026-08-06.xlsx",
                 "taxud/cbam_benchmarks_20260206.xlsx", "taxud/price_page.html"):
        target = os.path.join(dest, name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(os.path.join(src, name), target)


def in_text(d, rel, pattern, repl):
    """Replace once in a temporary copy of a source file."""
    p = os.path.join(d, rel)
    t = open(p, encoding="utf-8", errors="ignore").read()
    t2, n = re.subn(pattern, repl, t, count=1, flags=re.S)
    if n != 1:
        raise ValueError("the text to change was not found in " + rel)
    open(p, "w", encoding="utf-8").write(t2)


def in_comext(d, stamp=None):
    """Add EUR 1,000 to urea (3102 10 19) in a copy of the download; optionally give it a later update stamp."""
    p = os.path.join(d, "comext", "eg_2025.json")
    j = json.load(open(p, encoding="utf-8"))
    ids, size = j["id"], j["size"]
    pi, ii = ids.index("product"), ids.index("indicators")
    stride = [1] * len(size)
    for q in range(len(size) - 2, -1, -1):
        stride[q] = stride[q + 1] * size[q + 1]
    k = j["dimension"]["product"]["category"]["index"]["31021019"] * stride[pi] + j["dimension"]["indicators"]["category"]["index"]["VALUE_IN_EUROS"] * stride[ii]
    if isinstance(j["value"], dict):
        j["value"][str(k)] += 1000
    else:
        j["value"][k] += 1000
    if stamp:
        j["updated"] = stamp
    json.dump(j, open(p, "w", encoding="utf-8"))


GAP = r"(?:\s|\xa0|&nbsp;|&#160;)*"
SOURCE_FAULTS = [
    ("7a", "a Comext figure in the download", lambda d: in_comext(d)),
    ("7b", "a CBAM factor in Article 10a(1a) of the Directive", lambda d: in_text(d, "l0959.xhtml", r"(shall be equal to 97,5(?:(?!From 2034).)*?)77,5", r"\g<1>78,5")),
    ("7c", "the correction factor in the Decision", lambda d: in_text(d, "d1862.xhtml", r"shall be" + GAP + "100", "shall be 99")),
    ("7d", "a mark-up in the opening text of Annex I", lambda d: in_text(d, "r1740.xhtml", "20(" + GAP + "%" + GAP + "for the year" + GAP + "2027)", r"25\g<1>")),
    ("7e", "a price on the Commission's page", lambda d: in_text(d, "taxud/price_page.html", r"82\.32", "82.33")),
]

def main(sources=None):
    if sources is not None and not os.fspath(sources).strip():
        raise ValueError("--sources needs a directory.")
    newer = False
    if sources:
        sources = os.path.abspath(sources)
        with open(os.path.join(sources, "comext", "eg_2025.json"), encoding="utf-8") as fp:
            download = json.load(fp).get("updated")
        with open(os.path.join(ROOT, J), encoding="utf-8") as fp:
            release = json.load(fp).get("comext_dataset_updated")
        newer = source_date_order(download, release) == "newer"

    fails, lines = run(ROOT, sources)
    if fails:
        raise RuntimeError("Unchanged files failed validation. " + fails[0])
    if sources:
        expected = "NOTE  7a." if newer else "PASS  7a."
        if not any(line.startswith(expected) for line in lines):
            raise RuntimeError("Missing baseline result for Comext check 7a.")

    planted = caught = 0
    cases = DATA_FAULTS + (SOURCE_FAULTS if sources else [])
    for want, what, change in cases:
        if want == "7a" and newer:
            print(f"SKIPPED 7a  Comext download {download} is newer than release {release}. "
                  "Use the original download to test this figure.")
            continue
        with tempfile.TemporaryDirectory(prefix="fault_") as temp:
            if want.startswith("7"):
                copy_of_sources(sources, temp)
                change(temp)
                fails, _ = run(ROOT, temp)
            else:
                copy_of_repo(temp)
                change(temp)
                fails, _ = run(temp)
        target = "FAIL  " + want.rstrip(".") + "."
        if want == "7a":
            target += " the Comext extract equals the Eurostat download"
        hit = any(line.startswith(target) for line in fails)
        planted += 1
        caught += hit
        print(("caught  " if hit else "MISSED  ") + "%-3s %s" % (want.rstrip("."), what))
        if not hit:
            print("  " + (" | ".join(fails) or "no check failed"))

    if sources and not newer:
        with tempfile.TemporaryDirectory(prefix="fault_src_") as temp:
            copy_of_sources(sources, temp)
            in_comext(temp, stamp="2099-01-01T11:00:00+0100")
            fails, lines = run(ROOT, temp)
        if fails or not any(line.startswith("NOTE  7a.") for line in lines):
            raise RuntimeError("A newer Comext download should produce a note without a failure.")
    if sources:
        print("as expected: a newer Eurostat download gives a note on 7a and no failure")
    print(f"\n{planted} faults planted, {caught} caught" +
          (" (one skipped, incomplete)" if newer else ""))
    if planted != caught:
        return 1
    return 2 if newer else 0


class FaultParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(1, f"{self.prog}: {message}\n")


if __name__ == "__main__":
    parser = FaultParser(description=__doc__)
    parser.add_argument("--sources", help="Directory created by fetch_sources.sh")
    try:
        sys.exit(main(parser.parse_args().sources))
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(str(exc))
